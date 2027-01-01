#!/usr/bin/env python3
# INKVERSE pacote 290: registro da conferencia
# do Hikari que o Jefferson mandou em
# 2027-01-01 (github.com/codegeasse1/hikari),
# perguntando se combina com o app.
# Combina em parte: a ideia central, um app so
# com varios ecossistemas de fonte cadastrada,
# e a mesma direcao do INKVERSE, mas plugins
# Stremio/Nuvio/CloudStream ja estao na fila
# do Zangetsu (278) e plugins genericos nas
# filas do 277/278, entao montar agora
# duplicaria. O player dele e Media3, que aqui
# deu tela preta/so audio; o MPV fica. Os
# repositorios oficiais dele com fontes
# prontas nao entram: nada embutido, cadastro
# e do usuario. Licenca GPLv3 no LICENSE:
# codigo dele nao entra, so comportamento com
# codigo proprio.
# Sem codigo novo. Este registro existe porque
# o pacote 291 exige a secao do 290 no
# CHANGELOG e abortaria sem escrever, igual o
# 284 abortou por falta da secao do 283 na
# rodada de 2027-01-01 13:50. Sobe depois do
# verde do 289 e antes do 291. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE - Hikari conferido, combina em
# parte (pacote 290)

Link que o Jefferson mandou em 2027-01-01:
github.com/codegeasse1/hikari, com a pergunta
se combina com o app. Nada subiu inteiro e
nenhum codigo foi copiado.

## O que ele e, e a licenca

- App universal de streaming em Kotlin e
  Compose: addons do Stremio, plugins
  CloudStream (.cs3), providers Vega,
  scrapers por regras JSON que a pessoa cola,
  IPTV, manga, downloads e continuar
  assistindo, sem conteudo embutido. As fontes
  vem de repositorios que a pessoa cadastra,
  igual ao INKVERSE.
- Licenca GPLv3 no arquivo LICENSE: codigo
  dele nao entra no INKVERSE, so
  comportamento com codigo proprio, igual
  Animiru, Project Nox, Yugen, Zangetsu e
  Anikku.

## Por que combina em parte

- Um app so com varios ecossistemas de fonte
  cadastrada e a mesma direcao do INKVERSE
  (Play + extensoes). Mas plugins
  Stremio/Nuvio/CloudStream ja estao na fila
  do Zangetsu (278) e plugins genericos nas
  filas do 277/278: montar agora duplicaria.
- Ja existe aqui: fontes e lojas cadastradas,
  buscas, biblioteca, historico, downloads,
  continuar assistindo, diagnostico e testar
  fontes, torrent e atualizacao propria.
- Nao combina: o player dele e Media3, que
  aqui deu tela preta/so audio, o MPV fica;
  os repositorios oficiais dele com fontes
  prontas nao entram (nada embutido, cadastro
  e do usuario); marca e tema dele tambem nao.

## Fila registrada

1. Fonte por regras JSON coladas pelo
   usuario, como compatibilidade generica.
2. IPTV por lista cadastrada na aba Play.
3. Compartilhar logs e diagnostico num toque
   pra relatar erro sem print.

Sem codigo novo e sem NOVIDADES: nada muda
pra quem instala. Este pacote so registra a
conferencia e a secao do 290 no CHANGELOG,
que o gate do pacote 291 exige.
"""

CHANGELOG = """
## INKVERSE pacote 290
- Registro da conferencia do Hikari
  (github.com/codegeasse1/hikari) mandado em
  2027-01-01: combina em parte, um app so com
  varios ecossistemas de fonte cadastrada,
  mas plugins Stremio/Nuvio/CloudStream ja
  estao na fila do Zangetsu (278). Licenca
  GPLv3, so comportamento com codigo proprio;
  o player Media3 dele nao entra, o MPV fica.
  Sem codigo novo; fila registrada no doc.
  Este registro destrava o gate do pacote
  291, igual o 283 destravou o 284.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 289" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 289 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


gravar("docs/architecture/INKVERSE-HIKARI-290.md", DOC)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 290" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

print("Pacote 290 aplicado.")
