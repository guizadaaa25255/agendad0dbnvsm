#!/usr/bin/env bash
set -euo pipefail

# Instalador automatico para VPS Hostinger (Ubuntu/Debian)
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVICE_NAME="agendador-stories"
PORT="${PORT:-8000}"

echo "==> Atualizando pacotes e instalando Python 3 + FFmpeg..."
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip ffmpeg tzdata

echo "==> Configurando fuso horario America/Fortaleza..."
sudo timedatectl set-timezone America/Fortaleza || true

echo "==> Criando ambiente virtual e instalando dependencias..."
cd "$APP_DIR"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

mkdir -p "$APP_DIR/data/avatars" "$APP_DIR/uploads"

if [ ! -f "$APP_DIR/.env" ] && [ -f "$APP_DIR/.env.example" ]; then
  cp "$APP_DIR/.env.example" "$APP_DIR/.env"
  echo "==> Arquivo .env criado a partir do .env.example."
fi

echo "==> Criando servico systemd ($SERVICE_NAME)..."
sudo tee "/etc/systemd/system/${SERVICE_NAME}.service" > /dev/null <<EOF
[Unit]
Description=Telegram Story Scheduler (FastAPI + APScheduler)
After=network.target

[Service]
Type=simple
User=${USER}
WorkingDirectory=${APP_DIR}
Environment=TZ=America/Fortaleza
EnvironmentFile=-${APP_DIR}/.env
ExecStart=${APP_DIR}/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --workers 1
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable "${SERVICE_NAME}"
sudo systemctl restart "${SERVICE_NAME}"

echo ""
echo "=============================================================="
echo " Agendador instalado e rodando na VPS Hostinger!"
echo " Porta: ${PORT}"
echo " Status: sudo systemctl status ${SERVICE_NAME}"
echo " Logs:   sudo journalctl -u ${SERVICE_NAME} -f"
echo "=============================================================="
