# Etapa 11 — APK da extensão só https (pacote 244)

Segunda fatia da Etapa 11, depois das lojas de mangá só
https do pacote 243. Conta por último e Etapa 6 dispensada
seguem valendo. Sem chave ou token no aplicativo e nada
destrutivo.

## O que já existia

- Anime: `baixarEInstalar` já exigia endereço https do APK
  e recusava redirecionamento que sai do https antes de
  gravar o arquivo; a leitura do índice faz o mesmo.
- Mangá: a conferência de assinatura do APK contra a chave
  da loja já existia depois do download, mas o download em
  si aceitava endereço http e redirecionamento pra http.

## Correção desta fatia

`ExtensionInstaller.downloadAndInstall` — caminho único de
instalar e atualizar extensão de mangá, inclusive a
privada — agora recusa endereço do APK sem https antes de
baixar e recusa redirecionamento que sai do https antes de
gravar qualquer byte, com a mesma mensagem clara do lado
anime. Loja antiga salva com endereço http não é apagada e
extensão já instalada não é tocada: só o download novo é
recusado, e a loja https continua funcionando como antes.

## Fila da Etapa 11

- Estreitar os caminhos do FileProvider ao que compartilhar,
  exportar e instalar realmente usam.
- Revisar WebView (acesso a arquivo/conteúdo, conteúdo
  misto) e logs com URL, sem quebrar fonte que precisa de
  login.
- Auditoria de dependências e análise estática no pipeline
  (workflow é edição manual do proprietário), com relatório
  sem segredo.
- Procedimento de incidente: triagem, correção, comunicação
  e release emergencial pelo fluxo de pacotes atual.
- Validação no aparelho: extensão de loja https instalando
  e atualizando normal nos dois lados; endereço http
  recusado sem apagar a extensão já instalada.
