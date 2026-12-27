#!/usr/bin/env python3
# INKVERSE - Correcao da fase 2b (falha de compilacao no Montar).
#
# Sobe este arquivo sozinho na raiz do repositorio (nenhum outro
# pacote*.py junto): o workflow "Aplicar pacote" roda, aplica, formata
# e commita, sem compilar. Depois rode o "Montar INKVERSE" de novo.
#
# O que corrige, sem mudar comportamento e sem desfazer a 2b:
# 1. AnimeDetailsScreen.kt: tipos explicitos no Triple de
#    detalhes/episodios/temporadas (o compilador nao inferia os tipos
#    dos ramos com emptyList() e a compilacao parava ali).
# 2. PlayerActivity.kt: a fabrica HTTP (headers da fonte) passa a ser
#    envolvida pela DefaultDataSource, entao video de arquivo do
#    celular (content://, file://) volta a tocar, mantendo
#    headers/legendas/HLS/DASH da fonte de anime.
# Idempotente: rodar de novo nao duplica nem trava.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent


def ler(caminho):
    arquivo = RAIZ / caminho
    if not arquivo.exists():
        print(f"ERRO: nao achei {caminho} - a fase 2b esta aplicada?")
        sys.exit(1)
    return arquivo, arquivo.read_text(encoding="utf-8")


def trocar(texto, antes, depois, rotulo):
    if depois in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    if antes not in texto:
        print(f"ERRO: trecho nao encontrado ({rotulo})")
        sys.exit(1)
    print(f"aplicando: {rotulo}")
    return texto.replace(antes, depois, 1)


def corrigir_detalhes():
    caminho = (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
        "AnimeDetailsScreen.kt"
    )
    arquivo, texto = ler(caminho)
    if "val resultado: Triple<SAnime, List<SEpisode>, List<SAnime>>" not in texto:
        texto = trocar(
            texto,
            "                val resultado = withContext(Dispatchers.IO) {",
            "                val resultado: Triple<SAnime, List<SEpisode>, List<SAnime>> =\n"
            "                    withContext(Dispatchers.IO) {",
            "tipo explicito do resultado (detalhes/episodios/temporadas)",
        )
    # O corpo do withContext fica um nivel mais fundo no texto original;
    # o spotlessApply do workflow reindenta. Os ramos tambem ganham
    # tipos explicitos pra inferencia nao depender do contexto.
    for antes, depois, rotulo in [
        (
            "Triple(atualizacao.anime, emptyList(), atualizacao.seasons)",
            "Triple(atualizacao.anime, emptyList<SEpisode>(), atualizacao.seasons)",
            "ramo seasons: episodios vazios tipados",
        ),
        (
            "Triple(comTemporadas.anime, emptyList(), comTemporadas.seasons)",
            "Triple(comTemporadas.anime, emptyList<SEpisode>(), comTemporadas.seasons)",
            "ramo seasons revelado nos detalhes: episodios vazios tipados",
        ),
        (
            "Triple(atualizacao.anime, atualizacao.episodes, emptyList())",
            "Triple(atualizacao.anime, atualizacao.episodes, emptyList<SAnime>())",
            "ramo episodios: temporadas vazias tipadas",
        ),
    ]:
        texto = trocar(texto, antes, depois, rotulo)
    arquivo.write_text(texto, encoding="utf-8")


def corrigir_player():
    caminho = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
    arquivo, texto = ler(caminho)
    texto = trocar(
        texto,
        "import androidx.media3.datasource.DefaultHttpDataSource\n",
        "import androidx.media3.datasource.DefaultDataSource\n"
        "import androidx.media3.datasource.DefaultHttpDataSource\n",
        "import da DefaultDataSource",
    )
    texto = trocar(
        texto,
        "            .setMediaSourceFactory(DefaultMediaSourceFactory(fabricaHttp))",
        "            .setMediaSourceFactory(\n"
        "                DefaultMediaSourceFactory(\n"
        "                    DefaultDataSource.Factory(context, fabricaHttp),\n"
        "                ),\n"
        "            )",
        "fabrica HTTP envolvida pela DefaultDataSource (arquivo local)",
    )
    arquivo.write_text(texto, encoding="utf-8")


def main():
    corrigir_detalhes()
    corrigir_player()
    print("Correcao da fase 2b aplicada: tipos explicitos + arquivo local no player.")


if __name__ == "__main__":
    main()
