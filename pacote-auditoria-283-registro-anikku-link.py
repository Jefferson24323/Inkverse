#!/usr/bin/env python3
# INKVERSE pacote 283: registro da conferencia
# do link do Anikku que o Jefferson mandou em
# 2027-01-01 (github.com/komikku-app/anikku).
# E o mesmo Anikku do zip anikku-master.zip
# conferido no pacote 281: o README do zip
# aponta pra esse repositorio e, arquivo por
# arquivo, sao 2.390 identicos e 1 icone
# diferente, nenhum arquivo so no zip.
# Licenca GPLv3 conferida no LICENSE: codigo
# dele nao entra, so comportamento com codigo
# proprio (corrige o registro Apache 2.0 de
# 2026-12-27, ja corrigido no 281).
# Sem codigo novo: o que vale aproveitar ja
# entrou no 281 e o resto esta na fila dele.
# Este registro existe porque o pacote 284
# exige a secao do 283 no CHANGELOG e abortou
# sem escrever na rodada de 2027-01-01 13:50
# (log logs_143820079643). Ordena antes do
# 284, que ja esta na raiz, e destrava a fila
# na mesma rodada. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE - Anikku do link conferido,
# mesmo do zip (pacote 283)

Link que o Jefferson mandou em 2027-01-01:
github.com/komikku-app/anikku. Nada subiu
inteiro e nenhum codigo foi copiado.

## O que a conferencia achou

- E o mesmo Anikku do zip anikku-master.zip
  conferido no pacote 281 (master atualizado
  em 2026-12-31, versao 0.2.2). O README do
  zip aponta pra esse repositorio; comparando
  arquivo por arquivo, 2.390 identicos, so 1
  icone diferente, nenhum arquivo so no zip.
  O link nao traz nada que o zip ja nao traga.
- Licenca GPLv3 no LICENSE do repositorio:
  codigo dele nao entra no INKVERSE, so
  comportamento com codigo proprio, igual
  Animiru, Project Nox, Yugen e Zangetsu.
- O que valia aproveitar ja entrou no 281
  (filtro de tracker na Biblioteca de
  animes). A fila do Anikku segue registrada
  no doc do 281: sugestoes da fonte nos
  detalhes, mesclar anime, categorias
  dinamicas e de fontes, tela do que vai
  atualizar e de erros com migrar dali, fixar
  anime no topo, toque longo por/tirar da
  biblioteca e pular faixa quebrada no
  download. Android TV (item 53) e sync por
  Google Drive (item 48) seguem adiados.

Sem codigo novo e sem NOVIDADES: nada muda
pra quem instala. Este pacote so registra a
conferencia e a secao do 283 no CHANGELOG,
que o gate do pacote 284 exige.
"""

CHANGELOG = """
## INKVERSE pacote 283
- Registro da conferencia do link do Anikku
  (github.com/komikku-app/anikku) mandado em
  2027-01-01: e o mesmo Anikku do zip
  conferido no pacote 281, sem nada novo.
  Licenca GPLv3, so comportamento com codigo
  proprio. Sem codigo novo; a fila do Anikku
  segue no doc do 281. Este registro destrava
  o gate do pacote 284, que abortou sem
  escrever por falta desta secao.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 282" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 282 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


gravar("docs/architecture/INKVERSE-ANIKKU-LINK-283.md", DOC)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 283" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

print("Pacote 283 aplicado.")
