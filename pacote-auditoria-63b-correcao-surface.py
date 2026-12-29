#!/usr/bin/env python3
# INKVERSE - auditoria 63b: correcao do erro de
# compilacao depois do pacote 63 (log do Jefferson
# 2026-12-29 08:47, Build & Test
# :app:compileDebugKotlin FAILED):
# AnimeBrowseTab.kt:1478:29 Unresolved reference
# 'Surface', e em cascata 1483/1485/1488 @Composable
# invocations can only happen from the context of a
# @Composable function.
# Causa: o selo roxo com a contagem da aba Migrar
# (pacote 62) usa Surface no AnimeBrowseTab.kt, mas
# o import androidx.compose.material3.Surface nao
# entrou junto. Sem reconhecer o Surface, o
# compilador tambem nao reconhece o conteudo dele
# como composable - dai os erros em cascata, que
# somem com o import. A compilacao que pegou foi a
# de depois do pacote 63 (o selo na biblioteca),
# que nao mexe nesse arquivo.
# Varredura dos arquivos tocados pelos pacotes 62 e
# 63 (AnimeBrowseTab, AnimeDetailsScreen, BrowseTab,
# AnimeBanco, AnimeBuscaGlobal, AnimeFeed,
# AnimeSeloBiblioteca, AnimeSourceScreen e anime.sq):
# era o unico simbolo novo sem import; o log tambem
# so tinha esse erro e a cascata dele.
# Nome ordena depois do 63: pode subir junto com
# ele, sem apagar o que estiver na raiz.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/browse/anime/AnimeBrowseTab.kt"
)

ANTES = "import androidx.compose.material3.OutlinedTextField\n"
DEPOIS = (
    "import androidx.compose.material3.OutlinedTextField\n"
    "import androidx.compose.material3.Surface\n"
)
MARCA = "import androidx.compose.material3.Surface\n"


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: AnimeBrowseTab.kt nao encontrado", file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")

    if MARCA in texto:
        print("ja aplicado: import do Surface da aba Migrar")
    elif ANTES in texto:
        texto = texto.replace(ANTES, DEPOIS, 1)
        ARQUIVO.write_text(texto, encoding="utf-8")
        print("aplicado: import do Surface da aba Migrar")
    else:
        print(
            "erro: import do OutlinedTextField nao encontrado",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
