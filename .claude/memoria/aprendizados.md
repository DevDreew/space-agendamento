# Aprendizados do DreewSolution

O que deu errado ou surpreendeu, e como evitar de novo. Uma linha por aprendizado: `- DD/MM/AAAA · o que aconteceu · o que fazer`.

- 26/12/2026 · No banco falso toda conta é dono do app: entrar por `/painel` sem o nome da barbearia cai no `/admin` · nos roteiros, usar `/space/painel`
- 26/12/2026 · Dá para testar uma migração sem tocar no banco real com o PGlite (`@electric-sql/pglite`): cria tabelas mínimas, aplica o arquivo e confere as regras · fazer isso antes de pedir aprovação
- 25/12/2026 · No Windows, `build.py` não acha `npx` nem `/tmp`, pula o esbuild só com um aviso e gera um app sem conversão para celulares antigos · não publicar um build feito assim; com `npx.cmd` e uma pasta temporária que existe, o resultado fica idêntico ao da `main`
- 25/12/2026 · Os roteiros usam caminhos de Linux (`/usr/bin/google-chrome`, `/tmp`) e os do mapa precisam de `/tmp/lf` (leaflet 1.9.4) e `/tmp/tile.png` · no Windows, rodar numa cópia adaptada, no máximo 3 em paralelo; a `auditoria.py` leva uns 4 minutos por tamanho de tela
- 25/12/2026 · `auditoria.py` termina sem erro mesmo quando acha problemas · ler a linha ACHADOS, não só o resultado final
- 17/12/2026 · Webhook da Meta dava 401: o APP_SECRET salvo tinha 11 caracteres (a chave real tem 32; a Meta pede a senha do Facebook para mostrar) e faltava ligar a WABA ao app (POST {WABA}/subscribed_apps). Erro 2500 no envio = PHONE_NUMBER_ID virou "true" ao recadastrar flags · o webhook agora loga só o tamanho da chave (`secretLen`) quando a assinatura falha; o ID real do app é 1799898797766745
- 17/12/2026 · O "Confirmar" da Meta falhava no banco: a regra antiga `bookings_confirmado_por_check` só aceitava 'app'/'whatsapp' e a 016 grava 'whatsapp_meta' (a 016 usou `add column if not exists` numa coluna que já existia com CHECK) · migração 017 amplia a regra; antes de migração com `if not exists`, conferir as regras (CHECK) da coluna que já existe. Testar RPC nova com `begin; ... rollback;`
- 15/12/2026 · O commit 72fbba8 (14/12) esvaziou o `sw.js` sem querer ao trocar o CACHE: notificações no celular e modo offline pararam · restaurado em 15/12 com `space-v48`; ao trocar o CACHE, conferir `wc -l sw.js` e `node --check sw.js` antes do commit
- 15/12/2026 · A ferramenta de segredos da Supabase pelo MCP pode ficar pausada, o painel não mostra o valor de um segredo salvo e o VERIFY_TOKEN do webhook é inventado pelo dono (não vem da Meta) · o Drew cadastra segredos direto no painel; para conferir nomes, pedir print da lista (os valores aparecem só como SHA-256; `fcbcf165...` = "false")
- 15/12/2026 · Template Meta aprovado não envia sozinho: o site precisa chamar a API, receber webhook assinado, registrar opt-in e deduplicar envios/eventos · integração nasce desligada por flag e cada template tem flag própria de aprovação
- 15/12/2026 · Boas práticas anti-spam no WhatsApp: variar o texto, escrever como conversa e fazer a pessoa responder (quando o barbeiro responde, o WhatsApp entende que ele quer falar com o número) · os avisos ao barbeiro sorteiam saudação, abertura e fechamento e pedem um 👍; o robô marca a resposta do barbeiro como lida
- 14/12/2026 · Aviso flutuante no topo cobre botões e a auditoria acusa "não deu para clicar" · a auditoria marca os avisos como já vistos (`sessionStorage ban_*`) e o aviso tem teste próprio (`aviso_app.py`)
- 14/12/2026 · O navegador de teste nega notificação por padrão (o app mostra "bloqueado") · nos testes de notificação usar `grant_permissions(['notifications'])`
- 14/12/2026 · A auditoria agora roda em celular (390), tablet (820) e computador (1280) · rodar sempre os três antes de dizer que está tudo funcional
- 14/12/2026 · Daqui não dá para abrir o site no ar (WebFetch e a conexão da Vercel recusam o endereço) · confirmar a publicação pelo status do commit na Vercel e testar no servidor local
- 14/12/2026 · O link do WhatsApp no Android forçava `package=com.whatsapp`; quem tem só o WhatsApp Business caía na loja pedindo para instalar · nunca fixar o pacote; deixar o Android escolher
- 14/12/2026 · Abrir o perfil do Instagram não ajuda a colocar o link no story · abrir `instagram://story-camera` com o link copiado e explicar a figurinha Link
- 14/12/2026 · `window.open(url,'_blank','noopener')` sempre devolve null, e o código achava que a janela foi bloqueada e trocava a página do painel · abrir sem `noopener` e zerar `w.opener` depois
- 14/12/2026 · Na auditoria, botões que abrem WhatsApp ou outro app saem da página no navegador de teste · ficam na lista PERIGO da `auditoria.py` e são testados à parte
- 14/12/2026 · Desligar o WhatsApp automático (12/12) deixou o barbeiro sem aviso de pedido novo por 2 dias, e a função `zap_auto_ativo` continuava dizendo "ligado" porque o robô estava online · ao mudar quem envia mensagens, conferir o caminho inteiro: quem avisa o barbeiro de um pedido novo e quem avisa o cliente
- 14/12/2026 · `test.py` passou com um erro de sintaxe no `conectar()` (faltava `;`); só o `zap.py` pegou · depois de editar `dev/src/js`, rodar o build (ele acusa erro de sintaxe) e os roteiros de `dev/tools/real`
- 14/12/2026 · A edge function `notificar` no ar (v24) era diferente do que eu esperava: o envio automático estava desligado · antes de publicar uma edge function, baixe a versão no ar com `get_edge_function` e compare com o repositório
- 14/12/2026 · Mensagens presas em `zap_fila` saem atrasadas e erradas quando o robô reconecta · ao desligar ou trocar o modelo de envio, cancele (não apague) o que estiver pendente
- 14/12/2026 · `dataCurta()` já devolve "hoje" e "amanhã"; juntar com outro texto gerou "amanhã, amanhã" · em mensagem ao cliente use `quandoTxt()` e `brData()`
- 14/12/2026 · Nome do cliente vem digitado de qualquer jeito ("endrew", "ENDREW") · use `ola()` e `titulo()` em toda mensagem
- 14/12/2026 · Pacotes de skills (`npx skills add dono/repo`) podem instalar dezenas de skills de uma vez, algumas mandando dados para serviços de terceiros · sempre revisar todos os arquivos antes de salvar no repositório
- 14/12/2026 · O site `collectivebrain.de` é bloqueado na rede do Claude na nuvem e só republica skills dos plugins da Anthropic · use as skills de plugin que já estão na conta
- 12/12/2026 · A sessão do WhatsApp do robô caiu sozinha depois de trocar o chip de aparelho · reconectar pelo `/admin` > Gerar código; trocar de Wi-Fi não derruba
- 12/12/2026 · Duas barbearias com o mesmo endereço sobrepõem os pinos no mapa · conferir endereços duplicados antes de ativar uma barbearia
- 12/12/2026 · O botão do painel de admin se chama "Gerar código", não "Conectar" · conferir o nome real na tela antes de orientar o Drew
- 11/12/2026 · Diálogo sem botão de fechar prendia o barbeiro · `abre()` agora coloca um X automático; todo diálogo novo precisa de saída
- 11/12/2026 · Os testes de `dev/tools/real/` precisam do `serve.py` rodando e `novos.py` falha à noite · rodar a partir de `dev/tools/real` e ignorar `novos.py` fora do horário comercial

