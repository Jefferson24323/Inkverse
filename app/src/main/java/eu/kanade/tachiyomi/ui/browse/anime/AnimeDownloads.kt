package eu.kanade.tachiyomi.ui.browse.anime

import android.app.Notification
import android.app.PendingIntent
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.SharedPreferences
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.os.BatteryManager
import android.os.Build
import android.os.Bundle
import android.os.StatFs
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingWorkPolicy
import androidx.work.ForegroundInfo
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import eu.kanade.tachiyomi.data.notification.NotificationReceiver
import eu.kanade.tachiyomi.util.system.buildNotificationChannel
import eu.kanade.tachiyomi.util.system.cancelNotification
import eu.kanade.tachiyomi.util.system.notificationBuilder
import eu.kanade.tachiyomi.util.system.notify
import eu.kanade.tachiyomi.util.system.setForegroundSafely
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import okhttp3.Call
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.URI
import java.net.UnknownHostException
import java.util.Calendar
import java.util.UUID
import java.util.concurrent.TimeUnit
import javax.net.ssl.SSLException
import kotlin.math.abs

// INKVERSE: download offline de episódio de anime (item 1 da
// paridade com AniZen/Aniyomi, Apache 2.0 — comportamento adaptado
// com crédito, código próprio). Um download por vez via
// WorkManager em primeiro plano, fila persistida em JSON e
// arquivos na pasta externa do app (sem permissão ampla).
// Direto (mp4/mkv/webm...) retoma com Range do arquivo .part;
// HLS (.m3u8) baixa os segmentos e reescreve a playlist local
// pro MPV tocar offline. DASH, torrent e servidor local da fonte
// são recusados com aviso claro: nesses casos, assistir online.

enum class EstadoDownloadAnime {
    NA_FILA,
    BAIXANDO,
    PAUSADO,
    AGUARDANDO_WIFI,

    // INKVERSE pacote 158 (item 37 do PDF): fora da
    // janela de madrugada configurada; a fila espera
    // sem perder o lugar nem o parcial ja baixado.
    AGUARDANDO_HORARIO,

    // INKVERSE pacote 159 (item 38 do PDF): limite de
    // espaco dos downloads atingido; novos downloads
    // aguardam ate liberar espaco, sem apagar nada
    // sozinho.
    AGUARDANDO_ESPACO,

    // INKVERSE pacote 160 (item 39 do PDF): baixar so
    // carregando ligado e aparelho fora do carregador;
    // a fila aguarda sem perder o lugar nem o parcial
    // e retoma sozinha ao plugar.
    AGUARDANDO_CARREGADOR,
    CONCLUIDO,
    ERRO,
}

data class DownloadAnimeItem(
    val id: String,
    val fonteId: Long,
    val animeUrl: String,
    val animeTitulo: String,
    val capa: String?,
    val episodioUrl: String,
    val episodioNome: String,
    val episodioNumero: Double,
    val animeId: Long,
    val episodioId: Long,
    val servidor: String,
    val qualidade: Int?,
    val estado: EstadoDownloadAnime,
    val progresso: Float,
    val baixadosBytes: Long,
    val totalBytes: Long,
    val erro: String?,
    val arquivo: String?,
    val legendas: List<Pair<String, String>>,
    val criadoEm: Long,

    // INKVERSE pacote 204 (paridade manga x anime): lugar
    // na fila, separado da data de criacao, pra reordenar
    // e priorizar (mover pro topo/fim) igual a fila do
    // manga. Fila antiga sem o campo le como criadoEm.
    val ordemFila: Long = criadoEm,
)

// INKVERSE pacote 79 (item 34 do PDF de sugestoes): espaco
// que os downloads de um anime ocupam no aparelho, somando
// as pastas reais de cada episodio (video, segmentos HLS,
// parcial e legendas), pra tela de Downloads mostrar do
// maior pro menor e apagar tudo daquele anime de uma vez.
data class EspacoAnimeDownload(
    val fonteId: Long,
    val animeUrl: String,
    val animeTitulo: String,
    val capa: String?,
    val episodios: Int,
    val concluidos: Int,
    val bytes: Long,
    val ids: List<String>,
)

// INKVERSE pacote 80 (item 35 do PDF de sugestoes):
// episodios baixados e ja assistidos, com o espaco que
// ocupam, pra apagar todos de uma vez com confirmacao.
data class BaixadosAssistidos(
    val ids: List<String>,
    val episodios: Int,
    val bytes: Long,
)

// INKVERSE pacote 348: app gerenciador de
// download externo instalado e aceito
// (1DM/ADM, igual ao AniZen), com o nome
// que o aparelho mostra pra ele.
data class GerenciadorExternoDownload(
    val pacote: String,
    val nome: String,
)

// Registro interno: o item público mais o necessário pra baixar
// (link, headers e legendas remotas), tudo persistido junto.
private data class RegistroDownload(
    val item: DownloadAnimeItem,
    val videoUrl: String,
    val headers: Map<String, String>,
    val legendasRemotas: List<Pair<String, String>>,
    val mimeType: String?,
)

// Parada pedida (pausar, cancelar ou aguardar Wi-Fi): não é erro.
private class ParadaDownloadException : Exception()

// Erro já com mensagem pronta em português pra mostrar na tela.
private class ErroDownloadException(mensagem: String) : IOException(mensagem)

object AnimeDownloads {

    private const val PREFS = "inkverse_anime_downloads"
    private const val ARQUIVO_FILA = "inkverse_anime_downloads.json"
    private const val PASTA_DOWNLOADS = "anime-downloads"
    private const val NOME_TRABALHO = "inkverse_anime_downloads"
    private const val CANAL_ID = "anime_downloads_channel"
    internal const val ID_NOTIFICACAO_PROGRESSO = -801
    private const val ID_NOTIFICACAO_CONCLUIDO = -802
    private const val ID_NOTIFICACAO_ERRO = -803
    private const val ID_NOTIFICACAO_PAUSADO = -804

    private val HEADERS_IGNORADOS = setOf(
        "range",
        "content-length",
        "host",
        "accept-encoding",
    )

    // INKVERSE pacote 348: reserva de espaco
    // livre conferida antes de baixar, igual
    // ao AniZen e ao manga daqui
    // (MIN_DISK_SPACE de 200 MB). Abaixo
    // dela a fila aguarda espaco em vez de
    // comecar e encher o aparelho.
    private const val RESERVA_ESPACO_BYTES =
        200L * 1024 * 1024

    // INKVERSE pacote 348: gerenciadores
    // externos aceitos, os mesmos do AniZen.
    private val GERENCIADORES_EXTERNOS = linkedMapOf(
        "idm.internet.download.manager" to "1DM",
        "idm.internet.download.manager.plus" to "1DM+",
        "idm.internet.download.manager.adm.lite" to
            "ADM Lite",
        "com.dv.adm" to "ADM",
    )

    private val trava = Any()
    private val _itens = MutableStateFlow<List<DownloadAnimeItem>>(emptyList())
    val itens: StateFlow<List<DownloadAnimeItem>> = _itens.asStateFlow()

    private var registros: List<RegistroDownload> = emptyList()
    private var carregado = false
    private var limpezaPendente = false

    @Volatile
    private var workerAtivo = false

    // INKVERSE pacote 204: com simultaneos maior que 1,
    // mais de um episodio baixa ao mesmo tempo; quem esta
    // baixando e a chamada de rede de cada um ficam por
    // id, pra pausar/cancelar um sem derrubar os outros.
    private val idsBaixando = mutableSetOf<String>()
    private val chamadasAtuais = mutableMapOf<String, Call>()

    // INKVERSE pacote 204: animes de categoria protegida
    // que estao na fila, pra notificacao nao vazar o
    // titulo. null = ainda nao conferido; com categoria
    // bloqueada e sem conferir, o titulo fica oculto.
    @Volatile
    private var protegidosNaFila: Set<Long>? = null

    @Volatile
    private var clienteDownload: OkHttpClient? = null

    private val cancelados = mutableSetOf<String>()
    private var ultimoAvisoMs = 0L
    private var ultimoSalvamentoMs = 0L

    // INKVERSE pacote 159: medicao do limite de espaco
    // em cache curto, pra nao varrer a pasta de
    // downloads a cada pedaco baixado.
    @Volatile
    private var cacheLimiteEspacoMs = 0L

    @Volatile
    private var cacheLimiteEspacoAtingido = false

    // Carrega a fila uma vez, devolve BAIXANDO pra fila (o app pode
    // ter fechado no meio) e agenda o worker se houver pendentes.
    fun inicializar(context: Context) {
        val app = context.applicationContext
        var agendarDepois = false
        synchronized(trava) {
            if (carregado) return
            carregado = true
            val arquivo = File(app.filesDir, ARQUIVO_FILA)
            if (arquivo.exists()) {
                try {
                    registros = lerFila(arquivo.readText()).map { registro ->
                        if (registro.item.estado == EstadoDownloadAnime.BAIXANDO) {
                            registro.copy(
                                item = registro.item.copy(
                                    estado = estadoAoEnfileirar(app),
                                ),
                            )
                        } else {
                            registro
                        }
                    }
                    limpezaPendente = true
                } catch (e: Exception) {
                    // Fila ilegível: começa vazia sem apagar arquivos.
                    registros = emptyList()
                }
            }
            publicarLocked()
            agendarDepois = registros.any { pendente(it.item) }
        }
        criarCanal(app)
        if (agendarDepois) agendar(app)
    }

    // Devolve null se entrou na fila, senão o erro em português.
    // Duplicado: já baixado ou já na fila devolve erro; pausado ou
    // com erro é reativado com os dados novos do servidor.
    fun enfileirar(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        animeTitulo: String,
        capa: String?,
        episodioUrl: String,
        episodioNome: String,
        episodioNumero: Double,
        animeId: Long,
        episodioId: Long,
        escolhivel: VideoEscolhivel,
        // INKVERSE pacote 348: so o baixar
        // manual de um episodio pode ir pro
        // gerenciador externo; automatico,
        // lote e atualizacoes nunca abrem
        // outro app sozinhos.
        manualExterno: Boolean = false,
    ): String? {
        val app = context.applicationContext
        inicializar(app)
        val video = escolhivel.video
        val url = video.videoUrl.trim()
        when {
            url.isBlank() || url == "null" ->
                return "Este servidor não devolveu um link de vídeo para baixar."
            usaTorrent(escolhivel) ->
                return "Download de torrent não é suportado. " +
                    "Assista online ou escolha outro servidor."
            usaServidorLocal(url) ->
                return "Este servidor usa um servidor local da fonte e " +
                    "não dá para baixar. Assista online ou escolha outro servidor."
            ehDash(url, video.mimeType) ->
                return "Download em DASH (.mpd) ainda não é suportado. " +
                    "Assista online ou escolha outro servidor."
            !url.startsWith("http://", ignoreCase = true) &&
                !url.startsWith("https://", ignoreCase = true) ->
                return "Este link não é de download direto. " +
                    "Assista online ou escolha outro servidor."
        }
        val legendasRemotas = video.subtitleTracks
            .filter { it.url.isNotBlank() && !usaServidorLocal(it.url) }
            .map { it.url.trim() to it.lang }
        // INKVERSE pacote 348: gerenciador
        // externo ligado e baixar manual:
        // manda pro app escolhido e nao entra
        // na fila daqui nem marca baixado.
        if (manualExterno && usarGerenciadorExterno(app)) {
            if (ehHls(url, video.mimeType)) {
                return app.stringResource(
                    MR.strings.ink_gerenciador_externo_hls,
                )
            }
            synchronized(trava) {
                val existente = registros.firstOrNull {
                    it.item.fonteId == fonteId &&
                        it.item.animeUrl == animeUrl &&
                        it.item.episodioUrl == episodioUrl
                }
                if (existente != null) {
                    val item = existente.item
                    val arquivoExiste = item.arquivo
                        ?.let { File(it).exists() } == true
                    when {
                        item.estado ==
                            EstadoDownloadAnime.CONCLUIDO &&
                            arquivoExiste ->
                            return "Este episódio já está baixado."
                        pendente(item) ->
                            return "Este episódio já está na " +
                                "fila de downloads."
                    }
                }
            }
            return enviarGerenciadorExterno348(
                context = app,
                animeTitulo = animeTitulo,
                episodioNome = episodioNome,
                escolhivel = escolhivel,
                url = url,
            )
        }
        val estadoInicial = estadoAoEnfileirar(app)
        val numeroSeguro = episodioNumero.takeIf { it.isFinite() } ?: 0.0
        var reativar: RegistroDownload? = null
        synchronized(trava) {
            val existente = registros.firstOrNull {
                it.item.fonteId == fonteId &&
                    it.item.animeUrl == animeUrl &&
                    it.item.episodioUrl == episodioUrl
            }
            if (existente != null) {
                val item = existente.item
                val arquivoExiste = item.arquivo
                    ?.let { File(it).exists() } == true
                when (item.estado) {
                    EstadoDownloadAnime.CONCLUIDO -> {
                        if (arquivoExiste) {
                            return "Este episódio já está baixado."
                        }
                        reativar = existente
                    }
                    EstadoDownloadAnime.NA_FILA,
                    EstadoDownloadAnime.BAIXANDO,
                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                    -> return "Este episódio já está na fila de downloads."
                    EstadoDownloadAnime.PAUSADO,
                    EstadoDownloadAnime.ERRO,
                    -> reativar = existente
                }
            }
            val anterior = reativar
            if (anterior != null) {
                // Link novo invalida o parcial antigo: recomeça limpo.
                val mesmoLink = anterior.videoUrl == url
                if (!mesmoLink) {
                    pastaItem(app, anterior.item.id).deleteRecursively()
                }
                val item = anterior.item.copy(
                    animeTitulo = animeTitulo,
                    capa = capa ?: anterior.item.capa,
                    episodioNome = episodioNome,
                    episodioNumero = numeroSeguro,
                    animeId = animeId,
                    episodioId = episodioId,
                    servidor = escolhivel.servidor,
                    qualidade = qualidadeDoVideo(video),
                    estado = estadoInicial,
                    progresso = if (mesmoLink) anterior.item.progresso else 0f,
                    baixadosBytes = if (mesmoLink) {
                        anterior.item.baixadosBytes
                    } else {
                        0L
                    },
                    totalBytes = if (mesmoLink) anterior.item.totalBytes else 0L,
                    erro = null,
                    arquivo = if (mesmoLink) anterior.item.arquivo else null,
                    legendas = if (mesmoLink) {
                        anterior.item.legendas
                    } else {
                        emptyList()
                    },
                )
                registros = registros.map {
                    if (it.item.id == item.id) {
                        RegistroDownload(item, url, escolhivel.headers, legendasRemotas, video.mimeType)
                    } else {
                        it
                    }
                }
            } else {
                val item = DownloadAnimeItem(
                    id = UUID.randomUUID().toString(),
                    fonteId = fonteId,
                    animeUrl = animeUrl,
                    animeTitulo = animeTitulo,
                    capa = capa,
                    episodioUrl = episodioUrl,
                    episodioNome = episodioNome,
                    episodioNumero = numeroSeguro,
                    animeId = animeId,
                    episodioId = episodioId,
                    servidor = escolhivel.servidor,
                    qualidade = qualidadeDoVideo(video),
                    estado = estadoInicial,
                    progresso = 0f,
                    baixadosBytes = 0L,
                    totalBytes = 0L,
                    erro = null,
                    arquivo = null,
                    legendas = emptyList(),
                    criadoEm = System.currentTimeMillis(),
                    ordemFila = (
                        registros.maxOfOrNull {
                            it.item.ordemFila
                        } ?: 0L
                        ) + 1L,
                )
                registros = registros + RegistroDownload(
                    item,
                    url,
                    escolhivel.headers,
                    legendasRemotas,
                    video.mimeType,
                )
            }
            publicarLocked()
            salvarLocked(app)
        }
        agendar(app)
        // INKVERSE pacote 159: entrou na fila, mas avisa
        // na hora que o limite de espaco foi atingido e
        // ele so baixa quando liberar espaco.
        if (estadoInicial ==
            EstadoDownloadAnime.AGUARDANDO_ESPACO
        ) {
            // INKVERSE pacote 348: espaco livre
            // abaixo da reserva e limite dos
            // downloads sao motivos diferentes;
            // o aviso diz o motivo de verdade.
            if (espacoLivreInsuficiente(app)) {
                return app.stringResource(
                    MR.strings.ink_espaco_livre_reserva_fila,
                )
            }
            return "Entrou na fila, mas o limite de espaço " +
                "dos downloads foi atingido. Ele só baixa " +
                "quando liberar espaço em Mais, Downloads " +
                "de anime."
        }
        return null
    }

