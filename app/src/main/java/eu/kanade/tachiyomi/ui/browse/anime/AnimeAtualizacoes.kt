package eu.kanade.tachiyomi.ui.browse.anime

import android.Manifest
import android.content.Context
import android.content.Intent
import android.graphics.BitmapFactory
import android.os.Build
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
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
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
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
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.PermissionChecker
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.viewmodel.compose.viewModel
import coil3.compose.AsyncImage
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.presentation.manga.components.ChapterDownloadAction
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.presentation.util.relativeTimeSpanString
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.data.download.model.Download
import eu.kanade.tachiyomi.data.library.MedicoesDesempenho
import eu.kanade.tachiyomi.data.notification.NotificationReceiver
import eu.kanade.tachiyomi.data.notification.Notifications
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import eu.kanade.tachiyomi.ui.updates.UpdatesItem
import eu.kanade.tachiyomi.ui.updates.UpdatesViewModel
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.cancelNotification
import eu.kanade.tachiyomi.util.system.notificationBuilder
import eu.kanade.tachiyomi.util.system.notify
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.CalendarMonth
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowLeft
import mihon.icons.materialsymbols.rounded.Notifications
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.roundedfilled.Circle
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.domain.updates.model.UpdatesWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.ListGroupHeader
import tachiyomi.presentation.core.components.material.PullRefresh
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.EmptyScreen
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Collections
import java.util.Date
import java.util.Locale
import java.util.concurrent.atomic.AtomicInteger
import kotlin.time.Instant
import mihon.icons.materialsymbols.R as MaterialSymbolsR

// INKVERSE auditoria 26: atualizar a biblioteca de animes e a
// tela Atualizações, no padrão do manga/Aniyomi. Pacote 191:
// a atualização manual nao tem limite de quantidade, igual ao
// manga (pedido do Jefferson, biblioteca com 94197 animes);
// progresso verificados/total visivel e botao de cancelar. So
// a atualizacao automatica agendada mantem o limite dela.

data class EstadoAtualizacaoAnimes(
    val rodando: Boolean = false,
    val feitos: Int = 0,
    val total: Int = 0,
    val novos: Int = 0,
    val puladosSemFonte: Int = 0,
    val erros: List<String> = emptyList(),
    val mensagemFinal: String? = null,
)

// INKVERSE pacote 196 (paridade manga x anime): selo de
// novidades das Atualizacoes de anime, igual ao contador
// do manga (newUpdatesCount). Sobe quando a atualizacao
// acha episodio novo visivel e zera ao abrir a tela.
// Guardado no aparelho; modo anonimo nao soma e anime de
// categoria protegida nao entra na contagem.
object SeloAtualizacoesAnime {

    private const val CHAVE = "atualizacoes_anime_nao_vistas"

    private val fluxo = MutableStateFlow(0)
    val contagem: StateFlow<Int> = fluxo

    // INKVERSE pacote 321: a atualizacao acha
    // episodio novo em paralelo; a trava evita
    // duas somas ao mesmo tempo perderem conta.
    private val trava = Any()

    fun carregar(context: Context) {
        fluxo.value = context
            .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
            .getInt(CHAVE, 0)
            .coerceAtLeast(0)
    }

    fun somar(context: Context, novos: Int) {
        if (novos <= 0) return
        synchronized(trava) {
            carregar(context)
            gravar(context, fluxo.value + novos)
        }
    }

    fun limpar(context: Context) {
        synchronized(trava) {
            gravar(context, 0)
        }
    }

    private fun gravar(context: Context, valor: Int) {
        fluxo.value = valor.coerceAtLeast(0)
        context
            .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
            .edit()
            .putInt(CHAVE, fluxo.value)
            .apply()
    }
}

// INKVERSE pacote 196: baixar um episodio das
// Atualizacoes direto, resolvendo o servidor do mesmo
// jeito do retomar (qualidade efetiva pela internet) e
// enfileirando na fila existente, que respeita Wi-Fi,
// madrugada, espaco e carregador. Devolve null se entrou
// na fila, senao o erro em portugues.
suspend fun baixarAtualizacaoAnime(
    context: Context,
    item: AtualizacaoAnimeSalva,
): String? {
    return try {
        AnimeFontes.carregar(context)
        val carregada = AnimeFontes.fonte(item.fonteId)
            ?: return "A fonte deste anime não está mais " +
                "carregada. Confira em Navegar, Animes, Fontes."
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
            qualidadePreferida = qualidadeEfetivaPelaInternet(
                context = context,
                qualidadeManual = qualidadePreferidaDaFonte(
                    context,
                    carregada.pacote,
                ),
            ),
            evitarLocal = true,
        ) ?: return "Nenhum servidor devolveu vídeo pra " +
            "este episódio. Abra o anime e escolha o " +
            "servidor manualmente."
        AnimeDownloads.enfileirar(
            context = context,
            fonteId = item.fonteId,
            animeUrl = item.animeUrl,
            animeTitulo = item.animeTitulo,
            capa = item.capa,
            episodioUrl = item.episodioUrl,
            episodioNome = item.episodioNome,
            episodioNumero = item.episodioNumero,
            animeId = item.animeId,
            episodioId = item.episodioId,
            escolhivel = escolhido,
        )
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        e.message ?: "Não deu pra baixar este episódio."
    }
}

// INKVERSE pacote 196: acoes da notificacao de episodios
// novos, por ids de episodio. Marcar assistidos tira da
// lista de atualizacoes; baixar resolve um por um e quem
// nao der fica na lista, sem apagar nada.
suspend fun marcarAtualizacoesAnimeAssistidas(
    context: Context,
    episodioIds: LongArray,
) {
    val ids = episodioIds.toSet()
    if (ids.isEmpty()) return
    val itens = runCatching { AnimeBanco.atualizações(context) }
        .getOrDefault(emptyList())
        .filter { it.episodioId in ids }
    itens.groupBy { it.animeId }.forEach { (animeId, grupo) ->
        runCatching {
            AnimeBanco.marcarEpisodiosAssistidos(
                context,
                animeId,
                grupo.map { it.episodioId },
                true,
            )
        }
        grupo.forEach { item ->
            runCatching {
                AnimeBanco.removerAtualizacao(context, item.episodioId)
            }
        }
    }
    SeloAtualizacoesAnime.limpar(context)
}

suspend fun baixarAtualizacoesAnime(
    context: Context,
    episodioIds: LongArray,
) {
    val ids = episodioIds.toSet()
    if (ids.isEmpty()) return
    val itens = runCatching { AnimeBanco.atualizações(context) }
        .getOrDefault(emptyList())
        .filter { it.episodioId in ids }
    itens.forEach { item ->
        runCatching { baixarAtualizacaoAnime(context, item) }
    }
}

object AnimeAtualizador {

    // INKVERSE pacote 311: notificacao de
    // progresso da atualizacao de animes, o
    // mesmo id da rodada automatica.
    const val ID_NOTIFICACAO_PROGRESSO_ANIME = -805

    private val fluxoEstado = MutableStateFlow(EstadoAtualizacaoAnimes())
    val estado: StateFlow<EstadoAtualizacaoAnimes> = fluxoEstado

    private val escopo = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private var tarefa: Job? = null

    // limite null = sem limite (manual); a automatica
    // agendada passa o limite configurado dela.
    fun iniciar(
        context: Context,
        somenteAssistindo: Boolean,
        limite: Int? = null,
        automatica: Boolean = false,
    ) {
        if (fluxoEstado.value.rodando) return
        val contextoApp = context.applicationContext
        tarefa = escopo.launch {
            val inicioMedicao366 =
                android.os.SystemClock.elapsedRealtime()
            try {
                executar(
                    contextoApp,
                    somenteAssistindo,
                    limite,
                    automatica,
                )
            } finally {
                MedicoesDesempenho.registrar(
                    contextoApp,
                    MedicoesDesempenho.ATUALIZACAO_ANIME,
                    android.os.SystemClock
                        .elapsedRealtime() -
                        inicioMedicao366,
                )
            }
        }
    }

    fun cancelar() {
        tarefa?.cancel()
    }

    fun limparMensagem() {
        if (!fluxoEstado.value.rodando) {
            fluxoEstado.value = EstadoAtualizacaoAnimes()
        }
    }

