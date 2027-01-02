# Pacote 340 - Capas das fontes carregando
# mais rapido e com menos falhas.
#
# Print dele de 2027-01-02 00:57: fonte de
# anime aberta com a grade inteira sem capa,
# so titulo e selo. "Melhorer o carregamento
# das imagens das fontes".
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la a capa
# de anime e um modelo proprio
# (AnimeCover/AnimeCoverFetcher), baixado com
# o cliente e os cabecalhos da fonte, com
# cache em disco de 500 MB e o cache aquecido
# na abertura. No INKVERSE o manga ja fazia
# isso (MangaCoverFetcher), mas o anime
# passava a URL crua pro Coil: sem cliente da
# fonte, sem cabecalho (Referer/User-Agent da
# extensao), sem cache de capa da biblioteca
# e sem juntar pedidos iguais. Fonte que
# protege a imagem devolvia erro e a grade
# ficava vazia. Alem disso o buscador tentava
# uma vez so e endereco relativo ou sem
# protocolo (//cdn...) virava erro.
#
# Entrou, nos dois lados: capa de anime da
# fonte vira modelo proprio (CapaFonteAnime)
# reusando o mesmo buscador do manga, com
# cliente/cabecalhos da fonte de anime, cache
# em disco, cache de capa quando esta na
# biblioteca e pedidos iguais juntos; usado
# na fonte aberta (grade e lista), busca
# global, Feed e busca unificada (que no
# manga tambem passava URL crua e agora usa
# o modelo de capa do manga). Buscador ganha
# nova tentativa em falha passageira
# (403/429/5xx/sem rede), endereco sem
# protocolo e relativo resolvidos contra o
# site da fonte e &amp; desfeito. Cache de
# imagem em disco explicito de 500 MB igual
# ao AniZen, aquecido em segundo plano na
# abertura pra primeira grade nao travar.
# Tamanho pedido continua o da celula (o Coil
# reduz pra grade), 8 buscas e 3 decodificacoes
# em paralelo como ja era, igual ao AniZen.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 339" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 339 ainda nao aplicado; abortando sem escrever.")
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


FETCHER = "app/src/main/java/eu/kanade/tachiyomi/data/coil/MangaCoverFetcher.kt"
APP = "app/src/main/java/eu/kanade/tachiyomi/App.kt"
FONTE_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)
BUSCA_GLOBAL = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBuscaGlobal.kt"
)
FEED = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFeed.kt"
UNIFICADA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt"

# 1) Buscador de capas: imports da fonte de
#    anime, da nova tentativa e do endereco
#    relativo.
editar(
    FETCHER,
    "import coil3.fetch.SourceFetchResult\n"
    "import coil3.getOrDefault\n",
    "import coil3.fetch.SourceFetchResult\n"
    "import coil3.getOrDefault\n"
    "import coil3.key.Keyer\n",
)
editar(
    FETCHER,
    "import com.hippo.unifile.UniFile\n"
    "import eu.kanade.tachiyomi.data.cache.CoverCache\n",
    "import com.hippo.unifile.UniFile\n"
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n"
    "import eu.kanade.tachiyomi.data.cache.CoverCache\n",
)
editar(
    FETCHER,
    "import eu.kanade.tachiyomi.source.online.HttpSource\n"
    "import logcat.LogPriority\n",
    "import eu.kanade.tachiyomi.source.online.HttpSource\n"
    "import kotlinx.coroutines.CancellationException\n"
    "import kotlinx.coroutines.delay\n"
    "import logcat.LogPriority\n",
)
editar(
    FETCHER,
    "import java.io.File\n"
    "import java.io.IOException\n",
    "import java.io.File\n"
    "import java.io.IOException\n"
    "import java.net.URI\n",
)

# 2) Buscador aceita a fonte de anime do mesmo
#    jeito que ja aceitava a de manga.
editar(
    FETCHER,
    "    private val diskCacheKeyLazy: Lazy<String>,\n"
    "    private val getSource: suspend () -> HttpSource?,\n"
    "    private val callFactoryLazy: Lazy<Call.Factory>,\n",
    "    private val diskCacheKeyLazy: Lazy<String>,\n"
    "    private val getSource: suspend () -> HttpSource?,\n"
    "    // INKVERSE pacote 340: capa de anime da fonte\n"
    "    // baixa com o cliente e os cabecalhos da\n"
    "    // fonte de anime, igual ao manga e ao\n"
    "    // AniZen. Antes a URL crua ia pro Coil e\n"
    "    // fonte que protege a imagem devolvia erro.\n"
    "    private val getAnimeSource: suspend () -> AnimeHttpSource? = { null },\n"
    "    private val callFactoryLazy: Lazy<Call.Factory>,\n",
)

