-- 011 · Robô de WhatsApp: número do app só como âncora e resposta do barbeiro sempre no pedido certo.
-- PROPOSTA: ainda NÃO aplicada no banco. Aplicar só com a aprovação do Drew.
--
-- 1) zap_fila_bloqueia_ancora: o número pessoal do Drew (11940039508) passa a ser bloqueado sempre,
--    inclusive na mensagem de teste. Hoje a mensagem "WhatsApp automático ligado" passa para ele.
--    O número do app continua recebendo só o próprio teste de ligação.
-- 2) robo_resposta: quando o barbeiro manda "SIM/NÃO + código", procura o código só entre os pedidos
--    desse barbeiro. Hoje procura em todas as barbearias; se o código já foi reaproveitado por um pedido
--    pendente de outra barbearia, o "NÃO A2XK" para cancelar um horário confirmado era ignorado.
--    O resto da função fica igual.

create or replace function private.zap_fila_bloqueia_ancora()
returns trigger language plpgsql security definer set search_path to '' as $function$
declare n text := regexp_replace(coalesce(new.phone,''), '\D', '', 'g'); app text;
begin
  if length(n) >= 12 and left(n,2) = '55' then n := substr(n,3); end if;
  select regexp_replace(coalesce(valor,''), '\D', '', 'g') into app from public.platform_config where chave = 'zap_numero_app';
  if length(coalesce(app,'')) >= 12 and left(app,2) = '55' then app := substr(app,3); end if;
  -- O WhatsApp pessoal do Drew nunca recebe mensagem do robô, nem teste.
  if n = '11940039508' then new.status := 'bloqueada'; return new; end if;
  -- O número do app é só âncora: só recebe o próprio teste de ligação.
  if coalesce(app,'') <> '' and n = app and coalesce(new.texto,'') not like '%WhatsApp automático ligado%' then
    new.status := 'bloqueada';
  end if;
  return new;
end $function$;

create or replace function public.robo_resposta(p_chave text, p_numero text, p_texto text)
returns jsonb language plpgsql security definer set search_path to '' as $function$
declare m text[]; acao text; cod text; b public.bookings; s public.shops; num text; nome text; hr text; det text; n int;
  agora timestamp := (now() at time zone 'America/Sao_Paulo'); lista text;
