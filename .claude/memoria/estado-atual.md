# Estado atual do DreewSolution

Como o projeto funciona **hoje**. Quando algo mudar, edite a linha certa (não acumule versões antigas aqui; o histórico vai em `decisoes.md`).

Última revisão: 29/12/2026

## Produto

- SaaS de agendamento para barbearias. PWA em JavaScript puro, um app só para todas as barbearias (nada de código por barbearia).
- Site: https://dreewsolution.com.br · página inicial com o mapa: `/buscar` · barbearia: `/<slug>` · painel do barbeiro: `/<slug>/painel` · painel do dono: `/admin`.
- Planos do app: **Solo** (R$ 69,90, 1 barbeiro) e **Pro** (R$ 89,90, até 4 barbeiros; no banco o nome continua `barbearia`, migração 014).
- **No ar desde 26/12/2026 (cache `space-v67`, migração 024 e `cobranca` v36):** plano **Grátis** (status `gratis`: 1 barbeiro, agenda marcada à mão, sem pedido pelo link, sem mapa e sem WhatsApp), teste de 10 dias com cartão e 30 dias de destaque para quem começa no Pro. Barbearias que já existiam não mudaram.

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
- Links de WhatsApp (`wa()` e `waTexto()`): no Android, `intent://` **sem** `package=com.whatsapp`, para abrir o WhatsApp ou o Business (o que estiver instalado); no iPhone, `whatsapp://`; no computador, `api.whatsapp.com`.
- Saudação padrão "Olá, Nome!" com o primeiro nome em maiúscula certa (funções `ola()`, `titulo()`, `quandoTxt()`).
- **WhatsApp oficial da Meta ligado desde 17/12/2026** (número do app 11 92793-1815): avisa o barbeiro, ele confirma ou recusa no WhatsApp e o cliente recebe a resposta em cerca de 1 s. Detalhes em "WhatsApp oficial Meta".
- No app, `Store.zapAuto` é sempre `false`: era do robô antigo, que foi desligado em 17/12. O app não depende dele.
- O WhatsApp pessoal do Drew nunca envia nem recebe mensagens de barbearias.

## Robô antigo do WhatsApp (desligado em 17/12/2026)

- O número passou para a Meta e o serviço `dreew-robo` do Google Cloud foi desligado. O código continua em `robo-whatsapp/` só como histórico. Não religar: o número não pode estar nos dois lugares.
- A chave antiga continua sendo segredo: nunca escrever em arquivo, commit ou resposta.

## Divulgação (painel > Ajustes > Divulgue seu link)

- Botões com logo (dourado, sem azul): WhatsApp (abre com texto e link prontos), Instagram (janela com "Colocar no story", que copia o link e abre a câmera do story, e "Colocar na bio", que abre o perfil), Facebook (sharer com o link), Mais opções (menu de compartilhar do celular) e Copiar link.
- O Instagram não deixa app nenhum colocar link sozinho no story ou na bio: o barbeiro cola na figurinha Link ou em Editar perfil > Links.
- Campo "Instagram da barbearia" no cadastro (salvo em `config.instagram`, só o nome da conta).
- Logos vêm do pacote `simple-icons` em `dev/tools` (rodar `npm i` em `dev/tools` antes do build).

## Aviso de instalar o app e ativar notificações (estilo notificação do iPhone)

- Desce do topo, com a barrinha dourada que carrega em 7 s e depois pulsa esperando o toque. Fecha no X, em "Agora não", com Esc ou arrastando para cima.
- Barbeiro (painel): toda vez que abre, até instalar (Android: instalador do sistema; iPhone: passo a passo) e depois até ativar as notificações. É a rede de segurança se o cliente esquecer de enviar o WhatsApp.
- Cliente: "Salve a barbearia na tela inicial" uma vez por visita e "Ative o aviso" depois de marcar.
- "Agora não" vale até a próxima vez que abrir o app (`sessionStorage` `ban_*`). Código: `oferecerApp()` em `dev/src/js/14-convite-app.js`. Teste: `dev/tools/real/aviso_app.py`.

