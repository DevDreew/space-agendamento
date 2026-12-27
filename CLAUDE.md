# DreewSolution — instruções para o Claude (Cursor, VS Code ou Claude Code)

Responda sempre em português do Brasil, de forma simples e direta: resposta primeiro, depois o motivo e o próximo passo, sem enrolação. O Drew prefere ver as coisas (prints, vídeos, imagens).

## Memória do projeto (leia antes de tudo)

Os agentes aprendem o projeto com o tempo pela pasta `.claude/memoria/` (skill `memoria-do-projeto`):

- **No começo de toda tarefa:** leia `.claude/memoria/estado-atual.md` e procure o assunto em `decisoes.md`, `pedidos.md` e `aprendizados.md`.
- **No fim de toda tarefa, antes do commit:** atualize o que mudou (como funciona hoje, decisão nova, pedido feito, erro aprendido).
- Sem segredos e sem dados pessoais de clientes: o repositório é público.

## Regras do DreewSolution (valem antes de tudo)

**O projeto**
- SaaS de agendamento para barbearias. Hoje é um app web instalável (PWA) em JavaScript puro: código em `dev/src/js` e `dev/src/css`, e `buscar.html` (página inicial com o mapa).
- Banco e funções: Supabase, projeto `yxfhlmgxgyystthnfhfd`. Site oficial: https://dreewsolution.com.br (Vercel; https://dreewsolution.vercel.app continua valendo para o app Android). Código: repositório DevDreew/space-agendamento.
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
- O cliente nunca abre nem envia WhatsApp: o pedido chega sozinho no painel e na notificação do barbeiro.
- WhatsApp oficial da Meta está **ligado** desde 17/12/2026: o número do app avisa o barbeiro, ele confirma ou recusa no WhatsApp e o cliente recebe a resposta. O robô antigo foi desligado. Não mexer nele, nos modelos nem nos segredos sem o Drew pedir. Ver `docs/meta-whatsapp-runbook.md` e a memória.
- O WhatsApp pessoal do Drew nunca envia nem recebe mensagens de barbearias.
- Nada de n8n, a não ser que o Drew peça.
- Ao responder, dar links completos e clicáveis.


## Como o projeto está organizado

- `dev/src/js/` e `dev/src/css/`: o app inteiro (cliente, painel do barbeiro e painel do dono), um arquivo por assunto. O número no nome é a ordem em que o build junta tudo num script só. Edite aqui.
- `dev/build.py`: junta os arquivos e gera o `index.html` da raiz. **Nunca edite o `index.html` da raiz à mão.**
- `buscar.html`: página inicial com o mapa (editar direto).
- `supabase/functions/notificar/index.ts`: notificações e WhatsApp automático (edge function). `supabase/functions/meta-whatsapp-webhook/index.ts`: Confirmar/Recusar da Meta. Módulo comum em `supabase/functions/_shared/meta-whatsapp.ts`.
- `sw.js`: a cada publicação, aumentar o número em `CACHE` (ex.: `space-v63` para `space-v64`).
- `android/`: o app da Play Store (Trusted Web Activity que abre o site em tela cheia). Gerado pelo GitHub Actions (`.github/workflows/android.yml`); passo a passo em `android/LEIA-ME.md`. A chave de assinatura nunca entra no repositório.
- `.well-known/assetlinks.json`: liga o app Android ao site (precisa da impressão digital SHA-256 da Play Store).
- `.claude/skills/`: skills do projeto, cada uma com uma função (veja a tabela abaixo).

## Fluxo de trabalho

1. Ler o código e, se precisar, o banco (Supabase, projeto `yxfhlmgxgyystthnfhfd`) antes de mudar.
2. Editar `dev/src/` e rodar `python3 dev/build.py --real` (no Windows, `python`) (gera `index.html` e `versao.txt` na raiz).
3. Testar (skill `engenharia`, modo Verificar): `python3 dev/tools/todos.py` roda tudo (o `test.py` e os roteiros de `dev/tools/real/`, já ligando o servidor). Os testes usam banco falso (`mock.js`) e não tocam em dados reais.
4. Mudança no banco: migração pelo Supabase, sempre com aprovação do Drew.
5. Atualizar a memória do projeto (`.claude/memoria/`).
6. Publicar: aumentar o `CACHE` do `sw.js`, `git commit` e `git push` na `main`. O Vercel publica sozinho em https://dreewsolution.com.br.
7. Salvar a versão (pedido do Drew, sempre): depois de publicar, criar a etiqueta com o número do `CACHE` (`git tag -a v69 -m "..."` e `git push origin v69`), somar uma linha em `VERSOES.md` e deixar a pasta do projeto na `main` atualizada. Trabalho não publicado fica salvo em branch no GitHub.

## Skills e funções (cada uma só faz a sua parte)

As skills são genéricas (servem para qualquer projeto e área) e, aqui, seguem este arquivo e a memória do projeto.

| Função | Skill |
| --- | --- |
| Memória do projeto: ler antes, anotar depois (toda tarefa) | memoria-do-projeto |
| Investigar, corrigir, reorganizar, migrar, construir e verificar código | engenharia |
| Pensar junto antes de construir | senior-brainstorm |
| Revisão geral, edge functions e integrações | full-stack-dev-pro |
| Banco, segurança e isolamento entre barbearias | saas-multi-tenant |
| Testar no navegador | agent-browser |
| Desenhar telas no Penpot | penpot-uiux-design |
| Criticar e melhorar uma tela | critica-de-design |
| Corrigir a ordem em que o olho vê a tela | hierarquia-visual |
| Montar ou reorganizar layout | layout-e-composicao |
| Criar ou revisar identidade visual | identidade-visual |
| Criar conceitos de logo | conceito-de-logos |
| Prompt de design para Lovable, Cursor ou Bolt | design-prompt-generator-v2 |
| Estrutura do futuro app de loja (React Native) | react-native-architecture |
| Desempenho do app React Native | vercel-react-native-skills |
| Procurar e instalar skills novas (skills.sh) | find-skills |
| Planejar conteúdo e marketing (temas, calendário, o que postar) | content-strategy |
| Revisar animações e movimento das telas (chamar com /review-animations) | review-animations |
| Auditoria de SEO do site (títulos, sitemap, indexação, Search Console) | seo-audit |
