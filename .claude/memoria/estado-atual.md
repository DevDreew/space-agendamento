# Estado atual do DreewSolution

Como o projeto funciona **hoje**. Quando algo mudar, edite a linha certa (não acumule versões antigas aqui; o histórico vai em `decisoes.md`).

Última revisão: 25/12/2026

## Produto

- SaaS de agendamento para barbearias. PWA em JavaScript puro, um app só para todas as barbearias (nada de código por barbearia).
- Site: https://dreewsolution.vercel.app · página inicial com o mapa: `/buscar` · barbearia: `/<slug>` · painel do barbeiro: `/<slug>/painel` · painel do dono: `/admin`.
- Planos do app: **Solo** (1 barbeiro) ou **Barbearia** (migração 014).

## Barbearias

| Barbearia | Endereço do site | Situação |
| --- | --- | --- |
| Barbearia Bryan | /barbearia-bryan | Ativa. Cliente real e principal usuário hoje |
| Space Barberia | /space | Inativa (status `suspenso`, fora do mapa) a pedido do Drew. Não mexer nos dados |
| Drew Barber Test | /teste | Barbearia de teste do Drew |

## WhatsApp (modelo atual)

- **Quem conversa é só cliente e barbeiro.**
  - Cliente marca ou cancela: **não abre WhatsApp** (`CLIENTE_ENVIA_ZAP=false`). O pedido chega sozinho no painel e na notificação do barbeiro.
  - Barbeiro aceita, recusa, cancela ou remarca no painel: o WhatsApp **dele** abre com a mensagem pronta para o cliente (com link).
- Toda mensagem ao cliente leva o link:
  - confirmou, lembrete, remarcou, editou: "Caso não consiga vir, cancele pelo link, por gentileza:" + `/<slug>#meus`
  - cancelou ou recusou: "Gostaria de remarcar outro horário? Escolha aqui:" + link de agendar com o mesmo barbeiro
- Links de WhatsApp (`wa()` e `waTexto()` em `app.js`): no Android, `intent://` **sem** `package=com.whatsapp`, para abrir o WhatsApp ou o Business (o que estiver instalado); no iPhone, `whatsapp://`; no computador, `api.whatsapp.com`.
- Saudação padrão "Olá, Nome!" com o primeiro nome em maiúscula certa (funções `ola()`, `titulo()`, `quandoTxt()` em `dev/src/app.js`).
- **Robô (chip do app) avisa só os barbeiros** (migração 015, 15/12/2026): pedido novo e cliente cancelou, com o link do painel. Nunca manda para cliente, para o Drew nem para o próprio chip; não responde ninguém. Aviso com mais de 2 h vence. No máximo 30 por hora por barbeiro.
  - Banco: trigger `zap_fila_bloqueia_ancora` só deixa entrar na fila número de barbeiro cadastrado de barbearia ativa; `robo_resposta` ignora tudo.
  - Edge function `notificar` (v26): `zapBarbeiro()` com `avisoNovo()`/`avisoCancelou()` (texto sorteado, tom de conversa, pede um 👍 de resposta); coloca na fila os avisos ao barbeiro; `ENVIA_ZAP = false` e `zapCliente` não envia (nada vai para cliente).
  - No app, `Store.zapAuto` é sempre `false`: o app não depende do robô (antes, o robô online fazia o app pular o envio pelo cliente).
- O WhatsApp pessoal do Drew nunca envia nem recebe mensagens de barbearias.

## Robô do WhatsApp

