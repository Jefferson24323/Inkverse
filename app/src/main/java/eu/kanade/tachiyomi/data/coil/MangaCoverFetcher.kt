package eu.kanade.tachiyomi.data.coil

import androidx.core.net.toUri
import coil3.Extras
import coil3.ImageLoader
import coil3.decode.DataSource
import coil3.decode.ImageSource
import coil3.disk.DiskCache
import coil3.fetch.FetchResult
import coil3.fetch.Fetcher
import coil3.fetch.SourceFetchResult
import coil3.getOrDefault
import coil3.key.Keyer
import coil3.request.Options
import com.hippo.unifile.UniFile
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.data.cache.CoverCache
import eu.kanade.tachiyomi.data.coil.MangaCoverFetcher.Companion.USE_CUSTOM_COVER_KEY
import eu.kanade.tachiyomi.network.await
import eu.kanade.tachiyomi.source.online.HttpSource
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import logcat.LogPriority
import okhttp3.CacheControl
import okhttp3.Call
import okhttp3.Request
import okhttp3.Response
import okio.FileSystem
import okio.Path.Companion.toOkioPath
import okio.Source
import okio.buffer
import okio.sink
import okio.source
import tachiyomi.core.common.util.system.logcat
import tachiyomi.domain.manga.model.Manga
import tachiyomi.domain.manga.model.MangaCover
import tachiyomi.domain.source.service.SourceManager
import java.io.File
import java.io.IOException
import java.net.URI

/**
 * A [Fetcher] that fetches cover image for [Manga] object.
 *
 * It uses [Manga.thumbnailUrl] if custom cover is not set by the user.
 * Disk caching for library items is handled by [CoverCache], otherwise
 * handled by Coil's [DiskCache].
 *
 * Available request parameter:
 * - [USE_CUSTOM_COVER_KEY]: Use custom cover if set by user, default is true
 */
