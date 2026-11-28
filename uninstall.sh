#!/usr/bin/env bash
set -euo pipefail
[[ $EUID != 0 ]] || { echo "Execute sem sudo."; exit 1; }
base="$HOME/.local/share/covil-wallet-app"
keys="$HOME/.covil-wallet"
config="$HOME/.config/covil-wallet"
[[ ! -L "$base" && ! -L "$keys" && ! -L "$config" ]] || { echo "Diretório inesperado."; exit 1; }
case "${1:---keep-keys}" in
  --keep-keys) ;;
  --delete-keys)
    [[ "${2:-}" == APAGAR ]] || { echo "Confirmação obrigatória: --delete-keys APAGAR"; exit 1; }
    rm -rf -- "$keys" "$config"
    echo "Chaves, aliases e configuração locais removidos. Nenhuma revogação na CA."
    ;;
  *) echo "Uso: uninstall.sh [--keep-keys | --delete-keys APAGAR]"; exit 1 ;;
esac
rm -f -- "$HOME/.local/bin/covil-wallet" "$HOME/.local/share/applications/covil-wallet.desktop"
rm -rf -- "$base"
echo "Aplicativo removido."
