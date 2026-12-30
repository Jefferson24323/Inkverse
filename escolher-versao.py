#!/usr/bin/env python3
# INKVERSE: escolhe a proxima versao do Montar sozinho.
# Regra: se a versao do codigo ainda nao virou release,
# ela mesma e a proxima (nada pula numero). Se ja virou
# release, sobe o segundo numero da maior release que
# existe (depois da 6.0 sai 6.1; depois da 6.9, 6.10).
# Nunca repete nem volta. Campo "versao" preenchido no
# Montar continua mandando; este script so roda com o
# campo vazio.
import argparse
import os
import pathlib
import re
import sys


def ler(texto):
    m = re.fullmatch(r"v?(\d+)\.(\d+)", (texto or "").strip())
    return (int(m.group(1)), int(m.group(2))) if m else None


def proxima(atual, releases):
    existentes = [r for r in (ler(x) for x in releases) if r]
    if not existentes or atual > max(existentes):
        return atual
    maior = max(existentes)
    return (maior[0], maior[1] + 1)


def versao_do_codigo():
    texto = pathlib.Path("app/build.gradle.kts").read_text(encoding="utf-8")
    m = re.search(r'versionName = "(\d+\.\d+)"', texto)
    if not m:
        raise SystemExit("versionName nao encontrado em app/build.gradle.kts")
    return ler(m.group(1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--atual", default="")
    parser.add_argument("--releases", default="")
    args = parser.parse_args()
    atual = ler(args.atual) if args.atual else versao_do_codigo()
    if not atual:
        raise SystemExit("versao atual invalida: " + args.atual)
    bruto = args.releases or os.environ.get("RELEASES", "")
    releases = re.split(r"[\s,;]+", bruto.strip()) if bruto.strip() else []
    escolhida = proxima(atual, releases)
    print(f"{escolhida[0]}.{escolhida[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