class MangaCoverFetcher(
    private val url: String?,
    private val isLibraryManga: Boolean,
    private val options: Options,
    private val coverFileLazy: Lazy<File?> = lazy { null },
    private val customCoverFileLazy: Lazy<File?> = lazy { null },
    private val diskCacheKeyLazy: Lazy<String>,
    private val getSource: suspend () -> HttpSource?,
    // INKVERSE pacote 340: capa de anime da fonte
    // baixa com o cliente e os cabecalhos da
    // fonte de anime, igual ao manga e ao
    // AniZen. Antes a URL crua ia pro Coil e
    // fonte que protege a imagem devolvia erro.
    private val getAnimeSource: suspend () -> AnimeHttpSource? = { null },
    private val callFactoryLazy: Lazy<Call.Factory>,
    private val imageLoader: ImageLoader,
) : Fetcher {

    private val diskCacheKey: String
        get() = diskCacheKeyLazy.value

    override suspend fun fetch(): FetchResult {
        // Use custom cover if exists, which only library manga can have
        val useCustomCover = options.extras.getOrDefault(USE_CUSTOM_COVER_KEY)
        if (useCustomCover && isLibraryManga) {
            val customCoverFile = customCoverFileLazy.value
            if (customCoverFile?.exists() == true) {
                return fileLoader(customCoverFile)
            }
        }

        // diskCacheKey is thumbnail_url
        // INKVERSE pacote 340: endereco limpo e
        // relativo/sem protocolo resolvido na
        // hora de baixar, contra o site da fonte.
        val endereco = url?.trim()?.replace("&amp;", "&")
        if (endereco.isNullOrEmpty()) error("No cover specified")
        return when (getResourceType(endereco)) {
            Type.File -> {
                val arquivo = File(endereco.substringAfter("file://"))
                if (arquivo.exists()) {
                    fileLoader(arquivo)
                } else {
                    // Comecando com / e sem arquivo local e
                    // endereco relativo do site da fonte.
                    concurrentRequests.apply(diskCacheKey) {
                        httpLoader(endereco)
                    }
                }
            }
            Type.URI -> fileUriLoader(endereco)
            // Requests for the same cover at different sizes or through Manga and MangaCover would each download it
            Type.URL -> concurrentRequests.apply(diskCacheKey) { httpLoader(endereco) }
            null -> concurrentRequests.apply(diskCacheKey) { httpLoader(endereco) }
        }
    }

    private fun fileLoader(file: File): FetchResult {
        return SourceFetchResult(
            source = ImageSource(
                file = file.toOkioPath(),
                fileSystem = FileSystem.SYSTEM,
                diskCacheKey = diskCacheKey,
            ),
            mimeType = "image/*",
            dataSource = DataSource.DISK,
        )
    }

    private fun fileUriLoader(uri: String): FetchResult {
        val source = UniFile.fromUri(options.context, uri.toUri())!!
            .openInputStream()
            .source()
            .buffer()
        return SourceFetchResult(
            source = ImageSource(source = source, fileSystem = FileSystem.SYSTEM),
            mimeType = "image/*",
            dataSource = DataSource.DISK,
        )
    }

    private suspend fun httpLoader(endereco: String): FetchResult {
        // Only cache separately if it's a library item
        val libraryCoverCacheFile = if (isLibraryManga) {
            coverFileLazy.value ?: error("No cover specified")
        } else {
            null
        }
        if (libraryCoverCacheFile?.exists() == true && options.diskCachePolicy.readEnabled) {
            return fileLoader(libraryCoverCacheFile)
        }

        var snapshot = readFromDiskCache()
        try {
            // Fetch from disk cache
            if (snapshot != null) {
                val snapshotCoverCache = moveSnapshotToCoverCache(snapshot, libraryCoverCacheFile)
                if (snapshotCoverCache != null) {
                    // Read from cover cache after added to library
                    return fileLoader(snapshotCoverCache)
                }

                // Read from snapshot
                return SourceFetchResult(
                    source = snapshot.toImageSource(),
                    mimeType = "image/*",
                    dataSource = DataSource.DISK,
                )
            }

            // Fetch from network
            val response = executeNetworkRequest(endereco)
            val responseBody = checkNotNull(response.body) { "Null response source" }
            try {
                // Read from cover cache after library manga cover updated
                val responseCoverCache = writeResponseToCoverCache(response, libraryCoverCacheFile)
                if (responseCoverCache != null) {
                    return fileLoader(responseCoverCache)
                }

                // Read from disk cache
                snapshot = writeToDiskCache(response)
                if (snapshot != null) {
                    return SourceFetchResult(
                        source = snapshot.toImageSource(),
                        mimeType = "image/*",
                        dataSource = DataSource.NETWORK,
                    )
                }

                // Read from response if cache is unused or unusable
                return SourceFetchResult(
                    source = ImageSource(source = responseBody.source(), fileSystem = FileSystem.SYSTEM),
                    mimeType = "image/*",
                    dataSource = if (response.cacheResponse != null) DataSource.DISK else DataSource.NETWORK,
                )
            } catch (e: Exception) {
                responseBody.close()
                throw e
            }
        } catch (e: Exception) {
            snapshot?.close()
            throw e
        }
    }

    private suspend fun executeNetworkRequest(endereco: String): Response {
        val source = getSource()
        val animeSource = if (source == null) getAnimeSource() else null
        val client = source?.client ?: animeSource?.client ?: callFactoryLazy.value
        val enderecoFinal = resolverEndereco(endereco, source, animeSource)
        // INKVERSE pacote 340: uma nova tentativa em
        // falha passageira (limite da fonte, erro do
        // servidor ou rede), em vez de a capa sumir
        // da grade na primeira falha.
        var ultimaFalha: IOException? = null
        repeat(2) { tentativa ->
            val response = try {
                client.newCall(newRequest(source, animeSource, enderecoFinal)).await()
            } catch (e: CancellationException) {
                throw e
            } catch (e: IOException) {
                ultimaFalha = e
                null
            }
            if (response != null) {
                if (response.isSuccessful || response.code == HTTP_NOT_MODIFIED) {
                    return response
                }
                val codigo = response.code
                val mensagem = response.message
                response.close()
                if (codigo != 403 && codigo != 429 && codigo < 500) {
                    throw IOException(mensagem)
                }
                ultimaFalha = IOException("HTTP $codigo")
            }
            if (tentativa == 0) delay(350)
        }
        throw ultimaFalha ?: IOException("Falha ao baixar a capa")
    }

    // INKVERSE pacote 340: endereco sem protocolo
    // (//cdn...) ganha https e endereco relativo
    // resolve contra o site da fonte, dos dois
    // lados. Esquema estranho continua erro.
    private fun resolverEndereco(
        endereco: String,
        source: HttpSource?,
        animeSource: AnimeHttpSource?,
    ): String {
        if (endereco.startsWith("//")) return "https:$endereco"
        if (endereco.startsWith("http://", true) ||
            endereco.startsWith("https://", true) ||
            endereco.startsWith("Custom-", true)
        ) {
            return endereco
        }
        if ("://" in endereco) error("Invalid image")
        val base = source?.baseUrl ?: animeSource?.baseUrl ?: error("Invalid image")
        return runCatching {
            URI(base.trimEnd('/') + "/").resolve(endereco).toString()
        }.getOrElse { error("Invalid image") }
    }

    private fun newRequest(
        source: HttpSource?,
        animeSource: AnimeHttpSource?,
        endereco: String,
    ): Request {
        val request = Request.Builder().apply {
            url(endereco)

            val sourceHeaders = source?.headers ?: animeSource?.headers
            if (sourceHeaders != null) {
                headers(sourceHeaders)
            }
        }

        when {
            options.networkCachePolicy.readEnabled -> {
                // don't take up okhttp cache
                request.cacheControl(CACHE_CONTROL_NO_STORE)
            }
            else -> {
                // This causes the request to fail with a 504 Unsatisfiable Request.
                request.cacheControl(CACHE_CONTROL_NO_NETWORK_NO_CACHE)
            }
        }

        return request.build()
    }

    private fun moveSnapshotToCoverCache(snapshot: DiskCache.Snapshot, cacheFile: File?): File? {
        if (cacheFile == null) return null
        return try {
            imageLoader.diskCache?.run {
                fileSystem.source(snapshot.data).use { input ->
                    writeSourceToCoverCache(input, cacheFile)
                }
                remove(diskCacheKey)
            }
            cacheFile.takeIf { it.exists() }
        } catch (e: Exception) {
            logcat(LogPriority.ERROR, e) { "Failed to write snapshot data to cover cache ${cacheFile.name}" }
            null
        }
    }

    private fun writeResponseToCoverCache(response: Response, cacheFile: File?): File? {
        if (cacheFile == null || !options.diskCachePolicy.writeEnabled) return null
        return try {
            response.peekBody(Long.MAX_VALUE).source().use { input ->
                writeSourceToCoverCache(input, cacheFile)
            }
            cacheFile.takeIf { it.exists() }
        } catch (e: Exception) {
            logcat(LogPriority.ERROR, e) { "Failed to write response data to cover cache ${cacheFile.name}" }
            null
        }
    }

    private fun writeSourceToCoverCache(input: Source, cacheFile: File) {
        cacheFile.parentFile?.mkdirs()
        cacheFile.delete()
        try {
            cacheFile.sink().buffer().use { output ->
                output.writeAll(input)
            }
        } catch (e: Exception) {
            cacheFile.delete()
            throw e
        }
    }

    private fun readFromDiskCache(): DiskCache.Snapshot? {
        return if (options.diskCachePolicy.readEnabled) {
            imageLoader.diskCache?.openSnapshot(diskCacheKey)
        } else {
            null
        }
    }

    private fun writeToDiskCache(
        response: Response,
    ): DiskCache.Snapshot? {
        val diskCache = imageLoader.diskCache
        val editor = diskCache?.openEditor(diskCacheKey) ?: return null
        try {
            diskCache.fileSystem.write(editor.data) {
                response.body.source().readAll(this)
            }
            return editor.commitAndOpenSnapshot()
        } catch (e: Exception) {
            try {
                editor.abort()
            } catch (ignored: Exception) {
            }
            throw e
        }
    }

    private fun DiskCache.Snapshot.toImageSource(): ImageSource {
        return ImageSource(
            file = data,
            fileSystem = FileSystem.SYSTEM,
            diskCacheKey = diskCacheKey,
            closeable = this,
        )
    }

    private fun getResourceType(cover: String?): Type? {
        return when {
            cover.isNullOrEmpty() -> null
            cover.startsWith("http", true) || cover.startsWith("Custom-", true) ||
                cover.startsWith("//") -> Type.URL
            cover.startsWith("/") || cover.startsWith("file://") -> Type.File
            cover.startsWith("content") -> Type.URI
            else -> null
        }
    }

    private enum class Type {
        File,
        URI,
        URL,
    }

    class MangaFactory(
        private val callFactoryLazy: Lazy<Call.Factory>,
        private val coverCache: CoverCache,
        private val sourceManager: SourceManager,
    ) : Fetcher.Factory<Manga> {

        override fun create(data: Manga, options: Options, imageLoader: ImageLoader): Fetcher {
            return MangaCoverFetcher(
                url = data.thumbnailUrl,
                isLibraryManga = data.favorite,
                options = options,
                coverFileLazy = lazy { coverCache.getCoverFile(data.thumbnailUrl) },
                customCoverFileLazy = lazy { coverCache.getCustomCoverFile(data.id) },
                diskCacheKeyLazy = lazy { imageLoader.components.key(data, options)!! },
                getSource = { sourceManager.get(data.source) as? HttpSource },
                callFactoryLazy = callFactoryLazy,
                imageLoader = imageLoader,
            )
        }
    }

    class MangaCoverFactory(
        private val callFactoryLazy: Lazy<Call.Factory>,
        private val coverCache: CoverCache,
        private val sourceManager: SourceManager,
    ) : Fetcher.Factory<MangaCover> {

        override fun create(data: MangaCover, options: Options, imageLoader: ImageLoader): Fetcher {
            return MangaCoverFetcher(
                url = data.url,
                isLibraryManga = data.isMangaFavorite,
                options = options,
                coverFileLazy = lazy { coverCache.getCoverFile(data.url) },
                customCoverFileLazy = lazy { coverCache.getCustomCoverFile(data.mangaId) },
                diskCacheKeyLazy = lazy { imageLoader.components.key(data, options)!! },
                getSource = { sourceManager.get(data.sourceId) as? HttpSource },
                callFactoryLazy = callFactoryLazy,
                imageLoader = imageLoader,
            )
        }
    }

    // INKVERSE pacote 340: capa de anime vinda da
    // fonte, igual ao AnimeCoverFetcher do AniZen
    // reusando este buscador: cliente e cabecalhos
    // da fonte, cache em disco, cache de capa na
    // biblioteca e pedidos iguais juntos.
    class AnimeSourceCoverFactory(
        private val callFactoryLazy: Lazy<Call.Factory>,
        private val coverCache: CoverCache,
        private val getAnimeSource: (Long) -> AnimeHttpSource?,
    ) : Fetcher.Factory<CapaFonteAnime> {

        override fun create(data: CapaFonteAnime, options: Options, imageLoader: ImageLoader): Fetcher {
            return MangaCoverFetcher(
                url = data.url,
                isLibraryManga = data.naBiblioteca,
                options = options,
                coverFileLazy = lazy { coverCache.getCoverFile(data.url) },
                diskCacheKeyLazy = lazy { imageLoader.components.key(data, options)!! },
                getSource = { null },
                getAnimeSource = { getAnimeSource(data.fonteId) },
                callFactoryLazy = callFactoryLazy,
                imageLoader = imageLoader,
            )
        }
    }

    class ChapterThumbnailFactory(
        private val callFactoryLazy: Lazy<Call.Factory>,
        private val sourceManager: SourceManager,
    ) : Fetcher.Factory<ChapterThumbnailImage> {

        override fun create(data: ChapterThumbnailImage, options: Options, imageLoader: ImageLoader): Fetcher {
            return MangaCoverFetcher(
                url = data.url,
                isLibraryManga = false,
                options = options,
                diskCacheKeyLazy = lazy { imageLoader.components.key(data, options)!! },
                getSource = { sourceManager.get(data.sourceId) as? HttpSource },
                callFactoryLazy = callFactoryLazy,
                imageLoader = imageLoader,
            )
        }
    }

    companion object {
        val USE_CUSTOM_COVER_KEY = Extras.Key(true)

        private val CACHE_CONTROL_NO_STORE = CacheControl.Builder().noStore().build()
        private val CACHE_CONTROL_NO_NETWORK_NO_CACHE = CacheControl.Builder().noCache().onlyIfCached().build()

        private const val HTTP_NOT_MODIFIED = 304

        private val concurrentRequests = DeDupeConcurrentRequests<FetchResult>()
    }
}

data class ChapterThumbnailImage(val sourceId: Long, val url: String)

// INKVERSE pacote 340: capa de anime da fonte com
// a fonte junto, pra baixar com o cliente e os
// cabecalhos dela em vez da URL crua.
data class CapaFonteAnime(
    val fonteId: Long,
    val url: String,
    val naBiblioteca: Boolean = false,
)

class CapaFonteAnimeKeyer : Keyer<CapaFonteAnime> {
    override fun key(data: CapaFonteAnime, options: Options): String {
        return "${data.fonteId};${data.url}"
    }
}
