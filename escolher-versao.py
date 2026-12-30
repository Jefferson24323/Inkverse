#!/usr/bin/env python3
# INKVERSE: escolhe a proxima versao do Montar sozinho.
# Esquema de tres numeros com virada, como o Jefferson
# definiu: sobe o ultimo ate 9, depois zera e sobe o do
# meio (6.1.9 -> 6.2.0); do meio e ultimo em 9, sobe o
# primeiro e zera os outros (6.9.9 -> 7.0.0, igual ao
# 0.9.9 -> 1.0.0 do exemplo dele). A sequencia continua
# de onde esta: codigo em 6.1 vira 6.1.0, sem voltar pra
# 0.6.x, que seria menor que a release 6.0 ja publicada.
# Regra: se a versao do codigo ainda nao virou release,
# ela mesma e a proxima (nada pula numero). Se ja virou
# release, incrementa a maior release que existe, com
# virada. Versao antiga de dois numeros vale como x.y.0.
# Nunca repete nem volta. Campo "versao" preenchido no
# Montar continua mandando; este script so roda com o
# campo vazio.
import argparse
import os
import pathlib
import re
import sys


def ler(texto):
    m = re.fullmatch(r"v?(\d+)\.(\d+)(?:\.(\d+))?", (texto or "").strip())
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))


def incrementa(versao):
    maior, meio, ultimo = versao
    if ultimo < 9:
        return (maior, meio, ultimo + 1)
    if meio < 9:
        return (maior, meio + 1, 0)
    return (maior + 1, 0, 0)


def proxima(atual, releases):
    existentes = [r for r in (ler(x) for x in releases) if r]
    if not existentes or atual > max(existentes):
        return atual
    return incrementa(max(existentes))


def versao_do_codigo():
    texto = pathlib.Path("app/build.gradle.kts").read_text(encoding="utf-8")
    m = re.search(r'versionName = "(\d+\.\d+(?:\.\d+)?)"', texto)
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
    print(f"{escolhida[0]}.{escolhida[1]}.{escolhida[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
