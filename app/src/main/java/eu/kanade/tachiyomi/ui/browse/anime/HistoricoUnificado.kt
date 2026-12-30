package eu.kanade.tachiyomi.ui.browse.anime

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
import androidx.compose.material3.Surface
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
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import tachiyomi.domain.history.model.HistoryWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

// INKVERSE pacote 170 (item 58 do PDF): historico unico.
// A terceira opcao da divisao do Historico mistura manga e
// anime por data, reaproveitando o historico de cada lado:
// tocar retoma do ponto certo (leitor no capitulo/pagina
// salvos, player na posicao salva), a capa abre a obra e a
// lixeira remove so aquele item do lado dele. As abas
// separadas e o limpar de cada lado continuam como eram.
// Consultas limitadas e fora da thread da tela, pro volume
// da biblioteca dele. No modo anonimo o anime fica fora,
// igual a fileira unificada do Inicio (pacote 148).

private sealed interface ItemHistoricoUnificado {
    val quando: Long
    val chave: String

    data class Manga(val item: HistoryWithRelations) : ItemHistoricoUnificado {
        override val quando: Long = item.readAt?.toEpochMilliseconds() ?: 0L
        override val chave: String = "manga-" + item.id
    }

    data class Anime(val item: HistoricoAnimeSalvo) : ItemHistoricoUnificado {
        override val quando: Long = item.assistidoEm
        override val chave: String = "anime-" + item.animeId
    }
}

