package eu.kanade.presentation.more.stats

import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyItemScope
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import eu.kanade.presentation.more.stats.components.StatsItem
import eu.kanade.presentation.more.stats.components.StatsOverviewItem
import eu.kanade.presentation.more.stats.data.StatsData
import eu.kanade.presentation.util.toDurationString
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.ui.browse.anime.DivisaoMangasAnimes
import mihon.app.di.appGraph
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.CollectionsBookmark
import mihon.icons.materialsymbols.rounded.DoneAll
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.LocalLibrary
import mihon.icons.materialsymbols.rounded.Schedule
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.SectionCard
import tachiyomi.presentation.core.components.material.padding
import tachiyomi.presentation.core.i18n.stringResource
import java.io.File
import java.io.FileOutputStream
import java.util.Locale
import kotlin.time.DurationUnit
import kotlin.time.toDuration

@Composable
fun StatsScreenContent(
    state: StatsScreenState.Success,
    paddingValues: PaddingValues,
) {
    // INKVERSE auditoria 36: mesma barra unica Mangas | Animes
    // da Biblioteca, do Historico e do Navegar. O perfil Seu
    // universo fica sempre no topo; abaixo, as secoes da midia
    // escolhida.
    var midia by remember { mutableIntStateOf(0) }
    LazyColumn(
        contentPadding = paddingValues,
        verticalArrangement = Arrangement.spacedBy(MaterialTheme.padding.small),
    ) {
        item {
            PerfilInkverseSection(state)
        }
        // INKVERSE pacote 169 (item 55 do PDF):
        // retrospectiva do ano logo abaixo do Seu universo.
        item {
            RetrospectivaInkverseSection(state)
        }
        item {
            DivisaoMangasAnimes(
                midia = midia,
                onMudar = { midia = it },
            )
        }
        if (midia == 0) {
            item {
                OverviewSection(state.overview)
            }
            item {
                TitlesStats(state.titles)
            }
            item {
                ChapterStats(state.chapters)
            }
            item {
                TrackerStats(state.trackers)
            }
            item {
                HabitosSection(state.habitos)
            }
            item {
                NotasSection(state.notas)
            }
        } else {
            animeStatsItems(
                data = state.anime,
                carregando = state.animeCarregando,
            )
        }
    }
}

@Composable
private fun LazyItemScope.OverviewSection(
    data: StatsData.Overview,
) {
    val none = stringResource(MR.strings.none)
    val context = LocalContext.current
    val readDurationString = remember(data.totalReadDuration) {
        data.totalReadDuration
            .toDuration(DurationUnit.MILLISECONDS)
            .toDurationString(context, fallback = none)
    }
    SectionCard(MR.strings.label_overview_section) {
        Row(
            modifier = Modifier.height(IntrinsicSize.Min),
        ) {
            StatsOverviewItem(
                title = data.libraryMangaCount.toString(),
                subtitle = stringResource(MR.strings.in_library),
                icon = MaterialSymbols.Rounded.CollectionsBookmark,
            )
            StatsOverviewItem(
                title = readDurationString,
                subtitle = stringResource(MR.strings.label_read_duration),
                icon = MaterialSymbols.Rounded.Schedule,
            )
            StatsOverviewItem(
                title = data.completedMangaCount.toString(),
                subtitle = stringResource(MR.strings.label_completed_titles),
                icon = MaterialSymbols.Rounded.LocalLibrary,
            )
        }
    }
}

@Composable
private fun LazyItemScope.TitlesStats(
    data: StatsData.Titles,
) {
    SectionCard(MR.strings.label_titles_section) {
        Row {
            StatsItem(
                data.globalUpdateItemCount.toString(),
                stringResource(MR.strings.label_titles_in_global_update),
            )
            StatsItem(
                data.startedMangaCount.toString(),
                stringResource(MR.strings.label_started),
            )
            StatsItem(
                data.localMangaCount.toString(),
                stringResource(MR.strings.label_local),
            )
        }
    }
}

@Composable
private fun LazyItemScope.ChapterStats(
    data: StatsData.Chapters,
) {
    SectionCard(MR.strings.chapters) {
        Row {
            StatsItem(
                data.totalChapterCount.toString(),
                stringResource(MR.strings.label_total_chapters),
            )
            StatsItem(
                data.readChapterCount.toString(),
                stringResource(MR.strings.label_read_chapters),
            )
            StatsItem(
                data.downloadCount.toString(),
                stringResource(MR.strings.label_downloaded),
            )
        }
    }
}

@Composable
private fun LazyItemScope.TrackerStats(
    data: StatsData.Trackers,
) {
    val notApplicable = stringResource(MR.strings.not_applicable)
    val meanScoreStr = remember(data.trackedTitleCount, data.meanScore) {
        if (data.trackedTitleCount > 0 && !data.meanScore.isNaN()) {
            // All other numbers are localized in English
            "%.2f ★".format(Locale.ENGLISH, data.meanScore)
        } else {
            notApplicable
        }
    }
    SectionCard(MR.strings.label_tracker_section) {
        Row {
            StatsItem(
                data.trackedTitleCount.toString(),
                stringResource(MR.strings.label_tracked_titles),
            )
            StatsItem(
                meanScoreStr,
                stringResource(MR.strings.label_mean_score),
            )
            StatsItem(
                data.trackerCount.toString(),
                stringResource(MR.strings.label_used),
            )
        }
    }
}

