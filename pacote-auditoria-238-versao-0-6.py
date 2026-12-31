#!/usr/bin/env python3
"""INKVERSE pacote 238 - numero da versao na sequencia 0.6.x.

O Jefferson corrigiu em 2026-12-31: "era pra comecar
0.6.4 em vez de 6.1.4". O esquema dele e 0.6.1, 0.6.2
... 0.6.9 -> 0.7.0 ... 0.9.9 -> 1.0.0; o pacote 180
continuou a numeracao antiga (6.1.x) na casa errada.

Estado conferido no repositorio: ultima release
publicada v6.1.4; codigo em versionName 6.1.5 com
versionCode 89 (bump do Montar das 13:03 de
2026-12-31, que falhou na compilacao e nao virou
release; correcao no pacote 237). A posicao atual na
sequencia dele e 0.6.5: a 6.1.4 publicada equivale a
0.6.4 e a proxima release e a 0.6.5, sem pular nem
repetir numero.

O que muda:
- app/build.gradle.kts: versionName 6.1.5 -> 0.6.5 e
  versionCode 89 -> 90. O Android decide instalar por
  cima pelo versionCode, nao pelo nome, entao o nome
  menor instala normal sobre a 6.1.4 (codigo 88) e o
  codigo interno continua sempre subindo.
- escolher-versao.py: releases antigas (numeracao
  1.2 ate 6.1.4) sao mapeadas pra posicao equivalente
  na sequencia nova (6.1.4 -> 0.6.4) antes de escolher;
  a virada 0.6.9 -> 0.7.0 e 0.9.9 -> 1.0.0 ja era a do
  incrementa. Campo versao vazio continua automatico e
  campo preenchido continua mandando no Montar.
- NOVIDADES anotado pt+en (o numero novo e visivel
  pra quem instala).

Sem migracao, sem apagar dado, conta por ultimo. O
workflow do Montar nao muda: a trava dele (versao nao
pode ser menor que a do codigo) passa porque o codigo
ja entra renomeado pra 0.6.5.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

CABECALHO_ANTIGO = """# INKVERSE: escolhe a proxima versao do Montar sozinho.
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
"""

CABECALHO_NOVO = """# INKVERSE: escolhe a proxima versao do Montar sozinho.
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
"""

PROXIMA_ANTIGA = """def proxima(atual, releases):
    existentes = [r for r in (ler(x) for x in releases) if r]
    if not existentes or atual > max(existentes):
        return atual
    return incrementa(max(existentes))
"""

PROXIMA_NOVA = '''# Tags publicadas na numeracao antiga, antes da troca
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
'''

EDICOES = {
    "app/build.gradle.kts": [
        (
            "        versionCode = 89\n"
            '        versionName = "6.1.5"\n',
            "        versionCode = 90\n"
            '        versionName = "0.6.5"\n',
        ),
    ],
    "escolher-versao.py": [
        (CABECALHO_ANTIGO, CABECALHO_NOVO),
        (PROXIMA_ANTIGA, PROXIMA_NOVA),
    ],
    "NOVIDADES.md": [
        (
            "## Português\n\n- Menu inferior personalizável",
            "## Português\n\n"
            "- O número da versão entrou na sequência nova: "
            "esta é a 0.6.5, seguindo 0.6.6, 0.6.7 até "
            "0.6.9, depois 0.7.0. Instala por cima da "
            "anterior normalmente, sem perder nada.\n\n"
            "- Menu inferior personalizável",
        ),
        (
            "## English\n\n- Customizable bottom menu",
            "## English\n\n"
            "- The version number moved to the new "
            "sequence: this is 0.6.5, followed by 0.6.6, "
            "0.6.7 up to 0.6.9, then 0.7.0. It installs "
            "over the previous one as usual, losing "
            "nothing.\n\n"
            "- Customizable bottom menu",
        ),
    ],
}

SECAO_CHANGELOG = """
## INKVERSE pacote 238

Numero da versao na sequencia do Jefferson: ele
corrigiu em 2026-12-31 que era pra comecar 0.6.4 em
vez de 6.1.4 (esquema 0.6.x -> 0.7.0 ... 0.9.9 ->
1.0.0). Estado conferido: ultima release v6.1.4,
codigo em 6.1.5 com versionCode 89 (bump do Montar
que falhou na compilacao, corrigido no pacote 237).
O pacote renomeia o codigo pra 0.6.5 subindo o
versionCode pra 90: o Android instala por cima pelo
versionCode, nao pelo nome, entao o nome menor
instala normal sobre a 6.1.4 e o codigo interno
continua sempre subindo. O escolher-versao.py mapeia
as releases antigas (1.2 ate 6.1.4) pra posicao
equivalente na sequencia nova (6.1.4 -> 0.6.4) antes
de escolher, com a virada 0.6.9 -> 0.7.0 e 0.9.9 ->
1.0.0; campo versao vazio automatico e preenchido
mandando, como antes. Workflow do Montar sem mudanca
(a trava de versao menor que a do codigo passa com o
codigo ja renomeado). NOVIDADES anotado pt+en. Sem
migracao, sem apagar dado, conta por ultimo.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 237" not in texto_changelog:
        print(
            "Pacote 238 aguardando: o pacote 237 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 237."
        )
        return 1

    arquivos = {}
    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if antigo not in texto and novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 238 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 238" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 238 aplicado: versao 0.6.5 na sequencia "
        "do Jefferson, versionCode 90; conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