## Notificações do app (funcionam sem o robô)

- Barbeiro: pedido novo, cliente cancelou, "o cliente veio?" (15 min após o horário), resumo às 8h e às 18h.
- Cliente que permitiu notificações: confirmação, lembretes (véspera e 8h), cancelamento ou recusa com link, pedido de avaliação.

## Regras de agendamento do cliente (banco, `pedir_horario`)

- Sem limite de agendamentos no total. Só barra quem tem **3 pedidos esperando confirmação** ao mesmo tempo (`muitos_pedidos`); confirmado ou cancelado não conta.
- Até 30 dias para frente. Cancelar libera o horário na hora. Testado em 14/12/2026 (marca sábado, cancela, marca outro dia e horário, volta para o mesmo sábado).
- Limite por barbearia: 20 pedidos novos em 10 minutos (`loja_cheia`).

## Visual do app (etapa 5, no ar desde 26/12/2026)

- Bloco se separa pela cor do fundo, sem borda; cantos de 20 px; botão em pílula; números em Figtree. Fonte de placa só no nome da barbearia e na comanda. Faixa listrada só na comanda. O mapa não mudou.
- Admin: Início com gráfico de linha ao vivo (`07-graficos.js`, atualiza a cada 20 s), mensalidades do mês e controle das barbearias com Configurar. No celular, barra embaixo com o botão Mais.
- Barbeiro: em Resultados, quadro Vieram, Faltaram, Cancelaram e Sumiram.
- Planos: `10-planos.js` e `15-planos.css`. Teste: `dev/tools/real/gratis.py`.

## Painel do barbeiro (o que ele pode fazer)

- Aceitar, recusar, remarcar (qualquer dia, qualquer situação, menos bloqueado), editar serviços, cancelar.
- Atendido ou Não veio em qualquer dia (dia futuro pede confirmação) e desfazer.
- Marcar de novo cliente que não veio, cancelado ou recusado.
- Lançar atendimento sem horário ou já feito; horário noturno com adicional (só o barbeiro marca).

## Infra e caminhos

- Banco e funções: Supabase `yxfhlmgxgyystthnfhfd`. Migrações aplicadas até a 023 (arquivos em `supabase/`).
- Código: https://github.com/DevDreew/space-agendamento (público). Publicação: push na `main`, Vercel publica sozinho.
- Código do app: `dev/src/js/*.js` e `dev/src/css/*.css`, um arquivo por assunto, juntados na ordem do número (um script só: função de um arquivo enxerga a do outro).
- Build: `python3 dev/build.py --real` (Windows: `python`). Para com erro se a conversão falhar. `sw.js` `CACHE` no ar: `space-v67`.
- Testes: `python3 dev/tools/todos.py` roda tudo e liga o servidor. Caminhos do computador em `dev/tools/real/ambiente.py`. `auditoria.py` clica em todos os botões. `novos.py` depende da hora do dia.

## WhatsApp oficial Meta (ligado)

- Modelos aprovados (Utilidade): `novo_agendamento_barbeiro`, `agendamento_confirmado_cliente`, `agendamento_cancelado_cliente_v`. A versão antiga `agendamento_cancelado_cliente` (Marketing) não deve ser usada.
- Funções: `notificar` e `meta-whatsapp-webhook` (sem JWT). App Meta publicado e webhook `messages` assinado.
- Segredos no Supabase (só nomes): `META_WHATSAPP_ENABLED`, `META_WHATSAPP_ACCESS_TOKEN`, `META_WHATSAPP_PHONE_NUMBER_ID`, `META_WHATSAPP_APP_SECRET`, `META_WHATSAPP_VERIFY_TOKEN`, as flags de modelo e `META_GRAPH_VERSION`.
- Política de privacidade ganhou a seção "Avisos pelo WhatsApp" e a âncora `#excluir` (URL de exclusão de dados para a Meta).

## Em aberto