    private suspend fun executar(
        context: Context,
        somenteAssistindo: Boolean,
        limite: Int?,
        automatica: Boolean = false,
    ) {
        fluxoEstado.value = EstadoAtualizacaoAnimes(rodando = true)
        val feitos = AtomicInteger(0)
        val novos = AtomicInteger(0)
        // INKVERSE pacote 196: so o visivel soma no selo e
        // vai pra notificacao; categoria protegida nao
        // vaza titulo nem contagem.
        val novosVisiveis = AtomicInteger(0)
        // INKVERSE pacote 205: obras visiveis pra
        // notificacao por obra, igual a do manga.
        val obrasVisiveis = Collections.synchronizedList(
            mutableListOf<ObraNovaAnime>(),
        )
        val idsVisiveis =
            Collections.synchronizedList(mutableListOf<Long>())
        val bloqueadas = runCatching { categoriasBloqueadas(context) }
            .getOrDefault(emptySet())
        // INKVERSE pacote 323: quem esta em
        // categoria protegida carrega uma vez
        // no comeco, sem consulta no banco por
        // titulo. Leitura falhando, tudo conta
        // como protegido e nada vaza.
        val protegidosIds: Set<Long>? = if (bloqueadas.isEmpty()) {
            emptySet()
        } else {
            try {
                AnimeBanco.atribuicoesBiblioteca(context)
                    .filterValues { categorias ->
                        categorias.any { it in bloqueadas }
                    }
                    .keys
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                null
            }
        }
        fun protegidaAnime(animeId: Long): Boolean =
            bloqueadas.isNotEmpty() &&
                (protegidosIds == null || animeId in protegidosIds)
        val pulados = AtomicInteger(0)
        val erros = Collections.synchronizedList(mutableListOf<String>())
        var total = 0
        // INKVERSE pacote 311: notificacao de
        // progresso igual a do manga e a do
        // print que ele mandou: porcentagem,
        // barra, ultimos titulos passando e
        // Cancelar, na manual e na automatica.
        // So os ultimos 5 titulos ficam na
        // memoria, pra biblioteca enorme nao
        // pesar; ocultar conteudo das
        // notificacoes tambem vale aqui.
        val titulosRecentes = Collections.synchronizedList(
            mutableListOf<String>(),
        )
        var ultimaNotificacao = 0L
        fun notificarProgresso() {
            if (total <= 0) return
            val agora = System.currentTimeMillis()
            if (feitos.get() < total &&
                agora - ultimaNotificacao < 500L
            ) {
                return
            }
            ultimaNotificacao = agora
            val ocultar = runCatching {
                context.appGraph.securityPreferences
                    .hideNotificationContent.get()
            }.getOrDefault(false)
            val percentual = feitos.get() * 100 / total
            val titulos = synchronized(titulosRecentes) {
                titulosRecentes.toList()
            }
            val notificacao = context.notificationBuilder(
                Notifications.CHANNEL_LIBRARY_PROGRESS,
            ) {
                setSmallIcon(R.drawable.ink_kanji_silhueta)
                setLargeIcon(
                    BitmapFactory.decodeResource(
                        context.resources,
                        R.drawable.ink_kanji_neon,
                    ),
                )
                setContentTitle(
                    context.stringResource(
                        MR.strings.notification_updating_progress,
                        "$percentual%",
                    ),
                )
                setProgress(total, feitos.get(), false)
                setOngoing(true)
                setOnlyAlertOnce(true)
                if (!ocultar && titulos.isNotEmpty()) {
                    setContentText(titulos.last())
                    setStyle(
                        NotificationCompat.BigTextStyle()
                            .bigText(titulos.joinToString("\n")),
                    )
                }
                addAction(
                    MaterialSymbolsR.drawable.rounded_close,
                    context.stringResource(MR.strings.action_cancel),
                    NotificationReceiver
                        .cancelarAtualizacaoAnimePendingBroadcast(context),
                )
            }.build()
            context.notify(
                ID_NOTIFICACAO_PROGRESSO_ANIME,
                notificacao,
            )
        }

        fun publicar(mensagemFinal: String? = null, rodando: Boolean = true) {
            fluxoEstado.value = EstadoAtualizacaoAnimes(
                rodando = rodando,
                feitos = feitos.get(),
                total = total,
                novos = novos.get(),
                puladosSemFonte = pulados.get(),
                erros = synchronized(erros) { erros.toList() },
                mensagemFinal = mensagemFinal,
            )
            if (rodando) {
                notificarProgresso()
            } else {
                context.cancelNotification(
                    ID_NOTIFICACAO_PROGRESSO_ANIME,
                )
            }
        }

        try {
            AnimeFontes.carregar(context)
            // INKVERSE pacote 207 (paridade, leva 15):
            // atualizador paginado. Antes a biblioteca
            // inteira (~94 mil animes, com contagens)
            // era carregada e ordenada na memoria so pra
            // escolher quem verificar; agora o banco
            // entrega paginas leves ja na ordem certa e
            // cada pagina e verificada antes da proxima.
            // Manual continua sem limite (pacote 191);
            // o limite so existe onde ja existia (rodada
            // automatica) e o intervalo por obra (203)
            // continua valendo so nela.
            val limiteEfetivo = limite?.coerceIn(1, 5000)
            // INKVERSE pacote 341: fila fotografada
            // no comeco, quem nunca foi verificado
            // primeiro. Antes a ordem era a data do
            // episodio mais novo e o anime
            // adicionado em lote, sem episodio
            // salvo, ficava no fim dos 96618: nos
            // primeiros 12054 nenhum dos novos era
            // nem verificado.
            val idsFila = AnimeBanco.bibliotecaAtualizacaoIds(
                context,
                somenteAssistindo,
            )
            total = if (limiteEfetivo == null) {
                idsFila.size
            } else {
                minOf(idsFila.size, limiteEfetivo)
            }
            publicar()
            if (total == 0) {
                publicar(
                    mensagemFinal = "Nenhum anime pra verificar com " +
                        "essa escolha.",
                    rodando = false,
                )
                return
            }
            // INKVERSE pacote 323: no maximo 5 fontes
            // ao mesmo tempo, igual a atualizacao do
            // manga, e um anime por vez dentro da
            // mesma fonte, pra nao martelar o site
            // dela. A rodada inteira mora num escopo
            // so: pagina nova entra quando uma fonte
            // libera, sem esperar a pagina inteira
            // terminar na fonte mais lenta dela.
            val permissoes = Semaphore(5)
            // Grupos esperando vaga sao poucos, pra
            // nao segurar a biblioteca inteira na
            // memoria; trava por fonte mantem um
            // titulo por vez em cada fonte mesmo
            // com grupos da mesma fonte em paginas
            // diferentes.
            val vagas = Semaphore(10)
            val travasPorFonte = mutableMapOf<Long, Mutex>()
            var selecionadosTotal = 0
            coroutineScope {
                for (loteIds in idsFila.chunked(500)) {
                    if (limiteEfetivo != null &&
                        selecionadosTotal >= limiteEfetivo
                    ) {
                        break
                    }
                    currentCoroutineContext().ensureActive()
                    val pagina = AnimeBanco
                        .bibliotecaAtualizacaoPorIds(
                            context,
                            loteIds,
                        )
                    if (pagina.isEmpty()) continue
                    var devidos = if (automatica) {
                        pagina.filter {
                            intervaloAnimeVencido(
                                context,
                                it.fonteId,
                                it.url,
                            )
                        }
                    } else {
                        pagina
                    }
                    if (limiteEfetivo != null) {
                        devidos = devidos.take(
                            limiteEfetivo - selecionadosTotal,
                        )
                    }
                    selecionadosTotal += devidos.size
                    if (devidos.isEmpty()) continue
                    // INKVERSE pacote 284: fontes com mais
                    // animes primeiro, igual a atualizacao
                    // do manga; a maior comeca logo e nao
                    // fica pro fim segurando a rodada.
                    // Pacote 323: quem espera vaga e a
                    // pagina seguinte, nao a rodada
                    // inteira; fonte que libera ja recebe
                    // o proximo grupo.
                    devidos.groupBy { it.fonteId }.entries
                        .sortedByDescending { it.value.size }
                        .forEach { entrada ->
                            vagas.acquire()
                            val travaFonte = travasPorFonte
                                .getOrPut(entrada.key) { Mutex() }
                            launch {
                                try {
                                    travaFonte.lock()
                                    try {
                                        permissoes.acquire()
                                        try {
                                            val carregada = AnimeFontes.fonte(entrada.key)
                                            if (carregada == null) {
                                                pulados.addAndGet(entrada.value.size)
                                                feitos.addAndGet(entrada.value.size)
                                                publicar()
                                                return@launch
                                            }
                                            var falhas = 0
                                            var primeiroErro: String? = null
                                            for (anime in entrada.value) {
                                                ensureActive()
                                                // INKVERSE pacote 311:
                                                // titulo passando na
                                                // notificacao, sem vazar
                                                // categoria protegida.
                                                if (!protegidaAnime(anime.id)) {
                                                    synchronized(titulosRecentes) {
                                                        titulosRecentes.add(
                                                            anime.titulo.take(60),
                                                        )
                                                        while (
                                                            titulosRecentes.size > 5
                                                        ) {
                                                            titulosRecentes.removeAt(0)
                                                        }
                                                    }
                                                }
                                                try {
                                                    val achados = atualizarUm(
                                                        context,
                                                        carregada,
                                                        anime,
                                                    )
                                                    novos.addAndGet(achados.size)
                                                    if (achados.isNotEmpty()) {
                                                        val protegida =
                                                            protegidaAnime(anime.id)
                                                        if (!protegida) {
                                                            novosVisiveis.addAndGet(
                                                                achados.size,
                                                            )
                                                            // INKVERSE pacote 321: soma
                                                            // no selo na hora, igual ao
                                                            // manga, pro contador da
                                                            // barra subir durante a
                                                            // atualizacao. Anonimo nao
                                                            // soma; protegido ja ficou
                                                            // fora acima.
                                                            if (!modoAnonimoAtivo(context)) {
                                                                SeloAtualizacoesAnime.somar(
                                                                    context,
                                                                    achados.size,
                                                                )
                                                            }
                                                            obrasVisiveis.add(
                                                                ObraNovaAnime(
                                                                    animeId = anime.id,
                                                                    fonteId = anime.fonteId,
                                                                    animeUrl = anime.url,
                                                                    titulo = anime.titulo,
                                                                    episodioIds = achados,
                                                                ),
                                                            )
                                                            idsVisiveis.addAll(achados)
                                                        }
                                                    }
                                                } catch (e: CancellationException) {
                                                    throw e
                                                } catch (e: Throwable) {
                                                    falhas++
                                                    if (primeiroErro == null) {
                                                        primeiroErro = mensagemErroFonte(e)
                                                    }
                                                }
                                                registrarVerificacaoAnime(
                                                    context,
                                                    anime.fonteId,
                                                    anime.url,
                                                )
                                                feitos.incrementAndGet()
                                                publicar()
                                            }
                                            if (falhas > 0) {
                                                erros.add(
                                                    carregada.nome + ": " + falhas +
                                                        " anime(s) não atualizaram. " +
                                                        (primeiroErro ?: ""),
                                                )
                                                publicar()
                                            }
                                        } finally {
                                            permissoes.release()
                                        }
                                    } finally {
                                        travaFonte.unlock()
                                    }
                                } finally {
                                    vagas.release()
                                }
                            }
                        }
                }
            }
            if (selecionadosTotal == 0) {
                publicar(
                    mensagemFinal = "Nenhum anime pra verificar com " +
                        "essa escolha.",
                    rodando = false,
                )
                return
            }
            // INKVERSE pacote 198: baixar episodio novo
            // automaticamente (nasce desligado), igual ao
            // manga. So os visiveis entram: categoria
            // protegida nao vaza pra fila de downloads, e
            // no modo anonimo nada baixa sozinho.
            val baixadosAuto = if (
                novosVisiveis.get() > 0 &&
                !modoAnonimoAtivo(context)
            ) {
                runCatching {
                    baixarEpisodiosNovosAutomatico(
                        context,
                        synchronized(idsVisiveis) {
                            idsVisiveis.toList()
                        },
                    )
                }.getOrDefault(0)
            } else {
                0
            }
            val resumo = buildString {
                append("Atualização terminada: ")
                append(feitos.get())
                append(" anime(s) verificados, ")
                append(novos.get())
                append(" episódio(s) novo(s).")
                if (pulados.get() > 0) {
                    append(" ")
                    append(pulados.get())
                    append(
                        " pulado(s) porque a fonte não está " +
                            "instalada/carregada.",
                    )
                }
                if (baixadosAuto > 0) {
                    append(" ")
                    append(baixadosAuto)
                    append(
                        " episódio(s) novo(s) entraram na " +
                            "fila de downloads automaticamente.",
                    )
                }
                if (novos.get() > 0) {
                    append(" Veja em Atualizações.")
                }
            }
            // INKVERSE pacote 325: horario da
            // ultima atualizacao, pra aba mostrar
            // no topo igual a de manga.
            runCatching {
                context.getSharedPreferences(
                    "inkverse_anime",
                    Context.MODE_PRIVATE,
                ).edit().putLong(
                    "ultima_atualizacao_biblioteca",
                    System.currentTimeMillis(),
                ).apply()
            }
            publicar(mensagemFinal = resumo, rodando = false)
            // INKVERSE pacote 196: notificacao com
            // acoes, igual ao manga. Modo anonimo nao
            // avisa; protegido ja ficou fora acima. O
            // selo ja somou na hora (pacote 321).
            if (novosVisiveis.get() > 0 &&
                !modoAnonimoAtivo(context)
            ) {
                AnimeAtualizacaoAutomatica.avisarEpisodiosNovos(
                    context,
                    novosVisiveis.get(),
                    synchronized(obrasVisiveis) {
                        obrasVisiveis.toList()
                    },
                )
            }
        } catch (e: CancellationException) {
            publicar(
                mensagemFinal = "Atualização cancelada. O que já " +
                    "tinha sido encontrado ficou salvo.",
                rodando = false,
            )
        } catch (e: Throwable) {
            publicar(
                mensagemFinal = "Não consegui atualizar a " +
                    "biblioteca agora. Tente de novo.",
                rodando = false,
            )
        }
    }

