package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.background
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
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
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
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Bookmark
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.util.Calendar
import java.util.concurrent.TimeUnit

// INKVERSE pacote 98 (item 27 do PDF de sugestoes):
// animes da temporada no Inicio. A lista vem da
// busca publica do AniList (sem login, mesma rota
// que o AniSkip ja usa), ordenada por popularidade,
// com cache de 12 horas no aparelho pra nao buscar
// toda hora. Tocar num anime abre a busca global
// de anime ja com o titulo, pra achar nas fontes
// instaladas. Erro de rede vira aviso com tentar
// de novo; nada roda em segundo plano.

data class AnimeTemporada(
    val titulo: String,
    val tituloBusca: String,
    val capa: String?,
    // INKVERSE pacote 317: imagem larga do
    // AniList pros cartoes paisagem do Inicio.
    val banner: String? = null,
    val formato: String?,
    val episodios: Int,
    val sinopse: String? = null,
    val generos: List<String> = emptyList(),
)

object TemporadaAnime {

    private const val PREFS_CACHE = "inkverse_temporada"
    private const val URL_ANILIST = "https://graphql.anilist.co"
    private const val VALIDADE_MS = 12L * 60 * 60 * 1000

    // Cliente proprio, sem cookie nem cabecalho do
    // app: a consulta e publica e nao pede conta.
    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(10, TimeUnit.SECONDS)
            .callTimeout(15, TimeUnit.SECONDS)
            .build()
    }

    // Temporada do AniList pelo mes: inverno de
    // janeiro a marco, primavera de abril a junho,
    // verao de julho a setembro e outono de outubro
    // a dezembro, sempre no ano corrente.
    fun temporadaAtual(): Pair<String, Int> {
        val agora = Calendar.getInstance()
        val mes = agora.get(Calendar.MONTH) + 1
        val ano = agora.get(Calendar.YEAR)
        val temporada = when (mes) {
            in 1..3 -> "WINTER"
            in 4..6 -> "SPRING"
            in 7..9 -> "SUMMER"
            else -> "FALL"
        }
        return temporada to ano
    }

    // Bloqueante: chamar em IO. Cache valido da
    // mesma temporada nao busca de novo; forcando,
    // busca e so troca o cache se a resposta vier.
    // Falha com cache da temporada mostra o cache;
    // sem cache, null e a tela avisa em portugues.
    fun buscar(context: Context, forcar: Boolean): List<AnimeTemporada>? {
        val (temporada, ano) = temporadaAtual()
        val chave = temporada + "-" + ano
        val prefs = runCatching {
            context.getSharedPreferences(
                PREFS_CACHE,
                Context.MODE_PRIVATE,
            )
        }.getOrNull()
        val guardado = runCatching {
            if (prefs?.getString("temporada", null) == chave) {
                prefs.getString("json", null)
            } else {
                null
            }
        }.getOrNull()
        val quando = runCatching {
            prefs?.getLong("quando", 0L) ?: 0L
        }.getOrDefault(0L)
        if (!forcar && guardado != null &&
            guardado.contains("extraLarge") &&
            System.currentTimeMillis() - quando < VALIDADE_MS
        ) {
            interpretar(guardado)?.let { return it }
        }
        val texto = buscarNoAniList(temporada, ano)
        if (texto == null) {
            return guardado?.let { interpretar(it) }
        }
        val lista = interpretar(texto) ?: return guardado?.let {
            interpretar(it)
        }
        runCatching {
            prefs?.edit()
                ?.putString("temporada", chave)
                ?.putLong("quando", System.currentTimeMillis())
                ?.putString("json", texto)
                ?.apply()
        }
        return lista
    }

    private fun buscarNoAniList(temporada: String, ano: Int): String? {
        val consulta = "query (\$temporada: MediaSeason, " +
            "\$ano: Int) { Page(page: 1, perPage: 30) { " +
            "media(season: \$temporada, seasonYear: \$ano, " +
            "type: ANIME, isAdult: false, " +
            "format_not_in: [MUSIC], " +
            "sort: POPULARITY_DESC) { " +
            "title { romaji english } " +
            "coverImage { extraLarge large } " +
            "bannerImage format episodes " +
            "description(asHtml: false) genres } } }"
        val corpo = JSONObject()
            .put("query", consulta)
            .put(
                "variables",
                JSONObject()
                    .put("temporada", temporada)
                    .put("ano", ano),
            )
            .toString()
        val requisicao = Request.Builder()
            .url(URL_ANILIST)
            .header("Accept", "application/json")
            .header("User-Agent", "INKVERSE (Android)")
            .post(
                corpo.toRequestBody(
                    "application/json; charset=utf-8".toMediaType(),
                ),
            )
            .build()
        return runCatching {
            cliente.newCall(requisicao).execute().use { resposta ->
                if (!resposta.isSuccessful) return@use null
                resposta.body.string().takeIf { it.isNotBlank() }
            }
        }.getOrNull()
    }

    // Leitura defensiva: item estranho fica fora e
    // resposta sem lista nenhuma vira null, pra tela
    // mostrar o aviso em vez de fileira vazia.
    private fun interpretar(texto: String): List<AnimeTemporada>? {
        val midias = runCatching {
            JSONObject(texto)
                .optJSONObject("data")
                ?.optJSONObject("Page")
                ?.optJSONArray("media")
        }.getOrNull() ?: return null
        val lista = mutableListOf<AnimeTemporada>()
        for (indice in 0 until midias.length()) {
            val midia = midias.optJSONObject(indice) ?: continue
            val titulos = midia.optJSONObject("title")
            val romaji = titulos?.optString("romaji").orEmpty()
            val ingles = titulos?.optString("english").orEmpty()
            val titulo = ingles.ifBlank { romaji }
            if (titulo.isBlank()) continue
            lista.add(
                AnimeTemporada(
                    titulo = titulo,
                    tituloBusca = romaji.ifBlank { ingles },
                    capa = midia.optJSONObject("coverImage")
                        ?.let { capas ->
                            capas.optString("extraLarge")
                                .takeIf {
                                    it.isNotBlank() && it != "null"
                                }
                                ?: capas.optString("large")
                                    .takeIf {
                                        it.isNotBlank() &&
                                            it != "null"
                                    }
                        },
                    banner = midia.optString("bannerImage")
                        .takeIf {
                            it.isNotBlank() && it != "null"
                        },
                    formato = midia.optString("format")
                        .takeIf { it.isNotBlank() },
                    episodios = midia.optInt("episodes", 0),
                    sinopse = midia.optString("description")
                        .replace(Regex("<[^>]*>"), " ")
                        .replace(Regex("\\s+"), " ")
                        .trim()
                        .takeIf { it.isNotBlank() },
                    generos = midia.optJSONArray("genres")
                        ?.let { generos ->
                            (0 until generos.length()).mapNotNull {
                                generos.optString(it)
                                    .takeIf { genero ->
                                        genero.isNotBlank()
                                    }
                            }
                        }
                        .orEmpty(),
                ),
            )
        }
        return lista.takeIf { it.isNotEmpty() }
    }
}

