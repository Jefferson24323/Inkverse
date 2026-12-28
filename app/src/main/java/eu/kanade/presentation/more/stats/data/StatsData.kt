package eu.kanade.presentation.more.stats.data

sealed interface StatsData {

    data class Overview(
        val libraryMangaCount: Int,
        val completedMangaCount: Int,
        val totalReadDuration: Long,
    ) : StatsData

    data class Titles(
        val globalUpdateItemCount: Int,
        val startedMangaCount: Int,
        val localMangaCount: Int,
    ) : StatsData

    data class Chapters(
        val totalChapterCount: Int,
        val readChapterCount: Int,
        val downloadCount: Int,
    ) : StatsData

    data class Profile(
        val currentStreak: Int,
        val bestStreak: Int,
        val readingDays: List<Long>,
    ) : StatsData
    data class Trackers(
        val trackedTitleCount: Int,
        val meanScore: Double,
        val trackerCount: Int,
    ) : StatsData

    // INKVERSE auditoria 36: estatisticas de anime, contadas
    // em paralelo as de manga. Tempo assistido e estimativa
    // (duracao salva + posicao dos comecados); assistidos sem
    // duracao registrada vem contados a parte pra tela avisar.
    data class Anime(
        val biblioteca: Long,
        val episodiosAssistidos: Long,
        val tempoAssistidoMs: Long,
        val assistidosSemDuracao: Long,
        val episodiosBiblioteca: Long,
        val emAndamento: Long,
        val concluidos: Long,
        val historico: Long,
        val categorias: Long,
        val downloadsConcluidos: Long,
        val downloadsNaFila: Long,
        val downloadsBytes: Long,
        val fontesMaisAssistidas: List<Fonte>,
    ) : StatsData {
        data class Fonte(
            val nome: String,
            val assistidos: Long,
        )
    }
}