    // Devolve os ids dos episodios novos deste anime.
    private suspend fun atualizarUm(
        context: Context,
        carregada: FonteAnimeCarregada,
        anime: AnimeSalvo,
    ): List<Long> {
        // INKVERSE pacote 207: so as urls salvas, sem
        // carregar os episodios inteiros.
        val existentes = AnimeBanco.urlsEpisodiosSalvos(
            context,
            anime.id,
        )
        val base = SAnime.create().apply {
            url = anime.url
            title = anime.titulo
            thumbnail_url = anime.capa
        }
        // INKVERSE pacote 324: titulo sem capa
        // pede os detalhes junto na mesma
        // chamada, pra capa vir na atualizacao
        // da biblioteca. Quem ja tem capa nao
        // busca nada a mais, entao a rodada de
        // 94960 nao pesa por causa de capa.
        val semCapa = anime.capa.isNullOrBlank()
        suspend fun buscar(comDetalhes: Boolean) =
            chamarFonte {
                withContext(Dispatchers.IO) {
                    carregada.fonte.getAnimeEpisodeUpdate(
                        anime = base,
                        episodes = emptyList(),
                        fetchDetails = comDetalhes,
                        fetchEpisodes = true,
                    )
                }
            }
        val resultado = try {
            buscar(semCapa)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Detalhes quebrados nao derrubam a
            // atualizacao: tenta so os episodios,
            // como era antes deste pacote.
            if (!semCapa) throw e
            buscar(false)
        }
        if (semCapa) {
            val capaNova = resultado.anime
                .thumbnail_url?.trim()
            if (!capaNova.isNullOrBlank()) {
                runCatching {
                    AnimeBanco.gravarCapaFaltando(
                        context,
                        anime.id,
                        capaNova,
                    )
                }
            }
        }
        val episódios = sanitizarEpisodios(resultado.episodes)
        if (episódios.isEmpty()) return emptyList()
        // INKVERSE pacote 323: lista igual a salva
        // nao tem episodio novo e nao regrava
        // episodio por episodio no banco; com
        // 94960 animes, era escrita a toa na
        // maioria dos titulos. Nome, numero e
        // data continuam sincronizando ao abrir
        // os detalhes do anime.
        if (existentes.isNotEmpty() &&
            episódios.map { it.url }.toSet() == existentes
        ) {
            // INKVERSE pacote 341: verificado sem
            // mudanca marca a data, pra nao ficar
            // sempre na frente da fila.
            runCatching {
                AnimeBanco.marcarVerificado(context, anime.id)
            }
            return emptyList()
        }
        AnimeBanco.sincronizarEpisodios(context, anime.id, episódios)
        // INKVERSE pacote 341: primeira vez que
        // este anime tem episodios salvos, o
        // episodio mais novo conta como
        // novidade. Antes a primeira
        // sincronizacao era so base e contava 0:
        // ele adicionava muito anime, a
        // atualizacao achava os episodios e o
        // contador continuava em 0. So o mais
        // novo entra, pra serie longa recem
        // adicionada nao inundar a lista com o
        // catalogo inteiro.
        val novosEpisodios = if (existentes.isEmpty()) {
            listOfNotNull(
                episódios.maxWithOrNull(
                    compareBy<SEpisode> { it.episode_number }
                        .thenBy { it.date_upload },
                ),
            )
        } else {
            episódios.filter { it.url !in existentes }
        }
        if (novosEpisodios.isEmpty()) return emptyList()
        // INKVERSE pacote 207: ids so dos episodios
        // novos, sem reler todos os salvos do anime.
        val ids = AnimeBanco.idsEpisodiosPorUrl(
            context,
            anime.id,
            novosEpisodios.map { it.url },
        )
        AnimeBanco.registrarAtualizacoes(
            context,
            ids,
            System.currentTimeMillis(),
        )
        return ids
    }
}

