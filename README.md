# COVIL Wallet

Carteira desktop Ed25519, custódia local e registro opcional no COVIL CA.

## Instalação Linux (Debian/Ubuntu/Xubuntu)

```sh
curl -fsSL https://raw.githubusercontent.com/phennyxz/covil-wallet/main/install.sh | bash
```
Ou, após clonar, `bash install.sh`. O instalador baixa a branch main para ~/.local/share/covil-wallet-app, instala dependências, cria ambiente virtual e atalho. Execute sem sudo; sudo é usado apenas para dependências apt. Para atualizar, repita a instalação. Para remover, execute `bash ~/.local/share/covil-wallet-app/source/uninstall.sh`. Chaves e configuração são preservadas. O comando curl executa código remoto da branch main; revise o script antes de executar se desejar maior controle.

## Execução manual para desenvolvimento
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

## Teste integrado SDP/VLG

Gere exemplos sem assinatura com `python gerar_pacotes.py --output pacotes-teste-novos`. Assine ambos pela interface e salve as cópias assinadas. Execute `python verificar_pacote.py pacotes-teste-novos/documento-teste-signed.sdp pacotes-teste-novos/snake-teste-signed.vlg` (ajuste os nomes conforme salvos).

O verificador consulta a API pública do COVIL CA, verifica a impressão digital, Ed25519 e inventário. Retorna zero somente quando essas verificações passam, a chave está ativa e o envelope declara SDP 0.1. Não é um validador completo de conformidade nem de segurança.

Em 2026-11-28, o teste manual em produção confirmou assinatura e inventário dos dois formatos e chave ativa. O envelope anterior omitia sdpVersion; o código foi corrigido e precisa de novo teste. O Snake é uma fixture de assinatura, não um jogo homologado. O vínculo automático OAuth continua pendente; cadastro manual no portal é possível. Nenhuma credencial ou chave privada deve ser versionada.
