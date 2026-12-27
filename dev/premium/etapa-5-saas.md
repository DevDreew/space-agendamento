# Etapa 5: aplicativo SaaS, planos e modo gratuito

Publicada em 26/12/2026 com o "aprovo" do Drew: migração 024, função `cobranca` v36 e site (cache `space-v67`).

## Planos

| | Grátis | Solo | Pro |
| --- | --- | --- | --- |
| Preço | R$ 0 | R$ 69,90 | R$ 89,90 |
| Barbeiros | 1 | 1 | até 4 (R$ 15 por barbeiro a mais) |
| Página com serviços e preços | sim | sim | sim |
| Marcar à mão no painel | sim | sim | sim |
| Cliente marca pelo link | não | sim | sim |
| WhatsApp automático | não | sim | sim |
| Mapa | não | sim | sim, com 30 dias de destaque no começo |
| Resultados, clube, produtos, sinal no Pix, QR | não | sim | sim |

- Teste de 10 dias: começa quando o Mercado Pago autoriza o cartão. A primeira cobrança é marcada para o fim dos 10 dias. Uma vez por barbearia.
- Sem cartão: dá para pagar o primeiro mês no Pix. Não tem teste nesse caminho.
- O dono do app pode liberar 10 dias sem cartão em Barbearias.
- Barbearias que já existem continuam como estão.

## Para publicar, nesta ordem

1. Aplicar `supabase/024_modo_gratis.sql`.
2. Publicar a função `cobranca`.
3. Levar a branch para a `main` (cache `space-v67`).
4. Criar uma barbearia de teste, cadastrar um cartão de verdade, conferir os 10 dias e a data da cobrança, e cancelar.

Se o site subir antes do banco, as páginas prometem 10 dias e o cadastro ainda dá 15.

## Desenho

- Fundo separa os blocos: `--carvao` no bloco e `--tile` no que se toca. Sem borda.
- Raios: 8, 14 e 20 px; botão em pílula.
- Números em Figtree. Fonte de placa só no nome da barbearia e na comanda.
- Mapa e navegação sem mudança: mesma posição, tamanho, cores e cantos.
