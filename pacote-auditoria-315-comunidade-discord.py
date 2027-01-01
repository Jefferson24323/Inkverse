# Pacote 315 - comunidade pelo Discord, sem
# conta no app. Ele escolheu em 2027-01-01
# 19:28: "Comunidade pelo Discord, sem conta
# no app", depois de tirar a conta e a
# sincronizacao (314) por causa do custo do
# plano. A comunidade vive no servidor Discord
# dele; o app so tem o caminho pra la, sem
# conta e sem custo pra ele.
#
# O convite permanente ainda nao foi enviado:
# o lugar do link fica marcado numa constante
# so (URL_COMUNIDADE_DISCORD, vazia) e, sem
# link, a entrada na tela Mais diz que a
# comunidade abre em breve, sem quebrar.
# Quando ele mandar o convite, um pacote de
# uma linha preenche a constante - e o mesmo
# link entra na descricao do Miyomi e no
# README, compromisso ja registrado.
#
# O Discord que ja existia no app e o do
# Mihon (URL_DISCORD, na tela de apoio e no
# aviso de doacao): nao e a comunidade dele e
# fica como esta. A tela Mais nao tinha
# entrada de comunidade; entra uma so, no fim
# da lista, sem poluir.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 314" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 314 ainda nao aplicado; abortando sem escrever.")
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


CONSTANTES = "core/common/src/main/kotlin/tachiyomi/core/common/Constants.kt"
MAIS = "app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt"

# 1) O lugar do convite, numa constante so.
#    Nasce vazia: nenhum link inventado.
editar(
    CONSTANTES,
    '    const val URL_DISCORD = "https://discord.gg/mihon"\n',
    '    const val URL_DISCORD = "https://discord.gg/mihon"\n'
    "\n"
    "    // INKVERSE pacote 315: convite permanente\n"
    "    // da comunidade no Discord dele. Vazia\n"
    "    // ate ele mandar o link; sem link, a\n"
    "    // entrada na tela Mais diz que abre em\n"
    "    // breve. Preencher so esta linha.\n"
    '    const val URL_COMUNIDADE_DISCORD = ""\n',
)

# 2) Entrada Comunidade no fim da tela Mais.
editar(
    MAIS,
    "import mihon.icons.materialsymbols.roundedfilled.PlayArrow\n",
    "import mihon.icons.materialsymbols.roundedfilled.PlayArrow\n"
    "import mihon.icons.simpleicons.Discord\n"
    "import mihon.icons.simpleicons.SimpleIcons\n",
)
editar(
    MAIS,
    "import android.content.Intent\n",
    "import android.content.Intent\n"
    "import android.widget.Toast\n",
)
AJUDA = """            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_help),
                    icon = MaterialSymbols.AutoMirroredRounded.Help,
                    onPreferenceClick = { uriHandler.openUri(Constants.URL_HELP) },
                )
            }
"""
editar(
    MAIS,
    AJUDA,
    AJUDA
    + """            item {
                val context = LocalContext.current
                val comunidadeEmBreve =
                    stringResource(MR.strings.ink_comunidade_em_breve)
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.ink_comunidade),
                    subtitle = if (Constants.URL_COMUNIDADE_DISCORD.isBlank()) {
                        comunidadeEmBreve
                    } else {
                        stringResource(MR.strings.ink_comunidade_resumo)
                    },
                    icon = SimpleIcons.Discord,
                    onPreferenceClick = {
                        if (Constants.URL_COMUNIDADE_DISCORD.isBlank()) {
                            Toast.makeText(
                                context,
                                comunidadeEmBreve,
                                Toast.LENGTH_SHORT,
                            ).show()
                        } else {
                            uriHandler.openUri(
                                Constants.URL_COMUNIDADE_DISCORD,
                            )
                        }
                    },
                )
            }
""",
)

