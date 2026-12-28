package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import mihon.app.di.appGraph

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
