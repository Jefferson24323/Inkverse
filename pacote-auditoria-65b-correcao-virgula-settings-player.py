#!/usr/bin/env python3
# INKVERSE - auditoria 65b: correcao do erro do
# Aplicar pacote depois do pacote 65 (log do
# Jefferson 2026-12-29 10:19, :app:spotlessKotlinApply
# FAILED, 1 lint error):
# SettingsPlayerScreen.kt:L113 ktlint Expecting ','.
# Causa: no pacote 65 (miniatura ao arrastar), o
# subtitulo do interruptor novo em Configuracoes ->
# Player foi quebrado em varios pedacos de texto sem
# o + entre eles. Em Kotlin, pedaco de texto colado
# no outro sem + nao junta: o formatador espera uma
# virgula ali e para. O pacote 65 ficou na raiz sem
# entrar no codigo.
# Correcao: coloca o + no fim de cada pedaco do
# subtitulo, igual ao subtitulo do AniSkip logo
# acima. O pacote 65 de origem tambem foi corrigido
# localmente com a mesma edicao.
# Varredura das edicoes do 65: eram os unicos
# pedacos de texto sem +; o resto das edicoes nao
# tem virgula solta nem faltando do mesmo tipo.
# Nome ordena depois do 65: subir junto com ele,
# SEM apagar o 65 da raiz; os dois rodam na mesma
# execucao, o 65 primeiro e o 65b logo depois.
# Idempotente e de estado parcialmente aplicado:
# cada pedaco e conferido sozinho, entao rodar de
# novo ou com parte ja corrigida converge pro mesmo
# resultado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

EDICOES = [
    (
        "mais no subtitulo da miniatura (1 de 4)",
        '                        subtitle = "Ao arrastar a barra de tempo, "\n',
        '                        subtitle = "Ao arrastar a barra de tempo, " +\n',
    ),
    (
        "mais no subtitulo da miniatura (2 de 4)",
        '                            "mostra a imagem do quadro naquele "\n',
        '                            "mostra a imagem do quadro naquele " +\n',
    ),
    (
        "mais no subtitulo da miniatura (3 de 4)",
        '                            "momento acima da bolinha, igual a "\n',
        '                            "momento acima da bolinha, igual a " +\n',
    ),
    (
        "mais no subtitulo da miniatura (4 de 4)",
        '                            "Netflix. Em torrent, servidor local "\n',
        '                            "Netflix. Em torrent, servidor local " +\n',
    ),
]


def main() -> int:
    arquivo = RAIZ / SETTINGS
    if not arquivo.exists():
        print("erro: " + SETTINGS + " nao encontrado", file=sys.stderr)
        return 1
    texto = arquivo.read_text(encoding="utf-8")
    for rotulo, antes, depois in EDICOES:
        if depois in texto and antes not in texto:
            print("ja aplicado: " + rotulo)
        elif texto.count(antes) == 1:
            texto = texto.replace(antes, depois, 1)
            print("aplicado: " + rotulo)
        else:
            print("erro: ancora nao encontrada: " + rotulo, file=sys.stderr)
            return 1
    arquivo.write_text(texto, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
