# INKVERSE — Yugen: progresso do tracker
# nunca anda pra tras (pacote 277)

Zip do Jefferson em 2027-01-01
(Yugen-main_9_ooyj.zip, copia datada em
repo-zip/Yugen-main-2027-01-01.zip).

## O que o Yugen e

App Android do projeto DeepSync: manga,
light novel e anime num app so, trackers
AniList, MyAnimeList e MangaBaka, motor de
extensoes Mihon/Tsundoku/Aniyomi e plugins
JS do LNReader, importar EPUB, sincronizar
por GitHub/Dropbox/WebDAV, widgets e bloqueio
do app. Sem conteudo embutido: fontes vem de
repositorios que a pessoa cadastra, igual ao
INKVERSE. Licenca GPLv3 (fork do DropSauce,
base Kotatsu): codigo dele nao entra no
INKVERSE; so comportamento, com codigo
proprio, como Animiru e Project Nox.

## O que ja existia (nao refeito)

- Manga, anime, fontes por repositorio
  cadastrado, busca global/unica, biblioteca,
  historico, downloads, widgets, bloqueio
  biometrico e atualizacao propria.
- Trackers dos dois lados, inclusive
  MangaBaka no manga; so o anime vinculado
  sincroniza, nunca a biblioteca inteira.
- Progresso do tracker nunca pra tras no
  manga: TrackChapter so avanca e
  SyncChapterProgressWithTrack fica com o
  maior entre local e conta.
- Importar EPUB ja le no leitor de manga
  (EpubPageLoader).

## O que faltava e entrou

No Yugen, sincronizar nunca move o progresso
pra tras. No anime do INKVERSE, desmarcar um
episodio chamava a sincronizacao automatica
com o progresso local menor e baixava o
progresso na conta do tracker. Agora a
sincronizacao automatica puxa o estado da
conta antes de enviar e manda o maior entre
local e conta; se puxar falhar, manda o
local como antes. O editor manual continua
mandando o valor que a pessoa escolheu,
inclusive baixar de proposito.

## Fila do Yugen (proximas fatias)

1. Leitor de light novel de verdade: texto
   corrido com estilos de rolagem, presets,
   fundo personalizado e texto pra fala.
2. Importar EPUB/PDF como obra da biblioteca
   (hoje o EPUB abre no leitor; falta virar
   item com progresso proprio).
3. Plugins JS estilo LNReader como mais um
   formato de fonte cadastrada.
4. Escolher capa e informacoes do tracker ou
   da fonte, por obra.
5. Previa ao vivo ao montar o Inicio
   (banner e fileiras ligaveis ja existem;
   falta ver o resultado enquanto monta).

Fora da fila: nome/marca do Yugen, qualquer
fonte embutida, scraping especifico e
sincronizar biblioteca por GitHub/Dropbox/
WebDAV, que e o backup na nuvem adiado pelo
Jefferson em 2026-12-30.
