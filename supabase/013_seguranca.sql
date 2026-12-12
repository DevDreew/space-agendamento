-- 013: endurecimento de segurança (Fase 5). Não mexe em nenhum dado.

-- 1) search_path fixo nas 3 funções apontadas pelo Supabase (só usam funções nativas).
alter function private.barbeiros_da_config(jsonb) set search_path = '';
alter function private.urlenc(text) set search_path = '';
alter function private.sem_acento(text) set search_path = '';

-- 2) Visitante e usuário logado não podem TRUNCATE/TRIGGER/REFERENCES em nenhuma tabela
--    (o app nunca usa isso; TRUNCATE ignoraria as regras de acesso).
revoke truncate, trigger, references on all tables in schema public from anon, authenticated;

-- 3) Tabelas sem regra de acesso (já bloqueadas pelo RLS): tira também a permissão de base.
--    Só as funções do servidor (security definer) usam essas tabelas.
revoke all on public.avaliacoes, public.cliente_vinculos, public.clientes, public.clientes_sessoes,
  public.destaque_pagamentos, public.exclusao_pedidos, public.zap_fila from anon, authenticated;

-- 4) Histórico: só leitura para o dono (é o que a regra historico_dono já permite).
revoke all on public.booking_historico from anon;
revoke insert, update, delete on public.booking_historico from authenticated;

-- 5) Limite por barbearia: no máximo 20 pedidos novos em 10 minutos (hoje o maior pico real é 4).
--    Impede alguém de lotar a agenda trocando de número a cada pedido.
do $$
declare d text; antes text := 'raise exception ''muitos_pedidos''; end if;';
begin
  select pg_get_functiondef('public.pedir_horario(text,text,date,integer,text,text,text,text)'::regprocedure) into d;
  if position(antes in d) = 0 then raise exception 'trecho nao encontrado'; end if;
  d := replace(d, antes, antes || ' if (select count(*) from bookings b where b.shop_id = s.id and b.status = ''pendente'' and b.created_at > now() - interval ''10 minutes'') >= 20 then raise exception ''loja_cheia''; end if;');
  execute d;
end $$;
