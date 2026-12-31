# Pacote 253 - correcao da fila 251/252 (logs de
# 2026-12-31 20:50 e 21:01 UTC, Aplicar pacote).
# O nome do arquivo ordena ANTES do 251 de proposito:
# o script do 251 sai com exit 1 e o workflow para o
# laco na hora (bash -e), entao uma correcao com nome
# depois dele nunca rodaria. "250z" roda depois do 250
# (ja aplicado e fora da raiz) e antes do 251/252,
# sem apagar nenhum dos dois.
#
# Causa: o 251 foi montado com o 250 ainda na raiz e
# ancorou as notas dele no primeiro item do
# NOVIDADES.md de entao ("- Extensao de anime
# instalada", item do 249). O 250 aplicou antes
# (20:49 UTC) e pos o item dele no topo, entao a
# ancora do 251 sumiu:
#   Ancora nao unica ou ausente em NOVIDADES.md:
#   '## Portugues\n\n- Extensao de anime instalada'
# O mesmo vale pro item em ingles. O 252 nem rodou,
# porque o laco para no 251.
#
# Correcao: mover o item do 250 pra depois do item do
# 249 nos dois idiomas, restaurando a ancora do 251.
# Nada se perde: os dois itens continuam no arquivo,
# e o 251/252 poem os itens deles no topo em seguida.
# Sem codigo do app, sem NOVIDADES novo (correcao
# interna; as notas do 250/251/252 ja estao ou entram
# pelos pacotes deles).
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
texto_changelog = (
    changelog.read_text(encoding="utf-8") if changelog.exists() else ""
)
if "## INKVERSE pacote 250" not in texto_changelog:
    print("Pacote 250 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


novo_arquivo(
    "docs/architecture/INKVERSE-CORRECAO-253.md",
    """# INKVERSE pacote 253 - correcao da fila 251/252

Logs do Aplicar pacote de 2026-12-31 20:50 e
21:01 UTC: os dois param no mesmo ponto, rodando o
pacote 251:

    Ancora nao unica ou ausente em NOVIDADES.md:
    '## Portugues\\n\\n- Extensao de anime instalada'

Nao e rede (sem 429), nao e lint e nao e push
recusado: e ancora de pacote. O 251 foi montado com
o 250 ainda na raiz e ancorou as notas dele no
primeiro item do NOVIDADES.md de entao (item do
249). O 250 aplicou antes e pos o item dele no topo,
entao a ancora sumiu nos dois idiomas. Como o
workflow roda os pacotes em ordem alfabetica com
bash -e, o exit 1 do 251 impede o 252 de rodar.

## Correcao

Este pacote roda antes do 251 (nome 250z) e move o
item do 250 pra depois do item do 249 no
NOVIDADES.md, nos dois idiomas, restaurando a
ancora que o 251 espera. Nenhum item se perde e
nenhum pacote e apagado: em seguida o 251 e o 252
rodam na ordem e poem os itens deles no topo.

Licao: ancora de NOVIDADES.md/CHANGELOG.md nao pode
depender de qual item esta no topo, porque pacote
pendente na raiz aplica antes e muda o topo. Usar
ancora no cabecalho do idioma ("## Portugues") ou
guarda pelo texto do proprio item, como o 252 fez.

## Validacao

Verde do Aplicar pacote rodando 250z -> 251 -> 252,
depois Montar + aparelho (torrent comecando mais
rapido e video vertical em pe). Nao compilado neste
ambiente.
""",
)

editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 250\n",
    """## INKVERSE pacote 253

Correcao da fila 251/252 (logs do Aplicar pacote de
2026-12-31 20:50 e 21:01 UTC). O 251 ancorou as
notas dele no primeiro item do NOVIDADES.md de
quando foi montado; o 250 aplicou antes, pos o item
dele no topo e a ancora sumiu nos dois idiomas,
entao o 251 saia com exit 1 e o 252 nem rodava.
Este pacote, com nome ordenando antes do 251, move
o item do 250 pra depois do item do 249 no
NOVIDADES.md e restaura a ancora, sem apagar item
nem pacote. Doc novo
`docs/architecture/INKVERSE-CORRECAO-253.md`. Sem
codigo do app e sem NOVIDADES novo.

## INKVERSE pacote 250
""",
)

# So reorganiza enquanto o 251 nao aplicou. Depois
# dele (ou rodando de novo com a fila ja aplicada),
# o topo ja e o item do torrent/vertical e nao ha
# nada pra mover.
if "## INKVERSE pacote 251" not in texto_changelog:
    item_250_pt = (
        "- Fonte escondida ficou fácil de achar: quando alguma "
        "extensão ou fonte está fora da lista por sua escolha "
        "(loja oculta, filtro de idioma, 18+ desligado ou fonte "
        "desativada), a tela avisa quantas são e o motivo, com "
        "botão Mostrar pra trazer de volta na hora. Vale pra "
        "mangás e animes."
    )
    item_250_en = (
        "- Hidden sources are now easy to find: when an extension "
        "or source is out of the list by your choice (hidden "
        "store, language filter, 18+ turned off or a disabled "
        "source), the screen says how many and why, with a Show "
        "button to bring them back right away. Works for manga "
        "and anime."
    )
    # Tira o item do 250 do topo, restaurando a ancora
    # que o 251 espera nos dois idiomas.
    editar(
        "NOVIDADES.md",
        "## Português\n\n" + item_250_pt + "\n\n- Extensão de anime instalada",
        "## Português\n\n- Extensão de anime instalada",
    )
    editar(
        "NOVIDADES.md",
        "## English\n\n" + item_250_en + "\n\n- An installed anime extension",
        "## English\n\n- An installed anime extension",
    )
    # Poe o item do 250 de volta, depois do item do 249.
    editar(
        "NOVIDADES.md",
        "leva pra tela de lojas.\n\n- O banner",
        "leva pra tela de lojas.\n\n" + item_250_pt + "\n\n- O banner",
    )
    editar(
        "NOVIDADES.md",
        "opens the stores screen.\n\n- The \"Trending\"",
        "opens the stores screen.\n\n" + item_250_en + "\n\n- The \"Trending\"",
    )

print("Pacote 253 aplicado: ancora do NOVIDADES restaurada pro 251.")