@Composable
fun BannerAtualizacaoAnimes() {
    val estado by AnimeAtualizador.estado.collectAsState()
    if (!estado.rodando && estado.mensagemFinal == null) return
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
            .padding(12.dp),
    ) {
        if (estado.rodando) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = "Atualizando biblioteca... " + estado.feitos +
                        " de " + estado.total + " • " + estado.novos +
                        " novo(s)",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.weight(1f),
                )
                TextButton(onClick = { AnimeAtualizador.cancelar() }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            }
            Spacer(Modifier.height(8.dp))
            LinearProgressIndicator(
                progress = {
                    if (estado.total > 0) {
                        estado.feitos.toFloat() / estado.total.toFloat()
                    } else {
                        0f
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            )
        } else {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = estado.mensagemFinal ?: "",
                    style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier.weight(1f),
                )
                IconButton(
                    onClick = { AnimeAtualizador.limparMensagem() },
                ) {
                    Icon(
                        MaterialSymbols.Rounded.Close,
                        contentDescription = stringResource(MR.strings.ink_fechar_aviso),
                    )
                }
            }
            estado.erros.take(5).forEach { erro ->
                Spacer(Modifier.height(4.dp))
                Text(
                    text = erro,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
            }
        }
    }
}

@Composable
fun DialogoAtualizarBibliotecaAnimes(
    totalBiblioteca: Int,
    totalAssistindo: Int,
    onFechar: () -> Unit,
    onConfirmar: (somenteAssistindo: Boolean) -> Unit,
) {
    var somenteAssistindo by remember { mutableStateOf(true) }
    val disponiveis = if (somenteAssistindo) {
        totalAssistindo
    } else {
        totalBiblioteca
    }
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_atualizar_biblioteca)) },
        text = {
            Column {
                Text(
                    text = stringResource(MR.strings.ink_buscar_episodios_novos_nas_fontes),
                    style = MaterialTheme.typography.bodyMedium,
                )
                Spacer(Modifier.height(12.dp))
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(
                        selected = somenteAssistindo,
                        onClick = { somenteAssistindo = true },
                        label = { Text(stringResource(MR.strings.ink_que_estou_assistindo)) },
                    )
                    FilterChip(
                        selected = !somenteAssistindo,
                        onClick = { somenteAssistindo = false },
                        label = { Text(stringResource(MR.strings.ink_biblioteca_toda)) },
                    )
                }
                Spacer(Modifier.height(12.dp))
                Text(
                    text = when {
                        disponiveis == 0 && somenteAssistindo ->
                            stringResource(MR.strings.ink_voce_ainda_nao_comecou_nenhum)
                        disponiveis == 0 ->
                            stringResource(MR.strings.ink_sua_biblioteca_de_animes_esta)
                        somenteAssistindo ->
                            stringResource(
                                MR.strings.ink_verificar_todos_assistindo,
                                disponiveis,
                            )
                        else ->
                            stringResource(
                                MR.strings.ink_verificar_biblioteca_toda,
                                totalBiblioteca,
                            )
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = stringResource(MR.strings.ink_anime_cuja_fonte_nao_esta),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        },
        confirmButton = {
            TextButton(
                onClick = { onConfirmar(somenteAssistindo) },
                enabled = disponiveis > 0,
            ) {
                Text(stringResource(MR.strings.ink_atualizar_agora))
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text(stringResource(MR.strings.ink_agora_nao))
            }
        },
    )
}

// INKVERSE pacote 183: chip do historico de animes no
// layout principal, selecionado em gradiente roxo/ciano.
@Composable
internal fun ChipHistoricoAnime(
    texto: String,
    icone: ImageVector,
    ativo: Boolean,
    selo: Int = 0,
    onClick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .clip(CircleShape)
            .then(
                if (ativo) {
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
                            .surfaceContainerHigh,
                    )
                },
            )
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 9.dp),
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = icone,
                contentDescription = null,
                modifier = Modifier.size(17.dp),
                tint = if (ativo) {
                    Color.White
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
            )
            Text(
                text = texto,
                style = MaterialTheme.typography.labelLarge,
                fontWeight = if (ativo) {
                    FontWeight.Bold
                } else {
                    FontWeight.Normal
                },
                color = if (ativo) {
                    Color.White
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
                maxLines = 1,
            )
            if (selo > 0) {
                Box(
                    modifier = Modifier
                        .clip(CircleShape)
                        .background(MaterialTheme.colorScheme.error)
                        .padding(horizontal = 6.dp, vertical = 1.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = if (selo > 999) "999+" else selo.toString(),
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onError,
                        maxLines = 1,
                    )
                }
            }
        }
    }
}

// INKVERSE pacote 325: a notificacao de
// progresso (311) some em silencio sem a
// permissao de notificacao do Android, e
// ela so era pedida nas boas-vindas. Este
// aviso aparece nas Atualizacoes dos dois
// lados enquanto estiver desligada, com
// botao pra ativar na hora; negada uma
// vez, o botao abre as configuracoes de
// notificacao do app.
@Composable
fun AvisoNotificacoesDesligadas() {
    val context = LocalContext.current
    var permitidas by remember {
        mutableStateOf(notificacoesPermitidas(context))
    }
    var jaPediu by remember { mutableStateOf(false) }
    val pedirPermissao =
        rememberLauncherForActivityResult(
            ActivityResultContracts.RequestPermission(),
        ) { concedida ->
            jaPediu = true
            permitidas = concedida ||
                notificacoesPermitidas(context)
        }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        permitidas = notificacoesPermitidas(context)
    }
    if (permitidas) return
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 12.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(16.dp))
            .background(
                MaterialTheme.colorScheme.surfaceContainerLow,
            )
            .padding(start = 12.dp, end = 4.dp),
    ) {
        Icon(
            MaterialSymbols.Rounded.Notifications,
            contentDescription = null,
            tint = MaterialTheme.colorScheme.primary,
        )
        Spacer(Modifier.width(10.dp))
        Text(
            text = stringResource(
                MR.strings.ink_notificacoes_desligadas_aviso,
            ),
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.weight(1f),
        )
        TextButton(
            onClick = {
                if (!jaPediu &&
                    Build.VERSION.SDK_INT >=
                    Build.VERSION_CODES.TIRAMISU
                ) {
                    pedirPermissao.launch(
                        Manifest.permission.POST_NOTIFICATIONS,
                    )
                } else {
                    runCatching {
                        context.startActivity(
                            Intent(
                                Settings
                                    .ACTION_APP_NOTIFICATION_SETTINGS,
                            ).putExtra(
                                Settings.EXTRA_APP_PACKAGE,
                                context.packageName,
                            ),
                        )
                    }
                }
            },
        ) {
            Text(stringResource(MR.strings.ink_ativar))
        }
    }
}

private fun notificacoesPermitidas(context: Context): Boolean {
    if (!NotificationManagerCompat.from(context)
            .areNotificationsEnabled()
    ) {
        return false
    }
    return Build.VERSION.SDK_INT <
        Build.VERSION_CODES.TIRAMISU ||
        PermissionChecker.checkSelfPermission(
            context,
            Manifest.permission.POST_NOTIFICATIONS,
        ) == PermissionChecker.PERMISSION_GRANTED
}

// INKVERSE pacote 344: guarda a lista
// junta fora da tela, pra trocar de chip
// e voltar mostrar a lista na hora, sem
// voltar vazia e encher piscando por
// cima do outro lado.
private class AtualizacoesAnimesListaViewModel : ViewModel() {
    val atualizacoes = mutableStateOf<List<AtualizacaoAnimeSalva>>(
        emptyList(),
    )
    val atualizacoesMangas = mutableStateOf<List<UpdatesWithRelations>>(
        emptyList(),
    )
    val carregou = mutableStateOf(false)
}

