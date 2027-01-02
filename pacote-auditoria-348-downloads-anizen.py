# Pacote 348 - Downloads igual ao
# AniZen: gerenciador externo, espaco
# antes de baixar, legenda junto do
# episodio e pre-carregar o proximo.
#
# "Proximo" dele de 2027-01-02 02:05,
# continuando a fila registrada do
# AniZen (339): a fatia de downloads.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen,
# LICENSE Apache 2.0, adaptar com
# credito): interruptor de gerenciador
# externo desligado por padrao e app
# preferido entre 1DM/ADM instalados;
# handoff por Intent com nome do
# arquivo e cabecalhos nos extras que
# cada app entende, sem marcar o
# episodio como baixado; espaco livre
# conferido antes com reserva de
# 200 MB (MIN_DISK_SPACE, igual ao
# manga daqui); legendas baixadas
# junto do episodio; pre-carregar o
# proximo resolvendo o servidor dele
# perto do fim, com modos desligado,
# so Wi-Fi e sempre.
#
# Aqui ja existia e nao foi refeito:
# fila com Wi-Fi, madrugada, limite
# de espaco, so carregando, limite de
# velocidade, simultaneos, baixar
# adiantado/proximos 3, apagar depois
# de assistir, exportar episodio,
# espaco usado/livre na tela e legenda
# junto no download interno. Mangá ja
# confere espaco antes do capitulo e
# o leitor ja pre-carrega o proximo
# capitulo; gerenciador externo e
# legenda sao do anime, sem equivalente
# de capitulo em imagens.
#
# Entrou: gerenciador externo nas
# opcoes de Downloads de anime,
# desligado por padrao, com app
# preferido; vale so no baixar manual
# de um episodio, nunca sozinho, em
# lote ou no automatico; HLS avisa e
# nao manda playlist pro app externo;
# nao marca baixado e a legenda nao
# vai junto, dito na tela. Espaco:
# reserva de 200 MB conferida antes
# de enfileirar/comecar e com o
# tamanho conhecido do arquivo;
# abaixo dela a fila aguarda espaco
# sem apagar nada. Legenda junto
# virou opcao ligavel (ligada, como
# ja era) e duplicada nao baixa duas
# vezes. Pre-carregar o proximo nas
# Configuracoes do Player, desligado
# por padrao: perto do fim, tocando e
# fora do anonimo, resolve servidor e
# qualidade do proximo antes da troca,
# sem baixar arquivo, sem marcar
# assistido e sem historico.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 347\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 347 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo, guarda=None):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if guarda is not None and guarda in texto:
        return
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


DOWNLOADS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDownloads.kt"
)
TELA_DOWNLOADS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDownloadsScreen.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDetailsScreen.kt"
)
PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerPreferencias.kt"
)
ACTIVITY = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)
CONFIG = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

# 1) AnimeDownloads: imports do handoff
#    externo, tipo do app gerenciador,
#    reserva de espaco e apps aceitos.
editar(
    DOWNLOADS,
    "import android.content.Context\n",
    "import android.content.ComponentName\n"
    "import android.content.Context\n",
    guarda="import android.content.ComponentName\n",
)
editar(
    DOWNLOADS,
    "import android.content.pm.ServiceInfo\n",
    "import android.content.pm.PackageManager\n"
    "import android.content.pm.ServiceInfo\n",
    guarda="import android.content.pm.PackageManager\n",
)
editar(
    DOWNLOADS,
    "import android.net.NetworkCapabilities\n",
    "import android.net.NetworkCapabilities\n"
    "import android.net.Uri\n",
    guarda="import android.net.Uri\n",
)
editar(
    DOWNLOADS,
    "import android.os.Build\n",
    "import android.os.Build\n"
    "import android.os.Bundle\n",
    guarda="import android.os.Bundle\n",
)
editar(
    DOWNLOADS,
    """// Registro interno: o item público mais o necessário pra baixar
""",
    """// INKVERSE pacote 348: app gerenciador de
// download externo instalado e aceito
// (1DM/ADM, igual ao AniZen), com o nome
// que o aparelho mostra pra ele.
data class GerenciadorExternoDownload(
    val pacote: String,
    val nome: String,
)

// Registro interno: o item público mais o necessário pra baixar
""",
    guarda="data class GerenciadorExternoDownload(",
)
editar(
    DOWNLOADS,
    """    private val HEADERS_IGNORADOS = setOf(
        "range",
        "content-length",
        "host",
        "accept-encoding",
    )
""",
    """    private val HEADERS_IGNORADOS = setOf(
        "range",
        "content-length",
        "host",
        "accept-encoding",
    )

    // INKVERSE pacote 348: reserva de espaco
    // livre conferida antes de baixar, igual
    // ao AniZen e ao manga daqui
    // (MIN_DISK_SPACE de 200 MB). Abaixo
    // dela a fila aguarda espaco em vez de
    // comecar e encher o aparelho.
    private const val RESERVA_ESPACO_BYTES =
        200L * 1024 * 1024

    // INKVERSE pacote 348: gerenciadores
    // externos aceitos, os mesmos do AniZen.
    private val GERENCIADORES_EXTERNOS = linkedMapOf(
        "idm.internet.download.manager" to "1DM",
        "idm.internet.download.manager.plus" to "1DM+",
        "idm.internet.download.manager.adm.lite" to
            "ADM Lite",
        "com.dv.adm" to "ADM",
    )
""",
    guarda="RESERVA_ESPACO_BYTES",
)

