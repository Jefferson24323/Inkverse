// INKVERSE pacote 203 (paridade manga x anime, leva
// 11): detalhes e historico finos do anime, igual ao
// manga. Filtros e ordenacao de episodios ficam salvos
// por anime (e como padrao pros outros), swipe no
// episodio usa as mesmas acoes configuradas pros
// capitulos, a capa ampliada tem zoom de pinca, o
// intervalo de atualizacao por obra vale na rodada
// automatica e o historico retoma pelo download
// quando o episodio ja esta no aparelho.
package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import mihon.app.di.appGraph
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.RemoveDone
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.domain.library.service.LibraryPreferences
import java.io.File

private const val PREFS_FINOS = "inkverse_anime"

data class FiltrosEpisodiosAnime(
    val ordemCrescente: Boolean = true,
    val somenteNaoVistos: Boolean = false,
    val somenteFiller: Boolean = false,
    val scanner: String? = null,
    val listaSimples: Boolean = true,
)

private fun chaveFiltros(fonteId: Long, animeUrl: String): String =
    "filtros_episodios_" + fonteId + "_" + animeUrl

private fun lerFiltrosDe(
    context: Context,
    chave: String,
): FiltrosEpisodiosAnime? {
    val prefs = context.getSharedPreferences(
        PREFS_FINOS,
        Context.MODE_PRIVATE,
    )
    val bruto = prefs.getString(chave, null) ?: return null
    val partes = bruto.split("|")
    if (partes.size < 5) return null
    return FiltrosEpisodiosAnime(
        ordemCrescente = partes[0] == "1",
        somenteNaoVistos = partes[1] == "1",
        somenteFiller = partes[2] == "1",
        scanner = partes[3].takeIf { it.isNotBlank() },
        listaSimples = partes[4] == "1",
    )
}

private fun gravarFiltrosEm(
    context: Context,
    chave: String,
    filtros: FiltrosEpisodiosAnime,
) {
    val bruto = listOf(
        if (filtros.ordemCrescente) "1" else "0",
        if (filtros.somenteNaoVistos) "1" else "0",
        if (filtros.somenteFiller) "1" else "0",
        filtros.scanner.orEmpty(),
        if (filtros.listaSimples) "1" else "0",
    ).joinToString("|")
    context.getSharedPreferences(PREFS_FINOS, Context.MODE_PRIVATE)
        .edit()
        .putString(chave, bruto)
        .apply()
}

// Filtro salvo deste anime; sem ele, o padrao que ele
// escolheu; sem padrao, o de sempre.
fun lerFiltrosEpisodios(
    context: Context,
    fonteId: Long,
    animeUrl: String,
): FiltrosEpisodiosAnime {
    return lerFiltrosDe(context, chaveFiltros(fonteId, animeUrl))
        ?: lerFiltrosDe(context, "filtros_episodios_padrao")
        ?: FiltrosEpisodiosAnime()
}

fun salvarFiltrosEpisodios(
    context: Context,
    fonteId: Long,
    animeUrl: String,
    filtros: FiltrosEpisodiosAnime,
) {
    gravarFiltrosEm(context, chaveFiltros(fonteId, animeUrl), filtros)
}

fun salvarFiltrosPadrao(
    context: Context,
    filtros: FiltrosEpisodiosAnime,
) {
    gravarFiltrosEm(context, "filtros_episodios_padrao", filtros)
}

// Volta este anime pro padrao (apaga so a escolha dele).
fun limparFiltrosEpisodios(
    context: Context,
    fonteId: Long,
    animeUrl: String,
): FiltrosEpisodiosAnime {
    context.getSharedPreferences(PREFS_FINOS, Context.MODE_PRIVATE)
        .edit()
        .remove(chaveFiltros(fonteId, animeUrl))
        .apply()
    return lerFiltrosDe(context, "filtros_episodios_padrao")
        ?: FiltrosEpisodiosAnime()
}

// Intervalo de atualizacao por obra, igual ao mangá:
// 0 = toda rodada automatica; senao, so verifica de
// novo depois desse tanto de dias. A atualizacao
// manual nunca e pulada por causa dele.
fun lerIntervaloAnime(
    context: Context,
    fonteId: Long,
    animeUrl: String,
): Int {
    return context.getSharedPreferences(
        PREFS_FINOS,
        Context.MODE_PRIVATE,
    ).getInt("intervalo_" + fonteId + "_" + animeUrl, 0)
}

