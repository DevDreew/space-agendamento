-- 026: Chamado do WhatsApp só abre quando a pessoa toca (link do site ou botão "Abrir chamado").
-- Até ela tocar, o que escreveu fica aqui por no máximo 7 dias e não aparece no /admin.
create table if not exists public.whatsapp_espera (
  telefone text primary key,
  texto text not null,
  ultimo_wamid text,
  convidado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now()
);
alter table public.whatsapp_espera enable row level security;
revoke all on public.whatsapp_espera from anon, authenticated;
grant select, insert, update, delete on public.whatsapp_espera to service_role;

-- Guarda a mensagem e diz se é hora de mandar o botão (no máximo uma vez a cada 24 h por número).
create or replace function public.whatsapp_espera_guardar(p_from text, p_texto text, p_wamid text)
returns boolean
language plpgsql security definer set search_path to 'public'
as $$
declare
  v_tel text := regexp_replace(coalesce(p_from,''), '\D', '', 'g');
  v_texto text := left(btrim(coalesce(p_texto,'')), 2000);
  v_e public.whatsapp_espera%rowtype;
begin
  if v_tel = '' or v_texto = '' then return false; end if;
  delete from public.whatsapp_espera where atualizado_em < now() - interval '7 days';
  insert into public.whatsapp_espera (telefone, texto, ultimo_wamid) values (v_tel, v_texto, p_wamid)
  on conflict (telefone) do nothing;
  if found then return true; end if;
  select * into v_e from public.whatsapp_espera where telefone = v_tel for update;
  if v_e.ultimo_wamid is not distinct from p_wamid then return false; end if;
  update public.whatsapp_espera
     set texto = right(v_e.texto || E'\n' || v_texto, 3500), ultimo_wamid = p_wamid, atualizado_em = now(),
         convidado_em = case when v_e.convidado_em < now() - interval '24 hours' then now() else v_e.convidado_em end
   where telefone = v_tel;
  return v_e.convidado_em < now() - interval '24 hours';
end $$;

-- A pessoa tocou no botão: devolve o que ela tinha escrito e limpa.
create or replace function public.whatsapp_espera_retirar(p_from text)
returns text
language sql security definer set search_path to 'public'
as $$
  delete from public.whatsapp_espera where telefone = regexp_replace(coalesce(p_from,''), '\D', '', 'g') returning texto;
$$;

revoke all on function public.whatsapp_espera_guardar(text, text, text) from public, anon, authenticated;
revoke all on function public.whatsapp_espera_retirar(text) from public, anon, authenticated;
grant execute on function public.whatsapp_espera_guardar(text, text, text) to service_role;
grant execute on function public.whatsapp_espera_retirar(text) to service_role;
