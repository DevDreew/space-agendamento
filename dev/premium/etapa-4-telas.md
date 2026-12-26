# Etapa 4: telas e acessibilidade

Um commit por tela na branch `app-premium`. Banco, funções do Supabase e WhatsApp não foram tocados. O desenho do mapa continua igual ao publicado.

## Cliente (`1af9c7b`)

- Serviços aparecem primeiro; endereço, equipe e horário vêm depois no celular.
- Voltar e as etapas ficam na mesma linha.
- O botão Pedir horário fica fixo embaixo, com o valor. No computador, a comanda fica ao lado do formulário.
- Meus horários com cabeçalho menor.

## Dono da barbearia (`0b5be88`)

- Com alguém na cadeira, o pedido mais antigo aparece no topo de Hoje, com Aceitar.
- Ajustes no celular vira uma lista que abre e fecha: de 8.460 para 1.375 px de altura.
- A mensalidade diz "vence" ou "venceu" conforme a data.

## Dono do app, /admin (`a43431f`)

- As 7 abas sempre à vista no celular.
- "Precisa de atenção" agrupado por barbearia.
- Cartão da barbearia com o essencial; o resto em "Mais dados e ações".
- Tabelas viram fichas no celular.
- O robô antigo e a conexão antiga do WhatsApp foram para o fim dos Ajustes, com o nome certo.

## Páginas do site (`30ef4ff`)

- `/buscar`, `/barbearias`, `/termos` e `/privacidade` com as mesmas letras, cores e tamanhos do app.
- Sem maiúsculas forçadas. Dourado só em Agendar, Cadastrar, na aba ativa e nos detalhes de destaque.
- `.mapa-w` e `.nav` guardam as cores antigas, para o mapa e a navegação não mudarem. A altura do que vem antes do mapa precisa ser em pixels inteiros: com fração aparecem linhas entre os quadros.

## Acessibilidade

- Link "Pular para o conteúdo" e foco sempre visível.
- O foco volta ao mesmo botão depois que a tela se redesenha e vai ao título quando a tela muda.
- Item ativo, escolhas e gráficos têm nome para o leitor de tela. Erros ficam ligados ao campo.
- Botões e links de 44 px (exceto links no meio de uma frase e o crédito do OpenStreetMap no mapa).
- Mais contraste para quem pede isso no aparelho; sem animação para quem pede menos movimento.

## Testes ajustados

- `mock.js`: os Ajustes começam com tudo aberto, porque no celular os blocos agora nascem fechados.
- `admin.py`: abre "Mais dados e ações" antes de Nova senha e Suspender, que mudaram para lá.
- `ajustes_celular.py`: roteiro novo, confere a lista que abre e fecha.

## Resultado

- 45 de 45 roteiros e 6 de 6 testes do WhatsApp. O `ajuda.py` falhou na primeira rodada (texto de leitor de tela dentro do contador de Chamados); o código foi corrigido, sem mudar o teste, e ele passou.
- Sem rolagem lateral em 360, 390, 600, 768, 900, 1024 e 1440 px.
- Contraste de pelo menos 4,5:1 nas telas medidas (3:1 em letra grande).

## Pendências

- O domínio sem www redireciona para o com www, mas o Google recebe o endereço sem www. O certo é tornar o sem www o principal na Vercel.
- `sw.js`: sem internet, quem abriu `/termos`, `/privacidade` ou `/barbearias` por último pode ver essa página no lugar do app.
