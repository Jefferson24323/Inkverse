# Pacote 355 - Relations (relacionados) no
# menu dos detalhes do anime.
#
# "Proxima" dele de 2027-01-02 08:23,
# continuando a fila registrada depois do
# 354. Ja existia e nao foi refeito: a secao
# de relacionados no fim dos detalhes do
# anime (39), com grupos da fonte, capas com
# a fonte junto (353), temporadas em abas,
# ordem pra assistir e elenco (100/101).
# O problema: relacionado so aparecia
# rolando ate o fim da lista de episodios,
# e fonte sem relacionados nao dizia nada -
# a secao simplesmente nao aparecia.
#
# Entrou: item Relacionados no menu de tres
# pontos dos detalhes, abrindo uma folha
# com os mesmos grupos e capas da secao.
# Abrir pelo menu busca na hora se ainda
# nao buscou; enquanto busca mostra
# carregando; se a fonte nao tem
# relacionados, a folha diz isso e oferece
# Tentar de novo, em vez de silencio.
# Tocar num relacionado abre os detalhes
# dele, igual a secao, que continua onde
# estava.
#
# Lado manga: a API de extensao de manga
# nao expoe relacionados (so a de anime
# tem getRelatedAnimeList/supportsRelated),
# entao nao ha equivalente pra por no menu
# do manga sem inventar dado de fora.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 354\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 354 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def trocar(caminho, ancora, novo, vezes=1):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if ancora not in texto:
        print(f"Ancora nao achada em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    if texto.count(ancora) > vezes:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDetailsScreen.kt"
)

# 1) Estado da folha e do carregamento.
trocar(
    DETALHES,
    "    var relacionadosBuscados by remember { mutableStateOf(false) }\n",
    "    var relacionadosBuscados by remember { mutableStateOf(false) }\n"
    "    // INKVERSE pacote 355: Relations no menu dos\n"
    "    // detalhes; folha propria com carregando e\n"
    "    // vazio dito na tela, reusando a mesma busca\n"
    "    // e os mesmos grupos da secao do fim (39).\n"
    "    var relacionadosCarregando by remember {\n"
    "        mutableStateOf(false)\n"
    "    }\n"
    "    var mostrarRelacionados by remember {\n"
    "        mutableStateOf(false)\n"
    "    }\n",
)

# 2) Busca marcando carregando, sem mudar o
# resto: erro continua virando lista vazia.
trocar(
    DETALHES,
    "        relacionadosBuscados = true\n"
    "        geracaoRelacionados++\n",
    "        relacionadosBuscados = true\n"
    "        relacionadosCarregando = true\n"
    "        geracaoRelacionados++\n",
)
trocar(
    DETALHES,
    "            if (minhaGeracao == geracaoRelacionados) {\n"
    "                relacionados = achados\n"
    "            }\n",
    "            if (minhaGeracao == geracaoRelacionados) {\n"
    "                relacionados = achados\n"
    "                relacionadosCarregando = false\n"
    "            }\n",
)

# 3) Item Relacionados no menu de tres pontos,
# antes da automacao por obra (294).
trocar(
    DETALHES,
    "                    // INKVERSE pacote 294: automacao\n"
    "                    // por obra do Moku. So aparece com\n",
    "                    // INKVERSE pacote 355: Relations no\n"
    "                    // menu, sem precisar rolar ate o fim\n"
    "                    // da lista de episodios pra achar a\n"
    "                    // secao de relacionados (39).\n"
    "                    DropdownMenuItem(\n"
    "                        text = {\n"
    "                            Text(\n"
    "                                stringResource(\n"
    "                                    MR.strings.ink_relacionados,\n"
    "                                ),\n"
    "                            )\n"
    "                        },\n"
    "                        leadingIcon = {\n"
    "                            Icon(\n"
    "                                imageVector = MaterialSymbols\n"
    "                                    .AutoMirroredRounded\n"
    "                                    .FormatListBulleted,\n"
    "                                contentDescription = null,\n"
    "                            )\n"
    "                        },\n"
    "                        onClick = {\n"
    "                            menuDetalhesAberto = false\n"
    "                            if (!relacionadosBuscados) {\n"
    "                                carregarRelacionados()\n"
    "                            }\n"
    "                            mostrarRelacionados = true\n"
    "                        },\n"
    "                    )\n"
    "                    // INKVERSE pacote 294: automacao\n"
    "                    // por obra do Moku. So aparece com\n",
)

