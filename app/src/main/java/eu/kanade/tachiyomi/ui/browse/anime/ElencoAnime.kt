package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.ui.player.AniSkip
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.util.concurrent.TimeUnit

// INKVERSE pacote 101 (item 30 do PDF de sugestoes):
// elenco e personagens nos detalhes do anime. A
// lista vem da busca publica do AniList (sem login,
// mesma rota dos pacotes 98 a 100), casando o titulo
// com a mesma pontuacao do trailer/AniSkip pra nao
// mostrar o elenco de outro anime. Personagem com
// foto e papel, e o dublador japones quando o
// AniList tem. Cache por anime no aparelho (30 dias
// com elenco, 7 dias sem). So sai do aparelho o
// titulo.

data class ItemElencoAnime(
    val id: Int,
    val personagem: String,
    val foto: String?,
    val papel: String?,
    val dublador: String?,
)

object ElencoAnime {

    private const val PREFS_CACHE = "inkverse_elenco"
    private const val URL_ANILIST = "https://graphql.anilist.co"
    private const val VALIDADE_COM_MS = 30L * 24 * 60 * 60 * 1000
    private const val VALIDADE_SEM_MS = 7L * 24 * 60 * 60 * 1000
    private const val PONTOS_MINIMOS = 78.0
    private const val MAX_ITENS = 24

