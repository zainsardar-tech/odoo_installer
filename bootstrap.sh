#!/bin/bash
set -euo pipefail
REPO_URL="https://github.com/zainsardar-tech/odoo-installer.git"
INSTALL_DIR="$HOME/odoo-installer"
VENV_DIR="$INSTALL_DIR/venv"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

if ! grep -qi "ubuntu" /etc/os-release; then
    log_error "Only Ubuntu is supported"; exit 1
fi

install_prereq() {
    dpkg -l | grep -q "^ii  $1 " || { log_info "Installing $1"; sudo apt-get update -qq && sudo apt-get install -y -qq "$1"; }
}

log_info "Checking prerequisites..."
for pkg in curl wget git python3 python3-venv python3-pip; do install_prereq "$pkg"; done

if [ -d "$INSTALL_DIR" ]; then
    log_info "Updating installer repo..."
    cd "$INSTALL_DIR" && git pull origin main
else
    log_info "Cloning installer repo..."
    git clone "$REPO_URL" "$INSTALL_DIR" && cd "$INSTALL_DIR"
fi

[ -d "$VENV_DIR" ] || python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install -q --upgrade pip && pip install -q -r requirements.txt

log_info "Launching installer..."
python3 installer.py
deactivate
