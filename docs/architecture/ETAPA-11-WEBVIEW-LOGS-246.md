# Etapa 11 — WebView e logs com URL (pacote 246)

## O que ja existia

- Cabecalhos da fonte (mangá e anime, pacote 200) so sao
  enviados pro host da pagina aberta: navegacao pra outro
  host vai sem cabecalho da fonte.
- Cookie de terceiro liberado e JavaScript/armazenamento
  DOM ligados, que e o que login de fonte e Cloudflare
  precisam. Isso nao muda.

## O que faltava e entrou

- Acesso a arquivo e conteudo local desligado de forma
  explicita nas configuracoes padrao da WebView
  (`allowFileAccess`, `allowContentAccess` e as variantes
  de URL de arquivo), em vez de depender do padrao do
  Android.
- Navegacao dentro da WebView so aceita http/https (e
  about:blank). Antes so `intent://` era barrado e o
  resto, inclusive `file://` e `content://`, voltava pra
  propria WebView tentar abrir.
- Logs da WebView sem URL completa: queda do processo de
  renderizacao e limpar cookies registram so o host, sem
  caminho nem parametro, onde token de login costuma ir.

## Limites honestos

- Cookie da fonte continua no CookieManager do aparelho,
  como qualquer navegador: e o que mantem o login. Limpar
  cookies da fonte continua no menu da WebView.
- A URL completa continua visivel na barra da tela pra
  quem esta usando o aparelho; o que saiu foi do log.
- Conteudo misto segue o padrao do Android pra versao do
  app; fonte http antiga continua abrindo como antes.

## Fila da Etapa 11

- Auditoria de dependencias e analise estatica no
  pipeline (workflow e edicao manual do proprietario),
  com relatorio sem segredo.
- Procedimento de incidente: triagem, correcao,
  comunicacao e release emergencial pelo fluxo de
  pacotes atual.
- Validacao no aparelho: WebView de fonte com login e
  Cloudflare abrindo normal, link pra outro site sem
  cabecalho da fonte, e os fluxos do pacote 245
  (compartilhar, instalar, player externo, captura/GIF).
