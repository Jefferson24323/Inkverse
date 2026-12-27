package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Intent
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.PrimaryTabRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Tab
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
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
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.Hoster
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.ui.history.HistoryTab
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.presentation.core.components.material.TabText
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * INKVERSE fase 3a: histórico de animes.
 *
 * A aba Histórico ganha a divisão Mangás | Animes: Mangás continua
 * como era; Animes lista o que foi começado/assistido, com a
 * posição salva. Tocar retoma o episódio de onde parou (busca os
 * servidores na fonte de novo e abre o player na posição); a
 * lixeira remove do histórico sem apagar biblioteca nem assistidos.
 */

@Composable
fun HistoricoComAnimes() {
    var midia by remember { mutableIntStateOf(0) }
    Column(modifier = Modifier.fillMaxSize()) {
        PrimaryTabRow(selectedTabIndex = midia) {
            Tab(
                selected = midia == 0,
                onClick = { midia = 0 },
                text = { TabText(text = "Mangás") },
                unselectedContentColor = MaterialTheme.colorScheme.onSurface,
            )
            Tab(
                selected = midia == 1,
                onClick = { midia = 1 },
                text = { TabText(text = "Animes") },
                unselectedContentColor = MaterialTheme.colorScheme.onSurface,
            )
        }
        Box(modifier = Modifier.weight(1f)) {
            if (midia == 0) {
                HistoryTab()
            } else {
                HistoricoAnimesContent()
            }
        }
    }
}

@Composable
private fun HistoricoAnimesContent() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    var historico by remember { mutableStateOf<List<HistoricoAnimeSalvo>>(emptyList()) }
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }
    var retomandoId by remember { mutableStateOf<Long?>(null) }
    var erro by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(recarregar) {
        historico = runCatching { AnimeBanco.historico(context) }
            .getOrDefault(emptyList())
        carregou = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    fun retomar(item: HistoricoAnimeSalvo) {
        if (retomandoId != null) return
        retomandoId = item.animeId
        erro = null
        escopo.launch {
            try {
                AnimeFontes.carregar(context)
                val carregada = AnimeFontes.fonte(item.fonteId)
                    ?: throw IllegalStateException(
                        "A fonte deste anime não está mais carregada. " +
                            "Confira em Navegar → Animes → Fontes.",
                    )
                val anime = SAnime.create().apply {
                    url = item.animeUrl
                    title = item.animeTitulo
                    thumbnail_url = item.capa
                }
                val episodio = SEpisode.create().apply {
                    url = item.episodioUrl
                    name = item.episodioNome
                    episode_number = item.episodioNumero.toFloat()
                }
                val video = withContext(Dispatchers.IO) {
                    val fonte = carregada.fonte
                    val hosters = try {
                        fonte.getHosterList(anime, episodio)
                    } catch (e: IllegalStateException) {
                        listOf(
                            Hoster(
                                hosterName = carregada.nome,
                                videoList = fonte.getVideoList(episodio),
                            ),
                        )
                    }
                    val videos = hosters.flatMap { hoster ->
                        val doHoster = try {
                            hoster.videoList ?: fonte.getVideoList(hoster)
                        } catch (e: Exception) {
                            emptyList()
                        } catch (e: LinkageError) {
                            emptyList()
                        }
                        doHoster.map { bruto ->
                            if (!bruto.initialized && fonte is AnimeHttpSource) {
                                try {
                                    fonte.resolveVideo(bruto) ?: bruto
                                } catch (e: Exception) {
                                    bruto
                                }
                            } else {
                                bruto
                            }
                        }
                    }
                    videos
                        .filter {
                            val url = it.videoUrl.trim()
                            url.isNotBlank() && url != "null" &&
                                !url.startsWith("magnet:") &&
                                !url.endsWith(".torrent", ignoreCase = true) &&
                                !url.contains("localhost:1") &&
                                !url.contains("127.0.0.1:1")
                        }
                        .sortedByDescending { it.preferred }
                        .firstOrNull()
                } ?: throw IllegalStateException(
                    "Nenhum servidor devolveu vídeo pra este episódio. " +
                        "Abra o anime e escolha o servidor manualmente.",
                )
                val headers = video.headers
                    ?: (carregada.fonte as? AnimeHttpSource)?.headers
                val headersJson = JSONObject()
                headers?.forEach { (nome, valor) ->
                    if (!headersJson.has(nome)) headersJson.put(nome, valor)
                }
                val legendasJson = JSONArray()
                video.subtitleTracks.forEach { legenda ->
                    legendasJson.put(
                        JSONObject().put("url", legenda.url).put("lang", legenda.lang),
                    )
                }
                val intent = Intent(context, PlayerActivity::class.java).apply {
                    putExtra(PlayerActivity.EXTRA_URI, video.videoUrl.trim())
                    putExtra(
                        PlayerActivity.EXTRA_TITULO,
                        listOf(item.animeTitulo, item.episodioNome)
                            .filter { it.isNotBlank() }
                            .joinToString(" - "),
                    )
                    putExtra(PlayerActivity.EXTRA_HEADERS, headersJson.toString())
                    putExtra(PlayerActivity.EXTRA_LEGENDAS, legendasJson.toString())
                    if (!video.mimeType.isNullOrBlank()) {
                        putExtra(PlayerActivity.EXTRA_MIME, video.mimeType)
                    }
                    putExtra(PlayerActivity.EXTRA_ANIME_ID, item.animeId)
                    putExtra(PlayerActivity.EXTRA_EPISODIO_ID, item.episodioId)
                    putExtra(PlayerActivity.EXTRA_POSICAO_MS, item.posicaoMs)
                }
                context.startActivity(intent)
            } catch (e: Exception) {
                erro = e.message ?: "Não consegui retomar este episódio."
            } catch (e: LinkageError) {
                erro = "Não consegui retomar este episódio nesta fonte."
            }
            retomandoId = null
        }
    }

    if (carregou && historico.isEmpty()) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = "Nada por aqui ainda.\n\nQuando você assistir um episódio, " +
                    "ele aparece aqui pra continuar de onde parou.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        return
    }

    LazyColumn(
        contentPadding = PaddingValues(12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
        modifier = Modifier.fillMaxSize(),
    ) {
        erro?.let { mensagem ->
            item(key = "erro") {
                Text(
                    text = mensagem,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.padding(horizontal = 4.dp),
                )
            }
        }
        items(historico, key = { it.animeId }) { item ->
            ItemHistoricoAnime(
                item = item,
                retomando = retomandoId == item.animeId,
                onRetomar = { retomar(item) },
                onAbrirAnime = {
                    AnimeFontes.lembrarAnime(
                        item.fonteId,
                        SAnime.create().apply {
                            url = item.animeUrl
                            title = item.animeTitulo
                            thumbnail_url = item.capa
                        },
                    )
                    navigator.push(AnimeDetailsRoute(item.fonteId, item.animeUrl))
                },
                onRemover = {
                    escopo.launch {
                        runCatching { AnimeBanco.removerHistorico(context, item.animeId) }
                        recarregar++
                    }
                },
            )
        }
    }
}

