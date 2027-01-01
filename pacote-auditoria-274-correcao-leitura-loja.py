#!/usr/bin/env python3
# INKVERSE pacote 274: correcao de compilacao
# do Montar de 2027-01-01 11:18 (log dele,
# logs_143769865689.zip): 9 erros, todos em
# AnimeBrowseTab.kt, "Unresolved reference
# 'LeituraLoja'" e tipos nao inferidos em volta.
# Causa: no pacote 271, a edicao que usa
# LeituraLoja entrou antes da edicao que cria a
# classe, e a guarda da criacao era so o nome
# "LeituraLoja" - que ja estava no arquivo pelo
# uso. A criacao foi pulada em silencio e o
# Aplicar pacote nao compila, entao so apareceu
# no Montar. Correcao: criar a classe que
# faltou, com guarda na declaracao inteira
# ("private data class LeituraLoja"), que nao
# colide com o uso. Nada mais muda; sem
# novidade visivel pra quem instala.
# Sobre o 273, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — correcao LeituraLoja (pacote 274)

Log do Montar INKVERSE de 2027-01-01 11:18
(versao automatica 0.7.3), enviado pelo
Jefferson: compilacao falhou com 9 erros,
todos em AnimeBrowseTab.kt — "Unresolved
reference 'LeituraLoja'" nas linhas 185 e 193
e tipos nao inferidos nas linhas em volta
(175-177, 199, 204, 208), todos consequencia
da mesma classe faltando. Erro de codigo, nao
de rede: sem 429 e sem push recusado, entao
nao e re-run.

## Causa conferida no codigo

No pacote 271 (lojas lidas em paralelo), a
edicao que usa LeituraLoja entrou no arquivo
antes da edicao que cria a classe, e a guarda
da criacao era so o nome "LeituraLoja". Como o
uso ja tinha posto o nome no arquivo, a guarda
achou que ja estava aplicado e pulou a
criacao em silencio. O Aplicar pacote nao
compila, entao o erro so apareceu no Montar,
junto com o 272 ja aplicado. Mesma familia da
licao do pacote 261/262: guarda nunca pode ser
nome que outra edicao do mesmo pacote ja
escreveu no arquivo.

## O que a correcao muda

- Cria a classe que faltou, exatamente como o
  271 desenhava: private data class
  LeituraLoja(repositorio, oculta, meta,
  extensoes, falha), antes do estado do
  catalogo, com guarda na declaracao inteira.
- Nada mais: comportamento igual ao desenhado
  no 271, sem texto novo de tela e sem
  novidade visivel pra quem instala.

## Varredura da leva

- Os outros arquivos do 271 e do 272 sao do
  mesmo modulo :app e o compilador listou so
  esses 9 erros, todos da mesma classe; nenhum
  outro erro escondido no log.
- O 273 (ainda nao aplicado quando o log foi
  gerado) foi conferido guarda a guarda pelo
  mesmo tipo de armadilha e simulado junto com
  este pacote no clone: definicoes e usos
  conferem depois da sequencia.
- O que a varredura nao prova: compilacao de
  verdade continua sendo o Montar no GitHub, e
  o comportamento no aparelho continua sendo a
  conferencia dele (Navegar carregando as
  lojas juntas, conta criando).
"""

CHANGELOG = """
## INKVERSE pacote 274
- Correcao de compilacao do Montar de
  2027-01-01: cria a classe LeituraLoja que o
  pacote 271 usava mas nao criou (a guarda da
  criacao colidiu com o uso e pulou em
  silencio). Sem mudanca de comportamento.
"""

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-CONTA-URL-REDE-273.md"
if not GATE.exists():
    print("Pacote 273 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


BROWSE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBrowseTab.kt"
)

# 1. A classe que faltou, com guarda na
# declaracao inteira (nunca so o nome, que o
# uso ja escreveu no arquivo).
trocar(
    BROWSE,
    """/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
""",
    """// INKVERSE pacote 271, correcao 274: resultado
// da leitura de uma loja do catalogo, pra ler
// todas em paralelo e juntar na ordem de
// cadastro. A criacao tinha sido pulada porque
// a guarda colidiu com o uso.
private data class LeituraLoja(
    val repositorio: RepositorioAnime,
    val oculta: Boolean,
    val meta: MetaRepositorio,
    val extensoes: List<ExtensaoAnime>,
    val falha: String?,
)

/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
""",
    "private data class LeituraLoja",
)

# 2. Doc e CHANGELOG com guarda, sem ancorar
# no topo mutavel (licao da correcao 253). Sem
# NOVIDADES: correcao de compilacao, nada
# visivel pra quem instala.
gravar(
    "docs/architecture/INKVERSE-CORRECAO-LEITURA-LOJA-274.md",
    DOC,
)
if "## INKVERSE pacote 274" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)

print("Pacote 274 aplicado.")