@Composable
fun SecaoAnimesTemporada(onBuscar: (String) -> Unit) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val (temporada, ano) = remember { TemporadaAnime.temporadaAtual() }
    var carregando by remember { mutableStateOf(true) }
    var animes by remember {
        mutableStateOf<List<AnimeTemporada>>(emptyList())
    }
    var erro by remember { mutableStateOf(false) }
    var generoSelecionado by remember {
        mutableStateOf<String?>(null)
    }

    fun carregar(forcar: Boolean) {
        if (carregando && forcar) return
        carregando = true
        erro = false
        escopo.launch {
            val resultado = withContext(Dispatchers.IO) {
                runCatching {
                    TemporadaAnime.buscar(context, forcar)
                }.getOrNull()
            }
            carregando = false
            if (resultado == null) {
                erro = true
            } else {
                animes = resultado
            }
        }
    }

    LaunchedEffect(Unit) { carregar(false) }

    val nomeTemporada = when (temporada) {
        "WINTER" -> stringResource(MR.strings.ink_temporada_inverno)
        "SPRING" -> stringResource(MR.strings.ink_temporada_primavera)
        "SUMMER" -> stringResource(MR.strings.ink_temporada_verao)
        else -> stringResource(MR.strings.ink_temporada_outono)
    }

    // INKVERSE pacote 292: filtro por genero na
    // fileira da temporada, ideia do Descobrir
    // do Kitsu X (Apache 2.0, codigo proprio).
    // Os generos ja vem na resposta do AniList;
    // filtrar e local, sem buscar de novo.
    val generosDisponiveis = remember(animes) {
        animes.flatMap { it.generos }
            .groupingBy { it }
            .eachCount()
            .entries
            .sortedWith(
                compareByDescending<Map.Entry<String, Int>> {
                    it.value
                }.thenBy { it.key },
            )
            .map { it.key }
    }
    val generoAtivo = generoSelecionado?.takeIf {
        it in generosDisponiveis
    }
    val animesVisiveis = animes.withIndex().filter { item ->
        generoAtivo == null || generoAtivo in item.value.generos
    }

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = if (
                        LocalAppLayout.current == AppLayout.INKVERSE
                    ) {
                        // INKVERSE pacote 185 (v53): a
                        // temporada vira Animes Recomendados
                        // no layout principal, igual ao
                        // conceito; a lista e a mesma do
                        // AniList, sem dado inventado.
                        stringResource(
                            MR.strings.ink_animes_recomendados,
                        )
                    } else {
                        stringResource(MR.strings.ink_temporada_titulo)
                    },
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                )
                Text(
                    text = nomeTemporada + " " + ano + " · AniList · " +
                        stringResource(MR.strings.ink_temporada_dica),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            if (!carregando && animes.isNotEmpty()) {
                if (LocalAppLayout.current == AppLayout.INKVERSE) {
                    // INKVERSE pacote 183: Atualizar em pilula,
                    // igual ao print do layout principal.
                    OutlinedButton(
                        onClick = { carregar(true) },
                        shape = RoundedCornerShape(50),
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_temporada_atualizar,
                            ),
                        )
                    }
                } else {
                    TextButton(onClick = { carregar(true) }) {
                        Text(
                            stringResource(
                                MR.strings.ink_temporada_atualizar,
                            ),
                        )
                    }
                }
            }
        }
        when {
            carregando && animes.isEmpty() -> {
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
                            MR.strings.ink_temporada_carregando,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            erro && animes.isEmpty() -> {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(
                        text = stringResource(MR.strings.ink_temporada_erro),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    TextButton(onClick = { carregar(true) }) {
                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                    }
                }
            }
            else -> {
                if (generosDisponiveis.size > 1) {
                    LazyRow(
                        horizontalArrangement =
                        Arrangement.spacedBy(8.dp),
                    ) {
                        item {
                            FilterChip(
                                selected = generoAtivo == null,
                                onClick = {
                                    generoSelecionado = null
                                },
                                label = {
                                    Text(
                                        stringResource(
                                            MR.strings.ink_todos,
                                        ),
                                    )
                                },
                            )
                        }
                        items(
                            generosDisponiveis,
                            key = { genero -> genero },
                        ) { genero ->
                            FilterChip(
                                selected = generoAtivo == genero,
                                onClick = {
                                    generoSelecionado =
                                        if (generoAtivo == genero) {
                                            null
                                        } else {
                                            genero
                                        }
                                },
                                label = { Text(genero) },
                            )
                        }
                    }
                }
                LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    itemsIndexed(
                        animesVisiveis,
                        key = { _, item -> item.value.tituloBusca },
                    ) { _, item ->
                        CartaoAnimeTemporada(
                            anime = item.value,
                            posicao = item.index + 1,
                            onClick = {
                                onBuscar(item.value.tituloBusca)
                            },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CartaoAnimeTemporada(
    anime: AnimeTemporada,
    posicao: Int,
    onClick: () -> Unit,
) {
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    Column(
        modifier = Modifier.width(if (principal) 104.dp else 92.dp),
    ) {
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
                .clickable(onClick = onClick),
            contentAlignment = Alignment.Center,
        ) {
            if (!anime.capa.isNullOrBlank()) {
                AsyncImage(
                    model = anime.capa,
                    contentDescription = anime.titulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = anime.titulo.take(1).uppercase(),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            if (principal) {
                Box(
                    modifier = Modifier
                        .align(Alignment.TopEnd)
                        .padding(6.dp)
                        .size(28.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .background(Color.Black.copy(alpha = 0.55f)),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Bookmark,
                        contentDescription = null,
                        tint = Color.White,
                        modifier = Modifier.size(16.dp),
                    )
                }
                Box(
                    modifier = Modifier
                        .align(Alignment.BottomEnd)
                        .padding(6.dp)
                        .size(32.dp)
                        .clip(CircleShape)
                        .background(
                            brush = Brush.horizontalGradient(
                                listOf(
                                    Color(0xFF7C3AED),
                                    Color(0xFF06B6D4),
                                ),
                            ),
                        )
                        .clickable(onClick = onClick),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector =
                        MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = anime.titulo,
                        tint = Color.White,
                        modifier = Modifier.size(18.dp),
                    )
                }
                // INKVERSE pacote 183: numero da posicao no
                // canto da capa, igual ao print.
                Box(
                    modifier = Modifier
                        .align(Alignment.TopStart)
                        .padding(6.dp)
                        .size(22.dp)
                        .clip(RoundedCornerShape(6.dp))
                        .background(
                            Color.Black.copy(alpha = 0.65f),
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = posicao.toString(),
                        style = MaterialTheme.typography.labelMedium,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                }
            }
        }
        Spacer(Modifier.height(4.dp))
        Text(
            text = anime.titulo,
            style = MaterialTheme.typography.bodySmall,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
        )
        val detalhes = listOfNotNull(
            anime.formato,
            if (anime.episodios > 0) {
                anime.episodios.toString() + " " +
                    stringResource(MR.strings.ink_episodios)
            } else {
                null
            },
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
        if (principal && anime.generos.isNotEmpty()) {
            Text(
                text = anime.generos.take(2).joinToString(" • "),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}
