# App Android do DreewSolution (Play Store)

O app da loja abre o mesmo DreewSolution de https://www.dreewsolution.com.br em tela cheia, sem barra de endereço
(Trusted Web Activity). Tudo o que muda no site já aparece no app, sem publicar versão nova na loja.

- Pacote: `com.dreewsolution.app`
- Nome: DreewSolution (ícone: "Dreew")
- Abre em: /buscar (o cliente acha a barbearia; o barbeiro entra pelo "Entrar" ou pelo link do painel)

## 1. Colocar os 2 segredos no GitHub (uma vez)
GitHub > repositório space-agendamento > Settings > Secrets and variables > Actions > New repository secret:

No Windows, abra o arquivo `Criar-chave-do-app.bat` (fica com o Drew): ele cria a chave na pasta Documentos e copia cada valor para colar aqui.

| Nome | Valor |
| --- | --- |
| `ANDROID_KEYSTORE_BASE64` | o texto do arquivo `ANDROID_KEYSTORE_BASE64.txt` |
| `ANDROID_KEYSTORE_PASSWORD` | a senha do arquivo `SENHA.txt` |

Guarde o arquivo `android.keystore` e a senha num lugar seguro (por exemplo, um pendrive e o Google Drive).
É a chave de envio do app para a Play Store. Nunca coloque esse arquivo no GitHub.

## 2. Gerar o app
GitHub > aba Actions > "App Android" > Run workflow. Em uns 5 minutos aparece em Artifacts o
`DreewSolution-android.zip` com:
- `app-release.aab`: o arquivo que vai para a Play Store;
- `app-release.apk`: para instalar direto num Android e testar.

## 3. Publicar na Play Store
1. Crie a conta de desenvolvedor em https://play.google.com/console (US$ 25, uma vez).
2. Criar app > nome DreewSolution, idioma português (Brasil), app, gratuito.
3. Teste > Teste interno > Criar versão > envie o `app-release.aab`.
4. Preencha a ficha da loja (descrição, ícone 512, prints do celular), a política de privacidade
   (https://www.dreewsolution.com.br/privacidade) e os questionários de conteúdo.
5. Em Configuração > Integridade do app > Assinatura de apps, copie a "impressão digital do certificado SHA-256"
   da chave de assinatura do app e mande para o Claude: ela precisa entrar em `/.well-known/assetlinks.json`.
   Sem isso, o app da loja mostra uma barra de endereço no topo.

## Versão nova do app
Só precisa quando muda ícone, nome ou algo do Android. Aumente `appVersionCode` e `appVersionName` em
`twa-manifest.json` e `versionCode`/`versionName` em `app/build.gradle`, e rode o passo 2 de novo.
