package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.pm.PackageManager
import androidx.core.content.pm.PackageInfoCompat
import dalvik.system.DexClassLoader
import dalvik.system.PathClassLoader
import eu.kanade.tachiyomi.animesource.AnimeSource
import eu.kanade.tachiyomi.animesource.AnimeSourceFactory
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.torrentServer.TorrentServerApi
import eu.kanade.tachiyomi.torrentutils.model.DeadTorrentException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout

/*
 * INKVERSE - Carregador de extensões de anime (fase 2b).
 *
 * Reconhece as extensões de anime instaladas pelo usuário (feature
 * `tachiyomi.animeextension`, dos repositórios que ele cadastrou),
 * instancia as fontes delas e guarda tudo em memória. Compatibilidade
 * genérica com o formato de extensão do Aniyomi/AniZen (lib 12 a 17);
 * nenhum site específico é implementado aqui e nenhuma fonte vem
 * embutida. Adaptado do loader do AniZen (Apache 2.0), com a diferença
 * de que erro de carregamento aparece pra pessoa em português em vez
 * de a extensão sumir em silêncio.
 */

/** Uma fonte de anime já carregada, pronta pra abrir. */
data class FonteAnimeCarregada(
    val fonte: AnimeSource,
    val pacote: String,
    val adulta: Boolean,
) {
    // Nome/idioma/recents sao lidos uma unica vez, aqui na carga e
    // com rede de seguranca: getter de extensao quebrada pode lancar
    // LinkageError, e isso nao pode acontecer no meio da composicao.
    val id: Long = runCatching { fonte.id }
        .getOrElse { pacote.hashCode().toLong() }
    val nome: String = runCatching { fonte.name }.getOrNull()
        ?.takeIf { it.isNotBlank() }
        ?: pacote.substringAfterLast('.')
    val idioma: String = runCatching { fonte.lang }.getOrNull().orEmpty()
    val suportaRecentes: Boolean = runCatching { fonte.supportsLatest }
        .getOrDefault(false)
}

/** Extensão instalada que não carregou, com o motivo legível. */
data class ErroExtensaoAnime(
    val pacote: String,
    val nome: String,
    val motivo: String,
    val detalhe: String? = null,
)

object AnimeFontes {
    private val mutex = Mutex()
    private var carregou = false
    private var chaveCache: String = ""

    // Preferencia de fonte mudou (ex.: dominio/site nas
    // configuracoes da extensao): a instancia em cache leu o
    // valor antigo ao nascer, entao a proxima carga recria as
    // fontes em vez de reusar a instancia velha.
    private var precisaRecarregar = false

    fun invalidar() {
        precisaRecarregar = true
    }

    var fontes: List<FonteAnimeCarregada> = emptyList()
        private set
    var erros: List<ErroExtensaoAnime> = emptyList()
        private set

    /** Animes vistos nas telas, pra detalhes não precisar de banco. */
    private val animesVistos = mutableMapOf<String, SAnime>()

    fun fonte(id: Long): FonteAnimeCarregada? = fontes.firstOrNull { it.id == id }

    // Ultima fonte de anime utilizada (igual ao manga): fica
    // salva no mesmo arquivo de preferencias da area de animes
    // e entra no backup junto das fixadas.
    fun registrarUltimaFonte(context: Context, fonteId: Long) {
        // Pacote 35: em modo anonimo nao registra a ultima
        // fonte utilizada, igual ao manga. Pacote 200: o
        // anonimo por extensao tambem nao registra.
        if (modoAnonimoExtensaoAtivo(
                context,
                fonte(fonteId)?.pacote,
            )
        ) {
            return
        }
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putLong(CHAVE_ULTIMA_FONTE, fonteId)
            .apply()
    }

    fun ultimaFonte(context: Context): Long? {
        val id = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getLong(CHAVE_ULTIMA_FONTE, -1L)
        return id.takeIf { it != -1L }
    }

    const val PREFS_ANIME = "inkverse_anime"
    const val CHAVE_ULTIMA_FONTE = "fonte_anime_ultima_utilizada"

    fun lembrarAnime(fonteId: Long, anime: SAnime) {
        animesVistos["$fonteId|${anime.url}"] = anime
    }