# 2) Enfileirar manual pode ir pro
#    gerenciador externo; automatico, lote
#    e atualizacoes continuam internos.
editar(
    DOWNLOADS,
    """        episodioId: Long,
        escolhivel: VideoEscolhivel,
    ): String? {
""",
    """        episodioId: Long,
        escolhivel: VideoEscolhivel,
        // INKVERSE pacote 348: so o baixar
        // manual de um episodio pode ir pro
        // gerenciador externo; automatico,
        // lote e atualizacoes nunca abrem
        // outro app sozinhos.
        manualExterno: Boolean = false,
    ): String? {
""",
    guarda="manualExterno: Boolean = false",
)
editar(
    DOWNLOADS,
    """        val legendasRemotas = video.subtitleTracks
            .filter { it.url.isNotBlank() && !usaServidorLocal(it.url) }
            .map { it.url.trim() to it.lang }
        val estadoInicial = estadoAoEnfileirar(app)
""",
    """        val legendasRemotas = video.subtitleTracks
            .filter { it.url.isNotBlank() && !usaServidorLocal(it.url) }
            .map { it.url.trim() to it.lang }
        // INKVERSE pacote 348: gerenciador
        // externo ligado e baixar manual:
        // manda pro app escolhido e nao entra
        // na fila daqui nem marca baixado.
        if (manualExterno && usarGerenciadorExterno(app)) {
            if (ehHls(url, video.mimeType)) {
                return app.stringResource(
                    MR.strings.ink_gerenciador_externo_hls,
                )
            }
            synchronized(trava) {
                val existente = registros.firstOrNull {
                    it.item.fonteId == fonteId &&
                        it.item.animeUrl == animeUrl &&
                        it.item.episodioUrl == episodioUrl
                }
                if (existente != null) {
                    val item = existente.item
                    val arquivoExiste = item.arquivo
                        ?.let { File(it).exists() } == true
                    when {
                        item.estado ==
                            EstadoDownloadAnime.CONCLUIDO &&
                            arquivoExiste ->
                            return "Este episódio já está baixado."
                        pendente(item) ->
                            return "Este episódio já está na " +
                                "fila de downloads."
                    }
                }
            }
            return enviarGerenciadorExterno348(
                context = app,
                animeTitulo = animeTitulo,
                episodioNome = episodioNome,
                escolhivel = escolhivel,
                url = url,
            )
        }
        val estadoInicial = estadoAoEnfileirar(app)
""",
    guarda="enviarGerenciadorExterno348(",
)
editar(
    DOWNLOADS,
    """        if (estadoInicial ==
            EstadoDownloadAnime.AGUARDANDO_ESPACO
        ) {
            return "Entrou na fila, mas o limite de espaço " +
                "dos downloads foi atingido. Ele só baixa " +
                "quando liberar espaço em Mais, Downloads " +
                "de anime."
        }
""",
    """        if (estadoInicial ==
            EstadoDownloadAnime.AGUARDANDO_ESPACO
        ) {
            // INKVERSE pacote 348: espaco livre
            // abaixo da reserva e limite dos
            // downloads sao motivos diferentes;
            // o aviso diz o motivo de verdade.
            if (espacoLivreInsuficiente(app)) {
                return app.stringResource(
                    MR.strings.ink_espaco_livre_reserva_fila,
                )
            }
            return "Entrou na fila, mas o limite de espaço " +
                "dos downloads foi atingido. Ele só baixa " +
                "quando liberar espaço em Mais, Downloads " +
                "de anime."
        }
""",
    guarda="ink_espaco_livre_reserva_fila",
)

