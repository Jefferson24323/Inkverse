# Pacote 328 - correcao do Montar vermelho
# de 2027-01-01 22:35 (log dele).
#
# Erro de codigo, nao rede: o Montar parou
# em :app:compileReleaseKotlin com 2 erros,
# os dois em AnimeHistorico.kt, linhas 167
# e 192: "Conflicting declarations: local
# val context". Na funcao
# HistoricoEAtualizacoesMangas o context era
# declarado duas vezes: uma no comeco da
# funcao e outra que o pacote 321 trouxe
# junto do selo de novos do chip
# Atualizacoes. O compilador nao aceita
# duas variaveis com o mesmo nome na mesma
# funcao e a versao nao saiu.
#
# Correcao: sai a segunda declaracao e o
# selo continua usando o context que ja
# existia. Nada muda na tela, nenhuma
# funcao sai. Varredura da leva: os outros
# modulos compilaram e o unico erro do
# modulo do app foi esse; lint e R8 ainda
# nao rodaram atras dele.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 327" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 327 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


HISTORICO = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeHistorico.kt"

# 1) Sai a segunda declaracao do context;
#    o selo usa o que ja existia na funcao.
editar(
    HISTORICO,
    "    // INKVERSE pacote 321: chip Atualizacoes do\n"
    "    // manga com o mesmo selo de novos que o lado\n"
    "    // de animes ja tinha, respeitando o\n"
    "    // interruptor de mostrar a contagem.\n"
    "    val context = LocalContext.current\n"
    "    val mostrarSelo by context.appGraph.libraryPreferences\n",
    "    // INKVERSE pacote 321: chip Atualizacoes do\n"
    "    // manga com o mesmo selo de novos que o lado\n"
    "    // de animes ja tinha, respeitando o\n"
    "    // interruptor de mostrar a contagem.\n"
    "    // Pacote 328: sem declarar o context de novo,\n"
    "    // ele ja existe no comeco desta funcao.\n"
    "    val mostrarSelo by context.appGraph.libraryPreferences\n",
)

# 2) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-CORRECAO-MONTAR-328.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Correcao do Montar (328)\n"
        "\n"
        "Log do Montar vermelho de 2027-01-01\n"
        "22:35: erro de codigo, nao rede.\n"
        ":app:compileReleaseKotlin parou com 2\n"
        "erros em AnimeHistorico.kt, linhas 167\n"
        "e 192: declaracoes conflitantes de\n"
        "context na funcao\n"
        "HistoricoEAtualizacoesMangas. O pacote\n"
        "321 trouxe uma segunda declaracao junto\n"
        "do selo de novos e a funcao ja tinha\n"
        "uma no comeco.\n"
        "\n"
        "Correcao: sai a segunda declaracao e o\n"
        "selo continua usando o context que ja\n"
        "existia. Nada muda na tela. Os outros\n"
        "modulos compilaram; lint e R8 ainda nao\n"
        "rodaram atras deste erro, entao o\n"
        "proximo Montar e quem confirma o resto.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 328" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 328\n"
        "- Correcao do Montar vermelho de\n"
        "  2027-01-01: erro de codigo em\n"
        "  AnimeHistorico.kt, context declarado\n"
        "  duas vezes na mesma funcao (linhas\n"
        "  167 e 192), a segunda vinda do pacote\n"
        "  321 junto do selo de novos. Sai a\n"
        "  segunda declaracao e o selo usa o\n"
        "  context que ja existia. Nada muda na\n"
        "  tela e nenhuma funcao sai. Lint e R8\n"
        "  ainda nao rodaram atras do erro.\n",
        encoding="utf-8",
    )

print("Pacote 328 aplicado.")
