#!/usr/bin/env python3
# INKVERSE pacote 144 - correcao do Montar vermelho
# (2026-12-30): segunda falha, agora em
# :app:compileReleaseKotlin, 4 erros unicos antigos
# (leva do PDF/anime) que so apareceram porque o
# Montar nao rodava desde a leva 62+ e o Aplicar
# pacote nao compila. O erro do 109 ja foi corrigido
# no 143 e o :data compilou. Construido sobre o main
# com pacotes 11-143; nao desfaz nada. Nao muda tela
# nem comportamento.
# CAUSAS E CORRECOES:
# 1. AnimeBanco.kt:1137 "Unsupported escape
#    sequence": na regex que tira selo (dublado etc.)
#    do titulo, todos os escapes estavam dobrados
#    (\\(, \\[, \\], \\)) menos um: o \) dentro de
#    [^...] estava com barra simples, que o Kotlin
#    nao aceita em texto comum. Dobrada a barra; a
#    regex resultante e a mesma pretendida.
# 2. AnimeBanco.kt:1432/1435 capa personalizada:
#    getAnimeCustomCover (anime.sq) seleciona uma
#    coluna so, mas custom_thumbnail_url e TEXT
#    anulavel, entao o SQLDelight gera o tipo
#    proprio GetAnimeCustomCover (pra distinguir
#    "sem linha" de "coluna nula"), nao String?.
#    Extraido o campo custom_thumbnail_url antes
#    do takeIf isNotBlank. (Coluna de uma so e nao
#    anulavel, como note/anime_id, gera o tipo
#    direto - por isso getAnimeNoteBySourceAndUrl
#    e getAnimeWatchLaterBySourceAndUrl estao
#    certos como estao.)
# 3. AnimeDiagnostico.kt:266 "@Composable
#    invocations can only happen...": o
#    stringResource do rotulo de copiar estava
#    dentro do lambda onCopiar (clique, nao
#    composable). Titulo lido antes, no corpo
#    composable da tela (val tituloDiagnostico,
#    mesmo padrao do AnimeBiblioteca), e o clique
#    usa o valor pronto.
# VARREDURA nos dois arquivos e vizinhos
# (ui/browse/anime inteiro): unico escape nao
# suportado em texto comum e o da linha 1137 (o
# outro achado, AnimeVideos.kt, e texto cru
# """...""", valido); consultas de uma coluna so
# do anime.sq conferidas - getAnimeCustomCover e
# a unica de coluna anulavel usada assim, as
# demais (url, anime_id, id, category_id,
# folder_id, note) sao NOT NULL e geram o tipo
# direto; stringResource dentro de clique/lambda
# nao composable so o do onCopiar (os demais
# estao em corpo @Composable, em lambda
# @Composable de PreferenceScaffold/widget/texto,
# ou ja lidos antes em val, como no
# AnimeBiblioteca). O compilador do :app lista os
# erros do modulo inteiro de uma vez, entao os 4
# sao os que ha neste estado do codigo; Montar
# verde e a validacao.
# Secao de correcao no fim do CHANGELOG. Exige a
# correcao 143 aplicada antes. Rodar de novo nao
# duplica; arquivo diferente ou ancora nao unica
# aborta sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

_BS = chr(92)
_REGEX_ANTIGA = (
    '            Regex("[' + _BS * 2 + '(' + _BS * 2 + '[]([^' + _BS + ')'
    + _BS * 2 + ']]*)[' + _BS * 2 + ')' + _BS * 2 + ']]"),\n'
)
_REGEX_NOVA = (
    '            Regex("[' + _BS * 2 + '(' + _BS * 2 + '[]([^' + _BS * 2 + ')'
    + _BS * 2 + ']]*)[' + _BS * 2 + ')' + _BS * 2 + ']]"),\n'
)

NEW_FILES = {}
EDITS = [
    (
        'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
        _REGEX_ANTIGA,
        _REGEX_NOVA,
    ),
    (
        'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
        '            banco(context).animeQueries\n'
        '                .getAnimeCustomCover(fonteId, url)\n'
        '                .awaitAsOneOrNull()\n'
        '                ?.takeIf { it.isNotBlank() }\n',
        '            banco(context).animeQueries\n'
        '                .getAnimeCustomCover(fonteId, url)\n'
        '                .awaitAsOneOrNull()\n'
        '                ?.custom_thumbnail_url\n'
        '                ?.takeIf { it.isNotBlank() }\n',
    ),
    (
        'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDiagnostico.kt',
        '    val relatorio = if (dados == null) {\n'
        '        null\n'
        '    } else {\n'
        '        montarRelatorio(dados, testes)\n'
        '    }\n',
        '    val relatorio = if (dados == null) {\n'
        '        null\n'
        '    } else {\n'
        '        montarRelatorio(dados, testes)\n'
        '    }\n'
        '    val tituloDiagnostico =\n'
        '        stringResource(MR.strings.ink_diagnostico)\n',
    ),
    (
        'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDiagnostico.kt',
        '                        context.copyToClipboard(\n'
        '                            stringResource(MR.strings.ink_diagnostico),\n'
        '                            relatorio,\n',
        '                        context.copyToClipboard(\n'
        '                            tituloDiagnostico,\n'
        '                            relatorio,\n',
    ),
]
CHANGELOG = '\n## INKVERSE correcao 144 — modulo do app compilando\n\n- O Montar INKVERSE deu vermelho em `:app:compileReleaseKotlin` com 4 erros antigos da leva de anime: escape com barra simples na regex de selos do `AnimeBanco` (o Kotlin nao aceita; barra dobrada, mesma regex), capa personalizada tratando o tipo gerado `GetAnimeCustomCover` como texto (coluna anulavel; agora extrai `custom_thumbnail_url`) e `stringResource` dentro do clique de copiar no `AnimeDiagnostico` (titulo lido antes, no corpo composable). Sem mudanca de tela nem de comportamento.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "correcao 143" not in changelog:
        print("ABORTA: correcao 143 nao aplicada; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    novos = {}
    for rel, antigo, novo in EDITS:
        atual = novos.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            novos[rel] = atual
            continue
        if atual.count(antigo) != 1:
            print(f"ABORTA: ancora nao unica em {rel}: {antigo[:60]!r}; nada foi escrito.")
            return 1
        novos[rel] = atual.replace(antigo, novo)
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in novos.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "correcao 144" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 144")
    return 0


if __name__ == "__main__":
    sys.exit(main())
