#!/usr/bin/env python3
# INKVERSE: escolhe a proxima versao do Montar sozinho.
# Esquema do Jefferson (corrigido no pacote 238, em
# 2026-12-31: "era pra comecar 0.6.4 em vez de 6.1.4"):
# 0.6.1, 0.6.2 ... 0.6.9 -> 0.7.0 ... 0.9.9 -> 1.0.0.
# Sobe o ultimo numero ate 9, depois zera e sobe o do
# meio; meio e ultimo em 9, sobe o primeiro e zera os
# outros. As releases antigas, publicadas na numeracao
# errada (1.2 ate 6.1.4), valem pela posicao equivalente
# na sequencia nova: 6.1.4 e 0.6.4, 5.4 e 0.5.4. Regra:
# se a versao do codigo ainda nao virou release, ela
# mesma e a proxima (nada pula numero). Se ja virou
# release, incrementa a maior posicao que existe, com
# virada. Nunca repete nem volta. O nome pode ser menor
# que o antigo sem problema: quem decide instalar por
# cima e o versionCode, que o Montar sobe a cada versao
# nova. Campo "versao" preenchido no Montar continua
# mandando; este script so roda com o campo vazio.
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


# Tags publicadas na numeracao antiga, antes da troca
# de nome do pacote 238. Release nova nao entra aqui:
# ela ja nasce na sequencia 0.6.x e vale como esta.
LEGADO = {
    "1.2", "1.3", "1.5", "1.6", "1.7", "1.8", "1.9",
    "2.0", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6",
    "2.7", "2.8", "2.9", "3.0", "3.1", "3.2", "3.3",
    "3.4", "3.5", "3.6", "3.7", "3.8", "3.9", "4.0",
    "4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "4.7",
    "4.8", "4.9", "5.0", "5.1", "5.2", "5.3", "5.4",
    "6.0", "6.1", "6.1.1", "6.1.2", "6.1.3", "6.1.4",
}


def equivalente(texto):
    # Posicao da release na sequencia nova. A antiga
    # 6.1.4 equivale a 0.6.4; a antiga de dois numeros
    # 5.4 equivale a 0.5.4. O rabo 6.1.x tambem mapeia,
    # caso uma 6.1.5 antiga tenha sido publicada antes
    # deste pacote aplicar.
    versao = ler(texto)
    if not versao:
        return None
    limpo = (texto or "").strip().lstrip("v")
    if limpo in LEGADO or versao[:2] == (6, 1):
        ultimo = versao[2] if limpo.count(".") == 2 else versao[1]
        return (0, versao[0], ultimo)
    return versao


def proxima(atual, releases):
    existentes = [r for r in (equivalente(x) for x in releases) if r]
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
