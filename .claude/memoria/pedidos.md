# Pedidos de barbeiros, clientes e do Drew

Uma linha por pedido, o mais novo no topo: `- DD/MM/AAAA · quem · pedido · situação`. Situação: **feito**, **em andamento**, **aguardando o Drew** ou **não vamos fazer** (com motivo). Sem telefone nem dado pessoal de cliente: o repositório é público.

- 26/12/2026 · Drew · Visual igual às fotos de referência, sem cara de IA; conferir em todos os aparelhos e procurar bugs de cadastro, conta e API · feito e publicado em 27/12 (branch `visual-novo`, aguardando aprovação da prévia)
- 26/12/2026 · Drew · App com cara de SaaS: admin com gráfico ao vivo e controle das barbearias, gráfico fácil para o barbeiro, visual novo do cliente e do site, três planos com modo grátis, agentes e skills de design · feito e publicado em 26/12 com o "aprovo" (cache space-v67)
- 24/12/2026 · Drew · App premium em 4 etapas (diagnóstico, fundação do código, sistema de design, telas) · feito (publicado em 26/12)
- 19/12/2026 · Drew · Barbeiro saber se a confirmação chegou ao cliente (status no painel, aviso de volta, botão falar com o cliente) · feito
- 20/12/2026 · Drew · Responder pelo número do app quem escreve para ele (caixa de entrada no /admin) e tirar o número pessoal do site · feito
- 20/12/2026 · Drew · Página /barbearias com as mesmas cores e cara do resto do site · feito
- 19/12/2026 · Drew · Página de vendas para barbeiros (/barbearias) para conseguir barbearias novas · feito
- 19/12/2026 · Drew · Envio da confirmação pelo número do próprio barbeiro (Coexistência da Meta) · aguardando o Drew (depois da verificação da empresa)
- 15/12/2026 · Drew · Mensagem automática de cada cliente para o barbeiro, confirmação/recusa no WhatsApp e aviso automático ao cliente, com link direto de remarcar por barbearia/agendamento · em andamento (migração, segredos, Edge Functions desligadas e webhook prontos em 15/12; falta aprovação dos templates, publicar o app na Meta, teste controlado e publicar o front)
- 14/12/2026 · Drew · Opção de baixar o app e lembrete de ativar notificação, no estilo da notificação do iPhone com a barrinha carregando · feito
- 14/12/2026 · Drew · Botões de compartilhar o link (WhatsApp, Instagram, Facebook) e campo do Instagram da barbearia, em vez de copiar e colar · feito
- 14/12/2026 · Drew · O barbeiro não ficava sabendo dos agendamentos: receber cada pedido no WhatsApp e confirmar ou cancelar pelo painel · feito (cliente envia o pedido pelo WhatsApp dele)
- 14/12/2026 · Drew · Empresa de agentes de IA (CEO, engenharia, marketing, financeiro, vendas e outros) que aprende o projeto com o tempo · em andamento (memória e skills feitas; rotinas ainda não)
- 14/12/2026 · Drew · Proteger o número da empresa contra spam e golpe, sem receber nada das barbearias · feito (robô v5)
- 14/12/2026 · Drew · Mensagens ao cliente em português correto, com maiúsculas e minúsculas certas · feito
- 14/12/2026 · Bryan · Mensagem de confirmação com o link para o cliente cancelar ou marcar o próximo corte · feito
- 14/12/2026 · Drew · Mensagem de barbeiro que cancelou: "Gostaria de remarcar outro horário?" com link; que confirmou: "Caso não consiga vir, cancele pelo link, por gentileza" · feito
- 12/12/2026 · Bryan · Remarcar cliente que não veio ontem para hoje, sem limite · feito
- 12/12/2026 · Bryan · Clientes caindo na página da Space · feito (Space inativa e correção de links)
- 11/12/2026 · Bryan · Adicional noturno (R$ 10 ou R$ 15) para atender fora do horário, só o barbeiro marca · feito
- 11/12/2026 · Drew · Manual do barbeiro com imagens · feito
- 11/12/2026 · Drew · Login do barbeiro no formato `nome@barbearia` · aguardando o Drew
- 11/12/2026 · Drew · Redesenho visual do painel · aguardando o Drew (deixar por último)

## 17/12/2026 — Central de ajuda com IA
- Drew pediu feedback/ajuda no site com IA que responde barbeiro e cliente sobre o app e abre chamado; chamados num portal na conta de dono. Escolhas: IA Claude (Anthropic); aviso só no portal; e-mail de referência endrewfaisca0@gmail.com; robô só responde e abre chamado (não mexe em dados).
- Pendente: Drew cadastrar `ANTHROPIC_API_KEY` no Supabase. Sugestões do Samuka para a página /buscar (mapa em tela cheia estilo Google Maps, busca fixa com atalhos, lista por proximidade com GPS, cores preto + laranja/amarelo vivo) ficaram anotadas, não feitas.
- Pedido do Bryan: esconder o domínio DreewSolution (domínio próprio por barbearia). Aguardando decisão do Drew.
- 20/12/2026 · Drew: daqui pra frente foco só em agentes e site. Pediu Google Analytics e Search Console no site (GA instalado; Search Console em verificação).
- 21/12/2026 · Drew: "pode fazer tudo" nas 3 melhorias do SEO semanal (link para /barbearias, canonical por barbearia, og:image e redirecionamento). Feito.
- 25/12/2026 · Drew · Etapas 2 e 3 do app premium sem parar entre elas, com todas as sugestões aceitas · feito e publicado em 25/12 com o "aprovo" (cache space-v64)
- 26/12/2026 · Drew · Etapa 4 inteira (cliente, barbearia, admin e site), commit em cada tela e mais acessibilidade · feito e publicado em 26/12 com o "aprovo" (cache space-v65)
- 26/12/2026 · Drew: aviso de entrega ao barbeiro por notificação do app, notificação padrão para todo cliente e o aviso virar modelo aprovado da Meta · notificação feita e publicada (webhook v29, cache space-v66); modelos prontos para o Drew enviar à Meta
- 27/12/2026 · Drew · Levar a interface nova para o site todo, com o painel do barbeiro e o admin nos mesmos visuais · feito e publicado em 27/12 com o OK do Drew ("pode publicar nosso app no site oficial, envia para github", cache space-v68)
- 27/12/2026 · Drew · Testar o mapa no iPhone · o escuro não aparecia no Safari; correção pronta na branch `mapa-iphone` (v69), falta o "aprovo"
