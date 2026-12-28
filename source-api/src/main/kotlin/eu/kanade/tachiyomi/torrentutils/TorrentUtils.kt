// Adaptado do AniZen (https://github.com/salmanbappi/AniZen),
// Apache 2.0.
package eu.kanade.tachiyomi.torrentutils

import eu.kanade.tachiyomi.torrentServer.TorrentServerApi
import eu.kanade.tachiyomi.torrentutils.model.DeadTorrentException
import eu.kanade.tachiyomi.torrentutils.model.TorrentFile
import eu.kanade.tachiyomi.torrentutils.model.TorrentInfo

/**
 * INKVERSE (auditoria 22): resolve torrent de verdade pelo motor
 * TorrServer embutido, igual ao AniZen. A extensao lista os
 * arquivos e devolve magnet com index=, que o player toca em
 * streaming. Torrent morto ou sem peers vira DeadTorrentException,
 * que a tela traduz pra portugues simples.
 */
object TorrentUtils {
    fun getTorrentInfo(
        url: String,
        title: String,
    ): TorrentInfo {
        return try {
            val torrent = TorrentServerApi.obterTorrent(url, title)
            TorrentInfo(
                torrent.title,
                torrent.fileStats.orEmpty().map { arquivo ->
                    TorrentFile(
                        arquivo.path,
                        arquivo.id ?: 0,
                        arquivo.length,
                        torrent.hash.orEmpty(),
                        torrent.trackers ?: emptyList(),
                    )
                },
                torrent.hash.orEmpty(),
                torrent.torrentSize ?: 0L,
                torrent.trackers ?: emptyList(),
            )
        } catch (e: Exception) {
            throw DeadTorrentException()
        }
    }
}
