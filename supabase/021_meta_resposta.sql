-- 021: guarda o message_status da resposta imediata da Meta (accepted / held_for_quality_assessment...).
-- Só acrescenta coluna. Serve para provar se a demora é retenção da Meta.
alter table public.meta_whatsapp_envios add column if not exists meta_resposta text;
