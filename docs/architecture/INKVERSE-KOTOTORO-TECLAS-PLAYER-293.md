# INKVERSE — Kototoro conferido, teclas no
# player (pacote 293)

Link que o Jefferson mandou em 2027-01-01:
github.com/Kototoro-app/Kototoro. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que o repositorio traz, e a licenca

- Kototoro: app Compose de manga, novel e
  video num so, derivado originalmente do
  Kotatsu e hoje independente. OCR + traducao
  local dentro do leitor (balao de zoom
  inteligente com consulta de texto offline
  no commit mais recente), Anime4K/NCNN,
  DLNA, espacos personalizados por tipo/
  idioma/fonte, importacao local CBZ/EPUB/
  TXT/MKV/MP4, fontes Mihon/Aniyomi/IReader/
  Legado/TVBox/CloudStream cadastradas,
  trackers MAL/Kitsu/AniList/Bangumi/
  Shikimori/MangaUpdates, estatisticas,
  widget, atualizacao pelo GitHub Releases e
  sync WebDAV. Windows e iOS em previa.
- Licenca Apache 2.0, conferida no LICENSE
  do repositorio. Adaptar com credito; a
  fatia entrou com codigo proprio.

## O que ja existia (nao refeito)

- Layout Kototoro selecionavel, confirmado
  no aparelho dele, com a identidade
  roxo/ciano e preto absoluto por cima.
- Fontes e lojas cadastradas pelo usuario
  nos dois lados, Navegar de anime igual ao
  manga (275), busca global igual ao manga
  (276) e por voz (278), biblioteca com
  categorias/pastas/filtros, historico unico,
  downloads, atualizacoes agrupadas.
- Player MPV com play direto na maior
  qualidade e folha HQ (259), Anime4K, Cast,
  PiP, torrent (251, 272), pulo com tempos
  guardados offline (279), previa da legenda
  (280), escurecer alem do minimo (286),
  abrir arquivo de video do celular e
  controles de midia (fone, Bluetooth, tela
  de bloqueio).
- Trackers dos dois lados inclusive
  MangaBaka, progresso nunca pra tras (277),
  filtro de tracker (281), estatisticas e
  retrospectiva, widget de proximos
  episodios, conta Supabase e atualizacao
  propria com origem/tamanho/SHA-256.

## O que nao cabe ou esta adiado

- Marca e visual dele: fora; a identidade
  do INKVERSE e roxo/ciano com preto absoluto
  e os layouts escolhiveis que ja existem.
- Fonte embutida e scraping especifico: fora,
  como sempre; fonte aqui e cadastrada pelo
  usuario.
- OCR + traducao de pagina: atras da Etapa 3
  (Inkverse AI) e da conta, como registrado
  nas filas do 277 e do 289; nao entra agora.
- Sync WebDAV e backup em nuvem por arquivo:
  item 48 adiado por ele em 2026-12-30; o
  caminho e a conta Supabase.
- Android TV, Windows e iOS: fora (TV e o
  item 53 adiado por ele).
- Cor dinamica seguindo a capa: briga com a
  identidade, fora como nas outras referencias.

## O que entrou

Teclas no player, do suporte a controle do
Kototoro: o player nao ouvia teclado nem
controle de jogo (so toque, gestos e sessao
de midia). Agora, com o episodio aberto:

- Espaco, play/pause do controle, centro do
  direcional, Enter e botao A do controle de
  jogo pausam e retomam. Segurar nao repete.
- Seta esquerda/direita, L1/R1 e voltar/
  avancar do controle pulam 10 segundos pra
  tras ou pra frente; segurar repete o pulo.
- Volume e voltar continuam do sistema, sem
  interceptacao.

As teclas chamam as mesmas funcoes dos
botoes da tela e da sessao de midia
(alternarPausa e pular, com aviso na tela,
Cast e pulo guardado enquanto carrega), por
pontes registradas enquanto o player esta
na tela e limpas ao sair. Nada nasce ligado:
sem tecla, o player e o mesmo de antes.

## Fila do Kototoro pras proximas fatias

1. Espacos personalizados: escopos salvos
   por tipo, idioma e fonte no Navegar e na
   Biblioteca, sem perder Mangas | Animes.
2. DLNA alem do Cast, descobrindo aparelho
   na rede local, com o mesmo cuidado de
   nao derrubar o episodio tocando.
3. OCR + traducao no leitor quando a Etapa
   3 destravar, com chave propria e desligado
   por padrao.
4. Importar novel local (EPUB/TXT) como obra
   da biblioteca, junto das filas do 277/278.
5. Fonte quebrada marcada e filtro pra
   esconder/mostrar no Navegar, com aviso de
   quantas e por que, nos dois lados.
6. Transicao da capa ate os detalhes
   configuravel, respeitando reduzir
   animacoes e o preto absoluto.
