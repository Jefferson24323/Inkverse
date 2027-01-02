package eu.kanade.tachiyomi.ui.browse.anime

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.view.View
import android.widget.RemoteViews
import coil3.asDrawable
import coil3.imageLoader
import coil3.request.ImageRequest
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.ui.main.MainActivity
import eu.kanade.tachiyomi.util.system.getBitmapOrNull
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import mihon.app.di.appGraph
import tachiyomi.core.common.Constants
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import java.text.DateFormat
import java.util.Date

// INKVERSE pacote 96: widget de proximos episodios
// (item 24 do PDF de sugestoes). Widget de verdade
// na tela inicial do celular, com RemoteViews, sem
// dependencia nova: primeiro as atualizacoes nao
// assistidas, depois o proximo episodio dos animes
// em andamento, consulta direta e limitada no
// banco. Anime de categoria protegida (pacote 95)
// nao aparece, e com o bloqueio do app ligado o
// widget so mostra o aviso de bloqueado, igual ao
// widget de atualizacoes de manga. Atualiza a cada
// 30 minutos pelo sistema e ao abrir o app, sem
// gastar bateria a toa. Pacote 205: tocar na linha
// abre o anime certo; tocar fora abre o app.
class WidgetProximosEpisodios : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray,
    ) {
        val pendente = goAsync()
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val visao = montarVisao(context)
                appWidgetIds.forEach { id ->
                    appWidgetManager.updateAppWidget(id, visao)
                }
            } catch (e: Exception) {
                // Widget nao pode derrubar nada: se a
                // leitura falhar, fica o que ja estava
                // na tela e a proxima atualizacao tenta
                // de novo.
            } finally {
                pendente.finish()
            }
        }
    }

    private suspend fun montarVisao(context: Context): RemoteViews {
        val visao = RemoteViews(
            context.packageName,
            R.layout.widget_proximos_episodios,
        )
        visao.setTextViewText(
            R.id.widget_titulo,
            context.stringResource(MR.strings.ink_widget_titulo),
        )
        val abrirApp = PendingIntent.getActivity(
            context,
            0,
            Intent(context, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or
                    Intent.FLAG_ACTIVITY_CLEAR_TOP
            },
            PendingIntent.FLAG_UPDATE_CURRENT or
                PendingIntent.FLAG_IMMUTABLE,
        )
        visao.setOnClickPendingIntent(R.id.widget_raiz, abrirApp)

        val bloqueado = runCatching {
            context.appGraph.securityPreferences
                .useAuthenticator.get()
        }.getOrDefault(false)
        if (bloqueado) {
            visao.setTextViewText(
                R.id.widget_vazio,
                context.stringResource(
                    MR.strings.ink_widget_bloqueado,
                ),
            )
            visao.setViewVisibility(R.id.widget_vazio, View.VISIBLE)
            return visao
        }

        val itens = AnimeBanco.proximosEpisodiosWidget(
            context,
            categoriasBloqueadas(context),
        )
        if (itens.isEmpty()) {
            visao.setTextViewText(
                R.id.widget_vazio,
                context.stringResource(MR.strings.ink_widget_vazio),
            )
            visao.setViewVisibility(R.id.widget_vazio, View.VISIBLE)
            return visao
        }

        visao.setViewVisibility(R.id.widget_vazio, View.GONE)
        itens.forEach { item ->
            val linha = RemoteViews(
                context.packageName,
                R.layout.widget_proximos_episodios_item,
            )
            linha.setTextViewText(R.id.widget_item_titulo, item.titulo)
            linha.setTextViewText(
                R.id.widget_item_subtitulo,
                subtitulo(context, item),
            )
            val capa = capaBitmap(
                context,
                item.fonteId,
                item.capa,
            )
            if (capa != null) {
                linha.setImageViewBitmap(R.id.widget_item_capa, capa)
            }
            // INKVERSE pacote 205: tocar na linha abre o
            // anime certo, nao so o app. Pedido unico por
            // anime, senao um toque abriria o outro anime.
            val abrirAnime = PendingIntent.getActivity(
                context,
                ("inkverse-widget-" + item.animeId).hashCode(),
                Intent(context, MainActivity::class.java).apply {
                    action = Constants.SHORTCUT_ANIME
                    flags = Intent.FLAG_ACTIVITY_NEW_TASK or
                        Intent.FLAG_ACTIVITY_CLEAR_TOP
                    putExtra(
                        Constants.ANIME_SOURCE_EXTRA,
                        item.fonteId,
                    )
                    putExtra(
                        Constants.ANIME_URL_EXTRA,
                        item.animeUrl,
                    )
                },
                PendingIntent.FLAG_UPDATE_CURRENT or
                    PendingIntent.FLAG_IMMUTABLE,
            )
            linha.setOnClickPendingIntent(
                R.id.widget_item_raiz,
                abrirAnime,
            )
            visao.addView(R.id.widget_lista, linha)
        }
        return visao
    }

    private fun subtitulo(
        context: Context,
        item: ProximoEpisodioWidget,
    ): String {
        val episodio = item.episodioNome?.takeIf { it.isNotBlank() }
            ?: context.stringResource(
                MR.strings.ink_widget_episodio,
                formatarNumero(item.episodioNumero),
            )
        return if (item.atualizacao && item.encontradoEm > 0) {
            val data = DateFormat
                .getDateInstance(DateFormat.SHORT)
                .format(Date(item.encontradoEm))
            context.stringResource(
                MR.strings.ink_widget_novo_em,
                episodio,
                data,
            )
        } else {
            episodio
        }
    }

    private fun formatarNumero(numero: Double?): String {
        if (numero == null) return ""
        return if (numero % 1.0 == 0.0) {
            numero.toLong().toString()
        } else {
            numero.toString()
        }
    }

    private suspend fun capaBitmap(
        context: Context,
        fonteId: Long,
        capa: String?,
    ): Bitmap? {
        if (capa.isNullOrBlank()) return null
        return runCatching {
            val pedido = ImageRequest.Builder(context)
                // INKVERSE pacote 353: capa do widget
                // com a fonte junto, nao a URL crua.
                .data(
                    CapaFonteAnime(
                        fonteId = fonteId,
                        url = capa,
                        naBiblioteca = true,
                    ),
                )
                .size(96, 128)
                .build()
            context.imageLoader.execute(pedido).image
                ?.asDrawable(context.resources)
                ?.getBitmapOrNull()
        }.getOrNull()
    }

    companion object {
        // Chamado ao abrir o app, pra widget nao ficar
        // esperando a atualizacao de 30 minutos.
        fun atualizar(context: Context) {
            runCatching {
                val gerenciador = AppWidgetManager.getInstance(context)
                val ids = gerenciador.getAppWidgetIds(
                    ComponentName(
                        context,
                        WidgetProximosEpisodios::class.java,
                    ),
                )
                if (ids.isEmpty()) return
                val intent = Intent(
                    context,
                    WidgetProximosEpisodios::class.java,
                ).apply {
                    action = AppWidgetManager.ACTION_APPWIDGET_UPDATE
                    putExtra(AppWidgetManager.EXTRA_APPWIDGET_IDS, ids)
                }
                context.sendBroadcast(intent)
            }
        }
    }
}