- Empresa de agentes de IA ("Sala dos agentes"): decidido rodar no Claude, não dentro do site. Ainda não construída.
- Ofertas sem resposta: alerta quando o robô desconectar, ligar ou desligar o lembrete das 8h, mudar o limite de 30 dias para o cliente marcar, login por barbeiro (`nome@barbearia`).
- Redesenho visual do painel: o Drew pediu para deixar por último.

- 26/12: **Aviso de entrega ao barbeiro também por notificação do app** (`meta-whatsapp-webhook` v29): quando a confirmação ao cliente é entregue ou falha, os celulares do painel da barbearia recebem "Fulano recebeu a confirmação" ou "A confirmação de Fulano não chegou" (Web Push, tag `entrega-<booking>`, sem depender da janela de 24 h da Meta). O WhatsApp de volta continua: vira modelo (`confirmacao_entregue_barbeiro` / `confirmacao_nao_chegou_barbeiro`) quando o segredo `META_WHATSAPP_BARBER_DELIVERY_TEMPLATE_APPROVED=true`; até lá segue como texto livre (que falha com `meta_131047` fora das 24 h). Texto dos modelos em `docs/meta-whatsapp-runbook.md`.
- 26/12: **Notificação ligada por padrão para o cliente**: sem caixinha; ao tocar em enviar o pedido o app já pede a permissão do navegador, e quem já tem horário recebe o pedido no primeiro toque. O navegador sempre exige o "Permitir" da pessoa; no iPhone só funciona com o app na Tela de Início.
- 19/12: **Status de entrega no painel** (migração 022, função `zap_entrega_painel`): selo em cada cliente confirmado — "Enviada, aguardando", "Entregue · hh:mm", "Cliente viu · hh:mm" ou "Não chegou · avisar cliente" (abre o WhatsApp do barbeiro com a confirmação pronta). Código: `entregaSelo()`, carregado em `recarregaPainel()`.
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
- Só dados reais: Solo R$ 69,90 (1 barbeiro), Pro R$ 89,90 (até 4, +R$ 15 por barbeiro), 10 dias grátis com cartão, anual com 2 meses grátis, Destaque R$ 29,90/30 dias, Pix/cartão/débito automático. Sem depoimentos inventados; o celular do topo é "exemplo ilustrativo".
- Botões levam ao cadastro com o plano: `/painel?plano=solo#cadastro` e `/painel?plano=barbearia#cadastro`. Se o preço mudar no app, mudar aqui também.
- O link "barbearias" não é reservado no banco (`001_schema.sql` só reserva painel, api, admin, index, assets): reservar numa migração futura, com aprovação do Drew.

## Caixa de entrada do WhatsApp do app (20/12/2026, migração 023)
- Mensagem escrita para o número do app (11 92793-1815) vira chamado em /admin > Chamados (origem `whatsapp`). Antes disso, texto escrito para o número era perdido.
- Banco: `chamados.ultima_entrada` (janela de 24 h), tabela `chamado_mensagens` (entrada/saída, wamid, status enviada/entregue/lida/falhou), função `whatsapp_entrada` (só service role; junta no chamado aberto do mesmo número, limite 60 por hora) e `admin_chamado_mensagens` (só o dono).
- Webhook `meta-whatsapp-webhook` v28: `extractInboundMessages` (ignora reação e botões Confirmar/Recusar), identifica barbeiro/cliente/visitante, resposta automática uma vez por chamado novo (`INBOX_AUTO_REPLY`; desliga com o segredo `META_WHATSAPP_AUTO_RESPOSTA=false`). Recibos também atualizam `chamado_mensagens`.
- Função nova `admin-whatsapp` v1 (sem JWT no gateway; confere o dono em `platform_admins`): envia a resposta do /admin como texto livre, só se `ultima_entrada` tiver menos de 24 h (senão `janela_fechada`).
- Tela: `cardZap()` em `telaChamados()` (`15-ajuda-e-chamados.js`): conversa, caixa de resposta com o horário limite, sem link wa.me (o WhatsApp pessoal do Drew não fala com barbearias). Teste: `dev/tools/real/chamados_zap.py`.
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
- 21/12: canonical das páginas de barbearia: `canonico()`, chamado em `R()`, sempre `https://dreewsolution.com.br/<slug>` (também em `/slug/barbeiro`); painel, admin, loja suspensa ou inexistente ficam sem. Teste em `dev/tools/real/link.py`. Barbearias ainda não estão no sitemap.

