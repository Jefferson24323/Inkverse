# Pacote 366 - plano 2027: medicoes antes/depois
# antes de otimizar (ele escolheu emendar a fila
# em 2027-01-02 12:10 enquanto testa a versao
# nova). O Diagnostico ja existia (81/82) com
# testar fontes, copiar, compartilhar e exportar
# relatorio limpo (352), mas nada media tempo:
# otimizar era no escuro.
#
# Entra um registro local leve, sem rede, sem
# titulo nem link, sem ligar nada sozinho:
# toque no episodio ate a duracao chegar no
# player (primeiro sinal de video), primeira
# abertura de cada aba principal na sessao e
# duracao da rodada de atualizacao da
# biblioteca nos dois lados. A primeira
# medicao de cada uma vira o "antes" congelado;
# o Diagnostico mostra antes, mediana das
# ultimas, ultima e quantas amostras, e o
# mesmo vai no relatorio. Apagar as medicoes
# comeca um antes novo.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 365" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 365 ainda nao aplicado; abortando sem escrever.")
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


# 1) Registro das medicoes, arquivo novo.
medicoes = raiz / (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "data/library/MedicoesDesempenho.kt"
)
medicoes.parent.mkdir(parents=True, exist_ok=True)
medicoes.write_text(
    """// INKVERSE pacote 366 (plano 2027): medicoes
// antes/depois antes de otimizar. Registro
// local e leve, so duracoes em milissegundos,
// sem titulo, sem link e sem rede. A primeira
// medicao de cada chave vira o "antes"
// congelado; as ultimas amostras dao a mediana
// de agora. Apagar comeca um antes novo. Nada
// aqui liga trabalho nenhum sozinho: quem mede
// e o uso normal dele, e quem mostra e o
// Diagnostico que ja existia.
package eu.kanade.tachiyomi.data.library

import android.content.Context
import android.os.SystemClock

data class MedicaoDesempenho(
    val chave: String,
    val antesMs: Long,
    val agoraMs: Long,
    val ultimaMs: Long,
    val amostras: Int,
)

object MedicoesDesempenho {

    const val PLAY = "play"
    const val TELA_INICIO = "tela_inicio"
    const val TELA_BIBLIOTECA = "tela_biblioteca"
    const val TELA_ATUALIZACOES = "tela_atualizacoes"
    const val TELA_HISTORICO = "tela_historico"
    const val TELA_NAVEGAR = "tela_navegar"
    const val TELA_MAIS = "tela_mais"
    const val ATUALIZACAO_MANGA = "atualizacao_manga"
    const val ATUALIZACAO_ANIME = "atualizacao_anime"

    private const val PREFS = "inkverse_medicoes"
    private const val MAX_AMOSTRAS = 20
    private const val MAX_DURACAO_MS = 2 * 60 * 60 * 1000L

    private val CHAVES = listOf(
        PLAY,
        TELA_INICIO,
        TELA_BIBLIOTECA,
        TELA_ATUALIZACOES,
        TELA_HISTORICO,
        TELA_NAVEGAR,
        TELA_MAIS,
        ATUALIZACAO_MANGA,
        ATUALIZACAO_ANIME,
    )

    private val inicios = mutableMapOf<String, Long>()

    @Synchronized
    fun marcarInicio(chave: String) {
        inicios[chave] = SystemClock.elapsedRealtime()
    }

    @Synchronized
    fun concluir(context: Context, chave: String) {
        val inicio = inicios.remove(chave) ?: return
        registrar(
            context,
            chave,
            SystemClock.elapsedRealtime() - inicio,
        )
    }

    fun registrar(
        context: Context,
        chave: String,
        duracaoMs: Long,
    ) {
        if (duracaoMs <= 0 || duracaoMs > MAX_DURACAO_MS) {
            return
        }
        runCatching {
            val prefs = context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
            val amostras = (prefs.getString(
                chave + "_amostras",
                "",
            ) ?: "")
                .split(",")
                .mapNotNull { it.toLongOrNull() }
                .plus(duracaoMs)
                .takeLast(MAX_AMOSTRAS)
            val editor = prefs.edit()
                .putString(
                    chave + "_amostras",
                    amostras.joinToString(","),
                )
                .putLong(chave + "_ultima", duracaoMs)
                .putLong(
                    chave + "_quando",
                    System.currentTimeMillis(),
                )
            if (!prefs.contains(chave + "_antes")) {
                editor.putLong(chave + "_antes", duracaoMs)
            }
            editor.apply()
        }
    }

    fun ler(context: Context): List<MedicaoDesempenho> {
        return runCatching {
            val prefs = context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
            CHAVES.mapNotNull { chave ->
                val amostras = (prefs.getString(
                    chave + "_amostras",
                    "",
                ) ?: "")
                    .split(",")
                    .mapNotNull { it.toLongOrNull() }
                if (amostras.isEmpty()) {
                    null
                } else {
                    MedicaoDesempenho(
                        chave = chave,
                        antesMs = prefs.getLong(
                            chave + "_antes",
                            amostras.first(),
                        ),
                        agoraMs = mediana(amostras),
                        ultimaMs = prefs.getLong(
                            chave + "_ultima",
                            amostras.last(),
                        ),
                        amostras = amostras.size,
                    )
                }
            }
        }.getOrDefault(emptyList())
    }

    fun apagar(context: Context) {
        runCatching {
            context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
                .edit()
                .clear()
                .apply()
        }
    }

    private fun mediana(amostras: List<Long>): Long {
        val ordenadas = amostras.sorted()
        val meio = ordenadas.size / 2
        return if (ordenadas.size % 2 == 1) {
            ordenadas[meio]
        } else {
            (ordenadas[meio - 1] + ordenadas[meio]) / 2
        }
    }
}
""",
    encoding="utf-8",
)

DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDetailsScreen.kt"
)
PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)
HOME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "home/HomeScreen.kt"
)
ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
WORKER = (
    "app/src/main/java/eu/kanade/tachiyomi/data/"
    "library/LibraryUpdateWorker.kt"
)
DIAGNOSTICO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDiagnostico.kt"
)
IMPORT_MEDICOES = (
    "import eu.kanade.tachiyomi.data.library."
    "MedicoesDesempenho\n"
)

# 2) Play: toque no episodio marca o inicio.
editar(
    DETALHES,
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n",
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n"
    + IMPORT_MEDICOES,
)
editar(
    DETALHES,
    "    fun abrirEpisodio(episodio: SEpisode) {\n",
    "    fun abrirEpisodio(episodio: SEpisode) {\n"
    "        // INKVERSE pacote 366: toque ate o\n"
    "        // primeiro sinal de video no player.\n"
    "        MedicoesDesempenho.marcarInicio(\n"
    "            MedicoesDesempenho.PLAY,\n"
    "        )\n",
)

# 3) Player: duracao chegando conclui a medicao.
editar(
    PLAYER,
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n",
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n"
    + IMPORT_MEDICOES,
)
editar(
    PLAYER,
    "        var marcaQuedaLimpa = false\n",
    "        var marcaQuedaLimpa = false\n"
    "        var medicaoPlay366 = false\n",
)
editar(
    PLAYER,
    "                duracaoMs = (leitura.duracaoSeg * 1000).toLong()\n",
    "                duracaoMs = (leitura.duracaoSeg * 1000).toLong()\n"
    "                if (!medicaoPlay366 && duracaoMs > 0) {\n"
    "                    medicaoPlay366 = true\n"
    "                    MedicoesDesempenho.concluir(\n"
    "                        context,\n"
    "                        MedicoesDesempenho.PLAY,\n"
    "                    )\n"
    "                }\n",
)

# 4) Abertura das abas principais.
editar(
    HOME,
    "package eu.kanade.tachiyomi.ui.home\n"
    "\n"
    "import androidx.compose.animation.AnimatedVisibility\n",
    "package eu.kanade.tachiyomi.ui.home\n"
    "\n"
    "import android.os.SystemClock\n"
    "import androidx.compose.animation.AnimatedVisibility\n",
)
editar(
    HOME,
    "import androidx.compose.runtime.setValue\n",
    "import androidx.compose.runtime.setValue\n"
    "import androidx.compose.runtime.withFrameNanos\n",
)
editar(
    HOME,
    "import eu.kanade.tachiyomi.R\n",
    "import eu.kanade.tachiyomi.R\n" + IMPORT_MEDICOES,
)
for aba, chave in [
    ("InicioTab()", "TELA_INICIO"),
    ("BibliotecaComAnimes()", "TELA_BIBLIOTECA"),
    ("AtualizacoesComAnimes()", "TELA_ATUALIZACOES"),
    ("HistoricoComAnimes()", "TELA_HISTORICO"),
    ("BrowseTab()", "TELA_NAVEGAR"),
    ("MoreTab()", "TELA_MAIS"),
]:
    editar(
        HOME,
        "                                " + aba + "\n",
        "                                MedirAberturaAba366(\n"
        "                                    MedicoesDesempenho."
        + chave + ",\n"
        "                                )\n"
        "                                " + aba + "\n",
    )
