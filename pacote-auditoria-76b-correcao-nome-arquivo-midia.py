# Pacote 76b - correcao do pacote 76 (controles de midia).
# O Aplicar pacote #120 falhou no spotlessKotlinApply com 1 lint
# error que o formatador nao corrige sozinho:
# PlayerMidia.kt:L1 ktlint(standard:filename) - o arquivo contem
# uma classe so (ControlesMidiaPlayer) e deve se chamar igual a
# ela: ControlesMidiaPlayer.kt.
# Este pacote roda DEPOIS do 76, na mesma execucao, sem apagar o
# 76 da raiz: renomeia o arquivo criado pelo 76. A classe, o
# pacote e quem usa (PlayerActivity, mesmo pacote) nao mudam,
# entao nenhum import precisa mexer. Idempotente e de estado
# parcialmente aplicado: rodar de novo nao duplica nem quebra.

import os
import sys

RAIZ = os.getcwd()
PASTA = "app/src/main/java/eu/kanade/tachiyomi/ui/player"
VELHO = PASTA + "/PlayerMidia.kt"
NOVO = PASTA + "/ControlesMidiaPlayer.kt"
CLASSE = "class ControlesMidiaPlayer"


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()


def conferir_classe(caminho):
    texto = ler(caminho)
    if texto.count(CLASSE) != 1:
        sys.exit("classe nao encontrada ou repetida em " + caminho)


tem_velho = os.path.exists(os.path.join(RAIZ, VELHO))
tem_novo = os.path.exists(os.path.join(RAIZ, NOVO))

if tem_velho and tem_novo:
    conferir_classe(VELHO)
    conferir_classe(NOVO)
    if ler(VELHO) == ler(NOVO):
        os.remove(os.path.join(RAIZ, VELHO))
        print("corrigido:", VELHO, "removido, ja existia igual em", NOVO)
    else:
        sys.exit("os dois arquivos existem e sao diferentes: " + VELHO + " e " + NOVO)
elif tem_velho:
    conferir_classe(VELHO)
    os.rename(os.path.join(RAIZ, VELHO), os.path.join(RAIZ, NOVO))
    print("corrigido:", VELHO, "renomeado pra", NOVO)
elif tem_novo:
    conferir_classe(NOVO)
    print("ja aplicado:", NOVO, "ja esta com o nome da classe")
else:
    sys.exit("nenhum dos dois arquivos existe, o 76 rodou antes? " + VELHO)

print("Pacote 76b aplicado: arquivo dos controles de midia com o nome da classe.")
