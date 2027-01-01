# INKVERSE — Shinyomi e NyanTV conferidos,
# pulo offline (pacote 279)

Zips que o Jefferson mandou em 2027-01-01:
Shinyomi-main.zip e NyanTV-main.zip, copias
datadas em repo-zip. Nenhum zip subiu inteiro
e nenhum codigo foi copiado.

## O que cada um e, e a licenca

- Shinyomi: app de computador (servidor Rust
  com tela web) de manga, light novel e
  anime, com extensoes Mihon/Aniyomi, temas
  em pacotes, servidor na rede local e
  sincronizacao por GitHub/Dropbox/OneDrive/
  WebDAV. Licenca GPLv3: so comportamento e
  layout de referencia, codigo proprio.
- NyanTV: app de Android TV de
  acompanhamento de anime, serie e filme
  (AniList, MyAnimeList, Simkl), com
  controle remoto, trailer e tempos de pular
  offline. Licenca AGPLv3: idem.

## O que ja existia (nao refeito)

- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka.
- Layouts e temas selecionaveis, servidor
  local, trailer, segurar pra acelerar,
  previa ao arrastar a barra, widget de
  proximos episodios, importar loja por link
  (tachiyomi/mihon/aniyomi/inkverse) e
  atualizacao propria pelo GitHub Releases.
- Pular abertura/encerramento inteligente
  com tempos da comunidade (AniSkip, 41) e
  cache local do ID pelo titulo.

## O que nao cabe ou esta adiado

- Android TV e controle remoto (NyanTV):
  item 53, adiado por ele em 2026-12-30.
- Cor seguindo a capa do titulo (Shinyomi):
  briga com a identidade roxo/ciano e o
  preto absoluto; so como opcao se ele pedir.
- Sincronizacao em nuvem por arquivo
  (Shinyomi): item 48, adiado por ele. A
  conta Supabase e o caminho escolhido.
- Pacote de tema da comunidade em zip,
  novel EPUB local e fonte JS de outro
  ecossistema: ficam na fila, fatias
  proprias se ele quiser.

## O que faltava e entrou

- Tempos de pular guardados no aparelho,
  ideia dos tempos offline do NyanTV com
  codigo proprio: achou os intervalos uma
  vez, guarda por anime/episodio/duracao no
  mesmo cache local do AniSkip. Sem rede ou
  com a rede falhando, o botao Pular usa o
  guardado na hora; achando de novo na rede,
  o guardado e atualizado. Intervalo
  guardado passa pela mesma validacao de
  tamanho e de caber no episodio.