@Composable
fun AtualizacoesAnimesContent(
    onVoltar: (() -> Unit)? = null,
    onCalendario: (() -> Unit)? = null,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    val estado by AnimeAtualizador.estado.collectAsState()
    val listaVm: AtualizacoesAnimesListaViewModel = viewModel()
    var atualizações by listaVm.atualizacoes
    // INKVERSE pacote 330: manga e anime na
    // mesma lista de Atualizacoes, igual dos
    // dois lados, sem mandar pra outro lugar.
    var atualizacoesMangas by listaVm.atualizacoesMangas
    var baixadosMangasIds by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    val updatesViewModel = metroViewModel<UpdatesViewModel>()
    var carregou by listaVm.carregou
    var recarregar by remember { mutableIntStateOf(0) }
    var mostrarDialogo by remember { mutableStateOf(false) }
    var totalBiblioteca by remember { mutableIntStateOf(0) }
    var totalAssistindo by remember { mutableIntStateOf(0) }
    // INKVERSE pacote 196 (paridade manga x anime):
    // filtros das Atualizacoes igual aos do manga
    // (baixados, comecados, categoria), guardados no
    // aparelho. Categoria protegida nao aparece no
    // filtro, pra nao vazar nem o nome dela aqui.
    val prefsAtualizacoes = remember {
        context.getSharedPreferences(
            "inkverse_anime",
            Context.MODE_PRIVATE,
        )
    }
    var filtro by remember {
        mutableIntStateOf(
            prefsAtualizacoes
                .getInt("atualizacoes_filtro", 0)
                .coerceIn(0, 3),
        )
    }
    var categoriaFiltro by remember {
        mutableStateOf<Long?>(
            prefsAtualizacoes
                .getLong("atualizacoes_categoria", -1L)
                .takeIf { it >= 0 },
        )
    }
    var categorias by remember {
        mutableStateOf<List<CategoriaAnime>>(emptyList())
    }
    var atribuicoes by remember {
        mutableStateOf<Map<Long, Set<Long>>>(emptyMap())
    }
    var baixadosIds by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var totalReal by remember { mutableStateOf(0L) }
    var processandoId by remember { mutableStateOf<Long?>(null) }
    var mostrarFiltro by remember { mutableStateOf(false) }
    var expandidos by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    var selecionados by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    val textoNaFila = stringResource(MR.strings.ink_na_fila_pra_baixar_toque)
    // INKVERSE pacote 325: ultima atualizacao
    // da biblioteca no topo, igual a de manga.
    val ultimaAtualizacao = remember(recarregar, estado.rodando) {
        prefsAtualizacoes.getLong(
            "ultima_atualizacao_biblioteca",
            0L,
        )
    }

    // INKVERSE pacote 322: ver zera o numero.
    // Abrir a tela zera a parte de anime, igual
    // ao manga, e se a atualizacao termina com
    // a tela aberta zera de novo, porque ele
    // esta vendo a lista. A lista nao apaga.
    LaunchedEffect(estado.rodando) {
        if (!estado.rodando) {
            SeloAtualizacoesAnime.limpar(context)
            // INKVERSE pacote 330: ele esta vendo
            // os dois lados aqui, entao o numero
            // de manga tambem zera.
            context.appGraph.libraryPreferences
                .newUpdatesCount.set(0)
        }
    }
    // INKVERSE pacote 341: achou novo no meio
    // da rodada, a lista aberta mostra sem
    // esperar o fim. O respiro junta achados
    // seguidos numa recarga so.
    LaunchedEffect(estado.novos) {
        if (estado.rodando && estado.novos > 0) {
            delay(1500)
            recarregar++
        }
    }
    LaunchedEffect(recarregar, estado.rodando) {
        // INKVERSE pacote 344: carrega tudo
        // em variavel local e grava de uma
        // vez so no fim. Gravando em
        // pedacos, a lista redesenhava com
        // dado parcial a cada achado novo
        // da rodada, piscando.
        val lista = runCatching { AnimeBanco.atualizações(context) }
            .getOrDefault(emptyList())
        val totalRealNovo = runCatching {
            AnimeBanco.totalAtualizacoes(context)
        }.getOrDefault(lista.size.toLong())
        val bloqueadas = categoriasBloqueadas(context)
        val categoriasNovas = runCatching {
            AnimeBanco.categorias(context)
        }.getOrDefault(emptyList())
            .filter { it.id !in bloqueadas }
        val atribuicoesNovas = runCatching {
            AnimeBanco.atribuicoesBiblioteca(context)
        }.getOrDefault(emptyMap())
        val baixadosNovos = withContext(Dispatchers.IO) {
            lista.filter { item ->
                AnimeDownloads.baixado(
                    context,
                    item.fonteId,
                    item.animeUrl,
                    item.episodioUrl,
                ) != null
            }.map { it.episodioId }.toSet()
        }
        // INKVERSE pacote 330: capitulos novos
        // de manga entram na mesma lista, com a
        // mesma janela de tres meses da tela de
        // manga.
        val mangasNovos = runCatching {
            context.appGraph.getUpdates.subscribe(
                Instant.fromEpochMilliseconds(
                    System.currentTimeMillis() -
                        90L * 24 * 60 * 60 * 1000,
                ),
                unread = null,
                started = null,
                bookmarked = null,
                hideExcludedScanlators = false,
                includedCategories = emptyList(),
                excludedCategories = emptyList(),
            ).first()
        }.getOrDefault(emptyList())
        val baixadosMangasNovos = mangasNovos.filter { item ->
            context.appGraph.downloadManager
                .isChapterDownloaded(
                    item.chapterName,
                    item.scanlator,
                    item.chapterUrl,
                    item.mangaTitle,
                    item.sourceId,
                )
        }.map { it.chapterId }.toSet()
        atualizações = lista
        totalReal = totalRealNovo
        categorias = categoriasNovas
        atribuicoes = atribuicoesNovas
        baixadosIds = baixadosNovos
        atualizacoesMangas = mangasNovos
        baixadosMangasIds = baixadosMangasNovos
        carregou = true
    }
    val filtradas = remember(
        atualizações,
        filtro,
        categoriaFiltro,
        atribuicoes,
        baixadosIds,
    ) {
        atualizações.filter { item ->
            val passaFiltro = when (filtro) {
                1 -> item.episodioId in baixadosIds
                2 -> item.comecado
                3 -> !item.comecado
                else -> true
            }
            val categoriaEscolhida = categoriaFiltro
            val passaCategoria = categoriaEscolhida == null ||
                categoriaEscolhida in
                atribuicoes[item.animeId].orEmpty()
            passaFiltro && passaCategoria
        }
    }
    // INKVERSE pacote 330: o mesmo filtro vale
    // pros capitulos de manga da lista junta.
    val filtradasMangas = remember(
        atualizacoesMangas,
        filtro,
        baixadosMangasIds,
    ) {
        atualizacoesMangas.filter { item ->
            when (filtro) {
                1 -> item.chapterId in baixadosMangasIds
                2 -> item.lastPageRead > 0 && !item.read
                3 -> item.lastPageRead == 0 && !item.read
                else -> true
            }
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (mostrarDialogo) {
        DialogoAtualizarBibliotecaAnimes(
            totalBiblioteca = totalBiblioteca,
            totalAssistindo = totalAssistindo,
            onFechar = { mostrarDialogo = false },
            onConfirmar = { somenteAssistindo ->
                mostrarDialogo = false
                AnimeAtualizador.iniciar(
                    context,
                    somenteAssistindo,
                )
            },
        )
    }

    // INKVERSE pacote 333: tela de Atualizacoes
    // 100% igual a do AniZen (Apache 2.0, adaptado
    // com credito): cabecalho com filtro, calendario
    // e atualizar; filtro em dialogo, nao em chips;
    // ultima atualizacao dentro da lista; dia sem
    // contagem; item agrupado por anime/manga com
    // expandir; selecao no toque longo com menu
    // embaixo. Nada de desenho inventado.
    if (mostrarFiltro) {
        AlertDialog(
            onDismissRequest = { mostrarFiltro = false },
            title = {
                Text(stringResource(MR.strings.action_filter))
            },
            text = {
                Column {
                    listOf(
                        0 to stringResource(MR.strings.ink_todos),
                        1 to stringResource(
                            MR.strings.ink_so_baixados,
                        ),
                        2 to stringResource(
                            MR.strings.ink_iniciados,
                        ),
                        3 to stringResource(
                            MR.strings.ink_nao_iniciados,
                        ),
                    ).forEach { (valor, rotulo) ->
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    filtro = valor
                                    prefsAtualizacoes.edit()
                                        .putInt(
                                            "atualizacoes_filtro",
                                            valor,
                                        )
                                        .apply()
                                }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = rotulo,
                                modifier = Modifier.weight(1f),
                            )
                            if (filtro == valor) {
                                Icon(
                                    MaterialSymbols.Rounded.Check,
                                    contentDescription = null,
                                    tint = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        }
                    }
                    if (categorias.isNotEmpty()) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_categorias,
                            ),
                            style = MaterialTheme.typography
                                .titleSmall,
                            modifier = Modifier.padding(
                                top = 12.dp,
                                bottom = 4.dp,
                            ),
                        )
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    categoriaFiltro = null
                                    prefsAtualizacoes.edit()
                                        .putLong(
                                            "atualizacoes_categoria",
                                            -1L,
                                        )
                                        .apply()
                                }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_todos,
                                ),
                                modifier = Modifier.weight(1f),
                            )
                            if (categoriaFiltro == null) {
                                Icon(
                                    MaterialSymbols.Rounded.Check,
                                    contentDescription = null,
                                    tint = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        }
                        categorias.forEach { categoria ->
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        categoriaFiltro =
                                            categoria.id
                                        prefsAtualizacoes.edit()
                                            .putLong(
                                                "atualizacoes_categoria",
                                                categoria.id,
                                            )
                                            .apply()
                                    }
                                    .padding(vertical = 10.dp),
                            ) {
                                Text(
                                    text = categoria.nome,
                                    modifier = Modifier.weight(1f),
                                )
                                if (categoriaFiltro ==
                                    categoria.id
                                ) {
                                    Icon(
                                        MaterialSymbols
                                            .Rounded.Check,
                                        contentDescription = null,
                                        tint = MaterialTheme
                                            .colorScheme.primary,
                                    )
                                }
                            }
                        }
                    }
                    if (atualizações.isNotEmpty()) {
                        TextButton(
                            onClick = {
                                mostrarFiltro = false
                                escopo.launch {
                                    runCatching {
                                        AnimeBanco
                                            .limparAtualizacoes(
                                                context,
                                            )
                                    }
                                    SeloAtualizacoesAnime
                                        .limpar(context)
                                    recarregar++
                                }
                            },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_limpar_tudo,
                                ),
                            )
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { mostrarFiltro = false },
                ) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
            },
        )
    }

    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 8.dp, end = 4.dp, top = 8.dp),
        ) {
            if (onVoltar != null) {
                IconButton(onClick = onVoltar) {
                    Icon(
                        MaterialSymbols.Rounded.KeyboardArrowLeft,
                        contentDescription = stringResource(
                            MR.strings
                                .ink_voltar_pra_biblioteca,
                        ),
                    )
                }
            }
            Text(
                text = stringResource(
                    MR.strings.label_recent_updates,
                ),
                style = MaterialTheme.typography.headlineSmall,
                modifier = Modifier.padding(start = 8.dp),
            )
            Spacer(Modifier.weight(1f))
            IconButton(onClick = { mostrarFiltro = true }) {
                Icon(
                    MaterialSymbols.Rounded.FilterList,
                    contentDescription = stringResource(
                        MR.strings.action_filter,
                    ),
                    tint = if (
                        filtro != 0 || categoriaFiltro != null
                    ) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }
            if (onCalendario != null) {
                IconButton(onClick = onCalendario) {
                    Icon(
                        MaterialSymbols.Rounded.CalendarMonth,
                        contentDescription = stringResource(
                            MR.strings
                                .ink_calendario_de_lancamentos,
                        ),
                    )
                }
            }
            IconButton(
                onClick = {
                    escopo.launch {
                        totalBiblioteca = runCatching {
                            AnimeBanco
                                .bibliotecaAtualizacaoTotal(
                                    context,
                                    somenteAssistindo = false,
                                )
                        }.getOrDefault(0L).toInt()
                        totalAssistindo = runCatching {
                            AnimeBanco
                                .bibliotecaAtualizacaoTotal(
                                    context,
                                    somenteAssistindo = true,
                                )
                        }.getOrDefault(0L).toInt()
                        mostrarDialogo = true
                    }
                },
            ) {
                Icon(
                    MaterialSymbols.Rounded.Refresh,
                    contentDescription = stringResource(
                        MR.strings.ink_atualizar_biblioteca,
                    ),
                )
            }
        }
        BannerAtualizacaoAnimes()
        AvisoNotificacoesDesligadas()
        Box(modifier = Modifier.weight(1f)) {
            PullRefresh(
                // INKVERSE pacote 344: sem
                // rodinha girando por cima da
                // lista a rodada inteira; a
                // faixa de progresso ja mostra
                // o andamento com Cancelar.
                refreshing = false,
                enabled = !estado.rodando,
                onRefresh = {
                    AnimeAtualizador.iniciar(context, false)
                    recarregar++
                },
            ) {
                if (carregou && filtradas.isEmpty() &&
                    filtradasMangas.isEmpty()
                ) {
                    if (atualizações.isEmpty() &&
                        atualizacoesMangas.isEmpty()
                    ) {
                        EmptyScreen(
                            stringRes = MR.strings
                                .information_no_recent,
                        )
                    } else {
                        Column(
                            modifier = Modifier.fillMaxSize(),
                            horizontalAlignment =
                            Alignment.CenterHorizontally,
                        ) {
                            Box(modifier = Modifier.weight(1f)) {
                                EmptyScreen(
                                    stringRes = MR.strings
                                        .information_no_recent,
                                )
                            }
                            TextButton(
                                onClick = {
                                    filtro = 0
                                    categoriaFiltro = null
                                    prefsAtualizacoes.edit()
                                        .putInt(
                                            "atualizacoes_filtro",
                                            0,
                                        )
                                        .putLong(
                                            "atualizacoes_categoria",
                                            -1L,
                                        )
                                        .apply()
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_mostrar_todos,
                                    ),
                                )
                            }
                        }
                    }
                } else {
                    val grupos = filtradas.groupBy { item ->
                        inicioDoDiaAtualizacao(item.encontradoEm)
                    }
                    val gruposMangas =
                        filtradasMangas.groupBy { item ->
                            inicioDoDiaAtualizacao(
                                item.dateFetch
                                    .toEpochMilliseconds(),
                            )
                        }
                    val dias = (grupos.keys + gruposMangas.keys)
                        .distinct()
                        .sortedDescending()
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        if (ultimaAtualizacao > 0L) {
                            item(key = "ultima-atualizacao") {
                                Box(
                                    modifier = Modifier.padding(
                                        horizontal = 16.dp,
                                        vertical = 8.dp,
                                    ),
                                ) {
                                    Text(
                                        text = stringResource(
                                            MR.strings
                                                .updates_last_update_info,
                                            relativeTimeSpanString(
                                                ultimaAtualizacao,
                                            ),
                                        ),
                                        fontStyle = FontStyle.Italic,
                                    )
                                }
                            }
                        }
                        dias.forEach { dia ->
                            val itens = grupos[dia].orEmpty()
                            val itensMangas =
                                gruposMangas[dia].orEmpty()
                            item(key = "dia-" + dia) {
                                ListGroupHeader(
                                    text = rotuloDiaAtualizacao(
                                        dia,
                                    ),
                                )
                            }
                            itens.groupBy { it.animeId }
                                .values.forEach { grupo ->
                                    val lider = grupo.first()
                                    val chave =
                                        "anime-" + dia + "-" +
                                            lider.animeId
                                    val expandido =
                                        chave in expandidos
                                    val visiveis = if (
                                        expandido
                                    ) {
                                        grupo
                                    } else {
                                        grupo.take(1)
                                    }
                                    items(
                                        visiveis,
                                        key = {
                                            "anime-" + it.episodioId
                                        },
                                    ) { item ->
                                        LinhaAtualizacaoAnime(
                                            item = item,
                                            baixado = item
                                                .episodioId in
                                                baixadosIds,
                                            processando =
                                            processandoId ==
                                                item.episodioId,
                                            lider = item ==
                                                lider,
                                            expansivel =
                                            grupo.size > 1 &&
                                                item == lider,
                                            expandido = expandido,
                                            selecionado =
                                            "anime-" +
                                                item.episodioId in
                                                selecionados,
                                            onAlternarExpandir = {
                                                expandidos = if (
                                                    expandido
                                                ) {
                                                    expandidos - chave
                                                } else {
                                                    expandidos + chave
                                                }
                                            },
                                            onLongo = {
                                                val id = "anime-" +
                                                    item.episodioId
                                                selecionados = if (
                                                    id in selecionados
                                                ) {
                                                    selecionados - id
                                                } else {
                                                    selecionados + id
                                                }
                                            },
                                            onAbrir = {
                                                AnimeFontes
                                                    .lembrarAnime(
                                                        item.fonteId,
                                                        SAnime.create()
                                                            .apply {
                                                                url = item
                                                                    .animeUrl
                                                                title =
                                                                    item
                                                                        .animeTitulo
                                                                thumbnail_url =
                                                                    item
                                                                        .capa
                                                            },
                                                    )
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        item.fonteId,
                                                        item.animeUrl,
                                                    ),
                                                )
                                            },
                                            onAssistir = {
                                                if (
                                                    selecionados
                                                        .isNotEmpty()
                                                ) {
                                                    val id =
                                                        "anime-" +
                                                            item
                                                                .episodioId
                                                    selecionados =
                                                        if (
                                                            id in
                                                            selecionados
                                                        ) {
                                                            selecionados -
                                                                id
                                                        } else {
                                                            selecionados +
                                                                id
                                                        }
                                                } else if (
                                                    processandoId ==
                                                    null
                                                ) {
                                                    processandoId =
                                                        item.episodioId
                                                    escopo.launch {
                                                        val erro =
                                                            retomarEpisodioSalvo(
                                                                context,
                                                                HistoricoAnimeSalvo(
                                                                    animeId = item.animeId,
                                                                    fonteId = item.fonteId,
                                                                    animeUrl = item.animeUrl,
                                                                    animeTitulo = item.animeTitulo,
                                                                    capa = item.capa,
                                                                    episodioId = item.episodioId,
                                                                    episodioUrl = item.episodioUrl,
                                                                    episodioNome = item.episodioNome,
                                                                    episodioNumero = item.episodioNumero,
                                                                    episodioMiniatura = null,
                                                                    posicaoMs = 0L,
                                                                    duracaoMs = 0L,
                                                                    assistidoEm = 0L,
                                                                ),
                                                            )
                                                        if (
                                                            erro != null
                                                        ) {
                                                            context
                                                                .toast(
                                                                    erro,
                                                                )
                                                        }
                                                        processandoId =
                                                            null
                                                        recarregar++
                                                    }
                                                }
                                            },
                                            onBaixar = {
                                                if (
                                                    processandoId ==
                                                    null
                                                ) {
                                                    processandoId =
                                                        item.episodioId
                                                    escopo.launch {
                                                        val erro =
                                                            baixarAtualizacaoAnime(
                                                                context,
                                                                item,
                                                            )
                                                        context.toast(
                                                            erro
                                                                ?: textoNaFila,
                                                        )
                                                        processandoId =
                                                            null
                                                        recarregar++
                                                    }
                                                }
                                            },
                                            onMarcarVisto = {
                                                escopo.launch {
                                                    runCatching {
                                                        AnimeBanco
                                                            .marcarAssistido(
                                                                context,
                                                                item
                                                                    .episodioId,
                                                                true,
                                                            )
                                                        AnimeBanco
                                                            .removerAtualizacao(
                                                                context,
                                                                item
                                                                    .episodioId,
                                                            )
                                                    }
                                                    recarregar++
                                                }
                                            },
                                            onRemover = {
                                                escopo.launch {
                                                    runCatching {
                                                        AnimeBanco
                                                            .removerAtualizacao(
                                                                context,
                                                                item
                                                                    .episodioId,
                                                            )
                                                    }
                                                    recarregar++
                                                }
                                            },
                                        )
                                    }
                                }
                            itensMangas.groupBy { it.mangaId }
                                .values.forEach { grupo ->
                                    val lider = grupo.first()
                                    val chave =
                                        "manga-" + dia + "-" +
                                            lider.mangaId
                                    val expandido =
                                        chave in expandidos
                                    val visiveis = if (
                                        expandido
                                    ) {
                                        grupo
                                    } else {
                                        grupo.take(1)
                                    }
                                    items(
                                        visiveis,
                                        key = {
                                            "manga-" + it.chapterId
                                        },
                                    ) { item ->
                                        LinhaAtualizacaoManga(
                                            item = item,
                                            baixado = item
                                                .chapterId in
                                                baixadosMangasIds,
                                            lider = item == lider,
                                            expansivel =
                                            grupo.size > 1 &&
                                                item == lider,
                                            expandido = expandido,
                                            selecionado =
                                            "manga-" +
                                                item.chapterId in
                                                selecionados,
                                            onAlternarExpandir = {
                                                expandidos = if (
                                                    expandido
                                                ) {
                                                    expandidos - chave
                                                } else {
                                                    expandidos + chave
                                                }
                                            },
                                            onLongo = {
                                                val id = "manga-" +
                                                    item.chapterId
                                                selecionados = if (
                                                    id in selecionados
                                                ) {
                                                    selecionados - id
                                                } else {
                                                    selecionados + id
                                                }
                                            },
                                            onAbrir = {
                                                navigator.push(
                                                    MangaRoute(
                                                        item.mangaId,
                                                    ),
                                                )
                                            },
                                            onLer = {
                                                if (
                                                    selecionados
                                                        .isNotEmpty()
                                                ) {
                                                    val id =
                                                        "manga-" +
                                                            item
                                                                .chapterId
                                                    selecionados =
                                                        if (
                                                            id in
                                                            selecionados
                                                        ) {
                                                            selecionados -
                                                                id
                                                        } else {
                                                            selecionados +
                                                                id
                                                        }
                                                } else {
                                                    context
                                                        .startActivity(
                                                            ReaderActivity
                                                                .newIntent(
                                                                    context,
                                                                    item
                                                                        .mangaId,
                                                                    item
                                                                        .chapterId,
                                                                ),
                                                        )
                                                }
                                            },
                                            onBaixar = {
                                                updatesViewModel
                                                    .downloadChapters(
                                                        listOf(
                                                            UpdatesItem(
                                                                update =
                                                                item,
                                                                downloadStateProvider = {
                                                                    Download
                                                                        .State
                                                                        .NOT_DOWNLOADED
                                                                },
                                                                downloadProgressProvider = {
                                                                    0
                                                                },
                                                            ),
                                                        ),
                                                        ChapterDownloadAction
                                                            .START,
                                                    )
                                                recarregar++
                                            },
                                            onMarcarLido = {
                                                updatesViewModel
                                                    .markUpdatesRead(
                                                        listOf(
                                                            UpdatesItem(
                                                                update =
                                                                item,
                                                                downloadStateProvider = {
                                                                    Download
                                                                        .State
                                                                        .NOT_DOWNLOADED
                                                                },
                                                                downloadProgressProvider = {
                                                                    0
                                                                },
                                                            ),
                                                        ),
                                                        true,
                                                    )
                                                recarregar++
                                            },
                                        )
                                    }
                                }
                        }
                    }
                }
            }
        }
        if (selecionados.isNotEmpty()) {
            Surface(
                color = MaterialTheme.colorScheme
                    .surfaceContainer,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement =
                    Arrangement.SpaceEvenly,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 4.dp),
                ) {
                    Text(
                        text = selecionados.size.toString(),
                        style = MaterialTheme.typography
                            .titleMedium,
                    )
                    IconButton(
                        onClick = {
                            val animes = atualizações.filter {
                                "anime-" + it.episodioId in
                                    selecionados
                            }
                            val mangas =
                                atualizacoesMangas.filter {
                                    "manga-" + it.chapterId in
                                        selecionados
                                }
                            escopo.launch {
                                animes.forEach { item ->
                                    runCatching {
                                        AnimeBanco.marcarAssistido(
                                            context,
                                            item.episodioId,
                                            true,
                                        )
                                        AnimeBanco
                                            .removerAtualizacao(
                                                context,
                                                item.episodioId,
                                            )
                                    }
                                }
                                if (mangas.isNotEmpty()) {
                                    updatesViewModel
                                        .markUpdatesRead(
                                            mangas.map { item ->
                                                UpdatesItem(
                                                    update = item,
                                                    downloadStateProvider = {
                                                        Download.State
                                                            .NOT_DOWNLOADED
                                                    },
                                                    downloadProgressProvider = {
                                                        0
                                                    },
                                                )
                                            },
                                            true,
                                        )
                                }
                                selecionados = emptySet()
                                recarregar++
                            }
                        },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Check,
                            contentDescription = stringResource(
                                MR.strings
                                    .ink_marcar_como_assistido,
                            ),
                        )
                    }
                    IconButton(
                        onClick = {
                            val animes = atualizações.filter {
                                "anime-" + it.episodioId in
                                    selecionados
                            }
                            val mangas =
                                atualizacoesMangas.filter {
                                    "manga-" + it.chapterId in
                                        selecionados
                                }
                            escopo.launch {
                                animes.forEach { item ->
                                    baixarAtualizacaoAnime(
                                        context,
                                        item,
                                    )
                                }
                                if (mangas.isNotEmpty()) {
                                    updatesViewModel
                                        .downloadChapters(
                                            mangas.map { item ->
                                                UpdatesItem(
                                                    update = item,
                                                    downloadStateProvider = {
                                                        Download.State
                                                            .NOT_DOWNLOADED
                                                    },
                                                    downloadProgressProvider = {
                                                        0
                                                    },
                                                )
                                            },
                                            ChapterDownloadAction.START,
                                        )
                                }
                                context.toast(textoNaFila)
                                selecionados = emptySet()
                                recarregar++
                            }
                        },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Download,
                            contentDescription = stringResource(
                                MR.strings.ink_baixar_episodio,
                            ),
                        )
                    }
                    IconButton(
                        onClick = {
                            val animes = atualizações.filter {
                                "anime-" + it.episodioId in
                                    selecionados
                            }
                            escopo.launch {
                                animes.forEach { item ->
                                    runCatching {
                                        AnimeBanco
                                            .removerAtualizacao(
                                                context,
                                                item.episodioId,
                                            )
                                    }
                                }
                                selecionados = emptySet()
                                recarregar++
                            }
                        },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Delete,
                            contentDescription = stringResource(
                                MR.strings
                                    .ink_tirar_das_atualizacoes,
                            ),
                        )
                    }
                    IconButton(
                        onClick = { selecionados = emptySet() },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Close,
                            contentDescription = stringResource(
                                MR.strings.ink_fechar,
                            ),
                        )
                    }
                }
            }
        }
    }
}