- Roda no Google Cloud, máquina `dreew-robo`, serviço systemd `dreew-robo` (liga sozinho, não precisa de SSH aberto).
- **Versão 6, só barbeiros:** envia a fila (só barbeiros), não responde, não marca como lida, recusa ligações, bloqueia golpe e spam, menos de barbeiros que já receberam aviso (`barbeiros-avisados.json`).
- Envio só volta com `ROBO_ENVIA=1` e com limites: 20 por hora, 100 por dia, 8 a 20 s entre mensagens, sem repetir, pausa de 1 h após 3 falhas.
- Atualizar: no SSH, `curl -fsSL https://raw.githubusercontent.com/DevDreew/space-agendamento/main/robo-whatsapp/instalar-vps.sh -o instalar.sh && sudo bash instalar.sh` (mantém sessão e chave).
- Desconectou? Painel `/admin` > Gerar código > no celular do chip, Dispositivos conectados > Conectar com número de telefone.
- Estado no banco: `private.segredos` (`robo_info`, `robo_visto`). A chave do robô é segredo: nunca escrever em arquivo, commit ou resposta.

## Divulgação (painel > Ajustes > Divulgue seu link)

- Botões com logo (dourado, sem azul): WhatsApp (abre com texto e link prontos), Instagram (janela com "Colocar no story", que copia o link e abre a câmera do story, e "Colocar na bio", que abre o perfil), Facebook (sharer com o link), Mais opções (menu de compartilhar do celular) e Copiar link.
- O Instagram não deixa app nenhum colocar link sozinho no story ou na bio: o barbeiro cola na figurinha Link ou em Editar perfil > Links.
- Campo "Instagram da barbearia" no cadastro (salvo em `config.instagram`, só o nome da conta).
- Logos vêm do pacote `simple-icons` em `dev/tools` (rodar `npm i` em `dev/tools` antes do build).

## Aviso de instalar o app e ativar notificações (estilo notificação do iPhone)

- Desce do topo, com a barrinha dourada que carrega em 7 s e depois pulsa esperando o toque. Fecha no X, em "Agora não", com Esc ou arrastando para cima.
- Barbeiro (painel): toda vez que abre, até instalar (Android: instalador do sistema; iPhone: passo a passo) e depois até ativar as notificações. É a rede de segurança se o cliente esquecer de enviar o WhatsApp.
- Cliente: "Salve a barbearia na tela inicial" uma vez por visita e "Ative o aviso" depois de marcar.
- "Agora não" vale até a próxima vez que abrir o app (`sessionStorage` `ban_*`). Código: `oferecerApp()` no fim de `app.js`. Teste: `dev/tools/real/aviso_app.py`.

## Notificações do app (funcionam sem o robô)

- Barbeiro: pedido novo, cliente cancelou, "o cliente veio?" (15 min após o horário), resumo às 8h e às 18h.
- Cliente que permitiu notificações: confirmação, lembretes (véspera e 8h), cancelamento ou recusa com link, pedido de avaliação.

## Regras de agendamento do cliente (banco, `pedir_horario`)

- Sem limite de agendamentos no total. Só barra quem tem **3 pedidos esperando confirmação** ao mesmo tempo (`muitos_pedidos`); confirmado ou cancelado não conta.
- Até 30 dias para frente. Cancelar libera o horário na hora. Testado em 14/12/2026 (marca sábado, cancela, marca outro dia e horário, volta para o mesmo sábado).
- Limite por barbearia: 20 pedidos novos em 10 minutos (`loja_cheia`).

## Painel do barbeiro (o que ele pode fazer)

- Aceitar, recusar, remarcar (qualquer dia, qualquer situação, menos bloqueado), editar serviços, cancelar.
- Atendido ou Não veio em qualquer dia (dia futuro pede confirmação) e desfazer.
- Marcar de novo cliente que não veio, cancelado ou recusado.
- Lançar atendimento sem horário ou já feito; horário noturno com adicional (só o barbeiro marca).

## Infra e caminhos

- Banco e funções: Supabase `yxfhlmgxgyystthnfhfd`. Migrações aplicadas até a 014 (`supabase/014_plano_app.sql`).
- Código: https://github.com/DevDreew/space-agendamento (público). Publicação: push na `main`, Vercel publica sozinho.
- Build: `python3 dev/build.py --real`. `sw.js` `CACHE` atual: `space-v63` (aumentar a cada publicação).
- Testes: `python3 dev/tools/test.py` e `dev/tools/real/*.py` (subir `python3 serve.py` em `dev/tools/real`). `auditoria.py` clica em todos os botões. `novos.py` depende da hora do dia.

