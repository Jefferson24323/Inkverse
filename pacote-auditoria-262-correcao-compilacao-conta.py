#!/usr/bin/env python3
# INKVERSE pacote 262: correcao da compilacao do Montar
# de 2027-01-01 (03:56 de Recife). O pacote 261 usava
# EstadoConta.CONECTADA na tela e no repositorio, mas a
# entrada nao entrou no enum: a guarda da edicao era o
# texto "CONECTADA", que ja existia dentro de
# "DESCONECTADA", entao a edicao foi pulada como se ja
# estivesse aplicada. Resultado: 3 erros
# "Unresolved reference 'CONECTADA'" em
# :app:compileReleaseKotlin. A correcao adiciona a
# entrada que falta, com guarda exata da linha do enum.
# Sem mudanca visivel nova: a novidade da conta ja foi
# anotada pelo pacote 261.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

# Gate: so aplica sobre o main com o pacote 261 dentro.
if not (RAIZ / "docs/architecture/INKVERSE-CONTA-LOGIN-261.md").exists():
    print("ERRO: pacote 261 nao aplicado; abortando sem escrever.")
    sys.exit(1)

ALVO = "app/src/main/java/eu/kanade/domain/account/ContaInkverse.kt"
caminho = RAIZ / ALVO
texto = caminho.read_text(encoding="utf-8")

ANTIGO = """enum class EstadoConta {
    NAO_CONFIGURADA,
    DESCONECTADA,
}"""
NOVO = """enum class EstadoConta {
    NAO_CONFIGURADA,
    DESCONECTADA,
    CONECTADA,
}"""

if NOVO in texto:
    print("enum EstadoConta ja tem CONECTADA; nada a fazer.")
elif ANTIGO in texto:
    if texto.count(ANTIGO) != 1:
        print("ERRO: ancora do enum nao e unica; abortando.")
        sys.exit(1)
    caminho.write_text(texto.replace(ANTIGO, NOVO), encoding="utf-8")
    print("CONECTADA adicionada ao enum EstadoConta.")
else:
    print("ERRO: ancora do enum nao encontrada; abortando.")
    sys.exit(1)

# Documento da correcao.
DOC = """# INKVERSE — correcao da compilacao da conta (pacote 262)

O Montar de 2027-01-01 parou em
`:app:compileReleaseKotlin` com 3 erros
`Unresolved reference 'CONECTADA'`
(`ContaInkverse.kt` e `SettingsContaScreen.kt`).

Causa: no pacote 261, a guarda da edicao que
adicionava a entrada `CONECTADA` ao enum
`EstadoConta` era o texto solto `CONECTADA` — que
ja existia dentro de `DESCONECTADA`. A edicao foi
pulada como se ja estivesse aplicada, mas os usos
novos entraram.

Correcao: a entrada `CONECTADA` entra no enum, com
guarda exata do bloco inteiro. Varredura: os unicos
usos de `EstadoConta` sao `ContaInkverse.kt` e
`SettingsContaScreen.kt`, e os dois `when` da tela
ja cobrem os tres estados. Licao: guarda de presenca
nunca pode ser substring de um identificador que ja
existe no arquivo.
"""
doc = RAIZ / "docs/architecture/INKVERSE-CORRECAO-COMPILACAO-262.md"
if not doc.exists():
    doc.write_text(DOC, encoding="utf-8")
    print("doc da correcao gravado.")
else:
    print("doc da correcao ja existe.")

print("Pacote 262 aplicado.")
