# INKVERSE — Moku conferido, automacao
# de download por anime (pacote 294)

Link que o Jefferson mandou em 2027-01-01:
github.com/moku-project/Moku. Nada subiu
inteiro e nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Moku: leitor de computador (Tauri, sem
  Electron) de manga, novel e anime numa
  biblioteca so, com o backend Tsunagu
  embutido nas versoes de desktop. Fontes
  por extensao cadastrada, compativeis com
  repositorios Mihon/Aniyomi e LNReader,
  sem conteudo embutido. Pastas com
  ordenacao e filtro proprios, historico e
  estatisticas, tracker AniList com
  sincronizacao nos dois sentidos,
  automacao por obra nos detalhes da serie
  (baixar antes e apagar depois de ler),
  sincronizacao entre aparelhos pela rede
  de casa com codigo/QR, presenca no
  Discord, temas inclusive alto contraste
  e backup .tachibk.
- Licenca Apache 2.0, conferida no
  LICENSE: adaptar com credito, com codigo
  proprio, igual AniZen/Aniyomi/Animetail.

## O que ja existia (nao refeito)

- Biblioteca de mangas e animes com
  categorias/pastas, ordenacao por
  categoria (202), filtros de estado,
  genero, tracker (281) e busca.
- Historico, estatisticas com sequencia de
  dias, calendario, retrospectiva.
- Trackers dos dois lados com progresso
  nunca pra tras (277), pular abertura com
  tempos guardados sem rede (279).
- Downloads com fila, notificacao,
  baixar adiantado com numero a escolha
  (204), apagar depois de assistir com
  categorias/pastas protegidas, so Wi-Fi,
  madrugada, espaco e carregando.
- Temas e layouts, inclusive
  monocromatico de alto contraste e preto
  absoluto; backup e restauracao;
  atualizacao propria com origem e
  integridade conferidas.

## Nao cabe / adiado

- Sincronizar aparelhos pela rede de casa
  com QR: e o backup na nuvem adiado por
  ele (item 48); o caminho e a conta
  Supabase e a Comunidade.
- Presenca no Discord: ja esta na fila do
  Zangetsu (278) e do Kiroku (291).
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Automacao por obra do Moku, nos detalhes:
o menu dos detalhes do anime ganha o item
"Baixar automaticamente os proximos 3
episodios" (texto que ja existia) valendo
so pra aquele anime, com o sinal de ligado
no icone. Ligado, ao abrir um episodio no
player os 3 seguintes entram na fila mesmo
com o automatico geral desligado; se o
geral ja manda baixar mais, vale o numero
geral. Nasce desligado pra todo anime e
so ele liga, anime por anime. As travas
de sempre continuam valendo: so Wi-Fi,
limite de espaco, so carregando, janela
da madrugada e modo anonimo nao dispara;
quem ja esta baixado, na fila, pausado ou
com erro nao duplica nem reativa sozinho.

## Fila do Moku

1. Automacao por obra tambem no manga
   (paridade: baixar os proximos capitulos
   so daquela obra, nos detalhes).
2. Apagar depois de ler por obra, alem do
   geral que ja existe nos dois lados.
3. Filtro 18+ por tags ampliado, sem
   esconder nada por padrao e com aviso do
   que ficou escondido, igual as fontes.
4. Aviso curto na tela quando um download
   termina com o app aberto, alem da
   notificacao que ja existe.
