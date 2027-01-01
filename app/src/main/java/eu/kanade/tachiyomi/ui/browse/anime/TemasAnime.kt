package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.net.toUri
import eu.kanade.tachiyomi.ui.player.AniSkip
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.util.concurrent.TimeUnit

// INKVERSE pacote 287: aberturas e encerramentos
// nos detalhes do anime, comportamento do AnymeX
// (MIT) com codigo proprio. O anime e casado no
// AniList pela mesma pontuacao do elenco/trailer
// e as musicas vem da base publica do
// AnimeThemes (sem conta nem chave), pelo id do
// MyAnimeList que o AniList devolve. Tocar numa
// musica abre o video dela no navegador/player
// do aparelho. Cache por anime (30 dias com
// musicas, 7 sem). So sai do aparelho o titulo.

data class ItemTemaAnime(
    val tipo: String,
    val musica: String,
    val artista: String?,
    val episodios: String?,
    val video: String?,
)

object TemasAnime {

    private const val PREFS_CACHE = "inkverse_temas"
    private const val URL_ANILIST = "https://graphql.anilist.co"
    private const val URL_TEMAS = "https://api.animethemes.moe/anime"
    private const val VALIDADE_COM_MS = 30L * 24 * 60 * 60 * 1000
    private const val VALIDADE_SEM_MS = 7L * 24 * 60 * 60 * 1000
    private const val PONTOS_MINIMOS = 78.0
    private const val MAX_ITENS = 30

    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(10, TimeUnit.SECONDS)
            .callTimeout(15, TimeUnit.SECONDS)
            .build()
    }

    // Bloqueante: chamar em IO. Lista vazia quando
    // nao ha musicas (ou o titulo nao casou com
    // seguranca) e null quando a busca falhou sem
    // cache, pra tela avisar em portugues.
    fun buscar(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        titulo: String,
    ): List<ItemTemaAnime>? {
        if (titulo.isBlank()) return emptyList()
        val chave = "f" + fonteId + "|" + animeUrl
        val prefs = runCatching {
            context.getSharedPreferences(
                PREFS_CACHE,
                Context.MODE_PRIVATE,
            )
        }.getOrNull()
        val guardado = runCatching {
            prefs?.getString(chave, null)
        }.getOrNull()
        var cacheVencido: List<ItemTemaAnime>? = null
        if (guardado != null) {
            val partes = guardado.split("|", limit = 2)
            val quando = partes.getOrNull(0)?.toLongOrNull() ?: 0L
            val lista = interpretarCache(partes.getOrNull(1).orEmpty())
            if (lista != null) {
                val validade = if (lista.isEmpty()) {
                    VALIDADE_SEM_MS
                } else {
                    VALIDADE_COM_MS
                }
                if (System.currentTimeMillis() - quando < validade) {
                    return lista
                }
                cacheVencido = lista
            }
        }
        val encontrado = buscarFora(titulo)
            ?: return cacheVencido?.takeIf { it.isNotEmpty() }
        runCatching {
            prefs?.edit()
                ?.putString(
                    chave,
                    System.currentTimeMillis().toString() +
                        "|" + serializarCache(encontrado),
                )
                ?.apply()
        }
        return encontrado
    }

    private fun buscarFora(titulo: String): List<ItemTemaAnime>? {
        val idMal = idMalDoTitulo(titulo) ?: return null
        if (idMal <= 0) return emptyList()
        val endereco = URL_TEMAS.toHttpUrl().newBuilder()
            .addQueryParameter(
                "include",
                "animethemes.song.artists," +
                    "animethemes.animethemeentries.videos",
            )
            .addQueryParameter("filter[has]", "resources")
            .addQueryParameter("filter[site]", "myanimelist")
            .addQueryParameter("filter[external_id]", idMal.toString())
            .build()
        val requisicao = Request.Builder()
            .url(endereco)
            .header("Accept", "application/json")
            .header("User-Agent", "INKVERSE (Android)")
            .build()
        val texto = runCatching {
            cliente.newCall(requisicao).execute().use { resposta ->
                if (!resposta.isSuccessful) return@use null
                resposta.body.string().takeIf { it.isNotBlank() }
            }
        }.getOrNull() ?: return null
        val animes = runCatching {
            JSONObject(texto).optJSONArray("anime")
        }.getOrNull() ?: return null
        val temas = animes.optJSONObject(0)
            ?.optJSONArray("animethemes") ?: return emptyList()
        val itens = mutableListOf<ItemTemaAnime>()
        for (indice in 0 until temas.length()) {
            val tema = temas.optJSONObject(indice) ?: continue
            val musica = tema.optJSONObject("song")
                ?.optString("title").orEmpty()
            if (musica.isBlank()) continue
            val artistas = tema.optJSONObject("song")
                ?.optJSONArray("artists")
            val nomes = mutableListOf<String>()
            if (artistas != null) {
                for (posicao in 0 until artistas.length()) {
                    val nome = artistas.optJSONObject(posicao)
                        ?.optString("name").orEmpty()
                    if (nome.isNotBlank()) nomes.add(nome)
                }
            }
            val entrada = tema.optJSONArray("animethemeentries")
                ?.optJSONObject(0)
            val video = entrada?.optJSONArray("videos")
                ?.optJSONObject(0)?.optString("link")
                ?.takeIf { it.startsWith("https://") }
            val tipoBase = tema.optString("type").uppercase()
            val sequencia = tema.optInt("sequence", 0)
            itens.add(
                ItemTemaAnime(
                    tipo = if (sequencia > 1) {
                        tipoBase + sequencia
                    } else {
                        tipoBase
                    },
                    musica = musica,
                    artista = nomes.joinToString(", ")
                        .takeIf { it.isNotBlank() },
                    episodios = entrada?.optString("episodes")
                        ?.takeIf { it.isNotBlank() && it != "null" },
                    video = video,
                ),
            )
            if (itens.size >= MAX_ITENS) break
        }
        return itens.sortedWith(
            compareBy({ !it.tipo.startsWith("OP") }, { it.tipo }),
        )
    }

    // Casa o titulo no AniList igual ao elenco e
    // devolve o id do MyAnimeList; 0 quando nao
    // casou com seguranca, null quando falhou.
    private fun idMalDoTitulo(titulo: String): Int? {
        val consulta = "query (\$busca: String) { " +
            "Page(page: 1, perPage: 10) { " +
            "media(search: \$busca, type: ANIME, " +
            "sort: SEARCH_MATCH) { " +
            "idMal title { romaji english native } " +
            "synonyms } } }"
        val corpo = JSONObject()
            .put("query", consulta)
            .put("variables", JSONObject().put("busca", titulo))
        val requisicao = Request.Builder()
            .url(URL_ANILIST)
            .header("Accept", "application/json")
            .header("User-Agent", "INKVERSE (Android)")
            .post(
                corpo.toString().toRequestBody(
                    "application/json; charset=utf-8".toMediaType(),
                ),
            )
            .build()
        val texto = runCatching {
            cliente.newCall(requisicao).execute().use { resposta ->
                if (!resposta.isSuccessful) return@use null
                resposta.body.string().takeIf { it.isNotBlank() }
            }
        }.getOrNull() ?: return null
        val midias = runCatching {
            JSONObject(texto)
                .optJSONObject("data")
                ?.optJSONObject("Page")
                ?.optJSONArray("media")
        }.getOrNull() ?: return null
        val buscado = AniSkip.normalizar(titulo)
        var melhor: JSONObject? = null
        var melhorPontos = 0.0
        for (indice in 0 until midias.length()) {
            val midia = midias.optJSONObject(indice) ?: continue
            val pontos = nomesDe(midia).maxOfOrNull { nome ->
                TrailerAnime.pontuar(buscado, AniSkip.normalizar(nome))
            } ?: 0.0
            if (pontos > melhorPontos) {
                melhorPontos = pontos
                melhor = midia
            }
        }
        if (melhorPontos < PONTOS_MINIMOS) return 0
        return melhor?.optInt("idMal", 0) ?: 0
    }

    private fun nomesDe(midia: JSONObject): List<String> {
        val nomes = mutableListOf<String>()
        val titulos = midia.optJSONObject("title")
        if (titulos != null) {
            for (campo in listOf("romaji", "english", "native")) {
                val nome = titulos.optString(campo)
                if (nome.isNotBlank()) nomes.add(nome)
            }
        }
        val sinonimos = midia.optJSONArray("synonyms")
        if (sinonimos != null) {
            for (posicao in 0 until sinonimos.length()) {
                val nome = sinonimos.optString(posicao)
                if (nome.isNotBlank()) nomes.add(nome)
            }
        }
        return nomes
    }

    private fun serializarCache(itens: List<ItemTemaAnime>): String {
        val lista = JSONArray()
        itens.forEach { item ->
            lista.put(
                JSONObject()
                    .put("tipo", item.tipo)
                    .put("musica", item.musica)
                    .put("artista", item.artista ?: JSONObject.NULL)
                    .put("episodios", item.episodios ?: JSONObject.NULL)
                    .put("video", item.video ?: JSONObject.NULL),
            )
        }
        return lista.toString()
    }

    private fun interpretarCache(texto: String): List<ItemTemaAnime>? {
        if (texto.isBlank()) return null
        val lista = runCatching { JSONArray(texto) }.getOrNull()
            ?: return null
        val itens = mutableListOf<ItemTemaAnime>()
        for (indice in 0 until lista.length()) {
            val objeto = lista.optJSONObject(indice) ?: continue
            val musica = objeto.optString("musica")
            if (musica.isBlank()) continue
            itens.add(
                ItemTemaAnime(
                    tipo = objeto.optString("tipo"),
                    musica = musica,
                    artista = objeto.optString("artista")
                        .takeIf { it.isNotBlank() && it != "null" },
                    episodios = objeto.optString("episodios")
                        .takeIf { it.isNotBlank() && it != "null" },
                    video = objeto.optString("video")
                        .takeIf { it.startsWith("https://") },
                ),
            )
        }
        return itens
    }
}