## 17/12/2026 — Recusa não chegava ao cliente (meta_132001)
- O modelo de cancelamento na Meta se chama `agendamento_cancelado_cliente_v` (sem o "2"). O código mandava `_v2` e a Meta respondia 132001 (modelo não existe). Corrigido no código e na função `notificar` v56.
- Lição: antes de ligar um modelo, abrir os detalhes dele no Gerenciador do WhatsApp e copiar o nome exato; a lista corta nomes longos.
- Push do barbeiro vai para todos os aparelhos da barbearia (`push_subs` não tem `barber_id`). Para cada barbeiro receber só os clientes dele, precisa de migração (coluna `barber_id`) — pendente de aprovação do Drew.

## 17/12/2026 — Caminho completo do WhatsApp auditado
- Caso 13:17/13:19 (`37cd3e33`): o toque Confirmar chegou e foi gravado (whatsapp_meta), mas o agendamento tinha `whatsapp_opt_in=false` (feito antes de a caixinha virar obrigatória), então nada foi enviado ao cliente. Agendamentos novos já saem com opt-in.
- Recusar falhava por nome de modelo (_v2 → _v). Confirmar sai 1 a 2 s depois do toque.
- Migração 018 + webhook v25: grava recibos da Meta (meta_status, meta_enviada_em, entregue_em, lida_em, falha_entrega) com o horário da própria Meta. Use para provar entrega real.