// INKVERSE auditoria 36: secoes de anime das estatisticas,
// nos mesmos cartoes e itens das de manga, na identidade
// roxo/ciano. Tempo assistido e estimativa declarada na tela.
private fun LazyListScope.animeStatsItems(
    data: StatsData.Anime?,
    carregando: Boolean,
) {
    if (carregando) {
        item {
            SectionCard {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(12.dp))
                    Text(
                        text = "Contando seus animes...",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
        return
    }
    if (data == null) {
        item {
            SectionCard {
                Text(
                    text = "Não consegui contar os animes agora. " +
                        "Feche e abra as estatísticas de novo.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        return
    }
    val vazio = data.biblioteca == 0L &&
        data.episodiosAssistidos == 0L &&
        data.historico == 0L &&
        data.downloadsConcluidos == 0L &&
        data.downloadsNaFila == 0L
    if (vazio) {
        item {
            SectionCard {
                Text(
                    text = "Nenhum anime por aqui ainda",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                )
                Spacer(Modifier.height(6.dp))
                Text(
                    text = "Adicione animes em Navegar, na aba " +
                        "Animes, e assista um episódio: a " +
                        "biblioteca, o tempo assistido e as fontes " +
                        "mais assistidas aparecem aqui.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        return
    }
    item {
        SectionCard {
            Text(
                text = "Animes",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.height(12.dp))
            Row(modifier = Modifier.height(IntrinsicSize.Min)) {
                StatsOverviewItem(
                    title = formatarNumeroLongoInkverse(data.biblioteca),
                    subtitle = "Na biblioteca",
                    icon = MaterialSymbols.Rounded.CollectionsBookmark,
                )
                StatsOverviewItem(
                    title = formatarTempoAnime(data.tempoAssistidoMs),
                    subtitle = "Tempo assistido (estimado)",
                    icon = MaterialSymbols.Rounded.Schedule,
                )
                StatsOverviewItem(
                    title = formatarNumeroLongoInkverse(
                        data.episodiosAssistidos,
                    ),
                    subtitle = "Episódios assistidos",
                    icon = MaterialSymbols.Rounded.DoneAll,
                )
            }
            Spacer(Modifier.height(10.dp))
            Text(
                text = notaTempoAnime(
                    data,
                    if (data.duracoesLimitadas > 0L) {
                        stringResource(
                            MR.strings
                                .ink_stats_duracoes_limitadas,
                            formatarNumeroLongoInkverse(
                                data.duracoesLimitadas,
                            ),
                        )
                    } else {
                        null
                    },
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
    item {
        SectionCard {
            Text(
                text = "Sua coleção de animes",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.height(12.dp))
            Row {
                StatsItem(
                    formatarNumeroLongoInkverse(data.emAndamento),
                    "Em andamento",
                )
                StatsItem(
                    formatarNumeroLongoInkverse(data.concluidos),
                    "Concluídos",
                )
                StatsItem(
                    formatarNumeroLongoInkverse(data.categorias),
                    "Categorias",
                )
            }
            Spacer(Modifier.height(12.dp))
            Row {
                StatsItem(
                    formatarNumeroLongoInkverse(
                        data.episodiosBiblioteca,
                    ),
                    "Episódios na biblioteca",
                )
                StatsItem(
                    formatarNumeroLongoInkverse(data.historico),
                    "Animes no histórico",
                )
                StatsItem(
                    formatarNumeroLongoInkverse(
                        data.downloadsConcluidos,
                    ),
                    "Episódios baixados",
                )
            }
            if (data.downloadsBytes > 0L || data.downloadsNaFila > 0L) {
                Spacer(Modifier.height(12.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Download,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = notaDownloadsAnime(data),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
    }
    item {
        HabitosSection(data.habitos)
    }
    item {
        NotasSection(data.notas)
    }
    // INKVERSE pacote 206: bloco de trackers e de
    // atualizacao automatica do anime, igual aos blocos
    // do manga (monitorados/usados e na atualizacao
    // global). Sem nota media: o vinculo de anime nao
    // guarda nota, entao nada e inventado.
    item {
        SectionCard(MR.strings.label_tracker_section) {
            Row {
                StatsItem(
                    formatarNumeroLongoInkverse(
                        data.animesVinculadosTracker,
                    ),
                    stringResource(
                        MR.strings.ink_stats_anime_monitorados,
                    ),
                )
                StatsItem(
                    formatarNumeroLongoInkverse(
                        data.servicosTracker,
                    ),
                    stringResource(
                        MR.strings.ink_stats_anime_servicos,
                    ),
                )
            }
        }
    }
    item {
        SectionCard {
            Text(
                text = stringResource(
                    MR.strings
                        .ink_stats_anime_atualizacao_automatica,
                ),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.height(12.dp))
            Row {
                StatsItem(
                    formatarNumeroLongoInkverse(
                        data.animesNaAtualizacaoAutomatica,
                    ),
                    stringResource(
                        MR.strings
                            .ink_stats_anime_na_atualizacao,
                    ),
                )
                StatsItem(
                    if (data.atualizacaoAutomaticaLigada) {
                        stringResource(
                            MR.strings
                                .ink_stats_anime_atualizacao_ligada,
                            data
                                .atualizacaoAutomaticaIntervaloHoras,
                        )
                    } else {
                        stringResource(
                            MR.strings
                                .ink_stats_anime_atualizacao_desligada,
                        )
                    },
                    stringResource(
                        MR.strings
                            .ink_stats_anime_atualizacao_automatica,
                    ),
                )
                StatsItem(
                    formatarNumeroInkverse(
                        data.atualizacaoAutomaticaLimite,
                    ),
                    stringResource(
                        MR.strings
                            .ink_stats_anime_atualizacao_limite,
                    ),
                )
            }
        }
    }
    if (data.fontesMaisAssistidas.isNotEmpty()) {
        item {
            SectionCard {
                Text(
                    text = "Fontes mais assistidas",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                )
                Spacer(Modifier.height(8.dp))
                data.fontesMaisAssistidas.forEachIndexed { indice, fonte ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Box(
                            modifier = Modifier
                                .size(32.dp)
                                .clip(CircleShape)
                                .background(
                                    Brush.horizontalGradient(
                                        listOf(InkRoxo, InkCiano),
                                    ),
                                ),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text(
                                text = (indice + 1).toString(),
                                color = Color.White,
                                fontWeight = FontWeight.Bold,
                                style = MaterialTheme.typography.bodySmall,
                            )
                        }
                        Spacer(Modifier.width(12.dp))
                        Text(
                            text = fonte.nome,
                            style = MaterialTheme.typography.bodyMedium,
                            fontWeight = FontWeight.Bold,
                            maxLines = 1,
                            modifier = Modifier.weight(1f),
                        )
                        Text(
                            text = formatarNumeroLongoInkverse(
                                fonte.assistidos,
                            ) + " ep.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme
                                .colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }
}

// INKVERSE pacote 352 (ultima fatia do
// AniZen, Apache 2.0 com credito): habitos
// igual ao "Temporal Patterns" de la, nos
// dois lados. Sem historico, diz que ainda
// nao ha dado em vez de inventar numero.
@Composable
private fun LazyItemScope.HabitosSection(
    data: StatsData.Habitos?,
) {
    SectionCard {
        Text(
            text = stringResource(
                MR.strings.ink_stats_habitos,
            ),
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold,
        )
        Spacer(Modifier.height(12.dp))
        if (data == null || data.total == 0L) {
            Text(
                text = stringResource(
                    MR.strings.ink_stats_habitos_sem_dados,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme
                    .colorScheme.onSurfaceVariant,
            )
        } else {
            Row {
                StatsItem(
                    stringResource(
                        when (data.periodoPreferido) {
                            0 -> MR.strings.ink_stats_manha
                            1 -> MR.strings.ink_stats_tarde
                            2 -> MR.strings.ink_stats_noite
                            3 ->
                                MR.strings
                                    .ink_stats_madrugada
                            else ->
                                MR.strings
                                    .ink_stats_habitos_sem_dados
                        },
                    ),
                    stringResource(
                        MR.strings
                            .ink_stats_periodo_preferido,
                    ),
                )
                StatsItem(
                    "%.1f".format(
                        Locale.getDefault(),
                        data.porSemana,
                    ),
                    stringResource(
                        MR.strings.ink_stats_por_semana,
                    ),
                )
                StatsItem(
                    formatarNumeroLongoInkverse(data.total),
                    stringResource(
                        MR.strings.ink_stats_total_historico,
                    ),
                )
            }
            if (data.destaque24h != null) {
                Spacer(Modifier.height(8.dp))
                Text(
                    text = stringResource(
                        MR.strings.ink_stats_destaque_24h,
                    ) + ": " + data.destaque24h,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme
                        .colorScheme.onSurfaceVariant,
                    maxLines = 1,
                )
            }
            if (data.destaque30d != null) {
                Spacer(Modifier.height(4.dp))
                Text(
                    text = stringResource(
                        MR.strings.ink_stats_destaque_30d,
                    ) + ": " + data.destaque30d,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme
                        .colorScheme.onSurfaceVariant,
                    maxLines = 1,
                )
            }
        }
    }
}

// INKVERSE pacote 352: distribuicao de
// notas 1 a 10 em barras roxo/ciano, igual
// ao "Score Distribution" do AniZen, nos
// dois lados. Sem nota, diz que ainda nao
// ha dado.
@Composable
private fun LazyItemScope.NotasSection(
    data: StatsData.Notas?,
) {
    SectionCard {
        Text(
            text = stringResource(
                MR.strings.ink_stats_notas,
            ),
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold,
        )
        Spacer(Modifier.height(12.dp))
        if (data == null || data.totalAvaliados == 0L) {
            Text(
                text = stringResource(
                    MR.strings.ink_stats_notas_sem_dados,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme
                    .colorScheme.onSurfaceVariant,
            )
        } else {
            val maior = data.distribuicao.maxOrNull()
                ?.coerceAtLeast(1L) ?: 1L
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(140.dp),
                horizontalArrangement =
                Arrangement.spacedBy(6.dp),
                verticalAlignment = Alignment.Bottom,
            ) {
                data.distribuicao.forEachIndexed { indice, total ->
                    Column(
                        modifier = Modifier.weight(1f),
                        horizontalAlignment =
                        Alignment.CenterHorizontally,
                    ) {
                        if (total > 0L) {
                            Text(
                                text =
                                formatarNumeroLongoInkverse(
                                    total,
                                ),
                                style = MaterialTheme
                                    .typography.labelSmall,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme
                                    .colorScheme.primary,
                                maxLines = 1,
                            )
                        }
                        Spacer(Modifier.height(4.dp))
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .fillMaxHeight(
                                    (
                                        total.toFloat() /
                                            maior.toFloat()
                                        )
                                        .coerceAtLeast(0.02f),
                                )
                                .clip(
                                    RoundedCornerShape(
                                        topStart = 6.dp,
                                        topEnd = 6.dp,
                                    ),
                                )
                                .background(
                                    Brush.verticalGradient(
                                        listOf(
                                            InkRoxo,
                                            InkCiano,
                                        ),
                                    ),
                                ),
                        )
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = (indice + 1).toString(),
                            style = MaterialTheme
                                .typography.labelMedium,
                            fontWeight = if (total > 0L) {
                                FontWeight.Bold
                            } else {
                                FontWeight.Normal
                            },
                        )
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Text(
                text = stringResource(
                    MR.strings.ink_stats_notas_base,
                    formatarNumeroLongoInkverse(
                        data.totalAvaliados,
                    ),
                ),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme
                    .colorScheme.onSurfaceVariant,
                textAlign = TextAlign.Center,
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

private fun notaTempoAnime(
    data: StatsData.Anime,
    notaLimitadas: String?,
): String {
    val base = "O tempo soma a duração salva dos episódios " +
        "assistidos e a posição dos que você começou." +
        if (notaLimitadas != null) {
            " " + notaLimitadas
        } else {
            ""
        }
    val semDuracao = data.assistidosSemDuracao
    return when {
        semDuracao == 0L -> base
        semDuracao == 1L ->
            base + " 1 episódio assistido sem " +
                "duração registrada não entrou na conta."
        else ->
            base + " " +
                formatarNumeroLongoInkverse(semDuracao) +
                " episódios assistidos sem duração registrada não " +
                "entraram na conta."
    }
}

private fun notaDownloadsAnime(data: StatsData.Anime): String {
    val fila = data.downloadsNaFila
    if (data.downloadsBytes <= 0L) {
        return if (fila == 1L) {
            "1 download na fila"
        } else {
            formatarNumeroLongoInkverse(fila) + " downloads na fila"
        }
    }
    val tamanho = "Downloads ocupam " +
        formatarBytesAnime(data.downloadsBytes)
    return when {
        fila == 0L -> tamanho
        fila == 1L -> tamanho + " · 1 na fila"
        else ->
            tamanho + " · " +
                formatarNumeroLongoInkverse(fila) + " na fila"
    }
}

private fun formatarNumeroLongoInkverse(numero: Long): String {
    return java.text.NumberFormat
        .getInstance(Locale("pt", "BR"))
        .format(numero)
}

private fun formatarTempoAnime(ms: Long): String {
    if (ms <= 0L) return "0min"
    val minutosTotais = ms / 60_000L
    val dias = minutosTotais / (24L * 60L)
    val horas = (minutosTotais % (24L * 60L)) / 60L
    val minutos = minutosTotais % 60L
    return when {
        dias > 0L -> "${dias}d ${horas}h"
        horas > 0L -> "${horas}h ${minutos}min"
        minutos > 0L -> "${minutos}min"
        else -> "menos de 1min"
    }
}

private fun formatarBytesAnime(bytes: Long): String {
    if (bytes <= 0L) return "0 MB"
    val kb = 1024.0
    val mb = kb * 1024.0
    val gb = mb * 1024.0
    val locale = Locale("pt", "BR")
    return when {
        bytes >= gb -> String.format(locale, "%.2f GB", bytes / gb)
        bytes >= mb -> String.format(locale, "%.1f MB", bytes / mb)
        else -> String.format(locale, "%.0f KB", bytes / kb)
    }
}

private fun formatarNumeroInkverse(numero: Int): String {
    return java.text.NumberFormat.getInstance(java.util.Locale("pt", "BR")).format(numero)
}

private val InkRoxo = Color(0xFF7C3AED)
private val InkCiano = Color(0xFF06B6D4)

@Composable
private fun textoCompartilharPerfil(
    nivel: Int,
    tituloNivel: String,
    capitulosLidos: Int,
    episodiosAssistidos: Int,
    obrasBiblioteca: Int,
    animesBiblioteca: Int,
    sequenciaDias: Int,
): String {
    return stringResource(
        MR.strings.ink_perfil_compartilhar_texto,
        nivel,
        tituloNivel,
        formatarNumeroInkverse(capitulosLidos),
        formatarNumeroInkverse(episodiosAssistidos),
        obrasBiblioteca,
        animesBiblioteca,
        sequenciaDias,
    )
}

internal data class ConquistaInkverse(
    val titulo: String,
    val descricao: String,
    val atual: Int,
    val meta: Int,
) {
    val desbloqueada: Boolean get() = atual >= meta
}

// INKVERSE pacote 206 (paridade, leva 14): nivel do Seu
// universo somando capitulos lidos e episodios
// assistidos na mesma curva de sempre. Como so soma, o
// nivel nunca cai: quem ja era veterano na leitura
// continua no mesmo nivel ou sobe com o que assiste.
internal data class NivelInkverse(
    val nivel: Int,
    val titulo: String,
    val progresso: Float,
    val faltam: Int,
)

internal fun nivelInkverse(pontos: Int): NivelInkverse {
    // Curva progressiva: cada nivel pede mais que o anterior.
    fun pontosParaNivel(n: Int): Int {
        val anterior = n - 1
        return 8 * anterior * anterior + 20 * anterior
    }
    var nivel = 1
    while (pontos >= pontosParaNivel(nivel + 1)) {
        nivel++
    }
    val baseNivel = pontosParaNivel(nivel)
    val proximoNivel = pontosParaNivel(nivel + 1)
    val titulo = when {
        nivel >= 50 -> "Lenda da Tinta"
        nivel >= 40 -> "Mestre do Universo"
        nivel >= 30 -> "Devorador de Capítulos"
        nivel >= 20 -> "Leitor Voraz"
        nivel >= 12 -> "Explorador de Mundos"
        nivel >= 5 -> "Aprendiz de Tinta"
        else -> "Primeiros Passos"
    }
    return NivelInkverse(
        nivel = nivel,
        titulo = titulo,
        progresso = (pontos - baseNivel).toFloat() /
            (proximoNivel - baseNivel),
        faltam = proximoNivel - pontos,
    )
}

// INKVERSE pacote 206: sequencia atual e melhor somando
// dias de leitura e dias assistindo, sem contar o mesmo
// dia duas vezes.
internal fun sequenciasInkverse(
    dias: Collection<Long>,
): Pair<Int, Int> {
    val ordenados = dias.distinct().sorted()
    val conjunto = ordenados.toHashSet()
    val fuso = java.util.TimeZone.getDefault()
    val agora = System.currentTimeMillis()
    val hoje = (agora + fuso.getOffset(agora)) / 86_400_000L
    var atual = 0
    var dia = if (hoje in conjunto) hoje else hoje - 1
    while (dia in conjunto) {
        atual++
        dia--
    }
    var melhor = 0
    var corrida = 0
    var anterior: Long? = null
    for (diaAtivo in ordenados) {
        corrida = if (anterior != null &&
            diaAtivo == anterior + 1
        ) {
            corrida + 1
        } else {
            1
        }
        if (corrida > melhor) melhor = corrida
        anterior = diaAtivo
    }
    return atual to melhor
}

@Composable
private fun LazyItemScope.PerfilInkverseSection(
    state: StatsScreenState.Success,
) {
    val capitulosLidos = state.chapters.readChapterCount
    val episodiosAssistidos = state.anime
        ?.episodiosAssistidos
        ?.coerceAtMost(Int.MAX_VALUE.toLong())
        ?.toInt() ?: 0
    val nivelAtual = nivelInkverse(
        capitulosLidos + episodiosAssistidos,
    )
    val nivel = nivelAtual.nivel
    val tituloNivel = nivelAtual.titulo
    val progressoNivel = nivelAtual.progresso
    val faltam = nivelAtual.faltam
    val diasAtivos = state.profile.readingDays +
        state.anime?.diasAssistidos.orEmpty()
    val sequenciaAtual = sequenciasInkverse(diasAtivos).first
    val conquistas = conquistasInkverse(state)
    val context = LocalContext.current
    // INKVERSE pacote 231 (Etapa 7): perfil local
    // editavel (nome e biografia) guardado so neste
    // aparelho, sem conta nem sincronizacao simulada.
    val prefsPerfil = context.getSharedPreferences(
        "inkverse",
        0,
    )
    var nomeLeitor by remember {
        mutableStateOf(prefsPerfil.getString("nome", "") ?: "")
    }
    var biografia by remember {
        mutableStateOf(prefsPerfil.getString("bio", "") ?: "")
    }
    var editandoPerfil by remember { mutableStateOf(false) }

    SectionCard {
        Row(verticalAlignment = Alignment.CenterVertically) {
            var avatarBitmap by remember { mutableStateOf(carregarAvatarInkverse(context)) }
            val seletorFoto = rememberLauncherForActivityResult(
                ActivityResultContracts.PickVisualMedia(),
            ) { uri ->
                if (uri != null) {
                    avatarBitmap = salvarAvatarInkverse(context, uri) ?: avatarBitmap
                }
            }
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                val modificadorAvatar = Modifier
                    .size(72.dp)
                    .clip(CircleShape)
                    .border(
                        width = 3.dp,
                        brush = Brush.horizontalGradient(listOf(InkRoxo, InkCiano)),
                        shape = CircleShape,
                    )
                    .clickable {
                        seletorFoto.launch(
                            PickVisualMediaRequest(
                                ActivityResultContracts.PickVisualMedia.ImageOnly,
                            ),
                        )
                    }
                val fotoAtual = avatarBitmap
                if (fotoAtual != null) {
                    Image(
                        bitmap = fotoAtual.asImageBitmap(),
                        contentDescription = "Foto do perfil",
                        contentScale = ContentScale.Crop,
                        modifier = modificadorAvatar,
                    )
                } else {
                    Image(
                        painter = painterResource(R.drawable.ink_icon),
                        contentDescription = "Foto do perfil",
                        modifier = modificadorAvatar,
                    )
                }
                Spacer(Modifier.height(4.dp))
                Text(
                    text = "Toque p/ trocar",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Spacer(Modifier.width(16.dp))
            Column {
                Text(
                    text = nomeLeitor.ifBlank { "Leitor" },
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold,
                )
                if (biografia.isNotBlank()) {
                    Text(
                        text = biografia,
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_editar_perfil,
                    ),
                    style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.primary,
                    modifier = Modifier
                        .clickable { editandoPerfil = true }
                        .padding(top = 4.dp),
                )
                if (editandoPerfil) {
                    var nomeEditado by remember {
                        mutableStateOf(nomeLeitor)
                    }
                    var bioEditada by remember {
                        mutableStateOf(biografia)
                    }
                    AlertDialog(
                        onDismissRequest = {
                            editandoPerfil = false
                        },
                        title = {
                            Text(
                                stringResource(
                                    MR.strings.ink_editar_perfil,
                                ),
                            )
                        },
                        text = {
                            Column {
                                OutlinedTextField(
                                    value = nomeEditado,
                                    onValueChange = {
                                        nomeEditado = it.take(40)
                                    },
                                    label = {
                                        Text(
                                            stringResource(
                                                MR.strings
                                                    .ink_perfil_nome,
                                            ),
                                        )
                                    },
                                    singleLine = true,
                                )
                                Spacer(Modifier.height(12.dp))
                                OutlinedTextField(
                                    value = bioEditada,
                                    onValueChange = {
                                        bioEditada = it.take(160)
                                    },
                                    label = {
                                        Text(
                                            stringResource(
                                                MR.strings
                                                    .ink_perfil_bio,
                                            ),
                                        )
                                    },
                                    minLines = 2,
                                )
                                Spacer(Modifier.height(8.dp))
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_perfil_local,
                                    ),
                                    style = MaterialTheme
                                        .typography.bodySmall,
                                    color = MaterialTheme
                                        .colorScheme
                                        .onSurfaceVariant,
                                )
                            }
                        },
                        confirmButton = {
                            TextButton(
                                onClick = {
                                    nomeLeitor =
                                        nomeEditado.trim()
                                    biografia = bioEditada.trim()
                                    prefsPerfil.edit()
                                        .putString(
                                            "nome",
                                            nomeLeitor,
                                        )
                                        .putString(
                                            "bio",
                                            biografia,
                                        )
                                        .apply()
                                    editandoPerfil = false
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.action_save,
                                    ),
                                )
                            }
                        },
                        dismissButton = {
                            TextButton(
                                onClick = {
                                    editandoPerfil = false
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.action_cancel,
                                    ),
                                )
                            }
                        },
                    )
                }
                Text(
                    text = "Nível $nivel · $tituloNivel",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.primary,
                )
                Text(
                    text = when (sequenciaAtual) {
                        0 -> stringResource(
                            MR.strings.ink_perfil_sequencia_zero,
                        )
                        1 -> stringResource(
                            MR.strings.ink_perfil_sequencia_um,
                        )
                        else -> stringResource(
                            MR.strings.ink_perfil_sequencia_dias,
                            sequenciaAtual,
                        )
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(16.dp))
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(10.dp)
                .clip(RoundedCornerShape(50))
                .background(MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Box(
                modifier = Modifier
                    .fillMaxWidth(progressoNivel.coerceIn(0.02f, 1f))
                    .height(10.dp)
                    .clip(RoundedCornerShape(50))
                    .background(Brush.horizontalGradient(listOf(InkRoxo, InkCiano))),
            )
        }
        Spacer(Modifier.height(6.dp))
        Text(
            text = stringResource(
                MR.strings.ink_perfil_nivel_detalhe,
                formatarNumeroInkverse(capitulosLidos),
                formatarNumeroInkverse(episodiosAssistidos),
                formatarNumeroInkverse(faltam),
                nivel + 1,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(16.dp))
        Text(
            text = "Últimos 28 dias",
            style = MaterialTheme.typography.titleSmall,
        )
        Spacer(Modifier.height(8.dp))
        CalendarioLeitura(diasAtivos)
        Spacer(Modifier.height(16.dp))
        Text(
            text = "Conquistas · ${conquistas.count { it.desbloqueada }} de ${conquistas.size}",
            style = MaterialTheme.typography.titleSmall,
        )
        Spacer(Modifier.height(8.dp))
        conquistas.forEach { conquista ->
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Box(
                    modifier = Modifier
                        .size(40.dp)
                        .clip(CircleShape)
                        .background(
                            if (conquista.desbloqueada) {
                                Brush.horizontalGradient(listOf(InkRoxo, InkCiano))
                            } else {
                                Brush.horizontalGradient(
                                    listOf(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                                )
                            },
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = if (conquista.desbloqueada) "✓" else "•",
                        color = if (conquista.desbloqueada) {
                            Color.White
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                        fontWeight = FontWeight.Bold,
                    )
                }
                Spacer(Modifier.width(12.dp))
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = conquista.titulo,
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.Bold,
                        color = if (conquista.desbloqueada) {
                            MaterialTheme.colorScheme.onSurface
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                    )
                    Text(
                        text = conquista.descricao,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                Text(
                    text = "${formatarNumeroInkverse(conquista.atual.coerceAtMost(conquista.meta))}/" +
                        formatarNumeroInkverse(conquista.meta),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(12.dp))
        // INKVERSE pacote 225: o texto e lido aqui, no
        // contexto composable (stringResource), e nao
        // dentro do clique do botao.
        val texto = textoCompartilharPerfil(
            nivel = nivel,
            tituloNivel = tituloNivel,
            capitulosLidos = capitulosLidos,
            episodiosAssistidos = episodiosAssistidos,
            obrasBiblioteca =
            state.overview.libraryMangaCount,
            animesBiblioteca = state.anime
                ?.biblioteca
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            sequenciaDias = sequenciaAtual,
        )
        Button(
            onClick = {
                compartilharProgressoInkverse(
                    context = context,
                    nome = nomeLeitor,
                    nivel = nivel,
                    tituloNivel = tituloNivel,
                    capitulosLidos = capitulosLidos,
                    episodiosAssistidos = episodiosAssistidos,
                    sequenciaDias = sequenciaAtual,
                    conquistasDesbloqueadas = conquistas.count { it.desbloqueada },
                    totalConquistas = conquistas.size,
                    progressoNivel = progressoNivel,
                    faltam = faltam,
                    texto = texto,
                )
            },
            colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    brush = Brush.horizontalGradient(listOf(InkRoxo, InkCiano)),
                    shape = RoundedCornerShape(50),
                ),
        ) {
            Text(text = "Compartilhar progresso", color = Color.White)
        }
        Spacer(Modifier.height(10.dp))
        val ultimoBackup = remember {
            context.appGraph.backupPreferences.lastAutoBackupTimestamp.get()
        }
        Text(
            text = if (ultimoBackup > 0L) {
                val formato = java.text.SimpleDateFormat(
                    "dd/MM/yyyy 'às' HH:mm",
                    Locale("pt", "BR"),
                )
                "Backup automatico: ultimo em " +
                    formato.format(java.util.Date(ultimoBackup))
            } else {
                "Backup automatico: o primeiro sera feito ao abrir o app"
            },
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
            modifier = Modifier.fillMaxWidth(),
        )
    }
}

// INKVERSE pacote 169 (item 55 do PDF): conquistas
// extraidas do perfil pra retrospectiva contar as mesmas,
// sem duplicar as metas.
internal fun conquistasInkverse(
    state: StatsScreenState.Success,
): List<ConquistaInkverse> {
    val capitulosLidos = state.chapters.readChapterCount
    // INKVERSE pacote 206: conquistas somam o anime.
    // Tempo assistido ja vem com teto de 6h por episodio
    // (pacotes 169/189), sequencia junta dias de leitura
    // e dias assistindo, e entram conquistas de
    // episodios, animes concluidos e colecao de animes.
    val anime = state.anime
    val episodiosAssistidos = anime
        ?.episodiosAssistidos
        ?.coerceAtMost(Int.MAX_VALUE.toLong())
        ?.toInt() ?: 0
    val horasTotais = (
        (
            state.overview.totalReadDuration +
                (anime?.tempoAssistidoMs ?: 0L)
            ) / 3_600_000L
        ).toInt()
    val melhorSequencia = sequenciasInkverse(
        state.profile.readingDays +
            anime?.diasAssistidos.orEmpty(),
    ).second
    return listOf(
        ConquistaInkverse("Primeiro capítulo", "Comece a sua jornada", capitulosLidos, 1),
        ConquistaInkverse("Maratonista", "Leia 100 capítulos", capitulosLidos, 100),
        ConquistaInkverse("Imparável", "Leia 500 capítulos", capitulosLidos, 500),
        ConquistaInkverse("Virada de Mil", "Leia 1.000 capítulos", capitulosLidos, 1_000),
        ConquistaInkverse("Tsunami de Tinta", "Leia 5.000 capítulos", capitulosLidos, 5_000),
        ConquistaInkverse("Dez Mil Mundos", "Leia 10.000 capítulos", capitulosLidos, 10_000),
        ConquistaInkverse("Lenda Viva", "Leia 15.000 capítulos", capitulosLidos, 15_000),
        ConquistaInkverse(
            "Primeira obra terminada",
            "Conclua uma obra da biblioteca",
            state.overview.completedMangaCount,
            1,
        ),
        ConquistaInkverse(
            "Finalizador",
            "Conclua 10 obras da biblioteca",
            state.overview.completedMangaCount,
            10,
        ),
        ConquistaInkverse(
            "Colecionador de Finais",
            "Conclua 25 obras da biblioteca",
            state.overview.completedMangaCount,
            25,
        ),
        ConquistaInkverse(
            "Colecionador",
            "Tenha 10 obras na biblioteca",
            state.overview.libraryMangaCount,
            10,
        ),
        ConquistaInkverse(
            "Bibliotecário",
            "Tenha 50 obras na biblioteca",
            state.overview.libraryMangaCount,
            50,
        ),
        ConquistaInkverse(
            "Semana perfeita",
            "Leia ou assista 7 dias seguidos",
            melhorSequencia,
            7,
        ),
        ConquistaInkverse(
            "Mês de Tinta",
            "Leia ou assista 30 dias seguidos",
            melhorSequencia,
            30,
        ),
        ConquistaInkverse(
            "Cem Dias de Tinta",
            "Leia ou assista 100 dias seguidos",
            melhorSequencia,
            100,
        ),
        ConquistaInkverse(
            "Tempo de tinta",
            "Some 10 horas lendo e assistindo",
            horasTotais,
            10,
        ),
        ConquistaInkverse(
            "Cem Horas de Tinta",
            "Some 100 horas lendo e assistindo",
            horasTotais,
            100,
        ),
        ConquistaInkverse(
            "Eternidade em Tinta",
            "Some 500 horas lendo e assistindo",
            horasTotais,
            500,
        ),
        ConquistaInkverse(
            "Primeiro episódio",
            "Assista o primeiro episódio",
            episodiosAssistidos,
            1,
        ),
        ConquistaInkverse(
            "Maratona de Anime",
            "Assista 100 episódios",
            episodiosAssistidos,
            100,
        ),
        ConquistaInkverse(
            "Mil Episódios",
            "Assista 1.000 episódios",
            episodiosAssistidos,
            1_000,
        ),
        ConquistaInkverse(
            "Cinco Mil Episódios",
            "Assista 5.000 episódios",
            episodiosAssistidos,
            5_000,
        ),
        ConquistaInkverse(
            "Anime concluído",
            "Conclua um anime da biblioteca",
            anime?.concluidos
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            1,
        ),
        ConquistaInkverse(
            "Finalizador de Animes",
            "Conclua 10 animes da biblioteca",
            anime?.concluidos
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            10,
        ),
        ConquistaInkverse(
            "Colecionador de Animes",
            "Tenha 100 animes na biblioteca",
            anime?.biblioteca
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            100,
        ),
        ConquistaInkverse(
            "Universo de Animes",
            "Tenha 1.000 animes na biblioteca",
            anime?.biblioteca
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            1_000,
        ),
        ConquistaInkverse(
            "Galáxia de Animes",
            "Tenha 10.000 animes na biblioteca",
            anime?.biblioteca
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            10_000,
        ),
    )
}

@Composable
private fun CalendarioLeitura(readingDays: List<Long>) {
    val timeZone = java.util.TimeZone.getDefault()
    val agora = System.currentTimeMillis()
    val hoje = (agora + timeZone.getOffset(agora)) / 86_400_000L
    val diasComLeitura = readingDays.toHashSet()
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        for (semana in 0 until 4) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                for (diaDaSemana in 0 until 7) {
                    val dia = hoje - 27 + semana * 7 + diaDaSemana
                    Box(
                        modifier = Modifier
                            .size(28.dp)
                            .clip(CircleShape)
                            .background(
                                if (dia in diasComLeitura) {
                                    Brush.horizontalGradient(listOf(InkRoxo, InkCiano))
                                } else {
                                    Brush.horizontalGradient(
                                        listOf(
                                            MaterialTheme.colorScheme.surfaceVariant,
                                            MaterialTheme.colorScheme.surfaceVariant,
                                        ),
                                    )
                                },
                            ),
                    )
                }
            }
        }
    }
}

private fun compartilharProgressoInkverse(
    context: Context,
    nome: String,
    nivel: Int,
    tituloNivel: String,
    capitulosLidos: Int,
    episodiosAssistidos: Int,
    sequenciaDias: Int,
    conquistasDesbloqueadas: Int,
    totalConquistas: Int,
    progressoNivel: Float,
    faltam: Int,
    texto: String,
) {
    try {
        val imagem = gerarImagemProgressoInkverse(
            context = context,
            nome = nome,
            nivel = nivel,
            tituloNivel = tituloNivel,
            capitulosLidos = capitulosLidos,
            episodiosAssistidos = episodiosAssistidos,
            sequenciaDias = sequenciaDias,
            conquistasDesbloqueadas = conquistasDesbloqueadas,
            totalConquistas = totalConquistas,
            progressoNivel = progressoNivel,
            faltam = faltam,
        )
        val pastaCompartilhado = File(context.cacheDir, "compartilhado")
        pastaCompartilhado.mkdirs()
        val arquivo = File(pastaCompartilhado, "inkverse-progresso.png")
        FileOutputStream(arquivo).use { saida ->
            imagem.compress(Bitmap.CompressFormat.PNG, 100, saida)
        }
        val uri = FileProvider.getUriForFile(
            context,
            context.packageName + ".provider",
            arquivo,
        )
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "image/png"
            putExtra(Intent.EXTRA_STREAM, uri)
            putExtra(Intent.EXTRA_TEXT, texto)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        val seletor = Intent.createChooser(intent, "Compartilhar progresso")
        seletor.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        context.startActivity(seletor)
    } catch (e: Exception) {
        // Se a imagem falhar por qualquer motivo, compartilha so o texto.
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, texto)
        }
        context.startActivity(Intent.createChooser(intent, "Compartilhar progresso"))
    }
}

private fun gerarImagemProgressoInkverse(
    context: Context,
    nome: String,
    nivel: Int,
    tituloNivel: String,
    capitulosLidos: Int,
    episodiosAssistidos: Int,
    sequenciaDias: Int,
    conquistasDesbloqueadas: Int,
    totalConquistas: Int,
    progressoNivel: Float,
    faltam: Int,
): Bitmap {
    val largura = 1080
    val altura = 1350
    val imagem = Bitmap.createBitmap(largura, altura, Bitmap.Config.ARGB_8888)
    val canvas = Canvas(imagem)
    val roxo = 0xFF7C3AED.toInt()
    val ciano = 0xFF06B6D4.toInt()
    val centroX = largura / 2f

    fun pincel(cor: Int, tamanho: Float, negrito: Boolean = false): Paint {
        return Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = cor
            textSize = tamanho
            textAlign = Paint.Align.CENTER
            if (negrito) typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        }
    }

    fun gradiente(x0: Float, x1: Float): LinearGradient {
        return LinearGradient(x0, 0f, x1, 0f, roxo, ciano, Shader.TileMode.CLAMP)
    }

    // Fundo escuro e cartao com borda em gradiente.
    canvas.drawColor(0xFF090B12.toInt())
    val cartao = RectF(48f, 48f, largura - 48f, altura - 48f)
    canvas.drawRoundRect(
        cartao,
        56f,
        56f,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF171B2B.toInt()
        },
    )
    canvas.drawRoundRect(
        cartao,
        56f,
        56f,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = 4f
            shader = gradiente(cartao.left, cartao.right)
        },
    )

    // Icone INKVERSE aprovado, redondo, com anel em gradiente.
    // Avatar com foto propria, se houver; senao a logo. (avatar no compartilhar progresso)
    val icone = carregarAvatarInkverse(context)
        ?: BitmapFactory.decodeResource(context.resources, R.drawable.ink_icon)
    val raioIcone = 140f
    val centroIconeY = 250f
    if (icone != null) {
        canvas.save()
        val circulo = Path().apply {
            addCircle(centroX, centroIconeY, raioIcone, Path.Direction.CW)
        }
        canvas.clipPath(circulo)
        canvas.drawBitmap(
            icone,
            null,
            RectF(
                centroX - raioIcone,
                centroIconeY - raioIcone,
                centroX + raioIcone,
                centroIconeY + raioIcone,
            ),
            Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG),
        )
        canvas.restore()
    }
    canvas.drawCircle(
        centroX,
        centroIconeY,
        raioIcone,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = 8f
            shader = gradiente(centroX - raioIcone, centroX + raioIcone)
        },
    )

    canvas.drawText(
        "SEU UNIVERSO",
        centroX,
        478f,
        pincel(ciano, 40f, negrito = true).apply { letterSpacing = 0.25f },
    )
    val nomeExibido = if (nome.length > 18) nome.take(17) + "…" else nome
    canvas.drawText(nomeExibido, centroX, 572f, pincel(0xFFFFFFFF.toInt(), 84f, negrito = true))
    canvas.drawText(
        "Nível $nivel · $tituloNivel",
        centroX,
        644f,
        pincel(0xFFB79CFF.toInt(), 48f, negrito = true),
    )

    // Quatro numeros: capitulos, episodios, sequencia e
    // conquistas (pacote 206: o anime entra na imagem).
    val numeros = listOf(
        formatarNumeroInkverse(capitulosLidos) to "capítulos lidos",
        formatarNumeroInkverse(episodiosAssistidos) to
            "episódios assistidos",
        sequenciaDias.toString() to if (sequenciaDias == 1) {
            "dia seguido"
        } else {
            "dias seguidos"
        },
        "$conquistasDesbloqueadas de $totalConquistas" to "conquistas",
    )
    numeros.forEachIndexed { indice, (valor, rotulo) ->
        val x = 192f + indice * 232f
        canvas.drawText(
            valor,
            x,
            786f,
            pincel(0xFFFFFFFF.toInt(), 54f, negrito = true),
        )
        canvas.drawText(
            rotulo,
            x,
            836f,
            pincel(0xFF9AA3B8.toInt(), 30f),
        )
    }

    // Barra de progresso ate o proximo nivel.
    val barraEsquerda = 120f
    val barraDireita = largura - 120f
    val barra = RectF(barraEsquerda, 920f, barraDireita, 948f)
    canvas.drawRoundRect(
        barra,
        14f,
        14f,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF262B3D.toInt()
        },
    )
    val preenchimento = RectF(
        barraEsquerda,
        920f,
        barraEsquerda + (barraDireita - barraEsquerda) * progressoNivel.coerceIn(0.02f, 1f),
        948f,
    )
    canvas.drawRoundRect(
        preenchimento,
        14f,
        14f,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = gradiente(barraEsquerda, barraDireita)
        },
    )
    canvas.drawText(
        "Faltam ${formatarNumeroInkverse(faltam)} capítulos " +
            "ou episódios para o nível ${nivel + 1}",
        centroX,
        1016f,
        pincel(0xFF9AA3B8.toInt(), 38f),
    )

    // Assinatura no rodape.
    canvas.drawText(
        "INKVERSE",
        centroX,
        1180f,
        pincel(0xFFFFFFFF.toInt(), 60f, negrito = true).apply {
            letterSpacing = 0.3f
            shader = gradiente(centroX - 220f, centroX + 220f)
        },
    )
    canvas.drawText(
        "meu universo de leitura e anime",
        centroX,
        1240f,
        pincel(0xFF9AA3B8.toInt(), 34f),
    )

    return imagem
}

private fun arquivoAvatarInkverse(context: Context): File {
    return File(context.filesDir, "avatar_inkverse.jpg")
}

private fun carregarAvatarInkverse(context: Context): Bitmap? {
    val arquivo = arquivoAvatarInkverse(context)
    if (!arquivo.exists()) return null
    return try {
        BitmapFactory.decodeFile(arquivo.absolutePath)
    } catch (e: Exception) {
        null
    }
}

private fun salvarAvatarInkverse(context: Context, uri: android.net.Uri): Bitmap? {
    return try {
        val original = lerFotoInkverse(context, uri) ?: return null
        val lado = minOf(original.width, original.height)
        val recorte = Bitmap.createBitmap(
            original,
            (original.width - lado) / 2,
            (original.height - lado) / 2,
            lado,
            lado,
        )
        val avatar = Bitmap.createScaledBitmap(recorte, 512, 512, true)
        FileOutputStream(arquivoAvatarInkverse(context)).use { saida ->
            avatar.compress(Bitmap.CompressFormat.JPEG, 90, saida)
        }
        avatar
    } catch (e: Exception) {
        null
    } catch (e: OutOfMemoryError) {
        null
    }
}

// Le a foto ja reduzida, para fotos grandes nao estourarem a memoria.
private fun lerFotoInkverse(context: Context, uri: android.net.Uri): Bitmap? {
    if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.P) {
        // ImageDecoder tambem respeita a rotacao da camera
        val fonte = android.graphics.ImageDecoder.createSource(context.contentResolver, uri)
        return android.graphics.ImageDecoder.decodeBitmap(fonte) { decoder, info, _ ->
            val menor = minOf(info.size.width, info.size.height)
            decoder.setTargetSampleSize(maxOf(1, menor / 512))
            decoder.allocator = android.graphics.ImageDecoder.ALLOCATOR_SOFTWARE
        }
    }
    val limites = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, limites) }
    val opcoes = BitmapFactory.Options().apply {
        inSampleSize = maxOf(1, minOf(limites.outWidth, limites.outHeight) / 512)
    }
    return context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opcoes) }
}
