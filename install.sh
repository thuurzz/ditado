#!/usr/bin/env bash
# Ditado Installer
# Instala o ditado por voz no Ubuntu/GNOME Wayland

set -euo pipefail

DITADO_VERSION="0.1.0"
INSTALL_DIR="${HOME}/.local"
BIN_DIR="${INSTALL_DIR}/bin"
SHARE_DIR="${INSTALL_DIR}/share/ditado"
CONFIG_DIR="${HOME}/.config/ditado"
STATE_DIR="${HOME}/.cache/ditado"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERRO]${NC} $1"; }

die() { log_error "$1"; exit 1; }

check_command() {
    command -v "$1" &>/dev/null
}

# ============================================================
# 1. Verifica sistema
# ============================================================
echo ""
echo "========================================"
echo "  Ditado ${DITADO_VERSION} — Instalador"
echo "========================================"
echo ""

if [[ "$(uname -s)" != "Linux" ]]; then
    die "Este instalador só funciona no Linux."
fi

if [[ -z "${XDG_SESSION_TYPE:-}" ]] || [[ "${XDG_SESSION_TYPE}" != "wayland" ]]; then
    log_warn "Não detectei sessão Wayland. O ditado funciona melhor no GNOME + Wayland."
    read -p "Continuar mesmo assim? [s/N] " resp
    [[ "${resp,,}" == "s" ]] || exit 0
fi

# ============================================================
# 2. Dependências do sistema
# ============================================================
log_info "Verificando dependências do sistema..."

DEPS=(
    python3
    python3-venv
    python3-pip
    gcc
    make
    wl-clipboard
    libnotify-bin
    pipewire
    python3-gi
    gir1.2-appindicator3-0.1
)

MISSING=()
for dep in "${DEPS[@]}"; do
    dpkg -l "$dep" &>/dev/null || MISSING+=("$dep")
done

if [[ ${#MISSING[@]} -gt 0 ]]; then
    log_info "Instalando pacotes: ${MISSING[*]}"
    sudo apt-get update -qq
    sudo apt-get install -y -qq "${MISSING[@]}" || die "Falha ao instalar dependências."
else
    log_info "Todas as dependências já estão instaladas."
fi

# ============================================================
# 3. Diretórios
# ============================================================
log_info "Criando diretórios..."
mkdir -p "${BIN_DIR}" "${SHARE_DIR}" "${SHARE_DIR}/src" "${CONFIG_DIR}" "${STATE_DIR}"

# ============================================================
# 4. Copia arquivos
# ============================================================
log_info "Copiando arquivos..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -f "${SCRIPT_DIR}/bin/ditado" ]]; then
    cp "${SCRIPT_DIR}/bin/ditado" "${BIN_DIR}/ditado"
    chmod +x "${BIN_DIR}/ditado"
else
    die "bin/ditado não encontrado. Execute este script a partir da raiz do repositório."
fi

if [[ -f "${SCRIPT_DIR}/bin/tapkeys" ]]; then
    cp "${SCRIPT_DIR}/bin/tapkeys" "${SHARE_DIR}/tapkeys"
    chmod +x "${SHARE_DIR}/tapkeys"
elif [[ -f "${SCRIPT_DIR}/src/tapkeys.c" ]]; then
    log_info "Compilando tapkeys..."
    gcc -O2 -o "${SHARE_DIR}/tapkeys" "${SCRIPT_DIR}/src/tapkeys.c" || die "Falha ao compilar tapkeys"
else
    log_warn "tapkeys não encontrado. A colagem pode não funcionar."
fi

# Configuração exemplo
if [[ -f "${SCRIPT_DIR}/config/config.toml.example" ]]; then
    [[ -f "${CONFIG_DIR}/config.toml" ]] || cp "${SCRIPT_DIR}/config/config.toml.example" "${CONFIG_DIR}/config.toml"
fi

# Tray icon
if [[ -f "${SCRIPT_DIR}/src/tray.py" ]]; then
    cp "${SCRIPT_DIR}/src/tray.py" "${SHARE_DIR}/src/tray.py"
fi

# Autostart desktop file
AUTOSTART_DIR="${HOME}/.config/autostart"
mkdir -p "${AUTOSTART_DIR}"
if [[ -f "${SCRIPT_DIR}/packaging/deb/etc/xdg/autostart/ditado-tray.desktop" ]]; then
    sed "s|/usr/share/ditado|${SHARE_DIR}|g" "${SCRIPT_DIR}/packaging/deb/etc/xdg/autostart/ditado-tray.desktop" > \
        "${AUTOSTART_DIR}/ditado-tray.desktop"
fi

# ============================================================
# 5. Python venv + faster-whisper
# ============================================================
VENV_DIR="${SHARE_DIR}/venv"

if [[ -d "${VENV_DIR}" ]]; then
    log_info "Virtualenv já existe. Atualizando..."
    "${VENV_DIR}/bin/pip" install --upgrade pip -q
    "${VENV_DIR}/bin/pip" install --upgrade faster-whisper -q || log_warn "Falha ao atualizar faster-whisper"
else
    log_info "Criando virtualenv e instalando faster-whisper..."
    python3 -m venv "${VENV_DIR}"
    "${VENV_DIR}/bin/pip" install --upgrade pip -q
    "${VENV_DIR}/bin/pip" install faster-whisper -q || die "Falha ao instalar faster-whisper"

    # libs NVIDIA para CUDA 12 (faster-whisper precisa delas em runtime)
    if command -v nvidia-smi >/dev/null 2>&1; then
        "${VENV_DIR}/bin/pip" install nvidia-cublas-cu12 nvidia-cudnn-cu12==9.\* -q || log_warn "Falha ao instalar libs NVIDIA (CUDA pode não funcionar)"
    fi
fi

log_info "Python libs OK."

# ============================================================
# 6. Serviço systemd
# ============================================================
log_info "Configurando serviço systemd..."

SYSTEMD_DIR="${HOME}/.config/systemd/user"
mkdir -p "${SYSTEMD_DIR}"

cat > "${SYSTEMD_DIR}/ditado-double-ctrl.service" <<EOF
[Unit]
Description=Ditado — ditado por voz (listener de duplo Ctrl)
After=graphical-session.target

[Service]
Type=simple
ExecStart=${BIN_DIR}/ditado double-ctrl 400
Restart=always
RestartSec=2

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable ditado-double-ctrl.service

# ============================================================
# 7. PATH
# ============================================================
if [[ ":$PATH:" != *":${BIN_DIR}:"* ]]; then
    log_warn "${BIN_DIR} não está no PATH."
    echo "    Adicione esta linha ao seu ~/.bashrc ou ~/.zshrc:"
    echo "    export PATH=\"\$HOME/.local/bin:\$PATH\""
fi

# ============================================================
# 8. Finalização
# ============================================================
echo ""
echo "========================================"
echo -e "  ${GREEN}Instalação concluída!${NC}"
echo "========================================"
echo ""
echo "Comandos:"
echo "  ditado toggle      — inicia/para o ditado"
echo "  ditado status      — verifica estado"
echo "  ditado doctor      — diagnostica instalação"
echo ""
echo "Atalho de teclado:"
echo "  Duplo Ctrl  → ativa"
echo "  Ctrl simples → desativa"
echo ""
echo "Serviço (listener em background):"
echo "  systemctl --user start ditado-double-ctrl"
echo ""
echo "O modelo de transcrição (~3 GB) será baixado na primeira execução."
echo ""
