# INKVERSE pacote 251 - torrent mais rapido

Pedido do proprietario: "Pode melhorar o play do
torrent" / "Deixe a velocidade mais rapido".

## O que limitava

- O motor TorrServer embutido (pacote 22) subia sem
  nenhum ajuste: valiam os padroes dele, 25 conexoes
  com fontes, cache de 64 MB, preload de 50% do
  cache antes de tocar e leitura adiantada de 95%.
- A espera dos metadados consultava de 3 em 3
  segundos sem mostrar fontes nem velocidade.
- O MPV tocava o stream local sem cache reforcado.
- A escolha do arquivo podia pegar sample/trailer
  ou arquivo que nao e video pelo index= do magnet.

## Numeros que mudaram

- Conexoes com fontes: 25 -> 60 por torrent.
- Limite de conexoes DHT: padrao -> 1000.
- Cache do motor: 64 MB -> 256 MB.
- Preload antes de tocar: 50% -> 10% do cache
  (quase o mesmo tanto absoluto, comeca antes e o
  resto enche tocando).
- Leitura adiantada: 95% -> 100% do cache.
- Modo responsivo do leitor: ligado.
- Limite de baixar/subir: nenhum (0).
- Desconexao do torrent: 30s -> 60s.
- Trackers publicos: 14 -> 22, fora os extras que
  o proprietario cola nas configuracoes.
- Consulta da espera: 3s -> 0,8s, mesmo teto de
  ~2 minutos, mostrando fontes, fontes completas,
  velocidade e tempo na tela.
- Cache do MPV so no stream do torrent: demuxer
  256 MiB, volta 64 MiB, 120s de leitura adiantada.

Os ajustes sao aplicados uma vez por abertura do
app, antes de adicionar o torrent, e falham macio:
se a versao do motor nao aceitar algum campo, ele
ignora e o torrent toca como antes. Link direto,
download e servidor local nao mudam.

## Limite honesto

Velocidade de torrent depende das fontes (peers) e
da internet: torrent sem fonte completa nao toca
em aplicativo nenhum, e nenhum ajuste cria fonte.
O que o pacote faz e aproveitar melhor as fontes
que existem e comecar a tocar com menos espera.