editar(
    HOME,
    "@Composable\nfun HomeScreen() {\n",
    "// INKVERSE pacote 366: primeira abertura da\n"
    "// aba na sessao, da composicao ate o\n"
    "// primeiro quadro desenhado.\n"
    "@Composable\n"
    "private fun MedirAberturaAba366(chave: String) {\n"
    "    val context = LocalContext.current\n"
    "    val inicio = remember {\n"
    "        SystemClock.elapsedRealtime()\n"
    "    }\n"
    "    LaunchedEffect(chave) {\n"
    "        withFrameNanos { }\n"
    "        MedicoesDesempenho.registrar(\n"
    "            context,\n"
    "            chave,\n"
    "            SystemClock.elapsedRealtime() - inicio,\n"
    "        )\n"
    "    }\n"
    "}\n"
    "\n"
    "@Composable\nfun HomeScreen() {\n",
)

# 5) Rodada de atualizacao de animes.
editar(
    ATUALIZACOES,
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n",
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n"
    + IMPORT_MEDICOES,
)
# O executar interno ja trata erro e
# cancelamento; o finally so registra a
# duracao da rodada inteira.
editar(
    ATUALIZACOES,
    "        val contextoApp = context.applicationContext\n"
    "        tarefa = escopo.launch {\n"
    "            executar(\n"
    "                contextoApp,\n"
    "                somenteAssistindo,\n"
    "                limite,\n"
    "                automatica,\n"
    "            )\n"
    "        }\n"
    "    }\n",
    "        val contextoApp = context.applicationContext\n"
    "        tarefa = escopo.launch {\n"
    "            val inicioMedicao366 =\n"
    "                android.os.SystemClock.elapsedRealtime()\n"
    "            try {\n"
    "                executar(\n"
    "                    contextoApp,\n"
    "                    somenteAssistindo,\n"
    "                    limite,\n"
    "                    automatica,\n"
    "                )\n"
    "            } finally {\n"
    "                MedicoesDesempenho.registrar(\n"
    "                    contextoApp,\n"
    "                    MedicoesDesempenho.ATUALIZACAO_ANIME,\n"
    "                    android.os.SystemClock\n"
    "                        .elapsedRealtime() -\n"
    "                        inicioMedicao366,\n"
    "                )\n"
    "            }\n"
    "        }\n"
    "    }\n",
)

# 6) Rodada de atualizacao de mangas.
editar(
    WORKER,
    "        val categoryId = inputData.getLong(KEY_CATEGORY, -1L)\n",
    "        val inicioMedicao366 =\n"
    "            android.os.SystemClock.elapsedRealtime()\n"
    "        val categoryId = inputData.getLong(KEY_CATEGORY, -1L)\n",
)
editar(
    WORKER,
    "            } finally {\n"
    "                notifier.cancelProgressNotification()\n"
    "            }\n",
    "            } finally {\n"
    "                MedicoesDesempenho.registrar(\n"
    "                    context,\n"
    "                    MedicoesDesempenho.ATUALIZACAO_MANGA,\n"
    "                    android.os.SystemClock\n"
    "                        .elapsedRealtime() -\n"
    "                        inicioMedicao366,\n"
    "                )\n"
    "                notifier.cancelProgressNotification()\n"
    "            }\n",
)