# 3) Preferencias e handoff do gerenciador
#    externo, legenda junto ligavel e
#    conferencia de espaco antes.
editar(
    DOWNLOADS,
    """    fun definirBaixarSoCarregando(
        context: Context,
        valor: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putBoolean("baixar_so_carregando", valor)
            .apply()
        reaplicarCarregando(app)
    }
""",
    """    fun definirBaixarSoCarregando(
        context: Context,
        valor: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putBoolean("baixar_so_carregando", valor)
            .apply()
        reaplicarCarregando(app)
    }

    // INKVERSE pacote 348: gerenciador de
    // download externo igual ao AniZen.
    // Nasce desligado; ligado, so o baixar
    // manual de um episodio vai pro app
    // escolhido, com o link e os cabecalhos
    // que o servidor pede. Nao marca como
    // baixado aqui e a legenda nao vai
    // junto, porque quem baixa e o outro
    // app, na pasta dele.
    fun usarGerenciadorExterno(context: Context): Boolean {
        return prefs(context)
            .getBoolean("usar_gerenciador_externo", false)
    }

    fun definirUsarGerenciadorExterno(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("usar_gerenciador_externo", valor)
            .apply()
    }

    fun pacoteGerenciadorExterno(context: Context): String {
        return prefs(context)
            .getString("pacote_gerenciador_externo", "")
            .orEmpty()
            .takeIf { it in GERENCIADORES_EXTERNOS }
            .orEmpty()
    }

    fun definirPacoteGerenciadorExterno(
        context: Context,
        pacote: String,
    ) {
        prefs(context).edit()
            .putString(
                "pacote_gerenciador_externo",
                pacote.takeIf { it in GERENCIADORES_EXTERNOS }
                    .orEmpty(),
            )
            .apply()
    }

    fun gerenciadoresExternosInstalados(
        context: Context,
    ): List<GerenciadorExternoDownload> {
        val gerenciador = context.applicationContext
            .packageManager
        return GERENCIADORES_EXTERNOS.mapNotNull {
            (pacote, nomePadrao) ->
            try {
                val info = gerenciador.getPackageInfo(pacote, 0)
                val nome = info.applicationInfo?.let { app ->
                    gerenciador.getApplicationLabel(app)
                        .toString()
                } ?: nomePadrao
                GerenciadorExternoDownload(pacote, nome)
            } catch (e: Exception) {
                null
            }
        }
    }

    private fun enviarGerenciadorExterno348(
        context: Context,
        animeTitulo: String,
        episodioNome: String,
        escolhivel: VideoEscolhivel,
        url: String,
    ): String {
        val instalados = gerenciadoresExternosInstalados(context)
        val escolhido = pacoteGerenciadorExterno(context)
        val alvo = instalados.firstOrNull {
            it.pacote == escolhido
        } ?: instalados.firstOrNull()
            ?: return context.stringResource(
                MR.strings.ink_gerenciador_externo_nenhum_app,
            )
        val extensao = extensaoVideo(
            url,
            escolhivel.video.mimeType,
        )
        val nomeBase = listOf(animeTitulo, episodioNome)
            .filter { it.isNotBlank() }
            .joinToString(" - ")
            .filter {
                it.isLetterOrDigit() || it in " ._-()"
            }
            .trim()
            .take(120)
            .ifBlank { "episodio" }
        val nomeArquivo = "$nomeBase.$extensao"
        val cabecalhos = escolhivel.headers.filterKeys {
            it.lowercase() !in HEADERS_IGNORADOS
        }
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(Uri.parse(url), "video/*")
            setPackage(alvo.pacote)
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            putExtra("title", nomeBase)
            putExtra("filename", nomeArquivo)
            putExtra("extra_filename", nomeArquivo)
            if (alvo.pacote.startsWith("com.dv.adm")) {
                val pacoteCabecalhos = Bundle()
                cabecalhos.forEach { (nome, valor) ->
                    pacoteCabecalhos.putString(
                        nome,
                        valor.replace("http", "h_ttp"),
                    )
                }
                putExtra(
                    "com.dv.get.ACTION_LIST_ADD",
                    "$url<info>$nomeArquivo",
                )
                putExtra(
                    "android.media.intent.extra.HTTP_HEADERS",
                    pacoteCabecalhos,
                )
            } else {
                val pacoteCabecalhos = Bundle()
                cabecalhos.forEach { (nome, valor) ->
                    pacoteCabecalhos.putString(nome, valor)
                }
                putExtra("extra_headers", pacoteCabecalhos)
                putExtra(
                    "android.media.intent.extra.HTTP_HEADERS",
                    pacoteCabecalhos,
                )
                putExtra(
                    "headers",
                    cabecalhos.map { (nome, valor) ->
                        "$nome: $valor"
                    }.toTypedArray(),
                )
            }
        }
        // Igual ao AniZen: procura a tela de
        // adicionar download do app pra nao
        // cair no seletor generico.
        runCatching {
            val opcoes = context.packageManager
                .queryIntentActivities(
                    intent,
                    PackageManager.MATCH_DEFAULT_ONLY,
                )
            val melhor = opcoes.firstOrNull {
                it.activityInfo.name.contains(
                    "Editor",
                    ignoreCase = true,
                )
            } ?: opcoes.firstOrNull {
                it.activityInfo.name.contains(
                    "Add",
                    ignoreCase = true,
                )
            } ?: opcoes.firstOrNull {
                it.activityInfo.name.contains(
                    "Download",
                    ignoreCase = true,
                )
            } ?: opcoes.firstOrNull()
            if (melhor != null) {
                intent.component = ComponentName(
                    melhor.activityInfo.packageName,
                    melhor.activityInfo.name,
                )
            }
        }
        val abriu = try {
            context.startActivity(intent)
            true
        } catch (e: Exception) {
            intent.component = null
            try {
                context.startActivity(intent)
                true
            } catch (e2: Exception) {
                false
            }
        }
        return if (abriu) {
            context.stringResource(
                MR.strings.ink_gerenciador_externo_enviado,
            )
        } else {
            context.stringResource(
                MR.strings.ink_gerenciador_externo_falhou,
            )
        }
    }

    // INKVERSE pacote 348: legenda junto do
    // episodio no download interno, como ja
    // era, agora ligavel. Ligada por padrao
    // pra nao mudar quem ja baixava com
    // legenda; desligada, so o video baixa.
    fun baixarLegendasJunto(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_legendas_junto", true)
    }

    fun definirBaixarLegendasJunto(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("baixar_legendas_junto", valor)
            .apply()
    }

    // INKVERSE pacote 348: espaco livre
    // abaixo do necessario mais a reserva
    // de 200 MB. Sem leitura do aparelho,
    // nao trava o download.
    fun espacoLivreInsuficiente(
        context: Context,
        necessarioBytes: Long = 0L,
    ): Boolean {
        return try {
            val livre = StatFs(
                pastaBase(context.applicationContext)
                    .absolutePath,
            ).availableBytes
            livre < necessarioBytes + RESERVA_ESPACO_BYTES
        } catch (e: Exception) {
            false
        }
    }

    // Limite dos downloads ou espaco livre
    // abaixo da reserva: nos dois casos a
    // fila aguarda espaco, sem apagar nada.
    private fun espacoAguardando(context: Context): Boolean {
        return limiteEspacoAtingido(context) ||
            espacoLivreInsuficiente(context)
    }
""",
    guarda="fun usarGerenciadorExterno(",
)

# 4) Espaco conferido antes em todo
#    caminho da fila, nao so no meio.
editar(
    DOWNLOADS,
    """            !limiteEspacoAtingido(context) &&
            (
                !baixarSoCarregando(context) ||
""",
    """            !espacoAguardando(context) &&
            (
                !baixarSoCarregando(context) ||
""",
    guarda="!espacoAguardando(context) &&",
)
editar(
    DOWNLOADS,
    """        val atingido = limiteEspacoAtingido(app)
""",
    """        val atingido = espacoAguardando(app)
""",
    guarda="val atingido = espacoAguardando(app)",
)
editar(
    DOWNLOADS,
    """                    reaplicarLimiteEspaco(app)
                    if (limiteEspacoAtingido(app)) {
                        break
                    }
""",
    """                    reaplicarLimiteEspaco(app)
                    if (espacoAguardando(app)) {
                        break
                    }
""",
    guarda="if (espacoAguardando(app)) {",
)
editar(
    DOWNLOADS,
    """    private suspend fun baixarUm(context: Context, registro: RegistroDownload) {
        val id = registro.item.id
        synchronized(trava) { idsBaixando += id }
""",
    """    private suspend fun baixarUm(context: Context, registro: RegistroDownload) {
        val id = registro.item.id
        // INKVERSE pacote 348: confere o
        // espaco antes de comecar; abaixo da
        // reserva aguarda espaco sem gastar
        // rede nem apagar parcial.
        if (espacoLivreInsuficiente(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            return
        }
        synchronized(trava) { idsBaixando += id }
""",
    guarda="confere o\n        // espaco antes de comecar",
)
editar(
    DOWNLOADS,
    """            if (total > 0) {
                val falta = total - inicio
                if (falta > espacoLivreBytes(context)) {
                    throw ErroDownloadException(
                        "Espaço livre insuficiente para baixar este " +
                            "episódio. Libere espaço e tente de novo.",
                    )
                }
            }
""",
    """            if (total > 0) {
                val falta = total - inicio
                // INKVERSE pacote 348: tamanho
                // conhecido entra na conta com a
                // reserva, igual ao AniZen, antes
                // de baixar o primeiro pedaco.
                if (espacoLivreInsuficiente(context, falta)) {
                    throw ErroDownloadException(
                        context.stringResource(
                            MR.strings
                                .ink_espaco_livre_insuficiente_episodio,
                        ),
                    )
                }
            }
""",
    guarda="ink_espaco_livre_insuficiente_episodio",
)
editar(
    DOWNLOADS,
    """        if (limiteEspacoAtingido(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
""",
    """        if (espacoAguardando(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
""",
    guarda="if (espacoAguardando(context)) {",
)
editar(
    DOWNLOADS,
    """        if (livre < 2L * 1024 * 1024) {
            throw ErroDownloadException(
                "O espaço livre acabou durante o download. " +
                    "Libere espaço e tente de novo para continuar.",
            )
        }
""",
    """        if (livre < RESERVA_ESPACO_BYTES) {
            throw ErroDownloadException(
                context.stringResource(
                    MR.strings.ink_espaco_livre_acabou_download,
                ),
            )
        }
""",
    guarda="ink_espaco_livre_acabou_download",
)
editar(
    DOWNLOADS,
    """            limiteEspacoAtingido(context) ->
                EstadoDownloadAnime.AGUARDANDO_ESPACO
""",
    """            espacoAguardando(context) ->
                EstadoDownloadAnime.AGUARDANDO_ESPACO
""",
    guarda="espacoAguardando(context) ->",
)
editar(
    DOWNLOADS,
    "    private fun emWifiOuCabo(context: Context): Boolean {\n",
    "    fun emWifiOuCabo(context: Context): Boolean {\n",
    guarda="    fun emWifiOuCabo(context: Context): Boolean {",
)

