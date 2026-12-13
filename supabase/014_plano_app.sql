-- 014: plano escolhido pela barbearia: Solo (1 barbeiro) ou Barbearia (até 4, R$ 15 por barbeiro a mais).
-- Não altera nenhum dado existente. Barbearias com preço fixo (preco_auto = false, como Space e teste) não mudam.
-- O plano fica em shops.config.plano_app. Sem plano salvo: 1 barbeiro = Solo, 2 ou mais = Barbearia.

create or replace function private.plano_da_loja(cfg jsonb)
returns text language sql immutable set search_path = '' as $$
  select case when cfg->>'plano_app' in ('solo', 'barbearia') then cfg->>'plano_app'
              when private.barbeiros_da_config(cfg) <= 1 then 'solo' else 'barbearia' end;
$$;

-- Barbearia nova: grava o plano escolhido no cadastro e cobra por ele.
create or replace function private.loja_nova_padrao()
returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare plano text; n int;
begin
  new.preco_auto := true;
  new.config := coalesce(new.config, '{}'::jsonb);
  n := private.barbeiros_da_config(new.config);
  plano := private.plano_da_loja(new.config);
  if plano = 'solo' and n > 1 then raise exception 'plano_solo'; end if;
  new.config := jsonb_set(new.config, '{plano_app}', to_jsonb(plano));
  new.mensalidade := public.preco_plano(case when plano = 'barbearia' then greatest(n, 2) else n end);
  return new;
end $function$;

-- Mudança na barbearia: o Solo não passa de 1 barbeiro; o preço segue o plano.
create or replace function private.preco_por_tamanho()
returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare plano text; n int;
begin
  -- o dono do app mudou o preço na mão: esse preço passa a ser fixo
  if new.mensalidade is distinct from old.mensalidade and new.config is not distinct from old.config then
    new.preco_auto := false; return new;
  end if;
  if new.preco_auto then
    n := private.barbeiros_da_config(new.config);
    plano := new.config->>'plano_app';
    if plano is null or plano not in ('solo', 'barbearia') then plano := private.plano_da_loja(old.config); end if;
    if plano = 'solo' and n > 1 then raise exception 'plano_solo'; end if;
    new.mensalidade := public.preco_plano(case when plano = 'barbearia' then greatest(n, 2) else n end);
  end if;
  return new;
end $function$;

-- O painel mostra o plano escolhido.
create or replace function public.meu_plano()
returns json language sql stable security definer set search_path to 'public' as $function$
  select json_build_object(
    'auto', s.preco_auto,
    'barbeiros', private.barbeiros_da_config(s.config),
    'plano', case when s.preco_auto then private.plano_da_loja(s.config) end,
    'mensal', s.mensalidade,
    'anual', round(s.mensalidade * coalesce((select valor::numeric from platform_config where chave='anual_meses_pagos'),10), 2),
    'nome', case when not s.preco_auto then 'Plano DreewSolution'
                 when private.plano_da_loja(s.config) = 'solo' then 'Plano Solo'
                 else 'Plano Barbearia' end)
  from shops s where s.owner = auth.uid();
$function$;