## WhatsApp oficial Meta (preparado, desligado)

- Pedido do Drew em 15/12/2026 substitui a regra antiga de não usar Meta e de o robô nunca mandar para cliente.
- Templates em análise na Meta: `novo_agendamento_barbeiro`, `agendamento_confirmado_cliente`, `agendamento_cancelado_cliente_v` (nome real na Meta, Utilidade; a versão antiga `agendamento_cancelado_cliente`, Marketing, não deve ser usada).
- Migração 016 aplicada (15/12). Edge Functions publicadas desligadas: `notificar` v31 e `meta-whatsapp-webhook` v1 (sem JWT).
- Segredos no Supabase (só nomes): `META_WHATSAPP_ENABLED`, `META_WHATSAPP_ACCESS_TOKEN`, `META_WHATSAPP_PHONE_NUMBER_ID`, `META_WHATSAPP_APP_SECRET`, `META_WHATSAPP_VERIFY_TOKEN`, as 4 flags de template e `META_GRAPH_VERSION`. ENABLED e flags = false.
- Webhook verificado na Meta, campo `messages` assinado. App Meta ainda em modo de desenvolvimento: precisa ser publicado para receber toques reais.
- 17/12: os 3 templates foram aprovados (Utilidade), o app Meta foi publicado e o número 11 92793-1815 passou para a Meta (o robô antigo perdeu o número e foi desligado no servidor). Teste: aviso ao barbeiro saiu 1 vez, sem erro. Front novo (opt-in do cliente, Remarcar) publicado na main a pedido do Drew ("ligar tudo").
- Política de privacidade ganhou a seção "Avisos pelo WhatsApp" e a âncora `#excluir` (URL de exclusão de dados para a Meta).

## Em aberto

- Empresa de agentes de IA ("Sala dos agentes"): decidido rodar no Claude, não dentro do site. Ainda não construída.
- Ofertas sem resposta: alerta quando o robô desconectar, ligar ou desligar o lembrete das 8h, mudar o limite de 30 dias para o cliente marcar, login por barbeiro (`nome@barbearia`).
- Redesenho visual do painel: o Drew pediu para deixar por último.

- 19/12: **Status de entrega no painel** (migração 022, função `zap_entrega_painel`): selo em cada cliente confirmado — "Enviada, aguardando", "Entregue · hh:mm", "Cliente viu · hh:mm" ou "Não chegou · avisar cliente" (abre o WhatsApp do barbeiro com a confirmação pronta). Código: `entregaSelo()` em `app.js`, carregado em `recarregaPainel()`.
- 19/12: **Aviso de volta ao barbeiro** (`meta-whatsapp-webhook` v27): quando a confirmação ao cliente é entregue (ou falha), o número do app manda ao barbeiro um texto livre "Confirmação entregue" com link wa.me do cliente, ou "A confirmação não chegou" com a mensagem pronta. Um aviso por confirmação (dedupe `barbeiro:entrega:<id do envio>`). Só chega se a conversa do barbeiro com o número estiver aberta (24 h); senão a Meta recusa (`meta_131047`) e vale o selo do painel. Desliga com o segredo `META_WHATSAPP_AVISO_ENTREGA=false`.
- 19/12: botão "WhatsApp" do cartão virou "Falar com o cliente" (abre o WhatsApp do próprio barbeiro).
- 17/12: WhatsApp oficial funcionando de ponta a ponta (aviso ao barbeiro, Confirmar/Recusar no WhatsApp, resposta ao cliente em ~1 s). Cliente sempre recebe (sem caixinha). Modelos `aviso_cancelamento_barbeiro` e `lembrete_agendamento_cliente` em análise; código pronto (notificar v55) atrás das flags `META_WHATSAPP_BARBER_CANCEL_TEMPLATE_APPROVED` e `META_WHATSAPP_CLIENT_REMINDER_TEMPLATE_APPROVED`.

