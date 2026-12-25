# App premium · Etapa 1: diagnóstico, mapa das telas e plano

Feito em 25/12/2026, na branch `app-premium`. Nada do app foi alterado. Os prints usam banco falso e ficam fora do repositório, que é público.

## O que você já tinha visto

| O que você apontou | Situação |
| --- | --- |
| Ajuda cobre preços no celular | Confirmado. Fica sobre a coluna dos preços e também sobre os avisos e o cartão de Continuar |
| Ícone de endereço sem endereço | Confirmado, no celular e no computador (`app.js:343`) |
| Faltam equipe e horário de funcionamento | Confirmado. Já existem no código, mas ficam escondidos abaixo de 900 px (`app.css:853`) |
| Tudo em maiúscula, com o mesmo peso | Confirmado. 30 regras de CSS forçam maiúsculas. O título principal do /admin já não usa |
| /admin corta e esconde abas | Confirmado. Cabem 352 de 582 px: Mensalidades, Contas e Ajustes ficam fora, e a aba aberta não rola até aparecer |
| A mesma barbearia se repete nos avisos | Confirmado. No teste, 2 barbearias ocuparam 9 de 10 avisos |
| `app.js` e `app.css` enormes | Confirmado. 330 KB e 92 KB; 54 linhas do `app.js` passam de 800 caracteres |

## Problemas por gravidade

### Grave
1. **Barbearia nova nasce com dados inventados.** O cadastro copia 3 barbeiros (Rafael, Diego, Vitor), 5 serviços com preço e 2 clubes (R$ 99 e R$ 149). O cliente vê tudo como real até o barbeiro trocar (`app.js:53` e `1162`).
2. **Barbeiro não vê o pedido sem rolar.** Com 2 barbeiros atendendo, o primeiro pedido começa em 923 px e o botão Aceitar em 1090 px; o menu começa em 782 px.
3. **Toda janela abre no canto de cima à esquerda**, no celular e no computador. A regra geral `margin:0` anula a centralização (`app.css:14`).
4. **Ajuda por cima do conteúdo** em todas as telas do cliente e do barbeiro no celular.
5. **/admin no celular**: abas escondidas e avisos repetidos.
6. **O build no Windows gera um app diferente.** Ele não encontra o conversor para celulares antigos, mostra só um aviso e continua. Publicar daqui assim pode quebrar o app em aparelhos antigos (`dev/build.py:20`).

### Médio
7. **Botão "Pedir este horário" fora do alcance**: aparece em 1045 px numa tela de 844 px.
8. **Endereço oficial aponta para um redirecionamento.** `dreewsolution.com.br` leva para `www.dreewsolution.com.br`, mas o canonical e o sitemap usam o endereço sem www. Isso atrapalha o Google.
9. **Sem internet, a página errada pode abrir.** O `sw.js` guarda /barbearias, /termos e /privacidade no lugar do app (`sw.js:16`).
10. **Textos vencidos no /admin**: dizem que o número do app não envia nem responde, mas o WhatsApp oficial está ligado desde 17/12.
11. **Mensalidade vencida**: em Ajustes aparece "vence em 16/12" depois da data; em Hoje aparece "venceu".
12. **Ajustes do barbeiro tem 8.485 px no celular**, cerca de 10 telas seguidas.
13. **Cartão de barbearia no /admin**: 11 ou mais linhas de dados e mais de 10 botões, com 2 dourados disputando atenção.
14. **Tabelas do /admin cortam colunas** no celular (vencimento e situação).

### Leve
15. Preço do serviço marcado encosta e corta na borda.
16. Botão "Ligar robô no computador" sem ícone (`play` não existe na lista).
17. Título "Configurações" sem nada embaixo em Mensalidades.
18. Três variáveis de CSS usadas e nunca definidas (`--corpo`, `--texto-2`, `--ouro-esc`): parte dos textos sai em outra fonte ou cor.
19. 24 tamanhos de letra e 26 variações de raio no CSS, sem escala.
20. No computador, sobra um vazio à direita na página do cliente.
21. Contraste: só um texto abaixo de 4,5:1 nas telas medidas (atendimento já passado em Hoje, 3,77:1).