# 4) Folha de relacionados, antes da folha de
# episodios. Grupos e capas sao os mesmos da
# secao; tocar abre os detalhes do relacionado.
trocar(
    DETALHES,
    "    if (mostrarFolhaEpisodios) {\n",
    "    // INKVERSE pacote 355: folha do Relations do\n"
    "    // menu. Carregando e vazio sao ditos na tela;\n"
    "    // fonte sem relacionados nao e erro, e a\n"
    "    // folha oferece tentar de novo.\n"
    "    if (mostrarRelacionados) {\n"
    "        ModalBottomSheet(\n"
    "            onDismissRequest = {\n"
    "                mostrarRelacionados = false\n"
    "            },\n"
    "        ) {\n"
    "            Column(\n"
    "                modifier = Modifier\n"
    "                    .fillMaxWidth()\n"
    "                    .verticalScroll(rememberScrollState())\n"
    "                    .navigationBarsPadding()\n"
    "                    .padding(bottom = 16.dp),\n"
    "            ) {\n"
    "                Text(\n"
    "                    text = stringResource(\n"
    "                        MR.strings.ink_relacionados,\n"
    "                    ),\n"
    "                    style = MaterialTheme.typography\n"
    "                        .titleMedium,\n"
    "                    fontWeight = FontWeight.Bold,\n"
    "                    modifier = Modifier.padding(\n"
    "                        horizontal = 16.dp,\n"
    "                    ),\n"
    "                )\n"
    "                when {\n"
    "                    relacionadosCarregando -> {\n"
    "                        Row(\n"
    "                            verticalAlignment = Alignment\n"
    "                                .CenterVertically,\n"
    "                            modifier = Modifier.padding(\n"
    "                                horizontal = 16.dp,\n"
    "                                vertical = 16.dp,\n"
    "                            ),\n"
    "                        ) {\n"
    "                            CircularProgressIndicator(\n"
    "                                modifier = Modifier\n"
    "                                    .size(20.dp),\n"
    "                                strokeWidth = 2.dp,\n"
    "                            )\n"
    "                            Spacer(Modifier.width(12.dp))\n"
    "                            Text(\n"
    "                                text = stringResource(\n"
    "                                    MR.strings\n"
    "                                        .ink_buscando_relacionados,\n"
    "                                ),\n"
    "                                style = MaterialTheme\n"
    "                                    .typography.bodyMedium,\n"
    "                            )\n"
    "                        }\n"
    "                    }\n"
    "                    relacionados.isEmpty() -> {\n"
    "                        Text(\n"
    "                            text = stringResource(\n"
    "                                MR.strings\n"
    "                                    .ink_sem_relacionados,\n"
    "                            ),\n"
    "                            style = MaterialTheme.typography\n"
    "                                .bodyMedium,\n"
    "                            modifier = Modifier.padding(\n"
    "                                horizontal = 16.dp,\n"
    "                                vertical = 12.dp,\n"
    "                            ),\n"
    "                        )\n"
    "                        Button(\n"
    "                            onClick = {\n"
    "                                carregarRelacionados()\n"
    "                            },\n"
    "                            modifier = Modifier.padding(\n"
    "                                horizontal = 16.dp,\n"
    "                            ),\n"
    "                        ) {\n"
    "                            Text(\n"
    "                                stringResource(\n"
    "                                    MR.strings\n"
    "                                        .ink_tentar_de_novo,\n"
    "                                ),\n"
    "                            )\n"
    "                        }\n"
    "                    }\n"
    "                    else -> {\n"
    "                        relacionados.forEach {\n"
    "                            (nomeGrupo, itens) ->\n"
    "                            GrupoRelacionados(\n"
    "                                fonteId = fonteId,\n"
    "                                nome = nomeGrupo,\n"
    "                                itens = itens,\n"
    "                            ) { relacionado ->\n"
    "                                mostrarRelacionados = false\n"
    "                                AnimeFontes.lembrarAnime(\n"
    "                                    fonteId,\n"
    "                                    relacionado,\n"
    "                                )\n"
    "                                navigator.push(\n"
    "                                    AnimeDetailsRoute(\n"
    "                                        fonteId,\n"
    "                                        relacionado.url,\n"
    "                                    ),\n"
    "                                )\n"
    "                            }\n"
    "                        }\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "        }\n"
    "    }\n"
    "\n"
    "    if (mostrarFolhaEpisodios) {\n",
)

