# INKVERSE — Aniyomi conferido, escurecer
# alem do minimo (pacote 286)

Link que o Jefferson mandou em 2027-01-01:
github.com/aniyomiorg/aniyomi. Aniyomi ja e
referencia dele desde 2026-12-28, a mais
proxima do que ele esta construindo. Licenca
Apache 2.0: adaptar com credito. Nada subiu
inteiro.

## O que o repositorio traz de novo

- v0.18.2.1 (2026-09-14): suporte a
  extensions-lib v17.
- v0.18.2.0: entradas relacionadas,
  servidor HTTP pra uso das extensoes,
  previa em miniatura ao arrastar a barra e
  torrent no player.
- Antes: hosters e temporadas da fonte,
  tempos de pular vindos da extensao, filtros
  de video, brilho negativo (escurecer alem
  do minimo), botoes personalizados em Lua,
  editor de script do MPV, selecao de legenda
  automatica melhor e tamanho da lista em
  controle deslizante.

## O que ja existia (nao refeito)

- Torrent com envio limitado e cache pela
  memoria (251, 272), previa ao arrastar
  (65), hosters/temporadas, servidor HTTP da
  fonte subindo no player, pular abertura com
  tempos da fonte/comunidade e offline
  (41, 279), Anime4K e filtros, mpv.conf,
  busca por voz (278), trackers dos dois
  lados sem andar pra tras (277) e
  atualizacao propria.

## Fila do Aniyomi

1. extensions-lib v17: conferir o formato
   novo contra as lojas reais dele (yuzono,
   salmanbappi, ProjectNox) antes de mexer;
   fonte instalada nao pode sumir.
2. Entradas relacionadas da fonte nos
   detalhes, mangá e anime.
3. Botoes personalizados do player e editor
   de script, alem do mpv.conf atual.
4. Tamanho da lista em controle deslizante
   nas bibliotecas dos dois lados.

Fora: marca/nome dele, fonte embutida e
scraping especifico.

## O que faltava e entrou

- Escurecer alem do minimo, comportamento do
  brilho negativo do Aniyomi com codigo
  proprio: o gesto de brilho desce abaixo de
  1% ate -70%; abaixo do minimo, o brilho da
  tela fica no minimo e uma camada preta
  sobre o video escurece o resto. Os
  controles ficam por cima, legiveis. O valor
  lembrado pro proximo episodio guarda tambem
  o escurecimento. Nada nasce ligado: so
  acontece arrastando o brilho pra baixo.