# 5) Legenda junto: opcao vale e a mesma
#    legenda nao baixa duas vezes.
editar(
    DOWNLOADS,
    """    ): List<Pair<String, String>> {
        val pasta = pastaItem(context, registro.item.id).apply { mkdirs() }
        val resultado = mutableListOf<Pair<String, String>>()
        registro.legendasRemotas.forEachIndexed { indice, (url, idioma) ->
""",
    """    ): List<Pair<String, String>> {
        // INKVERSE pacote 348: opcao desligada,
        // so o video baixa; ligada, legenda
        // repetida da fonte baixa uma vez so.
        if (!baixarLegendasJunto(context)) {
            return emptyList()
        }
        val pasta = pastaItem(context, registro.item.id).apply { mkdirs() }
        val resultado = mutableListOf<Pair<String, String>>()
        registro.legendasRemotas
            .distinctBy { it.first }
            .forEachIndexed { indice, (url, idioma) ->
""",
    guarda="legenda\n        // repetida da fonte baixa uma vez so",
)

# 6) Tela de Downloads: gerenciador
#    externo, app preferido e legenda
#    junto nas opcoes que ja existem.
editar(
    TELA_DOWNLOADS,
    """    var baixarSoCarregando by remember {
        mutableStateOf(false)
    }
""",
    """    var baixarSoCarregando by remember {
        mutableStateOf(false)
    }
    // INKVERSE pacote 348: gerenciador
    // externo, app preferido e legenda
    // junto nas opcoes de Downloads.
    var usarGerenciadorExterno by remember {
        mutableStateOf(false)
    }
    var pacoteGerenciadorExterno by remember {
        mutableStateOf("")
    }
    var gerenciadoresExternos by remember {
        mutableStateOf<List<GerenciadorExternoDownload>>(
            emptyList(),
        )
    }
    var baixarLegendasJunto by remember {
        mutableStateOf(true)
    }
""",
    guarda="var usarGerenciadorExterno by remember",
)
editar(
    TELA_DOWNLOADS,
    """        baixarSoCarregando = runCatching {
            AnimeDownloads.baixarSoCarregando(context)
        }.getOrDefault(false)
""",
    """        baixarSoCarregando = runCatching {
            AnimeDownloads.baixarSoCarregando(context)
        }.getOrDefault(false)
        usarGerenciadorExterno = runCatching {
            AnimeDownloads.usarGerenciadorExterno(context)
        }.getOrDefault(false)
        pacoteGerenciadorExterno = runCatching {
            AnimeDownloads.pacoteGerenciadorExterno(context)
        }.getOrDefault("")
        gerenciadoresExternos = withContext(Dispatchers.IO) {
            runCatching {
                AnimeDownloads
                    .gerenciadoresExternosInstalados(context)
            }.getOrDefault(emptyList())
        }
        baixarLegendasJunto = runCatching {
            AnimeDownloads.baixarLegendasJunto(context)
        }.getOrDefault(true)
""",
    guarda="gerenciadoresExternos = withContext(Dispatchers.IO)",
)
editar(
    TELA_DOWNLOADS,
    """            // INKVERSE pacote 162 (item 41 do PDF):
            // contador de dados moveis (hoje, este mes
""",
    """            // INKVERSE pacote 348: gerenciador
            // externo igual ao AniZen, desligado
            // por padrao; app preferido entre os
            // instalados e legenda junto ligavel.
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_gerenciador_externo_download,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_gerenciador_externo_sub,
                ),
                marcado = usarGerenciadorExterno,
                onMudar = { valor ->
                    usarGerenciadorExterno = valor
                    AnimeDownloads
                        .definirUsarGerenciadorExterno(
                            context,
                            valor,
                        )
                },
            )
            if (usarGerenciadorExterno) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            val opcoes = listOf("") +
                                gerenciadoresExternos.map {
                                    it.pacote
                                }
                            val indice = opcoes.indexOf(
                                pacoteGerenciadorExterno,
                            ).takeIf { it >= 0 } ?: 0
                            val proximo = opcoes[
                                (indice + 1) % opcoes.size
                            ]
                            pacoteGerenciadorExterno = proximo
                            AnimeDownloads
                                .definirPacoteGerenciadorExterno(
                                    context,
                                    proximo,
                                )
                        }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_app_gerenciador_externo,
                            ),
                            style = MaterialTheme
                                .typography.bodyLarge,
                        )
                        Text(
                            text = if (
                                gerenciadoresExternos.isEmpty()
                            ) {
                                stringResource(
                                    MR.strings
                                        .ink_gerenciador_externo_nenhum_sub,
                                )
                            } else {
                                val nome = gerenciadoresExternos
                                    .firstOrNull {
                                        it.pacote ==
                                            pacoteGerenciadorExterno
                                    }?.nome ?: stringResource(
                                    MR.strings.ink_automatico_padrao,
                                )
                                nome + " • " + stringResource(
                                    MR.strings.ink_toque_pra_mudar,
                                )
                            },
                            style = MaterialTheme
                                .typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            }
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_baixar_legendas_junto,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_baixar_legendas_junto_sub,
                ),
                marcado = baixarLegendasJunto,
                onMudar = { valor ->
                    baixarLegendasJunto = valor
                    AnimeDownloads.definirBaixarLegendasJunto(
                        context,
                        valor,
                    )
                },
            )
            // INKVERSE pacote 162 (item 41 do PDF):
            // contador de dados moveis (hoje, este mes
""",
    guarda="ink_gerenciador_externo_download",
)

