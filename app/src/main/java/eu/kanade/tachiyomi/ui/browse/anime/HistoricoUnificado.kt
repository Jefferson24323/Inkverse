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
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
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
import mihon.icons.materialsymbols.rounded.Schedule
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
    val principal = LocalAppLayout.current == AppLayout.INKVERSE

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
        verticalArrangement = Arrangement.spacedBy(
            if (principal) 10.dp else 8.dp,
        ),
        modifier = Modifier.fillMaxSize(),
    ) {
        item(key = "titulo") {
            if (principal) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.padding(horizontal = 4.dp),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Schedule,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.size(26.dp),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = stringResource(MR.strings.ink_historico),
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.Bold,
                    )
                }
            } else {
                Text(
                    text = stringResource(MR.strings.ink_historico),
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.padding(
                        horizontal = 4.dp,
                        vertical = 4.dp,
                    ),
                )
            }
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
        if (principal) {
            // INKVERSE pacote 184: a aba Tudo mistura os dois
            // na mesma linha do tempo por dia dos lados
            // separados, igual ao print.
            val grupos = itens.groupBy { entrada ->
                if (entrada.quando > 0) {
                    chaveDiaHistorico(entrada.quando)
                } else {
                    "sem-data"
                }
            }
            grupos.forEach { (chave, itensDoDia) ->
                item(key = "dia-" + chave) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Box(
                            modifier = Modifier
                                .padding(start = 11.dp)
                                .size(9.dp)
                                .clip(CircleShape)
                                .background(
                                    MaterialTheme.colorScheme.primary,
                                ),
                        )
                        Spacer(Modifier.width(12.dp))
                        Text(
                            text = if (chave == "sem-data") {
                                stringResource(
                                    MR.strings.ink_sem_data_conhecida,
                                )
                            } else {
                                rotuloDiaHistorico(
                                    itensDoDia.first().quando,
                                )
                            },
                            style = MaterialTheme
                                .typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                        )
                        Spacer(Modifier.width(8.dp))
                        Box(
                            modifier = Modifier
                                .clip(CircleShape)
                                .background(
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                )
                                .padding(
                                    horizontal = 8.dp,
                                    vertical = 2.dp,
                                ),
                        ) {
                            Text(
                                text = itensDoDia.size.toString(),
                                color = Color.White,
                                style = MaterialTheme
                                    .typography.labelMedium,
                                fontWeight = FontWeight.Bold,
                            )
                        }
                    }
                }
                items(itensDoDia, key = { it.chave }) { entrada ->
                    Row {
                        Box(
                            modifier = Modifier
                                .padding(start = 15.dp)
                                .width(2.dp)
                                .height(96.dp)
                                .background(
                                    MaterialTheme.colorScheme
                                        .outlineVariant,
                                ),
                        )
                        Spacer(Modifier.width(14.dp))
                        Box(modifier = Modifier.weight(1f)) {
                            EntradaHistoricoUnificado(
                                entrada = entrada,
                                principal = true,
                                retomandoChave = retomandoChave,
                                onRetomandoChave = {
                                    retomandoChave = it
                                },
                                onErro = { erro = it },
                                onRecarregar = { recarregar++ },
                            )
                        }
                    }
                }
            }
        } else {
            items(itens, key = { it.chave }) { entrada ->
                EntradaHistoricoUnificado(
                    entrada = entrada,
                    principal = false,
                    retomandoChave = retomandoChave,
                    onRetomandoChave = { retomandoChave = it },
                    onErro = { erro = it },
                    onRecarregar = { recarregar++ },
                )
            }
        }
    }
}