    fun animeVisto(fonteId: Long, url: String): SAnime? = animesVistos["$fonteId|$url"]

    suspend fun carregar(context: Context, forcar: Boolean = false) {
        // INKVERSE (auditoria 22): o motor de torrent precisa
        // do contexto antes de a extensao pedir TorrentUtils.
        TorrentServerApi.registrarContexto(context)
        mutex.withLock {
            try {
                val pacotes = withContext(Dispatchers.IO) { pacotesDeAnime(context) }
                val chave = pacotes.joinToString("|") {
                    it.pacote + "@" + it.versaoCodigo
                }
                if (carregou && !forcar && !precisaRecarregar &&
                    chave == chaveCache
                ) {
                    return
                }
                val (novasFontes, novosErros) = withContext(Dispatchers.IO) {
                    carregarPacotes(context, pacotes)
                }
                fontes = novasFontes.sortedBy { it.nome.lowercase() }
                erros = novosErros.sortedBy { it.nome.lowercase() }
                chaveCache = chave
                carregou = true
                precisaRecarregar = false
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                // Nunca crashar quem chamou: lista vazia + motivo
                // legivel, e carregou=false pra proxima chamada
                // tentar de novo em vez de ficar preso no erro.
                fontes = emptyList()
                erros = listOf(
                    ErroExtensaoAnime(
                        pacote = "",
                        nome = "Extensões de anime",
                        motivo = "Não consegui carregar as extensões de anime. " +
                            "Tente de novo; se continuar, reinicie o INKVERSE.",
                        detalhe = e.javaClass.simpleName + ": " + (e.message ?: ""),
                    ),
                )
                carregou = false
            }
        }
    }

    private data class PacoteAnime(
        val pacote: String,
        val nome: String,
        val versaoNome: String,
        val versaoCodigo: Long,
        val apk: String,
        val bibliotecaNativa: String?,
        val classes: List<String>,
        val libVersao: Double?,
        val adulta: Boolean,
    )

    private fun pacotesDeAnime(context: Context): List<PacoteAnime> {
        val pm = context.packageManager

        @Suppress("DEPRECATION")
        val instalados = pm.getInstalledPackages(
            PackageManager.GET_CONFIGURATIONS or PackageManager.GET_META_DATA,
        )
        return instalados.mapNotNull { pacote ->
            val ehAnime = pacote.reqFeatures.orEmpty()
                .any { it.name == "tachiyomi.animeextension" }
            if (!ehAnime) return@mapNotNull null
            val appInfo = pacote.applicationInfo ?: return@mapNotNull null
            val meta = appInfo.metaData
            // INKVERSE (auditoria 51): algumas extensoes
            // publicam a classe com chave alternativa; sem
            // ler essas, a extensao instalada nao carregava
            // e sumia de Fontes.
            val classes = listOf(
                "tachiyomi.animeextension.class",
                "aniyomix.animeextension.class",
                "tachiyomix.animeextension.class",
            ).firstNotNullOfOrNull { chave -> meta?.getString(chave) }
                ?.split(";")
                ?.map { it.trim() }
                ?.filter { it.isNotEmpty() }
                // O metadata costuma vir relativo (".ExtensionGenerated");
                // sem o pacote na frente, nenhuma classe e encontrada.
                ?.map { if (it.startsWith(".")) pacote.packageName + it else it }
                .orEmpty()
            val libMeta = listOf("aniyomix.extensionLib", "tachiyomix.extensionLib")
                .firstNotNullOfOrNull { chave ->
                    when (val valor = meta?.get(chave)) {
                        is Number -> valor.toDouble()
                        is String -> valor.toDoubleOrNull()
                        else -> null
                    }
                }
            val libPelaVersao = pacote.versionName
                ?.substringBeforeLast('.')
                ?.toDoubleOrNull()
            // INKVERSE pacote 193 (paridade mangá x anime):
            // aviso de conteudo MIXED (1) nao e 18+; adulta
            // e so NSFW (2), igual ao catalogo das lojas e
            // ao mangá. Antes qualquer aviso diferente de
            // zero virava 18+ e a fonte sumia da busca com
            // o 18+ desligado.
            val adulta = listOf(
                "tachiyomi.animeextension.nsfw",
                "aniyomix.contentWarning",
                "tachiyomix.contentWarning",
            ).any { chave ->
                when (val valor = meta?.get(chave)) {
                    is Boolean -> valor
                    is Number -> valor.toInt() >= 2
                    is String ->
                        valor == "2" ||
                            valor.equals("nsfw", ignoreCase = true) ||
                            (
                                chave.endsWith(".nsfw") &&
                                    valor.equals("true", ignoreCase = true)
                                )
                    else -> false
                }
            }
            PacoteAnime(
                pacote = pacote.packageName,
                nome = pm.getApplicationLabel(appInfo).toString()
                    .removePrefix("Aniyomi: ").trim()
                    .ifBlank { pacote.packageName.substringAfterLast('.') },
                versaoNome = pacote.versionName.orEmpty(),
                versaoCodigo = PackageInfoCompat.getLongVersionCode(pacote),
                apk = appInfo.sourceDir,
                bibliotecaNativa = appInfo.nativeLibraryDir,
                classes = classes,
                libVersao = libMeta ?: libPelaVersao,
                adulta = adulta,
            )
        }
    }