# 3) Endereco limpo antes de decidir o tipo:
#    espaco e &amp; fora; relativo e sem
#    protocolo nao sao mais erro direto.
editar(
    FETCHER,
    "        // diskCacheKey is thumbnail_url\n"
    "        if (url == null) error(\"No cover specified\")\n"
    "        return when (getResourceType(url)) {\n"
    "            Type.File -> fileLoader(File(url.substringAfter(\"file://\")))\n"
    "            Type.URI -> fileUriLoader(url)\n"
    "            // Requests for the same cover at different sizes or through Manga and MangaCover would each download it\n"
    "            Type.URL -> concurrentRequests.apply(diskCacheKey) { httpLoader() }\n"
    "            null -> error(\"Invalid image\")\n"
    "        }\n",
    "        // diskCacheKey is thumbnail_url\n"
    "        // INKVERSE pacote 340: endereco limpo e\n"
    "        // relativo/sem protocolo resolvido na\n"
    "        // hora de baixar, contra o site da fonte.\n"
    "        val endereco = url?.trim()?.replace(\"&amp;\", \"&\")\n"
    "        if (endereco.isNullOrEmpty()) error(\"No cover specified\")\n"
    "        return when (getResourceType(endereco)) {\n"
    "            Type.File -> {\n"
    "                val arquivo = File(endereco.substringAfter(\"file://\"))\n"
    "                if (arquivo.exists()) {\n"
    "                    fileLoader(arquivo)\n"
    "                } else {\n"
    "                    // Comecando com / e sem arquivo local e\n"
    "                    // endereco relativo do site da fonte.\n"
    "                    concurrentRequests.apply(diskCacheKey) {\n"
    "                        httpLoader(endereco)\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "            Type.URI -> fileUriLoader(endereco)\n"
    "            // Requests for the same cover at different sizes or through Manga and MangaCover would each download it\n"
    "            Type.URL -> concurrentRequests.apply(diskCacheKey) { httpLoader(endereco) }\n"
    "            null -> concurrentRequests.apply(diskCacheKey) { httpLoader(endereco) }\n"
    "        }\n",
)
editar(
    FETCHER,
    "    private suspend fun httpLoader(): FetchResult {\n",
    "    private suspend fun httpLoader(endereco: String): FetchResult {\n",
)
editar(
    FETCHER,
    "            // Fetch from network\n"
    "            val response = executeNetworkRequest()\n",
    "            // Fetch from network\n"
    "            val response = executeNetworkRequest(endereco)\n",
)

# 4) Baixar com cliente/cabecalhos da fonte
#    (manga ou anime), endereco resolvido e
#    uma nova tentativa em falha passageira.
editar(
    FETCHER,
    """    private suspend fun executeNetworkRequest(): Response {
        val source = getSource()
        val client = source?.client ?: callFactoryLazy.value
        val response = client.newCall(newRequest(source)).await()
        if (!response.isSuccessful && response.code != HTTP_NOT_MODIFIED) {
            response.close()
            throw IOException(response.message)
        }
        return response
    }

    private fun newRequest(source: HttpSource?): Request {
        val request = Request.Builder().apply {
            url(url!!)

            val sourceHeaders = source?.headers
            if (sourceHeaders != null) {
                headers(sourceHeaders)
            }
        }
""",
    """    private suspend fun executeNetworkRequest(endereco: String): Response {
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
""",
)
editar(
    FETCHER,
    "            cover.startsWith(\"http\", true) || cover.startsWith(\"Custom-\", true) -> Type.URL\n",
    "            cover.startsWith(\"http\", true) || cover.startsWith(\"Custom-\", true) ||\n"
    "                cover.startsWith(\"//\") -> Type.URL\n",
)

