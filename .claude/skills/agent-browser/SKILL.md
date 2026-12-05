---
name: agent-browser
description: "Só para o app DreewSolution: testar o site no navegador com o programa agent-browser (abrir páginas, clicar, preencher, print, caçar erro). Use apenas quando o Drew pedir para testar ou revisar o DreewSolution no navegador."
allowed-tools: Bash(agent-browser:*)
---

# agent-browser

## Regras do DreewSolution (valem antes de tudo neste arquivo)

Esta skill trabalha só no app DreewSolution. Em qualquer outro projeto, ela não é usada.

**O projeto**
- SaaS de agendamento para barbearias. Hoje é um app web instalável (PWA) em JavaScript puro: `src/app.js`, `src/app.css` e `deploy/buscar.html` (página inicial com o mapa).
- Banco e funções: Supabase, projeto `yxfhlmgxgyystthnfhfd`. Site: https://dreewsolution.vercel.app (Vercel). Código: repositório DevDreew/space-agendamento.
- Antes de mudar qualquer coisa: ler o código e o banco atuais, manter o que já funciona, não recriar do zero e testar antes de dizer que está pronto.

**Dados e acesso**
- Nunca alterar os dados da barbearia Space nem bancos ativos sem o Drew pedir com essas palavras.
- Nunca apagar dados existentes.
- Só endrewfaisca0@gmail.com é dono e admin da plataforma.
- Cada barbearia só enxerga os próprios dados. O cliente tem uma conta única (WhatsApp e senha) ligada às barbearias dele.
- Nunca publicar segredos (por exemplo a robo_chave).

**Marca e telas**
- Cores: preto e dourado, com a coruja amarela (Dree). Sem azul.
- Textos do app profissionais e sem emoji. Mensagens de WhatsApp podem ter emoji.
- Nada de dado inventado como se fosse real e nada de botão sem função.

**Regras de produto**
- O mapa aparece só na página inicial. Quem entra pelo link de uma barbearia não vê outras barbearias.
- O cliente nunca envia WhatsApp. Quem envia é o número próprio do app ou o barbeiro, com um toque.
- O WhatsApp pessoal do Drew (11940039508) não envia nem recebe mensagens de barbearias.
- Nada de Meta e nada de n8n, a não ser que o Drew peça.
- Ao responder, dar links completos e clicáveis.

## Esta skill na equipe do DreewSolution

**Função desta skill:** testar o DreewSolution no navegador (abrir páginas, clicar, preencher, tirar print, caçar erro) quando o Drew pedir um teste ou uma revisão de qualidade.

**Limites:** Não muda código nem banco. Só funciona se o programa agent-browser estiver instalado (npm i -g agent-browser && agent-browser install); sem ele, avisar e seguir com os testes do próprio projeto (tools/real/*.py com Playwright). Não toma o lugar do Claude no Chrome nem do navegador do app. Nunca entra em contas reais nem envia mensagens.

**Não entra sozinha.** Só é usada quando o pedido é sobre o DreewSolution e cabe na função acima. Se o pedido for de outra função, deixar para a skill certa:

| Função | Skill |
| --- | --- |
| Banco, segurança, isolamento entre barbearias | saas-multi-tenant |
| Testar no navegador | agent-browser |
| Desenhar telas no Penpot | penpot-uiux-design |
| Prompt de design para Lovable, Cursor ou Bolt | design-prompt-generator-v2 |
| Estrutura do futuro app de loja (React Native) | react-native-architecture |
| Desempenho e detalhes do app React Native | vercel-react-native-skills |

Se o que esta skill recomenda bater de frente com as regras acima, valem as regras do DreewSolution.

Fast browser automation CLI for AI agents. Chrome/Chromium via CDP with accessibility-tree snapshots and compact `@eN` element refs.

Install: `npm i -g agent-browser && agent-browser install`

## Start here

This file is a discovery stub, not the usage guide. Before running any `agent-browser` command, load the actual workflow content from the CLI:

```bash
agent-browser skills get core             # start here: the loop, waits, common tasks, troubleshooting
```

The core guide ends with a table of references to load for detailed commands and flags. Use `agent-browser skills get core --full` only when you need every reference at once; it is several times larger.

The CLI serves skill content that matches the installed version. This stub cannot change between releases, which is why it only points at `skills get core`.

## Specialized skills

Load a specialized skill when the task falls outside browser web pages:

```bash
agent-browser skills get electron          # Electron desktop apps (VS Code, Slack, Discord, Figma, ...)
agent-browser skills get slack             # Slack workspace automation
agent-browser skills get dogfood           # Exploratory testing / QA / bug hunts
agent-browser skills get derive-client     # Record a HAR, derive a standalone API client for a site
agent-browser skills get webmcp-gen        # Build and validate WebMCP tools for a page
agent-browser skills get modern-web-guidance  # Apply Modern Web Guidance, then verify the page
agent-browser skills get vercel-sandbox    # agent-browser inside Vercel Sandbox microVMs
agent-browser skills get vercel  # Protected Vercel deployments and flag overrides
agent-browser skills get agentcore         # AWS Bedrock AgentCore cloud browsers
```

Run `agent-browser skills list` to see everything available on the installed version.

## Why agent-browser

- Fast native Rust CLI, not a Node.js wrapper
- Works with any AI agent (Cursor, Claude Code, Codex, Continue, Windsurf, etc.)
- Chrome/Chromium via CDP with no Playwright or Puppeteer dependency
- Accessibility-tree snapshots with element refs for reliable interaction
- Sessions, authentication vault, state persistence, video recording
- Specialized skills for Electron apps, Slack, exploratory testing, cloud providers