    private fun carregarPacotes(
        context: Context,
        pacotes: List<PacoteAnime>,
    ): Pair<List<FonteAnimeCarregada>, List<ErroExtensaoAnime>> {
        val fontes = mutableListOf<FonteAnimeCarregada>()
        val erros = mutableListOf<ErroExtensaoAnime>()
        for (pacote in pacotes) {
            val lib = pacote.libVersao
            when {
                pacote.classes.isEmpty() -> erros += ErroExtensaoAnime(
                    pacote = pacote.pacote,
                    nome = pacote.nome,
                    motivo = "Esta extensão não informa a classe da fonte e não pode ser aberta.",
                )
                lib == null || lib < 12.0 || lib >= 18.0 -> erros += ErroExtensaoAnime(
                    pacote = pacote.pacote,
                    nome = pacote.nome,
                    motivo = "Versão da extensão incompatível com esta versão do INKVERSE" +
                        (if (lib != null) " (lib $lib; o INKVERSE aceita da 12 à 17)." else "."),
                )
                else -> {
                    try {
                        fontes += instanciar(context, pacote)
                    } catch (e: Throwable) {
                        erros += ErroExtensaoAnime(
                            pacote = pacote.pacote,
                            nome = pacote.nome,
                            motivo = motivoLegivel(e),
                            detalhe = e.javaClass.simpleName + ": " + (e.message ?: ""),
                        )
                    }
                }
            }
        }
        // Id repetido entre extensoes: fica a primeira, pra
        // navegacao nao confundir. INKVERSE (auditoria 51):
        // a que ficou de fora nao some em silencio; aparece
        // em Fontes com o motivo, igual as outras com erro.
        val unicas = fontes.distinctBy { it.id }
        val idsUnicos = unicas.map { it.id }.toSet()
        val vistos = mutableSetOf<Long>()
        for (fonte in fontes) {
            if (!vistos.add(fonte.id) && fonte.id in idsUnicos) {
                erros += ErroExtensaoAnime(
                    pacote = fonte.pacote,
                    nome = fonte.nome,
                    motivo = "Outra extensão já usa o mesmo " +
                        "identificador desta fonte, então ela " +
                        "não foi aberta. Desinstale uma das " +
                        "duas na aba Extensões.",
                )
            }
        }
        return unicas to erros
    }

    private fun instanciar(context: Context, pacote: PacoteAnime): List<FonteAnimeCarregada> {
        val pai = AnimeFontes::class.java.classLoader
        return try {
            instanciarCom(
                pacote,
                CarregadorFilhoPrimeiro(
                    dexPath = pacote.apk,
                    librarySearchPath = pacote.bibliotecaNativa,
                    parent = pai,
                ),
            )
        } catch (e: LinkageError) {
            // Como no AniZen: se o filho-primeiro quebrar a ligacao de
            // tipos, tenta com o carregador comum (pai-primeiro).
            instanciarCom(pacote, PathClassLoader(pacote.apk, pacote.bibliotecaNativa, pai))
        }
    }

