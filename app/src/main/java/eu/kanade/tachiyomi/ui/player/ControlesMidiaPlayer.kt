package eu.kanade.tachiyomi.ui.player

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.MediaMetadata
import android.media.session.MediaSession
import android.media.session.PlaybackState
import android.os.Build
import android.os.PowerManager
import androidx.core.app.NotificationManagerCompat
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR

// INKVERSE (sugestoes 1 a 4): controles de midia do
// Android. A sessao de midia faz o fone e o Bluetooth
// (tocar, pausar, pular) e a tela de bloqueio mandarem
// no episodio; a notificacao mostra titulo e botoes.
// Pausar ao desconectar o fone vem do aviso do sistema
// de que o audio ficou barulhento (saiu do fone pro
// alto-falante). Tudo protegido: se algo falhar aqui,
// o episodio continua tocando sem os controles.
internal class ControlesMidiaPlayer(
    context: Context,
    private val pausarAoDesconectarFone: Boolean,
    intentAbrir: Intent?,
    private val aoTocar: () -> Unit,
    private val aoPausar: () -> Unit,
    private val aoAlternar: () -> Unit,
    private val aoPular: (Int) -> Unit,
    private val aoProximo: () -> Unit,
    private val aoAnterior: () -> Unit,
    private val aoBuscar: (Long) -> Unit,
) {
    private val appContext = context.applicationContext
    private val sessao = MediaSession(appContext, "INKVERSE")
    private var liberado = false

    private val travaEnergia: PowerManager.WakeLock? = runCatching {
        val energia = appContext.getSystemService(
            Context.POWER_SERVICE,
        ) as? PowerManager
        energia?.newWakeLock(
            PowerManager.PARTIAL_WAKE_LOCK,
            "INKVERSE:player",
        )?.apply { setReferenceCounted(false) }
    }.getOrNull()

    private val receptor = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (liberado) return
            runCatching {
                when (intent.action) {
                    ACAO_ALTERNAR -> aoAlternar()
                    ACAO_VOLTAR -> aoPular(-10)
                    ACAO_AVANCAR -> aoPular(10)
                    ACAO_PROXIMO -> aoProximo()
                    ACAO_ANTERIOR -> aoAnterior()
                    // Fone/Bluetooth desconectou: pausa pra
                    // nao tocar alto no alto-falante.
                    android.media.AudioManager
                        .ACTION_AUDIO_BECOMING_NOISY,
                    -> {
                        if (pausarAoDesconectarFone) aoPausar()
                    }
                }
            }
        }
    }

    private val pendenteAbrir: PendingIntent? = intentAbrir?.let { original ->
        runCatching {
            val intent = Intent(original).apply {
                flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or
                    Intent.FLAG_ACTIVITY_CLEAR_TOP
            }
            PendingIntent.getActivity(
                appContext,
                0,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or
                    PendingIntent.FLAG_IMMUTABLE,
            )
        }.getOrNull()
    }

    init {
        runCatching {
            sessao.setCallback(
                object : MediaSession.Callback() {
                    override fun onPlay() {
                        if (!liberado) runCatching { aoTocar() }
                    }

                    override fun onPause() {
                        if (!liberado) runCatching { aoPausar() }
                    }

                    override fun onSkipToNext() {
                        if (!liberado) runCatching { aoProximo() }
                    }

                    override fun onSkipToPrevious() {
                        if (!liberado) runCatching { aoAnterior() }
                    }

                    override fun onFastForward() {
                        if (!liberado) runCatching { aoPular(10) }
                    }

                    override fun onRewind() {
                        if (!liberado) runCatching { aoPular(-10) }
                    }

                    override fun onSeekTo(pos: Long) {
                        if (!liberado) runCatching { aoBuscar(pos) }
                    }

                    override fun onStop() {
                        if (!liberado) runCatching { aoPausar() }
                    }
                },
            )
            @Suppress("DEPRECATION")
            sessao.setFlags(
                MediaSession.FLAG_HANDLES_MEDIA_BUTTONS or
                    MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS,
            )
            sessao.isActive = true
        }
        runCatching {
            val filtro = IntentFilter().apply {
                addAction(ACAO_ALTERNAR)
                addAction(ACAO_VOLTAR)
                addAction(ACAO_AVANCAR)
                addAction(ACAO_PROXIMO)
                addAction(ACAO_ANTERIOR)
                addAction(
                    android.media.AudioManager
                        .ACTION_AUDIO_BECOMING_NOISY,
                )
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                appContext.registerReceiver(
                    receptor,
                    filtro,
                    Context.RECEIVER_NOT_EXPORTED,
                )
            } else {
                @Suppress("UnspecifiedRegisterReceiverFlag")
                appContext.registerReceiver(receptor, filtro)
            }
        }
        runCatching {
            val gerente = appContext.getSystemService(
                Context.NOTIFICATION_SERVICE,
            ) as? NotificationManager
            gerente?.createNotificationChannel(
                NotificationChannel(
                    CANAL,
                    appContext.stringResource(MR.strings.ink_canal_player),
                    NotificationManager.IMPORTANCE_LOW,
                ),
            )
        }
    }

    fun atualizar(
        titulo: String,
        subtitulo: String,
        pausado: Boolean,
        posicaoMs: Long,
        duracaoMs: Long,
        velocidade: Float,
    ) {
        if (liberado) return
        runCatching {
            sessao.setMetadata(
                MediaMetadata.Builder()
                    .putString(MediaMetadata.METADATA_KEY_TITLE, titulo)
                    .putString(
                        MediaMetadata.METADATA_KEY_DISPLAY_SUBTITLE,
                        subtitulo,
                    )
                    .putLong(
                        MediaMetadata.METADATA_KEY_DURATION,
                        duracaoMs.coerceAtLeast(0L),
                    )
                    .build(),
            )
            val estado = if (pausado) {
                PlaybackState.STATE_PAUSED
            } else {
                PlaybackState.STATE_PLAYING
            }
            sessao.setPlaybackState(
                PlaybackState.Builder()
                    .setActions(
                        PlaybackState.ACTION_PLAY or
                            PlaybackState.ACTION_PAUSE or
                            PlaybackState.ACTION_PLAY_PAUSE or
                            PlaybackState.ACTION_SKIP_TO_NEXT or
                            PlaybackState.ACTION_SKIP_TO_PREVIOUS or
                            PlaybackState.ACTION_FAST_FORWARD or
                            PlaybackState.ACTION_REWIND or
                            PlaybackState.ACTION_SEEK_TO,
                    )
                    .setState(
                        estado,
                        posicaoMs.coerceAtLeast(0L),
                        if (pausado) 0f else velocidade,
                    )
                    .build(),
            )
            if (pausado) {
                if (travaEnergia?.isHeld == true) travaEnergia.release()
            } else if (travaEnergia?.isHeld == false) {
                travaEnergia.acquire()
            }
            mostrarNotificacao(titulo, subtitulo, pausado)
        }
    }

    private fun acao(acao: String, codigo: Int): PendingIntent {
        return PendingIntent.getBroadcast(
            appContext,
            codigo,
            Intent(acao).setPackage(appContext.packageName),
            PendingIntent.FLAG_UPDATE_CURRENT or
                PendingIntent.FLAG_IMMUTABLE,
        )
    }

    private fun mostrarNotificacao(
        titulo: String,
        subtitulo: String,
        pausado: Boolean,
    ) {
        fun botao(
            icone: Int,
            rotulo: String,
            pendente: PendingIntent,
        ): Notification.Action {
            return Notification.Action.Builder(
                android.graphics.drawable.Icon.createWithResource(
                    appContext,
                    icone,
                ),
                rotulo,
                pendente,
            ).build()
        }
        val notificacao = Notification.Builder(appContext, CANAL)
            .setSmallIcon(android.R.drawable.ic_media_play)
            .setContentTitle(titulo)
            .setContentText(subtitulo)
            .setContentIntent(pendenteAbrir)
            .setVisibility(Notification.VISIBILITY_PUBLIC)
            .setOngoing(!pausado)
            .setOnlyAlertOnce(true)
            .setStyle(
                Notification.MediaStyle()
                    .setMediaSession(sessao.sessionToken)
                    .setShowActionsInCompactView(1, 2, 3),
            )
            .addAction(
                botao(
                    android.R.drawable.ic_media_previous,
                    appContext.stringResource(
                        MR.strings.ink_episodio_anterior,
                    ),
                    acao(ACAO_ANTERIOR, 1),
                ),
            )
            .addAction(
                botao(
                    android.R.drawable.ic_media_rew,
                    "-10s",
                    acao(ACAO_VOLTAR, 2),
                ),
            )
            .addAction(
                botao(
                    if (pausado) {
                        android.R.drawable.ic_media_play
                    } else {
                        android.R.drawable.ic_media_pause
                    },
                    appContext.stringResource(
                        if (pausado) {
                            MR.strings.ink_tocar
                        } else {
                            MR.strings.ink_pausar
                        },
                    ),
                    acao(ACAO_ALTERNAR, 3),
                ),
            )
            .addAction(
                botao(
                    android.R.drawable.ic_media_ff,
                    "+10s",
                    acao(ACAO_AVANCAR, 4),
                ),
            )
            .addAction(
                botao(
                    android.R.drawable.ic_media_next,
                    appContext.stringResource(
                        MR.strings.ink_proximo_episodio,
                    ),
                    acao(ACAO_PROXIMO, 5),
                ),
            )
            .build()
        runCatching {
            NotificationManagerCompat.from(appContext)
                .notify(ID_NOTIFICACAO, notificacao)
        }
    }

    fun liberar() {
        if (liberado) return
        liberado = true
        runCatching {
            NotificationManagerCompat.from(appContext)
                .cancel(ID_NOTIFICACAO)
        }
        runCatching { appContext.unregisterReceiver(receptor) }
        runCatching {
            if (travaEnergia?.isHeld == true) travaEnergia.release()
        }
        runCatching {
            sessao.isActive = false
            sessao.release()
        }
    }

    private companion object {
        const val CANAL = "inkverse_player"
        const val ID_NOTIFICACAO = 7601
        const val ACAO_ALTERNAR = "app.inkverse.player.ALTERNAR"
        const val ACAO_VOLTAR = "app.inkverse.player.VOLTAR"
        const val ACAO_AVANCAR = "app.inkverse.player.AVANCAR"
        const val ACAO_PROXIMO = "app.inkverse.player.PROXIMO"
        const val ACAO_ANTERIOR = "app.inkverse.player.ANTERIOR"
    }
}
