# WhatsApp oficial Meta — roteiro de publicação

Estado em 15/12/2026 (fim do dia): migração 016 aplicada, segredos cadastrados no Supabase,
Edge Functions `notificar` (v31) e `meta-whatsapp-webhook` (v1) publicadas **desligadas**,
webhook verificado na Meta com o campo `messages` assinado. Front novo ainda **não publicado**
(branch `meta-whatsapp`). Não ligue nenhuma flag antes dos templates aprovados.

Pendente: aprovação dos 3 templates, publicar o app na Meta (modo ativo) e o teste controlado (etapa 9).

## O que já foi submetido à Meta

- `novo_agendamento_barbeiro` — em análise.
  - Variáveis: cliente, serviço, data, horário, telefone.
  - Botões rápidos: Confirmar e Recusar.
- `agendamento_confirmado_cliente` — em análise.
  - Variáveis: cliente, barbearia, serviço, data, horário.
  - Botão dinâmico “Remarcar horário”, base `https://dreewsolution.vercel.app/`.
- `agendamento_cancelado_cliente_v` — Utilidade, em análise.
  - Variáveis: cliente, barbearia, serviço, data, horário.
  - Botão dinâmico “Remarcar horário”, base `https://dreewsolution.vercel.app/`.
  - A versão anterior `agendamento_cancelado_cliente`, listada como Marketing, não deve ser usada.

## 1. Template de cancelamento

O template `agendamento_cancelado_cliente_v` já foi criado como **Utilidade**
e enviado para análise, com cabeçalho `Agendamento cancelado`, corpo direto
informando que o agendamento não foi confirmado e que o horário não ficou
reservado, rodapé `DreewSolution • aviso automático`, botão dinâmico
`Remarcar horário` e validade de 12 horas.

Como ele foi criado com botão, use
`META_WHATSAPP_CLIENT_CANCELLED_TEMPLATE_HAS_BUTTON=true` somente depois da
aprovação. Não use a versão anterior listada como Marketing.

## 2. Aguardar as aprovações

Só marque a flag de um template como `true` depois que ele aparecer aprovado/ativo
na Meta. Template em análise ou recusado continua com a flag `false`.

## 3. Conferir o banco ao vivo antes da migração

Não aplique a migração 016 sem conferir o schema real. Consultas de leitura:

```sql
select table_name, column_name, data_type
from information_schema.columns
where table_schema = 'public'
  and table_name in ('bookings','shops','zap_fila')
order by table_name, ordinal_position;

select trigger_name, event_manipulation, action_timing, action_statement
from information_schema.triggers
where event_object_schema = 'public'
  and event_object_table = 'bookings';

select proname, pg_get_function_identity_arguments(oid) as argumentos
from pg_proc
where pronamespace = 'public'::regnamespace
  and proname in (
    'pedir_horario','meus_pedidos','cancelar_pedido',
    'segredos_notificacao','robo_pegar','robo_resposta'
  )
order by proname;
```

Conferido ao vivo em 15/12/2026, somente leitura, no projeto correto
`agendamento de espaço` (não usar o projeto `MeuSistema`):

- `shops.status` existe.
- `bookings.manage_token`, `cancelado_por`, `motivo` e `lembrete_enviado` existem.
- `bookings_avisar` dispara AFTER INSERT e AFTER UPDATE, está ligado e chama
  `private.avisar_mudanca`.
- `private.avisar_mudanca` contém o endereço `/functions/v1/notificar`.
- Existem em `public`: `pedir_horario`, `meus_pedidos`, `cancelar_pedido`,
  `segredos_notificacao`, `robo_pegar` e `robo_resposta`.
- `zap_fila` tinha apenas 7 `cancelada` e 42 `enviada`; nenhuma `pendente` ou
  `enviando` no momento da conferência.
- A Edge Function `notificar` ao vivo tinha sido publicada havia cerca de 15 horas,
  com 3 chamadas e nenhum erro; o começo do código e `ENVIA_ZAP = false`
  batiam com a versão do repositório conferida.

Ainda confirmar principalmente:

- `shops.status` existe.
- `bookings.manage_token`, `cancelado_por`, `motivo` e `lembrete_enviado` existem.
- O gatilho de `bookings` chama a Edge Function `notificar` em INSERT e UPDATE,
  incluindo mudança de `day`/`start_min` e volta para `pendente` na remarcação.