    private fun instanciarCom(
        pacote: PacoteAnime,
        carregador: ClassLoader,
    ): List<FonteAnimeCarregada> {
        val fontes = mutableListOf<FonteAnimeCarregada>()
        for (nomeClasse in pacote.classes) {
            val classe = Class.forName(nomeClasse, false, carregador)
            val instancia = classe.getDeclaredConstructor().newInstance()
            when (instancia) {
                is AnimeSource -> fontes += FonteAnimeCarregada(
                    fonte = instancia,
                    pacote = pacote.pacote,
                    adulta = pacote.adulta,
                )
                is AnimeSourceFactory -> {
                    val criadas = try {
                        instancia.createSources()
                    } catch (e: AbstractMethodError) {
                        // Extensão antiga: createSources com assinatura velha.
                        val metodo = instancia.javaClass.methods
                            .firstOrNull { it.name == "createSources" }
                            ?: throw e
                        @Suppress("UNCHECKED_CAST")
                        metodo.invoke(instancia) as List<AnimeSource>
                    }
                    fontes += criadas.map {
                        FonteAnimeCarregada(it, pacote.pacote, pacote.adulta)
                    }
                }
                else -> throw IllegalStateException(
                    "A classe $nomeClasse não é uma fonte de anime.",
                )
            }
        }
        if (fontes.isEmpty()) {
            throw IllegalStateException("A extensão não criou nenhuma fonte.")
        }
        return fontes
    }

    private fun motivoLegivel(e: Throwable): String {
        // Causa raiz: o construtor da fonte vem embrulhado em
        // InvocationTargetException, e e ela que diz o que quebrou.
        val raiz = generateSequence(e) { it.cause }.last()
        val detalhe = raiz.javaClass.simpleName +
            (raiz.message?.takeIf { it.isNotBlank() }?.let { ": $it" } ?: "")
        val base = when (raiz) {
            is ClassNotFoundException ->
                "Não consegui encontrar a classe da fonte desta extensão. " +
                    "Tente atualizar a extensão na aba Extensões."
            is LinkageError ->
                "Esta extensão não é compatível com esta versão do INKVERSE. " +
                    "Tente atualizar a extensão na aba Extensões."
            else ->
                "Não consegui abrir esta extensão. Tente atualizar ou reinstalar " +
                    "na aba Extensões."
        }
        return "$base ($detalhe)"
    }
}

/**
 * Classloader filho-primeiro, como no AniZen: o código da extensão vence,
 * menos a API compartilhada (`animesource`, `source`, `network`, `util`,
 * `exh.source`), que tem que ser a do app pra os tipos baterem com os
 * das assinaturas que a fonte implementa. Se o app não tiver a classe,
 * volta pra cópia da extensão.
 */
private class CarregadorFilhoPrimeiro(
    dexPath: String,
    librarySearchPath: String?,
    parent: ClassLoader?,
) : DexClassLoader(dexPath, null, librarySearchPath, parent) {

    override fun loadClass(name: String, resolve: Boolean): Class<*> {
        synchronized(this) {
            findLoadedClass(name)?.let {
                if (resolve) resolveClass(it)
                return it
            }
            val doPai = name.startsWith("eu.kanade.tachiyomi.animesource.") ||
                name.startsWith("eu.kanade.tachiyomi.source.") ||
                name.startsWith("eu.kanade.tachiyomi.network.") ||
                name.startsWith("eu.kanade.tachiyomi.util.") ||
                name.startsWith("exh.source.") ||
                name.startsWith("java.") ||
                name.startsWith("android.") ||
                name.startsWith("androidx.") ||
                name.startsWith("kotlin.") ||
                name.startsWith("kotlinx.")
            if (doPai) {
                try {
                    return super.loadClass(name, resolve)
                } catch (e: ClassNotFoundException) {
                    // O app nao tem essa classe: tenta a copia da extensao.
                }
            }
            val classe = try {
                findClass(name)
            } catch (e: ClassNotFoundException) {
                super.loadClass(name, resolve)
            }
            if (resolve) resolveClass(classe)
            return classe
        }
    }
}

