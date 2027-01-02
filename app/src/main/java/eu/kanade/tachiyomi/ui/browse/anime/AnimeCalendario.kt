package eu.kanade.tachiyomi.ui.browse.anime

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
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

// INKVERSE pacote 78 (item 26 do PDF de sugestoes):
// calendario de lancamentos dos animes em andamento da
// biblioteca, mais os marcados como assistindo. Tudo sai
// da data do ultimo episodio que a fonte informou e ja
// esta no banco: proximos dias (data futura da fonte),
// lancados recentemente, agrupado por dia da semana pelo
// ultimo episodio conhecido e, separados, os sem data
// conhecida. Nenhuma data e inventada e nada roda em
// segundo plano; tocar abre os detalhes.
@Composable
fun CalendarioLancamentosContent() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var lancamentos by remember {
        mutableStateOf<List<LancamentoAnimeSalvo>>(emptyList())
    }
    var semData by remember {
        mutableStateOf<List<LancamentoAnimeSalvo>>(emptyList())
    }
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        lancamentos = runCatching {
            AnimeBanco.calendarioLancamentos(context)
        }.getOrDefault(emptyList())
        semData = runCatching {
            AnimeBanco.calendarioSemData(context)
        }.getOrDefault(emptyList())
        carregou = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    val hoje = remember { inicioDoDiaCalendario(System.currentTimeMillis()) }
    val diaMs = 24L * 60 * 60 * 1000
    val proximos = lancamentos.filter { it.ultimoEpisodioEm >= hoje + diaMs }
    val recentes = lancamentos.filter {
        it.ultimoEpisodioEm >= hoje - 6 * diaMs &&
            it.ultimoEpisodioEm < hoje + diaMs
    }
    val porDiaSemana = (0..6).map { deslocamento ->
        val diaSemana = ((diaDaSemanaCalendario(hoje) - 1 + deslocamento) % 7) + 1
        val itens = lancamentos.filter {
            it.ultimoEpisodioEm < hoje + diaMs &&
                diaDaSemanaCalendario(it.ultimoEpisodioEm) == diaSemana
        }
        Triple(diaSemana, hoje + deslocamento * diaMs, itens)
    }.filter { it.third.isNotEmpty() }

    val abrirDetalhes: (LancamentoAnimeSalvo) -> Unit = { item ->
        AnimeFontes.lembrarAnime(
            item.fonteId,
            SAnime.create().apply {
                url = item.animeUrl
                title = item.animeTitulo
                thumbnail_url = item.capa
            },
        )
        navigator.push(AnimeDetailsRoute(item.fonteId, item.animeUrl))
    }

    Column(modifier = Modifier.fillMaxSize()) {
        Text(
            text = stringResource(MR.strings.ink_calendario_de_lancamentos),
            style = MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.padding(start = 16.dp, top = 8.dp),
        )
        Text(
            text = stringResource(MR.strings.ink_calendario_explicacao),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
        )
        if (carregou && lancamentos.isEmpty() && semData.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_nenhum_lancamento_por_aqui,
                    ),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else {
            LazyColumn(
                contentPadding = PaddingValues(12.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.fillMaxSize(),
            ) {
                if (proximos.isNotEmpty()) {
                    item(key = "titulo-proximos") {
                        TituloSecaoCalendario(
                            stringResource(MR.strings.ink_proximos_dias),
                        )
                    }
                    proximos
                        .groupBy { inicioDoDiaCalendario(it.ultimoEpisodioEm) }
                        .toSortedMap()
                        .forEach { (dia, itens) ->
                            item(key = "proximos-dia-$dia") {
                                RotuloDiaCalendario(rotuloDiaCalendario(dia))
                            }
                            items(itens, key = { "proximos-${it.animeId}" }) {
                                LinhaLancamentoAnime(
                                    item = it,
                                    mostrarData = true,
                                    onAbrir = { abrirDetalhes(it) },
                                )
                            }
                        }
                }
                if (recentes.isNotEmpty()) {
                    item(key = "titulo-recentes") {
                        TituloSecaoCalendario(
                            stringResource(
                                MR.strings.ink_lancados_recentemente,
                            ),
                        )
                    }
                    recentes
                        .groupBy { inicioDoDiaCalendario(it.ultimoEpisodioEm) }
                        .toSortedMap(reverseOrder())
                        .forEach { (dia, itens) ->
                            item(key = "recentes-dia-$dia") {
                                RotuloDiaCalendario(
                                    when (dia) {
                                        hoje -> stringResource(
                                            MR.strings.ink_hoje,
                                        )
                                        hoje - diaMs -> stringResource(
                                            MR.strings.ink_ontem,
                                        )
                                        else -> rotuloDiaCalendario(dia)
                                    },
                                )
                            }
                            items(itens, key = { "recentes-${it.animeId}" }) {
                                LinhaLancamentoAnime(
                                    item = it,
                                    mostrarData = true,
                                    onAbrir = { abrirDetalhes(it) },
                                )
                            }
                        }
                }
                if (porDiaSemana.isNotEmpty()) {
                    item(key = "titulo-semana") {
                        TituloSecaoCalendario(
                            stringResource(MR.strings.ink_por_dia_da_semana),
                        )
                    }
                    porDiaSemana.forEach { (diaSemana, diaExemplo, itens) ->
                        item(key = "semana-dia-$diaSemana") {
                            RotuloDiaCalendario(
                                nomeDiaSemanaCalendario(diaExemplo),
                            )
                        }
                        items(
                            itens,
                            key = { "semana-$diaSemana-${it.animeId}" },
                        ) {
                            LinhaLancamentoAnime(
                                item = it,
                                mostrarData = true,
                                onAbrir = { abrirDetalhes(it) },
                            )
                        }
                    }
                }
                if (semData.isNotEmpty()) {
                    item(key = "titulo-sem-data") {
                        Column {
                            TituloSecaoCalendario(
                                stringResource(
                                    MR.strings.ink_sem_data_conhecida,
                                ),
                            )
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_sem_data_conhecida_explicacao,
                                ),
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme
                                    .colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                    items(semData, key = { "sem-data-${it.animeId}" }) {
                        LinhaLancamentoAnime(
                            item = it,
                            mostrarData = false,
                            onAbrir = { abrirDetalhes(it) },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun TituloSecaoCalendario(texto: String) {
    Text(
        text = texto,
        style = MaterialTheme.typography.titleMedium,
        fontWeight = FontWeight.Bold,
        modifier = Modifier.padding(top = 8.dp),
    )
}

@Composable
private fun RotuloDiaCalendario(texto: String) {
    Text(
        text = texto,
        style = MaterialTheme.typography.labelLarge,
        color = MaterialTheme.colorScheme.primary,
    )
}

@Composable
private fun LinhaLancamentoAnime(
    item: LancamentoAnimeSalvo,
    mostrarData: Boolean,
    onAbrir: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
            .clickable(onClick = onAbrir)
            .padding(10.dp),
    ) {
        Box(
            modifier = Modifier
                .size(width = 52.dp, height = 76.dp)
                .clip(RoundedCornerShape(LocalAppLayout.current.cantoCapa))
                .background(MaterialTheme.colorScheme.surfaceVariant),
            contentAlignment = Alignment.Center,
        ) {
            if (!item.capa.isNullOrBlank()) {
                AsyncImage(
                    // INKVERSE pacote 353: capa com a fonte
                    // junto, nao a URL crua (340).
                    model = CapaFonteAnime(
                        fonteId = item.fonteId,
                        url = item.capa.orEmpty(),
                        naBiblioteca = true,
                    ),
                    contentDescription = item.animeTitulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = item.animeTitulo.take(1).uppercase(),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = TraducaoAutomatica.textoTraduzido(item.animeTitulo),
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            if (mostrarData) {
                val episodio = item.ultimoEpisodioNome
                    ?.takeIf { it.isNotBlank() }
                    ?: stringResource(MR.strings.ink_ultimo_episodio)
                Text(
                    text = episodio + " • " +
                        formatarDataCalendario(item.ultimoEpisodioEm),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.primary,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
        if (item.naoVistos > 0) {
            Box(
                modifier = Modifier
                    .clip(RoundedCornerShape(50))
                    .background(MaterialTheme.colorScheme.primary)
                    .padding(horizontal = 8.dp, vertical = 2.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = item.naoVistos.toString(),
                    style = MaterialTheme.typography.labelSmall,
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }
}

private fun inicioDoDiaCalendario(millis: Long): Long {
    val calendario = Calendar.getInstance()
    calendario.timeInMillis = millis
    calendario.set(Calendar.HOUR_OF_DAY, 0)
    calendario.set(Calendar.MINUTE, 0)
    calendario.set(Calendar.SECOND, 0)
    calendario.set(Calendar.MILLISECOND, 0)
    return calendario.timeInMillis
}

private fun diaDaSemanaCalendario(millis: Long): Int {
    val calendario = Calendar.getInstance()
    calendario.timeInMillis = millis
    return calendario.get(Calendar.DAY_OF_WEEK)
}

private fun nomeDiaSemanaCalendario(millis: Long): String {
    return SimpleDateFormat("EEEE", Locale.getDefault())
        .format(Date(millis))
        .replaceFirstChar { it.uppercase() }
}

private fun rotuloDiaCalendario(millis: Long): String {
    return SimpleDateFormat("EEEE, dd/MM", Locale.getDefault())
        .format(Date(millis))
        .replaceFirstChar { it.uppercase() }
}

private fun formatarDataCalendario(millis: Long): String {
    return SimpleDateFormat("dd/MM/yyyy", Locale.getDefault())
        .format(Date(millis))
}
