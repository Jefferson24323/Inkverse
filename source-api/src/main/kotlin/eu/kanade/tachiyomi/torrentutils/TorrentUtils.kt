// Adaptado do AniZen (https://github.com/salmanbappi/AniZen), Apache 2.0.
package eu.kanade.tachiyomi.torrentutils

import eu.kanade.tachiyomi.torrentutils.model.DeadTorrentException
import eu.kanade.tachiyomi.torrentutils.model.TorrentInfo

/**
 * INKVERSE: o AniZen resolve torrent com um servidor proprio; o INKVERSE
 * nao tem esse motor, entao torrent nao toca (a tela avisa em vez de travar).
 * A assinatura fica igual a da API pra extensao compilar/carregar.
 */
object TorrentUtils {
    fun getTorrentInfo(
        url: String,
        title: String,
    ): TorrentInfo {
        throw DeadTorrentException()
    }
}