fun salvarIntervaloAnime(
    context: Context,
    fonteId: Long,
    animeUrl: String,
    dias: Int,
) {
    context.getSharedPreferences(PREFS_FINOS, Context.MODE_PRIVATE)
        .edit()
        .putInt("intervalo_" + fonteId + "_" + animeUrl, dias)
        .apply()
}

fun registrarVerificacaoAnime(
    context: Context,
    fonteId: Long,
    animeUrl: String,
) {
    // INKVERSE pacote 323: a data da verificacao
    // so serve pra titulo com intervalo
    // configurado. Gravar pra todo titulo fazia
    // as preferencias crescerem com a biblioteca
    // e o arquivo ser reescrito a cada anime da
    // rodada. Sem intervalo, nao grava nada;
    // configurando depois, a primeira rodada
    // automatica verifica e grava.
    if (lerIntervaloAnime(context, fonteId, animeUrl) <= 0) return
    context.getSharedPreferences(PREFS_FINOS, Context.MODE_PRIVATE)
        .edit()
        .putLong(
            "verificado_" + fonteId + "_" + animeUrl,
            System.currentTimeMillis(),
        )
        .apply()
}

fun intervaloAnimeVencido(
    context: Context,
    fonteId: Long,
    animeUrl: String,
): Boolean {
    val dias = lerIntervaloAnime(context, fonteId, animeUrl)
    if (dias <= 0) return true
    val ultima = context.getSharedPreferences(
        PREFS_FINOS,
        Context.MODE_PRIVATE,
    ).getLong("verificado_" + fonteId + "_" + animeUrl, 0L)
    if (ultima <= 0L) return true
    val limite = ultima + dias.toLong() * 24L * 60L * 60L * 1000L
    return System.currentTimeMillis() >= limite
}

// Swipe no episodio com as mesmas acoes configuradas
// pros capitulos do manga: marcar assistido e baixar.
// Favoritar episodio nao existe no anime, entao essa
// acao fica desligada aqui, sem botao morto.
@Composable
fun SwipeEpisodioAnime(
    assistido: Boolean,
    onAlternarAssistido: () -> Unit,
    onBaixar: () -> Unit,
    conteudo: @Composable () -> Unit,
) {
    val context = LocalContext.current
    val preferencias = remember {
        context.applicationContext.appGraph.libraryPreferences
    }
    val fundo = MaterialTheme.colorScheme.primaryContainer
    fun acao(
        tipo: LibraryPreferences.ChapterSwipeAction,
    ): me.saket.swipe.SwipeAction? {
        return when (tipo) {
            LibraryPreferences.ChapterSwipeAction.ToggleRead ->
                me.saket.swipe.SwipeAction(
                    icon = {
                        Icon(
                            imageVector = if (assistido) {
                                MaterialSymbols.Rounded.RemoveDone
                            } else {
                                MaterialSymbols.Rounded.Check
                            },
                            contentDescription = null,
                            modifier = Modifier.padding(16.dp),
                        )
                    },
                    background = fundo,
                    isUndo = assistido,
                    onSwipe = onAlternarAssistido,
                )
            LibraryPreferences.ChapterSwipeAction.Download ->
                me.saket.swipe.SwipeAction(
                    icon = {
                        Icon(
                            imageVector =
                            MaterialSymbols.Rounded.Download,
                            contentDescription = null,
                            modifier = Modifier.padding(16.dp),
                        )
                    },
                    background = fundo,
                    onSwipe = onBaixar,
                )
            else -> null
        }
    }
    val inicio = acao(preferencias.swipeToStartAction.get())
    val fim = acao(preferencias.swipeToEndAction.get())
    if (inicio == null && fim == null) {
        conteudo()
        return
    }
    me.saket.swipe.SwipeableActionsBox(
        startActions = listOfNotNull(inicio),
        endActions = listOfNotNull(fim),
        swipeThreshold = 56.dp,
        backgroundUntilSwipeThreshold =
        MaterialTheme.colorScheme.surfaceContainerLowest,
    ) {
        conteudo()
    }
}