## Central de ajuda com IA e chamados (17/12/2026)
- Botão "Ajuda" flutuante na página da barbearia e no painel do barbeiro (não aparece no /admin). Abre conversa com a IA (Claude, função `ajuda`) que só responde sobre o app e abre chamado quando não resolve. Também tem "Falar com a equipe (abrir chamado)".
- Base de conhecimento: `supabase/functions/ajuda/conhecimento.ts` (alimentar a IA = editar esse texto e publicar a função `ajuda`). Modelo padrão `claude-haiku-5-5` (segredo opcional `AJUDA_MODELO`).
- Precisa do segredo `ANTHROPIC_API_KEY` no Supabase (o Drew cadastra). Sem ele, o botão vai direto ao formulário de chamado.
- Limites: 30 perguntas por IP por hora (tabela `ajuda_uso`, migração 020), 5 chamados por IP por hora, 20 mensagens e 1000 caracteres por mensagem.
- Chamados: tabela `chamados` (migração 019), só a função escreve; o dono vê em /admin > Chamados (RPCs `admin_chamados`, `admin_chamado_atualizar`): status aberto/em andamento/resolvido, anotação interna, contato com link de WhatsApp ou e-mail. Aviso só no portal (decisão do Drew).
- Teste: `dev/tools/real/ajuda.py`.

## Página do mapa /buscar
- 18/12/2026: v1.5 aprovada pelo Drew (vídeo comparando com a v1.0). Só mudou a cor: filtro SVG `#noite` (grafite, ruas cinza claro, nomes claros) no lugar do filtro preto/dourado. Comportamento igual (segurar para mover, rolagem, pinos, card, GPS). A v1.0 é o buscar.html do commit `1b27ac8`; para voltar: `git checkout 1b27ac8 -- buscar.html` e publicar.
- 17/12/2026: o Drew pediu para voltar ao mapa e ao GPS como estavam (mapa escuro com tom dourado, lista e mapa na página, segurar para mover no celular). As tentativas de mapa claro, colorido e "modo carro" foram desfeitas. Não mudar o visual do mapa sem o Drew aprovar uma prévia antes.

## Página de vendas para barbeiros /barbearias (19/12/2026)
- Arquivo `barbearias.html` (editar direto, não passa pelo build), rota `/barbearias` no `vercel.json`. 20/12: refeita com o mesmo CSS e componentes da aba "Adicionar barbearia" do `/buscar` (topo com abas, cartões de plano, lista de recursos), a pedido do Drew ("muita cor e cara de AI"). Não usar degradê, brilho nem cor fora do padrão.
- Serve para conseguir barbearias novas: link para WhatsApp, bio do Instagram, anúncios, QR em panfleto e Google.
- Só dados reais: Solo R$ 69,90 (1 barbeiro), Barbearia R$ 89,90 (até 4, +R$ 15 por barbeiro), 15 dias grátis, anual com 2 meses grátis, Destaque R$ 29,90/30 dias, Pix/cartão/débito automático. Sem depoimentos inventados; o celular do topo é "exemplo ilustrativo".
- Botões levam ao cadastro com o plano: `/painel?plano=solo#cadastro` e `/painel?plano=barbearia#cadastro`. Se o preço mudar no app, mudar aqui também.
- O link "barbearias" não é reservado no banco (`001_schema.sql` só reserva painel, api, admin, index, assets): reservar numa migração futura, com aprovação do Drew.