## 18/12/2026 — Caminho do WhatsApp conferido com recibos da Meta
- Desde 17/12 18h: 12 envios (barbeiro e cliente), 12 entregues e lidos. 1 toque de Confirmar pelo WhatsApp (Bryan, 20:21:37) gravou e o cliente recebeu. Nenhum erro no webhook (38 chamadas, todas 200), nenhum erro de pagamento (os únicos erros já registrados foram 132001 do nome do modelo e 2500 da configuração, ambos de 17/12 e corrigidos).
- Tempo: nosso lado 0,5 a 1,2 s; a Meta segura toda mensagem ~50 s antes de enviar (sent); a entrega no celular sai ~1 s depois do sent. Vale igual para confirmação pelo app e pelo botão.
- Migração 021 + notificar v58: grava `meta_resposta` (message_status da resposta imediata da Meta) para provar se é retenção por avaliação de qualidade.
- 20/12/2026 · O número oficial (Cloud API) não tem aplicativo de conversa: texto que chega só existe se o webhook guardar. Antes da migração 023 essas mensagens eram perdidas.
- 20/12/2026 · A Meta manda o telefone com 55 na frente; na tela, tirar o 55 antes de formatar (senão vira "(55) 1191...").
- 20/12/2026 · Página nova do site: copiar o CSS e os componentes de uma página que já existe (ex.: /buscar) em vez de inventar estilo. O Drew rejeita visual "com cara de IA" (degradê, brilho, mockup colorido).
- 20/12/2026 · Canonical nunca aponta para um endereço que redireciona: como / redireciona para /buscar, o canonical e o sitemap usam /buscar.
- 20/12/2026 · Registro.br: o modo simples (Configurar endereçamento) não aceita TXT; é preciso o Modo avançado, que deixa o domínio "em transição" por alguns minutos (o site continua no ar).
- 20/12/2026 · Domínio novo exige liberar a origem nas edge functions com lista própria de CORS: a `ajuda` só aceitava dreewsolution.vercel.app e o chamado falhava em dreewsolution.com.br (só OPTIONS nos logs, nenhum POST). Corrigido na v3 (aceita .com.br e www). Ao criar função nova, incluir os três domínios.
- 25/12/2026 · Desde 20/12 a abertura do app saía sem estilo (logo solta e círculo preto): o build procurava `</style></head>` e o Google Analytics entrou no meio · o build agora usa o primeiro `</style>`; ao mexer no cabeçalho, conferir `#splash{` no `index.html`
- 26/12/2026 · Linhas finas entre os quadros do mapa aparecem quando algo acima dele tem altura com fração de pixel · usar `line-height` em pixels inteiros nos títulos do `/buscar`
- 26/12/2026 · Texto só para leitor de tela (`.sr`) fica fora do contador `.adm-badge` · dentro dele o `ajuda.py` lê "1 abertos" em vez de "1"
- 26/12/2026 · `sw.js` guarda qualquer página que não seja `/buscar` como `/index.html`: quem abre `/termos` e fica sem internet pode ver os termos no lugar do app · correção pendente, falta o OK do Drew
- 26/12/2026 · Texto `.sr` dentro de tabela com `overflow-x:auto` escapa da caixa e faz a página inteira rolar de lado · a célula precisa de `position:relative`; no tablet os botões do controle das barbearias ficam um embaixo do outro
- 26/12/2026 · O banco falso não recalculava a mensalidade ao trocar de plano e o print mostrava R$ 69,90 no Pro · agora o `mock.js` imita o `preco_por_tamanho` quando `preco_auto` é verdadeiro, e o `gratis.py` cobra os R$ 89,90
- 26/12/2026 · Texto livre do número do app para o barbeiro só chega até 24 h depois da última mensagem dele: 9 de 15 avisos de entrega falharam com `meta_131047` · aviso importante vai por modelo aprovado ou notificação do app. Nos testes, cliente e barbeiro no mesmo navegador dividem a permissão de notificação
- 26/12/2026 · Os registros do Supabase neste plano só guardam 24 h: "sem erro" em dias mais antigos não quer dizer nada · para achar bug de cadastro, olhar no mesmo dia. Safari se testa com o WebKit do Playwright (`playwright install webkit`).
- 27/12/2026 · Bloco novo no Hoje empurra a "Fila de hoje": o `atendimento.py` exige que ela comece até a 2ª tela do celular · compactar o que está acima em vez de afrouxar o teste
- 27/12/2026 · Teste que falha "às vezes" pode ser defeito real: o redesenho da tela perdia o foco do teclado nos títulos dos Ajustes, porque `guardaFoco` não conhecia `data-aj-abre` · repetir e investigar antes de culpar a lentidão
- 27/12/2026 · Conferir só posição e fundo do mapa não basta: borda, zoom, cor e letra herdadas tinham mudado um pouco · antes de publicar, comparar todas as peças do `.mapa-w` com a versão da `main`

- **29/12/2026:** `dev/tools/real/atendimento.py` já falhava antes do visual novo ("Fila de hoje" abaixo da segunda tela quando há vez, pedidos e baixas ao mesmo tempo). O `design.py` passou a ler cor no formato `color(srgb …)`.
- 31/12/2026 · Quem fazia o teste com cartão não conseguia pagar o anual: a tela escondia o botão e a função recusava (`tem_debito_automatico`) · ao anunciar um caminho no site, conferir se ele existe para quem já tem cartão ativo.
- 31/12/2026 · `atendimento.py` já falha na v72: "Fila de hoje" começa em y=1833, abaixo da 2ª tela · problema antigo, ainda sem correção.
