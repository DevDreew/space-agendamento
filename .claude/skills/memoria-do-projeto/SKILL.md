---
name: memoria-do-projeto
description: "Memória de longo prazo do projeto, que todo agente lê antes de trabalhar e atualiza ao terminar: estado atual, decisões, pedidos de clientes e aprendizados. Use no começo e no fim de qualquer tarefa em um projeto que tenha a pasta .claude/memoria, e quando perguntarem o que já foi feito, decidido ou pedido."
---

# Memória do projeto

Os agentes não lembram das conversas anteriores. A memória do projeto fica em arquivos dentro do próprio projeto, em `.claude/memoria/`, e é assim que todos os agentes aprendem o que já foi feito, ao longo do tempo. Funciona em qualquer projeto: se a pasta não existir e o trabalho for contínuo, crie com os quatro arquivos abaixo.

| Arquivo | O que guarda | Como atualizar |
| --- | --- | --- |
| `estado-atual.md` | Como o projeto funciona **hoje** | Edite a linha que mudou. Não acumule versões velhas |
| `decisoes.md` | Decisões e o porquê | Linha nova no topo: `- DD/MM/AAAA · decisão · por quê` |
| `pedidos.md` | Pedidos de clientes, usuários e do dono, e a situação de cada um | Linha nova no topo ou atualize a situação |
| `aprendizados.md` | Erros, surpresas e como evitar de novo | Linha nova no topo: `- DD/MM/AAAA · o que aconteceu · o que fazer` |

## No começo de toda tarefa

1. Leia `estado-atual.md` inteiro (é curto de propósito).
2. Procure em `decisoes.md`, `pedidos.md` e `aprendizados.md` as palavras da tarefa (por exemplo `grep -i "whatsapp" .claude/memoria/*.md`).
3. Se a tarefa contrariar uma decisão registrada, avise o dono antes de fazer. Ele pode ter mudado de ideia, mas precisa saber.
4. O que está na memória é ponto de partida, não verdade absoluta: confira no código e no banco antes de afirmar.

## No fim de toda tarefa (antes do commit)

Atualize só o que mudou de verdade:

- O funcionamento do projeto mudou → edite `estado-atual.md` e a data de "Última revisão".
- Houve uma escolha entre caminhos → linha em `decisoes.md`.
- Chegou ou foi resolvido um pedido → `pedidos.md`.
- Algo deu errado, surpreendeu ou custou tempo → `aprendizados.md`.

Inclua os arquivos da memória no mesmo commit do trabalho.

## Regras

- **Nada de segredo:** sem chave, senha, token, código de verificação ou link de pagamento.
- **Nada de dado pessoal de cliente:** sem telefone, e-mail ou nome completo de cliente final. Nome de empresa e de barbearia pode. Se o repositório for público, vale em dobro.
- **Só fatos:** o que foi feito, decidido ou pedido. Nada de suposição ou plano que ninguém aprovou.
- **Curto:** uma linha por item. `estado-atual.md` com no máximo umas 150 linhas; quando passar disso, resuma.
- **Nunca apague histórico** de `decisoes.md`, `pedidos.md` e `aprendizados.md`. Para corrigir, escreva uma linha nova que diga o que mudou.
