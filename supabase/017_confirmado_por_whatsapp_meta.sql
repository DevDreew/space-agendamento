-- 017 · Permite confirmado_por = 'whatsapp_meta' (confirmação pelo botão da Meta).
-- Aplicada em 17/12/2026. Só amplia a regra; não altera dados.
-- Sem ela, meta_whatsapp_decidir falhava no "Confirmar" (bookings_confirmado_por_check só aceitava 'app' e 'whatsapp').
alter table public.bookings drop constraint if exists bookings_confirmado_por_check;
alter table public.bookings add constraint bookings_confirmado_por_check
  check (confirmado_por = any (array['app'::text, 'whatsapp'::text, 'whatsapp_meta'::text]));
