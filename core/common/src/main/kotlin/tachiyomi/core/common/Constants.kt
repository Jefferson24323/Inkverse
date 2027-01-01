package tachiyomi.core.common

object Constants {
    const val URL_HELP = "https://mihon.app/docs/guides/troubleshooting/"
    const val URL_HELP_UPCOMING = "https://mihon.app/docs/faq/updates/upcoming"
    const val URL_DONATE_PATREON = "https://patreon.com/mihon/membership"
    const val URL_DONATE_OPENCOLLECTIVE = "https://opencollective.com/mihon/contribute"
    const val URL_DISCORD = "https://discord.gg/mihon"

    // INKVERSE pacote 315: convite permanente
    // da comunidade no Discord dele. Vazia
    // ate ele mandar o link; sem link, a
    // entrada na tela Mais diz que abre em
    // breve. Preencher so esta linha.
    const val URL_COMUNIDADE_DISCORD = ""

    const val MANGA_EXTRA = "manga"

    const val MAIN_ACTIVITY = "eu.kanade.tachiyomi.ui.main.MainActivity"

    // Shortcut actions
    const val SHORTCUT_LIBRARY = "eu.kanade.tachiyomi.SHOW_LIBRARY"
    const val SHORTCUT_MANGA = "eu.kanade.tachiyomi.SHOW_MANGA"
    const val SHORTCUT_UPDATES = "eu.kanade.tachiyomi.SHOW_RECENTLY_UPDATED"
    const val SHORTCUT_HISTORY = "eu.kanade.tachiyomi.SHOW_RECENTLY_READ"
    const val SHORTCUT_SOURCES = "eu.kanade.tachiyomi.SHOW_CATALOGUES"
    const val SHORTCUT_EXTENSIONS = "eu.kanade.tachiyomi.EXTENSIONS"
    const val SHORTCUT_DOWNLOADS = "eu.kanade.tachiyomi.SHOW_DOWNLOADS"

    // INKVERSE pacote 97: atalhos ao segurar o icone
    // (item 25 do PDF de sugestoes).
    const val SHORTCUT_INICIO = "eu.kanade.tachiyomi.SHOW_INICIO"
    const val SHORTCUT_ANIME_LIBRARY = "eu.kanade.tachiyomi.SHOW_ANIME_LIBRARY"
    const val SHORTCUT_ANIME_DOWNLOADS = "eu.kanade.tachiyomi.SHOW_ANIME_DOWNLOADS"
    const val SHORTCUT_ANIME_SEARCH = "eu.kanade.tachiyomi.SHOW_ANIME_SEARCH"

    // INKVERSE pacote 196: notificacao de episodios
    // novos abre direto nas Atualizacoes de anime.
    const val SHORTCUT_ANIME_UPDATES = "eu.kanade.tachiyomi.SHOW_ANIME_UPDATES"

    // INKVERSE pacote 205: abrir o anime certo (widget,
    // notificacao por obra), igual ao SHORTCUT_MANGA, e
    // atalho de Historico de anime igual ao de manga.
    const val SHORTCUT_ANIME = "eu.kanade.tachiyomi.SHOW_ANIME"
    const val ANIME_SOURCE_EXTRA = "anime_source"
    const val ANIME_URL_EXTRA = "anime_url"
    const val SHORTCUT_ANIME_HISTORY =
        "eu.kanade.tachiyomi.SHOW_ANIME_HISTORY"
}
