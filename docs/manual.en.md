# COVIL Wallet — User manual

## Installation
On Debian/Ubuntu, run:
```bash
curl -fsSL https://raw.githubusercontent.com/phennyxz/covil-wallet/main/install.sh | bash
```
Open COVIL Wallet from the application menu.

## Keys
In My keys, generate an Ed25519 key with a password of at least 12 characters. Choose an optional alias. Private keys are stored in ~/.covil-wallet as encrypted PKCS#8 files. The selector displays only public keys and aliases. Back up PEM files securely and keep passwords separately. Never share private keys.

## COVIL CA
Copy the public key and open the portal to register it. Automatic binding is experimental and requires OAuth/Firebase configuration. Registration does not certify signed content.

## Operations
Select a key and choose Sign SDP/VLG package or Sign message. Enter the password when prompted. For packages, choose the source and a new destination. Verify SDP/VLG package requires neither a private key nor a password. CA lookup requires internet. A valid signature does not guarantee content safety or full game conformance.

## Settings
Update application installs from the main branch; restart afterward. Uninstall allows you to keep or delete local keys and settings. Deletion requires typing APAGAR and does not revoke keys at the CA. Forensic erasure is not guaranteed.

## Examples
In the installed source directory, run ../venv/bin/python gerar_pacotes.py. The command-line verifier is available via ../venv/bin/python verificar_pacote.py PACKAGE.

## Help
This manual is available offline. The wallet is experimental and has not been formally audited.
