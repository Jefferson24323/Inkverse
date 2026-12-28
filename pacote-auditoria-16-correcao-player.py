#!/usr/bin/env python3
# INKVERSE - auditoria 16: correcao de compilacao do player.
# O Montar INKVERSE falhou em :app:compileReleaseKotlin com
# PlayerActivity.kt:549 Unresolved reference 'trocarParaEpisodio'.
# Causa: trocarEpisodio e trocarParaEpisodio sao funcoes locais
# dentro do composable do player, e funcao local do Kotlin so
# pode ser chamada DEPOIS da declaracao. O pacote 11 deixou
# trocarEpisodio (que chama trocarParaEpisodio) declarada antes
# de trocarParaEpisodio, entao o compilador nao enxerga a chamada.
# Correcao: mover trocarEpisodio pra depois de
# trocarParaEpisodio, sem mudar nenhum comportamento.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()
ALVO = (
    RAIZ
    / "app/src/main/java/eu/kanade/tachiyomi/ui/player"
    / "PlayerActivity.kt"
)

WRAPPER = (
    "    fun trocarEpisodio(direcao: Int) {\n"
    "        val vizinho = if (direcao > 0) proximoEpisodio"
    " else episodioAnterior\n"
    "        if (vizinho != null) trocarParaEpisodio(vizinho)\n"
    "    }\n"
)

# Mesmo wrapper, tolerando a linha em branco depois dele.
WRAPPER_RE = re.compile(re.escape(WRAPPER) + r"\n?")

DEF_PARA = "    fun trocarParaEpisodio("
ANCORA = "    // Paisagem + tela cheia, igual aos outros apps de anime.\n"


def corrigir_player():
    texto = ALVO.read_text(encoding="utf-8")
    if DEF_PARA not in texto:
        print("AVISO: trocarParaEpisodio nao encontrada, nada a fazer")
        return
    if ANCORA not in texto:
        print("AVISO: ancora do fim da troca nao encontrada")
        return

    pos_para = texto.index(DEF_PARA)
    wrappers = list(WRAPPER_RE.finditer(texto))
    depois = [m for m in wrappers if m.start() > pos_para]
    if len(wrappers) == 1 and depois:
        print("ja aplicado: trocarEpisodio depois de trocarParaEpisodio")
        return

    # Remove todo wrapper declarado antes de trocarParaEpisodio
    # (o estado quebrado e tambem duplicado dos dois lados).
    novo = texto
    for m in reversed([m for m in wrappers if m.start() < pos_para]):
        novo = novo[: m.start()] + novo[m.end() :]

    # Estado parcial sem wrapper nenhum: reinsere no lugar certo,
    # logo depois de trocarParaEpisodio (antes do efeito de
    # paisagem/tela cheia que vem em seguida).
    if WRAPPER not in novo:
        novo = novo.replace(ANCORA, WRAPPER + "\n" + ANCORA, 1)

    if novo != texto:
        ALVO.write_text(novo, encoding="utf-8")
        print("aplicado: trocarEpisodio movida pra depois da definicao")
    else:
        print("ja aplicado: ordem das funcoes de troca")


def main():
    corrigir_player()
    print("pacote-auditoria-16 concluido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
