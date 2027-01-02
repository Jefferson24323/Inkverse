# Pacote 363 - extensao de anime com
# atualizacao nao aparecia pra atualizar
# (print dele de 2027-01-02 10:28, aba
# Extensoes de animes so com a secao
# Instalada e selo 3 no Explorar).
#
# Causa conferida no codigo: a secao de
# pendentes ja existia (pacote 199), mas
# tres coisas escondiam a atualizacao:
#
# 1) O catalogo das lojas era lido uma vez
#    por abertura do app (estado no
#    ViewModel, atualizar so se nao
#    iniciou). Loja que publicava versao
#    nova depois disso, ou leitura que
#    falhava na primeira vez, nunca era
#    relida ao abrir a aba Extensoes: sem
#    secao, sem selo e sem botao. No manga
#    a conferencia roda ao abrir o app
#    (checkForUpdates) e no AniZen idem
#    (Apache 2.0, adaptar com credito).
# 2) A comparacao era so pelo nome da
#    versao; o codigo da versao instalada
#    nem era lido. No AniZen, atualizacao
#    e codigo maior ou lib maior
#    (isUpdateFor), nao so o nome.
# 3) O selo do Explorar contava so as
#    atualizacoes de manga; o 3 do print
#    era do manga, e atualizacao de anime
#    nao somava em lugar nenhum fora da
#    aba. Pendente 18+ tambem sumia da
#    secao com o filtro desligado.
#
# Correcao: abrir a aba Extensoes relê o
# catalogo se a ultima leitura tem mais
# de 30 minutos ou falhou; comparacao
# por nome OU codigo da versao, com o
# codigo instalado lido do aparelho;
# pendente aparece na secao do topo sem
# o filtro 18+ esconder; selo do
# Explorar soma manga + anime.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 362" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 362 ainda nao aplicado; abortando sem escrever.")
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


REPOS = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeRepositorios.kt"
NAVEGAR = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
EXTENSOES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt"
INICIO = "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt"

# 1) Comparacao igual ao AniZen: nome da
#    versao maior OU codigo maior.
editar(
    REPOS,
    "// INKVERSE pacote 190: mesmo id que a fonte gera na API\n",
    "// INKVERSE pacote 363: atualizacao de verdade e\n"
    "// nome da versao maior OU codigo da versao maior,\n"
    "// igual ao isUpdateFor do AniZen (Apache 2.0,\n"
    "// adaptar com credito). So o nome escondia a\n"
    "// atualizacao quando a loja sobe o codigo sem\n"
    "// mudar o nome do jeito que a comparacao espera.\n"
    "internal fun temAtualizacaoAnime(\n"
    "    extensao: ExtensaoAnime,\n"
    "    versaoInstalada: String?,\n"
    "    codigoInstalado: Int?,\n"
    "): Boolean {\n"
    "    if (versaoInstalada == null) return false\n"
    "    return compararVersoes(extensao.versao, versaoInstalada) > 0 ||\n"
    "        (codigoInstalado != null && extensao.codigo > codigoInstalado)\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 190: mesmo id que a fonte gera na API\n",
)

# 2) Codigo da versao instalada lido na
#    mesma passada das instaladas e das
#    assinaturas (pacote 271).
editar(
    REPOS,
    "internal fun instaladasEAssinaturasAnime(\n"
    "    context: Context,\n"
    "): Pair<Map<String, String>, Map<String, List<String>>> {\n"
    "    val instaladas = mutableMapOf<String, String>()\n"
    "    val assinaturas = mutableMapOf<String, List<String>>()\n",
    "internal fun instaladasEAssinaturasAnime(\n"
    "    context: Context,\n"
    "): Triple<\n"
    "    Map<String, String>,\n"
    "    Map<String, List<String>>,\n"
    "    Map<String, Int>,\n"
    "    > {\n"
    "    val instaladas = mutableMapOf<String, String>()\n"
    "    val assinaturas = mutableMapOf<String, List<String>>()\n"
    "    val codigos = mutableMapOf<String, Int>()\n",
)
editar(
    REPOS,
    "        instaladas[pacote.packageName] =\n"
    "            pacote.versionName.orEmpty()\n",
    "        instaladas[pacote.packageName] =\n"
    "            pacote.versionName.orEmpty()\n"
    "        // INKVERSE pacote 363: codigo da versao\n"
    "        // instalada, pra comparacao do AniZen.\n"
    "        codigos[pacote.packageName] =\n"
    "            if (Build.VERSION.SDK_INT >=\n"
    "                Build.VERSION_CODES.P\n"
    "            ) {\n"
    "                pacote.longVersionCode.toInt()\n"
    "            } else {\n"
    "                @Suppress(\"DEPRECATION\")\n"
    "                pacote.versionCode\n"
    "            }\n",
)
editar(
    REPOS,
    "    return instaladas to assinaturas\n}\n",
    "    return Triple(instaladas, assinaturas, codigos)\n}\n",
)