    // Cliente proprio, sem cookie nem cabecalho do
    // app: a consulta e publica e nao pede conta.
    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(10, TimeUnit.SECONDS)
            .callTimeout(15, TimeUnit.SECONDS)
            .build()
    }

    // Bloqueante: chamar em IO. Devolve o elenco,
    // lista vazia quando o AniList nao tem
    // personagens pra este anime (ou o titulo nao
    // casou com seguranca) e null quando a busca
    // falhou e nao ha cache, pra tela avisar em
    // portugues. Falha com cache vencido mostra o
    // cache em vez de sumir.
    fun buscar(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        titulo: String,
    ): List<ItemElencoAnime>? {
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
        var cacheVencido: List<ItemElencoAnime>? = null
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
        val encontrado = buscarNoAniList(titulo)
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

    private fun buscarNoAniList(titulo: String): List<ItemElencoAnime>? {
        val consulta = "query (\$busca: String) { " +
            "Page(page: 1, perPage: 10) { " +
            "media(search: \$busca, type: ANIME, " +
            "sort: SEARCH_MATCH) { " +
            "id title { romaji english native } synonyms " +
            "characters(sort: [ROLE, RELEVANCE], " +
            "perPage: " + MAX_ITENS + ") { edges { role " +
            "node { id name { full } image { large } } " +
            "voiceActors(language: JAPANESE) { " +
            "name { full } } } } } } }"
        val corpo = JSONObject()
            .put("query", consulta)
            .put("variables", JSONObject().put("busca", titulo))
        val midias = pedirMidias(corpo) ?: return null
        val buscado = AniSkip.normalizar(titulo)
        var atual: JSONObject? = null
        var melhorPontos = 0.0
        for (indice in 0 until midias.length()) {
            val midia = midias.optJSONObject(indice) ?: continue
            val pontos = nomesDe(midia).maxOfOrNull { nome ->
                TrailerAnime.pontuar(buscado, AniSkip.normalizar(nome))
            } ?: 0.0
            if (pontos > melhorPontos) {
                melhorPontos = pontos
                atual = midia
            }
        }
        // So aceita match razoavel, igual ao trailer:
        // abaixo disso e outro anime e o elenco dele
        // seria pior que nao mostrar secao nenhuma.
        val raiz = atual?.takeIf { melhorPontos >= PONTOS_MINIMOS }
            ?: return emptyList()
        val arestas = raiz.optJSONObject("characters")
            ?.optJSONArray("edges") ?: return emptyList()
        val itens = mutableListOf<ItemElencoAnime>()
        val vistos = mutableSetOf<Int>()
        for (indice in 0 until arestas.length()) {
            val aresta = arestas.optJSONObject(indice) ?: continue
            val no = aresta.optJSONObject("node") ?: continue
            val id = no.optInt("id", 0)
            if (id == 0 || id in vistos) continue
            val nome = no.optJSONObject("name")
                ?.optString("full").orEmpty()
            if (nome.isBlank()) continue
            vistos.add(id)
            val dubladores = aresta.optJSONArray("voiceActors")
            val dublador = dubladores?.optJSONObject(0)
                ?.optJSONObject("name")
                ?.optString("full")
                ?.takeIf { it.isNotBlank() }
            itens.add(
                ItemElencoAnime(
                    id = id,
                    personagem = nome,
                    foto = no.optJSONObject("image")
                        ?.optString("large")
                        ?.takeIf { it.isNotBlank() },
                    papel = aresta.optString("role")
                        .takeIf { it.isNotBlank() },
                    dublador = dublador,
                ),
            )
            if (itens.size >= MAX_ITENS) break
        }
        return itens
    }

    private fun pedirMidias(corpo: JSONObject): JSONArray? {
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
        return runCatching {
            JSONObject(texto)
                .optJSONObject("data")
                ?.optJSONObject("Page")
                ?.optJSONArray("media")
        }.getOrNull()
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

    private fun serializarCache(itens: List<ItemElencoAnime>): String {
        val lista = JSONArray()
        itens.forEach { item ->
            lista.put(
                JSONObject()
                    .put("id", item.id)
                    .put("personagem", item.personagem)
                    .put("foto", item.foto ?: JSONObject.NULL)
                    .put("papel", item.papel ?: JSONObject.NULL)
                    .put("dublador", item.dublador ?: JSONObject.NULL),
            )
        }
        return lista.toString()
    }

    private fun interpretarCache(texto: String): List<ItemElencoAnime>? {
        if (texto.isBlank()) return null
        val lista = runCatching { JSONArray(texto) }.getOrNull()
            ?: return null
        val itens = mutableListOf<ItemElencoAnime>()
        for (indice in 0 until lista.length()) {
            val objeto = lista.optJSONObject(indice) ?: continue
            val nome = objeto.optString("personagem")
            if (nome.isBlank()) continue
            itens.add(
                ItemElencoAnime(
                    id = objeto.optInt("id", 0),
                    personagem = nome,
                    foto = objeto.optString("foto")
                        .takeIf { it.isNotBlank() && it != "null" },
                    papel = objeto.optString("papel")
                        .takeIf { it.isNotBlank() && it != "null" },
                    dublador = objeto.optString("dublador")
                        .takeIf { it.isNotBlank() && it != "null" },
                ),
            )
        }
        return itens
    }
}

@Composable
fun SecaoElencoAnime(
    fonteId: Long,
    animeUrl: String,
    titulo: String,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var carregando by remember { mutableStateOf(true) }
    var itens by remember {
        mutableStateOf<List<ItemElencoAnime>>(emptyList())
    }
    var erro by remember { mutableStateOf(false) }

    fun carregar() {
        if (titulo.isBlank()) return
        carregando = true
        erro = false
        escopo.launch {
            val resultado = withContext(Dispatchers.IO) {
                runCatching {
                    ElencoAnime.buscar(context, fonteId, animeUrl, titulo)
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

    // Sem personagens no AniList a secao some, igual
    // aos relacionados; erro mostra o aviso com
    // tentar de novo, sem botao morto.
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
            text = stringResource(MR.strings.ink_elenco_titulo),
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
        )
        Text(
            text = stringResource(MR.strings.ink_elenco_dica),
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
                            MR.strings.ink_elenco_buscando,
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
                        text = stringResource(MR.strings.ink_elenco_erro),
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
                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    items(itens, key = { item -> item.id }) { item ->
                        CartaoElencoAnime(item = item)
                    }
                }
            }
        }
    }
}

@Composable
private fun CartaoElencoAnime(item: ItemElencoAnime) {
    Column(modifier = Modifier.width(110.dp)) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .aspectRatio(2f / 3f)
                .clip(
                    RoundedCornerShape(
                        LocalAppLayout.current.cantoCapa,
                    ),
                )
                .background(MaterialTheme.colorScheme.surfaceVariant),
            contentAlignment = Alignment.Center,
        ) {
            if (!item.foto.isNullOrBlank()) {
                AsyncImage(
                    model = item.foto,
                    contentDescription = item.personagem,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = item.personagem.take(1).uppercase(),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(6.dp))
        Text(
            text = item.personagem,
            style = MaterialTheme.typography.bodySmall,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            fontWeight = FontWeight.Bold,
        )
        val papelTexto = when (item.papel) {
            "MAIN" -> stringResource(MR.strings.ink_elenco_principal)
            "SUPPORTING" -> stringResource(MR.strings.ink_elenco_apoio)
            "BACKGROUND" -> stringResource(MR.strings.ink_elenco_fundo)
            else -> null
        }
        if (papelTexto != null) {
            Text(
                text = papelTexto,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        if (!item.dublador.isNullOrBlank()) {
            Text(
                text = item.dublador,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.primary,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}