// INKVERSE pacote 297: fonte que sinaliza "sem
// resultados" lancando excecao nao quebrou; e o
// jeito dela dizer que nao achou nada ou que a
// lista acabou. Isso vira estado vazio, nunca
// tela de erro com detalhe tecnico cru.
fun ehSemResultadosFonte(e: Throwable): Boolean =
    generateSequence(e) { it.cause }.any { causa ->
        val nome = causa.javaClass.simpleName
        val mensagem = (causa.message ?: "").lowercase()
        nome.contains("NoResults") ||
            nome.contains("NoResult") ||
            mensagem.contains("no more results") ||
            mensagem.contains("no results") ||
            mensagem.contains("no result found") ||
            mensagem.contains("sem resultados") ||
            mensagem.contains("nenhum resultado")
    }

// INKVERSE pacote 297: outras formas do mesmo
// texto pra tentar antes de desistir da busca:
// sem acento, hifen/sublinhado virando espaco e
// tudo junto (codigo "Open-0604" acha "Open 0604"
// e "Open0604", e o contrario tambem).
fun variantesBuscaFonte(texto: String): List<String> {
    val semAcento = java.text.Normalizer.normalize(
        texto,
        java.text.Normalizer.Form.NFD,
    ).replace(Regex("\\p{Mn}+"), "")
    val comEspaco = semAcento
        .replace('-', ' ')
        .replace('_', ' ')
        .replace(Regex("\\s+"), " ")
        .trim()
    val junto = comEspaco.replace(" ", "")
    return listOf(semAcento, comEspaco, junto)
        .map { it.trim() }
        .filter { it.isNotBlank() && it != texto }
        .distinct()
}

/**
 * Mensagem em português pra erro vindo de dentro da fonte. A
 * mensagem principal nunca e o e.message cru (costuma vir em ingles
 * e tecnico); ele vai separado, como detalhe tecnico.
 */
fun mensagemErroFonte(e: Throwable): String {
    if (ehSemResultadosFonte(e)) {
        return "Nenhum resultado encontrado nesta fonte."
    }
    if (e is DeadTorrentException) {
        return "Este torrent está sem fontes (peers) no momento, " +
            "então não dá pra tocar agora. Tente de novo mais " +
            "tarde ou escolha outro servidor."
    }
    val principal = when (e) {
        is LinkageError, is NoSuchMethodError, is AbstractMethodError,
        is NoClassDefFoundError,
        -> "Esta fonte não é compatível com esta versão do INKVERSE. " +
            "Tente atualizar a extensão."
        is java.util.concurrent.TimeoutException ->
            "A fonte demorou demais pra responder. Tente de novo."
        is java.net.UnknownHostException, is java.net.SocketTimeoutException,
        is java.io.IOException,
        -> "Falha de conexão com a fonte. Confira a internet e tente de novo."
        else ->
            "A fonte devolveu um erro. Tente de novo; se continuar, " +
                "tente outra fonte ou atualize a extensão."
    }
    val detalhe = (e.javaClass.simpleName + ": " + (e.message ?: ""))
        .replace("\n", " ")
        .trim()
        .take(200)
    return principal + "\nDetalhe técnico: " + detalhe
}

/**
 * Chamada de fonte com timeout generoso: fonte travada nao pode
 * deixar a tela carregando pra sempre. O trabalho bloqueante pode
 * continuar em segundo plano, mas o resultado e descartado.
 */
suspend fun <T> chamarFonte(bloco: suspend () -> T): T {
    return try {
        withTimeout(90_000) { bloco() }
    } catch (e: kotlinx.coroutines.TimeoutCancellationException) {
        throw java.util.concurrent.TimeoutException("Passou de 90 segundos")
    }
}

/**
 * Garante url/title inicializados num anime vindo da fonte (sao
 * lateinit na API; fonte que nao preenche crashava a composicao).
 */
fun sanitizarAnime(anime: SAnime, urlPadrao: String): SAnime {
    runCatching { anime.url }
        .onFailure { runCatching { anime.url = urlPadrao } }
    runCatching { anime.title }
        .onFailure { runCatching { anime.title = "" } }
    return anime
}

// INKVERSE pacote 301: titulo generico nao e nome.
// Fonte que nao preenche o titulo nos detalhes (ex.:
// torrent) fazia a tela mostrar so "Anime" e ainda
// gravava o vazio por cima do nome salvo.
fun tituloAnimeGenerico(titulo: String?): Boolean {
    val limpo = titulo?.trim().orEmpty()
    return limpo.isBlank() ||
        limpo.equals("Anime", ignoreCase = true) ||
        limpo.equals("Sem título", ignoreCase = true) ||
        limpo.equals("Sem titulo", ignoreCase = true)
}

