
package eu.kanade.tachiyomi.ui.browse.anime

import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.ServiceInfo
import android.graphics.BitmapFactory
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ForegroundInfo
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.data.library.EstadoAtualizacaoAutomatica
import eu.kanade.tachiyomi.data.notification.NotificationReceiver
import eu.kanade.tachiyomi.data.notification.Notifications
import eu.kanade.tachiyomi.ui.main.MainActivity
import eu.kanade.tachiyomi.util.system.buildNotificationChannel
import eu.kanade.tachiyomi.util.system.notificationBuilder
import eu.kanade.tachiyomi.util.system.notify
import eu.kanade.tachiyomi.util.system.setForegroundSafely
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import mihon.app.di.appGraph
import tachiyomi.core.common.Constants
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.core.common.preference.Preference
import tachiyomi.i18n.MR
import java.util.concurrent.TimeUnit

// INKVERSE (auditoria 33) - atualizacao automatica da
// biblioteca de animes, no padrao AniZen/Aniyomi e espelhando
// o agendamento de mangas do app (LibraryUpdateWorker):
// trabalho periodico do WorkManager, bateria nao baixa, rede
// conforme a preferencia e espera crescente ao tentar de
// novo. Desligado por padrao e sempre com teto por rodada,
// porque a biblioteca pode ter dezenas de milhares de
// animes. A busca em si e a mesma da atualizacao manual
// (AnimeAtualizador, pacote 26); aqui so agenda, espera e
// avisa quando acha episodio novo.
data class ConfigAtualizacaoAutomaticaAnimes(
    val ligada: Boolean,
    val intervaloHoras: Int,
    val somenteAssistindo: Boolean,
    val limite: Int,
    val somenteWifi: Boolean,
)

// INKVERSE pacote 205: obra com episodio novo pra
// notificacao por obra, igual a do manga. Quem monta a
// lista ja tirou categoria protegida; modo anonimo nem
// chama o aviso.
data class ObraNovaAnime(
    val animeId: Long,
    val fonteId: Long,
    val animeUrl: String,
    val titulo: String,
    val episodioIds: List<Long>,
)

object AnimeAtualizacaoAutomatica {

    private const val PREFS = "inkverse_anime"
    private const val NOME_TRABALHO = "inkverse_anime_atualizacao_automatica"
    private const val CANAL_ID = "anime_atualizacoes_channel"
    private const val ID_NOTIFICACAO = -804
    private const val GRUPO_NOTIFICACAO = "inkverse_anime_novos"

    private val INTERVALOS = setOf(6, 12, 24)
    private val LIMITES = setOf(50, 100, 200, 500)

    private fun prefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    // Le tudo ja validando: valor fora das opcoes da tela de
    // configuracoes volta pro padrao seguro.
    fun ler(context: Context): ConfigAtualizacaoAutomaticaAnimes {
        val guardado = prefs(context)
        return ConfigAtualizacaoAutomaticaAnimes(
            ligada = guardado.getBoolean("atualizacao_automatica_ligada", false),
            intervaloHoras = guardado
                .getInt("atualizacao_automatica_intervalo_horas", 12)
                .takeIf { it in INTERVALOS } ?: 12,
            somenteAssistindo = guardado
                .getBoolean("atualizacao_automatica_somente_assistindo", true),
            limite = guardado
                .getInt("atualizacao_automatica_limite", 100)
                .takeIf { it in LIMITES } ?: 100,
            somenteWifi = guardado
                .getBoolean("atualizacao_automatica_somente_wifi", true),
        )
    }