@Composable
private fun ItemHistoricoAnime(
    item: HistoricoAnimeSalvo,
    retomando: Boolean,
    onRetomar: () -> Unit,
    onAbrirAnime: () -> Unit,
    onRemover: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onRetomar),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(12.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(width = 56.dp, height = 80.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant)
                    .clickable(onClick = onAbrirAnime),
                contentAlignment = Alignment.Center,
            ) {
                val capa = item.episodioMiniatura ?: item.capa
                if (!capa.isNullOrBlank()) {
                    AsyncImage(
                        model = capa,
                        contentDescription = item.animeTitulo,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = item.animeTitulo.take(1).uppercase(),
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = item.animeTitulo,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = item.episodioNome.ifBlank { "Episódio" },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    text = if (item.posicaoMs > 0) {
                        "Continuar de " + formatarTempo(item.posicaoMs) +
                            " • " + formatarQuando(item.assistidoEm)
                    } else {
                        "Assistido • " + formatarQuando(item.assistidoEm)
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (item.duracaoMs > 0 && item.posicaoMs > 0) {
                    Spacer(Modifier.height(6.dp))
                    LinearProgressIndicator(
                        progress = {
                            (item.posicaoMs.toFloat() / item.duracaoMs.toFloat())
                                .coerceIn(0f, 1f)
                        },
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            }
            Spacer(Modifier.width(8.dp))
            if (retomando) {
                CircularProgressIndicator(modifier = Modifier.size(28.dp))
            } else {
                Box(
                    modifier = Modifier
                        .size(40.dp)
                        .clip(CircleShape)
                        .background(MaterialTheme.colorScheme.primaryContainer),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = "Continuar assistindo",
                        tint = MaterialTheme.colorScheme.onPrimaryContainer,
                    )
                }
            }
            IconButton(onClick = onRemover) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Delete,
                    contentDescription = "Remover do histórico",
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
}

private fun formatarTempo(ms: Long): String {
    val totalSegundos = ms / 1000
    val horas = totalSegundos / 3600
    val minutos = (totalSegundos % 3600) / 60
    val segundos = totalSegundos % 60
    return if (horas > 0) {
        "%d:%02d:%02d".format(horas, minutos, segundos)
    } else {
        "%d:%02d".format(minutos, segundos)
    }
}

private fun formatarQuando(millis: Long): String =
    SimpleDateFormat("dd/MM/yyyy HH:mm", Locale("pt", "BR")).format(Date(millis))
