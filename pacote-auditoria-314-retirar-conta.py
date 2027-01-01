# Pacote 314 - retirar a conta e a
# sincronizacao do app. Ele decidiu em
# 2027-01-01 19:27, depois de saber do custo
# do plano: "Deixa pode tirar o sincroniza
# conta do app e cria conta". Sai tudo da tela
# Conta INKVERSE: criar conta, entrar,
# Sincronizacao, URL do projeto e chave
# publica. O app continua inteiro sem conta,
# como ja era: leitura, biblioteca e player
# nao dependem dela. A retirada e so do app:
# nada e apagado do aparelho dele nem do
# painel do Supabase - as tabelas e a conta
# dele no painel continuam la, sem uso.
# Comunidade e Inkverse AI ficam sem a base
# da conta ate ele decidir de novo.
import pathlib
import re
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 313" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 313 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def remover(caminho, trecho):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if trecho not in texto:
        return
    if texto.count(trecho) != 1:
        print(f"Ancora nao unica em {caminho}: {trecho[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(trecho, ""), encoding="utf-8")


def apagar(caminho):
    p = raiz / caminho
    if p.exists():
        p.unlink()


MAIN = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsMainScreen.kt"
)
BUSCA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsSearchScreen.kt"
)
NAV = "app/src/main/java/mihon/core/navigation/AppNavGraph.kt"
DI = "app/src/main/java/mihon/app/di/AppGraph.kt"

# 1) Entrada do menu de Configuracoes e o
#    icone, que so ela usava neste arquivo.
remover(
    MAIN,
    """        Item(
            titleRes = MR.strings.ink_conta_titulo,
            subtitleRes = MR.strings.ink_conta_resumo,
            icon = MaterialSymbols.Rounded.Person,
            screen = SettingsContaScreen,
        ),
""",
)
remover(MAIN, "import mihon.icons.materialsymbols.rounded.Person\n")

# 2) Busca de configuracoes.
remover(BUSCA, "    SettingsContaScreen,\n")

# 3) Navegacao: import e entrada da tela.
remover(
    NAV,
    "import eu.kanade.presentation.more.settings.screen.SettingsContaScreen\n",
)
remover(
    NAV,
    """    entry<SettingsContaScreen> {
        SettingsContaScreen.Content()
    }
""",
)

# 4) Injecao de dependencia das preferencias
#    da conta.
remover(DI, "import eu.kanade.domain.account.ContaPreferences\n")
remover(DI, "    val contaPreferences: ContaPreferences\n")

# 5) Arquivos da conta: tela e dominio
#    (fundacao do 220, login do 261, tabelas
#    do 308, preferencias do 312 e conta
#    pronta do 313). Nada mais no app usa
#    estes arquivos.
apagar(
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsContaScreen.kt"
)
for nome in (
    "ContaInkverse.kt",
    "ContaPreferences.kt",
    "ContaSincronizacao.kt",
    "ContaSupabaseAuth.kt",
):
    apagar(f"app/src/main/java/eu/kanade/domain/account/{nome}")

# 6) Textos da conta nos tres idiomas. Ficam
#    o rotulo "Conta" da barra inferior
#    (ink_conta, nome da aba Mais nos layouts)
#    e os contadores, que nao sao da conta.
for idioma in ("base", "pt-rBR", "pt"):
    caminho = (
        raiz
        / "i18n/src/commonMain/moko-resources"
        / idioma
        / "strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    novo = re.sub(
        r'.*<string name="ink_conta_[^"]*">.*\n',
        "",
        texto,
    )
    if novo != texto:
        caminho.write_text(novo, encoding="utf-8")

# 7) Registro da decisao.
doc = raiz / "docs/architecture/INKVERSE-CONTA-RETIRADA-314.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Conta retirada do app (pacote 314)\n"
        "\n"
        "Ele decidiu em 2027-01-01 19:27, depois de\n"
        "saber do custo do plano: tirar a conta e a\n"
        "sincronizacao do app. Saiu a tela Conta\n"
        "INKVERSE inteira (criar conta, entrar,\n"
        "Sincronizacao, URL do projeto e chave\n"
        "publica), a entrada no menu e na busca de\n"
        "Configuracoes, a navegacao, a injecao das\n"
        "preferencias da conta, os arquivos de\n"
        "dominio da conta e os textos ink_conta_*\n"
        "nos tres idiomas. Ficou o rotulo Conta da\n"
        "barra inferior, que e nome da aba Mais nos\n"
        "layouts, nao a conta.\n"
        "\n"
        "O app continua inteiro sem conta, como ja\n"
        "era: leitura, biblioteca e player nao\n"
        "dependem dela. A retirada e so do app:\n"
        "nada foi apagado do aparelho dele nem do\n"
        "painel do Supabase - as tabelas e a conta\n"
        "dele no painel continuam la, sem uso.\n"
        "Comunidade (Etapa 4) e Inkverse AI\n"
        "(Etapa 3) ficam sem a base da conta ate\n"
        "ele decidir de novo; nao cobrar.\n",
        encoding="utf-8",
    )

# 8) Novidades: saem os anuncios da conta que
#    ainda nao tinham saido em release e entra
#    o aviso da retirada, em portugues e
#    ingles.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
for comeco in (
    "- A conta INKVERSE agora vem pronta",
    "- A Sincronização da conta agora leva",
    "- The INKVERSE account now comes ready",
    "- Account Synchronization now also carries",
):
    texto = re.sub(
        r"^" + re.escape(comeco) + r".*\n\n?",
        "",
        texto,
        flags=re.MULTILINE,
    )
guarda = "A conta e a sincronização saíram do app"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": a tela Conta INKVERSE, o "
        "criar conta e o entrar não estão mais nas "
        "configurações. Leitura, biblioteca e player "
        "continuam iguais, sem precisar de conta.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The account and synchronization left the "
        "app: the INKVERSE Account screen, creating "
        "an account and signing in are no longer in "
        "settings. Reading, library and player stay "
        "the same, with no account needed.\n",
        1,
    )
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 314" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 314\n"
        "- Conta e sincronizacao retiradas do app:\n"
        "  ele decidiu em 2027-01-01 19:27, depois\n"
        "  de saber do custo do plano. Sai a tela\n"
        "  Conta INKVERSE inteira (criar conta,\n"
        "  entrar, Sincronizacao, URL do projeto e\n"
        "  chave publica), a entrada no menu e na\n"
        "  busca de Configuracoes, a navegacao, a\n"
        "  injecao das preferencias da conta, os\n"
        "  arquivos de dominio da conta e os\n"
        "  textos ink_conta_* nos tres idiomas.\n"
        "  Fica o rotulo Conta da barra inferior,\n"
        "  nome da aba Mais nos layouts. O app\n"
        "  continua inteiro sem conta. Nada foi\n"
        "  apagado do aparelho nem do painel do\n"
        "  Supabase: tabelas e conta dele continuam\n"
        "  la, sem uso. Comunidade e Inkverse AI\n"
        "  ficam sem a base da conta ate ele\n"
        "  decidir de novo; nao cobrar.\n",
        encoding="utf-8",
    )

print("Pacote 314 aplicado.")
