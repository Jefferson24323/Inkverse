#!/usr/bin/env python3
# INKVERSE - auditoria 44b: correcao do erro de compilacao
# do pacote 44 (log dele 2026-12-28 20:03, Montar INKVERSE
# :app:compileReleaseKotlin, um erro so):
# PlayerActivity.kt:706 Unresolved reference 'unaryPlus'
# for operator '+' on receiver of type 'String'.
# Causa: no aviso de software apos queda, a concatenacao
# quebrou com o + no comeco da linha seguinte. Em Kotlin a
# expressao termina no fim da linha anterior, entao o + da
# linha seguinte vira sinal unario aplicado na String, que
# nao existe. Correcao: + no fim da primeira linha.
# Varredura feita: era a unica linha assim no app inteiro
# (os outros + no comeco de linha sao ++ de incremento,
# validos), e o compilador apontou so esse erro no modulo.
# Idempotente e de estado parcialmente aplicado: trecho ja
# corrigido e reconhecido e pulado; aceita tambem a forma
# sem formatacao (recuo maior e espaco depois do +), caso
# rode antes do spotlessApply.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)

DEPOIS = (
    '                "O vídeo anterior fechou o app; tocando " +\n'
    '                    "com decodificação por software"\n'
)

ANTES_VARIANTES = [
    # Forma atual no main, depois do spotlessApply.
    (
        '                "O vídeo anterior fechou o app; tocando "\n'
        '                +"com decodificação por software"\n'
    ),
    # Forma crua do pacote 44, antes da formatacao.
    (
        '                "O vídeo anterior fechou o app; tocando "\n'
        '                    + "com decodificação por software"\n'
    ),
]


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: PlayerActivity.kt nao encontrado", file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")

    if DEPOIS in texto:
        print("ja aplicado: concatenacao do aviso de software")
    else:
        for antes in ANTES_VARIANTES:
            if antes in texto:
                texto = texto.replace(antes, DEPOIS, 1)
                print("aplicado: concatenacao do aviso de software")
                break
        else:
            print(
                "erro: trecho nao encontrado: "
                "concatenacao do aviso de software",
                file=sys.stderr,
            )
            return 1

    ARQUIVO.write_text(texto, encoding="utf-8")
    print("pacote 44b aplicado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
