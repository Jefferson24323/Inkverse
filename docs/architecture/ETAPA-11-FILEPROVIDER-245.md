# Etapa 11 — FileProvider estreito (pacote 245)

Terceira fatia da Etapa 11, depois das lojas e do APK de
extensão só https (pacotes 243 e 244). Conta por último e
Etapa 6 dispensada seguem valendo. Sem chave ou token no
aplicativo e nada destrutivo.

## O que existia

`provider_paths.xml` expunha o cache inteiro, o
armazenamento externo inteiro, o cache externo inteiro, os
arquivos externos inteiros e a raiz `/storage/`. A concessão
de leitura continua sendo por URI e temporária, mas qualquer
arquivo dessas áreas podia virar URI compartilhável se algum
caminho do app fosse induzido a isso.

## Correção desta fatia

O provedor agora expõe só as pastas usadas de verdade:

- `cache/compartilhado/` — imagem de compartilhar progresso
  e retrospectiva, movidas pra cá neste pacote;
- `cache/shared_image/` — imagem de página/capa do leitor,
  que já nascia nessa subpasta (`cacheImageDir`);
- `cache/anime-extensions/` — APK de extensão de anime
  entregue ao instalador do Android;
- cache externo `compartilhado/` — arquivo temporário de
  compartilhar (`createFileInCacheDir`: backup, log de erro,
  imagem) e o `update.apk` da atualização do app, movidos
  pra cá neste pacote;
- arquivos externos `anime-downloads/` — episódio baixado
  abrindo em player externo;
- arquivos externos `Pictures/INKVERSE/` — captura de tela
  e GIF no caminho antigo de compartilhar.

Saíram o cache inteiro, o externo inteiro e a raiz
`/storage/`. Exportar episódio usa o seletor de arquivos do
Android e não passa pelo provedor; abrir backup continua
pelo seletor e pelo deep link `.tachibk`, sem caminho novo.
Nenhum dado é apagado: arquivo antigo fora das subpastas só
deixa de ser compartilhável, e cada fluxo recria o seu na
subpasta nova ao ser usado.

## Fila da Etapa 11

- Revisar WebView (acesso a arquivo/conteúdo, conteúdo
  misto) e logs com URL, sem quebrar fonte que precisa de
  login.
- Auditoria de dependências e análise estática no pipeline
  (workflow é edição manual do proprietário), com relatório
  sem segredo.
- Procedimento de incidente: triagem, correção, comunicação
  e release emergencial pelo fluxo de pacotes atual.
- Validação no aparelho: compartilhar progresso e
  retrospectiva, compartilhar backup, instalar atualização
  do app, instalar extensão de anime, episódio baixado em
  player externo e captura/GIF compartilhando normal.