# 7) Diagnostico mostra e relata as medicoes.
editar(
    DIAGNOSTICO,
    "import eu.kanade.tachiyomi.BuildConfig\n",
    "import eu.kanade.tachiyomi.BuildConfig\n"
    "import eu.kanade.tachiyomi.data.library."
    "MedicaoDesempenho\n"
    + IMPORT_MEDICOES,
)
editar(
    DIAGNOSTICO,
    "    val espacoLivreBytes: Long,\n)\n",
    "    val espacoLivreBytes: Long,\n"
    "    val medicoes: List<MedicaoDesempenho>,\n"
    ")\n",
)
editar(
    DIAGNOSTICO,
    "        espacoLivreBytes = AnimeDownloads.espacoLivreBytes(app),\n",
    "        espacoLivreBytes = AnimeDownloads.espacoLivreBytes(app),\n"
    "        medicoes = MedicoesDesempenho.ler(app),\n",
)
editar(
    DIAGNOSTICO,
    "                    onExportar = {\n",
    "                    onApagarMedicoes = {\n"
    "                        MedicoesDesempenho.apagar(context)\n"
    "                        recarregar++\n"
    "                    },\n"
    "                    onExportar = {\n",
)
editar(
    DIAGNOSTICO,
    "    onCompartilhar: () -> Unit,\n"
    "    onExportar: () -> Unit,\n",
    "    onCompartilhar: () -> Unit,\n"
    "    onApagarMedicoes: () -> Unit,\n"
    "    onExportar: () -> Unit,\n",
)
editar(
    DIAGNOSTICO,
    "    val erros = errosConhecidos(dados)\n"
    "    return listOf(\n",
    "    val erros = errosConhecidos(dados)\n"
    "    val itensMedicoes =\n"
    "        if (dados.medicoes.isEmpty()) {\n"
    "            listOf(\n"
    "                Preference.PreferenceItem.TextPreference(\n"
    "                    title = stringResource(\n"
    "                        MR.strings.ink_medicoes_sem_medicao,\n"
    "                    ),\n"
    "                ),\n"
    "            )\n"
    "        } else {\n"
    "            dados.medicoes.map { medicao ->\n"
    "                Preference.PreferenceItem.TextPreference(\n"
    "                    title = rotuloMedicao366(medicao.chave),\n"
    "                    subtitle = textoMedicao366(medicao),\n"
    "                )\n"
    "            }\n"
    "        }\n"
    "    return listOf(\n",
)
editar(
    DIAGNOSTICO,
    "        Preference.PreferenceGroup(\n"
    "            title = stringResource(MR.strings.ink_diagnostico_app_aparelho),\n",
    "        Preference.PreferenceGroup(\n"
    "            title = stringResource(MR.strings.ink_medicoes),\n"
    "            preferenceItems = listOf(\n"
    "                Preference.PreferenceItem.TextPreference(\n"
    "                    title = stringResource(\n"
    "                        MR.strings.ink_medicoes_explicacao,\n"
    "                    ),\n"
    "                ),\n"
    "            ) + itensMedicoes + listOf(\n"
    "                Preference.PreferenceItem.TextPreference(\n"
    "                    title = stringResource(\n"
    "                        MR.strings.ink_medicoes_apagar,\n"
    "                    ),\n"
    "                    subtitle = stringResource(\n"
    "                        MR.strings\n"
    "                            .ink_medicoes_apagar_explicacao,\n"
    "                    ),\n"
    "                    onClick = onApagarMedicoes,\n"
    "                ),\n"
    "            ),\n"
    "        ),\n"
    "        Preference.PreferenceGroup(\n"
    "            title = stringResource(MR.strings.ink_diagnostico_app_aparelho),\n",
)
# Ajudantes de rotulo e texto, antes do relatorio.
editar(
    DIAGNOSTICO,
    "// Mesmo relatorio da tela, em texto simples pra copiar,\n",
    "// INKVERSE pacote 366: rotulo e resumo de\n"
    "// cada medicao, na tela e no relatorio.\n"
    "@Composable\n"
    "private fun rotuloMedicao366(chave: String): String {\n"
    "    return stringResource(\n"
    "        when (chave) {\n"
    "            MedicoesDesempenho.PLAY ->\n"
    "                MR.strings.ink_medicoes_play\n"
    "            MedicoesDesempenho.TELA_INICIO ->\n"
    "                MR.strings.ink_medicoes_tela_inicio\n"
    "            MedicoesDesempenho.TELA_BIBLIOTECA ->\n"
    "                MR.strings.ink_medicoes_tela_biblioteca\n"
    "            MedicoesDesempenho.TELA_ATUALIZACOES ->\n"
    "                MR.strings.ink_medicoes_tela_atualizacoes\n"
    "            MedicoesDesempenho.TELA_HISTORICO ->\n"
    "                MR.strings.ink_medicoes_tela_historico\n"
    "            MedicoesDesempenho.TELA_NAVEGAR ->\n"
    "                MR.strings.ink_medicoes_tela_navegar\n"
    "            MedicoesDesempenho.TELA_MAIS ->\n"
    "                MR.strings.ink_medicoes_tela_mais\n"
    "            MedicoesDesempenho.ATUALIZACAO_MANGA ->\n"
    "                MR.strings.ink_medicoes_atualizacao_manga\n"
    "            else ->\n"
    "                MR.strings.ink_medicoes_atualizacao_anime\n"
    "        },\n"
    "    )\n"
    "}\n"
    "\n"
    "private fun formatarDuracao366(ms: Long): String {\n"
    "    return if (ms < 1000) {\n"
    "        ms.toString() + \" ms\"\n"
    "    } else {\n"
    "        String.format(\n"
    "            Locale.getDefault(),\n"
    "            \"%.1f s\",\n"
    "            ms / 1000.0,\n"
    "        )\n"
    "    }\n"
    "}\n"
    "\n"
    "@Composable\n"
    "private fun textoMedicao366(\n"
    "    medicao: MedicaoDesempenho,\n"
    "): String {\n"
    "    return stringResource(MR.strings.ink_medicoes_antes) +\n"
    "        \" \" + formatarDuracao366(medicao.antesMs) +\n"
    "        \" - \" +\n"
    "        stringResource(MR.strings.ink_medicoes_agora) +\n"
    "        \" \" + formatarDuracao366(medicao.agoraMs) +\n"
    "        \" - \" +\n"
    "        stringResource(MR.strings.ink_medicoes_ultima) +\n"
    "        \" \" + formatarDuracao366(medicao.ultimaMs) +\n"
    "        \" - \" + medicao.amostras + \" \" +\n"
    "        stringResource(MR.strings.ink_medicoes_amostras)\n"
    "}\n"
    "\n"
    "// Mesmo relatorio da tela, em texto simples pra copiar,\n",
)
editar(
    DIAGNOSTICO,
    "    linhas += \"\"\n"
    "    linhas += stringResource(MR.strings.ink_diagnostico_ultimos_erros)\n",
    "    linhas += \"\"\n"
    "    linhas += stringResource(MR.strings.ink_medicoes)\n"
    "    if (dados.medicoes.isEmpty()) {\n"
    "        linhas += \"- \" +\n"
    "            stringResource(\n"
    "                MR.strings.ink_medicoes_sem_medicao,\n"
    "            )\n"
    "    } else {\n"
    "        for (medicao in dados.medicoes) {\n"
    "            linhas += \"- \" +\n"
    "                rotuloMedicao366(medicao.chave) +\n"
    "                \": \" + textoMedicao366(medicao)\n"
    "        }\n"
    "    }\n"
    "    linhas += \"\"\n"
    "    linhas += stringResource(MR.strings.ink_diagnostico_ultimos_erros)\n",
)