# 5) Textos novos nos tres idiomas, em bloco de
# ordem fixa depois de ink_relacionados.
TEXTOS = {
    "base": [
        (
            "ink_buscando_relacionados",
            "Looking for related titles...",
        ),
        (
            "ink_sem_relacionados",
            "This source did not return related titles "
            "for this anime.",
        ),
    ],
    "pt-rBR": [
        (
            "ink_buscando_relacionados",
            "Procurando relacionados...",
        ),
        (
            "ink_sem_relacionados",
            "Esta fonte não devolveu relacionados "
            "pra este anime.",
        ),
    ],
    "pt": [
        (
            "ink_buscando_relacionados",
            "A procurar relacionados...",
        ),
        (
            "ink_sem_relacionados",
            "Esta fonte não devolveu relacionados "
            "para este anime.",
        ),
    ],
}
for idioma, itens in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    nomes = [nome for nome, _ in itens]
    linhas = [
        linha
        for linha in texto.splitlines()
        if not any(
            'name="' + nome + '"' in linha for nome in nomes
        )
    ]
    texto = "\n".join(linhas) + "\n"
    ancora = None
    for linha in texto.splitlines():
        if 'name="ink_relacionados"' in linha:
            ancora = linha
            break
    if ancora is None:
        print(f"Ancora de texto nao achada em {caminho}")
        sys.exit(1)
    bloco = "\n".join(
        '    <string name="' + nome + '">' + valor + "</string>"
        for nome, valor in itens
    )
    texto = texto.replace(ancora, ancora + "\n" + bloco, 1)
    p.write_text(texto, encoding="utf-8")

# 6) Documento da fatia.
criar(
    "docs/architecture/INKVERSE-RELATIONS-MENU-355.md",
    "# Relations no menu dos detalhes (355)\n"
    "\n"
    "Fatia registrada da fila depois do 354: Relations\n"
    "no menu dos detalhes, pros relacionados.\n"
    "\n"
    "Ja existia e nao foi refeito: secao de\n"
    "relacionados no fim dos detalhes do anime (39),\n"
    "buscada a parte depois dos detalhes, com grupos\n"
    "da fonte, capas com a fonte junto (353) e selo\n"
    "de ja na biblioteca; temporadas em abas quando a\n"
    "fonte usa seasons; ordem pra assistir e elenco\n"
    "do AniList (100/101). Fonte sem relacionados ou\n"
    "com erro virava secao ausente, sem aviso.\n"
    "\n"
    "Entrou:\n"
    "\n"
    "- Item Relacionados no menu de tres pontos dos\n"
    "  detalhes do anime, abrindo folha com os mesmos\n"
    "  grupos e capas da secao, sem precisar rolar\n"
    "  ate o fim da lista de episodios.\n"
    "- Abrir pelo menu busca na hora se a busca ainda\n"
    "  nao rodou; a folha mostra carregando enquanto\n"
    "  busca e, se a fonte nao devolver relacionados,\n"
    "  diz isso na tela com Tentar de novo, em vez de\n"
    "  silencio. A secao do fim continua como estava.\n"
    "- Tocar num relacionado fecha a folha e abre os\n"
    "  detalhes dele na mesma fonte, igual a secao.\n"
    "- Lado manga sem equivalente: a API de extensao\n"
    "  de manga nao expoe relacionados (so a de anime\n"
    "  tem getRelatedAnimeList/supportsRelatedAnime),\n"
    "  entao nada foi inventado no menu do manga.\n"
    "\n"
    "Fila registrada que ainda falta: resto da\n"
    "organizacao das configuracoes dos dois lados em\n"
    "fatias; itens do plano 2027 e filas das\n"
    "referencias/Hikari.\n",
    "Relations no menu dos detalhes (355)",
)

# 7) CHANGELOG e NOVIDADES.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 355\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 355\n"
        + "- Relations no menu dos detalhes do anime:\n"
        + "  item Relacionados no menu de tres pontos\n"
        + "  abrindo folha com os mesmos grupos e capas\n"
        + "  da secao do fim (39), sem rolar a lista de\n"
        + "  episodios inteira. Abrir pelo menu busca na\n"
        + "  hora se ainda nao buscou; carregando e fonte\n"
        + "  sem relacionados sao ditos na tela, com\n"
        + "  Tentar de novo. Manga sem equivalente: a API\n"
        + "  de extensao de manga nao expoe relacionados.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Os relacionados do anime agora ficam no menu"
if guarda not in texto:
    item = (
        "- " + guarda + " dos detalhes: toque nos três "
        "pontos e em Relacionados pra ver as obras "
        "relacionadas sem rolar a lista de episódios "
        "inteira. Se a fonte não tiver relacionados, "
        "o app avisa na tela em vez de não mostrar nada.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Related titles are now in the anime details menu" not in texto:
    item = (
        "- Related titles are now in the anime details "
        "menu: tap the three dots and Related to see "
        "them without scrolling the whole episode list. "
        "If the source has no related titles, the app "
        "says so instead of showing nothing.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 355 aplicado.")