private fun inicioDoDiaAtualizacao(millis: Long): Long {
    val calendario = Calendar.getInstance()
    calendario.timeInMillis = millis
    calendario.set(Calendar.HOUR_OF_DAY, 0)
    calendario.set(Calendar.MINUTE, 0)
    calendario.set(Calendar.SECOND, 0)
    calendario.set(Calendar.MILLISECOND, 0)
    return calendario.timeInMillis
}

@Composable
private fun rotuloDiaAtualizacao(dia: Long): String {
    val hoje = inicioDoDiaAtualizacao(System.currentTimeMillis())
    val ontem = inicioDoDiaAtualizacao(hoje - 1L)
    return when (dia) {
        hoje -> stringResource(MR.strings.ink_hoje)
        ontem -> stringResource(MR.strings.ink_ontem)
        else -> SimpleDateFormat(
            "dd/MM/yyyy",
            Locale.getDefault(),
        ).format(Date(dia))
    }
}

// INKVERSE pacote 333: linha de Atualizacoes
// igual a do AniZen (Apache 2.0, adaptado com
// credito): cartao surfaceContainerLow, 96dp no
// lider e 48dp nos seguintes do mesmo anime,
// capa so no lider, titulo de uma linha, ponto
// de nao visto + episodio, e so o baixar a
// direita. Toque assiste/le, capa abre, toque
// longo seleciona. O selo do lado vira texto
// pequeno depois do episodio, sem pilula.
@Composable
internal fun LinhaAtualizacaoAnime(
    item: AtualizacaoAnimeSalva,
    baixado: Boolean,
    processando: Boolean,
    onAbrir: () -> Unit,
    onAssistir: () -> Unit,
    onBaixar: () -> Unit,
    onMarcarVisto: () -> Unit,
    onRemover: () -> Unit,
    lider: Boolean = true,
    expansivel: Boolean = false,
    expandido: Boolean = false,
    selecionado: Boolean = false,
    onAlternarExpandir: () -> Unit = {},
    onLongo: () -> Unit = {},
) {
    Surface(
        modifier = Modifier
            .padding(horizontal = 12.dp)
            .padding(top = 4.dp, bottom = 4.dp)
            .fillMaxWidth(),
        shape = MaterialTheme.shapes.large,
        color = if (selecionado) {
            MaterialTheme.colorScheme.secondaryContainer
        } else {
            MaterialTheme.colorScheme.surfaceContainerLow
        },
        tonalElevation = 2.dp,
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .combinedClickable(
                    enabled = !processando,
                    onClick = onAssistir,
                    onLongClick = onLongo,
                )
                .height(if (lider) 96.dp else 48.dp)
                .padding(
                    horizontal = 16.dp,
                    vertical = if (lider) 8.dp else 0.dp,
                ),
        ) {
            if (lider) {
                Box(
                    modifier = Modifier
                        .fillMaxHeight()
                        .width(56.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .background(
                            MaterialTheme.colorScheme
                                .surfaceVariant,
                        )
                        .clickable(onClick = onAbrir),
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
                            text = item.animeTitulo
                                .take(1)
                                .uppercase(),
                            style = MaterialTheme.typography
                                .titleLarge,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            } else {
                Spacer(Modifier.width(56.dp))
            }
            Column(
                modifier = Modifier
                    .padding(start = 16.dp, end = 8.dp)
                    .weight(1f),
                verticalArrangement = Arrangement.Center,
            ) {
                if (lider) {
                    Text(
                        text = TraducaoAutomatica
                            .textoTraduzido(item.animeTitulo),
                        style = MaterialTheme.typography
                            .bodyMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = MaterialSymbols
                            .RoundedFilled.Circle,
                        contentDescription = null,
                        modifier = Modifier
                            .height(8.dp)
                            .padding(end = 4.dp),
                        tint = MaterialTheme.colorScheme.primary,
                    )
                    Text(
                        text = item.episodioNome.ifBlank {
                            stringResource(
                                MR.strings.ink_episodio_novo,
                            )
                        },
                        style = MaterialTheme.typography
                            .bodySmall,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(
                            weight = 1f,
                            fill = false,
                        ),
                    )
                    Text(
                        text = " • " + stringResource(
                            MR.strings.ink_anime,
                        ),
                        style = MaterialTheme.typography
                            .bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                        maxLines = 1,
                    )
                }
            }
            if (expansivel) {
                IconButton(onClick = onAlternarExpandir) {
                    Icon(
                        if (expandido) {
                            MaterialSymbols.Rounded
                                .KeyboardArrowLeft
                        } else {
                            MaterialSymbols.Rounded
                                .KeyboardArrowDown
                        },
                        contentDescription = stringResource(
                            if (expandido) {
                                MR.strings.ink_a11y_recolher_grupo
                            } else {
                                MR.strings.ink_a11y_expandir_grupo
                            },
                        ),
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }
            IconButton(
                onClick = onBaixar,
                enabled = !processando && !baixado,
            ) {
                Icon(
                    if (baixado) {
                        MaterialSymbols.Rounded.Check
                    } else {
                        MaterialSymbols.Rounded.Download
                    },
                    contentDescription = stringResource(
                        MR.strings.ink_baixar_episodio,
                    ),
                )
            }
        }
    }
}

// INKVERSE pacote 333: capitulo de manga na
// mesma linha do AniZen, igual ao episodio:
// capa so no lider, titulo de uma linha, ponto
// de nao lido + capitulo, so o baixar a direita.
@Composable
private fun LinhaAtualizacaoManga(
    item: UpdatesWithRelations,
    baixado: Boolean,
    onAbrir: () -> Unit,
    onLer: () -> Unit,
    onBaixar: () -> Unit,
    onMarcarLido: () -> Unit,
    lider: Boolean = true,
    expansivel: Boolean = false,
    expandido: Boolean = false,
    selecionado: Boolean = false,
    onAlternarExpandir: () -> Unit = {},
    onLongo: () -> Unit = {},
) {
    Surface(
        modifier = Modifier
            .padding(horizontal = 12.dp)
            .padding(top = 4.dp, bottom = 4.dp)
            .fillMaxWidth(),
        shape = MaterialTheme.shapes.large,
        color = if (selecionado) {
            MaterialTheme.colorScheme.secondaryContainer
        } else {
            MaterialTheme.colorScheme.surfaceContainerLow
        },
        tonalElevation = 2.dp,
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .combinedClickable(
                    onClick = onLer,
                    onLongClick = onLongo,
                )
                .height(if (lider) 96.dp else 48.dp)
                .padding(
                    horizontal = 16.dp,
                    vertical = if (lider) 8.dp else 0.dp,
                ),
        ) {
            if (lider) {
                MangaCover.Book(
                    data = item.coverData,
                    contentDescription = item.mangaTitle,
                    modifier = Modifier
                        .fillMaxHeight()
                        .width(56.dp),
                    onClick = onAbrir,
                )
            } else {
                Spacer(Modifier.width(56.dp))
            }
            Column(
                modifier = Modifier
                    .padding(start = 16.dp, end = 8.dp)
                    .weight(1f),
                verticalArrangement = Arrangement.Center,
            ) {
                if (lider) {
                    Text(
                        text = TraducaoAutomatica
                            .textoTraduzido(item.mangaTitle),
                        style = MaterialTheme.typography
                            .bodyMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    if (!item.read) {
                        Icon(
                            imageVector = MaterialSymbols
                                .RoundedFilled.Circle,
                            contentDescription = null,
                            modifier = Modifier
                                .height(8.dp)
                                .padding(end = 4.dp),
                            tint = MaterialTheme.colorScheme
                                .primary,
                        )
                    }
                    Text(
                        text = item.chapterName,
                        style = MaterialTheme.typography
                            .bodySmall,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(
                            weight = 1f,
                            fill = false,
                        ),
                    )
                    Text(
                        text = " • " + stringResource(
                            MR.strings.ink_manga,
                        ),
                        style = MaterialTheme.typography
                            .bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                        maxLines = 1,
                    )
                }
            }
            if (expansivel) {
                IconButton(onClick = onAlternarExpandir) {
                    Icon(
                        if (expandido) {
                            MaterialSymbols.Rounded
                                .KeyboardArrowLeft
                        } else {
                            MaterialSymbols.Rounded
                                .KeyboardArrowDown
                        },
                        contentDescription = stringResource(
                            if (expandido) {
                                MR.strings.ink_a11y_recolher_grupo
                            } else {
                                MR.strings.ink_a11y_expandir_grupo
                            },
                        ),
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }
            IconButton(
                onClick = onBaixar,
                enabled = !baixado,
            ) {
                Icon(
                    if (baixado) {
                        MaterialSymbols.Rounded.Check
                    } else {
                        MaterialSymbols.Rounded.Download
                    },
                    contentDescription = stringResource(
                        MR.strings.ink_baixar_capitulo,
                    ),
                )
            }
        }
    }
}

private fun formatarQuandoAtualizacao(millis: Long): String =
    SimpleDateFormat("dd/MM/yyyy HH:mm", Locale("pt", "BR"))
        .format(Date(millis))