# 7) Detalhes: so o baixar manual de um
#    episodio pode ir pro externo.
editar(
    DETALHES,
    """    fun enfileirarEpisodio(
        episodio: SEpisode,
        escolhivel: VideoEscolhivel,
        lembrar: Boolean = true,
    ): String? {
""",
    """    fun enfileirarEpisodio(
        episodio: SEpisode,
        escolhivel: VideoEscolhivel,
        lembrar: Boolean = true,
        // INKVERSE pacote 348: so a folha de
        // baixar um episodio passa true; lote
        // continua na fila interna.
        externoSeLigado: Boolean = false,
    ): String? {
""",
    guarda="externoSeLigado: Boolean = false",
)
editar(
    DETALHES,
    """                episodioId = episodiosSalvos[episodio.url]?.id ?: -1L,
                escolhivel = escolhivel,
            )
""",
    """                episodioId = episodiosSalvos[episodio.url]?.id ?: -1L,
                escolhivel = escolhivel,
                manualExterno = externoSeLigado,
            )
""",
    guarda="manualExterno = externoSeLigado",
)
editar(
    DETALHES,
    """                                                        val erro =
                                                            enfileirarEpisodio(
                                                                episodio,
                                                                escolhivel,
                                                            )
""",
    """                                                        val erro =
                                                            enfileirarEpisodio(
                                                                episodio,
                                                                escolhivel,
                                                                externoSeLigado = true,
                                                            )
""",
    guarda="externoSeLigado = true",
)

# 8) Pre-carregar o proximo: preferencia
#    desligada por padrao, modos iguais
#    aos do AniZen.
editar(
    PREFS,
    """    val mostrarBotaoHq: Boolean = true,
    val mostrarBotaoTransmitir: Boolean = true,
)
""",
    """    val mostrarBotaoHq: Boolean = true,
    val mostrarBotaoTransmitir: Boolean = true,
    // INKVERSE pacote 348: pre-carregar o
    // proximo episodio igual ao AniZen.
    // 0 = desligado (padrao), 1 = so no
    // Wi-Fi, 2 = sempre. Perto do fim,
    // resolve servidor e qualidade do
    // proximo antes da troca, sem baixar
    // arquivo nem marcar assistido.
    val preCarregarProximoModo: Int = 0,
)
""",
    guarda="val preCarregarProximoModo: Int = 0",
)
editar(
    PREFS,
    """            mostrarBotaoTransmitir = guardado.getBoolean(
                "mostrar_botao_transmitir",
                true,
            ),
        )
""",
    """            mostrarBotaoTransmitir = guardado.getBoolean(
                "mostrar_botao_transmitir",
                true,
            ),
            preCarregarProximoModo = guardado.getInt(
                "pre_carregar_proximo_modo",
                0,
            ).takeIf { it in MODOS_PRE_CARREGAR_PROXIMO }
                ?: 0,
        )
""",
    guarda="preCarregarProximoModo = guardado.getInt(",
)
editar(
    PREFS,
    """    fun prefPreloadSeg(context: Context): Preference<Int> {
        return prefInteiro(context, "preload_seg", 0)
    }
""",
    """    fun prefPreloadSeg(context: Context): Preference<Int> {
        return prefInteiro(context, "preload_seg", 0)
    }

    // INKVERSE pacote 348.
    fun prefPreCarregarProximoModo(
        context: Context,
    ): Preference<Int> {
        return prefInteiro(
            context,
            "pre_carregar_proximo_modo",
            0,
        )
    }
""",
    guarda="fun prefPreCarregarProximoModo(",
)
editar(
    PREFS,
    """    private val PRELOADS_SEG = setOf(0, 30, 60, 120)
""",
    """    private val PRELOADS_SEG = setOf(0, 30, 60, 120)
    private val MODOS_PRE_CARREGAR_PROXIMO = setOf(0, 1, 2)
""",
    guarda="private val MODOS_PRE_CARREGAR_PROXIMO",
)
editar(
    CONFIG,
    """                        title = stringResource(MR.strings.ink_pre_carregar_a_frente),
                        subtitle = stringResource(MR.strings.ink_baixar_a_frente_pra_nao_travar),
                    ),
""",
    """                        title = stringResource(MR.strings.ink_pre_carregar_a_frente),
                        subtitle = stringResource(MR.strings.ink_baixar_a_frente_pra_nao_travar),
                    ),
                    // INKVERSE pacote 348:
                    // pre-carregar o proximo
                    // episodio, desligado por
                    // padrao, igual ao AniZen.
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefPreCarregarProximoModo(context),
                        entries = mapOf(
                            0 to stringResource(
                                MR.strings.ink_desligado_padrao,
                            ),
                            1 to stringResource(
                                MR.strings.ink_somente_wifi,
                            ),
                            2 to stringResource(
                                MR.strings.ink_sempre,
                            ),
                        ),
                        title = stringResource(
                            MR.strings
                                .ink_pre_carregar_proximo_episodio,
                        ),
                        subtitle = stringResource(
                            MR.strings
                                .ink_pre_carregar_proximo_sub,
                        ),
                    ),
""",
    guarda="prefPreCarregarProximoModo(context)",
)