- A versão da função `notificar` no ar é igual ou compatível com a do repositório.
  Se estiver diferente, baixar e comparar antes de publicar a nova.
- Não há avisos antigos pendentes em `zap_fila` que possam sair duplicados ao trocar
  o caminho. Não apague nada sem aprovação; se precisar, cancele/marcar vencida com
  uma ação separada e aprovada.

## 4. Aplicar a migração preparada

Aplicada em 2026-12-15 no projeto correto (`space-agendamento`), com aprovação
do Drew, pelo Claude dele. O relatório de verificação mostrou as 5 colunas e
5 funções criadas, tabelas novas com RLS e sem acesso de anon/authenticated,
contagens inalteradas (3 barbearias, 79 agendamentos, 49 linhas em `zap_fila`),
nenhum aviso antigo pendente/enviando e tabelas novas vazias. Não reaplicar sem
necessidade. Ela cria opt-in, registro/dedupe de envios, teto de 30/hora por
telefone, eventos do webhook, remarcação pelo `manage_token` e decisão
idempotente, sem apagar dados.

## 5. Cadastrar segredos no Supabase

A arquitetura usa Supabase Edge Functions. O token que está na Vercel não é usado
por esse código; cadastre o mesmo token como segredo do Supabase, sem colar em chat,
foto, arquivo ou commit.

Nomes esperados:

```text
META_WHATSAPP_ENABLED=false
META_WHATSAPP_ACCESS_TOKEN=<token permanente, só no painel de segredos>
META_WHATSAPP_PHONE_NUMBER_ID=1474428482425185
META_WHATSAPP_APP_SECRET=<segredo do app Meta, só no painel de segredos>
META_WHATSAPP_VERIFY_TOKEN=<texto secreto escolhido para o webhook>
META_WHATSAPP_BARBER_TEMPLATE_APPROVED=false
META_WHATSAPP_CLIENT_CONFIRMED_TEMPLATE_APPROVED=false
META_WHATSAPP_CLIENT_CANCELLED_TEMPLATE_APPROVED=false
META_WHATSAPP_CLIENT_CANCELLED_TEMPLATE_HAS_BUTTON=false
META_GRAPH_VERSION=v22.0
```

IDs não secretos conhecidos: phone number ID `1474428482425185`,
WABA `1180413261563356`, app ID `1799898797766745`.

## 6. Publicar as Edge Functions ainda desligadas

Publicar `notificar` atualizada e a nova `meta-whatsapp-webhook`.
O webhook precisa ser publicado sem verificação JWT do Supabase, porque quem
autentica a Meta é a assinatura `X-Hub-Signature-256`:

```bash
supabase functions deploy notificar
supabase functions deploy meta-whatsapp-webhook --no-verify-jwt
```

URL do webhook:

```text
https://yxfhlmgxgyystthnfhfd.supabase.co/functions/v1/meta-whatsapp-webhook
```

## 7. Configurar o webhook na Meta

No app Meta DreewSolution, configurar WhatsApp Webhooks com a URL acima e o mesmo
`META_WHATSAPP_VERIFY_TOKEN` cadastrado no Supabase. Assinar o campo de mensagens
(`messages`). Não compartilhe o verify token nem o app secret em chat/foto.

## 8. Publicar o front

O front fica em `dev/src/js/`. Antes de publicar:

1. Instalar as dependências já previstas em `dev/tools` pelo caminho normal do projeto.
2. Rodar `python3 dev/build.py --real`, que para com erro se o código tiver falha de sintaxe.
3. Rodar `node --test dev/tools/meta-whatsapp-front.test.mjs` e `python3 dev/tools/todos.py`.
4. Conferir `sw.js`/cache conforme o estado real do repositório no momento da publicação.
6. Só então commit/push com aprovação.

O front novo tolera ser publicado antes da migração: se
`registrar_opt_in_whatsapp` ainda não existir, o pedido entra e só o opt-in não grava.
Mesmo assim, a ordem recomendada é migração antes do front.

## 9. Teste controlado

Use uma barbearia de teste, um barbeiro de teste e um cliente de teste que marcou
o opt-in. Não use cliente real no primeiro teste.