# 3) Estado: codigos instalados, hora da
#    ultima leitura boa do catalogo e o
#    selo de atualizacoes de anime pro
#    Explorar somar com o do manga.
editar(
    NAVEGAR,
    "import kotlinx.coroutines.awaitAll\n"
    "import kotlinx.coroutines.launch\n",
    "import kotlinx.coroutines.awaitAll\n"
    "import kotlinx.coroutines.flow.MutableStateFlow\n"
    "import kotlinx.coroutines.flow.StateFlow\n"
    "import kotlinx.coroutines.launch\n",
)
editar(
    NAVEGAR,
    "    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())\n",
    "    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())\n"
    "\n"
    "    // INKVERSE pacote 363: codigo da versao de\n"
    "    // cada extensao instalada e hora da ultima\n"
    "    // leitura boa do catalogo das lojas.\n"
    "    var instaladasCodigos by\n"
    "        mutableStateOf<Map<String, Int>>(emptyMap())\n"
    "    var ultimaLeituraCatalogo = 0L\n",
)
editar(
    NAVEGAR,
    "            val (instaladasLidas, assinaturasLidas) =\n"
    "                withContext(Dispatchers.IO) {\n"
    "                    instaladasEAssinaturasAnime(context)\n"
    "                }\n"
    "            instaladas = instaladasLidas\n"
    "            assinaturasPorPacote = assinaturasLidas\n",
    "            val (instaladasLidas, assinaturasLidas, codigosLidos) =\n"
    "                withContext(Dispatchers.IO) {\n"
    "                    instaladasEAssinaturasAnime(context)\n"
    "                }\n"
    "            instaladas = instaladasLidas\n"
    "            assinaturasPorPacote = assinaturasLidas\n"
    "            instaladasCodigos = codigosLidos\n",
)
editar(
    NAVEGAR,
    "            contagemAtualizacoesExtensoes =\n"
    "                extensoesComAtualizacao().size\n",
    "            contagemAtualizacoesExtensoes =\n"
    "                extensoesComAtualizacao().size\n"
    "            // INKVERSE pacote 363: leitura com loja\n"
    "            // falhando nao conta como boa; abrir a\n"
    "            // aba de novo tenta outra vez.\n"
    "            ultimaLeituraCatalogo =\n"
    "                if (lojasComFalha == 0) {\n"
    "                    System.currentTimeMillis()\n"
    "                } else {\n"
    "                    0L\n"
    "                }\n"
    "            SeloExtensoesAnime.gravar(\n"
    "                context,\n"
    "                contagemAtualizacoesExtensoes,\n"
    "            )\n",
)
editar(
    NAVEGAR,
    "    fun extensoesComAtualizacao(): List<ExtensaoAnime> {\n"
    "        return extensoes.filter { extensao ->\n"
    "            val instalada = instaladas[extensao.pacote]\n"
    "            instalada != null &&\n"
    "                !extensao.conflitoAssinatura &&\n"
    "                compararVersoes(extensao.versao, instalada) > 0\n"
    "        }\n"
    "    }\n",
    "    fun extensoesComAtualizacao(): List<ExtensaoAnime> {\n"
    "        return extensoes.filter { extensao ->\n"
    "            !extensao.conflitoAssinatura &&\n"
    "                temAtualizacaoAnime(\n"
    "                    extensao,\n"
    "                    instaladas[extensao.pacote],\n"
    "                    instaladasCodigos[extensao.pacote],\n"
    "                )\n"
    "        }\n"
    "    }\n",
)
editar(
    NAVEGAR,
    "// INKVERSE pacote 310: estado do Navegar de\n",
    "// INKVERSE pacote 363: contagem de atualizacoes\n"
    "// de extensao de anime pro selo do Explorar\n"
    "// somar com a do manga. Antes o selo contava so\n"
    "// manga e atualizacao de anime nao aparecia em\n"
    "// lugar nenhum fora da aba.\n"
    "object SeloExtensoesAnime {\n"
    "\n"
    "    private const val CHAVE =\n"
    "        \"extensoes_anime_atualizacoes_pendentes\"\n"
    "\n"
    "    private val fluxo = MutableStateFlow(0)\n"
    "    val contagem: StateFlow<Int> = fluxo\n"
    "\n"
    "    fun carregar(context: Context) {\n"
    "        fluxo.value = context\n"
    "            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)\n"
    "            .getInt(CHAVE, 0)\n"
    "            .coerceAtLeast(0)\n"
    "    }\n"
    "\n"
    "    fun gravar(context: Context, valor: Int) {\n"
    "        fluxo.value = valor.coerceAtLeast(0)\n"
    "        context\n"
    "            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)\n"
    "            .edit()\n"
    "            .putInt(CHAVE, fluxo.value)\n"
    "            .apply()\n"
    "    }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 310: estado do Navegar de\n",
)

