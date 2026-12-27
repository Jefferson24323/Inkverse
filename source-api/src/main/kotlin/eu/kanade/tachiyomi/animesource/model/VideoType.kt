// Adaptado do AniZen (https://github.com/salmanbappi/AniZen), Apache 2.0.
package eu.kanade.tachiyomi.animesource.model

import kotlinx.serialization.Serializable

@Serializable
enum class VideoType {
    VIDEO,
    HLS,
    DASH,
}