# 9) Player: perto do fim resolve o
#    proximo e a troca usa o resolvido.
editar(
    ACTIVITY,
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\n",
    guarda="import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads\n",
)
editar(
    ACTIVITY,
    """    var trocandoEpisodio by remember { mutableStateOf(false) }
    var erroTroca by remember { mutableStateOf<String?>(null) }
""",
    """    var trocandoEpisodio by remember { mutableStateOf(false) }
    var erroTroca by remember { mutableStateOf<String?>(null) }
    // INKVERSE pacote 348: proximo episodio
    // ja resolvido perto do fim, com a hora
    // em que resolveu. So servidor e
    // qualidade prontos: nada baixa, nada
    // marca assistido e nada vai pro
    // historico antes da troca.
    var proximoPreCarregado348 by remember(uri) {
        mutableStateOf<Pair<Long, VideoEscolhivel>?>(null)
    }
    var preCarregadoEm348 by remember(uri) {
        mutableLongStateOf(0L)
    }
""",
    guarda="proximoPreCarregado348",
)
editar(
    ACTIVITY,
    """    val proximoEpisodio: EpisodioSalvo? =
        if (indiceAtual >= 0 && indiceAtual < episodiosLista.lastIndex) {
            episodiosLista[indiceAtual + 1]
        } else {
            null
        }
""",
    """    val proximoEpisodio: EpisodioSalvo? =
        if (indiceAtual >= 0 && indiceAtual < episodiosLista.lastIndex) {
            episodiosLista[indiceAtual + 1]
        } else {
            null
        }

    // INKVERSE pacote 348: pre-carregar o
    // proximo episodio igual ao AniZen,
    // desligado por padrao. Nos ultimos
    // 90 segundos, tocando e fora do modo
    // anonimo, resolve servidor e qualidade
    // do proximo em segundo plano pra troca
    // entrar sem esperar a fonte. So no
    // Wi-Fi respeita a rede sem limite.
    // Falha fica silenciosa e a troca resolve
    // do jeito de sempre.
    val pertoDoFim348 = duracaoMs > 0 &&
        posicaoMs >= duracaoMs - 90_000L
    LaunchedEffect(
        pertoDoFim348,
        proximoEpisodio?.id,
        pausado,
        modoAnonimo,
    ) {
        val proximo = proximoEpisodio
            ?: return@LaunchedEffect
        val urlAnime = animeUrl
        if (!pertoDoFim348 || pausado || modoAnonimo ||
            destruido || trocandoEpisodio ||
            urlAnime.isNullOrBlank()
        ) {
            return@LaunchedEffect
        }
        val modo = configPlayer.preCarregarProximoModo
        if (modo == 0) return@LaunchedEffect
        if (modo == 1 &&
            !AnimeDownloads.emWifiOuCabo(context)
        ) {
            return@LaunchedEffect
        }
        if (proximoPreCarregado348?.first == proximo.id &&
            System.currentTimeMillis() - preCarregadoEm348 <
            600_000L
        ) {
            return@LaunchedEffect
        }
        try {
            val escolhido = withContext(Dispatchers.IO) {
                resolverEpisodioVizinho(
                    context = context,
                    fonteId = fonteId,
                    animeUrl = urlAnime,
                    animeTitulo = animeTitulo.orEmpty(),
                    episodio = proximo,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida =
                    qualidadeEfetivaPelaInternet(
                        context = context,
                        qualidadeManual = qualidadePreferida,
                        qualidadePadrao =
                        configPlayer.qualidadePreferidaPadrao
                            .takeIf { it > 0 },
                    ),
                )
            }
            if (!destruido && escolhido != null) {
                proximoPreCarregado348 =
                    proximo.id to escolhido
                preCarregadoEm348 =
                    System.currentTimeMillis()
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Pre-carregar e so adiantar a
            // resolucao: erro aqui nunca aparece
            // nem trava o episodio tocando.
        }
    }
""",
    guarda="val pertoDoFim348",
)
editar(
    ACTIVITY,
    """        escopoTroca.launch {
            try {
                val escolhido = resolverEpisodioVizinho(
""",
    """        escopoTroca.launch {
            try {
                // INKVERSE pacote 348: proximo ja
                // resolvido perto do fim entra
                // direto; velho ou de outro
                // episodio, resolve como sempre.
                val preCarregado = proximoPreCarregado348
                    ?.takeIf {
                        it.first == vizinho.id &&
                            System.currentTimeMillis() -
                            preCarregadoEm348 in 0L..600_000L
                    }?.second
                val escolhido = preCarregado
                    ?: resolverEpisodioVizinho(
""",
    guarda="val preCarregado = proximoPreCarregado348",
)