# 3) Textos novos nos tres idiomas, junto dos
#    outros ink_*.
TEXTOS = {
    "base": (
        "Community",
        "Join the INKVERSE community on Discord",
        "The community opens soon on Discord",
    ),
    "pt-rBR": (
        "Comunidade",
        "Entre na comunidade do INKVERSE no Discord",
        "A comunidade abre em breve no Discord",
    ),
    "pt": (
        "Comunidade",
        "Entre na comunidade do INKVERSE no Discord",
        "A comunidade abre em breve no Discord",
    ),
}
for idioma, (titulo, resumo, em_breve) in TEXTOS.items():
    caminho = (
        raiz
        / "i18n/src/commonMain/moko-resources"
        / idioma
        / "strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    if 'name="ink_comunidade"' in texto:
        continue
    linhas = [
        linha
        for linha in texto.splitlines(keepends=True)
        if 'name="ink_minhas_listas"' in linha
    ]
    if len(linhas) != 1:
        print(f"Ancora nao unica em {caminho}")
        sys.exit(1)
    novas = (
        f'    <string name="ink_comunidade">{titulo}</string>\n'
        f'    <string name="ink_comunidade_resumo">{resumo}</string>\n'
        f'    <string name="ink_comunidade_em_breve">{em_breve}</string>\n'
    )
    caminho.write_text(
        texto.replace(linhas[0], linhas[0] + novas),
        encoding="utf-8",
    )

# 4) Registro da decisao.
doc = raiz / "docs/architecture/INKVERSE-COMUNIDADE-DISCORD-315.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Comunidade pelo Discord (pacote 315)\n"
        "\n"
        "Ele escolheu em 2027-01-01 19:28, depois\n"
        "de tirar a conta e a sincronizacao do app\n"
        "(314) por causa do custo do plano:\n"
        "comunidade pelo Discord, sem conta no\n"
        "app. A comunidade vive no servidor dele;\n"
        "o app so tem o caminho pra la, sem custo\n"
        "pra ele e com a moderacao do Discord.\n"
        "\n"
        "Entrou a entrada Comunidade no fim da\n"
        "tela Mais, com o icone do Discord. O\n"
        "convite permanente ainda nao foi enviado:\n"
        "o lugar do link e a constante\n"
        "URL_COMUNIDADE_DISCORD em Constants.kt,\n"
        "nascendo vazia. Sem link, a entrada diz\n"
        "que a comunidade abre em breve e tocar\n"
        "nela repete o aviso, sem quebrar. Quando\n"
        "ele mandar o convite, um pacote de uma\n"
        "linha preenche a constante, e o mesmo\n"
        "link entra na descricao do Miyomi e no\n"
        "README, compromisso ja registrado.\n"
        "\n"
        "O Discord que ja existia no app e o do\n"
        "Mihon (URL_DISCORD, tela de apoio e aviso\n"
        "de doacao): nao e a comunidade dele e\n"
        "ficou como estava. Inkverse AI (Etapa 3)\n"
        "segue sem a base da conta ate ele decidir\n"
        "de novo; nao cobrar.\n",
        encoding="utf-8",
    )

# 5) Novidades em portugues e ingles, guarda
#    em linha unica, sem ancorar no topo.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A comunidade do INKVERSE vai viver no Discord"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": a tela Mais ganhou a "
        "entrada Comunidade. Por enquanto ela avisa "
        "que abre em breve; quando o convite estiver "
        "pronto, tocar nela abre o servidor. Sem "
        "conta no app.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The INKVERSE community will live on "
        "Discord: the More screen gained a Community "
        "entry. For now it says it opens soon; when "
        "the invite is ready, tapping it opens the "
        "server. No account in the app.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 315" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 315\n"
        "- Comunidade pelo Discord, sem conta no\n"
        "  app: ele escolheu em 2027-01-01 19:28,\n"
        "  depois de tirar a conta (314). Entra a\n"
        "  entrada Comunidade no fim da tela Mais,\n"
        "  com o icone do Discord. O convite\n"
        "  permanente ainda nao foi enviado: o\n"
        "  lugar do link e a constante\n"
        "  URL_COMUNIDADE_DISCORD, nascendo vazia;\n"
        "  sem link, a entrada diz que abre em\n"
        "  breve, sem quebrar. Quando ele mandar,\n"
        "  um pacote de uma linha preenche, e o\n"
        "  mesmo link entra no Miyomi e no README.\n"
        "  O Discord do Mihon que ja existia ficou\n"
        "  como estava. Textos novos nos tres\n"
        "  idiomas.\n",
        encoding="utf-8",
    )

print("Pacote 315 aplicado.")
