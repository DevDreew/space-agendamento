-- 023: Mensagens escritas para o número do app (WhatsApp oficial) viram chamado no /admin,
-- e o dono responde por lá pelo próprio número do app (texto livre, só até 24 h depois
-- da última mensagem da pessoa, regra da Meta).
-- Só acrescenta: nenhum dado existente é alterado ou apagado.

-- 1) Chamado pode vir do WhatsApp e guarda a hora da última mensagem da pessoa (janela de 24 h).
alter table public.chamados drop constraint if exists chamados_origem_check;
alter table public.chamados add constraint chamados_origem_check
  check (origem in ('ia','formulario','whatsapp'));
alter table public.chamados add column if not exists ultima_entrada timestamptz;
create index if not exists chamados_whatsapp_idx
  on public.chamados (contato, criado_em desc) where origem = 'whatsapp';

-- 2) Conversa do WhatsApp: cada mensagem recebida ou enviada.
create table if not exists public.chamado_mensagens (
  id uuid primary key default gen_random_uuid(),
  chamado_id uuid not null references public.chamados(id) on delete cascade,
  criado_em timestamptz not null default now(),
  direcao text not null check (direcao in ('entrada','saida')),
  automatica boolean not null default false,
  texto text not null check (length(texto) between 1 and 4096),
  wamid text unique,
  status text not null default 'ok' check (status in ('ok','enviada','entregue','lida','falhou')),
  erro text check (erro is null or length(erro) <= 120)
);
create index if not exists chamado_mensagens_chamado_idx on public.chamado_mensagens (chamado_id, criado_em);

alter table public.chamado_mensagens enable row level security;
-- Sem políticas: só as Edge Functions (service role) escrevem; o dono lê pela função abaixo.
revoke all on public.chamado_mensagens from anon, authenticated;

-- 3) Guarda uma mensagem recebida. Chamada só pelo webhook (service role).
-- Junta na conversa aberta do mesmo número; se não houver (ou a última foi resolvida), abre outra.
create or replace function public.whatsapp_entrada(
  p_wamid text, p_from text, p_nome text, p_texto text,
  p_papel text default 'visitante', p_slug text default null, p_em timestamptz default now()
) returns jsonb
language plpgsql security definer set search_path to 'public'
as $$
declare
  v_tel text := regexp_replace(coalesce(p_from,''), '\D', '', 'g');
  v_texto text := left(btrim(coalesce(p_texto,'')), 4000);
  v_ch uuid;
  v_novo boolean := false;
begin
  if v_tel = '' or v_texto = '' or coalesce(p_wamid,'') = '' then
    return jsonb_build_object('ignorada', true);
  end if;
  if exists (select 1 from public.chamado_mensagens where wamid = p_wamid) then
    return jsonb_build_object('duplicada', true);
  end if;
  -- Um número por vez: evita abrir dois chamados se chegarem duas mensagens juntas.
  perform pg_advisory_xact_lock(hashtext('wa-entrada:' || v_tel));
  -- Proteção contra enxurrada: no máximo 60 mensagens por número por hora.
  if (select count(*) from public.chamado_mensagens m join public.chamados c on c.id = m.chamado_id
       where c.origem = 'whatsapp' and c.contato = v_tel and m.direcao = 'entrada'
         and m.criado_em > now() - interval '1 hour') >= 60 then
    return jsonb_build_object('limite', true);
  end if;

  select id into v_ch from public.chamados
   where origem = 'whatsapp' and contato = v_tel and status <> 'resolvido'
   order by criado_em desc limit 1;

  if v_ch is null then
    insert into public.chamados (papel, shop_slug, nome, contato, assunto, mensagem, origem, status, ultima_entrada)
    values (
      case when p_papel in ('cliente','barbeiro','visitante') then p_papel else 'visitante' end,
      nullif(left(coalesce(p_slug,''), 80), ''),
      nullif(left(btrim(coalesce(p_nome,'')), 80), ''),
      v_tel,
      left(split_part(v_texto, E'\n', 1), 140),
      v_texto,
      'whatsapp', 'aberto', coalesce(p_em, now())
    ) returning id into v_ch;
    v_novo := true;
  else
    update public.chamados
       set ultima_entrada = greatest(coalesce(ultima_entrada, p_em), coalesce(p_em, now())),
           atualizado_em = now(),
           nome = coalesce(nome, nullif(left(btrim(coalesce(p_nome,'')), 80), ''))
     where id = v_ch;
  end if;

  insert into public.chamado_mensagens (chamado_id, criado_em, direcao, texto, wamid)
  values (v_ch, coalesce(p_em, now()), 'entrada', v_texto, p_wamid)
  on conflict (wamid) do nothing;

  return jsonb_build_object('chamado_id', v_ch, 'novo', v_novo);
end $$;

revoke all on function public.whatsapp_entrada(text, text, text, text, text, text, timestamptz) from public, anon, authenticated;
grant execute on function public.whatsapp_entrada(text, text, text, text, text, text, timestamptz) to service_role;

-- 4) O dono lê as conversas do WhatsApp dos chamados recentes.
create or replace function public.admin_chamado_mensagens()
returns setof public.chamado_mensagens
language plpgsql stable security definer set search_path to 'public'
as $$
begin
  if not public.eh_admin() then raise exception 'sem_permissao'; end if;
  return query
    select m.* from public.chamado_mensagens m
     where m.chamado_id in (
       select id from public.chamados where origem = 'whatsapp'
        order by (status = 'resolvido'), criado_em desc limit 300)
     order by m.chamado_id, m.criado_em;
end $$;

revoke all on function public.admin_chamado_mensagens() from public, anon;
grant execute on function public.admin_chamado_mensagens() to authenticated;
