package app.inkverse.feature.watch

// INKVERSE pacote 226 (Etapa 5 revisada): contratos por
// capacidade do INKVERSE Play, sem substituir o sistema
// de extensoes existente. Uma fonte declara os tipos de
// conteudo e as capacidades que suporta; quem chama valida
// antes de usar um metodo especifico. Extensao de anime
// atual continua valendo como ANIME, sem virar filme,
// serie ou dorama por presuncao.

/** Capacidades que uma fonte do Play pode declarar. */
public enum class PlayCapability {
    CATALOG,
    SEARCH,
    DETAILS,
    EPISODES,
    PLAYBACK,
    TRACKING,
}

/** Tipos e capacidades declarados por uma fonte do Play. */
public data class PlaySourceCapabilities(
    public val contentTypes: Set<WatchContentType>,
    public val capabilities: Set<PlayCapability>,
) {
    public fun supports(
        contentType: WatchContentType,
        capability: PlayCapability,
    ): Boolean =
        contentType in contentTypes && capability in capabilities

    public companion object {
        /**
         * Extensao de anime ja instalada: catalogo, busca,
         * detalhes, episodios e reproducao pelo motor de
         * anime existente. Acompanhamento e local.
         */
        public val LEGACY_ANIME: PlaySourceCapabilities =
            PlaySourceCapabilities(
                contentTypes = setOf(WatchContentType.ANIME),
                capabilities = setOf(
                    PlayCapability.CATALOG,
                    PlayCapability.SEARCH,
                    PlayCapability.DETAILS,
                    PlayCapability.EPISODES,
                    PlayCapability.PLAYBACK,
                ),
            )
    }
}
