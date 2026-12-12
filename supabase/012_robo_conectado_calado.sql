-- 012 · Anti-spam: o número do app (âncora) fica CONECTADO, mas não envia nem responde mensagem nenhuma.
-- PROPOSTA: ainda NÃO aplicada no banco. Aplicar só com a aprovação do Drew.
-- Quem conversa é só o cliente com o barbeiro, cada um no seu WhatsApp:
--   o barbeiro recebe o pedido pela notificação do app e, no painel, Aceitar/Recusar abre o WhatsApp DELE
--   com a mensagem pronta para o cliente.
-- Nada é apagado: o que já está na fila não sai e vence sozinho em 12 h, como hoje.

-- 1) Nada novo entra na fila para envio (fica registrado como bloqueado).
create or replace function private.zap_fila_bloqueia_ancora()
returns trigger language plpgsql security definer set search_path to '' as $function$
begin
  new.status := 'bloqueada';
  new.erro := 'numero_do_app_nao_envia';
  return new;
end $function$;

-- 2) O robô continua marcando que está conectado, mas não recebe nada para enviar.
create or replace function public.robo_pegar(p_chave text)
returns table(id bigint, phone text, texto text) language plpgsql security definer set search_path to '' as $function$
begin
  if not private.robo_ok(p_chave) then raise exception 'chave_robo_invalida'; end if;
  insert into private.segredos(nome, valor) values ('robo_visto', now()::text) on conflict (nome) do update set valor = excluded.valor;
  update public.zap_fila set status = 'vencida' where status in ('pendente','enviando') and criado < now() - interval '12 hours';
  return;
end $function$;

-- 3) O robô não responde ninguém (nem barbeiro, nem cliente) e não muda agendamento pelo WhatsApp.
create or replace function public.robo_resposta(p_chave text, p_numero text, p_texto text)
returns jsonb language plpgsql security definer set search_path to '' as $function$
begin
  if not private.robo_ok(p_chave) then raise exception 'chave_robo_invalida'; end if;
  return jsonb_build_object('ignorar', true, 'motivo', 'numero_do_app_nao_responde');
end $function$;
