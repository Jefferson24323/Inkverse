package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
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
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.viewmodel.compose.viewModel
import coil3.compose.AsyncImage
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.ui.history.HistoryTab
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import eu.kanade.tachiyomi.ui.updates.UpdatesTab
import kotlinx.coroutines.launch
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.UpcomingRoute
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.CalendarMonth
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.Notifications
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.roundedfilled.Favorite
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState
import java.text.SimpleDateFormat
import java.util.Calendar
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
    val context = LocalContext.current
    var midia by lembrarMidiaDivisao("historico", maximo = 2)
    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        DivisaoMangasAnimes(
            midia = midia,
            onMudar = { midia = it },
            mostrarTudo = true,
        )
        Box(modifier = Modifier.weight(1f)) {
            when (midia) {
                // INKVERSE pacote 322: o aviso da
                // tela vazia leva direto pras
                // Atualizacoes do outro lado, onde
                // o numero da barra esta.
                0 -> HistoricoEAtualizacoesMangas(
                    onVerAnimes = {
                        context.getSharedPreferences(
                            "inkverse_anime",
                            Context.MODE_PRIVATE,
                        ).edit()
                            .putInt("historico_aba_anime", 1)
                            .apply()
                        midia = 1
                    },
                )
                1 -> HistoricoEAtualizacoesAnimes(
                    onVerMangas = {
                        context.getSharedPreferences(
                            "inkverse_anime",
                            Context.MODE_PRIVATE,
                        ).edit()
                            .putInt("historico_aba_manga", 1)
                            .apply()
                        midia = 0
                    },
                )
                // INKVERSE pacote 170 (item 58 do PDF):
                // historico unico, manga e anime por data.
                else -> HistoricoUnificadoContent()
            }
        }
    }
}

// INKVERSE pacote 184: o lado de mangas ganha os mesmos
// chips com icone do lado de animes, no layout principal.
// Atualizacoes e a tela de atualizacoes de manga que ja
// existe e Calendario abre a tela de proximos lancamentos
// que ja existe; nenhum chip morto.
@Composable
fun HistoricoEAtualizacoesMangas(
    onVerAnimes: (() -> Unit)? = null,
) {
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    if (!principal) {
        HistoryTab()
        return
    }
    val navigator = LocalNavigator.current
    val context = LocalContext.current
    // INKVERSE pacote 322: aba guardada igual a
    // do anime, pro aviso do outro lado cair
    // direto nas Atualizacoes de manga.
    var aba by remember {
        mutableIntStateOf(
            context.getSharedPreferences(
                "inkverse_anime",
                Context.MODE_PRIVATE,
            ).getInt("historico_aba_manga", 0)
                .coerceIn(0, 1),
        )
    }
    LaunchedEffect(aba) {
        context.getSharedPreferences(
            "inkverse_anime",
            Context.MODE_PRIVATE,
        ).edit()
            .putInt("historico_aba_manga", aba)
            .apply()
    }
    // INKVERSE pacote 321: chip Atualizacoes do
    // manga com o mesmo selo de novos que o lado
    // de animes ja tinha, respeitando o
    // interruptor de mostrar a contagem.
    // Pacote 328: sem declarar o context de novo,
    // ele ja existe no comeco desta funcao.
    val mostrarSelo by context.appGraph.libraryPreferences
        .newShowUpdatesCount.collectAsState()
    val seloMangas by context.appGraph.libraryPreferences
        .newUpdatesCount.collectAsState()
    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp, vertical = 8.dp),
        ) {
            ChipHistoricoAnime(
                texto = stringResource(MR.strings.ink_historico),
                icone = MaterialSymbols.Rounded.Schedule,
                ativo = aba == 0,
                onClick = { aba = 0 },
            )
            ChipHistoricoAnime(
                texto = stringResource(MR.strings.ink_atualizacoes),
                icone = MaterialSymbols.Rounded.Notifications,
                ativo = aba == 1,
                selo = if (mostrarSelo) seloMangas else 0,
                onClick = { aba = 1 },
            )
            ChipHistoricoAnime(
                texto = stringResource(
                    MR.strings.ink_calendario_de_lancamentos,
                ),
                icone = MaterialSymbols.Rounded.CalendarMonth,
                ativo = false,
                onClick = { navigator.push(UpcomingRoute) },
            )
        }
        Box(modifier = Modifier.weight(1f)) {
            when (aba) {
                0 -> HistoryTab()
                else -> UpdatesTab(onVerAnimes = onVerAnimes)
            }
        }
    }
}

