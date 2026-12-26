# INKVERSE - Corrige o fundo da splash (quadrado preto visivel)
# O tema escuro tinha uma cor de splash propria em values-night
# (#090B12) que sobrescrevia o preto puro, deixando o quadrado da
# imagem visivel. Este pacote iguala as duas pra preto puro.
# Idempotente.

import pathlib
import sys

raiz = pathlib.Path(__file__).resolve().parent

for relativo in [
    "app/src/main/res/values/colors.xml",
    "app/src/main/res/values-night/colors.xml",
]:
    caminho = raiz / relativo
    if not caminho.exists():
        print(f"  nao existe, pulando: {relativo}")
        continue
    texto = caminho.read_text(encoding="utf-8")
    if '<color name="splash">#000000</color>' in texto:
        print(f"  ja preto puro: {relativo}")
        continue
    if '<color name="splash">#090B12</color>' not in texto:
        print(f"ERRO: cor da splash nao encontrada em {relativo}")
        sys.exit(1)
    caminho.write_text(
        texto.replace(
            '<color name="splash">#090B12</color>',
            '<color name="splash">#000000</color>',
            1,
        ),
        encoding="utf-8",
    )
    print(f"  fundo corrigido: {relativo}")

print("Pronto: rode o Montar INKVERSE pra gerar a versao corrigida.")
