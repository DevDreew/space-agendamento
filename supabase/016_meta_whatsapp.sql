-- 016 · WhatsApp oficial Meta (Cloud API) — PREPARADA, ainda NÃO aplicada.
-- Aplicar só com aprovação do Drew, depois de conferir o schema ao vivo (runbook
-- docs/meta-whatsapp-runbook.md). Não apaga nem altera dados existentes.
-- A integração nasce desligada nas Edge Functions (META_WHATSAPP_ENABLED=false).

create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

-- Opt-in do cliente por agendamento. Pedidos antigos ficam false (sem consentimento
-- registrado), portanto não recebem WhatsApp do robô oficial.
alter table public.bookings
  add column if not exists whatsapp_opt_in boolean not null default false,
  add column if not exists whatsapp_opt_in_em timestamptz,
  add column if not exists confirmado_por text,
  add column if not exists confirmado_em timestamptz,
  add column if not exists recusado_em timestamptz;

-- Registro de envios Meta: deduplicação, teto de 30/hora por telefone e auditoria.
-- Telefone fica só aqui, sem acesso de anon/authenticated.
create table if not exists public.meta_whatsapp_envios (
  id uuid primary key default gen_random_uuid(),
  dedupe text not null unique,
  booking_id uuid references public.bookings(id) on delete set null,
  tipo text not null check (tipo in ('barbeiro','cliente')),
  telefone text not null check (telefone ~ '^55[1-9][1-9]9[0-9]{8}$'),
  template text not null,
  status text not null default 'reservada'
    check (status in ('reservada','enviada','falhou','incerta','bloqueada')),
  provider_message_id text,
  erro text,
  criado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now()
);
create index if not exists meta_whatsapp_envios_telefone_criado
  on public.meta_whatsapp_envios (telefone, criado_em desc);
create index if not exists meta_whatsapp_envios_booking
  on public.meta_whatsapp_envios (booking_id, criado_em desc);

-- Eventos recebidos da Meta: o message_id é a trava contra replay/duplicidade.
create table if not exists public.meta_whatsapp_eventos (
  message_id text primary key,
  booking_id uuid references public.bookings(id) on delete set null,
  acao text not null check (acao in ('confirmar','recusar')),
  remetente text not null,
  resultado text,
  criado_em timestamptz not null default now()
);

alter table public.meta_whatsapp_envios enable row level security;
alter table public.meta_whatsapp_eventos enable row level security;
revoke all on public.meta_whatsapp_envios, public.meta_whatsapp_eventos from public, anon, authenticated;
grant select, insert, update on public.meta_whatsapp_envios, public.meta_whatsapp_eventos to service_role;

-- Normalização própria: não depende de private.tel_zap/mesmo_tel do banco ao vivo.
create or replace function private.meta_tel(p_tel text)
returns text language plpgsql immutable set search_path = '' as $function$
declare d text := regexp_replace(coalesce(p_tel,''), '\D', '', 'g');
begin
  if length(d) >= 12 and left(d,2) = '55' then d := substr(d,3); end if;
  if length(d) >= 11 and left(d,1) = '0' then d := regexp_replace(d, '^0+', ''); end if;
  if length(d) = 9 then d := '11' || d; end if;
  if length(d) = 10 and substr(d,3,1) ~ '[6-9]' then d := substr(d,1,2) || '9' || substr(d,3); end if;
  if d ~ '^[1-9][1-9]9[0-9]{8}$' then return '55' || d; end if;
  return '';
end $function$;

-- Front chama logo depois de pedir_horario. Separado para o front novo continuar
-- funcionando antes da migração (a chamada falha em silêncio e o pedido entra).
create or replace function public.registrar_opt_in_whatsapp(p_token uuid, p_opt_in boolean)
returns boolean language plpgsql security definer set search_path = '' as $function$
begin
  update public.bookings
     set whatsapp_opt_in = coalesce(p_opt_in,false),
         whatsapp_opt_in_em = case when coalesce(p_opt_in,false) then now() else null end
   where manage_token = p_token
     and status in ('pendente','confirmado');
  return found;
