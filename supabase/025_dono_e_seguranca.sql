-- 025 · Painel do dono (custos, aviso geral, cadastro, manutenção, registro) e reforço de segurança
-- Só acrescenta. Não altera nem apaga dado de barbearia.

-- 1) Permissões que sobravam. As regras por barbearia (RLS) já barravam; agora nem a tentativa chega na tabela.
revoke all on public.vendas, public.produto_estoque from anon;
revoke execute on function public.admin_robo_ligar(), public.admin_robo_desligar(), public.admin_robo_parear(text), public.admin_salvar_zap(text,text,text),
  public.admin_status_robo(), public.admin_status_zap(), public.admin_testar_zap(text), public.clientes_com_conta() from public, anon;
grant execute on function public.admin_robo_ligar(), public.admin_robo_desligar(), public.admin_robo_parear(text), public.admin_salvar_zap(text,text,text),
  public.admin_status_robo(), public.admin_status_zap(), public.admin_testar_zap(text), public.clientes_com_conta() to authenticated;

-- 2) Check-in pelo telefone não devolve mais o código que cancela ou remarca o horário.
create or replace function public.fazer_checkin(p_slug text, p_token uuid default null, p_phone text default null)
returns jsonb language plpgsql security definer set search_path to 'public' as $function$
declare s shops; r bookings; hoje date := (now() at time zone 'America/Sao_Paulo')::date; ph text := regexp_replace(coalesce(p_phone,''), '\D', '', 'g');
begin
  select * into s from shops where slug = p_slug; if not found then raise exception 'barbearia_nao_encontrada'; end if;
  select * into r from bookings b where b.shop_id = s.id and b.day = hoje and b.status in ('pendente','confirmado')
    and ((p_token is not null and b.manage_token = p_token) or (p_token is null and length(ph) between 10 and 11 and b.client_phone = ph))
    order by abs(b.start_min - (extract(hour from now() at time zone 'America/Sao_Paulo')*60 + extract(minute from now() at time zone 'America/Sao_Paulo'))) limit 1;
  if not found then return jsonb_build_object('ok', false); end if;
  if r.chegou_em is null then update bookings set chegou_em = now() where bookings.id = r.id; end if;
  return jsonb_build_object('ok', true, 'nome', split_part(r.client_name,' ',1), 'hora', r.start_min, 'servico', r.svc_name)
    || case when p_token is not null then jsonb_build_object('token', r.manage_token) else '{}'::jsonb end;
end $function$;

-- 3) Registro do que o dono do app fez
create table if not exists public.admin_log(
  id bigint generated always as identity primary key, em timestamptz not null default now(),
  quem uuid, acao text not null, shop_id uuid, loja text);
alter table public.admin_log enable row level security;
revoke all on public.admin_log from public, anon, authenticated;
create index if not exists admin_log_em on public.admin_log(em desc);

create or replace function private.log_loja() returns trigger language plpgsql security definer set search_path to '' as $$
declare a text[] := '{}';
begin
  begin
    if not public.eh_admin() then return null; end if;
    if new.status is distinct from old.status then a := a || case new.status when 'suspenso' then 'Suspendeu' when 'ativo' then 'Deixou ativa' when 'aviso' then 'Colocou em aviso' else 'Passou para o Grátis' end; end if;
    if new.mensalidade is distinct from old.mensalidade then a := a || format('Mensalidade de R$ %s para R$ %s', old.mensalidade, new.mensalidade); end if;
    if new.vence is distinct from old.vence then a := a || format('Vencimento para %s', to_char(new.vence,'DD/MM/YYYY')); end if;
    if new.verificada is distinct from old.verificada then a := a || case when new.verificada then 'Deu o selo de verificada' else 'Tirou o selo de verificada' end; end if;
    if new.destaque_ate is distinct from old.destaque_ate then a := a || 'Mudou o destaque'::text; end if;
    if new.aviso is distinct from old.aviso and coalesce(new.aviso,'') <> '' then a := a || 'Enviou aviso'::text; end if;
    if array_length(a,1) is not null then insert into public.admin_log(quem, acao, shop_id, loja) values (auth.uid(), array_to_string(a,'. '), new.id, new.name); end if;
  exception when others then null; -- o registro nunca pode impedir a ação
  end;
  return null;
end $$;
revoke all on function private.log_loja() from public, anon, authenticated;
drop trigger if exists shops_log_dono on public.shops;
create trigger shops_log_dono after update on public.shops for each row execute function private.log_loja();

-- 4) Controle do app
create or replace function private.cfg(p text, d text) returns text language sql stable security definer set search_path to '' as $$
  select coalesce((select valor from public.platform_config where chave = p), d) $$;
revoke all on function private.cfg(text,text) from public, anon, authenticated;

