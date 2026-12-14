---
name: agent-browser
description: "Testar qualquer site ou app web no navegador com o programa agent-browser: abrir páginas, clicar, preencher, tirar print e caçar erro. Use quando pedirem para testar, revisar a qualidade ou ver uma tela funcionando."
allowed-tools: Bash(agent-browser:*)
---

# agent-browser

## Antes de usar

Esta skill serve para qualquer projeto e qualquer área.

- **Regras do projeto primeiro:** se existir `CLAUDE.md` na pasta, leia e siga. Ele vale mais que esta skill.
- **Memória:** se existir `.claude/memoria/`, use a skill `memoria-do-projeto`: leia o estado atual antes de começar e anote o que aprendeu ao terminar.
- **Função desta skill:** testar sites e apps web no navegador (abrir páginas, clicar, preencher, tirar print, caçar erro).
- **Limites:** Não muda código nem banco. Só funciona se o programa agent-browser estiver instalado (`npm i -g agent-browser && agent-browser install`); sem ele, avisar e seguir com os testes do próprio projeto. Nunca entra em contas reais nem envia mensagens.
- **No DreewSolution:** os testes do projeto ficam em `dev/tools/real/*.py` (Playwright com banco falso) e `auditoria.py` clica em todos os botões.
- **Cada skill faz a sua parte:** se o pedido for de outra função, use a skill certa (no DreewSolution, a tabela fica no `CLAUDE.md`).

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
