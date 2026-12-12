-- 012 · Robô de WhatsApp anti-spam: o número do app só conversa com barbeiros.
-- PROPOSTA: ainda NÃO aplicada no banco. Aplicar só com a aprovação do Drew.
-- 1) O barbeiro responde CONFIRMAR ou CANCELAR (continua aceitando SIM, NÃO, OK, ACEITO, RECUSAR etc.).
-- 2) O robô NUNCA escreve para o cliente. Depois do CONFIRMAR/CANCELAR, ele devolve ao barbeiro um link
--    wa.me com a mensagem pronta: o barbeiro toca e envia do WhatsApp DELE para o cliente.
-- 3) Trava no banco: só entra na fila e só sai para o robô mensagem para barbeiro (cliente fica bloqueado).
-- (a regra de leitura do código é a mesma da 011).

-- 3) Trava no banco: o número do app só manda mensagem para WhatsApp de barbeiro ou de barbearia.
create or replace function private.e_barbeiro(t text) returns boolean
language sql stable set search_path to '' as $f$
  select exists (select 1 from public.shops sx
    where private.mesmo_tel(private.tel_zap(t), private.tel_zap(sx.config->>'whatsapp'))
       or exists (select 1 from jsonb_array_elements(coalesce(sx.config->'barbers','[]'::jsonb)) bx
                  where private.mesmo_tel(private.tel_zap(t), private.tel_zap(bx->>'whatsapp'))))
$f$;
revoke all on function private.e_barbeiro(text) from public, anon, authenticated;

-- Ao entrar na fila: bloqueia o número pessoal do Drew, o próprio número do app (menos o teste de ligação)
-- e qualquer número que não seja de barbeiro/barbearia (ou seja, clientes).
create or replace function private.zap_fila_bloqueia_ancora()
returns trigger language plpgsql security definer set search_path to '' as $function$
declare n text := private.tel_zap(new.phone); app text;
begin
  select private.tel_zap(valor) into app from public.platform_config where chave = 'zap_numero_app';
  if n = '11940039508' then new.status := 'bloqueada'; new.erro := 'numero_pessoal'; return new; end if;
  if coalesce(app,'') <> '' and n = app then
    if coalesce(new.texto,'') not like '%WhatsApp automático ligado%' then new.status := 'bloqueada'; new.erro := 'numero_do_app'; end if;
    return new;
  end if;
  if not private.e_barbeiro(n) then new.status := 'bloqueada'; new.erro := 'so_barbeiro'; end if;
  return new;
end $function$;

-- Na hora de entregar ao robô: só sai o que é para barbeiro (ou o teste para o número do app).
-- O que ficou na fila para cliente não é apagado: não sai e vence sozinho em 12 h, como hoje.
create or replace function public.robo_pegar(p_chave text)
returns table(id bigint, phone text, texto text) language plpgsql security definer set search_path to '' as $function$
declare app text;
begin
  if not private.robo_ok(p_chave) then raise exception 'chave_robo_invalida'; end if;
  insert into private.segredos(nome, valor) values ('robo_visto', now()::text) on conflict (nome) do update set valor = excluded.valor;
  update public.zap_fila set status = 'vencida' where status in ('pendente','enviando') and criado < now() - interval '12 hours';
  select private.tel_zap(valor) into app from public.platform_config where chave = 'zap_numero_app';
  return query
    update public.zap_fila f set status = 'enviando', tentativas = f.tentativas + 1, pego = now()
    where f.id in (select z.id from public.zap_fila z
                   where (z.status = 'pendente' or (z.status = 'enviando' and z.pego < now() - interval '2 minutes')) and z.tentativas < 5
                     and private.tel_zap(z.phone) <> '11940039508'
                     and (private.e_barbeiro(z.phone)
                          or (coalesce(app,'') <> '' and private.tel_zap(z.phone) = app and z.texto like '%WhatsApp automático ligado%'))
                   order by z.criado limit 10 for update skip locked)
    returning f.id, f.phone, f.texto;
end $function$;

-- Codifica texto para usar dentro de um link (wa.me/...?text=).
create or replace function private.url_cod(t text) returns text
language sql immutable set search_path to '' as $f$
  select coalesce(string_agg(case when ch ~ '^[A-Za-z0-9_.~-]$' then ch
    else (select string_agg('%' || upper(lpad(to_hex(get_byte(convert_to(ch,'UTF8'), i)), 2, '0')), '' order by i)
          from generate_series(0, octet_length(convert_to(ch,'UTF8')) - 1) i) end, '' order by n), '')
  from regexp_split_to_table(coalesce(t,''), '') with ordinality as x(ch, n)
$f$;
revoke all on function private.url_cod(text) from public, anon, authenticated;