## Caixa de entrada do WhatsApp do app (20/12/2026, migração 023)
- Mensagem escrita para o número do app (11 92793-1815) vira chamado em /admin > Chamados (origem `whatsapp`). Antes disso, texto escrito para o número era perdido.
- Banco: `chamados.ultima_entrada` (janela de 24 h), tabela `chamado_mensagens` (entrada/saída, wamid, status enviada/entregue/lida/falhou), função `whatsapp_entrada` (só service role; junta no chamado aberto do mesmo número, limite 60 por hora) e `admin_chamado_mensagens` (só o dono).
- Webhook `meta-whatsapp-webhook` v28: `extractInboundMessages` (ignora reação e botões Confirmar/Recusar), identifica barbeiro/cliente/visitante, resposta automática uma vez por chamado novo (`INBOX_AUTO_REPLY`; desliga com o segredo `META_WHATSAPP_AUTO_RESPOSTA=false`). Recibos também atualizam `chamado_mensagens`.
- Função nova `admin-whatsapp` v1 (sem JWT no gateway; confere o dono em `platform_admins`): envia a resposta do /admin como texto livre, só se `ultima_entrada` tiver menos de 24 h (senão `janela_fechada`).
- Tela: `cardZap()` em `telaChamados()` (app.js): conversa, caixa de resposta com o horário limite, sem link wa.me (o WhatsApp pessoal do Drew não fala com barbearias). Teste: `dev/tools/real/chamados_zap.py`.
- Contato do site: mapa (Dúvidas e rodapé), /barbearias, termos e privacidade apontam para o número do app (antes era o pessoal do Drew).

## Google Analytics, sitemap e robots (20/12/2026)
- GA4 `G-NZRKWW8KV1` (ID público) em buscar, barbearias, termos, privacidade e no app (`dev/build.py`, variável `GA`, só no build `--real`). O script não carrega em caminhos com `painel`/`admin` nem fora de dreewsolution.com.br/.vercel.app (testes locais ficam de fora).
- CSP do `vercel.json` libera www.googletagmanager.com (script) e *.google-analytics.com / *.analytics.google.com / *.googletagmanager.com (connect).
- `sitemap.xml` (/buscar, /barbearias, /termos, /privacidade em dreewsolution.com.br) e `robots.txt` (bloqueia /painel, /*/painel, /admin) na raiz.
- Search Console: Drew está verificando o domínio por TXT no Registro.br; depois enviar `sitemap.xml` em Sitemaps.
- Domínio oficial nas páginas públicas: canonical + og:url + og:image em https://dreewsolution.com.br. A página inicial oficial é /buscar (a raiz / redireciona para ela; o index.html da raiz é o app, então não dá para servir o mapa em /). Sitemap lista /buscar.
- Títulos SEO: /buscar "Barbearias perto de você · Agende online | DreewSolution"; /barbearias "Agenda online para barbearia no WhatsApp · DreewSolution". JSON-LD: Organization (+ WebSite em /buscar, SoftwareApplication em /barbearias), sem preço.
- Agente "SEO semanal DreewSolution" (segunda 9h07) atualizado com domínio novo, sitemap, robots e GA; segue só leitura.
- 21/12: rodapé do `/buscar` tem link para `/barbearias`; `/termos` e `/privacidade` têm og:image; `space-agendamento.vercel.app` redireciona direto para dreewsolution.com.br.
- 21/12: canonical das páginas de barbearia: `canonico()` em `app.js`, chamado em `R()`, sempre `https://dreewsolution.com.br/<slug>` (também em `/slug/barbeiro`); painel, admin, loja suspensa ou inexistente ficam sem. Teste em `dev/tools/real/link.py`. Barbearias ainda não estão no sitemap.
- O app Android (android/twa-manifest.json) continua em dreewsolution.vercel.app: não trocar sem refazer o assetlinks e a Play Store.

## App premium (branch `app-premium`, em andamento)
- Pedido do Drew em 24/12/2026: 4 etapas (diagnóstico, código dividido, sistema de design, telas uma por vez), com parada e OK dele em cada uma. Nada vai para a `main` sem ele escrever "aprovo".
- 25/12: etapa 1 pronta em `dev/premium/etapa-1-diagnostico.md` (problemas, mapa das telas, plano e testes). O app não foi alterado. Prints só na máquina do Drew, em `dev/premium/etapa-1-prints/`, fora do git.
- Cinco roteiros já falham na `main`: `design`, `plano`, `reagendar`, `teste_real` e `zapauto`. Motivos no diagnóstico; o ajuste espera o OK do Drew.
