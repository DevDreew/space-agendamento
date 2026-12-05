# Como abrir o DreewSolution no Cursor ou no VS Code

## 1. Baixar o projeto
No Cursor ou no VS Code: **Clone Repository** e cole `https://github.com/DevDreew/space-agendamento.git`.

## 2. Instalar o que os testes precisam (uma vez só)
Abra o terminal do editor na pasta do projeto e rode:

```
cd dev/tools
npm install
pip install playwright
python -m playwright install chromium
```

Você precisa ter Node.js e Python instalados no computador.

## 3. Mudar o app
- Edite `dev/src/app.js` e `dev/src/app.css`.
- Gere o app: `python dev/build.py --real`
- Veja no navegador: dentro de `dev/tools/real`, rode `python serve.py` e abra http://127.0.0.1:8765/teste

## 4. Testar
- Rode `python dev/tools/test.py` (deve terminar com `TUDO OK`).
- Rode os roteiros de `dev/tools/real/` com o servidor ligado (cada um termina com `OK`).
- Os testes usam banco de mentira. A Space e os dados reais não são tocados.

## 5. Publicar
Aumente o número `CACHE` no `sw.js`, faça commit e push na `main`. O Vercel publica sozinho em https://dreewsolution.vercel.app.

## Claude dentro do editor
Com a extensão do Claude Code no VS Code ou no Cursor, o arquivo `CLAUDE.md` da raiz e as skills de `.claude/skills/` já ensinam as regras do app. Peça em português.