-- Texto que o robô devolve ao barbeiro com o link para ele mesmo avisar o cliente.
create or replace function private.robo_aviso_cli(tc text, msg text) returns text
language sql immutable set search_path to '' as $f$
  select case when tc is null then chr(10) || chr(10) || 'O cliente vê a resposta no app.'
    else chr(10) || chr(10) || '👉 *Avise o cliente pelo seu WhatsApp:* toque no link e depois em enviar.' || chr(10)
      || 'https://wa.me/' || tc || '?text=' || private.url_cod(msg) end
$f$;
revoke all on function private.robo_aviso_cli(text, text) from public, anon, authenticated;

create or replace function public.robo_resposta(p_chave text, p_numero text, p_texto text)
returns jsonb language plpgsql security definer set search_path to '' as $function$
declare m text[]; acao text; cod text; b public.bookings; s public.shops; num text; nome text; hr text; det text; n int;
  nb text; tc text; hh text; msg text; avisa text;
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
    select count(*), string_agg(split_part(coalesce(x.client_name,'Cliente'),' ',1) || ', ' || to_char(x.day,'DD/MM') || ' às ' || lpad((x.start_min/60)::text,2,'0') || ':' || lpad((x.start_min%60)::text,2,'0') || ' → responda CONFIRMAR ' || x.codigo, chr(10) order by x.day, x.start_min)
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
      return jsonb_build_object('resposta', 'Você tem ' || n || ' pedidos aguardando. Responda em cima da mensagem do pedido, ou mande CONFIRMAR com o código:' || chr(10) || chr(10) || lista);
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
  nb := coalesce((select x->>'name' from jsonb_array_elements(coalesce(s.config->'barbers','[]'::jsonb)) x where x->>'id' = b.barber_id), '');
  hh := lpad((b.start_min/60)::text,2,'0') || ':' || lpad((b.start_min%60)::text,2,'0');
  -- telefone do cliente no formato do wa.me (55 + DDD + número)
  tc := regexp_replace(coalesce(b.client_phone,''), '\D', '', 'g');
  if length(tc) in (10,11) then tc := '55' || tc; end if;
  if length(tc) not in (12,13) then tc := null; end if;
  perform set_config('dreew.origem', 'whatsapp', true);

  if b.status = 'confirmado' and acao = 'recusar'
     and (b.day > agora::date or (b.day = agora::date and b.start_min > extract(hour from agora)*60 + extract(minute from agora))) then
    update public.bookings set status = 'cancelado', cancelado_por = 'barbeiro' where id = b.id and status = 'confirmado';
    return jsonb_build_object('resposta', '🚫 *Horário cancelado*' || chr(10) || chr(10) || det || chr(10) || chr(10) || 'O horário ficou livre.' || private.robo_aviso_cli(tc, 'Oi, ' || split_part(nome,' ',1) || '! Precisei cancelar seu horário de ' || to_char(b.day,'DD/MM') || ' às ' || hh || '. Pode marcar outro aqui: https://dreewsolution.vercel.app/' || s.slug), 'acao', 'cancelado');
  end if;
  if b.status <> 'pendente' then
    return jsonb_build_object('resposta', 'O pedido de ' || split_part(nome,' ',1) || ' (' || hr || ') já estava ' || b.status || '. Nada foi enviado de novo.');
  end if;
  if acao = 'confirmar' then
    update public.bookings set status = 'confirmado', confirmado_por = 'whatsapp', confirmado_em = now() where id = b.id and status = 'pendente';
    return jsonb_build_object('resposta', '✅ *Agendamento confirmado*' || chr(10) || chr(10) || det || private.robo_aviso_cli(tc, '✅ *Horário confirmado · ' || s.name || '*' || chr(10) || chr(10) || 'Olá, ' || split_part(nome,' ',1) || '! Te espero:' || chr(10) || chr(10)
      || '💈 Serviço: ' || coalesce(b.svc_name,'') || chr(10) || '📅 Data: ' || to_char(b.day,'DD/MM/YYYY') || chr(10) || '⏰ Horário: ' || hh || chr(10) || '🧔 Barbeiro: ' || nb
      || coalesce(chr(10) || '📍 Endereço: ' || nullif(s.config->>'address',''), '') || chr(10) || chr(10) || 'Se não puder vir, é só avisar por aqui.')
      || chr(10) || chr(10) || 'Se precisar cancelar depois, responda *CANCELAR ' || cod || '*.', 'acao', 'confirmado');
  else
    update public.bookings set status = 'recusado', recusado_em = now() where id = b.id and status = 'pendente';
    return jsonb_build_object('resposta', '❌ *Pedido recusado*' || chr(10) || chr(10) || det || chr(10) || chr(10) || 'O horário ficou livre.' || private.robo_aviso_cli(tc, 'Oi, ' || split_part(nome,' ',1) || '! Infelizmente não consigo te atender ' || to_char(b.day,'DD/MM') || ' às ' || hh || '. Pode escolher outro horário aqui: https://dreewsolution.vercel.app/' || s.slug), 'acao', 'recusado');
  end if;
end $function$;
