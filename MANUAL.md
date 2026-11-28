# COVIL Wallet — Manual do usuário

## 1. Apresentação
A carteira permite gerar e custodiar chaves Ed25519, assinar mensagens e pacotes SDP/VLG e verificar pacotes assinados. O COVIL CA mantém o registro público das chaves. O COVIL Inspect realiza inspeção de conteúdo; uma assinatura válida não garante segurança do conteúdo.

## 2. Instalação
Em Debian/Ubuntu e derivados, execute como usuário normal:
```bash
curl -fsSL https://raw.githubusercontent.com/phennyxz/covil-wallet/main/install.sh | bash
```
O instalador baixa a branch main e instala dependências. Revise o script antes de executá-lo. Abra COVIL Wallet no menu de aplicativos ou execute ~/.local/bin/covil-wallet.

## 3. Minhas chaves
Na aba Minhas chaves, clique em Gerar nova chave, informe uma senha de pelo menos 12 caracteres, confirme-a e escolha um alias opcional. Selecione a chave no campo superior. Editar alias altera somente o nome local; Copiar chave pública copia o identificador público em Base64URL.

As chaves privadas geradas são armazenadas em PEM PKCS#8 criptografado em ~/.covil-wallet, com permissões 0600. O alias e a chave pública podem ser exibidos sem senha. Cada operação de assinatura solicita a senha da chave. Não compartilhe a chave privada ou sua senha.

## 4. Cadastro no COVIL CA
Na aba COVIL CA, copie a chave pública e abra o portal. Autentique-se e siga as instruções de cadastro e prova de posse apresentadas pelo portal. O botão Vincular (experimental) exige configuração OAuth desktop e Firebase; não é necessário para gerar chaves ou assinar localmente.

Portal: https://covilca--covil-ca.us-east4.hosted.app

## 5. Assinar
Na aba Operações, selecione Assinar mensagem, informe o texto e desbloqueie a chave. Copie a assinatura exibida. A assinatura corresponde aos bytes UTF-8 exatos da mensagem.

Para assinar um pacote, selecione Assinar pacote SDP/VLG, escolha o arquivo original e um novo destino, e informe a senha. O pacote deve conter o inventário SDP válido e ainda não estar assinado. O original é preservado. A assinatura usa Ed25519 sobre o domínio SDP-INTEGRITY-v1 seguido de LF e dos bytes exatos de integrity.json.

## 6. Verificar
Selecione Verificar pacote SDP/VLG e escolha o arquivo assinado. Não é necessário possuir uma chave privada ou fazer login. O relatório verifica assinatura, hashes, inventário, versão do envelope e estado da chave consultado no CA. A consulta exige internet. Uma falha de rede não prova que a assinatura é inválida; repita a operação quando houver conexão. Uma chave não ativa ou envelope incompatível gera ressalvas. A verificação não substitui a inspeção de segurança nem valida todos os requisitos do runtime VLG.

## 7. Backup e recuperação
Feche a carteira e faça uma cópia segura de ~/.covil-wallet, incluindo os PEM e aliases.json, se existir. Guarde as senhas separadamente. Para recuperar, restaure os arquivos no mesmo diretório, com acesso restrito ao seu usuário, e reabra a carteira. Não há recuperação de senha implementada. Perder o PEM ou sua senha pode tornar impossível voltar a assinar com aquela chave. Em caso de comprometimento, use o portal CA para revogar a chave.

## 8. Atualizar e desinstalar
Na aba Configurações, Atualizar aplicativo utiliza a branch main e preserva as chaves. Feche e reabra após a conclusão. Se houver necessidade de dependências do sistema, use o instalador pelo terminal.

Desinstalar aplicativo permite manter as chaves (padrão) ou apagar chaves, aliases e configuração local. A exclusão exige digitar APAGAR. Ela não revoga chaves no CA nem garante apagamento forense. Faça backup antes.

Pelo terminal:
```bash
bash ~/.local/share/covil-wallet-app/source/uninstall.sh --keep-keys
```
Para apagar também os dados locais, a opção explícita é --delete-keys APAGAR. Dependências compartilhadas do sistema não são removidas.

## 9. Exemplos e linha de comando
Na instalação gerenciada:
```bash
cd ~/.local/share/covil-wallet-app/source
../venv/bin/python gerar_pacotes.py
../venv/bin/python verificar_pacote.py /caminho/pacote-assinado.vlg
```
O gerador cria exemplos SDP e VLG em pacotes-teste. Use-os para experimentar assinatura e verificação.

## 10. Ajuda e limitações
O botão Ajuda e F1 abrem este manual localmente. Geração, assinatura e leitura do manual funcionam offline; cadastro, consulta ao CA e atualização exigem conexão. A carteira é experimental e não passou por auditoria formal de segurança.

Código e relatos de problemas: https://github.com/phennyxz/covil-wallet
