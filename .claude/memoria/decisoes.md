# Decisões do DreewSolution

Uma linha por decisão, a mais nova no topo: `- DD/MM/AAAA · decisão · por quê`. Decisão que muda outra: escreva a nova e diga qual substitui.

- 26/12/2026 · Três planos em quadros (Grátis, Solo R$ 69,90, Pro R$ 89,90), teste de 10 dias em vez de 15 e só com cartão; barbearia nova começa no Grátis e as atuais não mudam · pedido do Drew: o grátis tem pouca função para a pessoa comprar. O que entra no Grátis e os 30 dias de destaque do Pro são proposta, aguardando o Drew
- 26/12/2026 · Visual de aplicativo: blocos sem borda, botões em pílula, sem faixa listrada nas telas · pedido do Drew com fotos de referência; o mapa fica como está até ter prévia aprovada
- 19/12/2026 · Número do app continua mandando a confirmação ao cliente; o barbeiro passa a ver o status de entrega no painel, recebe aviso de volta no WhatsApp e tem botão para falar com o cliente pelo número dele · os barbeiros não sabiam se a confirmação chegava. Envio pelo número do próprio barbeiro (Coexistência da Meta) fica para depois da verificação da empresa
- 17/12/2026 · Cliente sempre recebe confirmação/recusa/cancelamento no WhatsApp oficial (sem caixinha; aviso no formulário) · pedido do Drew ("é obrigatório"). Privacidade atualizada; agendamentos antigos continuam com o opt-in que tinham
- 15/12/2026 · WhatsApp oficial Meta com robô avisando barbeiro, confirmação/recusa no WhatsApp e aviso automático ao cliente com opt-in · pedido do Drew; substitui “nada de Meta”, “robô nunca manda para cliente” e confirmação só pelo painel. Código preparado e desligado até templates aprovados, migração e segredos
- 15/12/2026 · Robô (chip do app) volta a enviar, mas só avisos para barbeiros cadastrados; cliente não recebe nada do robô · substitui "chip conectado mas calado" (012). Pedido do Drew: o barbeiro recebe tudo no WhatsApp, confirma pelo painel e manda a confirmação ao cliente com 1 toque. Envio só para barbeiros é o uso de menor risco de bloqueio
- 15/12/2026 · API oficial do WhatsApp (Meta) em estudo pelo Drew para o futuro (utilidade ≈ R$ 0,035 por mensagem no Brasil)
- 14/12/2026 (noite) · O cliente volta a não abrir WhatsApp ao marcar · substitui a decisão da tarde: o Drew quer tudo automático, sem o cliente fazer nada. Próximo passo em estudo: envio automático pelo WhatsApp do próprio barbeiro
- 14/12/2026 · O cliente passa a enviar o pedido e o cancelamento ao barbeiro pelo WhatsApp dele (mensagem pronta com link do painel) · substitui "o cliente nunca envia WhatsApp": com o número do app calado, o barbeiro não ficava sabendo dos pedidos. Pedido do Drew: só cliente e barbeiro conversam
- 14/12/2026 · Agentes de IA da empresa vão rodar no Claude (rotinas agendadas), não dentro do site · mais seguro, sem chave de API no site, sem custo extra e com ferramentas reais (banco, testes, código)
- 14/12/2026 · Skills do projeto passam a ser genéricas e leem `CLAUDE.md` e `.claude/memoria/` · servem para qualquer área e aprendem o projeto com o tempo
- 14/12/2026 · Pacote caveman removido; as 6 skills de engenharia viraram a skill única `engenharia` · o resto dependia de serviço de terceiros (Caveman Cloud) ou conflitava com o português e as skills do projeto
- 14/12/2026 · Robô versão 5 em modo âncora (não envia, não responde, recusa ligações, bloqueia golpe) · o Drew não quer o número da empresa recebendo nada das barbearias e quer proteção contra spam e golpe
- 14/12/2026 · Nome da barbearia do Bryan corrigido para "Barbearia Bryan" (a pedido do Drew) · aparecia "barbearia bryan" nas mensagens
- 14/12/2026 · 6 mensagens velhas de sábado na fila foram marcadas como canceladas (não apagadas) · sairiam com 2 dias de atraso se o robô voltasse a enviar
- 14/12/2026 · Todas as mensagens ao cliente em português revisado e com link de cancelar ou remarcar · pedido do Bryan: o cliente volta na conversa e usa o link
- 13/12/2026 · Plano do app Solo ou Barbearia (migração 014)
- 13/12/2026 · Site sem degradê, sem vidro e sem azul; barra do painel preta com dourado
- 12/12/2026 · Número do app conectado, mas calado (migrações 011 e 012) · substitui o modelo em que o robô mandava pedidos ao barbeiro e confirmações ao cliente
- 12/12/2026 · Segurança: cabeçalhos do site, funções com segredo, limite por barbearia (migração 013)
- 12/12/2026 · Barbeiro com liberdade total para remarcar, editar e dar baixa em qualquer dia · ele precisava corrigir marcações erradas e remarcar quem não veio
- 12/12/2026 · Space Barberia inativa e fora do mapa (pedido do Drew) · clientes da Bryan caíam na Space porque as duas têm o mesmo endereço
- 12/12/2026 · Link de barbearia nunca cai em outra barbearia; sem barbearia vai para o mapa
- 11/12/2026 · Horário noturno com adicional, marcado só pelo barbeiro · pedido do Bryan
- 11/12/2026 · Toda janela do painel tem botão de fechar
- 11/12/2026 · Robô do WhatsApp no Google Cloud com serviço que reinicia sozinho


