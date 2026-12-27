package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.pm.PackageManager
import androidx.core.content.pm.PackageInfoCompat
import dalvik.system.DexClassLoader
import dalvik.system.PathClassLoader
import eu.kanade.tachiyomi.animesource.AnimeSource
import eu.kanade.tachiyomi.animesource.AnimeSourceFactory
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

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
    val id: Long get() = fonte.id
    val nome: String get() = fonte.name
    val idioma: String get() = fonte.lang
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

    var fontes: List<FonteAnimeCarregada> = emptyList()
        private set
    var erros: List<ErroExtensaoAnime> = emptyList()
        private set

    /** Animes vistos nas telas, pra detalhes não precisar de banco. */
    private val animesVistos = mutableMapOf<String, SAnime>()

    fun fonte(id: Long): FonteAnimeCarregada? = fontes.firstOrNull { it.id == id }

    fun lembrarAnime(fonteId: Long, anime: SAnime) {
        animesVistos["$fonteId|${anime.url}"] = anime
    }

    fun animeVisto(fonteId: Long, url: String): SAnime? = animesVistos["$fonteId|$url"]

    suspend fun carregar(context: Context, forcar: Boolean = false) {
        mutex.withLock {
            val pacotes = withContext(Dispatchers.IO) { pacotesDeAnime(context) }
            val chave = pacotes.joinToString("|") { it.pacote + "@" + it.versaoCodigo }
            if (carregou && !forcar && chave == chaveCache) return
            val (novasFontes, novosErros) = withContext(Dispatchers.IO) {
                carregarPacotes(context, pacotes)
            }
            fontes = novasFontes.sortedBy { it.nome.lowercase() }
            erros = novosErros.sortedBy { it.nome.lowercase() }
            chaveCache = chave
            carregou = true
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
            val classes = meta?.getString("tachiyomi.animeextension.class")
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
            val adulta = listOf(
                "tachiyomi.animeextension.nsfw",
                "aniyomix.contentWarning",
                "tachiyomix.contentWarning",
            ).any { chave ->
                when (val valor = meta?.get(chave)) {
                    is Boolean -> valor
                    is Number -> valor.toInt() != 0
                    is String -> valor == "1" || valor.equals("true", ignoreCase = true)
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
        // Id repetido entre extensões: fica a primeira, pra navegação não confundir.
        return fontes.distinctBy { it.id } to erros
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

/** Mensagem curta em português pra erro vindo de dentro da fonte. */
fun mensagemErroFonte(e: Throwable): String = when (e) {
    is LinkageError, is NoSuchMethodError, is AbstractMethodError,
    is NoClassDefFoundError,
    -> "Esta fonte não é compatível com esta versão do INKVERSE. " +
        "Tente atualizar a extensão."
    is java.net.UnknownHostException, is java.net.SocketTimeoutException,
    is java.io.IOException,
    -> "Falha de conexão com a fonte. Confira a internet e tente de novo."
    else -> e.message?.takeIf { it.isNotBlank() }
        ?: "A fonte devolveu um erro sem explicação. Tente de novo."
}