Sem problema: não há rolagem lateral de 360 a 1366 px nas telas medidas, nem erro de JavaScript.

## Mapa das telas

- **/buscar**: busca, filtros, mapa, lista de barbearias, rota
- **/barbearias**: planos, recursos, três passos, perguntas
- **/nome-da-barbearia (cliente)**
  - Agendar: início (horários livres, serviços, clube, produtos) > dia e horário > comanda e dados > pedido enviado
  - Meus horários: próximos, concluídos, cancelados, conta, minhas barbearias
  - Cheguei e modo balcão (tablet)
  - Janelas: remarcar, cancelar, avaliar, ajuda
- **/nome-da-barbearia/painel (barbeiro)**
  - Acesso: entrar, criar conta, recuperar senha, criar barbearia
  - Hoje, Agenda, Clientes, Resultados, Ajustes
  - Janelas: novo horário, atendi sem horário, detalhe, remarcar, serviços, vender, fechar dia, ajuda
- **/admin (dono)**: Início, Barbearias, Chamados, Análise, Mensalidades, Contas, Ajustes
- **Avulsas**: termos, privacidade, barbearia não encontrada, agenda indisponível

## Plano

**Etapa 2, fundação do código.** Partir o código na ordem em que ele já está:

| Arquivo novo em `dev/src/js` | Linhas de hoje no `app.js` |
| --- | --- |
| 01-base | 1 a 56 |
| 02-mapa | 57 a 110 |
| 03-dados | 111 a 287 |
| 04-cor-e-clube | 288 a 298 |
| 05-regras-de-horario | 299 a 330 |
| 06-cliente | 331 a 420 |
| 07-produtos | 421 a 502 |
| 08-barbeiro | 503 a 610 |
| 09-dialogos | 611 a 702 |
| 10-notificacoes | 703 a 733 |
| 11-dono | 734 a 890 |
| 12-acesso-e-tela | 891 a 929 |
| 13-acoes | 930 a 1183 |
| 14-convite-app | 1184 a 1220 |
| 15-ajuda-e-chamados | 1221 ao fim |

O CSS segue a mesma lógica, sem mudar a ordem das regras. Prova: `index.html` idêntico, fora a versão. O método já foi testado: reconstruir a `main` nesta máquina deu um arquivo idêntico ao publicado, depois de apontar o build para o `npx.cmd`.

**Etapa 3, sistema de design.** Escala única de letra, espaço, raio e estados; página de amostra. Já resolve os itens 3, 4, 15, 18 e 19.

**Etapa 4, telas.**
1. Cliente: itens 1 (parte visual), 4 e 20, mais equipe, funcionamento e endereço
2. Agendamento: item 7
3. Barbeiro: itens 2, 11, 12 e 21
4. /admin: itens 5, 10, 13, 14, 16 e 17
5. /buscar e /barbearias: item 8; o mapa só com prévia separada

O item 9 (`sw.js`) entra na publicação.

## Testes antes de mexer em qualquer coisa

- `test.py`: TUDO OK. Teste em Node do WhatsApp: 6 de 6.
- Roteiros de `dev/tools/real`: 38 de 43 passam. A auditoria fez 605 cliques em celular, tablet e computador, com 0 achados e 0 erros de JavaScript.
- 5 roteiros já falham na `main`, antes deste trabalho:

| Roteiro | Motivo |
| --- | --- |
| `design.py` | Pega 2 animações fora do padrão (barrinha do aviso e botão Ajuda), contadas em 2 páginas. O teste está certo |
| `plano.py` | O banco falso tem vencimento fixo em 16/12/2026, que já passou. Com data anterior, passa |
| `reagendar.py` | Espera "Oi, Lucas!"; o app diz "Olá, Lucas!" |
| `teste_real.py` | Espera uma frase trocada em 14/12 |
| `zapauto.py` | Testa o envio pelo robô, desligado por decisão |

Além disso, 5 roteiros do mapa precisam de arquivos (`/tmp/lf` e `/tmp/tile.png`) que não estão no repositório; com eles, passam. Todos têm caminhos de Linux, então aqui rodei numa cópia adaptada.