// INKVERSE pacote 301: detalhes da fonte mesclados
// com o que ja se sabia (lista ou salvo). Campo que
// veio em branco nao apaga o que existia: titulo,
// capa, autor, artista, sinopse, generos e estado
// so trocam quando a fonte manda valor de verdade,
// igual ao manga. Sem nome em lugar nenhum, o nome
// do episodio (limpo de extensao de arquivo) ou a
// primeira linha curta da sinopse viram o titulo,
// nunca o generico.
fun mesclarDetalhesAnime(
    anterior: SAnime?,
    novo: SAnime,
    urlPadrao: String,
    episodios: List<SEpisode> = emptyList(),
): SAnime {
    sanitizarAnime(novo, urlPadrao)
    if (anterior != null) {
        sanitizarAnime(anterior, urlPadrao)
        if (tituloAnimeGenerico(novo.title) &&
            !tituloAnimeGenerico(anterior.title)
        ) {
            novo.title = anterior.title
        }
        if (novo.thumbnail_url.isNullOrBlank()) {
            novo.thumbnail_url = anterior.thumbnail_url
        }
        if (novo.background_url.isNullOrBlank()) {
            novo.background_url = anterior.background_url
        }
        if (novo.author.isNullOrBlank()) {
            novo.author = anterior.author
        }
        if (novo.artist.isNullOrBlank()) {
            novo.artist = anterior.artist
        }
        if (novo.description.isNullOrBlank()) {
            novo.description = anterior.description
        }
        if (novo.genre.isNullOrBlank()) {
            novo.genre = anterior.genre
        }
        if (novo.status == SAnime.UNKNOWN &&
            anterior.status != SAnime.UNKNOWN
        ) {
            novo.status = anterior.status
        }
    }
    if (tituloAnimeGenerico(novo.title)) {
        val doEpisodio = episodios
            .firstOrNull { !tituloAnimeGenerico(it.name) }
            ?.name
            ?.substringBefore("📂")
            ?.replace(
                Regex("(?i)\\.(mp4|mkv|avi|webm|mov)$"),
                "",
            )
            ?.trim()
            ?.takeIf { !tituloAnimeGenerico(it) }
        val daSinopse = novo.description
            ?.lineSequence()
            ?.firstOrNull { it.isNotBlank() }
            ?.substringBefore("-Ano de lançamento")
            ?.substringBefore("Ano de lançamento")
            ?.trim()
            ?.trimEnd('-', ' ')
            ?.takeIf {
                it.length in 1..120 &&
                    !tituloAnimeGenerico(it)
            }
        novo.title = doEpisodio ?: daSinopse ?: novo.title
    }
    return novo
}

/** Descarta anime sem url, preenche titulo que falta e deduplica. */
fun sanitizarAnimes(lista: List<SAnime>): List<SAnime> =
    lista.filter { anime ->
        runCatching { anime.url.isNotBlank() }.getOrDefault(false)
    }.onEach { anime ->
        val titulo = runCatching { anime.title }.getOrNull()
        if (titulo.isNullOrBlank()) {
            runCatching { anime.title = "Sem título" }
        }
    }.distinctBy { it.url }

/** Descarta temporada sem url, preenche titulo que falta e deduplica. */
fun sanitizarTemporadas(lista: List<SAnime>): List<SAnime> =
    lista.filter { temporada ->
        runCatching { temporada.url.isNotBlank() }.getOrDefault(false)
    }.onEach { temporada ->
        val titulo = runCatching { temporada.title }.getOrNull()
        if (titulo.isNullOrBlank()) {
            runCatching { temporada.title = "Temporada" }
        }
    }.distinctBy { it.url }

