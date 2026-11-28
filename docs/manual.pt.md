# Manual — COVIL Wallet

## Instalação
Em Debian/Ubuntu, execute:
```bash
curl -fsSL https://raw.githubusercontent.com/phennyxz/covil-wallet/main/install.sh | bash
```
Abra COVIL Wallet no menu de aplicativos.

## Chaves
Em Minhas chaves, gere uma chave Ed25519 com senha de pelo menos 12 caracteres. Escolha um alias opcional. A chave privada fica em ~/.covil-wallet, em PKCS#8 criptografado. A lista mostra somente a chave pública e o alias. Guarde uma cópia segura dos arquivos PEM e da senha separadamente. Não compartilhe a chave privada.

## COVIL CA
Copie a chave pública e abra o portal para cadastrá-la. O vínculo automático é experimental e requer configuração OAuth/Firebase. O cadastro não certifica o conteúdo assinado.

## Operações
Selecione a chave e escolha Assinar pacote SDP/VLG ou Assinar mensagem. Informe a senha quando solicitado. Para pacotes, escolha o arquivo de origem e um novo destino. Para verificar um pacote, selecione Verificar pacote SDP/VLG; não é necessária chave privada nem senha. A consulta à CA exige internet. Uma assinatura válida não garante segurança do conteúdo nem conformidade completa do jogo.

## Configurações
Atualizar aplicativo instala a versão da branch main; reinicie depois. Desinstalar permite preservar ou excluir as chaves e configurações. A exclusão exige digitar APAGAR e não revoga a chave na CA. Não há garantia de apagamento forense.

## Exemplos
Na pasta de instalação source, execute ../venv/bin/python gerar_pacotes.py. O verificador também pode ser executado pelo terminal com ../venv/bin/python verificar_pacote.py PACOTE.

## Ajuda
Este manual está disponível offline. A carteira é experimental e não foi formalmente auditada.
