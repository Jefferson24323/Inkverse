#!/usr/bin/env python3
# INKVERSE pacote 277: primeira fatia do Yugen,
# zip que o Jefferson mandou em 2027-01-01
# (Yugen-main_9_ooyj.zip, copia datada em
# repo-zip/Yugen-main-2027-01-01.zip).
# O Yugen e o app Android do projeto DeepSync:
# manga, light novel e anime num app so, com
# trackers AniList/MyAnimeList/MangaBaka,
# extensoes Mihon/Tsundoku/Aniyomi e plugins
# LNReader, sem conteudo embutido. Licenca
# GPLv3: codigo dele nao entra; so o
# comportamento, com codigo proprio.
# Comportamento aproveitado nesta fatia: no
# Yugen o progresso do tracker nunca anda pra
# tras, entao sincronizar duas vezes ou de dois
# aparelhos e seguro.
# Conferido no INKVERSE: o lado manga ja faz
# isso (TrackChapter so avanca, SyncChapter
# ProgressWithTrack fica com o maior). O lado
# anime nao: desmarcar um episodio chamava a
# sincronizacao automatica com o progresso
# local menor e baixava o progresso no
# AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/
# Simkl. Regra dele: tudo que pega no manga
# pega no anime.
# O que entra: a sincronizacao automatica do
# anime puxa o estado da conta antes de enviar
# e manda o maior progresso entre o local e o
# da conta. Se puxar falhar, manda o local
# como antes (falha macia, nunca derruba).
# O editor manual continua mandando o que a
# pessoa escolheu, inclusive baixar: escolha
# explicita dela vence.
# Fila do Yugen registrada no doc: leitor de
# light novel com texto pra fala, importar
# EPUB/PDF, plugins LNReader, escolher capa/
# info do tracker ou da fonte, previa ao vivo
# do Inicio. Fora: marca/nome dele, fonte
# embutida, scraping especifico e sincronizar
# por GitHub/Dropbox/WebDAV (backup na nuvem
# adiado por ele em 2026-12-30).
# Sobre o 276, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Yugen: progresso do tracker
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
"""

CHANGELOG = """
## INKVERSE pacote 277
- Primeira fatia do Yugen (zip dele de
  2027-01-01, GPLv3, so comportamento):
  progresso do tracker de anime nunca anda
  pra tras na sincronizacao automatica.
  Desmarcar episodio nao baixa mais o
  progresso no AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl; manda o maior
  entre local e conta, igual ao manga.
  Editor manual continua mandando o valor
  escolhido. Fila do Yugen registrada no
  doc INKVERSE-YUGEN-PROGRESSO-TRACKER-277.
"""

RAIZ = pathlib.Path.cwd()
GATE = (
    RAIZ
    / "docs/architecture/INKVERSE-BUSCA-GLOBAL-IGUAL-MANGA-276.md"
)
if not GATE.exists():
    print("Pacote 276 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


TRACKERS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeTrackers.kt"
)

# 1) Sincronizacao automatica: puxa o estado da
# conta e manda o maior progresso, nunca menor.
trocar(
    TRACKERS,
    """                    val notaLocal = AnimeMonitoramento
                        .nota(appContext, fonteId, animeUrl)
                    enviar(
                        appContext,
                        servico,
                        remoteId,
                        statusLocal.ifBlank { "assistindo" },
                        notaLocal,
                        progresso,
                    )
""",
    """                    val notaLocal = AnimeMonitoramento
                        .nota(appContext, fonteId, animeUrl)
                    // INKVERSE pacote 277 (Yugen): o
                    // progresso automatico nunca anda
                    // pra tras, igual ao manga.
                    // Desmarcar episodio nao baixa o
                    // progresso na conta; vale o maior
                    // entre local e conta. Puxar falhou,
                    // manda o local como antes.
                    val progressoConta = runCatching {
                        puxar(appContext, servico, remoteId)
                            ?.progresso
                    }.getOrNull()
                    val progressoFinal = maxOf(
                        progresso,
                        progressoConta ?: progresso,
                    )
                    enviar(
                        appContext,
                        servico,
                        remoteId,
                        statusLocal.ifBlank { "assistindo" },
                        notaLocal,
                        progressoFinal,
                    )
""",
    "val progressoFinal = maxOf(",
)

# 2) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-YUGEN-PROGRESSO-TRACKER-277.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 277" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "progresso nos servicos de monitoramento" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Desmarcar um episodio nao baixa mais o\n"
        "  progresso nos servicos de monitoramento\n"
        "  vinculados: a sincronizacao automatica\n"
        "  mantem o maior progresso, igual aos\n"
        "  mangas. Baixar de proposito continua\n"
        "  possivel no editor manual.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Unmarking an episode no longer lowers\n"
        "  your progress on linked tracking\n"
        "  services: automatic sync keeps the\n"
        "  furthest progress, just like manga.\n"
        "  Lowering it on purpose is still\n"
        "  possible in the manual editor.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 277 aplicado.")
