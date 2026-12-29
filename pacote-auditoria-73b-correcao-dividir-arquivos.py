# Pacote 73b - correcao do pacote 73 (dividir arquivos grandes).
# O Aplicar pacote #116 falhou no spotlessApply com dois erros que o
# formatador nao corrige sozinho:
# 1. PlayerEntrada.kt terminava com um "@OptIn(...)" solto: a ancora
#    do corte pegou so o "@Composable" acima do PlayerInkverse e
#    deixou a anotacao de cima no arquivo anterior (arquivo invalido).
# 2. AnimeBrowseTab.kt ficou com o KDoc de apresentacao do arquivo
#    seguido do KDoc da classe, e o primeiro virou KDoc solto.
# Este pacote roda DEPOIS do 73, na mesma execucao, sem apagar o 73
# da raiz: devolve o @OptIn pra cima do PlayerInkverse (com o import
# no PlayerActivity), tira a anotacao solta e o import sem uso do
# PlayerEntrada e transforma o KDoc de apresentacao em comentario
# comum. Idempotente: rodar de novo nao duplica nem quebra.

import os
import sys

RAIZ = os.getcwd()
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
ENTRADA = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerEntrada.kt"
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
ANOTACAO = "@OptIn(ExperimentalMaterial3Api::class)"
IMPORT = "import androidx.compose.material3.ExperimentalMaterial3Api"


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()


def gravar(caminho, conteudo):
    with open(os.path.join(RAIZ, caminho), "w", encoding="utf-8") as f:
        f.write(conteudo)


def trocar(caminho, texto, velho, novo, rotulo):
    if velho not in texto:
        sys.exit("ancora nao encontrada em " + caminho + ": " + rotulo)
    if texto.count(velho) != 1:
        sys.exit("ancora nao unica em " + caminho + ": " + rotulo)
    return texto.replace(velho, novo, 1)


# 1. PlayerEntrada: tirar a anotacao solta do fim e o import sem uso.
entrada = ler(ENTRADA)
if entrada.rstrip("\n").endswith(ANOTACAO):
    entrada = entrada.rstrip("\n")[: -len(ANOTACAO)].rstrip("\n") + "\n"
    if IMPORT + "\n" in entrada and entrada.count("ExperimentalMaterial3Api") == 1:
        entrada = entrada.replace(IMPORT + "\n", "", 1)
    gravar(ENTRADA, entrada)
    print("corrigido:", ENTRADA, "- anotacao solta removida")
else:
    print("ja aplicado:", ENTRADA, "- sem anotacao solta")

# 2. PlayerActivity: @OptIn de volta acima do PlayerInkverse, com
#    o import na ordem alfabetica dos outros imports material3.
player = ler(PLAYER)
if ANOTACAO + "\n@Composable\ninternal fun PlayerInkverse(" in player:
    print("ja aplicado:", PLAYER, "- @OptIn no lugar")
else:
    player = trocar(
        PLAYER,
        player,
        "@Composable\ninternal fun PlayerInkverse(",
        ANOTACAO + "\n@Composable\ninternal fun PlayerInkverse(",
        "@Composable do PlayerInkverse",
    )
    if IMPORT not in player:
        ancora_import = "import androidx.compose.material3.CircularProgressIndicator\n"
        player = trocar(
            PLAYER,
            player,
            ancora_import,
            ancora_import + IMPORT + "\n",
            "import CircularProgressIndicator",
        )
    gravar(PLAYER, player)
    print("corrigido:", PLAYER, "- @OptIn de volta no PlayerInkverse")

# 3. AnimeBrowseTab: KDoc de apresentacao vira comentario comum,
#    pra nao ficar solto antes do KDoc da classe.
anime = ler(ANIME)
cabeca_kdoc = "/**\n * INKVERSE - Fontes de anime"
cabeca_comentario = "/*\n * INKVERSE - Fontes de anime"
if cabeca_kdoc in anime:
    anime = trocar(ANIME, anime, cabeca_kdoc, cabeca_comentario, "KDoc de apresentacao")
    gravar(ANIME, anime)
    print("corrigido:", ANIME, "- KDoc de apresentacao virou comentario")
elif cabeca_comentario in anime:
    print("ja aplicado:", ANIME, "- apresentacao ja e comentario")
else:
    sys.exit("ancora nao encontrada em " + ANIME + ": apresentacao do arquivo")

print("Pacote 73b aplicado: correcao da divisao dos arquivos grandes.")