// Capa ampliada com zoom de pinca e arrastar, igual a
// capa do manga. Toque sem zoom fecha; toque duplo
// alterna entre tamanho normal e ampliado.
@Composable
fun CapaComZoomAnime(
    // INKVERSE pacote 353: modelo de imagem
    // qualquer (capa com a fonte junto).
    modelo: Any?,
    descricao: String?,
    onFechar: () -> Unit,
) {
    var escala by remember { mutableFloatStateOf(1f) }
    var deslocamento by remember { mutableStateOf(Offset.Zero) }
    Box(modifier = Modifier.fillMaxSize()) {
        AsyncImage(
            model = modelo,
            contentDescription = descricao,
            contentScale = ContentScale.Fit,
            modifier = Modifier
                .fillMaxSize()
                .graphicsLayer {
                    scaleX = escala
                    scaleY = escala
                    translationX = deslocamento.x
                    translationY = deslocamento.y
                }
                .pointerInput(Unit) {
                    detectTransformGestures { _, pan, zoom, _ ->
                        escala = (escala * zoom).coerceIn(1f, 5f)
                        deslocamento = if (escala <= 1f) {
                            Offset.Zero
                        } else {
                            deslocamento + pan
                        }
                    }
                }
                .pointerInput(Unit) {
                    detectTapGestures(
                        onTap = {
                            if (escala <= 1f) onFechar()
                        },
                        onDoubleTap = {
                            if (escala > 1f) {
                                escala = 1f
                                deslocamento = Offset.Zero
                            } else {
                                escala = 2.5f
                            }
                        },
                    )
                },
        )
    }
}

// Intent pra assistir o episodio ja baixado, na
// posicao salva. Null quando o download ainda nao
// tem arquivo no aparelho.
fun intentOfflineAnime(
    context: Context,
    item: DownloadAnimeItem,
    animeTitulo: String,
    episodioNome: String,
    animeId: Long,
    episodioId: Long,
    posicaoMs: Long,
): Intent? {
    val arquivo = item.arquivo?.takeIf { it.isNotBlank() }
        ?: return null
    val legendasJson = JSONArray()
    item.legendas.forEach { (primeiro, segundo) ->
        val primeiroEhCaminho = primeiro.contains("/") ||
            primeiro.startsWith("http") ||
            primeiro.startsWith("content:")
        val bruto = if (primeiroEhCaminho) primeiro else segundo
        val idioma = if (primeiroEhCaminho) segundo else primeiro
        val urlLegenda = when {
            bruto.startsWith("http") ||
                bruto.startsWith("file:") ||
                bruto.startsWith("content:") -> bruto
            bruto.isBlank() -> ""
            else -> Uri.fromFile(File(bruto)).toString()
        }
        if (urlLegenda.isNotBlank()) {
            legendasJson.put(
                JSONObject()
                    .put("url", urlLegenda)
                    .put("lang", idioma.ifBlank { "pt" }),
            )
        }
    }
    val titulo = listOf(animeTitulo, episodioNome)
        .filter { it.isNotBlank() }
        .joinToString(" - ")
    return Intent(context, PlayerActivity::class.java).apply {
        putExtra(
            PlayerActivity.EXTRA_URI,
            Uri.fromFile(File(arquivo)).toString(),
        )
        putExtra(PlayerActivity.EXTRA_TITULO, titulo)
        putExtra(PlayerActivity.EXTRA_HEADERS, JSONObject().toString())
        putExtra(PlayerActivity.EXTRA_LEGENDAS, legendasJson.toString())
        if (animeId >= 0) {
            putExtra(PlayerActivity.EXTRA_ANIME_ID, animeId)
        }
        if (episodioId >= 0) {
            putExtra(PlayerActivity.EXTRA_EPISODIO_ID, episodioId)
        }
        putExtra(PlayerActivity.EXTRA_POSICAO_MS, posicaoMs)
        putExtra(PlayerActivity.EXTRA_FONTE_ID, item.fonteId)
        putExtra(PlayerActivity.EXTRA_ANIME_URL, item.animeUrl)
        putExtra(PlayerActivity.EXTRA_ANIME_TITULO, animeTitulo)
        putExtra(PlayerActivity.EXTRA_SERVIDOR, item.servidor)
        putExtra(PlayerActivity.EXTRA_QUALIDADE, item.qualidade ?: -1)
    }
}
