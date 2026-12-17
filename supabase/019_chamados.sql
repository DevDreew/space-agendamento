-- 019: Central de ajuda — chamados de barbeiros, clientes e visitantes.
-- Só a Edge Function `ajuda` (service role) cria chamados, com limite por hora.
-- Só o dono da plataforma (public.eh_admin()) lê e atualiza, pelas funções abaixo.
-- Nada existente é alterado ou apagado.

create table if not exists public.chamados (
  id uuid primary key default gen_random_uuid(),
  criado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now(),
  papel text not null default 'visitante' check (papel in ('cliente','barbeiro','visitante')),
  shop_slug text check (shop_slug is null or length(shop_slug) <= 80),
  nome text check (nome is null or length(nome) <= 80),
  contato text check (contato is null or length(contato) <= 120),
  assunto text not null check (length(assunto) between 1 and 140),
  mensagem text not null check (length(mensagem) between 1 and 4000),
  conversa jsonb not null default '[]'::jsonb,
  origem text not null default 'ia' check (origem in ('ia','formulario')),
  status text not null default 'aberto' check (status in ('aberto','andamento','resolvido')),
  nota text check (nota is null or length(nota) <= 2000),
  ip_hash text
);

create index if not exists chamados_status_idx on public.chamados (status, criado_em desc);
create index if not exists chamados_ip_idx on public.chamados (ip_hash, criado_em desc);

alter table public.chamados enable row level security;
-- Sem políticas: ninguém lê ou escreve direto pela API pública.
revoke all on public.chamados from anon, authenticated;

create or replace function public.admin_chamados()
returns setof public.chamados
language plpgsql stable security definer set search_path to 'public'
as $$
begin
  if not public.eh_admin() then raise exception 'sem_permissao'; end if;
  return query select * from public.chamados
    order by (status = 'resolvido'), criado_em desc limit 300;
end $$;

create or replace function public.admin_chamado_atualizar(p_id uuid, p_status text, p_nota text)
returns void
language plpgsql security definer set search_path to 'public'
as $$
begin
  if not public.eh_admin() then raise exception 'sem_permissao'; end if;
  if p_status not in ('aberto','andamento','resolvido') then raise exception 'status_invalido'; end if;
  update public.chamados
     set status = p_status, nota = nullif(left(coalesce(p_nota,''), 2000), ''), atualizado_em = now()
   where id = p_id;
end $$;

revoke all on function public.admin_chamados() from public, anon;
revoke all on function public.admin_chamado_atualizar(uuid, text, text) from public, anon;
grant execute on function public.admin_chamados() to authenticated;
grant execute on function public.admin_chamado_atualizar(uuid, text, text) to authenticated;
