# Pacote 365 - Biblioteca de animes vazia
# com a mesma informacao do manga (print
# dele de 2027-01-02 10:45: carinha,
# "A sua biblioteca esta vazia" e "Guia
# de introducao" na Biblioteca de mangas;
# "colocar essa mesma informacao na parte
# da biblioteca de anime").
#
# Como era: a Biblioteca de animes vazia
# mostrava so um texto simples, sem a
# carinha e sem o Guia de introducao. O
# manga usa a EmptyScreen compartilhada
# com information_empty_library e a acao
# getting_started_guide abrindo
# GETTING_STARTED_URL.
#
# Correcao: biblioteca de animes vazia
# usa a mesma EmptyScreen, os mesmos
# textos e o mesmo guia do manga. Com
# anime salvo e filtro sem resultado, o
# aviso de filtros continua como estava.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 364" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 364 ainda nao aplicado; abortando sem escrever.")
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


BIBLIOTECA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt"

# 1) Imports, um por vez, na ordem da casa.
editar(
    BIBLIOTECA,
    "import androidx.compose.ui.platform.LocalContext\n",
    "import androidx.compose.ui.platform.LocalContext\n"
    "import androidx.compose.ui.platform.LocalUriHandler\n",
)
editar(
    BIBLIOTECA,
    "import eu.kanade.presentation.theme.LocalAppLayout\n",
    "import eu.kanade.presentation.more.onboarding.GETTING_STARTED_URL\n"
    "import eu.kanade.presentation.theme.LocalAppLayout\n",
)
editar(
    BIBLIOTECA,
    "import mihon.icons.materialsymbols.MaterialSymbols\n",
    "import mihon.icons.materialsymbols.MaterialSymbols\n"
    "import mihon.icons.materialsymbols.automirroredrounded.Help\n",
)
editar(
    BIBLIOTECA,
    "import tachiyomi.presentation.core.i18n.stringResource\n",
    "import tachiyomi.presentation.core.i18n.stringResource\n"
    "import tachiyomi.presentation.core.screens.EmptyScreen\n"
    "import tachiyomi.presentation.core.screens.EmptyScreenAction\n",
)

# 2) Biblioteca vazia igual ao manga; o
#    aviso de filtros sem resultado fica.
editar(
    BIBLIOTECA,
    "        } else if (filtrados.isEmpty()) {\n"
    "            Box(\n"
    "                modifier = Modifier\n"
    "                    .fillMaxSize()\n"
    "                    .padding(24.dp),\n"
    "                contentAlignment = Alignment.Center,\n"
    "            ) {\n"
    "                Column(horizontalAlignment = Alignment.CenterHorizontally) {\n"
    "                    Text(\n"
    "                        text = if (animes.isEmpty()) {\n"
    "                            stringResource(MR.strings.ink_nenhum_anime_salvo_ainda_abra)\n"
    "                        } else if (config.soBaixados == 1 || somenteOffline) {\n"
    "                            stringResource(MR.strings.ink_nenhum_anime_com_episodio_baixado)\n"
    "                        } else {\n"
    "                            stringResource(MR.strings.ink_nenhum_anime_com_esses_filtros)\n"
    "                        },\n"
    "                        style = MaterialTheme.typography.bodyMedium,\n"
    "                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
    "                    )\n"
    "                    if (animes.isNotEmpty()) {\n"
    "                        Spacer(Modifier.height(16.dp))\n"
    "                        Button(onClick = { limparFiltros() }) {\n"
    "                            Text(stringResource(MR.strings.ink_limpar_filtros_e_busca))\n"
    "                        }\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "        } else if (config.modo == 2) {\n",
    "        } else if (animes.isEmpty()) {\n"
    "            // INKVERSE pacote 365: biblioteca de animes\n"
    "            // vazia mostra a mesma informacao do manga:\n"
    "            // carinha, texto de biblioteca vazia e Guia\n"
    "            // de introducao abrindo o mesmo lugar.\n"
    "            val handler = LocalUriHandler.current\n"
    "            EmptyScreen(\n"
    "                stringRes = MR.strings.information_empty_library,\n"
    "                actions = listOf(\n"
    "                    EmptyScreenAction(\n"
    "                        stringRes = MR.strings.getting_started_guide,\n"
    "                        icon = MaterialSymbols.AutoMirroredRounded.Help,\n"
    "                        onClick = { handler.openUri(GETTING_STARTED_URL) },\n"
    "                    ),\n"
    "                ),\n"
    "            )\n"
    "        } else if (filtrados.isEmpty()) {\n"
    "            Box(\n"
    "                modifier = Modifier\n"
    "                    .fillMaxSize()\n"
    "                    .padding(24.dp),\n"
    "                contentAlignment = Alignment.Center,\n"
    "            ) {\n"
    "                Column(horizontalAlignment = Alignment.CenterHorizontally) {\n"
    "                    Text(\n"
    "                        text = if (config.soBaixados == 1 || somenteOffline) {\n"
    "                            stringResource(MR.strings.ink_nenhum_anime_com_episodio_baixado)\n"
    "                        } else {\n"
    "                            stringResource(MR.strings.ink_nenhum_anime_com_esses_filtros)\n"
    "                        },\n"
    "                        style = MaterialTheme.typography.bodyMedium,\n"
    "                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
    "                    )\n"
    "                    Spacer(Modifier.height(16.dp))\n"
    "                    Button(onClick = { limparFiltros() }) {\n"
    "                        Text(stringResource(MR.strings.ink_limpar_filtros_e_busca))\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "        } else if (config.modo == 2) {\n",
)

# Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-BIBLIOTECA-ANIME-VAZIA-365.md"
doc.parent.mkdir(parents=True, exist_ok=True)
doc.write_text(
    "# Biblioteca de animes vazia igual ao manga (pacote 365)\n"
    "\n"
    "Print dele de 2027-01-02 10:45: Biblioteca de\n"
    "mangas vazia com carinha, \"A sua biblioteca\n"
    "esta vazia\" e \"Guia de introducao\". Pedido:\n"
    "colocar a mesma informacao na Biblioteca de\n"
    "animes.\n"
    "\n"
    "## Como era\n"
    "\n"
    "A Biblioteca de animes vazia mostrava so um\n"
    "texto simples (ink_nenhum_anime_salvo_ainda_abra),\n"
    "sem carinha e sem guia. O manga usa a\n"
    "EmptyScreen compartilhada com\n"
    "information_empty_library e a acao\n"
    "getting_started_guide abrindo GETTING_STARTED_URL.\n"
    "\n"
    "## Correcao\n"
    "\n"
    "- Biblioteca de animes vazia usa a mesma\n"
    "  EmptyScreen, os mesmos textos e o mesmo\n"
    "  guia do manga.\n"
    "- Com anime salvo e filtro ou busca sem\n"
    "  resultado, o aviso de filtros com Limpar\n"
    "  filtros e busca continua como estava.\n"
    "- Carregando, erro de leitura e categoria\n"
    "  protegida continuam na frente, como antes.\n",
    encoding="utf-8",
)

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A Biblioteca de animes vazia agora mostra a mesma informação do mangá"
if guarda not in texto:
    item = (
        "- " + guarda + ": a carinha, o texto de "
        "biblioteca vazia e o Guia de introdução, "
        "abrindo o mesmo lugar.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The empty anime Library now shows the same information as manga" not in texto:
    item = (
        "- The empty anime Library now shows the same "
        "information as manga: the face, the empty "
        "library text and the Getting started guide, "
        "opening the same place.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
texto = texto.replace("## Português\n\n\n", "## Português\n\n")
texto = texto.replace("## English\n\n\n", "## English\n\n")
texto = texto.replace("\n\n\n## English", "\n\n## English")
texto = texto.replace("\n\n\n- ", "\n\n- ")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 365" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 365\n"
        "- Biblioteca de animes vazia igual ao manga\n"
        "  (print dele de 2027-01-02 10:45): carinha,\n"
        "  information_empty_library e Guia de\n"
        "  introducao abrindo GETTING_STARTED_URL, a\n"
        "  mesma EmptyScreen do manga. Antes era so\n"
        "  um texto simples. Filtro sem resultado\n"
        "  continua com o aviso e Limpar filtros.\n",
        encoding="utf-8",
    )

print("Pacote 365 aplicado.")
