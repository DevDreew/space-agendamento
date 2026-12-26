-- 024: modo gratuito e teste de 10 dias. ESCRITA E NÃO APLICADA: só com o "aprovo" do Drew.
-- O que muda:
--   * barbearia NOVA nasce no Grátis (status 'gratis'): 1 barbeiro, agenda marcada à mão, sem pedido pelo link, sem mapa e sem WhatsApp.
--   * quando o cartão é autorizado no Mercado Pago, vira 'ativo' com 10 dias de teste. Pagando avulso, vira 'ativo' na hora.
--   * nenhuma barbearia que já existe muda: nenhum dado é alterado nem apagado por esta migração.
-- Ordem para publicar: 1) esta migração, 2) função cobranca, 3) o site.
begin;

alter table public.shops drop constraint shops_status_check;
alter table public.shops add constraint shops_status_check check (status in ('gratis','ativo','aviso','suspenso'));

-- Barbearia nova: grava o plano escolhido e começa no Grátis.
create or replace function private.loja_nova_padrao()
returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare plano text; n int;
begin
  new.preco_auto := true;
  new.status := 'gratis';
  new.vence := (now() at time zone 'America/Sao_Paulo')::date;
  new.config := coalesce(new.config, '{}'::jsonb);
  n := private.barbeiros_da_config(new.config);
  if n > 1 then raise exception 'plano_gratis'; end if;
  plano := private.plano_da_loja(new.config);
  new.config := jsonb_set(new.config, '{plano_app}', to_jsonb(plano));
  new.mensalidade := public.preco_plano(case when plano = 'barbearia' then 2 else n end);
  return new;
end $function$;

-- Grátis: 1 barbeiro. O resto segue igual à 014.
create or replace function private.preco_por_tamanho()
returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare plano text; n int;
begin
  if new.mensalidade is distinct from old.mensalidade and new.config is not distinct from old.config then
    new.preco_auto := false; return new;
  end if;
  n := private.barbeiros_da_config(new.config);
  if new.status = 'gratis' and n > 1 then raise exception 'plano_gratis'; end if;
  if new.preco_auto then
    plano := new.config->>'plano_app';
    if plano is null or plano not in ('solo', 'barbearia') then plano := private.plano_da_loja(old.config); end if;
    if plano = 'solo' and n > 1 then raise exception 'plano_solo'; end if;
    new.mensalidade := public.preco_plano(case when plano = 'barbearia' then greatest(n, 2) else n end);
  end if;
  return new;
end $function$;

-- Sair do Grátis: cartão autorizado dá 10 dias de teste. Quem começa no Pro (por cartão, pagamento ou liberado pelo dono do app)
-- ganha 30 dias em destaque no mapa. Só acontece uma vez, porque depois disso a barbearia não volta a 'gratis'.
create or replace function private.sai_do_gratis()
returns trigger language plpgsql security definer set search_path to '' as $function$
declare hoje date := (now() at time zone 'America/Sao_Paulo')::date;
begin
  if old.status <> 'gratis' then return new; end if;
  if new.status = 'gratis' and new.mp_assinatura_status = 'authorized' then
    new.status := 'ativo';
    new.vence := hoje + 10;
    new.aviso := null;
  end if;
  if new.status = 'ativo' and new.config->>'plano_app' = 'barbearia' then
    new.destaque_ate := greatest(coalesce(new.destaque_ate, hoje), hoje + 29);
  end if;
  return new;
end $function$;
revoke all on function private.sai_do_gratis() from public, anon, authenticated;
drop trigger if exists shops_sai_do_gratis on public.shops;
create trigger shops_sai_do_gratis before update of mp_assinatura_status, status on public.shops
  for each row execute function private.sai_do_gratis();

-- Pedido pelo link não entra em conta suspensa nem no Grátis. Marcar à mão no painel continua.
create or replace function private.bloqueia_suspensa()
returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare st text;
begin
  if new.status = 'pendente' then
    select status into st from shops where id = new.shop_id;
    if st = 'suspenso' then raise exception 'conta_suspensa'; end if;
    if st = 'gratis' and not coalesce(new.is_example, false) then raise exception 'plano_gratis'; end if;
  end if;
  return new;
end $function$;

-- Trocas pequenas em funções grandes: parte da versão que está no banco e para tudo se o trecho não for encontrado.
do $do$
declare r record; d text;
begin
  for r in select * from (values
    ('public.remarcar_pedido(uuid,date,integer)', $a$coalesce(s.status,'ativo') = 'suspenso'$a$, $a$coalesce(s.status,'ativo') in ('suspenso','gratis')$a$),
    ('public.busca_barbearias(double precision,double precision,double precision)', $a$s.status <> 'suspenso'$a$, $a$s.status not in ('suspenso','gratis')$a$),
    ('private.cobranca_diaria()', $a$s.status<>'suspenso'$a$, $a$s.status not in ('suspenso','gratis')$a$),
    ('public.admin_resumo()', $a$coalesce(status,'ativo')<>'suspenso'$a$, $a$coalesce(status,'ativo') not in ('suspenso','gratis')$a$),
    ('public.meu_plano()', $a$'Plano Barbearia'$a$, $a$'Plano Pro'$a$),
    -- no Grátis não sai aviso nem WhatsApp para o cliente quando o barbeiro muda um horário
    ('private.avisar_mudanca()', $a$  perform net.http_post($a$, $a$  if exists (select 1 from public.shops where id = new.shop_id and status = 'gratis') then return new; end if;
  perform net.http_post($a$)
  ) v(f, de, para) loop
    d := pg_get_functiondef(r.f::regprocedure);
    if position(r.de in d) = 0 then raise exception 'trecho nao encontrado em %', r.f; end if;
    execute replace(d, r.de, r.para);
  end loop;
end $do$;

commit;
