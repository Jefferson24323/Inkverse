package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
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

// INKVERSE pacote 100 (item 29 do PDF de sugestoes):
// ordem certa pra assistir nos detalhes do anime.
// A franquia vem das relacoes da busca publica do
// AniList (sem login, mesma rota dos pacotes 98 e
// 99), casando o titulo com a mesma pontuacao do
// trailer/AniSkip pra nao montar a ordem de outro
// anime, e seguindo prequelas e continuacoes por
// ate tres saltos. A lista sai ordenada pela data
// de lancamento, com o anime atual marcado; tocar
// num outro busca ele nas fontes instaladas.
// Cache por anime no aparelho (30 dias com ordem,
// 7 dias sem). So sai do aparelho o titulo.

data class ItemOrdemAnime(
    val id: Int,
    val titulo: String,
    val tituloBusca: String,
    val capa: String?,
    val formato: String?,
    val ano: Int,
    val dataOrdenacao: Int,
    val relacao: String?,
    val atual: Boolean,
)

object OrdemAnime {

    private const val PREFS_CACHE = "inkverse_ordem"
    private const val URL_ANILIST = "https://graphql.anilist.co"
    private const val VALIDADE_COM_MS = 30L * 24 * 60 * 60 * 1000
    private const val VALIDADE_SEM_MS = 7L * 24 * 60 * 60 * 1000
    private const val PONTOS_MINIMOS = 78.0
    private const val MAX_ITENS = 40
    private const val MAX_SALTOS = 3

    // Relacoes que fazem parte da franquia pra
    // assistir: prequela, continuacao, historia
    // paralela, derivado, versao alternativa,
    // resumo, obra principal e compilacao. Filme e
    // especial entram pelo formato. Adaptacao e
    // obra de origem (manga) ficam fora.
    private val RELACOES = setOf(
        "PREQUEL",
        "SEQUEL",
        "SIDE_STORY",
        "SPIN_OFF",
        "ALTERNATIVE",
        "SUMMARY",
        "PARENT",
        "COMPILATION",
    )

    private const val CAMPOS =
        "id title { romaji english native } synonyms " +
            "format startDate { year month day } " +
            "coverImage { large } " +
            "relations { edges { relationType node { " +
            "id type title { romaji english } format " +
            "startDate { year month day } " +
            "coverImage { large } } } }"