create or replace function public.admin_app_ler() returns jsonb language plpgsql stable security definer set search_path to '' as $$
begin
  if not public.eh_admin() then raise exception 'sem_permissao'; end if;
  return jsonb_build_object('custos', private.cfg('custos','[]')::jsonb, 'aviso', private.cfg('aviso_geral',''),
    'cadastro', private.cfg('cadastro_aberto','1') = '1', 'manutencao', private.cfg('manutencao','0') = '1',
    'log', coalesce((select jsonb_agg(jsonb_build_object('em',x.em,'acao',x.acao,'loja',x.loja) order by x.em desc) from (select * from public.admin_log order by em desc limit 30) x),'[]'::jsonb));
end $$;
revoke all on function public.admin_app_ler() from public, anon; grant execute on function public.admin_app_ler() to authenticated;

create or replace function public.admin_app_salvar(p_chave text, p_valor jsonb) returns void language plpgsql security definer set search_path to '' as $$
declare v text; k text; t text;
begin
  if not public.eh_admin() then raise exception 'sem_permissao'; end if;
  if p_chave = 'custos' then
    if jsonb_typeof(p_valor) <> 'array' or jsonb_array_length(p_valor) > 40 then raise exception 'valor_invalido'; end if;
    select coalesce(jsonb_agg(jsonb_build_object('n', left(btrim(x->>'n'),60), 'v', round((x->>'v')::numeric,2))),'[]'::jsonb)::text into v
      from jsonb_array_elements(p_valor) x where btrim(coalesce(x->>'n','')) <> '' and (x->>'v')::numeric between 0 and 1000000;
    k := 'custos'; t := 'Mudou os custos do app';
  elsif p_chave = 'aviso' then
    v := left(btrim(coalesce(p_valor #>> '{}','')),240); k := 'aviso_geral'; t := case when v = '' then 'Tirou o aviso geral' else 'Publicou aviso para todas as barbearias' end;
  elsif p_chave in ('cadastro','manutencao') and jsonb_typeof(p_valor) = 'boolean' then
    v := case when p_valor = 'true'::jsonb then '1' else '0' end; k := case p_chave when 'cadastro' then 'cadastro_aberto' else 'manutencao' end;
    t := (case when v = '1' then 'Ligou ' else 'Desligou ' end) || case p_chave when 'cadastro' then 'o cadastro de barbearias novas' else 'o modo manutenção' end;
  else raise exception 'valor_invalido'; end if;
  insert into public.platform_config(chave, valor) values (k, v) on conflict (chave) do update set valor = excluded.valor;
  insert into public.admin_log(quem, acao) values (auth.uid(), t);
end $$;
revoke all on function public.admin_app_salvar(text,jsonb) from public, anon; grant execute on function public.admin_app_salvar(text,jsonb) to authenticated;

-- o que qualquer tela precisa saber; o aviso geral só para quem está logado
create or replace function public.app_estado() returns jsonb language sql stable security definer set search_path to '' as $$
  select jsonb_build_object('cadastro', private.cfg('cadastro_aberto','1') = '1', 'manutencao', private.cfg('manutencao','0') = '1',
    'aviso', case when auth.uid() is null then '' else private.cfg('aviso_geral','') end) $$;
revoke all on function public.app_estado() from public; grant execute on function public.app_estado() to anon, authenticated;

-- 5) Manutenção segura só o pedido do cliente (sem login); o barbeiro continua marcando no painel
create or replace function private.trava_manutencao() returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if new.status = 'pendente' and auth.uid() is null and coalesce(auth.role(),'') = 'anon' and private.cfg('manutencao','0') = '1' then raise exception 'manutencao'; end if;
  return new;
end $$;
revoke all on function private.trava_manutencao() from public, anon, authenticated;
drop trigger if exists bookings_manutencao on public.bookings;
create trigger bookings_manutencao before insert on public.bookings for each row execute function private.trava_manutencao();

-- 6) Cadastro fechado, e endereços que poderiam se passar pelo app ficam reservados
create or replace function private.trava_cadastro() returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if public.eh_admin() then return new; end if;
  if lower(new.slug) in ('termos','privacidade','seguranca','suporte','ajuda','contato','login','entrar','conta','pagamento','pagar','pix','meta','whatsapp','oficial','dreew','dreewsolution','lib','index') then raise exception 'endereco_em_uso'; end if;
  if private.cfg('cadastro_aberto','1') <> '1' then raise exception 'cadastro_fechado'; end if;
  return new;
end $$;
revoke all on function private.trava_cadastro() from public, anon, authenticated;
drop trigger if exists shops_cadastro on public.shops;
create trigger shops_cadastro before insert on public.shops for each row execute function private.trava_cadastro();