// INKVERSE (auditoria 39): relacionados sao opcionais de
// verdade. Url/titulo vazios fora, duplicados fora (tambem
// entre grupos), o proprio anime fora, teto de 6 grupos,
// 30 por grupo e 60 no total. Getter de extensao que lanca
// descarta so o item, igual ao resto da sanitizacao.
fun sanitizarRelacionados(
    grupos: List<Pair<String, List<SAnime>>>,
    urlAtual: String,
): List<Pair<String, List<SAnime>>> {
    val vistos = mutableSetOf(urlAtual.trim().trimEnd('/'))
    var total = 0
    val resultado = mutableListOf<Pair<String, List<SAnime>>>()
    for ((nomeBruto, itens) in grupos) {
        if (resultado.size >= 6 || total >= 60) break
        val nome = nomeBruto.trim().take(80)
        val limpos = mutableListOf<SAnime>()
        for (item in itens) {
            if (limpos.size >= 30 || total >= 60) break
            val url = runCatching { item.url }
                .getOrNull()?.trim().orEmpty()
            val titulo = runCatching { item.title }
                .getOrNull()?.trim().orEmpty()
            if (url.isBlank() || titulo.isBlank()) continue
            if (!vistos.add(url.trimEnd('/'))) continue
            runCatching { item.title = titulo }
            limpos.add(item)
            total++
        }
        if (limpos.isEmpty()) continue
        val existente = resultado.indexOfFirst { it.first == nome }
        if (existente >= 0) {
            resultado[existente] = nome to
                (resultado[existente].second + limpos).take(30)
        } else {
            resultado.add(nome to limpos)
        }
    }
    return resultado
}

// INKVERSE (auditoria 39): busca os relacionados pelas
// duas vias da API, sem nunca derrubar os detalhes.
// Primeiro a lib 17 (getRelatedAnimeList(anime), grupos
// com nome; padrao lista vazia, sem rede). Vindo vazio,
// tenta a via KMK pushResults, so se a fonte declara
// supportsRelatedAnime. Fonte Http comum declara suporte
// mas o parse padrao lanca UnsupportedOperationException
// (a propria via KMK ja engole, e aqui tambem): vira
// lista vazia. Timeout unico do chamarFonte pras duas vias.
suspend fun buscarRelacionadosDaFonte(
    fonte: AnimeSource,
    base: SAnime,
    urlAtual: String,
): List<Pair<String, List<SAnime>>> {
    val copia = runCatching { base.copy() }.getOrElse { base }
    return try {
        chamarFonte {
            withContext(Dispatchers.IO) {
                val daLib17 = try {
                    fonte.getRelatedAnimeList(copia).map { relacao ->
                        val nome = runCatching { relacao.name }
                            .getOrDefault("")
                        val itens = runCatching { relacao.animes }
                            .getOrDefault(emptyList())
                        nome to itens
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    emptyList()
                }
                val limposLib17 = sanitizarRelacionados(
                    daLib17,
                    urlAtual,
                )
                if (limposLib17.isNotEmpty()) {
                    limposLib17
                } else {
                    val suporta = runCatching {
                        fonte.supportsRelatedAnime
                    }.getOrDefault(false)
                    if (!suporta) {
                        emptyList()
                    } else {
                        val recebidos =
                            mutableListOf<Pair<String, List<SAnime>>>()
                        try {
                            fonte.getRelatedAnimeList(
                                copia,
                                { },
                                { par, _ -> recebidos.add(par) },
                            )
                        } catch (e: CancellationException) {
                            throw e
                        } catch (e: Throwable) {
                            // Opcional: sem relacionados.
                        }
                        sanitizarRelacionados(recebidos, urlAtual)
                    }
                }
            }
        }
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        emptyList()
    }
}

/**
 * Descarta episodio sem url (sem url nao da pra assistir nem salvar
 * posicao), preenche nome que falta e deduplica pela url, pra chave
 * da lista nunca repetir.
 */
fun sanitizarEpisodios(lista: List<SEpisode>): List<SEpisode> =
    lista.filter { episodio ->
        runCatching { episodio.url.isNotBlank() }.getOrDefault(false)
    }.onEach { episodio ->
        val nome = runCatching { episodio.name }.getOrNull()
        if (nome.isNullOrBlank()) {
            val numero = runCatching { episodio.episode_number }
                .getOrDefault(-1f)
            runCatching {
                episodio.name = if (numero > 0) {
                    "Episódio " + if (numero % 1f == 0f) {
                        numero.toInt().toString()
                    } else {
                        numero.toString()
                    }
                } else {
                    "Episódio"
                }
            }
        }
    }.distinctBy { it.url }