# 10) Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        (
            "ink_gerenciador_externo_download",
            "External download manager",
        ),
        (
            "ink_gerenciador_externo_sub",
            "Manual episode downloads go to 1DM or ADM. "
            "The episode is not marked as downloaded here "
            "and subtitles do not go with it",
        ),
        (
            "ink_app_gerenciador_externo",
            "External manager app",
        ),
        (
            "ink_gerenciador_externo_nenhum_sub",
            "No 1DM or ADM installed on this device",
        ),
        ("ink_toque_pra_mudar", "Tap to change"),
        (
            "ink_baixar_legendas_junto",
            "Download subtitles with the episode",
        ),
        (
            "ink_baixar_legendas_junto_sub",
            "Subtitles from the source are saved with the "
            "internal download for offline playback",
        ),
        (
            "ink_gerenciador_externo_enviado",
            "Sent to the external manager. It downloads "
            "outside INKVERSE, so here it is not marked "
            "as downloaded and subtitles do not go with it.",
        ),
        (
            "ink_gerenciador_externo_nenhum_app",
            "No external manager found. Install 1DM or ADM, "
            "or turn the external manager off in Downloads.",
        ),
        (
            "ink_gerenciador_externo_hls",
            "The external manager cannot download this "
            "episode in HLS (.m3u8). Choose a direct server "
            "or turn the external manager off in Downloads.",
        ),
        (
            "ink_gerenciador_externo_falhou",
            "Could not open the external manager. "
            "Try again or turn it off in Downloads.",
        ),
        (
            "ink_espaco_livre_reserva_fila",
            "It entered the queue, but free space is below "
            "the 200 MB reserve. It only downloads after "
            "you free up space.",
        ),
        (
            "ink_espaco_livre_insuficiente_episodio",
            "Not enough free space to download this "
            "episode while keeping the 200 MB reserve. "
            "Free up space and try again.",
        ),
        (
            "ink_espaco_livre_acabou_download",
            "Free space reached the 200 MB reserve during "
            "the download. Free up space and try again "
            "to continue.",
        ),
        (
            "ink_pre_carregar_proximo_episodio",
            "Preload next episode",
        ),
        (
            "ink_pre_carregar_proximo_sub",
            "Near the end, prepares the next episode "
            "server and quality so switching starts "
            "faster. Nothing is downloaded",
        ),
        ("ink_somente_wifi", "Wi-Fi only"),
        ("ink_sempre", "Always"),
    ],
    "pt-rBR": [
        (
            "ink_gerenciador_externo_download",
            "Gerenciador de download externo",
        ),
        (
            "ink_gerenciador_externo_sub",
            "Baixar um episódio na mão vai pro 1DM ou ADM. "
            "Aqui não marca como baixado e a legenda não "
            "vai junto",
        ),
        (
            "ink_app_gerenciador_externo",
            "App do gerenciador externo",
        ),
        (
            "ink_gerenciador_externo_nenhum_sub",
            "Nenhum 1DM ou ADM instalado neste aparelho",
        ),
        ("ink_toque_pra_mudar", "Toque pra mudar"),
        (
            "ink_baixar_legendas_junto",
            "Baixar legendas junto do episódio",
        ),
        (
            "ink_baixar_legendas_junto_sub",
            "As legendas da fonte ficam salvas com o "
            "download interno pra assistir sem internet",
        ),
        (
            "ink_gerenciador_externo_enviado",
            "Enviado pro gerenciador externo. Ele baixa "
            "fora do INKVERSE, então aqui não marca como "
            "baixado e a legenda não vai junto.",
        ),
        (
            "ink_gerenciador_externo_nenhum_app",
            "Nenhum gerenciador externo encontrado. "
            "Instale o 1DM ou o ADM, ou desligue o "
            "gerenciador externo em Downloads.",
        ),
        (
            "ink_gerenciador_externo_hls",
            "O gerenciador externo não baixa este "
            "episódio em HLS (.m3u8). Escolha um servidor "
            "direto ou desligue o gerenciador externo "
            "em Downloads.",
        ),
        (
            "ink_gerenciador_externo_falhou",
            "Não deu pra abrir o gerenciador externo. "
            "Tente de novo ou desligue em Downloads.",
        ),
        (
            "ink_espaco_livre_reserva_fila",
            "Entrou na fila, mas o espaço livre está "
            "abaixo da reserva de 200 MB. Ele só baixa "
            "quando liberar espaço.",
        ),
        (
            "ink_espaco_livre_insuficiente_episodio",
            "Espaço livre insuficiente pra baixar este "
            "episódio mantendo a reserva de 200 MB. "
            "Libere espaço e tente de novo.",
        ),
        (
            "ink_espaco_livre_acabou_download",
            "O espaço livre chegou na reserva de 200 MB "
            "durante o download. Libere espaço e tente "
            "de novo para continuar.",
        ),
        (
            "ink_pre_carregar_proximo_episodio",
            "Pré-carregar o próximo episódio",
        ),
        (
            "ink_pre_carregar_proximo_sub",
            "Perto do fim, prepara servidor e qualidade "
            "do próximo pra troca entrar mais rápido. "
            "Nada é baixado",
        ),
        ("ink_somente_wifi", "Somente Wi-Fi"),
        ("ink_sempre", "Sempre"),
    ],
    "pt": [
        (
            "ink_gerenciador_externo_download",
            "Gestor de transferências externo",
        ),
        (
            "ink_gerenciador_externo_sub",
            "Transferir um episódio manualmente vai para "
            "o 1DM ou ADM. Aqui não fica marcado como "
            "transferido e a legenda não vai junto",
        ),
        (
            "ink_app_gerenciador_externo",
            "Aplicação do gestor externo",
        ),
        (
            "ink_gerenciador_externo_nenhum_sub",
            "Nenhum 1DM ou ADM instalado neste aparelho",
        ),
        ("ink_toque_pra_mudar", "Toque para mudar"),
        (
            "ink_baixar_legendas_junto",
            "Transferir legendas com o episódio",
        ),
        (
            "ink_baixar_legendas_junto_sub",
            "As legendas da fonte ficam guardadas com a "
            "transferência interna para ver sem internet",
        ),
        (
            "ink_gerenciador_externo_enviado",
            "Enviado para o gestor externo. Ele transfere "
            "fora do INKVERSE, por isso aqui não fica "
            "marcado como transferido e a legenda não "
            "vai junto.",
        ),
        (
            "ink_gerenciador_externo_nenhum_app",
            "Nenhum gestor externo encontrado. Instale o "
            "1DM ou o ADM, ou desligue o gestor externo "
            "em Transferências.",
        ),
        (
            "ink_gerenciador_externo_hls",
            "O gestor externo não transfere este episódio "
            "em HLS (.m3u8). Escolha um servidor direto "
            "ou desligue o gestor externo em "
            "Transferências.",
        ),
        (
            "ink_gerenciador_externo_falhou",
            "Não foi possível abrir o gestor externo. "
            "Tente de novo ou desligue em Transferências.",
        ),
        (
            "ink_espaco_livre_reserva_fila",
            "Entrou na fila, mas o espaço livre está "
            "abaixo da reserva de 200 MB. Só transfere "
            "quando libertar espaço.",
        ),
        (
            "ink_espaco_livre_insuficiente_episodio",
            "Espaço livre insuficiente para transferir "
            "este episódio mantendo a reserva de 200 MB. "
            "Liberte espaço e tente de novo.",
        ),
        (
            "ink_espaco_livre_acabou_download",
            "O espaço livre chegou à reserva de 200 MB "
            "durante a transferência. Liberte espaço e "
            "tente de novo para continuar.",
        ),
        (
            "ink_pre_carregar_proximo_episodio",
            "Pré-carregar o episódio seguinte",
        ),
        (
            "ink_pre_carregar_proximo_sub",
            "Perto do fim, prepara servidor e qualidade "
            "do seguinte para a troca entrar mais rápido. "
            "Nada é transferido",
        ),
        ("ink_somente_wifi", "Apenas Wi-Fi"),
        ("ink_sempre", "Sempre"),
    ],
}
ANCORAS_TEXTO = {
    "base": '    <string name="ink_baixar_so_carregando">Download only while charging</string>\n',
    "pt-rBR": '    <string name="ink_baixar_so_carregando">Baixar só carregando</string>\n',
    "pt": '    <string name="ink_baixar_so_carregando">Baixar só carregando</string>\n',
}
for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    ancora = ANCORAS_TEXTO[idioma]
    for nome, valor in textos:
        linha = (
            '    <string name="' + nome + '">' + valor + "</string>\n"
        )
        editar(
            caminho,
            ancora,
            ancora + linha,
            guarda='name="' + nome + '"',
        )
        ancora = linha

