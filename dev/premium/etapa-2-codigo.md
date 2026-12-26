# Etapa 2: código organizado

O app não mudou para quem usa. O `index.html` gerado com os arquivos novos saiu **idêntico** ao da `main`, fora o número da versão.

- `dev/src/js` (15 arquivos) e `dev/src/css` (13 arquivos), um por assunto. O número no nome é a ordem de montagem.
- `dev/build.py` funciona em Linux e Windows e para com erro se a conversão para celulares antigos falhar. Antes, seguia em silêncio.
- `python dev/tools/todos.py` roda todos os testes e liga o servidor sozinho.
- Barbearia nova começa sem barbeiros, serviços e clubes de exemplo. O painel mostra o passo a passo e o cliente vê "Agenda em preparação". Barbearias atuais não mudam.

## Testes ajustados e motivo

| Roteiro | Motivo |
| --- | --- |
| `plano` | A data de vencimento falsa era fixa (16/12/2026) e venceu. Agora é sempre daqui a 6 dias |
| `reagendar` | O app passou a dizer "Olá" e tirou o nome do barbeiro da mensagem (commit `41d7616`). O link com o barbeiro continua sendo conferido |
| `teste_real` | O texto do pedido enviado mudou para "Seu pedido já chegou para" |
| `zapauto` | Cobrava o robô antigo ligado. Ele foi desligado |
| `novos`, `manual_prints` | O convite de notificações cobria o botão em computador lento. Ele continua testado em `aviso_app` |
| banco falso | Preenche barbeiros e serviços nos roteiros, porque a loja nova agora nasce vazia. `loja_nova` testa a loja vazia |