    // Cliente proprio, sem cookie nem cabecalho do
    // app: a consulta e publica e nao pede conta.
    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(10, TimeUnit.SECONDS)
            .callTimeout(15, TimeUnit.SECONDS)
            .build()
    }

    // Bloqueante: chamar em IO. Devolve a franquia
    // ordenada (o atual marcado), lista vazia
    // quando o AniList nao tem relacao pra este
    // anime (ou o titulo nao casou com seguranca)
    // e null quando a busca falhou e nao ha cache,
    // pra tela avisar em portugues. Falha com cache
    // vencido mostra o cache em vez de sumir.
    fun buscar(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        titulo: String,
    ): List<ItemOrdemAnime>? {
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
        var cacheVencido: List<ItemOrdemAnime>? = null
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

    private fun buscarNoAniList(titulo: String): List<ItemOrdemAnime>? {
        val consulta = "query (\$busca: String) { " +
            "Page(page: 1, perPage: 10) { " +
            "media(search: \$busca, type: ANIME, " +
            "sort: SEARCH_MATCH) { " + CAMPOS + " } } }"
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
        // abaixo disso e outro anime e a ordem dele
        // seria pior que nao mostrar secao nenhuma.
        val raiz = atual?.takeIf { melhorPontos >= PONTOS_MINIMOS }
            ?: return emptyList()
        val itens = linkedMapOf<Int, ItemOrdemAnime>()
        val itemRaiz = itemDe(raiz, null, atual = true)
            ?: return emptyList()
        itens[itemRaiz.id] = itemRaiz
        var fila = acrescentarRelacoes(raiz, itens)
        val expandidos = mutableSetOf(itemRaiz.id)
        var saltos = 0
        while (fila.isNotEmpty() && saltos < MAX_SALTOS &&
            itens.size < MAX_ITENS
        ) {
            saltos++
            val lote = fila.filter { it !in expandidos }
                .take(MAX_ITENS)
            if (lote.isEmpty()) break
            expandidos.addAll(lote)
            val medias = buscarPorIds(lote) ?: break
            val proxima = mutableListOf<Int>()
            for (indice in 0 until medias.length()) {
                val midia = medias.optJSONObject(indice) ?: continue
                val id = midia.optInt("id", 0)
                if (id == 0) continue
                val existente = itens[id]
                val completo = itemDe(
                    midia,
                    existente?.relacao,
                    atual = existente?.atual ?: false,
                )
                if (completo != null) itens[id] = completo
                proxima.addAll(acrescentarRelacoes(midia, itens))
            }
            fila = proxima
        }
        if (itens.size < 2) return emptyList()
        return itens.values
            .sortedWith(
                compareBy<ItemOrdemAnime> {
                    if (it.dataOrdenacao == 0) {
                        Int.MAX_VALUE
                    } else {
                        it.dataOrdenacao
                    }
                }.thenBy { it.id },
            )
            .take(MAX_ITENS)
    }

    private fun buscarPorIds(ids: List<Int>): JSONArray? {
        val consulta = "query (\$ids: [Int]) { " +
            "Page(page: 1, perPage: 50) { " +
            "media(id_in: \$ids, type: ANIME) { " +
            CAMPOS + " } } }"
        val listaIds = JSONArray()
        ids.forEach { listaIds.put(it) }
        val corpo = JSONObject()
            .put("query", consulta)
            .put("variables", JSONObject().put("ids", listaIds))
        return pedirMidias(corpo)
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

    // Acrescenta os vizinhos da franquia e devolve
    // os ids deles, pra seguir prequela/continuacao
    // no proximo salto. Quem ja esta na lista mantem
    // a primeira relacao que o trouxe.
    private fun acrescentarRelacoes(
        midia: JSONObject,
        itens: MutableMap<Int, ItemOrdemAnime>,
    ): List<Int> {
        val arestas = midia.optJSONObject("relations")
            ?.optJSONArray("edges") ?: return emptyList()
        val ids = mutableListOf<Int>()
        for (indice in 0 until arestas.length()) {
            val aresta = arestas.optJSONObject(indice) ?: continue
            val relacao = aresta.optString("relationType")
            if (relacao !in RELACOES) continue
            val no = aresta.optJSONObject("node") ?: continue
            if (no.optString("type") != "ANIME") continue
            val item = itemDe(no, relacao, atual = false) ?: continue
            if (item.id !in itens) {
                if (itens.size >= MAX_ITENS) break
                itens[item.id] = item
            }
            ids.add(item.id)
        }
        return ids
    }

    private fun itemDe(
        midia: JSONObject,
        relacao: String?,
        atual: Boolean,
    ): ItemOrdemAnime? {
        val id = midia.optInt("id", 0)
        if (id == 0) return null
        val titulos = midia.optJSONObject("title")
        val romaji = titulos?.optString("romaji").orEmpty()
        val ingles = titulos?.optString("english").orEmpty()
        val titulo = ingles.ifBlank { romaji }
        if (titulo.isBlank()) return null
        val inicio = midia.optJSONObject("startDate")
        val ano = inicio?.optInt("year", 0) ?: 0
        val mes = inicio?.optInt("month", 0) ?: 0
        val dia = inicio?.optInt("day", 0) ?: 0
        return ItemOrdemAnime(
            id = id,
            titulo = titulo,
            tituloBusca = romaji.ifBlank { ingles },
            capa = midia.optJSONObject("coverImage")
                ?.optString("large")
                ?.takeIf { it.isNotBlank() },
            formato = midia.optString("format")
                .takeIf { it.isNotBlank() },
            ano = ano,
            dataOrdenacao = if (ano > 0) {
                ano * 10000 + mes * 100 + dia
            } else {
                0
            },
            relacao = relacao,
            atual = atual,
        )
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

    private fun serializarCache(itens: List<ItemOrdemAnime>): String {
        val lista = JSONArray()
        itens.forEach { item ->
            lista.put(
                JSONObject()
                    .put("id", item.id)
                    .put("titulo", item.titulo)
                    .put("busca", item.tituloBusca)
                    .put("capa", item.capa ?: JSONObject.NULL)
                    .put("formato", item.formato ?: JSONObject.NULL)
                    .put("ano", item.ano)
                    .put("data", item.dataOrdenacao)
                    .put("relacao", item.relacao ?: JSONObject.NULL)
                    .put("atual", item.atual),
            )
        }
        return lista.toString()
    }

    private fun interpretarCache(texto: String): List<ItemOrdemAnime>? {
        if (texto.isBlank()) return null
        val lista = runCatching { JSONArray(texto) }.getOrNull()
            ?: return null
        val itens = mutableListOf<ItemOrdemAnime>()
        for (indice in 0 until lista.length()) {
            val objeto = lista.optJSONObject(indice) ?: continue
            val titulo = objeto.optString("titulo")
            if (titulo.isBlank()) continue
            itens.add(
                ItemOrdemAnime(
                    id = objeto.optInt("id", 0),
                    titulo = titulo,
                    tituloBusca = objeto.optString("busca")
                        .ifBlank { titulo },
                    capa = objeto.optString("capa")
                        .takeIf { it.isNotBlank() && it != "null" },
                    formato = objeto.optString("formato")
                        .takeIf { it.isNotBlank() && it != "null" },
                    ano = objeto.optInt("ano", 0),
                    dataOrdenacao = objeto.optInt("data", 0),
                    relacao = objeto.optString("relacao")
                        .takeIf { it.isNotBlank() && it != "null" },
                    atual = objeto.optBoolean("atual", false),
                ),
            )
        }
        return itens
    }
}

@Composable
fun SecaoOrdemAnime(
    fonteId: Long,
    animeUrl: String,
    titulo: String,
    onBuscar: (String) -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var carregando by remember { mutableStateOf(true) }
    var itens by remember {
        mutableStateOf<List<ItemOrdemAnime>>(emptyList())
    }
    var erro by remember { mutableStateOf(false) }

    fun carregar() {
        if (titulo.isBlank()) return
        carregando = true
        erro = false
        escopo.launch {
            val resultado = withContext(Dispatchers.IO) {
                runCatching {
                    OrdemAnime.buscar(context, fonteId, animeUrl, titulo)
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

    // Sem franquia no AniList a secao some, igual
    // aos relacionados; erro mostra o aviso com
    // tentar de novo, sem botao morto.
    if (titulo.isBlank()) return
    if (!carregando && !erro && itens.size < 2) return

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Spacer(Modifier.height(8.dp))
        Text(
            text = stringResource(MR.strings.ink_ordem_titulo),
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
        )
        Text(
            text = stringResource(MR.strings.ink_ordem_dica),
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
                            MR.strings.ink_ordem_buscando,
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
                        text = stringResource(MR.strings.ink_ordem_erro),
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
                    itemsIndexed(itens, key = { _, item -> item.id }) { indice, item ->
                        CartaoOrdemAnime(
                            posicao = indice + 1,
                            item = item,
                            onClick = {
                                if (!item.atual) {
                                    onBuscar(item.tituloBusca)
                                }
                            },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CartaoOrdemAnime(
    posicao: Int,
    item: ItemOrdemAnime,
    onClick: () -> Unit,
) {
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
                .background(MaterialTheme.colorScheme.surfaceVariant)
                .then(
                    if (item.atual) {
                        Modifier.border(
                            BorderStroke(
                                2.dp,
                                MaterialTheme.colorScheme.primary,
                            ),
                            RoundedCornerShape(
                                LocalAppLayout.current.cantoCapa,
                            ),
                        )
                    } else {
                        Modifier
                    },
                )
                .clickable(enabled = !item.atual, onClick = onClick),
            contentAlignment = Alignment.Center,
        ) {
            if (!item.capa.isNullOrBlank()) {
                AsyncImage(
                    model = item.capa,
                    contentDescription = item.titulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = item.titulo.take(1).uppercase(),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Box(
                modifier = Modifier
                    .align(Alignment.TopStart)
                    .padding(6.dp)
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.primary)
                    .padding(horizontal = 7.dp, vertical = 2.dp),
            ) {
                Text(
                    text = posicao.toString(),
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onPrimary,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
        Spacer(Modifier.height(6.dp))
        Text(
            text = item.titulo,
            style = MaterialTheme.typography.bodySmall,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            fontWeight = if (item.atual) {
                FontWeight.Bold
            } else {
                FontWeight.Normal
            },
        )
        val formatoTexto = when (item.formato) {
            "MOVIE" -> stringResource(MR.strings.ink_ordem_filme)
            "SPECIAL" -> stringResource(MR.strings.ink_ordem_especial)
            else -> item.formato
        }
        val detalhes = listOfNotNull(
            formatoTexto,
            item.ano.takeIf { it > 0 }?.toString(),
        ).joinToString(" · ")
        if (detalhes.isNotBlank()) {
            Text(
                text = detalhes,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.primary,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        if (item.atual) {
            Text(
                text = stringResource(
                    MR.strings.ink_ordem_voce_esta_aqui,
                ),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.primary,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        } else {
            val relacaoTexto = when (item.relacao) {
                "PREQUEL" -> stringResource(MR.strings.ink_ordem_prequela)
                "SEQUEL" -> {
                    stringResource(MR.strings.ink_ordem_continuacao)
                }
                "SIDE_STORY" -> {
                    stringResource(MR.strings.ink_ordem_paralela)
                }
                "SPIN_OFF" -> {
                    stringResource(MR.strings.ink_ordem_derivado)
                }
                "ALTERNATIVE" -> {
                    stringResource(MR.strings.ink_ordem_alternativo)
                }
                "SUMMARY" -> stringResource(MR.strings.ink_ordem_resumo)
                "PARENT" -> {
                    stringResource(MR.strings.ink_ordem_principal)
                }
                "COMPILATION" -> {
                    stringResource(MR.strings.ink_ordem_compilacao)
                }
                else -> null
            }
            if (relacaoTexto != null) {
                Text(
                    text = relacaoTexto,
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}