// INKVERSE pacote 310: busca do Historico de
// animes segurada pelo ViewModel da entrada
// (padrao do 266): abrir um anime e voltar
// mantem o texto escrito e o campo aberto.
private class HistoricoAnimesBuscaViewModel : ViewModel() {
    val buscaAberta = mutableStateOf(false)
    val busca = mutableStateOf("")
}

@Composable
fun HistoricoAnimesContent() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    var historico by remember { mutableStateOf<List<HistoricoAnimeSalvo>>(emptyList()) }
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }
    var retomandoId by remember { mutableStateOf<Long?>(null) }
    var erro by remember { mutableStateOf<String?>(null) }
    // INKVERSE pacote 183: busca e lixeira do topo no
    // layout principal, igual ao print.
    val buscaVm: HistoricoAnimesBuscaViewModel = viewModel()
    var buscaAberta by buscaVm.buscaAberta
    var busca by buscaVm.busca
    var confirmarLimpar by remember { mutableStateOf(false) }
    // INKVERSE pacote 203: confirmar remover do
    // historico, igual ao manga.
    var removerPendente by remember {
        mutableStateOf<HistoricoAnimeSalvo?>(null)
    }
    val principal = LocalAppLayout.current == AppLayout.INKVERSE

    LaunchedEffect(recarregar) {
        historico = runCatching { AnimeBanco.historico(context) }
            .getOrDefault(emptyList())
        carregou = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    fun retomar(
        item: HistoricoAnimeSalvo,
        proximo: Boolean = false,
    ) {
        if (retomandoId != null) return
        retomandoId = item.animeId
        erro = null
        escopo.launch {
            try {
                // INKVERSE pacote 203: oferecer o proximo
                // episodio quando este ja terminou, e
                // retomar pelo download quando ele ja
                // esta no aparelho, igual ao manga.
                var alvo = item
                if (proximo) {
                    val salvos = AnimeBanco.episodiosSalvos(
                        context,
                        item.animeId,
                    ).values
                    val seguinte = salvos
                        .filter {
                            it.numero > item.episodioNumero &&
                                !it.assistido
                        }
                        .minByOrNull { it.numero }
                    if (seguinte == null) {
                        erro = "Não há próximo episódio " +
                            "salvo deste anime. Abra o anime " +
                            "pra atualizar a lista."
                        retomandoId = null
                        return@launch
                    }
                    alvo = item.copy(
                        episodioId = seguinte.id,
                        episodioUrl = seguinte.url,
                        episodioNome = seguinte.nome,
                        episodioNumero = seguinte.numero,
                        posicaoMs = seguinte.posicaoMs,
                        duracaoMs = seguinte.duracaoMs,
                    )
                }
                val baixado = AnimeDownloads.itemDe(
                    context,
                    alvo.fonteId,
                    alvo.animeUrl,
                    alvo.episodioUrl,
                )
                if (
                    baixado != null &&
                    baixado.estado ==
                    EstadoDownloadAnime.CONCLUIDO
                ) {
                    val intent = intentOfflineAnime(
                        context = context,
                        item = baixado,
                        animeTitulo = alvo.animeTitulo,
                        episodioNome = alvo.episodioNome,
                        animeId = alvo.animeId,
                        episodioId = alvo.episodioId,
                        posicaoMs = alvo.posicaoMs,
                    )
                    if (intent != null) {
                        context.startActivity(intent)
                        retomandoId = null
                        return@launch
                    }
                }
                val item = alvo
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
                    // automatica pela internet ao
                    // retomar do historico; a preferida
                    // da fonte manda por cima.
                    qualidadePreferida =
                    qualidadeEfetivaPelaInternet(
                        context = context,
                        qualidadeManual =
                        qualidadePreferidaDaFonte(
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
                    putExtra(
                        PlayerActivity.EXTRA_AUDIOS,
                        audiosDoVideoJson(video),
                    )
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
                    // Auditoria 6: proximo episodio no player.
                    // A chave do id da fonte e a mesma do
                    // EXTRA_FONTE_ID.
                    putExtra("inkverse_player_fonte_id", item.fonteId)
                    putExtra(PlayerActivity.EXTRA_ANIME_URL, item.animeUrl)
                    putExtra(
                        PlayerActivity.EXTRA_ANIME_TITULO,
                        item.animeTitulo,
                    )
                    putExtra(PlayerActivity.EXTRA_SERVIDOR, escolhido.servidor)
                    putExtra(
                        PlayerActivity.EXTRA_QUALIDADE,
                        qualidadeDoVideo(video) ?: -1,
                    )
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
                text = stringResource(MR.strings.ink_nada_por_aqui_ainda_quando),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        return
    }

    val historicoVisivel = if (busca.isNotBlank()) {
        historico.filter {
            it.animeTitulo.contains(busca, ignoreCase = true) ||
                it.episodioNome.contains(busca, ignoreCase = true)
        }
    } else {
        historico
    }

    if (confirmarLimpar) {
        AlertDialog(
            onDismissRequest = { confirmarLimpar = false },
            title = {
                Text(stringResource(MR.strings.pref_clear_history))
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.clear_history_confirmation,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        confirmarLimpar = false
                        escopo.launch {
                            runCatching {
                                AnimeBanco.limparHistorico(context)
                            }
                            recarregar++
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_limpar))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { confirmarLimpar = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    removerPendente?.let { item ->
        AlertDialog(
            onDismissRequest = { removerPendente = null },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_remover_do_historico,
                    ),
                )
            },
            text = {
                Text(
                    stringResource(
                        MR.strings
                            .ink_remover_do_historico_confirmar,
                        item.animeTitulo,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        removerPendente = null
                        escopo.launch {
                            runCatching {
                                AnimeBanco.removerHistorico(
                                    context,
                                    item.animeId,
                                )
                            }
                            recarregar++
                        }
                    },
                ) {
                    Text(
                        stringResource(MR.strings.ink_remover),
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { removerPendente = null },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    LazyColumn(
        contentPadding = PaddingValues(12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
        modifier = Modifier.fillMaxSize(),
    ) {
        item(key = "titulo") {
            // INKVERSE pacote 203: historico completo
            // (busca e limpar) em todos os layouts.
            run {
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
                        modifier = Modifier.weight(1f),
                    )
                    IconButton(
                        onClick = {
                            buscaAberta = !buscaAberta
                            if (!buscaAberta) busca = ""
                        },
                    ) {
                        Icon(
                            imageVector =
                            MaterialSymbols.Rounded.Search,
                            contentDescription = stringResource(
                                MR.strings.ink_buscar,
                            ),
                        )
                    }
                    IconButton(
                        onClick = { confirmarLimpar = true },
                    ) {
                        Icon(
                            imageVector =
                            MaterialSymbols.Rounded.Delete,
                            contentDescription = stringResource(
                                MR.strings.pref_clear_history,
                            ),
                        )
                    }
                }
            }
        }
        if (buscaAberta) {
            item(key = "busca") {
                OutlinedTextField(
                    value = busca,
                    onValueChange = { busca = it },
                    singleLine = true,
                    placeholder = {
                        Text(
                            stringResource(MR.strings.ink_buscar),
                        )
                    },
                    modifier = Modifier.fillMaxWidth(),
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
        run {
            // INKVERSE pacote 183: linha do tempo por dia,
            // igual ao print do layout principal. Pacote
            // 203: agrupado em todos os layouts.
            val grupos = historicoVisivel.groupBy {
                chaveDiaHistorico(it.assistidoEm)
            }
            grupos.forEach { (chave, itensDoDia) ->
                item(key = "dia-" + chave) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Box(
                            modifier = Modifier
                                .padding(start = 11.dp)
                                .size(9.dp)
                                .clip(CircleShape)
                                .background(
                                    MaterialTheme.colorScheme
                                        .primary,
                                ),
                        )
                        Spacer(Modifier.width(12.dp))
                        Text(
                            text = rotuloDiaHistorico(
                                itensDoDia.first().assistidoEm,
                            ),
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
                itemsIndexed(
                    itensDoDia,
                    key = { _, item -> item.animeId },
                ) { indice, item ->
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
                            ItemHistoricoAnime(
                                item = item,
                                principal = principal,
                                retomando =
                                retomandoId == item.animeId,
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
                                    navigator.push(
                                        AnimeDetailsRoute(
                                            item.fonteId,
                                            item.animeUrl,
                                        ),
                                    )
                                },
                                onRemover = {
                                    removerPendente = item
                                },
                                onFavoritar = {
                                    escopo.launch {
                                        runCatching {
                                            AnimeBanco
                                                .alternarBiblioteca(
                                                    context,
                                                    item.fonteId,
                                                    SAnime.create()
                                                        .apply {
                                                            url =
                                                                item
                                                                    .animeUrl
                                                            title =
                                                                item
                                                                    .animeTitulo
                                                            thumbnail_url =
                                                                item.capa
                                                        },
                                                )
                                        }
                                        recarregar++
                                    }
                                },
                                onProximo = {
                                    retomar(item, proximo = true)
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}

// INKVERSE pacote 183: agrupamento do historico por dia.
internal fun chaveDiaHistorico(millis: Long): String =
    SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date(millis))

@Composable
internal fun rotuloDiaHistorico(millis: Long): String {
    // INKVERSE pacote 185 (v53): grupos relativos do
    // conceito (Hoje, Ontem, N dias atras, Mais antigo).
    val dias = diasAtrasHistorico(millis)
    return when {
        dias <= 0 -> stringResource(MR.strings.ink_hoje)
        dias == 1 -> stringResource(MR.strings.ink_ontem)
        dias <= 30 -> dias.toString() + " " +
            stringResource(MR.strings.ink_dias_atras)
        else -> stringResource(MR.strings.ink_mais_antigo)
    }
}

internal fun diasAtrasHistorico(millis: Long): Int {
    val data = Calendar.getInstance().apply {
        timeInMillis = millis
        set(Calendar.HOUR_OF_DAY, 0)
        set(Calendar.MINUTE, 0)
        set(Calendar.SECOND, 0)
        set(Calendar.MILLISECOND, 0)
    }
    val hoje = Calendar.getInstance().apply {
        set(Calendar.HOUR_OF_DAY, 0)
        set(Calendar.MINUTE, 0)
        set(Calendar.SECOND, 0)
        set(Calendar.MILLISECOND, 0)
    }
    val diff = hoje.timeInMillis - data.timeInMillis
    return (diff / (24L * 60 * 60 * 1000)).toInt()
}

@Composable
private fun ItemHistoricoAnime(
    item: HistoricoAnimeSalvo,
    principal: Boolean,
    retomando: Boolean,
    onRetomar: () -> Unit,
    onAbrirAnime: () -> Unit,
    onRemover: () -> Unit,
    onFavoritar: () -> Unit = {},
    onProximo: () -> Unit = {},
) {
    val terminou = item.duracaoMs > 0 &&
        item.posicaoMs >= item.duracaoMs * 9 / 10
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
                    .size(
                        width = if (principal) 96.dp else 56.dp,
                        height = if (principal) 64.dp else 80.dp,
                    )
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
                if (principal && item.duracaoMs > 0 &&
                    item.posicaoMs > 0
                ) {
                    // Percentual real posicao/duracao, com
                    // teto em 100 (backup importado pode
                    // trazer posicao maior que a duracao).
                    val percentual = (
                        item.posicaoMs * 100 / item.duracaoMs
                        ).coerceIn(0, 100)
                    Box(
                        modifier = Modifier
                            .align(Alignment.BottomStart)
                            .padding(6.dp)
                            .clip(RoundedCornerShape(50))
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
                            text = percentual.toString() + "%",
                            color = Color.White,
                            style = MaterialTheme
                                .typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                        )
                    }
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
                    text = item.episodioNome.ifBlank { stringResource(MR.strings.ink_episodio) },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    text = if (item.posicaoMs > 0) {
                        // Posicao exibida nunca passa da
                        // duracao (backup importado traz
                        // posicao absurda; percentual e barra
                        // ja tinham teto).
                        "Continuar de " + formatarTempo(
                            if (item.duracaoMs > 0) {
                                item.posicaoMs.coerceAtMost(
                                    item.duracaoMs,
                                )
                            } else {
                                item.posicaoMs
                            },
                        ) +
                            " • " + if (principal) {
                                formatarHora(item.assistidoEm)
                            } else {
                                formatarQuando(item.assistidoEm)
                            }
                    } else {
                        "Assistido • " + if (principal) {
                            formatarHora(item.assistidoEm)
                        } else {
                            formatarQuando(item.assistidoEm)
                        }
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (item.duracaoMs > 0 && item.posicaoMs > 0) {
                    Spacer(Modifier.height(6.dp))
                    if (principal) {
                        // INKVERSE pacote 183: progresso em
                        // gradiente roxo/ciano, igual ao print.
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
                                        (
                                            item.posicaoMs.toFloat() /
                                                item.duracaoMs.toFloat()
                                            ).coerceIn(0f, 1f),
                                    )
                                    .height(4.dp)
                                    .background(
                                        Brush.horizontalGradient(
                                            listOf(
                                                Color(0xFF7C3AED),
                                                Color(0xFF06B6D4),
                                            ),
                                        ),
                                    ),
                            )
                        }
                    } else {
                        LinearProgressIndicator(
                            progress = {
                                (
                                    item.posicaoMs.toFloat() /
                                        item.duracaoMs.toFloat()
                                    ).coerceIn(0f, 1f)
                            },
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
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
                        imageVector =
                        MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = stringResource(
                            MR.strings.ink_continuar_assistindo,
                        ),
                        tint = if (principal) {
                            Color.White
                        } else {
                            MaterialTheme.colorScheme
                                .onPrimaryContainer
                        },
                    )
                }
            }
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                // INKVERSE pacote 203: coracao de
                // favoritar pelo historico, igual ao
                // manga.
                IconButton(onClick = onFavoritar) {
                    Icon(
                        imageVector = if (item.naBiblioteca) {
                            MaterialSymbols.RoundedFilled.Favorite
                        } else {
                            MaterialSymbols.Rounded.Favorite
                        },
                        contentDescription = stringResource(
                            if (item.naBiblioteca) {
                                MR.strings.ink_na_biblioteca
                            } else {
                                MR.strings
                                    .ink_adicionar_a_biblioteca
                            },
                        ),
                        tint = if (item.naBiblioteca) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            MaterialTheme.colorScheme
                                .onSurfaceVariant
                        },
                    )
                }
                IconButton(onClick = onRemover) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Delete,
                        contentDescription = stringResource(MR.strings.ink_remover_do_historico),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                if (terminou) {
                    TextButton(onClick = onProximo) {
                        Text(
                            stringResource(
                                MR.strings.ink_proximo_episodio,
                            ),
                        )
                    }
                }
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

// INKVERSE pacote 183: na linha do tempo o dia ja esta
// no cabecalho; o item mostra so a hora, igual ao print.
private fun formatarHora(millis: Long): String =
    SimpleDateFormat("HH:mm", Locale("pt", "BR")).format(Date(millis))