# 5) Fabrica da capa de anime da fonte, no
#    mesmo buscador, e o modelo com a chave
#    dele (fonte + endereco, porque o mesmo
#    endereco pode pedir cabecalho diferente
#    em outra fonte).
editar(
    FETCHER,
    "    class ChapterThumbnailFactory(\n",
    """    // INKVERSE pacote 340: capa de anime vinda da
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
""",
)
editar(
    FETCHER,
    "data class ChapterThumbnailImage(val sourceId: Long, val url: String)\n",
    """data class ChapterThumbnailImage(val sourceId: Long, val url: String)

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
""",
)

# 6) App: registra a capa de anime, cache de
#    imagem em disco de 500 MB igual ao
#    AniZen e cache aquecido na abertura.
editar(
    APP,
    "import coil3.ImageLoader\n"
    "import coil3.SingletonImageLoader\n"
    "import coil3.key.Keyer\n",
    "import coil3.ImageLoader\n"
    "import coil3.SingletonImageLoader\n"
    "import coil3.disk.DiskCache\n"
    "import coil3.key.Keyer\n",
)
editar(
    APP,
    "import eu.kanade.domain.ui.model.setAppCompatDelegateThemeMode\n"
    "import eu.kanade.tachiyomi.core.security.PrivacyPreferences\n",
    "import eu.kanade.domain.ui.model.setAppCompatDelegateThemeMode\n"
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n"
    "import eu.kanade.tachiyomi.core.security.PrivacyPreferences\n",
)
editar(
    APP,
    "import eu.kanade.tachiyomi.data.coil.BufferedSourceFetcher\n"
    "import eu.kanade.tachiyomi.data.coil.ChapterThumbnailImage\n",
    "import eu.kanade.tachiyomi.data.coil.BufferedSourceFetcher\n"
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnimeKeyer\n"
    "import eu.kanade.tachiyomi.data.coil.ChapterThumbnailImage\n",
)
editar(
    APP,
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeAtualizacaoAutomatica\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.ContadorDadosMoveis\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeAtualizacaoAutomatica\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.ContadorDadosMoveis\n",
)
editar(
    APP,
    "import org.conscrypt.Conscrypt\n"
    "import tachiyomi.core.common.i18n.stringResource\n",
    "import okio.Path.Companion.toPath\n"
    "import org.conscrypt.Conscrypt\n"
    "import tachiyomi.core.common.i18n.stringResource\n",
)
editar(
    APP,
    "        Injekt = InjektScope(MetroInjektRegistrar(application = this, graphProvider = this))\n"
    "        graph.inject(this)\n",
    "        Injekt = InjektScope(MetroInjektRegistrar(application = this, graphProvider = this))\n"
    "        graph.inject(this)\n"
    "\n"
    "        // INKVERSE pacote 340: aquece o cache de\n"
    "        // imagem em segundo plano, igual ao\n"
    "        // AniZen, pra primeira grade de capas nao\n"
    "        // travar abrindo o cache em disco.\n"
    "        thread(name = \"ImageCachePreload\") {\n"
    "            runCatching { SingletonImageLoader.get(this).diskCache }\n"
    "        }\n",
)
editar(
    APP,
    "                add(MangaCoverFetcher.ChapterThumbnailFactory(callFactoryLazy, sourceManager))\n",
    "                add(MangaCoverFetcher.ChapterThumbnailFactory(callFactoryLazy, sourceManager))\n"
    "                // INKVERSE pacote 340: capa de anime da\n"
    "                // fonte com cliente/cabecalhos dela.\n"
    "                add(\n"
    "                    MangaCoverFetcher.AnimeSourceCoverFactory(\n"
    "                        callFactoryLazy,\n"
    "                        coverCache,\n"
    "                    ) { fonteId ->\n"
    "                        AnimeFontes.fonte(fonteId)?.fonte as? AnimeHttpSource\n"
    "                    },\n"
    "                )\n",
)
editar(
    APP,
    "                add(MangaCoverKeyer(coverCache))\n"
    "                add(MangaKeyer(coverCache))\n",
    "                add(MangaCoverKeyer(coverCache))\n"
    "                add(MangaKeyer(coverCache))\n"
    "                add(CapaFonteAnimeKeyer())\n",
)
editar(
    APP,
    """            memoryCache(
                MemoryCache.Builder()
                    .maxSizePercent(context)
                    .build(),
            )
""",
    """            memoryCache(
                MemoryCache.Builder()
                    .maxSizePercent(context)
                    .build(),
            )

            // INKVERSE pacote 340: cache de imagem em
            // disco de 500 MB, igual ao AniZen, pra
            // capa ja vista voltar sem baixar de novo
            // ao rolar a fonte e a biblioteca.
            diskCache(
                DiskCache.Builder()
                    .directory(
                        context.cacheDir.resolve("image_cache")
                            .absolutePath.toPath(),
                    )
                    .maxSizeBytes(500L * 1024 * 1024)
                    .build(),
            )
""",
)

