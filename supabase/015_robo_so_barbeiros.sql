-- 015 · Robô manda só para barbeiros (pedido do Drew em 15/12/2026).
-- Fluxo: o cliente agenda sem abrir nada; o robô manda as informações do corte para o WhatsApp do
-- barbeiro daquela barbearia, com o link do painel; o barbeiro confirma no painel e o painel abre o
-- WhatsApp DELE com a confirmação pronta para o cliente.
-- O robô nunca manda nada para cliente, para o número pessoal do Drew nem para o próprio chip do app.
-- Substitui a trava da 012 (que bloqueava tudo). Nada é apagado.

-- 1) Na fila só entra mensagem para número de barbeiro cadastrado (ou WhatsApp da barbearia) de barbearia ativa.
--    No máximo 30 mensagens por hora para o mesmo barbeiro (proteção contra rajada).
create or replace function private.zap_fila_bloqueia_ancora()
returns trigger language plpgsql security definer set search_path to '' as $function$
declare n text := private.tel_zap(new.phone); app text;
begin
  select private.tel_zap(valor) into app from public.platform_config where chave = 'zap_numero_app';
  if n = '11940039508' then new.status := 'bloqueada'; new.erro := 'numero_pessoal_do_drew'; return new; end if;
  if coalesce(app,'') <> '' and n = app then new.status := 'bloqueada'; new.erro := 'numero_do_app_nao_recebe'; return new; end if;
  if not exists (
    select 1 from public.shops s
    where coalesce(s.status,'ativo') <> 'suspenso'
      and (private.mesmo_tel(n, private.tel_zap(s.config->>'whatsapp'))
        or exists (select 1 from jsonb_array_elements(coalesce(s.config->'barbers','[]'::jsonb)) b
                   where private.mesmo_tel(n, private.tel_zap(b->>'whatsapp'))))
  ) then
    new.status := 'bloqueada'; new.erro := 'robo_so_envia_para_barbeiros'; return new;
  end if;
  if (select count(*) from public.zap_fila z where private.tel_zap(z.phone) = n and z.criado > now() - interval '1 hour' and z.status in ('pendente','enviando','enviada')) >= 30 then
    new.status := 'bloqueada'; new.erro := 'limite_por_hora'; return new;
  end if;
  return new;
end $function$;

-- 2) O robô volta a pegar a fila (só o que passou pela trava acima). Pega de 5 em 5.
create or replace function public.robo_pegar(p_chave text)
returns table(id bigint, phone text, texto text) language plpgsql security definer set search_path to '' as $function$
begin
  if not private.robo_ok(p_chave) then raise exception 'chave_robo_invalida'; end if;
  insert into private.segredos(nome, valor) values ('robo_visto', now()::text) on conflict (nome) do update set valor = excluded.valor;
  -- Aviso com mais de 2 horas vence (o barbeiro nunca recebe aviso velho).
  update public.zap_fila set status = 'vencida' where status in ('pendente','enviando') and criado < now() - interval '2 hours';
  update public.zap_fila set status = 'pendente' where status = 'enviando' and pego < now() - interval '5 minutes';
  return query
    with c as (select z.id from public.zap_fila z where z.status = 'pendente' order by z.criado limit 5 for update skip locked)
    update public.zap_fila z set status = 'enviando', pego = now(), tentativas = coalesce(z.tentativas,0) + 1
      from c where z.id = c.id returning z.id, z.phone, z.texto;
end $function$;

-- 3) robo_resposta continua como na 012: o robô não responde ninguém.