# 11) Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-DOWNLOADS-ANIZEN-348.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 348 - Downloads igual ao AniZen\n"
        "\n"
        "Proximo dele de 2027-01-02, continuando a fila\n"
        "registrada do AniZen (339): gerenciador de\n"
        "download externo, espaco antes de baixar,\n"
        "legenda junto do episodio e pre-carregar o\n"
        "proximo. AniZen conferido no repositorio\n"
        "(Apache 2.0, credito): interruptor desligado\n"
        "por padrao e app preferido entre 1DM/ADM\n"
        "instalados; handoff por Intent com nome do\n"
        "arquivo e cabecalhos nos extras de cada app,\n"
        "sem marcar baixado; reserva de 200 MB antes\n"
        "de baixar; legendas junto do episodio;\n"
        "pre-carregar resolvendo o proximo perto do\n"
        "fim, com modos desligado, so Wi-Fi e sempre.\n"
        "\n"
        "Ja existia aqui e nao foi refeito: fila com\n"
        "Wi-Fi, madrugada, limite de espaco, so\n"
        "carregando, velocidade, simultaneos, baixar\n"
        "adiantado/proximos 3, apagar depois de\n"
        "assistir, exportar episodio, espaco na tela\n"
        "e legenda junto no download interno. Manga\n"
        "ja confere espaco antes do capitulo e o\n"
        "leitor ja pre-carrega o proximo capitulo;\n"
        "gerenciador externo e legenda sao do anime.\n"
        "\n"
        "Entrou: gerenciador externo nas opcoes de\n"
        "Downloads de anime, desligado por padrao,\n"
        "com app preferido; vale so no baixar manual\n"
        "de um episodio, nunca sozinho, em lote ou no\n"
        "automatico; HLS avisa em vez de mandar a\n"
        "playlist pro app externo; nao marca baixado\n"
        "e a legenda nao vai junto, dito na tela.\n"
        "Espaco: reserva de 200 MB conferida antes\n"
        "de enfileirar/comecar e com o tamanho\n"
        "conhecido; abaixo dela a fila aguarda espaco\n"
        "sem apagar nada e o aviso diz o motivo.\n"
        "Legenda junto virou opcao ligavel, ligada\n"
        "como ja era, sem baixar repetida. Pre-\n"
        "carregar o proximo nas Configuracoes do\n"
        "Player, desligado por padrao: nos ultimos\n"
        "90 segundos, tocando e fora do anonimo,\n"
        "resolve servidor e qualidade do proximo\n"
        "antes da troca, sem baixar arquivo, sem\n"
        "marcar assistido e sem historico; resolvido\n"
        "velho ou de outro episodio nao vale. Textos\n"
        "novos nos tres idiomas. Nada automatico\n"
        "nasce ligado e nenhum download comeca sem\n"
        "ele pedir.\n"
        "\n"
        "Fila do AniZen que ainda falta: reordenar\n"
        "botoes do player por regiao igual ao editor\n"
        "dele; estilos de container por aba e vidro\n"
        "fosco; estatisticas de habito, exportar\n"
        "diagnostico e distribuicao de notas. Fora:\n"
        "cor pela capa, assistente de IA,\n"
        "sincronizacao retirada por ele e Discord\n"
        "sem conta no app.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 348" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 348\n"
        "- Downloads igual ao AniZen: gerenciador\n"
        "  externo, espaco antes de baixar,\n"
        "  legenda junto do episodio e pre-\n"
        "  carregar o proximo, proximo dele de\n"
        "  2027-01-02 continuando a fila do\n"
        "  AniZen (339). AniZen conferido\n"
        "  (Apache 2.0, credito): 1DM/ADM com\n"
        "  app preferido e handoff sem marcar\n"
        "  baixado, reserva de 200 MB, legenda\n"
        "  junto e pre-carregar com modos.\n"
        "  Aqui ja tinha fila completa, limite\n"
        "  de espaco, exportar e legenda junto\n"
        "  no interno; manga ja confere espaco\n"
        "  e pre-carrega capitulo. Entrou:\n"
        "  externo desligado por padrao so no\n"
        "  baixar manual, HLS avisado, legenda\n"
        "  nao vai junto dito na tela; reserva\n"
        "  de 200 MB antes de enfileirar e\n"
        "  comecar, fila aguardando sem apagar;\n"
        "  legenda junto ligavel sem repetida;\n"
        "  pre-carregar proximo desligado por\n"
        "  padrao resolvendo servidor e\n"
        "  qualidade perto do fim, sem baixar\n"
        "  arquivo nem marcar assistido.\n"
        "  Textos novos nos tres idiomas.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Downloads de anime ganhou gerenciador externo"
if guarda not in texto:
    item = (
        "- " + guarda + " opcional (1DM ou ADM, desligado "
        "por padrão, só quando você baixa um episódio na "
        "mão), conferência de espaço antes de baixar com "
        "reserva de 200 MB, opção de baixar as legendas "
        "junto do episódio e pré-carregar o próximo "
        "episódio perto do fim, desligado por padrão, "
        "pra troca entrar mais rápido sem baixar nada.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Anime downloads gained an optional external manager" not in texto:
    item = (
        "- Anime downloads gained an optional external manager "
        "(1DM or ADM, off by default, only when you "
        "download an episode manually), a free-space check "
        "before downloading with a 200 MB reserve, an "
        "option to download subtitles with the episode, "
        "and preload next episode near the end, off by "
        "default, so switching starts faster without "
        "downloading anything.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 348 aplicado.")
