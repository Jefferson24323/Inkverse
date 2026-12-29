#!/usr/bin/env python3
# INKVERSE - auditoria 68b: correcao dos erros de
# compilacao do Montar depois do pacote 67
# (log do Jefferson 2026-12-29 12:03,
# :app:compileReleaseKotlin FAILED, 2 erros):
# ChromecastPlayer.kt:474 Assignment type mismatch:
# actual type is 'MediaRouteSelector?', but
# 'MediaRouteSelector' was expected; e 475
# Unresolved reference 'setColorFilter'.
# Causa: no pacote 67 (Chromecast), o botao padrao
# do Cast foi montado contra uma API que nao e a
# das versoes declaradas no projeto
# (play-services-cast-framework 22.2.0 e
# androidx.mediarouter 1.7.0). Nessas versoes, o
# seletor do CastContext pode vir vazio
# (MediaRouteSelector?) e o MediaRouteButton e uma
# View comum, sem setColorFilter: a cor do icone
# vem do tema (mediaRouteButtonTint), nao de
# chamada no codigo. Conferido no AAR oficial do
# mediarouter 1.7.0: a classe estende View e nao
# tem esse metodo.
# Correcao: seletor vazio devolve null (o player
# nem mostra o botao, sem rotulo morto), o seletor
# so entra no botao quando existe, a chamada
# setColorFilter sai e o import que so ela usava
# sai junto. De quebra, disponivel() passa a exigir
# o seletor, pra nao mostrar "TV" sem botao atras.
# O pacote 67 de origem tambem foi corrigido
# localmente com a mesma edicao.
# Varredura: ChromecastPlayer.kt inteiro e os
# arquivos tocados pelos pacotes 65 a 68
# (SettingsPlayerScreen, MiniaturaArrasto,
# PlayerActivity, PlayerPreferencias, Anime4k e o
# layout Netflix do 68 sobre copia de teste):
# nenhum !!, nenhum cast forcado novo, nenhum +
# no comeco de linha, imports dos simbolos novos
# conferidos um a um (inclusive os icones que o
# 68 remove: sem uso restante no arquivo). O
# proprio log do Montar confirma o resto: a
# compilacao release so parou nesses 2 erros, ou
# seja, todo o resto dos pacotes 65 a 67 passou
# pelo compilador. O que a varredura nao cobre:
# tipo inferido e nullable so o compilador do
# Actions confirma, e o 68 ainda nao compilou no
# GitHub (nao estava no main conferido).
# Idempotente e de estado parcialmente aplicado:
# cada edicao reconhece o resultado e converge.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
CHROMECAST = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "ChromecastPlayer.kt"
)

EDICOES = [
    (
        "import do CorAndroid sai (so o setColorFilter usava)",
        "import android.graphics.Color as CorAndroid\n",
        "",
    ),
    (
        "disponivel exige o seletor do Cast",
        "    fun disponivel(): Boolean = castContext != null\n",
        "    fun disponivel(): Boolean =\n"
        "        castContext?.mergedSelector != null\n",
    ),
    (
        "seletor anulavel protegido e sem setColorFilter",
        "    fun criarBotao(context: Context): MediaRouteButton? {\n"
        "        val contextoCast = castContext ?: return null\n"
        "        return runCatching {\n"
        "            MediaRouteButton(context).apply {\n"
        "                routeSelector = contextoCast.mergedSelector\n"
        "                setColorFilter(CorAndroid.WHITE)\n"
        "            }\n"
        "        }.getOrNull()\n"
        "    }\n",
        "    fun criarBotao(context: Context): MediaRouteButton? {\n"
        "        // O seletor pode vir vazio nas versoes do\n"
        "        // Cast declaradas no projeto; sem ele, o\n"
        "        // player nem mostra o botao. A cor do\n"
        "        // icone vem do tema da biblioteca\n"
        "        // (mediaRouteButtonTint): o botao do\n"
        "        // mediarouter 1.7.0 nao tem setColorFilter.\n"
        "        val seletor = castContext?.mergedSelector\n"
        "            ?: return null\n"
        "        return runCatching {\n"
        "            MediaRouteButton(context).apply {\n"
        "                routeSelector = seletor\n"
        "            }\n"
        "        }.getOrNull()\n"
        "    }\n",
    ),
]


def main() -> int:
    arquivo = RAIZ / CHROMECAST
    if not arquivo.exists():
        print("erro: " + CHROMECAST + " nao encontrado", file=sys.stderr)
        return 1
    texto = arquivo.read_text(encoding="utf-8")
    for rotulo, antes, depois in EDICOES:
        if depois and depois in texto and antes not in texto:
            print("ja aplicado: " + rotulo)
        elif not depois and antes not in texto:
            print("ja aplicado: " + rotulo)
        elif texto.count(antes) == 1:
            texto = texto.replace(antes, depois, 1)
            print("aplicado: " + rotulo)
        else:
            print("erro: ancora nao encontrada: " + rotulo, file=sys.stderr)
            return 1
    arquivo.write_text(texto, encoding="utf-8")
    print("Chromecast corrigido (pacote 68b).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
