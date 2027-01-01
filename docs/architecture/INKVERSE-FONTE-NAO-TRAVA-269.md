# INKVERSE — fonte nao trava carregando (pacote 269)

Relato do Jefferson em 2027-01-01: "Tem algumas
fontes que fica carregando infinitamente". Ele nao
disse quais nem em qual tela, entao o caminho
inteiro foi conferido nos dois lados.

## O que ja tinha prazo

- Anime: toda chamada de fonte da tela da fonte
  (Popular/Recentes/busca/filtros), detalhes,
  busca global, Feed, busca unica e migracao ja
  passava por `chamarFonte`, prazo de 90s virando
  "A fonte demorou demais pra responder. Tente de
  novo." com tentar de novo na tela.
- Rede do app: connect/read de 30s e callTimeout
  de 2 minutos no cliente compartilhado; espera do
  Cloudflare/WebView com prazo de 30s.
- Laco do pacote 265 (pagina toda oculta carrega
  a proxima): teto de 10 paginas seguidas
  conferido nos dois lados.

## Onde girava pra sempre

- Manga sem prazo fora da rede: fonte aberta
  (Paging), busca global, detalhes/capitulos
  (`UpdateMangaFromRemote`) e descoberta do
  Inicio nao tinham prazo nenhum. Extensao com
  cliente proprio sem prazo, leitura/parse sem
  fim ou espera de WebView em cadeia nunca
  devolvia, e a tela ficava carregando sem erro
  nem tentar de novo. O anime ja tinha os 90s; o
  manga nao — paridade quebrada.
- Fonte que repete a mesma pagina com
  `hasNextPage` verdadeiro: no manga, a pagina
  repetida vinha vazia depois da deduplicacao e
  o Paging pedia outra, e outra, sem fim; no
  anime, `temProxima` so olhava a pagina nao ser
  vazia, sem conferir se trouxe titulo novo; nos
  lacos de ocultos dos dois lados e na busca
  unica de manga, pagina repetida so parava no
  teto de 10, cada uma podendo levar o prazo
  inteiro.

## Correcao

- Prazo de 90s, igual ao anime, em todo
  carregamento de fonte do manga: fonte aberta
  (Paging), busca global, detalhes/capitulos e
  descoberta do Inicio (60s, devolvendo vazio pra
  nao travar o Inicio). Estourar o prazo vira
  erro "A fonte demorou demais pra responder.
  Tente de novo." na tela que ja mostra erro com
  tentar de novo; nunca mais gira pra sempre.
- Paginacao para quando a pagina nao traz titulo
  novo: fonte aberta de manga e de anime, lacos
  de ocultos (busca global/Feed/busca unica de
  anime e busca unica de manga). Pagina vazia com
  `hasNextPage` verdadeiro tambem para, porque
  nao traz titulo novo.
- Nada muda pra fonte que responde: mesmo prazo
  generoso do anime, mesma lista, mesmo aviso de
  ocultos do pacote 265.

Sem migracao, nada apagado, nenhuma protecao
afrouxada. O que ele vai ver agora quando uma
fonte nao responder: no maximo o prazo, e depois
a mensagem de que a fonte demorou demais, com
tentar de novo — em vez de carregando sem parar.
