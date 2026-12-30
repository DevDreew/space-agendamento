@echo off
chcp 65001 >nul
title Chave do app DreewSolution
set "ARQ=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t=[IO.File]::ReadAllText($env:ARQ,[Text.Encoding]::UTF8); & ([scriptblock]::Create($t.Substring($t.IndexOf('#'+'INICIO#'))))"
if errorlevel 1 echo.& echo Algo deu errado. Mande um print desta tela, sem mostrar a senha.
if not defined DREEW_TESTE pause
exit /b
#INICIO#
# Cria a chave de assinatura do app DreewSolution neste computador.
# Nada é enviado pela internet: a chave e a senha ficam na sua pasta Documentos.
$ErrorActionPreference='Stop'
$teste=[bool]$env:DREEW_TESTE
$pasta=if($teste){$env:DREEW_TESTE}else{Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'DreewSolution-chave'}
$arq=Join-Path $pasta 'android.keystore'; $arqSenha=Join-Path $pasta 'SENHA.txt'
$pagina='https://github.com/DevDreew/space-agendamento/settings/secrets/actions/new'
function Diz($t,$c='White'){Write-Host $t -ForegroundColor $c}
Diz ''; Diz '  DreewSolution: chave do app Android' Yellow; Diz ''
if((Test-Path $arq) -and (Test-Path $arqSenha)){
  Diz '  A chave já existe neste computador. Vou usar a mesma.' Green
  $senha=(Get-Content $arqSenha -Raw).Trim()
}else{
  if(Test-Path $arq){throw 'Existe um android.keystore sem a senha. Nada foi alterado.'}
  New-Item -ItemType Directory -Force $pasta | Out-Null
  $abc='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789'
  $rng=[Security.Cryptography.RandomNumberGenerator]::Create(); $b=New-Object byte[] 1; $senha=''
  while($senha.Length -lt 32){$rng.GetBytes($b); if($b[0] -lt 224){$senha+=$abc[$b[0] % 56]}}
  $cert=New-SelfSignedCertificate -Type Custom -Subject 'CN=DreewSolution, O=DreewSolution, C=BR' -FriendlyName 'dreew' -KeyAlgorithm RSA -KeyLength 2048 -HashAlgorithm SHA256 -KeyExportPolicy Exportable -KeyUsage DigitalSignature -NotAfter (Get-Date).AddYears(30) -CertStoreLocation 'Cert:\CurrentUser\My'
  try{
    Export-PfxCertificate -Cert $cert -FilePath $arq -Password (ConvertTo-SecureString $senha -AsPlainText -Force) | Out-Null
    [IO.File]::WriteAllText($arqSenha,$senha)
  }finally{Remove-Item ('Cert:\CurrentUser\My\'+$cert.Thumbprint) -DeleteKey -ErrorAction SilentlyContinue}
  Diz '  Chave criada.' Green
}
Diz "  Pasta: $pasta"; Diz ''
if($teste){exit 0}
function Segredo($n,$nome,$valor){
  Diz "  SEGREDO $n de 2" Yellow
  Set-Clipboard $nome
  Start-Process $pagina
  Diz '  Abri a página do GitHub. Se pedir, entre na sua conta.'
  Diz "  1. No campo Name, aperte Ctrl+V. Deve aparecer: $nome"
  Read-Host '  2. Colou o nome? Volte aqui e aperte Enter' | Out-Null
  Set-Clipboard $valor
  Diz '  3. No campo Secret, aperte Ctrl+V.'
  Diz '  4. Clique no botão verde Add secret.'
  Read-Host '  5. Salvou? Volte aqui e aperte Enter' | Out-Null
  Diz ''
}
Segredo 1 'ANDROID_KEYSTORE_BASE64' ([Convert]::ToBase64String([IO.File]::ReadAllBytes($arq)))
Segredo 2 'ANDROID_KEYSTORE_PASSWORD' $senha
Set-Clipboard ' '
Diz '  Pronto! Os dois segredos estão no GitHub.' Green
Diz '  Agora copie a pasta DreewSolution-chave para um pendrive ou para o seu Google Drive.'
Diz '  Não mande essa pasta para ninguém, nem por WhatsApp nem no chat.' Yellow
Start-Process $pasta
