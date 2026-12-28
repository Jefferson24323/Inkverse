#!/usr/bin/env python3
# INKVERSE - auditoria 21b: correcao de compilacao do pacote 21.
# O player (modulo :app) usa o HttpServer da fonte e le a porta
# real (listeningPort), mas o HttpServer herda do NanoHTTPD e a
# dependencia estava declarada so como implementation no
# :source-api. Com implementation, quem depende do :source-api
# nao enxerga o NanoHTTPD, e o compilador parou com "Cannot
# access 'fi.iki.elonen.NanoHTTPD' which is a supertype of
# 'HttpServer'" + Unresolved reference 'listeningPort'.
# Correcao: declarar api(libs.nanohttpd) no :source-api, igual
# ao que o projeto ja faz com os tipos publicos do core/common
# (okhttp, rxJava). Mesma versao do catalogo, sem duplicar.
# Roda sozinho sobre o main atual (19, 20, 20b, 20c e 21 ja
# aplicados). Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
BUILD = RAIZ / "source-api/build.gradle.kts"

QUEBRADO = "    implementation(libs.nanohttpd)\n"
CORRETO = (
    "    // api (nao implementation): HttpServer herda do\n"
    "    // NanoHTTPD e o player le listeningPort, entao quem\n"
    "    // depende do source-api precisa enxergar a superclasse.\n"
    "    api(libs.nanohttpd)\n"
)


def main() -> int:
    if not BUILD.exists():
        print("erro: source-api/build.gradle.kts nao encontrado",
              file=sys.stderr)
        return 1
    texto = BUILD.read_text(encoding="utf-8")
    if "api(libs.nanohttpd)" in texto:
        print("ja aplicado: api(libs.nanohttpd) no source-api")
    elif QUEBRADO in texto:
        texto = texto.replace(QUEBRADO, CORRETO, 1)
        BUILD.write_text(texto, encoding="utf-8")
        print("corrigido: api(libs.nanohttpd) no source-api")
    else:
        print(
            "aviso: dependencia nanohttpd nao encontrada no "
            "source-api (estado inesperado)",
            file=sys.stderr,
        )
    print("pacote 21b ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