## 17/12/2026 — Mapa da página /buscar volta ao original
- Tentei mapa claro preto e branco, depois colorido, depois escuro "modo carro" com layout de tela cheia no celular. O Drew pediu para voltar tudo como estava. Próximas mudanças no mapa: mostrar prévia e esperar aprovação antes de publicar.

- 19/12/2026 · Página de vendas separada (/barbearias) em vez de mudar a página inicial: a página inicial continua sendo o mapa para clientes.
- 20/12/2026 · Contato do site (dúvidas, termos, privacidade) é o número do app, com caixa de entrada no /admin. Escolha do Drew (opção 1 + caminho B). O número pessoal do Drew sai do site.
- 20/12/2026 · Google Analytics só nas páginas públicas e de agendamento, nunca nos painéis de barbearia/admin; privacidade cita o GA. Sem conector pago de GA/Search Console por enquanto: Drew manda prints e o agente de SEO analisa.
- 21/12/2026 · SEO: endereço oficial de cada barbearia é https://dreewsolution.com.br/<slug>. Os links de `notificar` e `cobranca` continuam no domínio antigo até conferir os modelos do WhatsApp na Meta.
- 25/12/2026 · Código dividido em `dev/src/js` e `dev/src/css`; dourado só na ação principal, no item ativo e no número mais importante; fonte de placa só em nome, horário e valor; barbearia nova sem dados de exemplo · app premium, etapas 2 e 3
- 26/12/2026 · Etapa 4 com um commit por tela e acessibilidade em todas; o mapa e a navegação do `/buscar` guardam as cores antigas (`.mapa-w,.nav`) · o desenho do mapa só muda com prévia e aprovação
- 27/12/2026 · Padrão das telas: um bloco amarelo com o número mais importante, até 3 anéis com taxas, ações em botões redondos com nome embaixo, colunas cinza com só a maior amarela, avatar nas listas; sem dado, mostra "ainda sem dados" · referências MindFlow e Monex que o Drew mandou
- 27/12/2026 · Toda publicação vira uma versão numerada: etiqueta no GitHub com o número do `CACHE` e linha em `VERSOES.md` (v63 a v68 já criadas) · pedido do Drew: "sempre salva nosso projeto colocando versões"