    fun prefLigada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "atualizacao_automatica_ligada", false)
    }

    fun prefIntervaloHoras(context: Context): Preference<Int> {
        return prefInteiro(context, "atualizacao_automatica_intervalo_horas", 12)
    }

    fun prefSomenteAssistindo(context: Context): Preference<Boolean> {
        return prefInterruptor(
            context,
            "atualizacao_automatica_somente_assistindo",
            true,
        )
    }

    fun prefLimite(context: Context): Preference<Int> {
        return prefInteiro(context, "atualizacao_automatica_limite", 100)
    }

    fun prefSomenteWifi(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "atualizacao_automatica_somente_wifi", true)
    }

    // Mudou alguma opcao na tela: o agendamento novo vale ja
    // (UPDATE substitui o trabalho periodico existente) e
    // desligar cancela o trabalho.
    fun reagendar(context: Context) {
        agendar(context, ExistingPeriodicWorkPolicy.UPDATE)
    }

    // Abrir o app garante o agendamento se estiver ligado,
    // sem reiniciar o relogio do intervalo a cada abertura
    // (KEEP mantem o trabalho que ja existe).
    fun garantirAgendamento(context: Context) {
        agendar(context, ExistingPeriodicWorkPolicy.KEEP)
    }

    private fun agendar(
        context: Context,
        politica: ExistingPeriodicWorkPolicy,
    ) {
        try {
            val app = context.applicationContext
            val config = ler(app)
            val workManager = WorkManager.getInstance(app)
            if (!config.ligada) {
                workManager.cancelUniqueWork(NOME_TRABALHO)
                return
            }
            // Mesmas protecoes do manga: bateria nao baixa e,
            // so no Wi-Fi, transporte Wi-Fi no Android 9+ com
            // rede nao tarifada como reserva nos antigos.
            val pedidoRede = NetworkRequest.Builder().apply {
                removeCapability(NetworkCapabilities.NET_CAPABILITY_NOT_VPN)
                if (config.somenteWifi) {
                    addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                }
            }.build()
            val restricoes = Constraints.Builder()
                .setRequiredNetworkRequest(
                    pedidoRede,
                    if (config.somenteWifi) {
                        NetworkType.UNMETERED
                    } else {
                        NetworkType.CONNECTED
                    },
                )
                .setRequiresBatteryNotLow(true)
                .build()
            val pedido = PeriodicWorkRequestBuilder<AnimeAtualizacaoAutomaticaWorker>(
                config.intervaloHoras.toLong(),
                TimeUnit.HOURS,
                10,
                TimeUnit.MINUTES,
            )
                .addTag(NOME_TRABALHO)
                .setConstraints(restricoes)
                .setBackoffCriteria(
                    BackoffPolicy.EXPONENTIAL,
                    10,
                    TimeUnit.MINUTES,
                )
                .build()
            workManager.enqueueUniquePeriodicWork(
                NOME_TRABALHO,
                politica,
                pedido,
            )
        } catch (e: Exception) {
            // WorkManager indisponivel agora: a proxima abertura
            // do app garante o agendamento de novo.
        }
    }

    // INKVERSE pacote 196 (paridade manga x anime):
    // aviso de episodios novos com acoes, igual ao do
    // manga (ver, marcar assistidos, baixar), valendo
    // pra rodada manual e pra automatica. Quem chama ja
    // tirou categoria protegida e modo anonimo; aqui o
    // "ocultar conteudo das notificacoes" do manga
    // tambem vale: ligado, nenhum titulo aparece.
    internal fun avisarEpisodiosNovos(
        context: Context,
        novos: Int,
        obras: List<ObraNovaAnime>,
    ) {
        val titulos = obras.map { it.titulo }
        val episodioIds = obras
            .flatMap { it.episodioIds }
            .toLongArray()
        if (novos <= 0) return
        try {
            NotificationManagerCompat.from(context)
                .createNotificationChannelsCompat(
                    listOf(
                        buildNotificationChannel(
                            CANAL_ID,
                            NotificationManagerCompat.IMPORTANCE_DEFAULT,
                        ) {
                            setName("Episódios novos de anime")
                            setShowBadge(true)
                        },
                    ),
                )
            val ocultar = runCatching {
                context.appGraph.securityPreferences
                    .hideNotificationContent.get()
            }.getOrDefault(false)
            val texto = if (novos == 1) {
                context.stringResource(
                    MR.strings.ink_notif_episodio_novo_um,
                )
            } else {
                novos.toString() + " " + context.stringResource(
                    MR.strings.ink_notif_episodios_novos_varios,
                )
            }
            val notificacao = context.notificationBuilder(CANAL_ID) {
                setSmallIcon(R.drawable.ink_kanji_silhueta)
                setLargeIcon(
                    BitmapFactory.decodeResource(
                        context.resources,
                        R.drawable.ink_kanji_neon,
                    ),
                )
                setContentTitle(
                    context.stringResource(
                        MR.strings.ink_notif_episodios_novos,
                    ),
                )
                setContentText(texto)
                if (!ocultar && titulos.isNotEmpty()) {
                    setStyle(
                        NotificationCompat.BigTextStyle().bigText(
                            texto + "\n" + titulos
                                .distinct()
                                .take(10)
                                .joinToString("\n"),
                        ),
                    )
                } else {
                    setStyle(
                        NotificationCompat.BigTextStyle().bigText(texto),
                    )
                }
                setAutoCancel(true)
                setGroup(GRUPO_NOTIFICACAO)
                setGroupSummary(true)
                setGroupAlertBehavior(
                    NotificationCompat.GROUP_ALERT_SUMMARY,
                )
                intencaoAbrirAtualizacoes(context)?.let {
                    setContentIntent(it)
                }
                addAction(
                    android.R.drawable.ic_menu_view,
                    context.stringResource(
                        MR.strings.ink_ver_atualizacoes,
                    ),
                    intencaoAbrirAtualizacoes(context),
                )
                if (episodioIds.isNotEmpty()) {
                    addAction(
                        android.R.drawable.checkbox_on_background,
                        context.stringResource(
                            MR.strings.ink_marcar_assistidos,
                        ),
                        NotificationReceiver
                            .marcarAtualizacoesAnimePendingBroadcast(
                                context,
                                episodioIds,
                                ID_NOTIFICACAO,
                            ),
                    )
                    addAction(
                        android.R.drawable.stat_sys_download_done,
                        context.stringResource(
                            MR.strings.ink_baixar_episodio,
                        ),
                        NotificationReceiver
                            .baixarAtualizacoesAnimePendingBroadcast(
                                context,
                                episodioIds,
                                ID_NOTIFICACAO,
                            ),
                    )
                }
            }.build()
            context.notify(ID_NOTIFICACAO, notificacao)
            // INKVERSE pacote 205: uma notificacao por
            // obra, igual ao manga, abrindo o anime certo
            // com as acoes dele. Com ocultar conteudo
            // ligado, nenhuma por obra aparece (so o
            // resumo sem titulo), igual ao manga. Teto de
            // 25 por rodada pra rodada manual grande nao
            // inundar a barra; o resumo conta o total.
            if (!ocultar) {
                obras.take(25).forEach { obra ->
                    avisarObra(context, obra)
                }
            }
        } catch (e: Exception) {
            // Sem canal ou sem permissao, o aviso so nao
            // aparece; o episodio novo fica em Atualizacoes.
        }
    }

    private fun avisarObra(
        context: Context,
        obra: ObraNovaAnime,
    ) {
        val idObra = ("inkverse-anime-" + obra.animeId).hashCode()
        val quantidade = obra.episodioIds.size
        val texto = if (quantidade == 1) {
            context.stringResource(
                MR.strings.ink_notif_episodio_novo_um,
            )
        } else {
            quantidade.toString() + " " + context.stringResource(
                MR.strings.ink_notif_episodios_novos_varios,
            )
        }
        val ids = obra.episodioIds.toLongArray()
        val notificacao = context.notificationBuilder(CANAL_ID) {
            setSmallIcon(R.drawable.ink_kanji_silhueta)
            setLargeIcon(
                BitmapFactory.decodeResource(
                    context.resources,
                    R.drawable.ink_kanji_neon,
                ),
            )
            setContentTitle(obra.titulo)
            setContentText(texto)
            setStyle(
                NotificationCompat.BigTextStyle().bigText(texto),
            )
            setGroup(GRUPO_NOTIFICACAO)
            setGroupAlertBehavior(
                NotificationCompat.GROUP_ALERT_SUMMARY,
            )
            setAutoCancel(true)
            setContentIntent(
                intencaoAbrirAnime(context, obra, idObra),
            )
            addAction(
                android.R.drawable.ic_menu_view,
                context.stringResource(
                    MR.strings.ink_ver_episodios,
                ),
                intencaoAbrirAnime(context, obra, idObra),
            )
            if (ids.isNotEmpty()) {
                addAction(
                    android.R.drawable.checkbox_on_background,
                    context.stringResource(
                        MR.strings.ink_marcar_assistidos,
                    ),
                    NotificationReceiver
                        .marcarAtualizacoesAnimePendingBroadcast(
                            context,
                            ids,
                            idObra,
                            "anime-" + obra.animeId,
                        ),
                )
                addAction(
                    android.R.drawable.stat_sys_download_done,
                    context.stringResource(
                        MR.strings.ink_baixar_episodio,
                    ),
                    NotificationReceiver
                        .baixarAtualizacoesAnimePendingBroadcast(
                            context,
                            ids,
                            idObra,
                            "anime-" + obra.animeId,
                        ),
                )
            }
        }.build()
        context.notify(idObra, notificacao)
    }

    // Abre o anime certo da notificacao por obra.
    private fun intencaoAbrirAnime(
        context: Context,
        obra: ObraNovaAnime,
        idObra: Int,
    ): PendingIntent {
        val intent = Intent(context, MainActivity::class.java)
            .setAction(Constants.SHORTCUT_ANIME)
            .addFlags(
                Intent.FLAG_ACTIVITY_NEW_TASK or
                    Intent.FLAG_ACTIVITY_CLEAR_TOP,
            )
            .putExtra(Constants.ANIME_SOURCE_EXTRA, obra.fonteId)
            .putExtra(Constants.ANIME_URL_EXTRA, obra.animeUrl)
            .putExtra("notificationId", idObra)
        return PendingIntent.getActivity(
            context,
            idObra,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or
                PendingIntent.FLAG_IMMUTABLE,
        )
    }

    // Abre direto nas Atualizacoes de anime (Historico,
    // lado Animes, aba Atualizacoes), nao so no app.
    private fun intencaoAbrirAtualizacoes(
        context: Context,
    ): PendingIntent? {
        val intent = Intent(context, MainActivity::class.java)
            .setAction(Constants.SHORTCUT_ANIME_UPDATES)
            .addFlags(
                Intent.FLAG_ACTIVITY_NEW_TASK or
                    Intent.FLAG_ACTIVITY_CLEAR_TOP,
            )
            .putExtra("notificationId", ID_NOTIFICACAO)
        return PendingIntent.getActivity(
            context,
            ID_NOTIFICACAO,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or
                PendingIntent.FLAG_IMMUTABLE,
        )
    }

    private fun prefInteiro(
        context: Context,
        chave: String,
        padrao: Int,
    ): Preference<Int> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getInt(k, d) },
            gravar = { editor, k, valor -> editor.putInt(k, valor) },
        )
    }

    private fun prefInterruptor(
        context: Context,
        chave: String,
        padrao: Boolean,
    ): Preference<Boolean> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getBoolean(k, d) },
            gravar = { editor, k, valor -> editor.putBoolean(k, valor) },
        )
    }

    // Preferencia simples sobre o SharedPreferences do lado
    // anime, no formato que a tela de configuracoes espera
    // (mesmo padrao do player, pacote 27).
    private class PreferenciaLocal<T>(
        private val prefs: SharedPreferences,
        private val chave: String,
        private val padrao: T,
        private val ler: (SharedPreferences, String, T) -> T,
        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,
    ) : Preference<T> {
        private val fluxo = MutableStateFlow(get())

        override fun key(): String = chave

        override fun get(): T = ler(prefs, chave, padrao)

        override fun set(value: T) {
            val editor = prefs.edit()
            gravar(editor, chave, value)
            editor.apply()
            fluxo.value = value
        }

        override fun isSet(): Boolean = prefs.contains(chave)

        override fun delete() {
            prefs.edit().remove(chave).apply()
            fluxo.value = padrao
        }

        override fun defaultValue(): T = padrao

        override fun changes(): Flow<T> = fluxo

        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo
    }
}