end $function$;
revoke all on function public.registrar_opt_in_whatsapp(uuid,boolean) from public;
grant execute on function public.registrar_opt_in_whatsapp(uuid,boolean) to anon, authenticated;

-- Remarcar pelo link do WhatsApp: reaproveita o mesmo agendamento (não duplica),
-- volta para pendente e o barbeiro confirma o novo horário.
create or replace function public.remarcar_pedido(p_token uuid, p_day date, p_start int)
returns table(id uuid, status text, day date, start_min int)
language plpgsql security definer set search_path = '' as $function$
declare
  b public.bookings;
  s public.shops;
  agora timestamp := (now() at time zone 'America/Sao_Paulo');
  h jsonb;
  alm jsonb;
begin
  select * into b from public.bookings where manage_token = p_token for update;
  if not found then raise exception 'pedido_nao_encontrado'; end if;
  if b.status not in ('pendente','confirmado','recusado','cancelado') then
    raise exception 'nao_pode_remarcar';
  end if;
  if p_day < agora::date or p_day > agora::date + 30 then raise exception 'dia_invalido'; end if;
  if p_day = agora::date and p_start < extract(hour from agora)*60 + extract(minute from agora) + 10 then
    raise exception 'horario_passou';
  end if;
  select * into s from public.shops where id = b.shop_id;
  if not found or coalesce(s.status,'ativo') = 'suspenso' then raise exception 'conta_suspensa'; end if;
  if exists (
    select 1 from jsonb_array_elements(coalesce(s.config->'fechados','[]'::jsonb)) f
     where f->>'d' = p_day::text and (coalesce(f->>'b','todos') in ('todos', b.barber_id))
  ) then raise exception 'fechado'; end if;
  h := s.config->'hours'->(extract(dow from p_day)::int)::text;
  if h is null or jsonb_typeof(h) <> 'array' then raise exception 'fechado'; end if;
  if p_start < (h->>0)::int or p_start + b.dur > (h->>1)::int then raise exception 'fora_do_horario'; end if;
  alm := s.config->'lunch';
  if jsonb_typeof(alm) = 'array' and p_start < (alm->>1)::int and p_start + b.dur > (alm->>0)::int then
    raise exception 'almoco';
  end if;
  begin
    update public.bookings
       set day = p_day,
           start_min = p_start,
           status = 'pendente',
           cancelado_por = null,
           motivo = null,
           confirmado_por = null,
           confirmado_em = null,
           recusado_em = null,
           lembrete_enviado = false
     where bookings.id = b.id
     returning bookings.id, bookings.status, bookings.day, bookings.start_min
       into id, status, day, start_min;
  exception when exclusion_violation then
    raise exception 'horario_ocupado';
  end;
  return next;
end $function$;
revoke all on function public.remarcar_pedido(uuid,date,int) from public;
grant execute on function public.remarcar_pedido(uuid,date,int) to anon, authenticated;

-- Reserva de envio: dedupe + teto de 30 mensagens/hora para o mesmo telefone.
-- Só a Edge Function (service_role) pode chamar.
create or replace function public.meta_whatsapp_reservar_envio(
  p_dedupe text,
  p_booking_id uuid,
  p_tipo text,
  p_telefone text,
  p_template text
) returns jsonb language plpgsql security definer set search_path = '' as $function$
declare
  tel text := private.meta_tel(p_telefone);
  envio public.meta_whatsapp_envios;
  recentes int;
begin
  if tel = '' then return jsonb_build_object('reservado', false, 'motivo', 'telefone_invalido'); end if;
  perform pg_advisory_xact_lock(hashtext('meta_whatsapp:' || tel));
  select * into envio from public.meta_whatsapp_envios where dedupe = p_dedupe;
  if found then
    return jsonb_build_object('reservado', false, 'motivo', 'duplicado', 'id', envio.id, 'status', envio.status);
  end if;
  select count(*) into recentes
    from public.meta_whatsapp_envios
   where telefone = tel
     and criado_em > now() - interval '1 hour'
     and status in ('reservada','enviada','incerta');
  if recentes >= 30 then
    insert into public.meta_whatsapp_envios(dedupe,booking_id,tipo,telefone,template,status,erro)
    values (p_dedupe,p_booking_id,p_tipo,tel,p_template,'bloqueada','limite_por_hora')
    returning * into envio;
    return jsonb_build_object('reservado', false, 'motivo', 'limite_por_hora', 'id', envio.id);
  end if;
  insert into public.meta_whatsapp_envios(dedupe,booking_id,tipo,telefone,template)
  values (p_dedupe,p_booking_id,p_tipo,tel,p_template)
  returning * into envio;
  return jsonb_build_object('reservado', true, 'id', envio.id);
