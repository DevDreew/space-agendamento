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
- Edite os arquivos de `dev/src/js/` e `dev/src/css/`: um por assunto. O número no começo do nome é a ordem em que eles são juntados.
- Gere o app: `python dev/build.py --real`
- Veja no navegador: dentro de `dev/tools/real`, rode `python serve.py` e abra http://127.0.0.1:8765/teste

## 4. Testar
- Tudo de uma vez: `python dev/tools/todos.py` (liga o servidor sozinho e termina com `TUDO OK`). Computador fraco: `-n 2`.
- Só um roteiro: `python dev/tools/todos.py plano.py`.
- Caminhos de cada computador (Chrome, pasta temporária) ficam em `dev/tools/real/ambiente.py`. Chrome em outro lugar: defina `CHROME_BIN`.
- Os testes usam banco de mentira. A Space e os dados reais não são tocados.

## 5. Publicar
Aumente o número `CACHE` no `sw.js`, faça commit e push na `main`. O Vercel publica sozinho em https://dreewsolution.vercel.app.

## Claude dentro do editor
Com a extensão do Claude Code no VS Code ou no Cursor, o arquivo `CLAUDE.md` da raiz e as skills de `.claude/skills/` já ensinam as regras do app. Peça em português.
