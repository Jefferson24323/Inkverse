#!/usr/bin/env python3
# INKVERSE - auditoria 40b: correcao de formatacao do
# pacote 40 (feed de buscas salvas). Erro real do log:
# :app:spotlessKotlinApply FAILED, 1 lint error:
# AnimeFeed.kt:L446 ktlint Expecting an element.
# Causa: faltava a aspa de abertura em duas continuacoes
# de texto do AnimeFeed.kt criado pelo pacote 40:
# 1. Linha 446: a continuacao do aviso de fonte que nao
#    carregou comecava direto com o texto, sem aspa.
# 2. Linha 503: o mesmo no aviso de fonte sem Recentes
#    (o ktlint parou no primeiro erro; este viria depois).
# Como a formatacao falhou, o pacote 40 nao commitou e o
# arquivo dele continua na raiz. Este 40b ordena depois
# do 40 na ordem alfabetica, entao o workflow roda o 40
# (cria o AnimeFeed.kt) e em seguida este, que corrige
# as duas aspas antes da formatacao. NAO apagar o pacote
# 40 da raiz. Idempotente e de estado parcialmente
# aplicado: trecho ja corrigido e reconhecido e pulado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeFeed.kt"
)

QUEBRADO_1 = (
    '            ?: return "A fonte " + salva.fonteNome + '
    '" não está " +\n'
    '                instalada ou não carregou. '
    'Reinstale a extensão " +\n'
)
CORRETO_1 = (
    '            ?: return "A fonte " + salva.fonteNome + '
    '" não está " +\n'
    '                "instalada ou não carregou. '
    'Reinstale a extensão " +\n'
)

QUEBRADO_2 = (
    '                                            '
    'Esta fonte não tem " +\n'
)
CORRETO_2 = (
    '                                            '
    '"Esta fonte não tem " +\n'
)


def main() -> int:
    if not ARQUIVO.exists():
        print(
            "erro: AnimeFeed.kt nao encontrado. "
            "Nao apague o pacote 40 da raiz: ele precisa "
            "rodar antes deste 40b.",
            file=sys.stderr,
        )
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")
    erros = []

    if CORRETO_1 in texto:
        print("ja aplicado: aspa do aviso de fonte (linha 446)")
    elif QUEBRADO_1 in texto:
        texto = texto.replace(QUEBRADO_1, CORRETO_1, 1)
        print("corrigido: aspa do aviso de fonte (linha 446)")
    else:
        erros.append("trecho da linha 446 nao encontrado")

    if CORRETO_2 in texto:
        print("ja aplicado: aspa do aviso Recentes (linha 503)")
    elif QUEBRADO_2 in texto:
        texto = texto.replace(QUEBRADO_2, CORRETO_2, 1)
        print("corrigido: aspa do aviso Recentes (linha 503)")
    else:
        erros.append("trecho da linha 503 nao encontrado")

    if erros:
        for erro in erros:
            print("erro: " + erro, file=sys.stderr)
        print("pacote 40b NAO aplicado, nada foi escrito")
        return 1

    ARQUIVO.write_text(texto, encoding="utf-8")
    print("pacote 40b ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