end $function$;
revoke all on function public.meta_whatsapp_reservar_envio(text,uuid,text,text,text) from public, anon, authenticated;
grant execute on function public.meta_whatsapp_reservar_envio(text,uuid,text,text,text) to service_role;

-- Decisão do barbeiro pelo webhook: idempotente por message_id, confere remetente
-- cadastrado/opt-in e só altera pedido pendente. A mudança de status dispara o
-- gatilho existente de notificação (conferir no banco ao vivo antes de aplicar).
create or replace function public.meta_whatsapp_decidir(
  p_message_id text,
  p_booking_id uuid,
  p_acao text,
  p_remetente text
) returns jsonb language plpgsql security definer set search_path = '' as $function$
declare
  b public.bookings;
  s public.shops;
  barbeiro jsonb;
  destino text;
  opt_in boolean;
  novo_status text;
begin
  if p_acao not in ('confirmar','recusar') then
    return jsonb_build_object('ignored', true, 'reason', 'acao_invalida');
  end if;
  insert into public.meta_whatsapp_eventos(message_id,booking_id,acao,remetente)
  values (p_message_id,p_booking_id,p_acao,private.meta_tel(p_remetente))
  on conflict (message_id) do nothing;
  if not found then
    return jsonb_build_object('duplicate', true, 'changed', false);
  end if;

  select * into b from public.bookings where id = p_booking_id for update;
  if not found then
    update public.meta_whatsapp_eventos set resultado = 'booking_nao_encontrado' where message_id = p_message_id;
    return jsonb_build_object('ignored', true, 'reason', 'booking_nao_encontrado');
  end if;
  select * into s from public.shops where id = b.shop_id;
  select x into barbeiro
    from jsonb_array_elements(coalesce(s.config->'barbers','[]'::jsonb)) x
   where x->>'id' = b.barber_id
   limit 1;
  destino := private.meta_tel(coalesce(nullif(barbeiro->>'whatsapp',''), s.config->>'whatsapp',''));
  opt_in := case
    when nullif(barbeiro->>'whatsapp','') is not null
      then coalesce((barbeiro->>'whatsapp_opt_in')::boolean, true)
    else coalesce((s.config->>'whatsapp_opt_in')::boolean, true)
  end;
  if destino = '' or not opt_in or destino <> private.meta_tel(p_remetente) then
    update public.meta_whatsapp_eventos set resultado = 'remetente_nao_autorizado' where message_id = p_message_id;
    return jsonb_build_object('ignored', true, 'reason', 'remetente_nao_autorizado');
  end if;
  if b.status <> 'pendente' then
    update public.meta_whatsapp_eventos set resultado = 'ja_decidido:' || b.status where message_id = p_message_id;
    return jsonb_build_object('changed', false, 'status', b.status, 'reason', 'ja_decidido');
  end if;

  novo_status := case when p_acao = 'confirmar' then 'confirmado' else 'recusado' end;
  update public.bookings
     set status = novo_status,
         confirmado_por = case when p_acao = 'confirmar' then 'whatsapp_meta' else confirmado_por end,
         confirmado_em = case when p_acao = 'confirmar' then now() else confirmado_em end,
         recusado_em = case when p_acao = 'recusar' then now() else recusado_em end
   where id = b.id and status = 'pendente';
  update public.meta_whatsapp_eventos set resultado = novo_status where message_id = p_message_id;
  return jsonb_build_object('changed', true, 'status', novo_status);
end $function$;
revoke all on function public.meta_whatsapp_decidir(text,uuid,text,text) from public, anon, authenticated;
grant execute on function public.meta_whatsapp_decidir(text,uuid,text,text) to service_role;
