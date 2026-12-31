package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import mihon.app.di.appGraph
import tachiyomi.core.common.preference.getAndSet

// INKVERSE pacote 35: modo anonimo do anime e o mesmo do
// manga (interruptor em Mais, faixa no topo do app e
// notificacao pra desligar), sem preferencia paralela. Quem
// grava historico/assistido/posicao/ultima fonte do anime
// consulta aqui antes de gravar. Leitura ao vivo: desligar
// pelo aviso volta a gravar na hora, sem reiniciar o player.
fun modoAnonimoAtivo(context: Context): Boolean {
    return runCatching {
        context.applicationContext.appGraph.basePreferences.incognitoMode.get()
    }.getOrDefault(false)
}

// INKVERSE pacote 200: anonimo por extensao de anime,
// reusando a mesma preferencia do manga
// (incognitoExtensions, chave = pacote da extensao).
// Ligado nos detalhes da extensao, vale pra gravar
// progresso/historico e ultima fonte dessa extensao,
// igual ao manga pausar o historico da extensao.
fun modoAnonimoExtensaoAtivo(
    context: Context,
    pacote: String?,
): Boolean {
    if (modoAnonimoAtivo(context)) return true
    if (pacote.isNullOrBlank()) return false
    return runCatching {
        pacote in context.applicationContext.appGraph
            .sourcePreferences.incognitoExtensions.get()
    }.getOrDefault(false)
}

fun definirAnonimoExtensao(
    context: Context,
    pacote: String,
    ligado: Boolean,
) {
    runCatching {
        context.applicationContext.appGraph.sourcePreferences
            .incognitoExtensions.getAndSet { atuais ->
                if (ligado) atuais + pacote else atuais - pacote
            }
    }
}
