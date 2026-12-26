# Etapa 3: sistema de design

As variáveis ficam no começo de `dev/src/css/01-base.css`. Amostra: `python dev/premium/amostra.py` gera `dev/premium/etapa-3-prints/amostra.html` com o CSS real do app.

## Regras

- **Cor:** preto levemente quente. Dourado, ou a cor da barbearia, só na ação principal, no item ativo e no número mais importante. Sem azul e sem degradê.
- **Letra:** Big Shoulders Display (`--titulo`) só no nome da barbearia, em horários e em valores. O resto é Figtree (`--texto`). Sem maiúsculas forçadas.
- **Tamanhos:** `--t1` a `--t8` (12, 14, 16, 18, 22, 28, 36, 48). Nada abaixo de 12.
- **Espaços:** `--e1` a `--e8` (4, 8, 12, 16, 20, 24, 32, 48).
- **Raios:** `--r1` 6 (etiqueta), `--r2` 10 (botão e campo), `--r3` 14 (cartão e janela), `--r-pill`.
- **Toque:** 44 px no mínimo. Foco sempre visível.
- **Animação:** só `transform` e `opacity`, e nenhuma com movimento reduzido.

## Peças

| Peça | Classe | Regra |
| --- | --- | --- |
| Botão | `.btn`, `.sec`, `.perigo`, `.peq` | Um dourado por área |
| Campo | `.campo` | Nome visível; erro embaixo dizendo o que fazer |
| Lista | `.linha`, `.item` | Linhas, não cartões |
| Números | `.kpis` | Um quadro dividido por linhas |
| Etiqueta | `.pill` | Ícone e texto, nunca só cor |
| Janela | `dialog` | Centro no computador, sobe de baixo no celular |
| Aviso | `#toast`, `.mn-alerta` | |
| Vazio e carregando | `.vazio`, `.carregando` | Diz o próximo passo |
| Comanda | `.comanda` | Continua branca |

## Testes ajustados

- `encaixe` e `ux_prints`: "Novo horário" passou a dividir a linha do topo no celular e fica atrás do convite de notificações enquanto ele está aberto. Os dois roteiros agora começam com o convite já visto. Ele continua testado em `aviso_app`.

## Fica para a etapa 4

- Vários espaços ainda têm o valor antigo. Cada tela passa para a escala quando for redesenhada.
- O mapa, `/buscar` e `/barbearias` não mudaram.