# 8) Textos novos nos tres idiomas, um por vez.
TEXTOS = [
    ("ink_medicoes", "Medições de desempenho",
     "Performance measurements"),
    ("ink_medicoes_explicacao",
     "Antes é a primeira medição guardada; agora é a mediana das últimas. Serve pra comparar depois de otimizar.",
     "Before is the first saved measurement; now is the median of the latest ones. It is for comparing after optimizing."),
    ("ink_medicoes_play", "Toque até o vídeo começar",
     "Tap until the video starts"),
    ("ink_medicoes_tela_inicio", "Abrir o Início",
     "Opening Home"),
    ("ink_medicoes_tela_biblioteca", "Abrir a Biblioteca",
     "Opening the Library"),
    ("ink_medicoes_tela_atualizacoes",
     "Abrir as Atualizações", "Opening Updates"),
    ("ink_medicoes_tela_historico", "Abrir o Histórico",
     "Opening History"),
    ("ink_medicoes_tela_navegar", "Abrir o Navegar",
     "Opening Browse"),
    ("ink_medicoes_tela_mais", "Abrir o Mais",
     "Opening More"),
    ("ink_medicoes_atualizacao_manga",
     "Atualizar a biblioteca de mangás",
     "Updating the manga library"),
    ("ink_medicoes_atualizacao_anime",
     "Atualizar a biblioteca de animes",
     "Updating the anime library"),
    ("ink_medicoes_antes", "antes", "before"),
    ("ink_medicoes_agora", "agora", "now"),
    ("ink_medicoes_ultima", "última", "latest"),
    ("ink_medicoes_amostras", "amostra(s)", "sample(s)"),
    ("ink_medicoes_sem_medicao",
     "Nenhuma medição ainda; use o app normalmente e volte aqui.",
     "No measurement yet; use the app normally and come back here."),
    ("ink_medicoes_apagar", "Apagar as medições",
     "Delete the measurements"),
    ("ink_medicoes_apagar_explicacao",
     "A próxima medição de cada uma vira o antes novo.",
     "The next measurement of each one becomes the new before."),
]
for pasta, indice in [("base", 2), ("pt-rBR", 1), ("pt", 1)]:
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + pasta + "/strings.xml"
    )
    anterior = None
    for texto in TEXTOS:
        linha = (
            '    <string name="' + texto[0] + '">'
            + texto[indice] + "</string>\n"
        )
        if anterior is None:
            ancora = (
                '    <string name="ink_diagnostico_sem_erros">'
            )
            p = raiz / caminho
            conteudo = p.read_text(encoding="utf-8")
            inicio = conteudo.index(ancora)
            fim = conteudo.index("\n", inicio) + 1
            ancora = conteudo[inicio:fim]
        else:
            ancora = anterior
        editar(caminho, ancora, ancora + linha)
        anterior = linha

# Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-PLANO-2027-MEDICOES-366.md"
doc.parent.mkdir(parents=True, exist_ok=True)
doc.write_text(
    "# Plano 2027: medicoes antes/depois (pacote 366)\n"
    "\n"
    "Item 5 do plano 2027 dele: medir antes de\n"
    "otimizar, guardando o antes pra comparar\n"
    "depois. Ele escolheu emendar a fila em\n"
    "2027-01-02 12:10 enquanto testa a versao\n"
    "nova. O Diagnostico ja existia (81/82,\n"
    "exportar limpo no 352), mas nada media tempo.\n"
    "\n"
    "## O que mede\n"
    "\n"
    "- Toque no episodio (abrirEpisodio) ate a\n"
    "  duracao chegar no player, primeiro sinal\n"
    "  de video; inclui resolver servidor.\n"
    "- Primeira abertura de cada aba principal\n"
    "  na sessao, da composicao ao primeiro\n"
    "  quadro desenhado.\n"
    "- Duracao da rodada de atualizacao da\n"
    "  biblioteca, manual ou automatica, nos\n"
    "  dois lados.\n"
    "\n"
    "## Como guarda\n"
    "\n"
    "Registro local leve (MedicoesDesempenho),\n"
    "so duracoes, sem titulo, sem link e sem\n"
    "rede. Ultimas 20 amostras por chave; a\n"
    "primeira vira o antes congelado e a mediana\n"
    "das ultimas e o agora. O Diagnostico mostra\n"
    "antes, agora, ultima e amostras, o mesmo\n"
    "vai no relatorio copiado/compartilhado/\n"
    "exportado, e apagar comeca um antes novo.\n"
    "Nada liga trabalho sozinho: quem mede e o\n"
    "uso normal dele.\n"
    "\n"
    "## Limites honestos\n"
    "\n"
    "- Aba mede a primeira abertura na sessao;\n"
    "  voltar pra aba ja aberta nao remede.\n"
    "- Play mede pelo caminho dos detalhes;\n"
    "  continuar/historico/downloads abrem o\n"
    "  player sem marcar o toque.\n"
    "- Rodada cancelada tambem registra a\n"
    "  duracao ate cancelar.\n"
    "\n"
    "Fila depois: validacao no aparelho pelo\n"
    "checklist do plano 2027, referencias/Hikari\n"
    "e Windows W1.\n",
    encoding="utf-8",
)

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O Diagnóstico agora mostra medições de desempenho"
if guarda not in texto:
    item = (
        "- " + guarda + ": toque até o vídeo "
        "começar, abertura das abas e atualização "
        "da biblioteca, com o antes guardado pra "
        "comparar depois de otimizar.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Diagnostics now shows performance measurements" not in texto:
    item = (
        "- Diagnostics now shows performance "
        "measurements: tap until the video starts, "
        "tab opening and library updates, with the "
        "before saved to compare after optimizing.\n"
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
if "## INKVERSE pacote 366" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 366\n"
        "- Plano 2027, medicoes antes/depois: registro\n"
        "  local leve (MedicoesDesempenho) do toque ate\n"
        "  o video comecar, da primeira abertura de\n"
        "  cada aba e da rodada de atualizacao dos\n"
        "  dois lados. Primeira medicao vira o antes\n"
        "  congelado; Diagnostico mostra antes, agora\n"
        "  (mediana), ultima e amostras, no relatorio\n"
        "  tambem, com apagar pra comecar antes novo.\n"
        "  Sem rede, sem titulo, nada liga sozinho.\n",
        encoding="utf-8",
    )

print("Pacote 366 aplicado.")