@Composable
fun HistoricoUnificadoContent() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    var itens by remember { mutableStateOf<List<ItemHistoricoUnificado>>(emptyList()) }
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }
    var retomandoChave by remember { mutableStateOf<String?>(null) }
    var erro by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(recarregar) {
        itens = try {
            withContext(Dispatchers.IO) {
                val mangas = context.applicationContext.appGraph.getHistory
                    .subscribe("")
                    .first()
                    .take(200)
                    .map { ItemHistoricoUnificado.Manga(it) }
                val animes = if (modoAnonimoAtivo(context)) {
                    emptyList()
                } else {
                    AnimeBanco.historico(context)
                        .take(200)
                        .map { ItemHistoricoUnificado.Anime(it) }
                }
                (mangas + animes)
                    .sortedByDescending { it.quando }
                    .take(300)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (_: Exception) {
            emptyList()
        }
        carregou = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (carregou && itens.isEmpty()) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = stringResource(MR.strings.ink_nada_por_aqui_ainda_quando),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        return
    }

    LazyColumn(
        contentPadding = PaddingValues(12.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
        modifier = Modifier.fillMaxSize(),
    ) {
        item(key = "titulo") {
            Text(
                text = stringResource(MR.strings.ink_historico),
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(horizontal = 4.dp, vertical = 4.dp),
            )
        }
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
        items(itens, key = { it.chave }) { entrada ->
            when (entrada) {
                is ItemHistoricoUnificado.Manga -> {
                    val item = entrada.item
                    LinhaHistoricoUnificado(
                        selo = stringResource(MR.strings.ink_manga),
                        titulo = item.title,
                        detalhe = detalheManga(item),
                        quando = entrada.quando,
                        progresso = null,
                        retomando = false,
                        capa = {
                            MangaCover.Book(
                                data = item.coverData,
                                modifier = Modifier.size(width = 48.dp, height = 68.dp),
                                onClick = { navigator.push(MangaRoute(item.mangaId)) },
                            )
                        },
                        onRetomar = {
                            context.startActivity(
                                ReaderActivity.newIntent(
                                    context,
                                    item.mangaId,
                                    item.chapterId,
                                ),
                            )
                        },
                        onRemover = {
                            escopo.launch {
                                runCatching {
                                    context.applicationContext.appGraph
                                        .removeHistory.await(item)
                                }
                                recarregar++
                            }
                        },
                    )
                }
                is ItemHistoricoUnificado.Anime -> {
                    val item = entrada.item
                    LinhaHistoricoUnificado(
                        selo = stringResource(MR.strings.ink_anime),
                        titulo = item.animeTitulo,
                        detalhe = detalheAnime(item),
                        quando = entrada.quando,
                        progresso = if (item.duracaoMs > 0 && item.posicaoMs > 0) {
                            (item.posicaoMs.toFloat() / item.duracaoMs.toFloat())
                                .coerceIn(0f, 1f)
                        } else {
                            null
                        },
                        retomando = retomandoChave == entrada.chave,
                        capa = {
                            CapaAnimeHistorico(
                                item = item,
                                onClick = {
                                    AnimeFontes.lembrarAnime(
                                        item.fonteId,
                                        SAnime.create().apply {
                                            url = item.animeUrl
                                            title = item.animeTitulo
                                            thumbnail_url = item.capa
                                        },
                                    )
                                    navigator.push(
                                        AnimeDetailsRoute(item.fonteId, item.animeUrl),
                                    )
                                },
                            )
                        },
                        onRetomar = {
                            if (retomandoChave == null) {
                                retomandoChave = entrada.chave
                                erro = null
                                escopo.launch {
                                    erro = retomarEpisodioSalvo(context, item)
                                    retomandoChave = null
                                }
                            }
                        },
                        onRemover = {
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
}

@Composable
private fun detalheManga(item: HistoryWithRelations): String {
    val partes = mutableListOf<String>()
    if (item.chapterNumber > -1) {
        partes += stringResource(MR.strings.ink_capitulo) + " " +
            formatarNumero(item.chapterNumber)
    }
    if (item.chapterRead) {
        partes += stringResource(MR.strings.ink_concluido)
    } else if (item.lastPageRead > 0) {
        // Pagina salva e indice base 0; a visivel e +1
        // (pacotes 124-126).
        partes += stringResource(MR.strings.ink_pagina) + " " +
            (item.lastPageRead + 1)
    }
    return partes.joinToString(" • ")
}

@Composable
private fun detalheAnime(item: HistoricoAnimeSalvo): String {
    val episodio = item.episodioNome.ifBlank {
        stringResource(MR.strings.ink_episodio)
    }
    return if (item.posicaoMs > 0) {
        episodio + " • " + formatarTempoUnificado(item.posicaoMs)
    } else {
        episodio + " • " + stringResource(MR.strings.ink_assistido)
    }
}

@Composable
private fun CapaAnimeHistorico(item: HistoricoAnimeSalvo, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(width = 48.dp, height = 68.dp)
            .clip(RoundedCornerShape(8.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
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
}

@Composable
private fun LinhaHistoricoUnificado(
    selo: String,
    titulo: String,
    detalhe: String,
    quando: Long,
    progresso: Float?,
    retomando: Boolean,
    capa: @Composable () -> Unit,
    onRetomar: () -> Unit,
    onRemover: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(14.dp),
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
            modifier = Modifier.padding(10.dp),
        ) {
            capa()
            Spacer(Modifier.width(10.dp))
            Column(modifier = Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50))
                            .background(MaterialTheme.colorScheme.primaryContainer)
                            .padding(horizontal = 7.dp, vertical = 2.dp),
                    ) {
                        Text(
                            text = selo,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onPrimaryContainer,
                        )
                    }
                    Spacer(Modifier.width(6.dp))
                    Text(
                        text = formatarQuandoUnificado(quando),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                Spacer(Modifier.height(3.dp))
                Text(
                    text = titulo,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                if (detalhe.isNotBlank()) {
                    Text(
                        text = detalhe,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                if (progresso != null) {
                    Spacer(Modifier.height(5.dp))
                    LinearProgressIndicator(
                        progress = { progresso },
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            }
            Spacer(Modifier.width(6.dp))
            if (retomando) {
                CircularProgressIndicator(modifier = Modifier.size(26.dp))
            } else {
                Box(
                    modifier = Modifier
                        .size(36.dp)
                        .clip(CircleShape)
                        .background(MaterialTheme.colorScheme.primaryContainer),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = stringResource(MR.strings.ink_continuar),
                        tint = MaterialTheme.colorScheme.onPrimaryContainer,
                    )
                }
            }
            IconButton(onClick = onRemover) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Delete,
                    contentDescription = stringResource(
                        MR.strings.ink_remover_do_historico,
                    ),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
}

private fun formatarNumero(numero: Double): String =
    if (numero % 1.0 == 0.0) numero.toLong().toString() else numero.toString()

private fun formatarTempoUnificado(ms: Long): String {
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

private fun formatarQuandoUnificado(millis: Long): String =
    if (millis <= 0L) {
        ""
    } else {
        SimpleDateFormat("dd/MM/yyyy HH:mm", Locale("pt", "BR"))
            .format(Date(millis))
    }