## App premium (4 etapas publicadas)
- Pedido do Drew em 24/12/2026: 4 etapas (diagnóstico, código dividido, sistema de design, telas uma por vez), com parada e OK dele em cada uma. Nada vai para a `main` sem ele escrever "aprovo".
- 25/12: etapa 1 (`dev/premium/etapa-1-diagnostico.md`), etapa 2 (`etapa-2-codigo.md`) e etapa 3 (`etapa-3-design.md`) prontas; 2 e 3 publicadas na `main` com o "aprovo" do Drew (cache space-v64). Prints só na máquina do Drew, em `dev/premium/etapa-*-prints/`.
- 26/12: etapa 4 (`etapa-4-telas.md`) publicada na `main` com o "aprovo" do Drew (cache space-v65), um commit por tela: cliente, painel da barbearia, /admin e páginas do site.
- Ajustes no celular é uma lista que abre e fecha (`ajAbertos`, `sessionStorage` `aj-abertos`). No /admin, ações menos usadas ficam em "Mais dados e ações".
- Foco do teclado: `guardaFoco()` e `focaTitulo()` em `12-acesso-e-tela.js`.
- Barbearia nova nasce sem barbeiros, serviços e clubes. `faltaBase()` e `checklistLoja()` (`10-notificacoes.js`) cuidam do passo a passo. Teste: `loja_nova.py`.
- Sistema de design: variáveis em `dev/src/css/01-base.css`; cores do tema também em `04-cor-e-clube.js` (manter iguais). Amostra: `python dev/premium/amostra.py`.
- Celular: o botão Ajuda fica no topo da página e a janela sobe de baixo.
- 26/12: etapa 5 (três planos, modo Grátis, 10 dias de teste, admin SaaS) publicada com o "aprovo" do Drew: banco, cobrança e site, nessa ordem. As 3 barbearias e os 142 pedidos ficaram idênticos (conferido por md5).
- 26/12: visual novo pedido pelo Drew ("muita cara de AI") publicado em 27/12/2026: preto, cinza neutro, amarelo `#ffc91f` em um bloco cheio por tela, letra Onest.
- 27/12: o visual está em todas as abas do admin e no painel do barbeiro (Hoje, Agenda, Clientes, Resultados, Ajustes). Peças comuns em `dev/src/js/07-visuais.js` (anel, colunas, ícone redondo, `cheioDia`) e `dev/src/css/17-admin.css` (`.aneis`, `.acoes-r`, `.dia-res`, `.colm`). Teste: `barbeiro_visuais.py`. Cache `space-v68`, publicado em 27/12/2026 com o OK do Drew.

## Visual novo, painel do dono e segurança (cache `space-v69`, migração 025, aprovado pelo Drew em 29/12/2026)

- Letra própria no site: `letra-400/600/700.woff2` (Sofia Sans) e `letreiro.woff2` (Sofia Sans Extra Condensed, para nome, hora e preço). Nada vem do Google Fonts.
- Bibliotecas no próprio site: `lib/leaflet.js` e `lib/supabase-2.45.4.js`. A CSP não libera mais unpkg nem jsDelivr. Para atualizar, troque o arquivo e o nome no `dev/build.py`.
- Logo do app: a coruja (`coruja.svg`, `logo.svg`, ícones). Abertura: coruja e poste deitado pequeno, 40 px abaixo.
- Camada visual em `18-visual.css` e `04-visual.js`: menu em pílula, comanda com o horário grande, tema claro ou escuro por aparelho.
- Barbeiro: link em destaque no Hoje; em Resultados, do valor bruto ao que entrou, perdido, procura por dia e hora e pausas de almoço; em Ajustes, horário por dia em texto com Mudar e preço editável na lista.
- Dono: custos do mês em Mensalidades; em Ajustes, cadastro de barbearias novas, modo manutenção, aviso geral e registro do que foi mudado (`admin_app_ler`, `admin_app_salvar`, `app_estado`, tabela `admin_log`).
- Mapa: pino com nome e próximo horário livre, balão claro com endereço e preço do corte, corte primeiro na lista. O desenho das ruas mudou em 30/12 (veja abaixo).
- Páginas: `/termos`, `/privacidade` e `/seguranca` (como reconhecer o app oficial). Falta o CNPJ do MEI e um email de contato nelas.
- A página da barbearia mostra "Abrindo a barbearia…" enquanto carrega; antes aparecia o cadastro de exemplo.

