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
        val duracoesLimitadas: Long,
        val episodiosBiblioteca: Long,
        val emAndamento: Long,
        val concluidos: Long,
        val historico: Long,
        val categorias: Long,
        val downloadsConcluidos: Long,
        val downloadsNaFila: Long,
        val downloadsBytes: Long,
        val fontesMaisAssistidas: List<Fonte>,
        // INKVERSE pacote 206 (paridade, leva 14): o
        // perfil Seu universo soma o anime: dias em que
        // assistiu (sequencia e calendario junto da
        // leitura), vinculos de tracker e o bloco de
        // atualizacao automatica, igual ao do manga.
        val diasAssistidos: List<Long> = emptyList(),
        val animesVinculadosTracker: Long = 0L,
        val servicosTracker: Long = 0L,
        val atualizacaoAutomaticaLigada: Boolean = false,
        val atualizacaoAutomaticaIntervaloHoras: Int = 0,
        val atualizacaoAutomaticaLimite: Int = 0,
        val animesNaAtualizacaoAutomatica: Long = 0L,
    ) : StatsData {
        data class Fonte(
            val nome: String,
            val assistidos: Long,
        )
    }

    // INKVERSE pacote 169 (item 55 do PDF): retrospectiva
    // do ano com os numeros reais de leitura e anime. O
    // tempo assistido vem com teto por episodio (duracao
    // absurda de backup importado nao vira numero) e a tela
    // avisa que e estimativa. Generos e destaques so entram
    // quando o banco tem o dado; nada e inventado.
    data class Retrospectiva(
        val ano: Int,
        val capitulosLidos: Long,
        val obrasBiblioteca: Long,
        val tempoLeituraMs: Long,
        val generosLeitura: List<Genero>,
        val formatoMaisLido: String?,
        val obraMaisLida: Destaque?,
        // Parte de anime chega em paralelo, igual as
        // estatisticas de anime; null com carregando falso
        // quer dizer que a contagem falhou.
        val anime: AnimeRetrospectiva? = null,
        val animeCarregando: Boolean = true,
    ) {
        data class Genero(
            val nome: String,
            val total: Long,
        )

        data class Destaque(
            val titulo: String,
            val total: Long,
        )

        data class AnimeRetrospectiva(
            val animesBiblioteca: Long,
            val episodiosAssistidos: Long,
            val tempoAssistidoMs: Long,
            val duracoesLimitadas: Long,
            val generos: List<Genero>,
            val animeMaisAssistido: Destaque?,
        )
    }
}