    fun pausar(context: Context, id: String) {
        val app = context.applicationContext
        inicializar(app)
        synchronized(trava) {
            val registro = registros.firstOrNull { it.item.id == id } ?: return
            when (registro.item.estado) {
                EstadoDownloadAnime.BAIXANDO,
                EstadoDownloadAnime.NA_FILA,
                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.PAUSADO)
                }
                else -> return
            }
        }
        cancelarChamada(id)
    }

    fun retomar(context: Context, id: String) {
        val app = context.applicationContext
        inicializar(app)
        synchronized(trava) {
            val registro = registros.firstOrNull { it.item.id == id } ?: return
            when (registro.item.estado) {
                EstadoDownloadAnime.PAUSADO,
                EstadoDownloadAnime.ERRO,
                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = estadoAoEnfileirar(app), erro = null)
                }
                else -> return
            }
        }
        agendar(app)
    }

    // INKVERSE pacote 193 (paridade mangá x anime):
    // pausar, retomar e cancelar a fila toda de uma vez,
    // igual a fila de downloads do mangá. Cancelar tudo
    // nao apaga episodio ja baixado (concluido fica).
    fun pausarTodos(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        val ids = synchronized(trava) {
            registros.map { it.item.id }
        }
        val tinhaPendente = synchronized(trava) {
            registros.any { pendente(it.item) }
        }
        ids.forEach { pausar(app, it) }
        // INKVERSE pacote 204: igual ao manga, pausar a
        // fila mostra a notificacao de pausado com
        // Retomar todos e Cancelar todos.
        if (tinhaPendente) avisarPausado(app)
    }

    fun retomarTodos(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        app.cancelNotification(ID_NOTIFICACAO_PAUSADO)
        val ids = synchronized(trava) {
            registros.map { it.item.id }
        }
        ids.forEach { retomar(app, it) }
    }

    fun cancelarTodos(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        app.cancelNotification(ID_NOTIFICACAO_PAUSADO)
        val ids = synchronized(trava) {
            registros
                .filter {
                    it.item.estado != EstadoDownloadAnime.CONCLUIDO
                }
                .map { it.item.id }
        }
        ids.forEach { cancelar(app, it) }
    }

    // INKVERSE pacote 204 (paridade manga x anime):
    // reordenar a fila igual ao manga - mover o episodio
    // (ou todos os do anime) pro topo ou pro fim. Quem
    // esta baixando ou ja baixou nao se move; a ordem
    // nova fica salva na fila e vale na proxima escolha
    // do worker, sem interromper quem esta baixando.
    fun moverNaFila(context: Context, id: String, paraTopo: Boolean) {
        val app = context.applicationContext
        inicializar(app)
        synchronized(trava) {
            val alvo = registros.firstOrNull { it.item.id == id }
                ?: return
            if (!movivel(alvo.item)) return
            val ordens = registros
                .filter { movivel(it.item) }
                .map { it.item.ordemFila }
            val novaOrdem = if (paraTopo) {
                (ordens.minOrNull() ?: 0L) - 1L
            } else {
                (ordens.maxOrNull() ?: 0L) + 1L
            }
            atualizarLocked(app, id, salvar = true) {
                it.copy(ordemFila = novaOrdem)
            }
        }
    }

    fun moverAnimeNaFila(
        context: Context,
        id: String,
        paraTopo: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        synchronized(trava) {
            val alvo = registros.firstOrNull { it.item.id == id }
                ?: return
            val doAnime = registros
                .filter {
                    movivel(it.item) &&
                        it.item.fonteId == alvo.item.fonteId &&
                        it.item.animeUrl == alvo.item.animeUrl
                }
                .sortedBy { it.item.ordemFila }
            if (doAnime.isEmpty()) return
            val outros = registros
                .filter {
                    movivel(it.item) &&
                        it !in doAnime
                }
                .map { it.item.ordemFila }
            val base = if (paraTopo) {
                (outros.minOrNull() ?: 0L) - doAnime.size
            } else {
                (outros.maxOrNull() ?: 0L) + 1L
            }
            val novasOrdens = doAnime.mapIndexed { indice, registro ->
                registro.item.id to base + indice
            }.toMap()
            registros = registros.map { registro ->
                val novaOrdem = novasOrdens[registro.item.id]
                if (novaOrdem == null) {
                    registro
                } else {
                    registro.copy(
                        item = registro.item.copy(
                            ordemFila = novaOrdem,
                        ),
                    )
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
    }

    private fun movivel(item: DownloadAnimeItem): Boolean {
        return item.estado != EstadoDownloadAnime.BAIXANDO &&
            item.estado != EstadoDownloadAnime.CONCLUIDO
    }

    // INKVERSE pacote 204: quantos episodios baixam ao
    // mesmo tempo, como opcao igual ao manga. Nasce em 1
    // (um por vez, como sempre foi); ele escolhe ate 4.
    // Vale na proxima rodada da fila, sem interromper
    // quem ja esta baixando.
    fun simultaneos(context: Context): Int {
        return prefs(context)
            .getInt("downloads_simultaneos", 1)
            .coerceIn(1, 4)
    }

    fun definirSimultaneos(context: Context, valor: Int) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putInt("downloads_simultaneos", valor.coerceIn(1, 4))
            .apply()
        agendar(app)
    }

    // INKVERSE pacote 204: baixar adiantado com numero a
    // escolha, igual ao manga (0, 1, 2, 3, 5 ou 10
    // episodios seguintes ao assistir). Quem ja tinha o
    // interruptor dos proximos 3 ligado continua com 3;
    // desligado continua 0. Nada nasce ligado.
    fun baixarAdiantadoQuantidade(context: Context): Int {
        val preferencias = prefs(context)
        if (!preferencias.contains("baixar_adiantado_quantidade")) {
            return if (baixarProximos3Automatico(context)) 3 else 0
        }
        return preferencias
            .getInt("baixar_adiantado_quantidade", 0)
            .coerceIn(0, 10)
    }

    fun definirBaixarAdiantadoQuantidade(
        context: Context,
        valor: Int,
    ) {
        prefs(context).edit()
            .putInt(
                "baixar_adiantado_quantidade",
                valor.coerceIn(0, 10),
            )
            .apply()
    }

    // Remove da fila e apaga parcial/arquivo. Se é o que está
    // baixando, o worker apaga a pasta ao interromper a chamada.
    fun cancelar(context: Context, id: String) {
        remover(context.applicationContext, id)
    }

    fun tentarDeNovo(context: Context, id: String) {
        val app = context.applicationContext
        inicializar(app)
        val estado = synchronized(trava) {
            registros.firstOrNull { it.item.id == id }?.item?.estado
        }
        if (estado == EstadoDownloadAnime.ERRO) retomar(app, id)
    }

    // Apaga o episódio baixado (e o registro dele na fila).
    fun apagar(context: Context, id: String) {
        remover(context.applicationContext, id)
    }

    fun itemDe(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        episodioUrl: String,
    ): DownloadAnimeItem? {
        inicializar(context.applicationContext)
        return synchronized(trava) {
            registros.firstOrNull {
                it.item.fonteId == fonteId &&
                    it.item.animeUrl == animeUrl &&
                    it.item.episodioUrl == episodioUrl
            }?.item
        }
    }

    // Só devolve se estiver concluído e o arquivo ainda existir.
    fun baixado(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        episodioUrl: String,
    ): DownloadAnimeItem? {
        val item = itemDe(context, fonteId, animeUrl, episodioUrl) ?: return null
        if (item.estado != EstadoDownloadAnime.CONCLUIDO) return null
        val arquivo = item.arquivo ?: return null
        return item.takeIf { File(arquivo).let { f -> f.exists() && f.length() > 0 } }
    }

    fun somenteWifi(context: Context): Boolean {
        return prefs(context).getBoolean("somente_wifi", true)
    }

    fun definirSomenteWifi(context: Context, valor: Boolean) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit().putBoolean("somente_wifi", valor).apply()
        val semWifi = !emWifiOuCabo(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    valor && semWifi &&
                        item.estado == EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_WIFI
                    valor && semWifi &&
                        item.estado == EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = true
                        EstadoDownloadAnime.AGUARDANDO_WIFI
                    }
                    !valor &&
                        item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(item = item.copy(estado = novoEstado))
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) cancelarTodasChamadas()
        agendar(app)
    }

    // INKVERSE (auditoria 50): limite de velocidade do
    // download em KB/s; 0 = sem limite (padrao).
    fun limiteVelocidadeKbps(context: Context): Int {
        return prefs(context).getInt("limite_velocidade_kbps", 0)
            .takeIf { it in setOf(0, 512, 1024, 2048, 5120) } ?: 0
    }

    fun definirLimiteVelocidadeKbps(context: Context, valor: Int) {
        prefs(context).edit()
            .putInt("limite_velocidade_kbps", valor)
            .apply()
    }

    fun apagarDepoisAssistir(context: Context): Boolean {
        return prefs(context).getBoolean("apagar_depois_assistir", false)
    }

    fun definirApagarDepoisAssistir(context: Context, valor: Boolean) {
        prefs(context).edit().putBoolean("apagar_depois_assistir", valor).apply()
    }

    // INKVERSE pacote 198 (paridade manga x anime):
    // baixar episodio novo automaticamente, igual ao
    // "baixar capitulos novos" do manga. Nasce
    // DESLIGADO (biblioteca gigante); categorias
    // incluir/excluir e teto por rodada guardados aqui,
    // no mesmo arquivo de preferencias dos downloads
    // (vai no backup do pacote 197).
    fun baixarNovosAutomatico(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_novos_automatico", false)
    }

    fun definirBaixarNovosAutomatico(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("baixar_novos_automatico", valor)
            .apply()
    }

    fun baixarNovosSoNaoAssistidos(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_novos_so_nao_assistidos", true)
    }

    fun definirBaixarNovosSoNaoAssistidos(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("baixar_novos_so_nao_assistidos", valor)
            .apply()
    }

    fun baixarNovosTeto(context: Context): Int {
        return prefs(context).getInt("baixar_novos_teto", 10)
            .takeIf { it in setOf(5, 10, 20, 50) } ?: 10
    }

    fun definirBaixarNovosTeto(context: Context, valor: Int) {
        prefs(context).edit()
            .putInt("baixar_novos_teto", valor)
            .apply()
    }

    private fun conjuntoLongs(
        context: Context,
        chave: String,
    ): Set<Long> {
        return prefs(context).getStringSet(chave, emptySet())
            .orEmpty()
            .mapNotNull { it.toLongOrNull() }
            .toSet()
    }

    private fun definirConjuntoLongs(
        context: Context,
        chave: String,
        valor: Set<Long>,
    ) {
        prefs(context).edit()
            .putStringSet(chave, valor.map { it.toString() }.toSet())
            .apply()
    }

    fun baixarNovosCategoriasIncluir(
        context: Context,
    ): Set<Long> {
        return conjuntoLongs(
            context,
            "baixar_novos_categorias_incluir",
        )
    }

    fun definirBaixarNovosCategoriasIncluir(
        context: Context,
        valor: Set<Long>,
    ) {
        definirConjuntoLongs(
            context,
            "baixar_novos_categorias_incluir",
            valor,
        )
    }

    fun baixarNovosCategoriasExcluir(
        context: Context,
    ): Set<Long> {
        return conjuntoLongs(
            context,
            "baixar_novos_categorias_excluir",
        )
    }

    fun definirBaixarNovosCategoriasExcluir(
        context: Context,
        valor: Set<Long>,
    ) {
        definirConjuntoLongs(
            context,
            "baixar_novos_categorias_excluir",
            valor,
        )
    }

    // INKVERSE pacote 198: quantos dos ultimos
    // assistidos ficam no aparelho ao apagar depois de
    // assistir (0 = apaga o que acabou, como antes).
    fun manterUltimosAssistidos(context: Context): Int {
        return prefs(context)
            .getInt("manter_ultimos_assistidos", 0)
            .takeIf { it in setOf(0, 1, 2, 3, 5) } ?: 0
    }

    fun definirManterUltimosAssistidos(
        context: Context,
        valor: Int,
    ) {
        prefs(context).edit()
            .putInt("manter_ultimos_assistidos", valor)
            .apply()
    }

    fun apagarCategoriasProtegidas(
        context: Context,
    ): Set<Long> {
        return conjuntoLongs(
            context,
            "apagar_categorias_protegidas",
        )
    }

    fun definirApagarCategoriasProtegidas(
        context: Context,
        valor: Set<Long>,
    ) {
        definirConjuntoLongs(
            context,
            "apagar_categorias_protegidas",
            valor,
        )
    }

    fun apagarPastasProtegidas(context: Context): Set<Long> {
        return conjuntoLongs(context, "apagar_pastas_protegidas")
    }

    // INKVERSE pacote 294: automacao por obra,
    // ideia do Moku (Apache 2.0, codigo
    // proprio). Conjunto de animes em que ele
    // ligou baixar os proximos episodios so
    // daquele anime, nos detalhes. Nasce vazio:
    // nenhum anime baixa sozinho sem ele ligar.
    fun automacaoBaixarAnime(
        context: Context,
        animeId: Long,
    ): Boolean {
        if (animeId <= 0) return false
        return animeId in conjuntoLongs(
            context,
            "automacao_baixar_animes",
        )
    }

    fun definirAutomacaoBaixarAnime(
        context: Context,
        animeId: Long,
        ligado: Boolean,
    ) {
        if (animeId <= 0) return
        val atuais = conjuntoLongs(
            context,
            "automacao_baixar_animes",
        )
        definirConjuntoLongs(
            context,
            "automacao_baixar_animes",
            if (ligado) atuais + animeId else atuais - animeId,
        )
    }

    fun definirApagarPastasProtegidas(
        context: Context,
        valor: Set<Long>,
    ) {
        definirConjuntoLongs(
            context,
            "apagar_pastas_protegidas",
            valor,
        )
    }

    // INKVERSE pacote 157 (item 36 do PDF): baixar
    // automaticamente os proximos 3 episodios ao assistir.
    // Nasce desligado; quem liga e ele, nas opcoes de
    // Downloads de anime.
    fun baixarProximos3Automatico(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_proximos_3_automatico", false)
    }

    fun definirBaixarProximos3Automatico(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("baixar_proximos_3_automatico", valor)
            .apply()
    }

    // O automatico so resolve servidor e enfileira quando
    // pode baixar agora: com "so no Wi-Fi" ligado e sem
    // Wi-Fi, nada sai do aparelho (nem a busca de servidor
    // gasta dados moveis).
    fun podeBaixarAutomaticoAgora(context: Context): Boolean {
        // INKVERSE pacote 159: com o limite de espaco
        // atingido, o automatico tambem nao resolve
        // servidor nem enfileira.
        // INKVERSE pacote 160: com "baixar so
        // carregando" ligado e fora do carregador, o
        // automatico tambem nao resolve servidor nem
        // enfileira.
        // INKVERSE pacote 198: fora da janela da
        // madrugada o automatico tambem nao resolve
        // servidor nem enfileira.
        return dentroDaJanela(context) &&
            (
                !somenteWifi(context) ||
                    emWifiOuCabo(context)
                ) &&
            !espacoAguardando(context) &&
            (
                !baixarSoCarregando(context) ||
                    carregando(context)
                )
    }

    // INKVERSE pacote 158 (item 37 do PDF): agendar
    // downloads pra madrugada. Nasce desligado; ligado,
    // a fila so baixa dentro da janela configurada
    // (padrao 2h-7h, janela que cruza a meia-noite vale
    // igual) e fora dela aguarda sem perder o lugar.
    fun agendarMadrugada(context: Context): Boolean {
        return prefs(context)
            .getBoolean("agendar_madrugada", false)
    }

    fun janelaInicioHora(context: Context): Int {
        return prefs(context)
            .getInt("janela_inicio_hora", 2).coerceIn(0, 23)
    }

    fun janelaFimHora(context: Context): Int {
        return prefs(context)
            .getInt("janela_fim_hora", 7).coerceIn(0, 23)
    }

    fun definirAgendarMadrugada(
        context: Context,
        valor: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putBoolean("agendar_madrugada", valor)
            .apply()
        reaplicarJanela(app)
    }

    fun definirJanelaMadrugada(
        context: Context,
        inicioHora: Int,
        fimHora: Int,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putInt("janela_inicio_hora", inicioHora.coerceIn(0, 23))
            .putInt("janela_fim_hora", fimHora.coerceIn(0, 23))
            .apply()
        reaplicarJanela(app)
    }

    // Dentro da janela (ou agendamento desligado): pode
    // baixar. Inicio igual ao fim = janela o dia todo.
    fun dentroDaJanela(context: Context): Boolean {
        if (!agendarMadrugada(context)) return true
        val inicio = janelaInicioHora(context)
        val fim = janelaFimHora(context)
        if (inicio == fim) return true
        val hora = Calendar.getInstance()
            .get(Calendar.HOUR_OF_DAY)
        return if (inicio < fim) {
            hora in inicio until fim
        } else {
            hora >= inicio || hora < fim
        }
    }

    // Minutos ate a janela abrir de novo; 0 se ja esta
    // dentro dela ou o agendamento esta desligado.
    private fun minutosAteJanela(context: Context): Long {
        if (dentroDaJanela(context)) return 0L
        val agora = Calendar.getInstance()
        val minutosAgora = agora.get(Calendar.HOUR_OF_DAY) * 60 +
            agora.get(Calendar.MINUTE)
        val minutosInicio = janelaInicioHora(context) * 60
        val diferenca = (minutosInicio - minutosAgora + 1440) % 1440
        return if (diferenca == 0) 1440L else diferenca.toLong()
    }

    // Ligou/desligou ou mudou a janela: recoloca cada
    // item pendente no estado certo na hora, sem perder
    // fila nem parcial, e reagenda o worker.
    private fun reaplicarJanela(context: Context) {
        val app = context.applicationContext
        val dentro = dentroDaJanela(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    !dentro &&
                        item.estado == EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_HORARIO
                    !dentro &&
                        item.estado == EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = true
                        EstadoDownloadAnime.AGUARDANDO_HORARIO
                    }
                    dentro &&
                        item.estado ==
                        EstadoDownloadAnime.AGUARDANDO_HORARIO ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(item = item.copy(estado = novoEstado))
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) cancelarTodasChamadas()
        agendar(app)
    }

    // INKVERSE pacote 159 (item 38 do PDF): limite de
    // espaco dos downloads em GB. Nasce sem limite
    // (0); com limite, ao atingir ou passar dele os
    // novos downloads aguardam ate liberar espaco e
    // nada e apagado sozinho.
    fun limiteEspacoGb(context: Context): Int {
        return prefs(context).getInt("limite_espaco_gb", 0)
            .takeIf {
                it in setOf(0, 1, 2, 5, 10, 20, 50, 100)
            } ?: 0
    }

    fun definirLimiteEspacoGb(context: Context, valor: Int) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putInt("limite_espaco_gb", valor)
            .apply()
        invalidarCacheLimiteEspaco()
        // Fora da thread da tela: medir o espaco varre
        // a pasta de downloads.
        Thread { reaplicarLimiteEspaco(app) }.start()
    }

    fun limiteEspacoBytes(context: Context): Long {
        return limiteEspacoGb(context).toLong() *
            1024L * 1024L * 1024L
    }

    fun limiteEspacoAtingido(context: Context): Boolean {
        val limite = limiteEspacoBytes(context)
        if (limite <= 0L) return false
        val agora = System.currentTimeMillis()
        if (agora - cacheLimiteEspacoMs < 10_000L) {
            return cacheLimiteEspacoAtingido
        }
        val atingido = espacoUsadoBytes(context) >= limite
        cacheLimiteEspacoMs = agora
        cacheLimiteEspacoAtingido = atingido
        return atingido
    }

    private fun invalidarCacheLimiteEspaco() {
        cacheLimiteEspacoMs = 0L
    }

    // Mudou o limite, apagou download ou abriu a tela:
    // recoloca cada pendente no estado certo na hora,
    // sem perder fila nem parcial, e reagenda o worker.
    fun reaplicarLimiteEspaco(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        val atingido = espacoAguardando(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    atingido &&
                        item.estado ==
                        EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_ESPACO
                    atingido &&
                        item.estado ==
                        EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = true
                        EstadoDownloadAnime.AGUARDANDO_ESPACO
                    }
                    !atingido &&
                        item.estado ==
                        EstadoDownloadAnime.AGUARDANDO_ESPACO ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(
                        item = item.copy(estado = novoEstado),
                    )
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) cancelarTodasChamadas()
        agendar(app)
    }

    // INKVERSE pacote 160 (item 39 do PDF): baixar so
    // carregando. Nasce desligado; ligado, a fila so
    // baixa com o aparelho no carregador e fora disso
    // aguarda sem perder o lugar nem o parcial. A
    // restricao de carregamento do WorkManager acorda
    // a fila sozinha ao plugar, mesmo com o app
    // fechado, sem permissao nova.
    fun baixarSoCarregando(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_so_carregando", false)
    }

    fun definirBaixarSoCarregando(
        context: Context,
        valor: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putBoolean("baixar_so_carregando", valor)
            .apply()
        reaplicarCarregando(app)
    }

    // INKVERSE pacote 348: gerenciador de
    // download externo igual ao AniZen.
    // Nasce desligado; ligado, so o baixar
    // manual de um episodio vai pro app
    // escolhido, com o link e os cabecalhos
    // que o servidor pede. Nao marca como
    // baixado aqui e a legenda nao vai
    // junto, porque quem baixa e o outro
    // app, na pasta dele.
    fun usarGerenciadorExterno(context: Context): Boolean {
        return prefs(context)
            .getBoolean("usar_gerenciador_externo", false)
    }

    fun definirUsarGerenciadorExterno(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("usar_gerenciador_externo", valor)
            .apply()
    }

    fun pacoteGerenciadorExterno(context: Context): String {
        return prefs(context)
            .getString("pacote_gerenciador_externo", "")
            .orEmpty()
            .takeIf { it in GERENCIADORES_EXTERNOS }
            .orEmpty()
    }

    fun definirPacoteGerenciadorExterno(
        context: Context,
        pacote: String,
    ) {
        prefs(context).edit()
            .putString(
                "pacote_gerenciador_externo",
                pacote.takeIf { it in GERENCIADORES_EXTERNOS }
                    .orEmpty(),
            )
            .apply()
    }

    fun gerenciadoresExternosInstalados(
        context: Context,
    ): List<GerenciadorExternoDownload> {
        val gerenciador = context.applicationContext
            .packageManager
        return GERENCIADORES_EXTERNOS.mapNotNull { (pacote, nomePadrao) ->
            try {
                val info = gerenciador.getPackageInfo(pacote, 0)
                val nome = info.applicationInfo?.let { app ->
                    gerenciador.getApplicationLabel(app)
                        .toString()
                } ?: nomePadrao
                GerenciadorExternoDownload(pacote, nome)
            } catch (e: Exception) {
                null
            }
        }
    }

    private fun enviarGerenciadorExterno348(
        context: Context,
        animeTitulo: String,
        episodioNome: String,
        escolhivel: VideoEscolhivel,
        url: String,
    ): String {
        val instalados = gerenciadoresExternosInstalados(context)
        val escolhido = pacoteGerenciadorExterno(context)
        val alvo = instalados.firstOrNull {
            it.pacote == escolhido
        } ?: instalados.firstOrNull()
            ?: return context.stringResource(
                MR.strings.ink_gerenciador_externo_nenhum_app,
            )
        val extensao = extensaoVideo(
            url,
            escolhivel.video.mimeType,
        )
        val nomeBase = listOf(animeTitulo, episodioNome)
            .filter { it.isNotBlank() }
            .joinToString(" - ")
            .filter {
                it.isLetterOrDigit() || it in " ._-()"
            }
            .trim()
            .take(120)
            .ifBlank { "episodio" }
        val nomeArquivo = "$nomeBase.$extensao"
        val cabecalhos = escolhivel.headers.filterKeys {
            it.lowercase() !in HEADERS_IGNORADOS
        }
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(Uri.parse(url), "video/*")
            setPackage(alvo.pacote)
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            putExtra("title", nomeBase)
            putExtra("filename", nomeArquivo)
            putExtra("extra_filename", nomeArquivo)
            if (alvo.pacote.startsWith("com.dv.adm")) {
                val pacoteCabecalhos = Bundle()
                cabecalhos.forEach { (nome, valor) ->
                    pacoteCabecalhos.putString(
                        nome,
                        valor.replace("http", "h_ttp"),
                    )
                }
                putExtra(
                    "com.dv.get.ACTION_LIST_ADD",
                    "$url<info>$nomeArquivo",
                )
                putExtra(
                    "android.media.intent.extra.HTTP_HEADERS",
                    pacoteCabecalhos,
                )
            } else {
                val pacoteCabecalhos = Bundle()
                cabecalhos.forEach { (nome, valor) ->
                    pacoteCabecalhos.putString(nome, valor)
                }
                putExtra("extra_headers", pacoteCabecalhos)
                putExtra(
                    "android.media.intent.extra.HTTP_HEADERS",
                    pacoteCabecalhos,
                )
                putExtra(
                    "headers",
                    cabecalhos.map { (nome, valor) ->
                        "$nome: $valor"
                    }.toTypedArray(),
                )
            }
        }
        // Igual ao AniZen: procura a tela de
        // adicionar download do app pra nao
        // cair no seletor generico.
        runCatching {
            val opcoes = context.packageManager
                .queryIntentActivities(
                    intent,
                    PackageManager.MATCH_DEFAULT_ONLY,
                )
            val melhor = opcoes.firstOrNull {
                it.activityInfo.name.contains(
                    "Editor",
                    ignoreCase = true,
                )
            } ?: opcoes.firstOrNull {
                it.activityInfo.name.contains(
                    "Add",
                    ignoreCase = true,
                )
            } ?: opcoes.firstOrNull {
                it.activityInfo.name.contains(
                    "Download",
                    ignoreCase = true,
                )
            } ?: opcoes.firstOrNull()
            if (melhor != null) {
                intent.component = ComponentName(
                    melhor.activityInfo.packageName,
                    melhor.activityInfo.name,
                )
            }
        }
        val abriu = try {
            context.startActivity(intent)
            true
        } catch (e: Exception) {
            intent.component = null
            try {
                context.startActivity(intent)
                true
            } catch (e2: Exception) {
                false
            }
        }
        return if (abriu) {
            context.stringResource(
                MR.strings.ink_gerenciador_externo_enviado,
            )
        } else {
            context.stringResource(
                MR.strings.ink_gerenciador_externo_falhou,
            )
        }
    }

    // INKVERSE pacote 348: legenda junto do
    // episodio no download interno, como ja
    // era, agora ligavel. Ligada por padrao
    // pra nao mudar quem ja baixava com
    // legenda; desligada, so o video baixa.
    fun baixarLegendasJunto(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_legendas_junto", true)
    }

    fun definirBaixarLegendasJunto(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("baixar_legendas_junto", valor)
            .apply()
    }

    // INKVERSE pacote 348: espaco livre
    // abaixo do necessario mais a reserva
    // de 200 MB. Sem leitura do aparelho,
    // nao trava o download.
    fun espacoLivreInsuficiente(
        context: Context,
        necessarioBytes: Long = 0L,
    ): Boolean {
        return try {
            val livre = StatFs(
                pastaBase(context.applicationContext)
                    .absolutePath,
            ).availableBytes
            livre < necessarioBytes + RESERVA_ESPACO_BYTES
        } catch (e: Exception) {
            false
        }
    }

    // Limite dos downloads ou espaco livre
    // abaixo da reserva: nos dois casos a
    // fila aguarda espaco, sem apagar nada.
    private fun espacoAguardando(context: Context): Boolean {
        return limiteEspacoAtingido(context) ||
            espacoLivreInsuficiente(context)
    }

    // Plugado (tomada, USB ou sem fio) ou carregando/
    // cheio no carregador, lido do broadcast sticky da
    // bateria. Sem leitura, nao trava a fila: a
    // restricao do WorkManager continua valendo quando
    // a opcao esta ligada.
    fun carregando(context: Context): Boolean {
        return try {
            val bateria = context.applicationContext
                .registerReceiver(
                    null,
                    IntentFilter(Intent.ACTION_BATTERY_CHANGED),
                ) ?: return true
            val plugado = bateria.getIntExtra(
                BatteryManager.EXTRA_PLUGGED,
                0,
            )
            val status = bateria.getIntExtra(
                BatteryManager.EXTRA_STATUS,
                -1,
            )
            plugado != 0 ||
                status == BatteryManager.BATTERY_STATUS_CHARGING ||
                status == BatteryManager.BATTERY_STATUS_FULL
        } catch (e: Exception) {
            true
        }
    }

    // Ligou/desligou, plugou ou abriu a tela: recoloca
    // cada pendente no estado certo na hora, sem
    // perder fila nem parcial, e reagenda o worker.
    fun reaplicarCarregando(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        val aguardar = baixarSoCarregando(app) &&
            !carregando(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    aguardar &&
                        item.estado ==
                        EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR
                    aguardar &&
                        item.estado ==
                        EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = true
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR
                    }
                    !aguardar &&
                        item.estado ==
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(
                        item = item.copy(estado = novoEstado),
                    )
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) cancelarTodasChamadas()
        agendar(app)
    }

    // Chamado quando o episódio é marcado assistido: só apaga se a
    // preferência estiver ligada e houver download concluído dele.
    fun apagarSeAssistido(context: Context, episodioId: Long) {
        val app = context.applicationContext
        if (episodioId <= 0 || !apagarDepoisAssistir(app)) return
        inicializar(app)
        val ids = synchronized(trava) {
            registros.filter {
                it.item.episodioId == episodioId &&
                    it.item.estado == EstadoDownloadAnime.CONCLUIDO
            }.map { it.item.id }
        }
        ids.forEach { apagar(app, it) }
    }

    // INKVERSE pacote 198: download concluido de um
    // episodio, pro apagar mantendo os ultimos N.
    fun downloadConcluidoPorEpisodio(
        context: Context,
        episodioId: Long,
    ): DownloadAnimeItem? {
        val app = context.applicationContext
        if (episodioId <= 0) return null
        inicializar(app)
        return synchronized(trava) {
            registros.firstOrNull {
                it.item.episodioId == episodioId &&
                    it.item.estado == EstadoDownloadAnime.CONCLUIDO
            }?.item
        }
    }

    fun espacoLivreBytes(context: Context): Long {
        return try {
            StatFs(pastaBase(context.applicationContext).absolutePath)
                .availableBytes
        } catch (e: Exception) {
            0L
        }
    }

    fun espacoUsadoBytes(context: Context): Long {
        val base = pastaBase(context.applicationContext)
        if (!base.exists()) return 0L
        return base.walkTopDown().filter { it.isFile }.sumOf { it.length() }
    }

    // INKVERSE pacote 79: espaco por anime, do maior pro
    // menor. Soma a pasta real de cada download da fila
    // (inclui parcial e segmentos), agrupado por fonte +
    // anime. Quem chama roda fora da thread da tela; anime
    // so na fila, sem byte no aparelho, nao entra na lista.
    fun espacoPorAnime(context: Context): List<EspacoAnimeDownload> {
        val app = context.applicationContext
        inicializar(app)
        val itens = synchronized(trava) {
            registros.map { it.item }
        }
        return itens
            .groupBy { item ->
                item.fonteId to item.animeUrl.ifBlank { item.animeTitulo }
            }
            .mapNotNull { (_, doAnime) ->
                val bytes = doAnime.sumOf { item ->
                    val pasta = pastaItem(app, item.id)
                    val noDisco = runCatching {
                        if (pasta.exists()) {
                            pasta.walkTopDown()
                                .filter { it.isFile }
                                .sumOf { arquivo ->
                                    runCatching { arquivo.length() }
                                        .getOrDefault(0L)
                                }
                        } else {
                            0L
                        }
                    }.getOrDefault(0L)
                    noDisco
                }
                if (bytes <= 0) {
                    null
                } else {
                    val primeiro = doAnime.first()
                    EspacoAnimeDownload(
                        fonteId = primeiro.fonteId,
                        animeUrl = primeiro.animeUrl,
                        animeTitulo = primeiro.animeTitulo,
                        capa = doAnime.firstNotNullOfOrNull {
                            it.capa?.takeIf { capa -> capa.isNotBlank() }
                        },
                        episodios = doAnime.size,
                        concluidos = doAnime.count {
                            it.estado == EstadoDownloadAnime.CONCLUIDO
                        },
                        bytes = bytes,
                        ids = doAnime.map { it.id },
                    )
                }
            }
            .sortedWith(
                compareByDescending<EspacoAnimeDownload> { it.bytes }
                    .thenBy { it.animeTitulo.lowercase() },
            )
    }

    // INKVERSE pacote 80: downloads concluidos cujo
    // episodio ja foi assistido, com o espaco somado das
    // pastas reais. Quem chama roda fora da thread da
    // tela e so apaga depois da confirmacao dele, pelo
    // apagarDownloads que ja existe. Apagar depois de
    // assistir continua como opcao separada, igual.
    fun baixadosAssistidos(
        context: Context,
        assistidos: Set<Long>,
    ): BaixadosAssistidos {
        val app = context.applicationContext
        inicializar(app)
        if (assistidos.isEmpty()) {
            return BaixadosAssistidos(emptyList(), 0, 0L)
        }
        val itens = synchronized(trava) {
            registros.map { it.item }
        }.filter { item ->
            item.estado == EstadoDownloadAnime.CONCLUIDO &&
                item.episodioId in assistidos
        }
        val bytes = itens.sumOf { item ->
            val pasta = pastaItem(app, item.id)
            runCatching {
                if (pasta.exists()) {
                    pasta.walkTopDown()
                        .filter { it.isFile }
                        .sumOf { arquivo ->
                            runCatching { arquivo.length() }
                                .getOrDefault(0L)
                        }
                } else {
                    0L
                }
            }.getOrDefault(0L)
        }
        return BaixadosAssistidos(
            ids = itens.map { it.id },
            episodios = itens.size,
            bytes = bytes,
        )
    }

    // INKVERSE pacote 79: apaga todos os downloads listados
    // (os de um anime, na tela de espaco por anime), incluindo
    // fila, parcial e o que estiver baixando, pelo mesmo
    // caminho do apagar individual.
    fun apagarDownloads(context: Context, ids: List<String>) {
        val app = context.applicationContext
        ids.forEach { id -> remover(app, id) }
    }

    // ---- Worker ----

    internal fun notificacaoProgresso(context: Context): Notification {
        val app = context.applicationContext
        criarCanal(app)
        val baixando = synchronized(trava) {
            registros
                .filter {
                    it.item.estado == EstadoDownloadAnime.BAIXANDO
                }
                .sortedBy { it.item.ordemFila }
                .map { it.item }
        }
        val atual = baixando.firstOrNull()
        // INKVERSE pacote 204: com ocultar conteudo das
        // notificacoes ligado, no modo anonimo ou com
        // anime de categoria protegida baixando, nenhum
        // titulo aparece, igual ao manga.
        val ocultar = atual == null || ocultarTitulo(app, atual)
        return app.notificationBuilder(CANAL_ID) {
            setSmallIcon(android.R.drawable.stat_sys_download)
            setContentTitle(
                if (ocultar) {
                    "Downloads de anime"
                } else {
                    atual?.animeTitulo ?: "Downloads de anime"
                },
            )
            setContentText(
                when {
                    atual == null -> "Preparando download..."
                    ocultar && baixando.size > 1 ->
                        baixando.size.toString() +
                            " episódios baixando"
                    ocultar -> "Baixando episódio..."
                    baixando.size > 1 ->
                        textoProgresso(atual) + " • +" +
                            (baixando.size - 1).toString() +
                            " baixando junto"
                    else -> textoProgresso(atual)
                },
            )
            val progresso = atual?.progresso ?: 0f
            setProgress(100, (progresso * 100).toInt(), progresso <= 0f)
            setOngoing(true)
            setOnlyAlertOnce(true)
            intencaoAbrirApp(app)?.let { setContentIntent(it) }
            // INKVERSE pacote 204: acao de pausar na
            // notificacao de progresso, igual ao manga.
            addAction(
                android.R.drawable.ic_media_pause,
                app.stringResource(MR.strings.ink_pausar_todos),
                NotificationReceiver
                    .pausarDownloadsAnimePendingBroadcast(app),
            )
        }.build()
    }

    // INKVERSE pacote 204: o titulo so aparece na
    // notificacao se o ocultar conteudo do manga estiver
    // desligado, fora do modo anonimo e com o anime fora
    // de categoria protegida. Sem a conferencia de
    // protegidos pronta e com categoria bloqueada, o
    // titulo fica oculto por seguranca.
    private fun ocultarTitulo(
        context: Context,
        item: DownloadAnimeItem,
    ): Boolean {
        if (modoAnonimoAtivo(context)) return true
        val ocultar = runCatching {
            context.appGraph.securityPreferences
                .hideNotificationContent.get()
        }.getOrDefault(false)
        if (ocultar) return true
        if (categoriasBloqueadas(context).isEmpty()) return false
        val protegidos = protegidosNaFila ?: return true
        return item.animeId in protegidos
    }

    // Confere quais animes da fila sao de categoria
    // protegida, fora da thread da tela, pra notificacao
    // nao vazar titulo. Chamado no comeco da rodada.
    private suspend fun atualizarProtegidosNaFila(context: Context) {
        val bloqueadas = categoriasBloqueadas(context)
        if (bloqueadas.isEmpty()) {
            protegidosNaFila = emptySet()
            return
        }
        val animeIds = synchronized(trava) {
            registros.map { it.item.animeId }.distinct()
        }
        val protegidos = mutableSetOf<Long>()
        for (animeId in animeIds) {
            val categorias = runCatching {
                AnimeBanco.categoriasDoAnime(context, animeId)
            }.getOrDefault(emptySet())
            if (categorias.any { it in bloqueadas }) {
                protegidos += animeId
            }
        }
        protegidosNaFila = protegidos
    }

    private fun cancelarChamada(id: String) {
        val chamada = synchronized(trava) { chamadasAtuais[id] }
        chamada?.cancel()
    }

    private fun cancelarTodasChamadas() {
        val chamadas = synchronized(trava) {
            chamadasAtuais.values.toList()
        }
        chamadas.forEach { it.cancel() }
    }

    // Processa a fila um por vez até acabar ou aguardar Wi-Fi.
    internal suspend fun processarFila(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        workerAtivo = true
        try {
            withContext(Dispatchers.IO) {
                limparOrfaos(app)
                atualizarProtegidosNaFila(app)
                while (true) {
                    currentCoroutineContext().ensureActive()
                    // INKVERSE pacote 204: a fila anda na
                    // ordem escolhida (ordemFila) e baixa
                    // ate o numero de simultaneos de uma
                    // vez. As travas abaixo (janela, Wi-Fi,
                    // espaco e carregador) valem pro lote
                    // inteiro, igual valiam pra um so.
                    val lote = synchronized(trava) {
                        registros
                            .filter { pendente(it.item) }
                            .sortedWith(
                                compareBy<RegistroDownload> {
                                    it.item.ordemFila
                                }.thenBy { it.item.criadoEm },
                            )
                            .take(simultaneos(app))
                    }
                    if (lote.isEmpty()) break
                    if (!dentroDaJanela(app)) {
                        synchronized(trava) {
                            registros = registros.map { registro ->
                                if (pendente(registro.item)) {
                                    registro.copy(
                                        item = registro.item.copy(
                                            estado =
                                            EstadoDownloadAnime
                                                .AGUARDANDO_HORARIO,
                                        ),
                                    )
                                } else {
                                    registro
                                }
                            }
                            publicarLocked()
                            salvarLocked(app)
                        }
                        break
                    }
                    if (somenteWifi(app) && !emWifiOuCabo(app)) {
                        synchronized(trava) {
                            registros = registros.map { registro ->
                                if (pendente(registro.item)) {
                                    registro.copy(
                                        item = registro.item.copy(
                                            estado =
                                            EstadoDownloadAnime.AGUARDANDO_WIFI,
                                        ),
                                    )
                                } else {
                                    registro
                                }
                            }
                            publicarLocked()
                            salvarLocked(app)
                        }
                        break
                    }
                    // INKVERSE pacote 159: limite de
                    // espaco atingido pausa a fila sem
                    // apagar nada; liberar espaco
                    // recoloca quem aguardava na fila.
                    reaplicarLimiteEspaco(app)
                    if (espacoAguardando(app)) {
                        break
                    }
                    // INKVERSE pacote 160: fora do
                    // carregador a fila aguarda; a
                    // restricao do WorkManager retoma
                    // sozinha ao plugar.
                    if (baixarSoCarregando(app) &&
                        !carregando(app)
                    ) {
                        synchronized(trava) {
                            registros = registros.map { registro ->
                                if (pendente(registro.item)) {
                                    registro.copy(
                                        item = registro.item.copy(
                                            estado =
                                            EstadoDownloadAnime
                                                .AGUARDANDO_CARREGADOR,
                                        ),
                                    )
                                } else {
                                    registro
                                }
                            }
                            publicarLocked()
                            salvarLocked(app)
                        }
                        break
                    }
                    coroutineScope {
                        lote.map { registro ->
                            async { baixarUm(app, registro) }
                        }.awaitAll()
                    }
                }
            }
        } finally {
            workerAtivo = false
            synchronized(trava) {
                idsBaixando.clear()
                chamadasAtuais.clear()
            }
            val restantes = synchronized(trava) {
                registros.filter { pendente(it.item) }
            }
            val baixandoOuNaFila = restantes.any {
                it.item.estado != EstadoDownloadAnime.AGUARDANDO_WIFI &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_HORARIO &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_ESPACO &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_CARREGADOR
            }
            if (!baixandoOuNaFila) {
                app.cancelNotification(ID_NOTIFICACAO_PROGRESSO)
            }
            // Reagenda: cobre aguardando Wi-Fi (com constraint
            // UNMETERED) e item enfileirado bem no fim do worker.
            if (restantes.isNotEmpty()) agendar(app)
        }
    }

    private suspend fun baixarUm(context: Context, registro: RegistroDownload) {
        val id = registro.item.id
        // INKVERSE pacote 348: confere o
        // espaco antes de comecar; abaixo da
        // reserva aguarda espaco sem gastar
        // rede nem apagar parcial.
        if (espacoLivreInsuficiente(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            return
        }
        synchronized(trava) { idsBaixando += id }
        synchronized(trava) {
            atualizarLocked(context, id, salvar = true) {
                it.copy(estado = EstadoDownloadAnime.BAIXANDO, erro = null)
            }
        }
        avisarProgresso(context, forcar = true)
        try {
            val arquivo = if (ehHls(registro.videoUrl, registro.mimeType)) {
                baixarHls(context, registro)
            } else {
                baixarDireto(context, registro)
            }
            verificarParada(context, id)
            val legendas = baixarLegendas(context, registro)
            verificarParada(context, id)
            val tamanho = tamanhoBaixado(context, registro, arquivo)
            var concluiu = false
            synchronized(trava) {
                val atual = registros.firstOrNull { it.item.id == id }
                if (atual != null &&
                    atual.item.estado == EstadoDownloadAnime.BAIXANDO
                ) {
                    atualizarLocked(context, id, salvar = true) {
                        it.copy(
                            estado = EstadoDownloadAnime.CONCLUIDO,
                            progresso = 1f,
                            baixadosBytes = tamanho,
                            totalBytes = tamanho,
                            erro = null,
                            arquivo = arquivo.absolutePath,
                            legendas = legendas,
                        )
                    }
                    concluiu = true
                }
            }
            if (concluiu) {
                avisarConcluido(context, registro.item)
            } else {
                throw ParadaDownloadException()
            }
        } catch (e: ParadaDownloadException) {
            // Pausado, cancelado ou aguardando Wi-Fi: estado já
            // foi ajustado por quem pediu a parada.
        } catch (e: CancellationException) {
            synchronized(trava) {
                val atual = registros.firstOrNull { it.item.id == id }
                if (atual?.item?.estado == EstadoDownloadAnime.BAIXANDO) {
                    atualizarLocked(context, id, salvar = true) {
                        it.copy(estado = EstadoDownloadAnime.NA_FILA)
                    }
                }
            }
            throw e
        } catch (e: Exception) {
            val estadoAtual = synchronized(trava) {
                registros.firstOrNull { it.item.id == id }?.item?.estado
            }
            if (estadoAtual == EstadoDownloadAnime.BAIXANDO) {
                val mensagem = mensagemErro(e)
                synchronized(trava) {
                    atualizarLocked(context, id, salvar = true) {
                        it.copy(
                            estado = EstadoDownloadAnime.ERRO,
                            erro = mensagem,
                        )
                    }
                }
                avisarErro(context, registro.item, mensagem)
            }
        } finally {
            synchronized(trava) {
                idsBaixando -= id
                chamadasAtuais -= id
            }
            val foiCancelado = synchronized(trava) { cancelados.remove(id) }
            if (foiCancelado) {
                pastaItem(context, id).deleteRecursively()
            }
        }
    }

    // ---- Download direto ----

    private suspend fun baixarDireto(
        context: Context,
        registro: RegistroDownload,
    ): File {
        val id = registro.item.id
        val pasta = pastaItem(context, id).apply { mkdirs() }
        val extensao = extensaoVideo(registro.videoUrl, registro.mimeType)
        val destino = File(pasta, "video.$extensao")
        if (destino.exists() && destino.length() > 0) return destino
        val parcial = File(pasta, "video.$extensao.part")
        var inicio = if (parcial.exists()) parcial.length() else 0L
        val requisicao = montarRequisicao(
            registro.videoUrl,
            registro.headers,
            if (inicio > 0) "bytes=$inicio-" else null,
        )
        var reiniciar = false
        val resultado = executar(context, id, requisicao) { resposta ->
            when {
                resposta.code == 416 && inicio > 0 -> {
                    // Parcial já tem tudo: promove pra arquivo final.
                    // Se o tamanho não bate, o arquivo mudou no
                    // servidor: apaga o parcial e recomeça do zero.
                    val totalServidor = resposta.header("Content-Range")
                        ?.substringAfterLast('/')
                        ?.toLongOrNull()
                    if (totalServidor != null && totalServidor != inicio) {
                        parcial.delete()
                        reiniciar = true
                    } else {
                        promover(parcial, destino)
                    }
                    return@executar destino
                }
                !resposta.isSuccessful -> throw ErroDownloadException(
                    mensagemHttp(resposta.code),
                )
            }
            val corpo = resposta.body
            val parcialAceito = resposta.code == 206 && inicio > 0
            if (!parcialAceito) inicio = 0L
            val restante = corpo.contentLength()
            val total = when {
                restante < 0 -> 0L
                parcialAceito -> inicio + restante
                else -> restante
            }
            if (total > 0) {
                val falta = total - inicio
                // INKVERSE pacote 348: tamanho
                // conhecido entra na conta com a
                // reserva, igual ao AniZen, antes
                // de baixar o primeiro pedaco.
                if (espacoLivreInsuficiente(context, falta)) {
                    throw ErroDownloadException(
                        context.stringResource(
                            MR.strings
                                .ink_espaco_livre_insuficiente_episodio,
                        ),
                    )
                }
            }
            var baixados = inicio
            var ultimaChecagem = 0L
            corpo.byteStream().use { entrada ->
                FileOutputStream(parcial, parcialAceito).use { saida ->
                    val buffer = ByteArray(64 * 1024)
                    while (true) {
                        currentCoroutineContext().ensureActive()
                        val lidos = entrada.read(buffer)
                        if (lidos < 0) break
                        saida.write(buffer, 0, lidos)
                        baixados += lidos
                        val agora = System.currentTimeMillis()
                        if (agora - ultimaChecagem >= 1000) {
                            ultimaChecagem = agora
                            verificarParada(context, id)
                            verificarEspaco(context)
                            atualizarProgresso(
                                context,
                                id,
                                if (total > 0) {
                                    (baixados.toFloat() / total).coerceIn(0f, 1f)
                                } else {
                                    0f
                                },
                                baixados,
                                total,
                            )
                        }
                    }
                }
            }
            verificarParada(context, id)
            if (total > 0 && baixados < total) {
                throw ErroDownloadException(
                    "O download foi interrompido antes do fim. " +
                        "Tente de novo para continuar de onde parou.",
                )
            }
            atualizarProgresso(
                context,
                id,
                1f,
                baixados,
                if (total > 0) total else baixados,
            )
            promover(parcial, destino)
            destino
        }
        if (reiniciar) return baixarDireto(context, registro)
        return resultado
    }

    // ---- Download HLS ----

    private data class VarianteHls(
        val uri: String,
        val altura: Int?,
        val banda: Long,
        val grupoAudio: String?,
    )

    private data class MidiaHls(
        val tipo: String,
        val grupo: String?,
        val uri: String?,
        val padrao: Boolean,
    )

    // Baixa a playlist de mídia (e a de áudio separada, se houver)
    // e devolve a playlist local que o MPV toca offline.
    private suspend fun baixarHls(
        context: Context,
        registro: RegistroDownload,
    ): File {
        val pasta = pastaItem(context, registro.item.id).apply { mkdirs() }
        var urlAtual = registro.videoUrl
        var texto = buscarTexto(context, registro, urlAtual)
        var profundidade = 0
        while (texto.contains("#EXT-X-STREAM-INF") && profundidade < 3) {
            profundidade++
            val variantes = analisarVariantes(texto, urlAtual)
            if (variantes.isEmpty()) {
                throw ErroDownloadException(
                    "A playlist deste servidor veio vazia. " +
                        "Assista online ou escolha outro servidor.",
                )
            }
            val escolhida = escolherVariante(variantes, registro.item.qualidade)
            val audio = analisarMidias(texto, urlAtual).firstOrNull {
                it.tipo == "AUDIO" && it.uri != null &&
                    escolhida.grupoAudio != null && it.grupo == escolhida.grupoAudio
            }
            val textoVideo = buscarTexto(context, registro, escolhida.uri)
            if (textoVideo.contains("#EXT-X-STREAM-INF")) {
                urlAtual = escolhida.uri
                texto = textoVideo
                continue
            }
            val (playlistVideo, bytesVideo) = baixarPlaylistMidia(
                context,
                registro,
                escolhida.uri,
                textoVideo,
                pasta,
                "video.m3u8",
                progressoAte = if (audio?.uri != null) 0.9f else 1f,
            )
            if (audio?.uri == null) return playlistVideo
            val pastaAudio = File(pasta, "audio").apply { mkdirs() }
            var urlAudio: String = audio.uri
                ?: return playlistVideo
            var textoAudio = buscarTexto(context, registro, urlAudio)
            var voltasAudio = 0
            while (textoAudio.contains("#EXT-X-STREAM-INF") &&
                voltasAudio < 3
            ) {
                voltasAudio++
                val varianteAudio = analisarVariantes(textoAudio, urlAudio)
                    .maxByOrNull { it.banda } ?: break
                urlAudio = varianteAudio.uri
                textoAudio = buscarTexto(context, registro, urlAudio)
            }
            baixarPlaylistMidia(
                context,
                registro,
                urlAudio,
                textoAudio,
                pastaAudio,
                "audio.m3u8",
                progressoDe = 0.9f,
                bytesBase = bytesVideo,
            )
            // Playlist mestra local só com vídeo e áudio escolhidos.
            val mestra = File(pasta, "playlist.m3u8")
            val linhas = mutableListOf(
                "#EXTM3U",
                "#EXT-X-VERSION:6",
                "#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID=\"audio\"," +
                    "NAME=\"Audio\",DEFAULT=YES,URI=\"audio/audio.m3u8\"",
            )
            val banda = if (escolhida.banda > 0) escolhida.banda else 1_000_000L
            linhas += "#EXT-X-STREAM-INF:BANDWIDTH=$banda," +
                "AUDIO=\"audio\""
            linhas += "video.m3u8"
            escreverAtomico(mestra, linhas.joinToString("\n") + "\n")
            return mestra
        }
        return baixarPlaylistMidia(
            context,
            registro,
            urlAtual,
            texto,
            pasta,
            "video.m3u8",
        ).first
    }

    private fun escolherVariante(
        variantes: List<VarianteHls>,
        qualidadePedida: Int?,
    ): VarianteHls {
        val comAltura = variantes.filter { it.altura != null }
        return when {
            qualidadePedida != null && comAltura.isNotEmpty() ->
                comAltura.sortedWith(
                    compareBy<VarianteHls> { abs(it.altura!! - qualidadePedida) }
                        .thenByDescending { it.altura },
                ).first()
            comAltura.isNotEmpty() ->
                comAltura.sortedWith(
                    compareByDescending<VarianteHls> { it.altura }
                        .thenByDescending { it.banda },
                ).first()
            else -> variantes.maxByOrNull { it.banda } ?: variantes.first()
        }
    }

    private fun analisarVariantes(texto: String, urlBase: String): List<VarianteHls> {
        val linhas = texto.lines().map { it.trim() }
        val variantes = mutableListOf<VarianteHls>()
        var atributos: Map<String, String>? = null
        for (linha in linhas) {
            when {
                linha.startsWith("#EXT-X-STREAM-INF") ->
                    atributos = analisarAtributos(linha.substringAfter(':'))
                linha.isNotBlank() && !linha.startsWith("#") &&
                    atributos != null -> {
                    val attrs = atributos
                    val altura = attrs["RESOLUTION"]
                        ?.substringAfter('x', "")
                        ?.toIntOrNull()
                    variantes += VarianteHls(
                        uri = resolverUrl(urlBase, linha),
                        altura = altura,
                        banda = attrs["BANDWIDTH"]?.toLongOrNull() ?: 0L,
                        grupoAudio = attrs["AUDIO"],
                    )
                    atributos = null
                }
            }
        }
        return variantes
    }

    private fun analisarMidias(texto: String, urlBase: String): List<MidiaHls> {
        return texto.lines().map { it.trim() }
            .filter { it.startsWith("#EXT-X-MEDIA:") }
            .map { linha ->
                val attrs = analisarAtributos(linha.substringAfter(':'))
                MidiaHls(
                    tipo = attrs["TYPE"] ?: "",
                    grupo = attrs["GROUP-ID"],
                    uri = attrs["URI"]?.let { resolverUrl(urlBase, it) },
                    padrao = attrs["DEFAULT"] == "YES",
                )
            }
            .sortedByDescending { it.padrao }
    }

    private fun analisarAtributos(texto: String): Map<String, String> {
        val resultado = mutableMapOf<String, String>()
        val padrao = Regex("""([A-Z0-9-]+)=("[^"]*"|[^,]*)""")
        padrao.findAll(texto).forEach { achado ->
            resultado[achado.groupValues[1]] =
                achado.groupValues[2].trim().removeSurrounding("\"")
        }
        return resultado
    }

    // Baixa segmentos, mapa de inicialização e chaves de uma
    // playlist de mídia, pulando o que já está no aparelho, e
    // reescreve a playlist apontando pros arquivos locais.
    private suspend fun baixarPlaylistMidia(
        context: Context,
        registro: RegistroDownload,
        urlPlaylist: String,
        texto: String,
        pasta: File,
        nomePlaylist: String,
        progressoDe: Float = 0f,
        progressoAte: Float = 1f,
        bytesBase: Long = 0L,
    ): Pair<File, Long> {
        val id = registro.item.id
        val linhas = texto.lines()
        val totalSegmentos = linhas.count {
            val limpa = it.trim()
            limpa.isNotBlank() && !limpa.startsWith("#")
        }
        if (totalSegmentos == 0) {
            throw ErroDownloadException(
                "A playlist deste servidor veio sem trechos de vídeo. " +
                    "Assista online ou escolha outro servidor.",
            )
        }
        val locaisPorUrl = mutableMapOf<String, String>()
        val saida = mutableListOf<String>()
        var indiceSegmento = 0
        var indiceExtra = 0
        var bytesBaixados = 0L
        var faixaBytes: Pair<Long, Long>? = null
        val proximoDeslocamento = mutableMapOf<String, Long>()

        suspend fun baixarExtra(url: String, prefixo: String): String {
            locaisPorUrl[url]?.let { return it }
            val nome = "$prefixo-${indiceExtra++}.${extensaoDaUrl(url, "bin")}"
            val destino = File(pasta, nome)
            if (!destino.exists() || destino.length() == 0L) {
                verificarParada(context, id)
                baixarParaArquivo(context, registro, url, destino, null)
            }
            bytesBaixados += destino.length()
            locaisPorUrl[url] = nome
            return nome
        }

        for (linhaBruta in linhas) {
            val linha = linhaBruta.trim()
            when {
                linha.isBlank() -> Unit
                linha.startsWith("#EXT-X-MAP") -> {
                    val uri = analisarAtributos(linha.substringAfter(':'))["URI"]
                    if (uri == null) {
                        saida += linha
                    } else {
                        val local = baixarExtra(
                            resolverUrl(urlPlaylist, uri),
                            "init",
                        )
                        saida += substituirUri(linha, local)
                    }
                }
                linha.startsWith("#EXT-X-KEY") -> {
                    val attrs = analisarAtributos(linha.substringAfter(':'))
                    val uri = attrs["URI"]
                    if (uri == null || attrs["METHOD"] == "NONE") {
                        saida += linha
                    } else {
                        val local = baixarExtra(
                            resolverUrl(urlPlaylist, uri),
                            "chave",
                        )
                        saida += substituirUri(linha, local)
                    }
                }
                linha.startsWith("#EXT-X-BYTERANGE") -> {
                    val valor = linha.substringAfter(':').trim()
                    val tamanho = valor.substringBefore('@').toLongOrNull()
                    val deslocamento = valor.substringAfter('@', "")
                        .toLongOrNull()
                    faixaBytes = if (tamanho != null) {
                        tamanho to (deslocamento ?: -1L)
                    } else {
                        null
                    }
                    // Linha removida: cada trecho vira arquivo próprio.
                }
                linha.startsWith("#EXT-X-MEDIA") -> {
                    // Rendição solta na playlist de mídia apontaria
                    // pra fora do aparelho: fora da cópia local.
                }
                linha.startsWith("#EXT-X-PART") ||
                    linha.startsWith("#EXT-X-PRELOAD-HINT") ||
                    linha.startsWith("#EXT-X-SERVER-CONTROL") ||
                    linha.startsWith("#EXT-X-RENDITION-REPORT") -> {
                    // Baixa latência: os trechos completos bastam.
                }
                linha.startsWith("#") -> saida += linha
                else -> {
                    val urlSegmento = resolverUrl(urlPlaylist, linha)
                    val nome = "seg-%05d.%s".format(
                        indiceSegmento,
                        extensaoDaUrl(urlSegmento, "ts"),
                    )
                    val destino = File(pasta, nome)
                    val faixa = faixaBytes
                    faixaBytes = null
                    val faixaResolvida = faixa?.let { (tamanho, desloc) ->
                        val inicio = if (desloc >= 0) {
                            desloc
                        } else {
                            proximoDeslocamento[urlSegmento] ?: 0L
                        }
                        proximoDeslocamento[urlSegmento] = inicio + tamanho
                        inicio to tamanho
                    }
                    val jaBaixado = destino.exists() &&
                        destino.length() > 0 &&
                        (
                            faixaResolvida == null ||
                                destino.length() == faixaResolvida.second
                            )
                    if (!jaBaixado) {
                        verificarParada(context, id)
                        verificarEspaco(context)
                        baixarParaArquivo(
                            context,
                            registro,
                            urlSegmento,
                            destino,
                            faixaResolvida?.let {
                                "bytes=${it.first}-${it.first + it.second - 1}"
                            },
                        )
                    }
                    bytesBaixados += destino.length()
                    indiceSegmento++
                    atualizarProgresso(
                        context,
                        id,
                        progressoDe + (progressoAte - progressoDe) *
                            indiceSegmento / totalSegmentos,
                        bytesBase + bytesBaixados,
                        0L,
                    )
                    saida += nome
                }
            }
        }
        if (saida.none { it.startsWith("#EXT-X-ENDLIST") }) {
            saida += "#EXT-X-ENDLIST"
        }
        val playlist = File(pasta, nomePlaylist)
        escreverAtomico(playlist, saida.joinToString("\n") + "\n")
        return playlist to (bytesBase + bytesBaixados)
    }

    private fun substituirUri(linha: String, local: String): String {
        return Regex("""URI="[^"]*"""").replace(linha, "URI=\"$local\"")
    }

    // Baixa um arquivo inteiro pro destino (via .part + renomear).
    private suspend fun baixarParaArquivo(
        context: Context,
        registro: RegistroDownload,
        url: String,
        destino: File,
        faixa: String?,
    ) {
        val parcial = File(destino.parentFile, destino.name + ".part")
        val requisicao = montarRequisicao(url, registro.headers, faixa)
        executar(context, registro.item.id, requisicao) { resposta ->
            if (!resposta.isSuccessful) {
                throw ErroDownloadException(mensagemHttp(resposta.code))
            }
            if (faixa != null && resposta.code != 206) {
                throw ErroDownloadException(
                    "Este servidor não aceita baixar o episódio em " +
                        "partes. Assista online ou escolha outro servidor.",
                )
            }
            val esperado = resposta.body.contentLength()
            var recebidos = 0L
            resposta.body.byteStream().use { entrada ->
                FileOutputStream(parcial).use { saida ->
                    val buffer = ByteArray(64 * 1024)
                    while (true) {
                        currentCoroutineContext().ensureActive()
                        val lidos = entrada.read(buffer)
                        if (lidos < 0) break
                        saida.write(buffer, 0, lidos)
                        recebidos += lidos
                        // INKVERSE (auditoria 50): limite de
                        // velocidade, se ele configurou.
                        // INKVERSE pacote 204: com simultaneos,
                        // o limite e dividido entre quem esta
                        // baixando, pra soma nao passar dele.
                        val limiteKbps =
                            limiteVelocidadeKbps(context) /
                                simultaneos(context)
                        if (limiteKbps > 0) {
                            delay(
                                (
                                    lidos * 1000L /
                                        (limiteKbps * 1024L)
                                    )
                                    .coerceIn(1L, 1000L),
                            )
                        }
                        if (recebidos % (4L * 1024 * 1024) < buffer.size) {
                            verificarEspaco(context)
                        }
                    }
                }
            }
            if (esperado > 0 && recebidos < esperado) {
                throw ErroDownloadException(
                    "O download foi interrompido antes do fim. " +
                        "Tente de novo para continuar de onde parou.",
                )
            }
        }
        promover(parcial, destino)
    }

    private suspend fun buscarTexto(
        context: Context,
        registro: RegistroDownload,
        url: String,
    ): String {
        val requisicao = montarRequisicao(url, registro.headers, null)
        return executar(context, registro.item.id, requisicao) { resposta ->
            if (!resposta.isSuccessful) {
                throw ErroDownloadException(mensagemHttp(resposta.code))
            }
            resposta.body.string()
        }
    }

    // Legendas junto do episódio; uma que falhar não derruba o
    // download inteiro, as outras continuam valendo.
    private suspend fun baixarLegendas(
        context: Context,
        registro: RegistroDownload,
    ): List<Pair<String, String>> {
        // INKVERSE pacote 348: opcao desligada,
        // so o video baixa; ligada, legenda
        // repetida da fonte baixa uma vez so.
        if (!baixarLegendasJunto(context)) {
            return emptyList()
        }
        val pasta = pastaItem(context, registro.item.id).apply { mkdirs() }
        val resultado = mutableListOf<Pair<String, String>>()
        registro.legendasRemotas
            .distinctBy { it.first }
            .forEachIndexed { indice, (url, idioma) ->
                verificarParada(context, registro.item.id)
                val extensao = extensaoDaUrl(url, "vtt")
                    .takeIf { it in setOf("vtt", "srt", "ass", "ssa", "ttml") }
                    ?: "vtt"
                val destino = File(pasta, "legenda-$indice.$extensao")
                val ok = if (destino.exists() && destino.length() > 0) {
                    true
                } else {
                    try {
                        baixarParaArquivo(context, registro, url, destino, null)
                        destino.exists() && destino.length() > 0
                    } catch (e: ParadaDownloadException) {
                        throw e
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: Exception) {
                        false
                    }
                }
                if (ok) resultado += destino.absolutePath to idioma
            }
        return resultado
    }

    // ---- HTTP ----

    // Cliente do app sem o limite de chamada de 2 minutos, que
    // derrubaria episódio longo; mantém cookies, User-Agent e
    // Cloudflare do cliente normal.
    private fun cliente(context: Context): OkHttpClient {
        clienteDownload?.let { return it }
        return synchronized(trava) {
            clienteDownload ?: context.applicationContext.appGraph
                .networkHelper.client.newBuilder()
                .callTimeout(0, TimeUnit.MILLISECONDS)
                .readTimeout(60, TimeUnit.SECONDS)
                .cache(null)
                .build()
                .also { clienteDownload = it }
        }
    }

    private fun montarRequisicao(
        url: String,
        headers: Map<String, String>,
        faixa: String?,
    ): Request {
        val construtor = try {
            Request.Builder().url(url)
        } catch (e: IllegalArgumentException) {
            throw ErroDownloadException(
                "O link deste servidor é inválido para download. " +
                    "Assista online ou escolha outro servidor.",
            )
        }
        headers.forEach { (nome, valor) ->
            if (nome.lowercase() !in HEADERS_IGNORADOS) {
                try {
                    construtor.header(nome, valor)
                } catch (e: IllegalArgumentException) {
                    // Header inválido da fonte: segue sem ele.
                }
            }
        }
        faixa?.let { construtor.header("Range", it) }
        return construtor.build()
    }

    private suspend fun <T> executar(
        context: Context,
        id: String,
        requisicao: Request,
        bloco: suspend (Response) -> T,
    ): T {
        val chamada = cliente(context).newCall(requisicao)
        synchronized(trava) { chamadasAtuais[id] = chamada }
        try {
            return chamada.execute().use { resposta -> bloco(resposta) }
        } finally {
            synchronized(trava) {
                if (chamadasAtuais[id] === chamada) {
                    chamadasAtuais -= id
                }
            }
        }
    }

    // ---- Parada, espaço e progresso ----

    private fun verificarParada(context: Context, id: String) {
        // INKVERSE pacote 162: amostra do contador
        // de dados moveis durante o download (a
        // propria amostra se limita a cada 10s).
        ContadorDadosMoveis.amostrar(context)
        val estado = synchronized(trava) {
            registros.firstOrNull { it.item.id == id }?.item?.estado
        }
        if (estado != EstadoDownloadAnime.BAIXANDO) {
            throw ParadaDownloadException()
        }
        if (somenteWifi(context) && !emWifiOuCabo(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.AGUARDANDO_WIFI)
                }
            }
            throw ParadaDownloadException()
        }
        // INKVERSE pacote 158: janela fechou no meio do
        // download; aguarda a proxima sem perder o parcial.
        if (!dentroDaJanela(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
        // INKVERSE pacote 159: limite de espaco atingido
        // no meio do download; aguarda liberar espaco
        // sem perder o parcial e sem apagar nada sozinho.
        if (espacoAguardando(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
        // INKVERSE pacote 160: saiu do carregador no
        // meio do download; aguarda plugar de novo sem
        // perder o parcial.
        if (baixarSoCarregando(context) &&
            !carregando(context)
        ) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                    )
                }
            }
            throw ParadaDownloadException()
        }
    }

    private fun verificarEspaco(context: Context) {
        val livre = try {
            StatFs(pastaBase(context).absolutePath).availableBytes
        } catch (e: Exception) {
            return
        }
        if (livre < RESERVA_ESPACO_BYTES) {
            throw ErroDownloadException(
                context.stringResource(
                    MR.strings.ink_espaco_livre_acabou_download,
                ),
            )
        }
    }

    private fun atualizarProgresso(
        context: Context,
        id: String,
        progresso: Float,
        baixados: Long,
        total: Long,
    ) {
        val agora = System.currentTimeMillis()
        val salvar = agora - ultimoSalvamentoMs >= 5000
        if (salvar) ultimoSalvamentoMs = agora
        synchronized(trava) {
            atualizarLocked(context, id, salvar = salvar) {
                it.copy(
                    progresso = progresso.coerceIn(0f, 1f),
                    baixadosBytes = baixados,
                    totalBytes = total,
                )
            }
        }
        avisarProgresso(context, forcar = progresso >= 1f)
    }

    // ---- Notificações ----

    private fun criarCanal(context: Context) {
        try {
            NotificationManagerCompat.from(context)
                .createNotificationChannelsCompat(
                    listOf(
                        buildNotificationChannel(
                            CANAL_ID,
                            NotificationManagerCompat.IMPORTANCE_LOW,
                        ) {
                            setName("Downloads de anime")
                            setShowBadge(false)
                        },
                    ),
                )
        } catch (e: Exception) {
            // Sem canal a notificação só não aparece; download segue.
        }
    }

    private fun avisarProgresso(context: Context, forcar: Boolean) {
        val agora = System.currentTimeMillis()
        if (!forcar && agora - ultimoAvisoMs < 1000) return
        ultimoAvisoMs = agora
        context.notify(
            ID_NOTIFICACAO_PROGRESSO,
            notificacaoProgresso(context),
        )
    }

    private fun avisarConcluido(context: Context, item: DownloadAnimeItem) {
        criarCanal(context)
        // INKVERSE pacote 204: ocultar conteudo, anonimo
        // e categoria protegida escondem o titulo aqui
        // tambem, igual ao manga.
        val ocultar = ocultarTitulo(context, item)
        val notificacao = context.notificationBuilder(CANAL_ID) {
            setSmallIcon(android.R.drawable.stat_sys_download_done)
            setContentTitle("Download concluído")
            setContentText(
                if (ocultar) {
                    "Episódio baixado"
                } else {
                    "${item.animeTitulo} - ${item.episodioNome}"
                },
            )
            setAutoCancel(true)
            intencaoAbrirApp(context)?.let { setContentIntent(it) }
        }.build()
        context.notify(ID_NOTIFICACAO_CONCLUIDO, notificacao)
    }

    // INKVERSE pacote 204: notificacao de fila pausada
    // com Retomar todos e Cancelar todos, igual ao
    // manga. Sem titulo de anime, entao nada vaza.
    private fun avisarPausado(context: Context) {
        criarCanal(context)
        val notificacao = context.notificationBuilder(CANAL_ID) {
            setSmallIcon(android.R.drawable.ic_media_pause)
            setContentTitle(
                context.stringResource(MR.strings.chapter_paused),
            )
            setContentText("Downloads de anime pausados")
            setOnlyAlertOnce(true)
            intencaoAbrirApp(context)?.let { setContentIntent(it) }
            addAction(
                android.R.drawable.ic_media_play,
                context.stringResource(MR.strings.ink_retomar_todos),
                NotificationReceiver
                    .retomarDownloadsAnimePendingBroadcast(context),
            )
            addAction(
                android.R.drawable.ic_menu_close_clear_cancel,
                context.stringResource(MR.strings.ink_cancelar_todos),
                NotificationReceiver
                    .cancelarDownloadsAnimePendingBroadcast(context),
            )
        }.build()
        context.notify(ID_NOTIFICACAO_PAUSADO, notificacao)
    }

    private fun avisarErro(
        context: Context,
        item: DownloadAnimeItem,
        mensagem: String,
    ) {
        criarCanal(context)
        val ocultar = ocultarTitulo(context, item)
        val texto = if (ocultar) {
            mensagem
        } else {
            "${item.animeTitulo}: $mensagem"
        }
        val notificacao = context.notificationBuilder(CANAL_ID) {
            setSmallIcon(android.R.drawable.stat_sys_warning)
            setContentTitle("Erro no download de anime")
            setContentText(texto)
            setStyle(
                NotificationCompat.BigTextStyle().bigText(texto),
            )
            setAutoCancel(true)
            intencaoAbrirApp(context)?.let { setContentIntent(it) }
        }.build()
        context.notify(ID_NOTIFICACAO_ERRO, notificacao)
    }

    private fun intencaoAbrirApp(context: Context): PendingIntent? {
        val intent = context.packageManager
            .getLaunchIntentForPackage(context.packageName)
            ?.apply {
                addFlags(
                    Intent.FLAG_ACTIVITY_NEW_TASK or
                        Intent.FLAG_ACTIVITY_CLEAR_TOP,
                )
            } ?: return null
        return PendingIntent.getActivity(
            context,
            ID_NOTIFICACAO_PROGRESSO,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or
                PendingIntent.FLAG_IMMUTABLE,
        )
    }

    private fun textoProgresso(item: DownloadAnimeItem): String {
        val percentual = (item.progresso * 100).toInt()
        return if (percentual > 0) {
            "${item.episodioNome} • $percentual%"
        } else {
            item.episodioNome
        }
    }

    // ---- Agendamento e remoção ----

    private fun agendar(context: Context) {
        val app = context.applicationContext
        // INKVERSE pacote 159: quem so aguarda espaco
        // nao agenda o worker sozinho - nada muda ate
        // liberar espaco ou mudar o limite, e os dois
        // reagendam na hora.
        val temPendente = synchronized(trava) {
            registros.any {
                pendente(it.item) &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_ESPACO
            }
        }
        if (!temPendente) return
        val restricoes = Constraints.Builder()
            .setRequiredNetworkType(
                if (somenteWifi(app)) {
                    NetworkType.UNMETERED
                } else {
                    NetworkType.CONNECTED
                },
            )
            // INKVERSE pacote 160: com a opcao ligada, o
            // WorkManager so roda carregando e retoma
            // sozinho ao plugar, mesmo com o app fechado.
            .setRequiresCharging(baixarSoCarregando(app))
            .build()
        val pedido = OneTimeWorkRequestBuilder<AnimeDownloadWorker>()
            .setConstraints(restricoes)
            .setInitialDelay(
                minutosAteJanela(app),
                TimeUnit.MINUTES,
            )
            .addTag(NOME_TRABALHO)
            .build()
        // Rodando: mantém (a fila é relida a cada item). Parado ou
        // aguardando: substitui pra constraint nova valer já.
        val politica = if (workerAtivo) {
            ExistingWorkPolicy.KEEP
        } else {
            ExistingWorkPolicy.REPLACE
        }
        try {
            WorkManager.getInstance(app)
                .enqueueUniqueWork(NOME_TRABALHO, politica, pedido)
        } catch (e: Exception) {
            // WorkManager indisponível: a fila continua salva e o
            // próximo abrir do app agenda de novo.
        }
    }

    private fun remover(context: Context, id: String) {
        val app = context.applicationContext
        inicializar(app)
        synchronized(trava) {
            if (registros.none { it.item.id == id }) return
            registros = registros.filter { it.item.id != id }
            publicarLocked()
            salvarLocked(app)
        }
        val estaBaixando = synchronized(trava) { id in idsBaixando }
        if (estaBaixando) {
            synchronized(trava) { cancelados += id }
            cancelarChamada(id)
        } else {
            val pasta = pastaItem(app, id)
            Thread {
                pasta.deleteRecursively()
                // INKVERSE pacote 159: liberou espaco,
                // quem aguardava volta pra fila.
                invalidarCacheLimiteEspaco()
                reaplicarLimiteEspaco(app)
            }.start()
        }
        val temPendente = synchronized(trava) {
            registros.any { pendente(it.item) }
        }
        val algumBaixando = synchronized(trava) {
            idsBaixando.isNotEmpty()
        }
        if (!temPendente && !algumBaixando) {
            app.cancelNotification(ID_NOTIFICACAO_PROGRESSO)
        }
    }

    // ---- Pastas e arquivos ----

    private fun pastaBase(context: Context): File {
        val externa = context.getExternalFilesDir(null)
        val base = if (externa != null) {
            File(externa, PASTA_DOWNLOADS)
        } else {
            File(context.filesDir, PASTA_DOWNLOADS)
        }
        if (!base.exists()) base.mkdirs()
        return base
    }

    private fun pastaItem(context: Context, id: String): File {
        return File(pastaBase(context), id)
    }

    // Pastas de downloads cancelados com o app fechado no meio.
    private fun limparOrfaos(context: Context) {
        if (!limpezaPendente) return
        limpezaPendente = false
        val ids = synchronized(trava) {
            registros.map { it.item.id }.toSet()
        }
        pastaBase(context).listFiles()
            ?.filter { it.isDirectory && it.name !in ids }
            ?.forEach { it.deleteRecursively() }
    }

    private fun tamanhoBaixado(
        context: Context,
        registro: RegistroDownload,
        arquivo: File,
    ): Long {
        if (!arquivo.name.endsWith(".m3u8")) return arquivo.length()
        val pasta = pastaItem(context, registro.item.id)
        return pasta.walkTopDown()
            .filter { it.isFile && !it.name.startsWith("legenda-") }
            .sumOf { it.length() }
    }

    private fun promover(parcial: File, destino: File) {
        if (destino.exists()) destino.delete()
        if (parcial.exists() && !parcial.renameTo(destino)) {
            parcial.copyTo(destino, overwrite = true)
            parcial.delete()
        }
    }

    private fun escreverAtomico(arquivo: File, texto: String) {
        val temporario = File(arquivo.parentFile, arquivo.name + ".tmp")
        temporario.writeText(texto)
        promover(temporario, arquivo)
    }

    // ---- Detecção de tipo e URLs ----

    private fun caminhoSemQuery(url: String): String {
        return url.substringBefore('?').substringBefore('#').lowercase()
    }

    private fun ehHls(url: String, mimeType: String?): Boolean {
        return caminhoSemQuery(url).endsWith(".m3u8") ||
            mimeType?.contains("mpegurl", ignoreCase = true) == true
    }

    private fun ehDash(url: String, mimeType: String?): Boolean {
        return caminhoSemQuery(url).endsWith(".mpd") ||
            mimeType?.contains("dash", ignoreCase = true) == true
    }

    private fun usaServidorLocal(url: String): Boolean {
        val host = url.toHttpUrlOrNull()?.host
        if (host != null) {
            return host == "localhost" || host == "127.0.0.1" || host == "::1"
        }
        return url.contains("localhost:1") || url.contains("127.0.0.1:1")
    }

    private fun extensaoDaUrl(url: String, padrao: String): String {
        val nome = caminhoSemQuery(url).substringAfterLast('/')
        val extensao = nome.substringAfterLast('.', "")
        return extensao.takeIf {
            it.length in 1..5 && it.all { c -> c.isLetterOrDigit() }
        } ?: padrao
    }

    private fun extensaoVideo(url: String, mimeType: String?): String {
        val daUrl = extensaoDaUrl(url, "")
        if (daUrl in EXTENSOES_VIDEO) return daUrl
        return when {
            mimeType?.contains("matroska") == true -> "mkv"
            mimeType?.contains("webm") == true -> "webm"
            mimeType?.contains("quicktime") == true -> "mov"
            mimeType?.contains("mp2t") == true -> "ts"
            else -> "mp4"
        }
    }

    private fun resolverUrl(base: String, relativa: String): String {
        val limpa = relativa.trim()
        if (limpa.startsWith("http://", ignoreCase = true) ||
            limpa.startsWith("https://", ignoreCase = true)
        ) {
            return limpa
        }
        base.toHttpUrlOrNull()?.resolve(limpa)?.let { return it.toString() }
        return try {
            URI(base).resolve(limpa).toString()
        } catch (e: Exception) {
            limpa
        }
    }

    // ---- Mensagens de erro ----

    private fun mensagemHttp(codigo: Int): String {
        return when (codigo) {
            401, 403 ->
                "O servidor recusou o download (HTTP $codigo). " +
                    "O link pode ter expirado: abra o episódio de novo " +
                    "e tente outra vez."
            404 ->
                "O servidor não encontrou este episódio (HTTP 404). " +
                    "Tente outro servidor."
            429 ->
                "O servidor pediu para aguardar (HTTP 429). " +
                    "Espere um pouco e tente de novo."
            in 500..599 ->
                "O servidor está com problema (HTTP $codigo). " +
                    "Tente de novo mais tarde ou escolha outro servidor."
            else ->
                "O servidor respondeu com erro (HTTP $codigo) " +
                    "ao baixar o episódio."
        }
    }

    private fun mensagemErro(erro: Exception): String {
        return when (erro) {
            is ErroDownloadException ->
                erro.message ?: "Não foi possível baixar este episódio."
            is UnknownHostException ->
                "Sem conexão com o servidor. Confira a internet " +
                    "e tente de novo."
            is SocketTimeoutException ->
                "A conexão demorou demais e caiu. Tente de novo " +
                    "para continuar de onde parou."
            is SSLException ->
                "A conexão segura com o servidor falhou. " +
                    "Tente outro servidor."
            is IllegalArgumentException ->
                "O link deste servidor é inválido para download. " +
                    "Assista online ou escolha outro servidor."
            else ->
                "Não foi possível baixar este episódio. Confira a " +
                    "conexão e tente de novo para continuar de " +
                    "onde parou."
        }
    }

    // ---- Rede e preferências ----

    fun emWifiOuCabo(context: Context): Boolean {
        return try {
            val gerenciador = context.applicationContext
                .getSystemService(Context.CONNECTIVITY_SERVICE)
                as? ConnectivityManager ?: return false
            val rede = gerenciador.activeNetwork ?: return false
            val capacidades = gerenciador.getNetworkCapabilities(rede)
                ?: return false
            capacidades.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) ||
                capacidades.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)
        } catch (e: Exception) {
            false
        }
    }

    private fun prefs(context: Context): SharedPreferences {
        return context.applicationContext
            .getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    private fun estadoAoEnfileirar(context: Context): EstadoDownloadAnime {
        return when {
            espacoAguardando(context) ->
                EstadoDownloadAnime.AGUARDANDO_ESPACO
            !dentroDaJanela(context) ->
                EstadoDownloadAnime.AGUARDANDO_HORARIO
            baixarSoCarregando(context) &&
                !carregando(context) ->
                EstadoDownloadAnime.AGUARDANDO_CARREGADOR
            somenteWifi(context) && !emWifiOuCabo(context) ->
                EstadoDownloadAnime.AGUARDANDO_WIFI
            else -> EstadoDownloadAnime.NA_FILA
        }
    }

    private fun pendente(item: DownloadAnimeItem): Boolean {
        return item.estado == EstadoDownloadAnime.NA_FILA ||
            item.estado == EstadoDownloadAnime.BAIXANDO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_HORARIO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_ESPACO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_CARREGADOR
    }

    // ---- Persistência da fila ----

    private fun publicarLocked() {
        _itens.value = registros.map { it.item }
    }

    private fun atualizarLocked(
        context: Context,
        id: String,
        salvar: Boolean,
        transformar: (DownloadAnimeItem) -> DownloadAnimeItem,
    ) {
        registros = registros.map { registro ->
            if (registro.item.id == id) {
                registro.copy(item = transformar(registro.item))
            } else {
                registro
            }
        }
        publicarLocked()
        if (salvar) salvarLocked(context)
    }

    // Chamado sempre com a trava segurada.
    private fun salvarLocked(context: Context) {
        try {
            val raiz = JSONObject()
            val lista = JSONArray()
            registros.forEach { lista.put(registroJson(it)) }
            raiz.put("itens", lista)
            val destino = File(context.filesDir, ARQUIVO_FILA)
            val temporario = File(context.filesDir, "$ARQUIVO_FILA.tmp")
            temporario.writeText(raiz.toString())
            if (!temporario.renameTo(destino)) {
                temporario.copyTo(destino, overwrite = true)
                temporario.delete()
            }
        } catch (e: Exception) {
            // A fila em memória segue valendo; o próximo
            // salvamento tenta gravar de novo.
        }
    }

    private fun registroJson(registro: RegistroDownload): JSONObject {
        val item = registro.item
        val objeto = JSONObject()
        objeto.put("id", item.id)
        objeto.put("fonteId", item.fonteId)
        objeto.put("animeUrl", item.animeUrl)
        objeto.put("animeTitulo", item.animeTitulo)
        objeto.put("capa", item.capa ?: JSONObject.NULL)
        objeto.put("episodioUrl", item.episodioUrl)
        objeto.put("episodioNome", item.episodioNome)
        objeto.put(
            "episodioNumero",
            item.episodioNumero.takeIf { it.isFinite() } ?: 0.0,
        )
        objeto.put("animeId", item.animeId)
        objeto.put("episodioId", item.episodioId)
        objeto.put("servidor", item.servidor)
        objeto.put("qualidade", item.qualidade ?: JSONObject.NULL)
        objeto.put("estado", item.estado.name)
        objeto.put(
            "progresso",
            (item.progresso.takeIf { it.isFinite() } ?: 0f).toDouble(),
        )
        objeto.put("baixadosBytes", item.baixadosBytes)
        objeto.put("totalBytes", item.totalBytes)
        objeto.put("erro", item.erro ?: JSONObject.NULL)
        objeto.put("arquivo", item.arquivo ?: JSONObject.NULL)
        objeto.put("criadoEm", item.criadoEm)
        objeto.put("ordemFila", item.ordemFila)
        objeto.put("videoUrl", registro.videoUrl)
        objeto.put("mimeType", registro.mimeType ?: JSONObject.NULL)
        val headers = JSONObject()
        registro.headers.forEach { (nome, valor) -> headers.put(nome, valor) }
        objeto.put("headers", headers)
        objeto.put("legendas", paresJson(item.legendas))
        objeto.put("legendasRemotas", paresJson(registro.legendasRemotas))
        return objeto
    }

    private fun paresJson(pares: List<Pair<String, String>>): JSONArray {
        val lista = JSONArray()
        pares.forEach { (url, idioma) ->
            lista.put(JSONObject().put("url", url).put("idioma", idioma))
        }
        return lista
    }

    private fun lerFila(texto: String): List<RegistroDownload> {
        val lista = JSONObject(texto).optJSONArray("itens") ?: return emptyList()
        val resultado = mutableListOf<RegistroDownload>()
        for (indice in 0 until lista.length()) {
            val objeto = lista.optJSONObject(indice) ?: continue
            try {
                resultado += lerRegistro(objeto)
            } catch (e: Exception) {
                // Item ilegível é pulado, o resto da fila vale.
            }
        }
        return resultado
    }

    private fun lerRegistro(objeto: JSONObject): RegistroDownload {
        val estado = try {
            EstadoDownloadAnime.valueOf(objeto.optString("estado"))
        } catch (e: IllegalArgumentException) {
            EstadoDownloadAnime.NA_FILA
        }
        val item = DownloadAnimeItem(
            id = objeto.getString("id"),
            fonteId = objeto.optLong("fonteId"),
            animeUrl = objeto.optString("animeUrl"),
            animeTitulo = objeto.optString("animeTitulo"),
            capa = objeto.textoOuNulo("capa"),
            episodioUrl = objeto.optString("episodioUrl"),
            episodioNome = objeto.optString("episodioNome"),
            episodioNumero = objeto.optDouble("episodioNumero"),
            animeId = objeto.optLong("animeId"),
            episodioId = objeto.optLong("episodioId"),
            servidor = objeto.optString("servidor"),
            qualidade = if (objeto.isNull("qualidade")) {
                null
            } else {
                objeto.optInt("qualidade")
            },
            estado = estado,
            progresso = objeto.optDouble("progresso").toFloat()
                .coerceIn(0f, 1f),
            baixadosBytes = objeto.optLong("baixadosBytes"),
            totalBytes = objeto.optLong("totalBytes"),
            erro = objeto.textoOuNulo("erro"),
            arquivo = objeto.textoOuNulo("arquivo"),
            legendas = lerPares(objeto.optJSONArray("legendas")),
            criadoEm = objeto.optLong("criadoEm"),
            ordemFila = if (objeto.has("ordemFila")) {
                objeto.optLong("ordemFila")
            } else {
                objeto.optLong("criadoEm")
            },
        )
        val headersObjeto = objeto.optJSONObject("headers")
        val headers = mutableMapOf<String, String>()
        headersObjeto?.keys()?.forEach { nome ->
            headers[nome] = headersObjeto.optString(nome)
        }
        return RegistroDownload(
            item = item,
            videoUrl = objeto.optString("videoUrl"),
            headers = headers,
            legendasRemotas = lerPares(objeto.optJSONArray("legendasRemotas")),
            mimeType = objeto.textoOuNulo("mimeType"),
        )
    }

    private fun lerPares(lista: JSONArray?): List<Pair<String, String>> {
        if (lista == null) return emptyList()
        val resultado = mutableListOf<Pair<String, String>>()
        for (indice in 0 until lista.length()) {
            val objeto = lista.optJSONObject(indice) ?: continue
            val url = objeto.optString("url")
            if (url.isNotBlank()) {
                resultado += url to objeto.optString("idioma")
            }
        }
        return resultado
    }

    private fun JSONObject.textoOuNulo(chave: String): String? {
        if (isNull(chave)) return null
        return optString(chave).takeIf { it.isNotEmpty() }
    }

    private val EXTENSOES_VIDEO = setOf(
        "mp4",
        "mkv",
        "webm",
        "avi",
        "mov",
        "m4v",
        "ts",
        "flv",
        "wmv",
        "mpg",
        "mpeg",
        "3gp",
    )
}

// Worker em primeiro plano que processa a fila de downloads de
// anime, um episódio por vez, com notificação de progresso.
class AnimeDownloadWorker(
    context: Context,
    params: WorkerParameters,
) : CoroutineWorker(context, params) {

    override suspend fun getForegroundInfo(): ForegroundInfo {
        return ForegroundInfo(
            AnimeDownloads.ID_NOTIFICACAO_PROGRESSO,
            AnimeDownloads.notificacaoProgresso(applicationContext),
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
            } else {
                0
            },
        )
    }

    override suspend fun doWork(): Result {
        AnimeDownloads.inicializar(applicationContext)
        setForegroundSafely()
        AnimeDownloads.processarFila(applicationContext)
        return Result.success()
    }
}