## Mapa nítido e endereço único (30/12/2026, cache `space-v70`)

- Ruas em `lib/ruas.js`: dados do OpenFreeMap (vetorial, sem chave), desenhados em canvas por `lib/protomaps-leaflet-5.1.0.js`, com as cores da marca. Não usa WebGL, então funciona em PC sem aceleração gráfica. Se o serviço não responder em 8 s, volta para as imagens do OpenStreetMap com o filtro `#noite`. Vale para o mapa do `/buscar` e para o GPS.
- O crédito "OpenFreeMap © OpenMapTiles · Dados: OpenStreetMap" é obrigatório. A CSP libera `https://tiles.openfreemap.org` em `connect-src`.
- Computador (960 px ou mais): busca e lista em 440 px à esquerda, mapa grande à direita.
- Endereço oficial: `https://www.dreewsolution.com.br`. `space-agendamento.vercel.app` e `dreewsolution.vercel.app` só redirecionam (menos `/.well-known/`). Não apagar: há links antigos em mensagens do WhatsApp e o botão dos modelos da Meta usa `dreewsolution.vercel.app`.
- 30/12: projeto Android (versão 1.1.0, código 2) já abre `www.dreewsolution.com.br` e usa a coruja no ícone, na abertura e na notificação. Ícone da aba: `favicon.ico` e `favicon-96.png`; ao trocar a arte, aumente o `?v=` nos links e no manifesto. Depois do envio à loja, incluir em `assetlinks.json` a impressão SHA-256 da chave de assinatura da Play.
- Pendente: chamado do WhatsApp só com toque (migração 026 e função `meta-whatsapp-webhook`), no ramo `chamado-so-com-toque`. Falta o Drew confirmar a mudança no banco. Ordem: migração, depois função.

## Troca de versão no aparelho (30/12/2026, cache `space-v72`)

- Causa: `sw.js` guardava Termos, Privacidade, Segurança e a página de barbeiros no lugar da cópia da barbearia, e a página do mapa (`buscar.html`) nunca conferia se havia versão nova.
- Correção: uma cópia por página; `buscar.html` leva a versão em `<meta name="versao">` (carimbada pelo build) e se atualiza sozinha, sem interromper GPS nem formulário; no máximo uma recarga por versão. Teste: `dev/tools/real/versao.py`.

## 30/12/2026, publicado com o "pode aprovar" do Drew (17:04)
- v72: correção da troca de versão e, no PC, poste, letreiro, capa e menu em pílula iguais aos do celular (18-visual.css).
- A Barbearia Bryan não tem logo nem foto salvos; o dono envia em Aparência.
- Voltar atrás: commit 2cc2acd (v71).
- 31/12/2026 (ramificação `anual-com-cartao`, NÃO publicada, espera o "aprovo"; feita em cima de `planos-mensal-anual`): "Pagar o ano" aparece também com débito automático ativo. A função `cobranca` só cancela o débito mensal depois que o ano é aprovado (`encerrarDebitoMensal`), e não mexe em assinatura criada depois do pagamento. Publicar primeiro a função, depois o site. Testes: `node dev/tools/cobranca-anual.test.mjs` e `plano.py`.
