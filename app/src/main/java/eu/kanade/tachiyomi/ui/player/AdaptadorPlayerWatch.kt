package eu.kanade.tachiyomi.ui.player

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import app.inkverse.domain.watch.WatchEpisodeId
import app.inkverse.domain.watch.WatchPlaybackSnapshot
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoExtensaoAtivo
import mihon.app.di.appGraph

// INKVERSE pacote 213 (fatia da arquitetura): adaptador
// entre o player (MPV e Chromecast) e o WatchRepository.
// Quem chama ja esta fora da thread da tela
// (Dispatchers.IO em salvarPosicao/salvarPosicaoValores);
// aqui so traduz a leitura do motor pra snapshot do
// dominio e grava pelo repositorio, preservando tudo que
// o caminho antigo fazia: modo anonimo global e por
// extensao nao gravam nada, ponto de marcar como visto
// configuravel, terminou zera a posicao e sincroniza os
// trackers vinculados. Avanco de episodio e limpeza de
// download continuam em quem chama, sem mudar.
internal object AdaptadorPlayerWatch {

    suspend fun salvar(
        context: Context,
        animeId: Long,
        episodioId: Long,
        posicaoMs: Long,
        duracaoMs: Long,
    ) {
        if (animeId < 0 || episodioId < 0 || posicaoMs < 0) return
        if (modoAnonimoAtivo(context)) return
        val pontoVisto = runCatching {
            context.getSharedPreferences("inkverse_player", 0)
                .getInt("ponto_visto_percento", 90)
        }.getOrDefault(90).coerceIn(50, 100)
        val graph = context.applicationContext.appGraph
        // Anonimo por extensao: mesma conferencia do
        // caminho antigo, pela fonte dona do anime.
        val fonteId = runCatching {
            graph.database.animeQueries
                .getAnimeById(animeId) { id, _ -> id }
                .awaitAsOneOrNull()
        }.getOrNull()
        if (
            modoAnonimoExtensaoAtivo(
                context,
                fonteId?.let { AnimeFontes.fonte(it)?.pacote },
            )
        ) {
            return
        }
        val progresso = WatchPlaybackSnapshot(
            episodeId = WatchEpisodeId(episodioId),
            positionMs = posicaoMs,
            durationMs = duracaoMs.coerceAtLeast(0L),
            updatedAtEpochMs = System.currentTimeMillis(),
        ).toProgress(completionPercent = pontoVisto)
        graph.watchRepository.saveProgress(progresso)
        if (progresso.isFinished) {
            AnimeBanco.sincronizarTrackers(context, animeId)
        }
    }
}
