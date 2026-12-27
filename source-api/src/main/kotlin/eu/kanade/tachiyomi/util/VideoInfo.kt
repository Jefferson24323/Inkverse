// Adaptado do AniZen (https://github.com/salmanbappi/AniZen), Apache 2.0.

sealed class Video

data class VideoUrl(val url: String) : Video()
