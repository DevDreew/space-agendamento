-- 020: contador de uso da central de ajuda (limite por IP para conter custo da IA).
-- Só a Edge Function `ajuda` (service role) escreve. Guarda só um hash do IP.
create table if not exists public.ajuda_uso (
  id bigint generated always as identity primary key,
  ip_hash text not null,
  criado_em timestamptz not null default now()
);
create index if not exists ajuda_uso_ip_idx on public.ajuda_uso (ip_hash, criado_em desc);
alter table public.ajuda_uso enable row level security;
revoke all on public.ajuda_uso from anon, authenticated;
