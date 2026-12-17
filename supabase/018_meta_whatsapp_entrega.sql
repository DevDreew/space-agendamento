-- 018: recibos de entrega da Meta (sent / delivered / read / failed).
-- Só acrescenta colunas; não altera nem apaga dados existentes.
-- O webhook grava o horário informado pela própria Meta em cada etapa.
alter table public.meta_whatsapp_envios
  add column if not exists meta_status text,
  add column if not exists meta_enviada_em timestamptz,
  add column if not exists entregue_em timestamptz,
  add column if not exists lida_em timestamptz,
  add column if not exists falha_entrega text;

create index if not exists meta_whatsapp_envios_provider_idx
  on public.meta_whatsapp_envios (provider_message_id)
  where provider_message_id is not null;