# 7) Fonte de anime aberta: grade e lista com
#    a capa da fonte, nao a URL crua.
editar(
    FONTE_ANIME,
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.graphics.painter.ColorPainter\n",
)
editar(
    FONTE_ANIME,
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n"
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n"
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n"
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
)
editar(
    FONTE_ANIME,
    "                                ItemAnimeLista(\n"
    "                                    capaPersonalizada =\n"
    "                                    capasPersonalizadas[anime.url],\n",
    "                                ItemAnimeLista(\n"
    "                                    fonteId = fonteId,\n"
    "                                    capaPersonalizada =\n"
    "                                    capasPersonalizadas[anime.url],\n",
)
editar(
    FONTE_ANIME,
    "                            ItemAnimeGrade(\n"
    "                                capaPersonalizada =\n"
    "                                capasPersonalizadas[anime.url],\n",
    "                            ItemAnimeGrade(\n"
    "                                fonteId = fonteId,\n"
    "                                capaPersonalizada =\n"
    "                                capasPersonalizadas[anime.url],\n",
)
editar(
    FONTE_ANIME,
    "@Composable\n"
    "private fun ItemAnimeGrade(\n"
    "    capaPersonalizada: String?,\n",
    "@Composable\n"
    "private fun ItemAnimeGrade(\n"
    "    fonteId: Long,\n"
    "    capaPersonalizada: String?,\n",
)
editar(
    FONTE_ANIME,
    "@Composable\n"
    "private fun ItemAnimeLista(\n"
    "    capaPersonalizada: String?,\n",
    "@Composable\n"
    "private fun ItemAnimeLista(\n"
    "    fonteId: Long,\n"
    "    capaPersonalizada: String?,\n",
)
# Grade e lista tem o mesmo bloco de capa, so
# muda a indentacao; a troca vale pros dois.
for recuo in ("            ", "                    "):
    bloco_antigo = (
        recuo + "AsyncImage(\n"
        + recuo + "    model = capa,\n"
        + recuo + "    contentDescription = anime.title,\n"
        + recuo + "    contentScale = ContentScale.Crop,\n"
        + recuo + "    modifier = Modifier\n"
        + recuo + "        .fillMaxSize()\n"
        + recuo + "        .alpha(if (naBiblioteca) 0.34f else 1f),\n"
        + recuo + ")\n"
    )
    bloco_novo = (
        recuo + "AsyncImage(\n"
        + recuo + "    // INKVERSE pacote 340: capa com a fonte\n"
        + recuo + "    // junto (cliente/cabecalhos/cache),\n"
        + recuo + "    // nao a URL crua.\n"
        + recuo + "    model = CapaFonteAnime(\n"
        + recuo + "        fonteId = fonteId,\n"
        + recuo + "        url = capa,\n"
        + recuo + "        naBiblioteca = naBiblioteca &&\n"
        + recuo + "            capaPersonalizada == null,\n"
        + recuo + "    ),\n"
        + recuo + "    placeholder = ColorPainter(\n"
        + recuo + "        MaterialTheme.colorScheme.surfaceVariant,\n"
        + recuo + "    ),\n"
        + recuo + "    error = ColorPainter(\n"
        + recuo + "        MaterialTheme.colorScheme.surfaceVariant,\n"
        + recuo + "    ),\n"
        + recuo + "    contentDescription = anime.title,\n"
        + recuo + "    contentScale = ContentScale.Crop,\n"
        + recuo + "    modifier = Modifier\n"
        + recuo + "        .fillMaxSize()\n"
        + recuo + "        .alpha(if (naBiblioteca) 0.34f else 1f),\n"
        + recuo + ")\n"
    )
    editar(FONTE_ANIME, bloco_antigo, bloco_novo)