begin
  if not private.robo_ok(p_chave) then raise exception 'chave_robo_invalida'; end if;
  m := regexp_match(upper(btrim(coalesce(p_texto,''))), '^(SIM|S|OK|ACEITO|ACEITAR|CONFIRMAR|CONFIRMO|N[AÃ]O|N|RECUSAR|RECUSO|CANCELAR|CANCELA|CANCELO)([\s:#-]+([A-Z0-9]{4}))?[\s.!]*$');
  if m is null then return jsonb_build_object('ignorar', true); end if;
  acao := case when m[1] in ('SIM','S','OK','ACEITO','ACEITAR','CONFIRMAR','CONFIRMO') then 'confirmar' else 'recusar' end; cod := m[3];
  num := regexp_replace(coalesce(p_numero,''), '\D', '', 'g'); if length(num) >= 12 and left(num,2) = '55' then num := substr(num,3); end if;

  if cod is not null then
    -- MUDANÇA: o código é procurado só entre os pedidos do barbeiro que respondeu.
    select x.* into b from public.bookings x join public.shops sx on sx.id = x.shop_id
      where x.codigo = cod and private.mesmo_tel(num, private.tel_do_barbeiro(sx, x.barber_id))
      order by (x.status = 'pendente') desc, (x.status = 'confirmado') desc, x.created_at desc limit 1;
    if b.id is null then
      if exists (select 1 from public.bookings where codigo = cod) then
        return jsonb_build_object('ignorar', true, 'motivo', 'numero_nao_e_do_barbeiro');
      end if;
      return jsonb_build_object('ignorar', true, 'motivo', 'codigo_desconhecido');
    end if;
    select * into s from public.shops where id = b.shop_id;
  else
    -- Só "SIM" ou "NÃO": vale quando o barbeiro tem um único pedido aguardando.
    select count(*), string_agg(split_part(coalesce(x.client_name,'Cliente'),' ',1) || ', ' || to_char(x.day,'DD/MM') || ' às ' || lpad((x.start_min/60)::text,2,'0') || ':' || lpad((x.start_min%60)::text,2,'0') || ' → responda SIM ' || x.codigo, chr(10) order by x.day, x.start_min)
      into n, lista
      from public.bookings x join public.shops sx on sx.id = x.shop_id
      where x.status = 'pendente' and x.day >= agora::date and private.mesmo_tel(num, private.tel_do_barbeiro(sx, x.barber_id));
    if n = 0 then
      -- Cliente respondendo "sim" à confirmação, ou qualquer número que não é de barbeiro: o robô fica quieto.
      if not exists (select 1 from public.shops sx, jsonb_array_elements(coalesce(sx.config->'barbers','[]'::jsonb)) bx
                     where private.mesmo_tel(num, private.tel_zap(coalesce(nullif(bx->>'whatsapp',''), sx.config->>'whatsapp','')))) then
        return jsonb_build_object('ignorar', true, 'motivo', 'nao_e_barbeiro');
      end if;
      return jsonb_build_object('resposta', 'Você não tem nenhum pedido aguardando resposta agora.');
    elsif n > 1 then
      return jsonb_build_object('resposta', 'Você tem ' || n || ' pedidos aguardando. Responda em cima da mensagem do pedido, ou mande SIM com o código:' || chr(10) || chr(10) || lista);
    end if;
    select x.* into b from public.bookings x join public.shops sx on sx.id = x.shop_id
      where x.status = 'pendente' and x.day >= agora::date and private.mesmo_tel(num, private.tel_do_barbeiro(sx, x.barber_id)) limit 1;
    select * into s from public.shops where id = b.shop_id;
    cod := b.codigo;
  end if;

  nome := coalesce(b.client_name,'Cliente');
  hr := to_char(b.day,'DD/MM') || ' às ' || lpad((b.start_min/60)::text,2,'0') || ':' || lpad((b.start_min%60)::text,2,'0');
  det := 'Cliente: ' || nome || chr(10) || 'WhatsApp: ' || regexp_replace(coalesce(b.client_phone,''), '^(\d{2})(\d{5})(\d{4})$', '(\1) \2-\3') || chr(10)
    || 'Serviço: ' || coalesce(b.svc_name,'') || chr(10) || 'Data: ' || to_char(b.day,'DD/MM/YYYY') || chr(10)
    || 'Horário: ' || lpad((b.start_min/60)::text,2,'0') || ':' || lpad((b.start_min%60)::text,2,'0') || ' às '
    || lpad(((b.start_min+b.dur)/60)::text,2,'0') || ':' || lpad(((b.start_min+b.dur)%60)::text,2,'0') || chr(10)
    || 'Barbeiro: ' || coalesce((select x->>'name' from jsonb_array_elements(coalesce(s.config->'barbers','[]'::jsonb)) x where x->>'id' = b.barber_id), '');
  perform set_config('dreew.origem', 'whatsapp', true);

  if b.status = 'confirmado' and acao = 'recusar'
     and (b.day > agora::date or (b.day = agora::date and b.start_min > extract(hour from agora)*60 + extract(minute from agora))) then
    update public.bookings set status = 'cancelado', cancelado_por = 'barbeiro' where id = b.id and status = 'confirmado';
    return jsonb_build_object('resposta', '🚫 *Horário cancelado*' || chr(10) || chr(10) || det || chr(10) || chr(10) || 'O horário ficou livre e o cliente foi avisado.', 'acao', 'cancelado');
  end if;
  if b.status <> 'pendente' then
    return jsonb_build_object('resposta', 'O pedido de ' || split_part(nome,' ',1) || ' (' || hr || ') já estava ' || b.status || '. Nada foi enviado de novo.');
  end if;
  if acao = 'confirmar' then
    update public.bookings set status = 'confirmado', confirmado_por = 'whatsapp', confirmado_em = now() where id = b.id and status = 'pendente';
    return jsonb_build_object('resposta', '✅ *Agendamento confirmado*' || chr(10) || chr(10) || det || chr(10) || chr(10) || 'O cliente já recebeu a confirmação no WhatsApp dele.' || chr(10) || 'Se precisar cancelar depois, responda *NÃO ' || cod || '*.', 'acao', 'confirmado');
  else
    update public.bookings set status = 'recusado', recusado_em = now() where id = b.id and status = 'pendente';
    return jsonb_build_object('resposta', '❌ *Pedido recusado*' || chr(10) || chr(10) || det || chr(10) || chr(10) || 'O horário ficou livre e o cliente foi avisado para escolher outro.', 'acao', 'recusado');
  end if;
end $function$;