@Composable
private fun EntradaHistoricoUnificado(
    entrada: ItemHistoricoUnificado,
    principal: Boolean,
    retomandoChave: String?,
    onRetomandoChave: (String?) -> Unit,
    onErro: (String?) -> Unit,
    onRecarregar: () -> Unit,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    when (entrada) {
        is ItemHistoricoUnificado.Manga -> {
            val item = entrada.item
            LinhaHistoricoUnificado(
                selo = stringResource(MR.strings.ink_manga),
                titulo = item.title,
                detalhe = detalheManga(item),
                quando = entrada.quando,
                progresso = when {
                    item.chapterRead -> 1f
                    // Sem total de paginas salvo nao ha fracao
                    // real: -1 vira gradiente suave na linha.
                    principal && item.lastPageRead > 0 -> -1f
                    else -> null
                },
                retomando = false,
                principal = principal,
                capa = {
                    if (principal) {
                        Box(
                            modifier = Modifier
                                .size(width = 96.dp, height = 64.dp)
                                .clip(RoundedCornerShape(10.dp))
                                .background(
                                    MaterialTheme.colorScheme
                                        .surfaceVariant,
                                )
                                .clickable {
                                    navigator.push(
                                        MangaRoute(item.mangaId),
                                    )
                                },
                        ) {
                            AsyncImage(
                                model = item.coverData,
                                contentDescription = item.title,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                        }
                    } else {
                        MangaCover.Book(
                            data = item.coverData,
                            modifier = Modifier.size(
                                width = 48.dp,
                                height = 68.dp,
                            ),
                            onClick = {
                                navigator.push(MangaRoute(item.mangaId))
                            },
                        )
                    }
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
                        onRecarregar()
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
                progresso = if (
                    item.duracaoMs > 0 && item.posicaoMs > 0
                ) {
                    (item.posicaoMs.toFloat() / item.duracaoMs.toFloat())
                        .coerceIn(0f, 1f)
                } else {
                    null
                },
                retomando = retomandoChave == entrada.chave,
                principal = principal,
                capa = {
                    CapaAnimeHistorico(
                        item = item,
                        principal = principal,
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
                                AnimeDetailsRoute(
                                    item.fonteId,
                                    item.animeUrl,
                                ),
                            )
                        },
                    )
                },
                onRetomar = {
                    if (retomandoChave == null) {
                        onRetomandoChave(entrada.chave)
                        onErro(null)
                        escopo.launch {
                            onErro(retomarEpisodioSalvo(context, item))
                            onRetomandoChave(null)
                        }
                    }
                },
                onRemover = {
                    escopo.launch {
                        runCatching {
                            AnimeBanco.removerHistorico(
                                context,
                                item.animeId,
                            )
                        }
                        onRecarregar()
                    }
                },
            )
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
        episodio + " • " + formatarTempoUnificado(
            if (item.duracaoMs > 0) {
                item.posicaoMs.coerceAtMost(item.duracaoMs)
            } else {
                item.posicaoMs
            },
        )
    } else {
        episodio + " • " + stringResource(MR.strings.ink_assistido)
    }
}

@Composable
private fun CapaAnimeHistorico(
    item: HistoricoAnimeSalvo,
    principal: Boolean,
    onClick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .size(
                width = if (principal) 96.dp else 48.dp,
                height = if (principal) 64.dp else 68.dp,
            )
            .clip(RoundedCornerShape(if (principal) 10.dp else 8.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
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
    principal: Boolean,
    capa: @Composable () -> Unit,
    onRetomar: () -> Unit,
    onRemover: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(if (principal) 16.dp else 14.dp),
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
            modifier = Modifier.padding(if (principal) 12.dp else 10.dp),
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
                        text = if (principal && quando > 0) {
                            SimpleDateFormat(
                                "HH:mm",
                                Locale("pt", "BR"),
                            ).format(Date(quando))
                        } else {
                            formatarQuandoUnificado(quando)
                        },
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
                    Spacer(Modifier.height(if (principal) 6.dp else 5.dp))
                    if (principal) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(4.dp)
                                .clip(RoundedCornerShape(50))
                                .background(
                                    MaterialTheme.colorScheme
                                        .surfaceVariant,
                                ),
                        ) {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth(
                                        if (progresso < 0f) {
                                            1f
                                        } else {
                                            progresso
                                        },
                                    )
                                    .height(4.dp)
                                    .background(
                                        Brush.horizontalGradient(
                                            listOf(
                                                Color(0xFF7C3AED),
                                                Color(0xFF06B6D4),
                                            ),
                                        ),
                                        alpha = if (progresso < 0f) {
                                            0.35f
                                        } else {
                                            1f
                                        },
                                    ),
                            )
                        }
                    } else {
                        LinearProgressIndicator(
                            progress = { progresso },
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                }
            }
            Spacer(Modifier.width(6.dp))
            if (retomando) {
                CircularProgressIndicator(modifier = Modifier.size(26.dp))
            } else {
                Box(
                    modifier = Modifier
                        .size(if (principal) 40.dp else 36.dp)
                        .clip(CircleShape)
                        .then(
                            if (principal) {
                                Modifier.background(
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                )
                            } else {
                                Modifier.background(
                                    MaterialTheme.colorScheme
                                        .primaryContainer,
                                )
                            },
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = stringResource(MR.strings.ink_continuar),
                        tint = if (principal) {
                            Color.White
                        } else {
                            MaterialTheme.colorScheme.onPrimaryContainer
                        },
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
