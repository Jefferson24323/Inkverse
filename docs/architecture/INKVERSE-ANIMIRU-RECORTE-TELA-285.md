# INKVERSE — Animiru conferido, evitar o
# recorte da tela (pacote 285)

Link que o Jefferson mandou em 2027-01-01:
github.com/animiruorg/Animiru. Animiru ja e
referencia dele desde 2026-12-27. Nada
subiu inteiro e nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Animiru: fork do Mihon e do Aniyomi,
  player de video completo em MPV pra
  anime, donghua e series, fontes por
  repositorio cadastrado, trackers
  AniList/MyAnimeList/Kitsu/Shikimori/
  Simkl/Bangumi/Hikka, categorias, temas,
  downloads e backup local ou na nuvem do
  usuario. Sem conteudo embutido.
- Licenca GPLv3, conferida no LICENSE e no
  README: codigo dele nao entra no
  INKVERSE. So comportamento e layout de
  referencia, com codigo proprio, igual
  Project Nox, Yugen e Zangetsu.
- Novidades recentes dele: interface
  MPVStreamable pras extensoes, opcao de
  nao mostrar o video sobre os cantos/
  recorte da tela, calendario de exibicao,
  argumentos ffmpeg por faixa, modos de
  exibicao dos relacionados, gestos de
  zoom/pan/segurar pra acelerar, navegacao
  quadro a quadro e tamanho da miniatura
  do episodio.

## O que ja existia (nao refeito)

- Player MPV completo, play direto na maior
  qualidade com folha HQ (259), pulo
  inteligente com tempos guardados sem
  rede (279), torrent com cache pela
  memoria e envio limitado (251, 272),
  Cast, PiP, legendas da internet com
  chave dele (172) e previa da legenda
  (280).
- Fontes e lojas cadastradas pelo usuario,
  Navegar de anime igual ao manga (275),
  busca global igual ao manga (276),
  busca por voz (278), pesquisa
  atravessando filtros (263) e aviso de
  escondidas com Mostrar (250).
- Biblioteca com categorias, pastas, capa
  personalizada, selecao e migracao em
  lote, filtro por tracker vinculado
  (281), historico, downloads offline,
  calendario, estatisticas, widget de
  proximos episodios e atualizacao propria.
- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka, com
  progresso nunca pra tras (277). Hikka e
  o unico tracker dele que falta aqui.
- Gestos de zoom e segurar pra acelerar ja
  existem; calendario de exibicao ja existe
  como Calendario.

## O que nao cabe ou esta adiado

- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.
- Backup na nuvem por servico de arquivo:
  item 48, adiado por ele em 2026-12-30. A
  conta Supabase e o caminho.
- Android TV: item 53, adiado por ele.

## O que entrou

Opcao "Evitar recorte da camera" em
Configuracoes -> Player, grupo Tela, perto
do video vertical e do PiP automatico.
Nasce desligada: desligada, o player abre
igual a antes, sem tocar na janela. Ligada,
a abertura do player pede pro Android
manter a janela fora da area do recorte da
camera (LAYOUT_IN_DISPLAY_CUTOUT_MODE_NEVER,
Android 9+), entao o video nao passa sobre
o recorte; em troca pode aparecer tarja
preta na borda do recorte. Vale na proxima
abertura do episodio, como as outras
opcoes de tela. Textos novos nos tres
idiomas. Sem migracao, sem apagar dado.

## Fila do Animiru pras proximas fatias

1. Tracker Hikka (login dele, vinculado na
   mao como os outros; nunca a biblioteca
   inteira).
2. Navegacao quadro a quadro no player
   pausado (avancar/voltar um quadro).
3. Tamanho da miniatura do episodio nos
   detalhes.
4. Modos de exibicao dos relacionados nos
   detalhes.
5. Interface MPVStreamable e argumentos
   ffmpeg por faixa: mexem no formato das
   extensoes, conferir contra as lojas
   reais dele antes de anunciar.
6. Pular faixa quebrada no download e nao
   comecar a tocar antes das faixas
   externas carregarem.
