# COVIL Wallet

Carteira desktop Ed25519 com custódia local e integração opcional ao COVIL CA.

## Objetivo

Gerar chaves com um botão, proteger a chave privada localmente e permitir registro de identidade via Google sem copiar tokens manualmente.

## Escopo inicial

- Python e Tkinter; núcleo criptográfico separado da interface.
- Chaves PKCS#8 criptografadas, sem sobrescrita.
- Geração offline e exportação da chave pública.
- Autenticação desktop via navegador, OAuth com PKCE e callback loopback; troca de credencial Google por Firebase ID token a validar.
- Registro opcional no COVIL CA; nunca enviar a chave privada.
- Assinatura SDP/VLG e empacotamento desktop em fases posteriores.

## Estado

Projeto inicializado. Integração OAuth e contrato da API ainda precisam de implementação e testes. Não publicar credenciais, tokens ou chaves privadas.
