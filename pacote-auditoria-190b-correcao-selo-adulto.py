#!/usr/bin/env python3
# INKVERSE pacote 190b - correcao do pacote 190.
# Os 8 logs do Jefferson (2026-12-31 02:09-02:54 UTC)
# sao todos o mesmo erro: Aplicar pacote, etapa
# Formatar codigo, :app:spotlessKotlinApply FAILED,
# 1 lint error ktlint(standard:function-naming) em
# AnimeComponentesTab.kt:L218. Causa: a edicao do 190
# ancorou em "internal fun SeloAdultoAnime()" sem a
# linha @Composable de cima; o @Composable ficou com
# a funcao nova SeloSemRepositorioAnime e o
# SeloAdultoAnime perdeu a anotacao. Este pacote
# devolve o @Composable, subido junto sem apagar o
# 190: o nome ordena depois do 190 e antes do 191,
# entao a mesma rodada roda 190, 190b, 191...198.
# Varredura da leva 190-198 pelo mesmo tipo: nenhum
# outro corte de anotacao. Exige o 190 aplicado
# (antes dele aborta sem escrever). Rodar de novo
# nao duplica. Nao altera .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [
    [
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
        "AnimeComponentesTab.kt",
        "}\n\ninternal fun SeloAdultoAnime() {\n",
        "}\n\n@Composable\ninternal fun SeloAdultoAnime() {\n",
    ],
]


def main():
    changelog = RAIZ / "CHANGELOG.md"
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE pacote 190" not in texto_changelog:
        print("Pacote 190 ainda nao aplicado; nada foi escrito.")
        return 1

    # Confere tudo antes de escrever qualquer arquivo.
    conteudos = {}
    for caminho, antigo, novo in EDICOES:
        if caminho not in conteudos:
            conteudos[caminho] = (RAIZ / caminho).read_text(
                encoding="utf-8"
            )
        atual = conteudos[caminho]
        if novo in atual:
            continue
        if atual.count(antigo) != 1:
            print("Trecho nao encontrado uma unica vez em " + caminho)
            print("Nada foi escrito.")
            return 1

    for caminho, antigo, novo in EDICOES:
        atual = conteudos[caminho]
        if novo in atual:
            continue
        if atual.count(antigo) != 1:
            print("Trecho sumiu ao aplicar em " + caminho)
            print("Nada foi escrito.")
            return 1
        conteudos[caminho] = atual.replace(antigo, novo, 1)

    for caminho, texto in conteudos.items():
        (RAIZ / caminho).write_text(texto, encoding="utf-8")

    print("Pacote 190b aplicado: @Composable do SeloAdultoAnime.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