# 8) Busca global de anime: mesma capa.
editar(
    BUSCA_GLOBAL,
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.graphics.painter.ColorPainter\n",
)
editar(
    BUSCA_GLOBAL,
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n"
    "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
)
editar(
    BUSCA_GLOBAL,
    "                        CapaBuscaGlobal(\n"
    "                            capaPersonalizada =\n"
    "                            capasPersonalizadas[anime.url],\n",
    "                        CapaBuscaGlobal(\n"
    "                            fonteId = fonte.id,\n"
    "                            capaPersonalizada =\n"
    "                            capasPersonalizadas[anime.url],\n",
)
editar(
    BUSCA_GLOBAL,
    "@Composable\n"
    "private fun CapaBuscaGlobal(\n"
    "    capaPersonalizada: String?,\n",
    "@Composable\n"
    "private fun CapaBuscaGlobal(\n"
    "    fonteId: Long,\n"
    "    capaPersonalizada: String?,\n",
)
editar(
    BUSCA_GLOBAL,
    """            AsyncImage(
                model = capa,
                contentDescription = anime.title,
""",
    """            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto, nao a URL crua.
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = naBiblioteca &&
                        capaPersonalizada == null,
                ),
                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                contentDescription = anime.title,
""",
)

# 9) Feed de anime: mesma capa.
editar(
    FEED,
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.graphics.painter.ColorPainter\n",
)
editar(
    FEED,
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n"
    "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
)
editar(
    FEED,
    "                        CapaFeed(\n"
    "                            capaPersonalizada =\n"
    "                            capasPersonalizadas[anime.url],\n",
    "                        CapaFeed(\n"
    "                            fonteId = salva.fonteId,\n"
    "                            capaPersonalizada =\n"
    "                            capasPersonalizadas[anime.url],\n",
)
editar(
    FEED,
    "@Composable\n"
    "private fun CapaFeed(\n"
    "    capaPersonalizada: String?,\n",
    "@Composable\n"
    "private fun CapaFeed(\n"
    "    fonteId: Long,\n"
    "    capaPersonalizada: String?,\n",
)
editar(
    FEED,
    """            AsyncImage(
                model = capa,
                contentDescription = anime.title,
""",
    """            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto, nao a URL crua.
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = naBiblioteca &&
                        capaPersonalizada == null,
                ),
                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                contentDescription = anime.title,
""",
)

# 10) Busca unificada: anime com a capa da
#     fonte e manga com o modelo de capa do
#     manga, nenhum dos dois com URL crua.
editar(
    UNIFICADA,
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.graphics.painter.ColorPainter\n",
)
editar(
    UNIFICADA,
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.tachiyomi.source.Source\n",
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime\n"
    "import eu.kanade.tachiyomi.source.Source\n",
)
editar(
    UNIFICADA,
    "import tachiyomi.domain.manga.model.Manga\n",
    "import tachiyomi.domain.manga.model.Manga\n"
    "import tachiyomi.domain.manga.model.asMangaCover\n",
)
editar(
    UNIFICADA,
    "                        CapaBuscaUnificada(\n"
    "                            midia = resultado.midia,\n"
    "                            item = item,\n",
    "                        CapaBuscaUnificada(\n"
    "                            midia = resultado.midia,\n"
    "                            fonteId = resultado.fonteId,\n"
    "                            item = item,\n",
)
editar(
    UNIFICADA,
    "@Composable\n"
    "private fun CapaBuscaUnificada(\n"
    "    midia: Int,\n"
    "    item: ItemBuscaUnificada,\n",
    "@Composable\n"
    "private fun CapaBuscaUnificada(\n"
    "    midia: Int,\n"
    "    fonteId: Long,\n"
    "    item: ItemBuscaUnificada,\n",
)
editar(
    UNIFICADA,
    """            AsyncImage(
                model = item.capa,
                contentDescription = item.titulo,
""",
    """            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto dos dois lados, nao a URL crua.
                model = if (midia == MIDIA_ANIME) {
                    CapaFonteAnime(
                        fonteId = fonteId,
                        url = item.capa,
                        naBiblioteca = item.naBiblioteca,
                    )
                } else {
                    item.manga?.asMangaCover() ?: item.capa
                },
                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                contentDescription = item.titulo,
""",
)

