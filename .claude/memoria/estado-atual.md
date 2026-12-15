# Estado atual do DreewSolution

Como o projeto funciona **hoje**. Quando algo mudar, edite a linha certa (não acumule versões antigas aqui; o histórico vai em `decisoes.md`).

Última revisão: 14/12/2026 (noite)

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
  - Cliente marca: o WhatsApp **do cliente** abre com o pedido pronto para o barbeiro, com o link do painel (`CLIENTE_ENVIA_ZAP=true`, `msgPedido`). A tela final diz "Falta só um passo" com o botão Enviar no WhatsApp.
  - Cliente cancela em Meus horários: o WhatsApp dele abre com o aviso para o barbeiro.
  - Barbeiro aceita, recusa, cancela ou remarca no painel: o WhatsApp **dele** abre com a mensagem pronta para o cliente (com link).
- Toda mensagem ao cliente leva o link:
  - confirmou, lembrete, remarcou, editou: "Caso não consiga vir, cancele pelo link, por gentileza:" + `/<slug>#meus`
  - cancelou ou recusou: "Gostaria de remarcar outro horário? Escolha aqui:" + link de agendar com o mesmo barbeiro
- Links de WhatsApp (`wa()` e `waTexto()` em `app.js`): no Android, `intent://` **sem** `package=com.whatsapp`, para abrir o WhatsApp ou o Business (o que estiver instalado); no iPhone, `whatsapp://`; no computador, `api.whatsapp.com`.
- Saudação padrão "Olá, Nome!" com o primeiro nome em maiúscula certa (funções `ola()`, `titulo()`, `quandoTxt()` em `dev/src/app.js`).
- **Número do app (chip da empresa) é só âncora:** conectado, mas não envia nem responde nada.
  - Banco: trigger `zap_fila_bloqueia_ancora` bloqueia tudo que entra em `zap_fila`; `robo_resposta` ignora tudo.
  - Edge function `notificar` (v24): `ENVIA_ZAP = false`, `zapCliente` não envia.
  - No app, `Store.zapAuto` é sempre `false`: o app não depende do robô (antes, o robô online fazia o app pular o envio pelo cliente).
- O WhatsApp pessoal do Drew nunca envia nem recebe mensagens de barbearias.

## Robô do WhatsApp

- Roda no Google Cloud, máquina `dreew-robo`, serviço systemd `dreew-robo` (liga sozinho, não precisa de SSH aberto).
- **Versão 5, modo âncora:** não envia, não responde, não marca como lida, recusa ligações, bloqueia sozinho golpe e spam (link, Pix, código, prêmio, arquivo, 5 mensagens seguidas; até 30 bloqueios por dia).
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
- Build: `python3 dev/build.py --real`. `sw.js` `CACHE` atual: `space-v46` (aumentar a cada publicação).
- Testes: `python3 dev/tools/test.py` e `dev/tools/real/*.py` (subir `python3 serve.py` em `dev/tools/real`). `auditoria.py` clica em todos os botões. `novos.py` depende da hora do dia.

## Em aberto

- Empresa de agentes de IA ("Sala dos agentes"): decidido rodar no Claude, não dentro do site. Ainda não construída.
- Ofertas sem resposta: alerta quando o robô desconectar, ligar ou desligar o lembrete das 8h, mudar o limite de 30 dias para o cliente marcar, login por barbeiro (`nome@barbearia`).
- Redesenho visual do painel: o Drew pediu para deixar por último.