1. Ligue `META_WHATSAPP_ENABLED=true` mantendo as flags de template em `false`.
   Confirme que nada muda e o push continua funcionando.
2. Com `novo_agendamento_barbeiro` aprovado, ligue só
   `META_WHATSAPP_BARBER_TEMPLATE_APPROVED=true`.
3. Faça um agendamento de teste com opt-in do cliente marcado.
4. Confira se o barbeiro recebe um único template e se não chega duplicado pelo
   robô local/Z-API.
5. Toque em Confirmar. O booking deve virar `confirmado` uma única vez.
6. Repita o toque/replay se possível: não deve mudar de novo nem duplicar aviso.
7. Com `agendamento_confirmado_cliente` aprovado, ligue a flag dele e repita o teste.
8. Abra o botão Remarcar horário: deve abrir a barbearia certa em “Meus horários”.
   Remarque e confira que é o mesmo agendamento, agora pendente, sem duplicar.
9. Faça outro pedido e toque em Recusar.
10. Só ligue a flag de cancelamento depois que
    `agendamento_cancelado_cliente_v` estiver aprovado.
11. Teste também cliente sem opt-in: ele não deve receber WhatsApp oficial.
12. Teste barbeiro com opt-in desmarcado: ele não deve receber template Meta.

## 10. Desligar rápido se algo der errado

Volte `META_WHATSAPP_ENABLED=false` nos segredos do Supabase e publique/reinicie as
funções pelo caminho normal. O push continua. Com a flag desligada, pedido novo volta
ao caminho anterior da fila do barbeiro; cliente não recebe WhatsApp oficial.

## Limitações conhecidas

- Cancelamento feito pelo cliente ainda avisa o barbeiro pelo caminho antigo
  (`zap_fila`), porque não há template Meta específico para isso.
- Lembretes, avaliação, recompra e edição não foram ligados à Meta; continuam sem
  WhatsApp oficial até existirem templates aprovados próprios.
- Se a Meta retornar erro de rede ambíguo, o envio fica `incerta` e não é reenviado
  automaticamente, para não duplicar. Conferir em `meta_whatsapp_envios`.

## Modelos novos (17/12/2026)

Criados como Utilidade, pt_BR, em análise na Meta:

- `aviso_cancelamento_barbeiro` — cliente cancelou: avisa o barbeiro. Variáveis: cliente, serviço, data, horário. Sem botão.
  Flag: `META_WHATSAPP_BARBER_CANCEL_TEMPLATE_APPROVED` (enquanto `false`, o aviso vai pelo caminho antigo da fila).
- `lembrete_agendamento_cliente` — lembrete da véspera (18h) para o cliente. Variáveis: primeiro nome, barbearia, serviço,
  data, horário. Botão dinâmico "Remarcar horário" (base `https://dreewsolution.vercel.app/`, rastreamento de cliques desligado).
  Flag: `META_WHATSAPP_CLIENT_REMINDER_TEMPLATE_APPROVED`.

Ligar cada flag (`true`) só depois que o modelo aparecer "Ativo" na Meta.

## Modelos do aviso de entrega ao barbeiro (26/12/2026)

Criar no WhatsApp Manager > Modelos de mensagem, categoria **Utilidade**, idioma **Português (BR)**,
rodapé `DreewSolution • aviso automático`, sem botão.

- `confirmacao_entregue_barbeiro`
  - Corpo: `A confirmação do agendamento de {{1}} foi entregue no WhatsApp do cliente. Serviço: {{2}}. Data: {{3}} às {{4}}. Nenhuma ação é necessária.`
  - Exemplos: Ana, Corte, 29/12/2026, 10:00
- `confirmacao_nao_chegou_barbeiro`
  - Corpo: `A confirmação do agendamento de {{1}} não chegou ao WhatsApp do cliente. Serviço: {{2}}. Data: {{3}} às {{4}}. Telefone informado: {{5}}. Confira o número e avise o cliente pelo seu WhatsApp.`
  - Exemplos: Ana, Corte, 29/12/2026, 10:00, (11) 98765-4321

Depois que os dois aparecerem como **Ativo**, cadastrar o segredo
`META_WHATSAPP_BARBER_DELIVERY_TEMPLATE_APPROVED=true` no Supabase (não precisa publicar código).