# 4) Aba Extensoes: relê o catalogo ao
#    abrir se a leitura esta velha ou
#    falhou, e pendente nao some pelo
#    filtro 18+.
editar(
    EXTENSOES,
    "        if (!estado.iniciou) estado.atualizar(context, escopo)\n"
    "    }\n"
    "    ObservarInstalacoesAnime(estado)\n",
    "        // INKVERSE pacote 363: abrir a aba relê o\n"
    "        // catalogo se a ultima leitura boa tem mais\n"
    "        // de 30 minutos ou falhou. Antes lia uma\n"
    "        // vez por abertura do app e versao nova da\n"
    "        // loja nao aparecia pra atualizar.\n"
    "        val leituraVelha = System.currentTimeMillis() -\n"
    "            estado.ultimaLeituraCatalogo > 30 * 60 * 1000L\n"
    "        if (!estado.iniciou ||\n"
    "            (leituraVelha && !estado.atualizandoCatalogo)\n"
    "        ) {\n"
    "            estado.atualizar(context, escopo)\n"
    "        }\n"
    "    }\n"
    "    ObservarInstalacoesAnime(estado)\n",
)
editar(
    EXTENSOES,
    "    val pendentesVisiveis = instaladasVisiveis.filter { extensao ->\n"
    "        val instalada = estado.instaladas[extensao.pacote]\n"
    "        instalada != null &&\n"
    "            !extensao.conflitoAssinatura &&\n"
    "            compararVersoes(extensao.versao, instalada) > 0\n"
    "    }\n",
    "    // INKVERSE pacote 363: pendente sai do catalogo\n"
    "    // inteiro, sem o filtro 18+ esconder, e com a\n"
    "    // comparacao por nome ou codigo da versao.\n"
    "    val pendentesVisiveis = (\n"
    "        estado.extensoes.filter { extensao ->\n"
    "            extensao.pacote in estado.instaladas\n"
    "        } + instaladasForaDoCatalogo\n"
    "        ).filter { extensao ->\n"
    "        !extensao.conflitoAssinatura &&\n"
    "            combinaBusca(extensao) &&\n"
    "            temAtualizacaoAnime(\n"
    "                extensao,\n"
    "                estado.instaladas[extensao.pacote],\n"
    "                estado.instaladasCodigos[extensao.pacote],\n"
    "            )\n"
    "    }.sortedBy { it.nome.lowercase() }\n",
)
editar(
    EXTENSOES,
    "    val versaoInstalada = estado.instaladas[extensao.pacote]\n"
    "    val temAtualizacao = versaoInstalada != null &&\n"
    "        compararVersoes(extensao.versao, versaoInstalada) > 0\n",
    "    val versaoInstalada = estado.instaladas[extensao.pacote]\n"
    "    val temAtualizacao = temAtualizacaoAnime(\n"
    "        extensao,\n"
    "        versaoInstalada,\n"
    "        estado.instaladasCodigos[extensao.pacote],\n"
    "    )\n",
)

