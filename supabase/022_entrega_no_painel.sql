-- 022 · Status de entrega da confirmação no painel do barbeiro.
-- Só cria uma função de leitura; não altera nem apaga dados.
-- Devolve, por agendamento da barbearia, o último aviso oficial ao cliente
-- (enviado / entregue / lido / não chegou). Telefone não sai daqui.
create or replace function public.zap_entrega_painel(p_shop uuid)
returns table(
  booking_id uuid,
  template text,
  envio text,
  meta_status text,
  enviada_em timestamptz,
  entregue_em timestamptz,
  lida_em timestamptz,
  aviso_barbeiro text
)
language sql stable security definer set search_path = '' as $function$
  select distinct on (e.booking_id)
         e.booking_id,
         e.template,
         e.status,
         e.meta_status,
         coalesce(e.meta_enviada_em, e.criado_em),
         e.entregue_em,
         e.lida_em,
         (select a.status from public.meta_whatsapp_envios a
           where a.dedupe = 'barbeiro:entrega:' || e.id::text)
    from public.meta_whatsapp_envios e
    join public.bookings b on b.id = e.booking_id
    join public.shops s on s.id = b.shop_id
   where s.id = p_shop
     and (s.owner = (select auth.uid()) or public.eh_admin())
     and e.tipo = 'cliente'
     and e.template in ('agendamento_confirmado_cliente', 'agendamento_cancelado_cliente_v')
     and e.criado_em > now() - interval '45 days'
   order by e.booking_id, e.criado_em desc;
$function$;
revoke all on function public.zap_entrega_painel(uuid) from public, anon;
grant execute on function public.zap_entrega_painel(uuid) to authenticated;
