#!/usr/bin/env bash
# Instala (ou atualiza) o robô de WhatsApp do DreewSolution numa VPS Ubuntu
# (Google Cloud e2-micro grátis, Hostinger KVM 1 ou parecida).
# Uso, logado como root na VPS:
#   curl -fsSL https://raw.githubusercontent.com/DevDreew/space-agendamento/main/robo-whatsapp/instalar-vps.sh -o instalar.sh && sudo bash instalar.sh
# Rodar de novo atualiza o robô e mantém a chave e o login do WhatsApp.
set -euo pipefail

PASTA=/opt/dreew-robo
ENV=/etc/dreew-robo.env
SERVICO=dreew-robo
ZIP=https://dreewsolution.vercel.app/robo-whatsapp.zip

[ "$(id -u)" = 0 ] || { echo "Rode como root (sudo bash instalar.sh)."; exit 1; }
echo "== Robô de WhatsApp · DreewSolution =="

# Máquina pequena (1 GB de memória, como a e2-micro grátis do Google): cria 1 GB de memória extra em disco.
if [ "$(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo)" -lt 1800 ] && ! swapon --show | grep -q .; then
  echo "-> Memória pequena: criando 1 GB de swap..."
  fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

echo "-> Atualizando o sistema e instalando o básico..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq curl unzip ca-certificates >/dev/null

if ! command -v node >/dev/null || [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 22 ]; then
  echo "-> Instalando o Node.js 22..."
  curl -fsSL https://deb.nodesource.com/setup_22.x | bash - >/dev/null
  apt-get install -y -qq nodejs >/dev/null
fi
echo "   Node $(node -v)"

id robo >/dev/null 2>&1 || useradd --system --home "$PASTA" --shell /usr/sbin/nologin robo
mkdir -p "$PASTA/sessao"

echo "-> Baixando a versão mais nova do robô..."
TMP=$(mktemp -d)
curl -fsSL "$ZIP" -o "$TMP/robo.zip"
unzip -q "$TMP/robo.zip" -d "$TMP"
cp -f "$TMP"/robo-whatsapp/{robo.mjs,package.json,package-lock.json} "$PASTA"/
rm -rf "$TMP"
cd "$PASTA"
npm ci --omit=dev --no-audit --no-fund --loglevel=error

if [ ! -s "$ENV" ]; then
  echo
  echo "Cole a chave do robô (painel do dono > WhatsApp automático > Ligar robô) e aperte Enter."
  echo "Ela não aparece na tela enquanto você cola."
  read -rs CHAVE; echo
  [ -n "$CHAVE" ] || { echo "Chave vazia. Rode o script de novo."; exit 1; }
  umask 077
  printf 'ROBO_CHAVE=%s\nSESSAO_DIR=%s/sessao\n' "$CHAVE" "$PASTA" > "$ENV"
fi
chmod 600 "$ENV"
chown -R robo:robo "$PASTA"

cat > /etc/systemd/system/$SERVICO.service <<EOF
[Unit]
Description=Robô de WhatsApp do DreewSolution
After=network-online.target
Wants=network-online.target

[Service]
User=robo
WorkingDirectory=$PASTA
EnvironmentFile=$ENV
ExecStart=/usr/bin/node $PASTA/robo.mjs --servidor
Restart=always
RestartSec=5
NoNewPrivileges=true
ProtectSystem=full
ProtectHome=true

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now $SERVICO >/dev/null 2>&1
systemctl restart $SERVICO
sleep 4
echo
systemctl --no-pager --lines=8 status $SERVICO || true
echo
echo "Pronto. O robô fica ligado sozinho, inclusive depois de reiniciar a VPS."
echo "Agora, no painel do dono (https://dreewsolution.vercel.app/admin), em WhatsApp automático,"
echo "toque em Conectar, digite o número do chip do app e use o código que aparecer no celular."
echo
echo "Ver o que o robô está fazendo:  journalctl -u $SERVICO -f"
echo "Reiniciar:                      systemctl restart $SERVICO"
echo "Trocar a chave:                 sudo rm $ENV && sudo bash instalar.sh"