// Trabalho periodico da atualizacao automatica: reusa o
// AnimeAtualizador manual e espera ele terminar, com teto de
// tempo. Se a manual ja estiver rodando, nao roda junto e
// pede pra tentar de novo depois (padrao do manga).
class AnimeAtualizacaoAutomaticaWorker(
    context: Context,
    params: WorkerParameters,
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val config = AnimeAtualizacaoAutomatica.ler(applicationContext)
        if (!config.ligada) return Result.success()
        if (AnimeAtualizador.estado.value.rodando) {
            EstadoAtualizacaoAutomatica.registrar(
                applicationContext,
                EstadoAtualizacaoAutomatica.LADO_ANIME,
                EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,
            )
            return Result.retry()
        }

        // INKVERSE pacote 299: igual ao manga, a rodada
        // sobe pra primeiro plano (quando o Android
        // permite) pra nao ser morta no meio.
        setForegroundSafely()

        val antes = AnimeAtualizador.estado.value
        AnimeAtualizador.iniciar(
            applicationContext,
            config.somenteAssistindo,
            config.limite,
            automatica = true,
        )

        // Espera a rodada comecar (ou terminar tao rapido que
        // nem deu pra ver rodando, ex.: nada pra verificar).
        var comecou = false
        var tentativas = 0
        while (!comecou && tentativas < 30) {
            val estado = AnimeAtualizador.estado.value
            if (estado.rodando || estado != antes) {
                comecou = true
            } else {
                tentativas++
                delay(500)
            }
        }
        if (!comecou) {
            EstadoAtualizacaoAutomatica.registrar(
                applicationContext,
                EstadoAtualizacaoAutomatica.LADO_ANIME,
                EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,
            )
            return Result.retry()
        }

        // Teto de espera: o Android pode parar o trabalho em
        // segundo plano antes disso; o que ja foi encontrado
        // fica salvo e o aviso usa a contagem ate aqui.
        val teto = System.currentTimeMillis() + 20 * 60 * 1000L
        while (AnimeAtualizador.estado.value.rodando &&
            System.currentTimeMillis() < teto
        ) {
            delay(1000)
        }

        // O aviso com acoes e o selo saem do proprio
        // AnimeAtualizador ao terminar (pacote 196),
        // valendo pra manual e pra automatica sem
        // avisar duas vezes.
        // Erro de fonte nao vira nova tentativa: a proxima
        // rodada do intervalo tenta de novo sozinha.
        if (!AnimeAtualizador.estado.value.rodando) {
            EstadoAtualizacaoAutomatica.registrar(
                applicationContext,
                EstadoAtualizacaoAutomatica.LADO_ANIME,
                EstadoAtualizacaoAutomatica.CONCLUIDA,
            )
        }
        return Result.success()
    }

    override suspend fun getForegroundInfo(): ForegroundInfo {
        val notificacao = applicationContext
            .notificationBuilder(Notifications.CHANNEL_LIBRARY_PROGRESS) {
                setSmallIcon(R.drawable.ink_kanji_silhueta)
                setContentTitle(
                    applicationContext.stringResource(
                        MR.strings.ink_atualizando_animes,
                    ),
                )
                setOngoing(true)
            }.build()
        return ForegroundInfo(
            ID_PROGRESSO_ANIME,
            notificacao,
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
            } else {
                0
            },
        )
    }

    private companion object {
        const val ID_PROGRESSO_ANIME = -805
    }
}