# 11) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-CAPAS-FONTES-340.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Capas das fontes mais rapidas (340)\n"
        "\n"
        "Print dele de 2027-01-02: fonte de anime\n"
        "aberta com a grade inteira sem capa. Pedido:\n"
        "melhorar o carregamento das imagens das\n"
        "fontes. AniZen conferido no repositorio\n"
        "(github.com/salmanbappi/AniZen, LICENSE\n"
        "Apache 2.0, adaptar com credito).\n"
        "\n"
        "Como o AniZen faz: capa de anime e modelo\n"
        "proprio (AnimeCover) baixado por buscador\n"
        "proprio (AnimeCoverFetcher) com o cliente e\n"
        "os cabecalhos da fonte, cache em disco de\n"
        "500 MB, cache aquecido na abertura, 8\n"
        "buscas e 3 decodificacoes em paralelo.\n"
        "\n"
        "O que segurava aqui: o manga ja tinha esse\n"
        "buscador, mas o anime passava a URL crua\n"
        "pro Coil na fonte aberta, busca global,\n"
        "Feed e busca unificada (o manga da busca\n"
        "unificada tambem). Sem cliente/cabecalhos\n"
        "da fonte, fonte que protege a imagem\n"
        "devolve erro e a grade fica vazia; sem\n"
        "cache de capa da biblioteca nem pedidos\n"
        "iguais juntos, rolava baixando de novo. O\n"
        "buscador tentava uma vez so e endereco\n"
        "relativo ou sem protocolo virava erro. O\n"
        "cache em disco do Coil nao tinha tamanho\n"
        "explicito nem aquecimento.\n"
        "\n"
        "Entrou: CapaFonteAnime reusando o buscador\n"
        "do manga com a fonte de anime (cliente,\n"
        "cabecalhos, cache em disco, cache de capa\n"
        "na biblioteca, pedidos iguais juntos),\n"
        "usado na fonte aberta, busca global, Feed\n"
        "e busca unificada; manga da busca\n"
        "unificada usa o modelo de capa do manga.\n"
        "Buscador com nova tentativa em 403/429/5xx\n"
        "e falha de rede, endereco sem protocolo e\n"
        "relativo resolvidos contra o site da fonte\n"
        "e &amp; desfeito, dos dois lados. Cache em\n"
        "disco de 500 MB igual ao AniZen, aquecido\n"
        "em segundo plano na abertura. Tamanho\n"
        "pedido continua o da celula da grade.\n"
        "\n"
        "Limite honesto: capa que a fonte nao tem,\n"
        "endereco quebrado ou site fora do ar\n"
        "continua sem imagem; a nova tentativa\n"
        "ajuda em falha passageira, nao cria capa.\n"
        "Outras telas de anime ainda passam URL\n"
        "crua (biblioteca, detalhes, historico) e\n"
        "entram em fatia seguinte se ele pedir.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 340" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 340\n"
        "- Capas das fontes carregando mais rapido\n"
        "  e com menos falhas, print dele de\n"
        "  2027-01-02 com a grade da fonte sem\n"
        "  capa nenhuma. AniZen conferido no\n"
        "  repositorio, Apache 2.0 com credito: la\n"
        "  a capa de anime baixa com cliente e\n"
        "  cabecalhos da fonte e cache em disco de\n"
        "  500 MB; aqui o manga ja fazia e o anime\n"
        "  passava a URL crua pro Coil. Capa de\n"
        "  anime da fonte vira modelo proprio\n"
        "  reusando o buscador do manga (cliente,\n"
        "  cabecalhos, cache, pedidos iguais\n"
        "  juntos) na fonte aberta, busca global,\n"
        "  Feed e busca unificada; manga da busca\n"
        "  unificada usa o modelo de capa dele.\n"
        "  Buscador ganha nova tentativa em falha\n"
        "  passageira e resolve endereco relativo\n"
        "  e sem protocolo dos dois lados. Cache\n"
        "  de imagem de 500 MB aquecido na\n"
        "  abertura, igual ao AniZen.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "As capas das fontes carregam mais rápido e com menos falhas"
if guarda not in texto:
    item = (
        "- " + guarda + ": a capa de anime agora baixa do mesmo "
        "jeito que a de mangá, com o acesso da própria fonte e "
        "cache, tenta de novo quando a fonte falha uma vez e "
        "capa já vista volta sem baixar outra vez.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Source covers load faster with fewer failures" not in texto:
    item = (
        "- Source covers load faster with fewer failures: anime "
        "covers now download the same way manga covers do, with "
        "the source's own access and cache, retry once when the "
        "source fails, and covers you have seen come back without "
        "downloading again.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 340 aplicado.")