@Composable
fun SecaoTemasAnime(
    fonteId: Long,
    animeUrl: String,
    titulo: String,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var carregando by remember { mutableStateOf(true) }
    var itens by remember {
        mutableStateOf<List<ItemTemaAnime>>(emptyList())
    }
    var erro by remember { mutableStateOf(false) }

    fun carregar() {
        if (titulo.isBlank()) return
        carregando = true
        erro = false
        escopo.launch {
            val resultado = withContext(Dispatchers.IO) {
                runCatching {
                    TemasAnime.buscar(context, fonteId, animeUrl, titulo)
                }.getOrNull()
            }
            carregando = false
            if (resultado == null) {
                erro = true
            } else {
                itens = resultado
            }
        }
    }

    LaunchedEffect(fonteId, animeUrl, titulo) { carregar() }

    if (titulo.isBlank()) return
    if (!carregando && !erro && itens.isEmpty()) return

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Spacer(Modifier.height(8.dp))
        Text(
            text = stringResource(MR.strings.ink_temas_titulo),
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
        )
        Text(
            text = stringResource(MR.strings.ink_temas_dica),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        when {
            carregando && itens.isEmpty() -> {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    modifier = Modifier.padding(vertical = 8.dp),
                ) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                        strokeWidth = 2.dp,
                    )
                    Text(
                        text = stringResource(
                            MR.strings.ink_temas_buscando,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
            erro && itens.isEmpty() -> {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(
                        text = stringResource(MR.strings.ink_temas_erro),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                    TextButton(onClick = { carregar() }) {
                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                    }
                }
            }
            else -> {
                itens.forEach { item ->
                    LinhaTemaAnime(item = item)
                }
            }
        }
    }
}

@Composable
private fun LinhaTemaAnime(item: ItemTemaAnime) {
    val context = LocalContext.current
    val rotuloTipo = when {
        item.tipo.startsWith("OP") -> stringResource(
            MR.strings.ink_temas_abertura,
        ) + item.tipo.removePrefix("OP")
        item.tipo.startsWith("ED") -> stringResource(
            MR.strings.ink_temas_encerramento,
        ) + item.tipo.removePrefix("ED")
        else -> item.tipo
    }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(enabled = item.video != null) {
                val endereco = item.video ?: return@clickable
                runCatching {
                    context.startActivity(
                        Intent(Intent.ACTION_VIEW, endereco.toUri()),
                    )
                }
            }
            .padding(vertical = 4.dp),
    ) {
        Text(
            text = rotuloTipo + " · " + item.musica,
            style = MaterialTheme.typography.bodyLarge,
        )
        val detalhe = listOfNotNull(
            item.artista,
            item.episodios?.let { "Ep. " + it },
        ).joinToString(" · ")
        if (detalhe.isNotBlank()) {
            Text(
                text = detalhe,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}
