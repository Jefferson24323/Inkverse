package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import kotlinx.coroutines.launch
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 77 (item 16 do PDF de sugestoes): fileira
// "Continuar assistindo" no Inicio, com os animes comecados e
// nao terminados mais recentes. Tocar retoma do ponto salvo
// pelo mesmo caminho do Historico; o menu do cartao marca como
// assistido ou tira da fileira sem abrir o episodio. No modo
// anonimo a fileira nao aparece. A consulta e direta no banco
// e limitada, sem carregar a biblioteca inteira.
@Composable
fun SecaoContinuarAssistindo() {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var itens by remember { mutableStateOf<List<HistoricoAnimeSalvo>>(emptyList()) }
    var recarregar by remember { mutableIntStateOf(0) }
    var retomandoId by remember { mutableStateOf<Long?>(null) }
    var erro by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(recarregar) {
        itens = if (modoAnonimoAtivo(context)) {
            emptyList()
        } else {
            runCatching { AnimeBanco.continuarAssistindo(context) }
                .getOrDefault(emptyList())
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (itens.isEmpty() && erro == null) return

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(
            text = stringResource(MR.strings.ink_continuar_assistindo),
            style = MaterialTheme.typography.titleMedium,
        )
        erro?.let { mensagem ->
            Text(
                text = mensagem,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error,
            )
        }
        LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            items(itens, key = { it.animeId }) { item ->
                CartaoContinuarAssistindo(
                    item = item,
                    retomando = retomandoId == item.animeId,
                    onRetomar = {
                        if (retomandoId == null) {
                            retomandoId = item.animeId
                            erro = null
                            escopo.launch {
                                erro = retomarEpisodioSalvo(context, item)
                                retomandoId = null
                            }
                        }
                    },
                    onMarcarAssistido = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.marcarAssistido(
                                    context,
                                    item.episodioId,
                                    true,
                                )
                            }
                            recarregar++
                        }
                    },
                    onTirarDaFileira = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.removerHistorico(context, item.animeId)
                            }
                            recarregar++
                        }
                    },
                )
            }
        }
    }
}

@Composable
private fun CartaoContinuarAssistindo(
    item: HistoricoAnimeSalvo,
    retomando: Boolean,
    onRetomar: () -> Unit,
    onMarcarAssistido: () -> Unit,
    onTirarDaFileira: () -> Unit,
) {
    var menuAberto by remember { mutableStateOf(false) }
    Column(modifier = Modifier.width(180.dp)) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .aspectRatio(16f / 9f)
                .clip(RoundedCornerShape(LocalAppLayout.current.cantoCapa))
                .background(MaterialTheme.colorScheme.surfaceVariant)
                .clickable(onClick = onRetomar),
            contentAlignment = Alignment.Center,
        ) {
            val capa = item.episodioMiniatura ?: item.capa
            if (!capa.isNullOrBlank()) {
                AsyncImage(
                    // INKVERSE pacote 353: capa com a fonte
                    // junto, nao a URL crua (340).
                    model = CapaFonteAnime(
                        fonteId = item.fonteId,
                        url = capa,
                        naBiblioteca = item.naBiblioteca,
                    ),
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
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .background(Color.Black.copy(alpha = 0.55f)),
                contentAlignment = Alignment.Center,
            ) {
                if (retomando) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(22.dp),
                        color = Color.White,
                    )
                } else {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = stringResource(
                            MR.strings.ink_continuar_assistindo,
                        ),
                        tint = Color.White,
                    )
                }
            }
            if (item.duracaoMs > 0 && item.posicaoMs > 0) {
                LinearProgressIndicator(
                    progress = {
                        (item.posicaoMs.toFloat() / item.duracaoMs.toFloat())
                            .coerceIn(0f, 1f)
                    },
                    modifier = Modifier
                        .align(Alignment.BottomCenter)
                        .fillMaxWidth()
                        .height(4.dp),
                )
            }
        }
        Spacer(Modifier.height(6.dp))
        Row(verticalAlignment = Alignment.Top) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = item.animeTitulo,
                    style = MaterialTheme.typography.bodySmall,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = item.episodioNome.ifBlank {
                        stringResource(MR.strings.ink_episodio)
                    },
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Box {
                IconButton(
                    onClick = { menuAberto = true },
                    modifier = Modifier.size(32.dp),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.MoreVert,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                DropdownMenu(
                    expanded = menuAberto,
                    onDismissRequest = { menuAberto = false },
                ) {
                    DropdownMenuItem(
                        text = {
                            Text(
                                stringResource(
                                    MR.strings.ink_marcar_como_assistido,
                                ),
                            )
                        },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Check,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onMarcarAssistido()
                        },
                    )
                    DropdownMenuItem(
                        text = {
                            Text(
                                stringResource(
                                    MR.strings.ink_tirar_do_continuar_assistindo,
                                ),
                            )
                        },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Close,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onTirarDaFileira()
                        },
                    )
                }
            }
        }
    }
}

// Mesmo caminho de retomar do Historico de animes: busca os
// servidores na fonte de novo e abre o player na posicao salva.
// Devolve a mensagem de erro em portugues, ou null se abriu.
internal suspend fun retomarEpisodioSalvo(
    context: Context,
    item: HistoricoAnimeSalvo,
): String? {
    return try {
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
        val escolhido = escolherVideoAutomatico(
            videos = buscarVideosEpisodio(carregada, anime, episodio),
            servidorPreferido = null,
            // INKVERSE pacote 164: qualidade
            // automatica pela internet ao retomar;
            // a preferida da fonte manda por cima.
            qualidadePreferida =
            qualidadeEfetivaPelaInternet(
                context = context,
                qualidadeManual = qualidadePreferidaDaFonte(
                    context,
                    carregada.pacote,
                ),
            ),
            evitarLocal = true,
        ) ?: throw IllegalStateException(
            "Nenhum servidor devolveu vídeo pra este episódio. " +
                "Abra o anime e escolha o servidor manualmente.",
        )
        val video = escolhido.video
        val headersJson = JSONObject()
        escolhido.headers.forEach { (nome, valor) ->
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
            putExtra(PlayerActivity.EXTRA_AUDIOS, audiosDoVideoJson(video))
            putExtra(
                PlayerActivity.EXTRA_MPV_ARGS,
                mpvArgsDoVideoJson(video),
            )
            putExtra(
                PlayerActivity.EXTRA_TIMESTAMPS,
                timestampsDoVideoJson(video),
            )
            if (!video.mimeType.isNullOrBlank()) {
                putExtra(PlayerActivity.EXTRA_MIME, video.mimeType)
            }
            putExtra(PlayerActivity.EXTRA_ANIME_ID, item.animeId)
            putExtra(PlayerActivity.EXTRA_EPISODIO_ID, item.episodioId)
            putExtra(PlayerActivity.EXTRA_POSICAO_MS, item.posicaoMs)
            putExtra("inkverse_player_fonte_id", item.fonteId)
            putExtra(PlayerActivity.EXTRA_ANIME_URL, item.animeUrl)
            putExtra(PlayerActivity.EXTRA_ANIME_TITULO, item.animeTitulo)
            putExtra(PlayerActivity.EXTRA_SERVIDOR, escolhido.servidor)
            putExtra(
                PlayerActivity.EXTRA_QUALIDADE,
                qualidadeDoVideo(video) ?: -1,
            )
        }
        context.startActivity(intent)
        null
    } catch (e: Exception) {
        e.message ?: "Não consegui retomar este episódio."
    } catch (e: LinkageError) {
        "Não consegui retomar este episódio nesta fonte."
    }
}
