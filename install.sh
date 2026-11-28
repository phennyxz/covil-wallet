#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]] || { echo "Execute como usuário normal, sem sudo."; exit 1; }
command -v apt-get >/dev/null || { echo "Suporte inicial: Debian/Ubuntu."; exit 1; }
if ! command -v git >/dev/null || ! command -v python3 >/dev/null || ! python3 -c 'import tkinter, venv, ensurepip' 2>/dev/null; then
  sudo apt-get update
  sudo apt-get install -y git python3 python3-tk python3-venv ca-certificates
fi
base="$HOME/.local/share/covil-wallet-app"
bin="$HOME/.local/bin"
desktop="$HOME/.local/share/applications"
mkdir -p "$base" "$bin" "$desktop"
[[ ! -L "$base" && ! -L "$base/source" ]] || { echo "Diretório de instalação inesperado."; exit 1; }
if [[ -d "$base/source/.git" ]]; then
  [[ "$(git -C "$base/source" remote get-url origin)" == https://github.com/phennyxz/covil-wallet.git ]] || { echo "Origem inesperada."; exit 1; }
  git -C "$base/source" pull --ff-only origin main
else
  git clone --branch main https://github.com/phennyxz/covil-wallet.git "$base/source"
fi
python3 -m venv "$base/venv"
"$base/venv/bin/python" -m pip install -r "$base/source/requirements.txt"
(cd "$base/source" && "$base/venv/bin/python" -m unittest discover -s tests -v)
cat > "$bin/covil-wallet" <<'EOF'
#!/usr/bin/env bash
exec "$HOME/.local/share/covil-wallet-app/venv/bin/python" "$HOME/.local/share/covil-wallet-app/source/app.py" "$@"
EOF
chmod 700 "$bin/covil-wallet"
cat > "$desktop/covil-wallet.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=COVIL Wallet
Comment=Carteira Ed25519
Exec=/bin/sh -c "exec \$HOME/.local/bin/covil-wallet"
Terminal=false
Categories=Utility;Security;
EOF
chmod 644 "$desktop/covil-wallet.desktop"
echo "Instalado. Abra COVIL Wallet no menu ou execute $bin/covil-wallet"
