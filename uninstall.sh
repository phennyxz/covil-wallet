#!/usr/bin/env bash
set -euo pipefail
[[ $EUID != 0 ]] || { echo "Execute sem sudo."; exit 1; }
base="$HOME/.local/share/covil-wallet-app"
[[ ! -L "$base" ]] || { echo "Diretório inesperado."; exit 1; }
rm -f -- "$HOME/.local/bin/covil-wallet" "$HOME/.local/share/applications/covil-wallet.desktop"
rm -rf -- "$base"
echo "Aplicativo removido. Chaves em ~/.covil-wallet e configuração em ~/.config/covil-wallet preservadas."
