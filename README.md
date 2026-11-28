# COVIL Wallet

Carteira desktop Ed25519, custódia local e registro opcional no COVIL CA.

## Linux
```sh
sudo apt install python3-tk python3-venv
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Registro online
Configure uma vez o cliente OAuth desktop do projeto covil-ca:
```sh
mkdir -p ~/.config/covil-wallet
chmod 700 ~/.config/covil-wallet
# Copie seu JSON OAuth para ~/.config/covil-wallet/client_secret.json
chmod 600 ~/.config/covil-wallet/client_secret.json
export COVIL_FIREBASE_API_KEY='API key pública do Firebase'
python app.py
```
COVIL_OAUTH_CONFIG pode indicar outro arquivo local. Login abre o navegador, usa PKCE e callback loopback, troca o ID token Google por Firebase e registra somente a chave pública com prova de posse. Nenhum token precisa ser copiado manualmente. A aceitação do cliente desktop pelo Firebase ainda precisa ser validada.

## Operações locais
Gere chaves, selecione uma chave existente, copie a pública, assine mensagens UTF-8 ou selecione um SDP/VLG Core 0.1 não assinado. A senha é solicitada por operação. Chaves privadas PKCS#8 criptografadas ficam em ~/.covil-wallet; faça backup seguro dos PEMs e preserve a senha. Não há recuperação de senha.

Pacotes: validação de inventário, assinatura dos bytes exatos com domínio SDP-INTEGRITY-v1 seguido de LF, saída em novo ZIP, sem sobrescrita. O identificador segue COVIL CA (SHA-256 da chave pública bruta), não a sugestão SPKI do SDP genérico. Interoperabilidade do envelope e schemas completos ainda requer testes cruzados. Assinar não equivale a homologar.

## Estado
Protótipo experimental. Login real, interface gráfica, testes cruzados e revisão de segurança ainda não validados. Não publicar credenciais, tokens ou chaves privadas.