# 5) Selo do Explorar soma manga + anime.
editar(
    INICIO,
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloExtensoesAnime\n",
)
editar(
    INICIO,
    "            is TopLevelRoute.Browse -> {\n"
    "                graph.sourcePreferences.extensionUpdatesCount.changes()\n"
    "                    .collectLatest { value = it }\n"
    "            }\n",
    "            is TopLevelRoute.Browse -> {\n"
    "                // INKVERSE pacote 363: selo do Explorar\n"
    "                // soma atualizacao de extensao de manga\n"
    "                // e de anime; antes contava so manga.\n"
    "                SeloExtensoesAnime.carregar(context)\n"
    "                combine(\n"
    "                    graph.sourcePreferences\n"
    "                        .extensionUpdatesCount.changes(),\n"
    "                    SeloExtensoesAnime.contagem,\n"
    "                ) { mangas, animes -> mangas + animes }\n"
    "                    .collectLatest { value = it }\n"
    "            }\n",
)

# Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-EXTENSOES-ANIME-ATUALIZACAO-363.md"
doc.parent.mkdir(parents=True, exist_ok=True)
doc.write_text(
    "# Extensao de anime pra atualizar aparecendo (pacote 363)\n"
    "\n"
    "Print dele de 2027-01-02 10:28: aba Extensoes de\n"
    "animes so com a secao Instalada, selo 3 no Explorar\n"
    "e nenhuma fonte mostrando que e pra atualizar.\n"
    "\n"
    "## Causa\n"
    "\n"
    "A secao de pendentes ja existia desde o pacote 199,\n"
    "mas tres coisas escondiam a atualizacao:\n"
    "\n"
    "1. O catalogo das lojas era lido uma vez por\n"
    "   abertura do app. Versao nova publicada depois\n"
    "   disso, ou leitura que falhava na primeira vez,\n"
    "   nunca era relida ao abrir a aba. No manga a\n"
    "   conferencia roda ao abrir o app e no AniZen\n"
    "   (Apache 2.0, adaptar com credito) idem.\n"
    "2. A comparacao era so pelo nome da versao e o\n"
    "   codigo da versao instalada nem era lido. No\n"
    "   AniZen atualizacao e codigo maior ou lib maior.\n"
    "3. O selo do Explorar contava so manga: o 3 do\n"
    "   print era do manga. Pendente 18+ tambem sumia\n"
    "   da secao com o filtro desligado.\n"
    "\n"
    "## Correcao\n"
    "\n"
    "- Abrir a aba Extensoes relê o catalogo se a\n"
    "  ultima leitura boa tem mais de 30 minutos ou\n"
    "  falhou, sem apagar a lista enquanto relê.\n"
    "- Comparacao por nome OU codigo da versao, com o\n"
    "  codigo instalado lido do aparelho na mesma\n"
    "  passada das instaladas e assinaturas.\n"
    "- Pendente aparece na secao do topo com selo e\n"
    "  botao de atualizar, sem o filtro 18+ esconder.\n"
    "- Selo do Explorar soma manga + anime.\n"
    "\n"
    "Conflito de assinatura continua fora da fila, com\n"
    "o aviso na Instalada, igual ao manga so oferecer\n"
    "o que atualiza por cima.\n",
    encoding="utf-8",
)

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Extensão de anime com atualização agora aparece"
if guarda not in texto:
    item = (
        "- " + guarda + " na seção de atualizações "
        "pendentes no topo da aba Extensões, com selo e "
        "botão de atualizar: abrir a aba relê as lojas "
        "quando a última leitura ficou velha, a "
        "comparação usa também o código da versão e o "
        "número no Explorar soma mangá e anime.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Anime extensions with an update now show up" not in texto:
    item = (
        "- Anime extensions with an update now show up "
        "in the pending updates section at the top of "
        "the Extensions tab, with a badge and an update "
        "button: opening the tab re-reads the stores "
        "when the last read is stale, the comparison "
        "also uses the version code and the Explore "
        "count adds manga and anime together.\n"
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
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 363" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 363\n"
        "- Extensao de anime pra atualizar aparecendo\n"
        "  (print dele de 2027-01-02 10:28). A secao de\n"
        "  pendentes ja existia (199), mas o catalogo\n"
        "  era lido uma vez por abertura do app, a\n"
        "  comparacao era so pelo nome da versao e o\n"
        "  selo do Explorar contava so manga. Agora\n"
        "  abrir a aba relê as lojas se a leitura esta\n"
        "  velha ou falhou, a comparacao usa nome ou\n"
        "  codigo da versao igual ao AniZen, pendente\n"
        "  nao some pelo filtro 18+ e o selo soma\n"
        "  manga + anime.\n",
        encoding="utf-8",
    )

print("Pacote 363 aplicado.")
