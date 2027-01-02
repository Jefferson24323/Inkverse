# Pacote 352 - Estatisticas de habito,
# exportar diagnostico e distribuicao
# de notas, ultima fatia do AniZen.
#
# "Proximo" dele de 2027-01-02 07:37,
# fechando a fila registrada do AniZen
# (339). Fora da fila continuam: cor
# pela capa, assistente de IA,
# sincronizacao retirada por ele e
# Discord sem conta no app.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la as
# estatisticas tem "Temporal Patterns"
# (periodo preferido manha/tarde/noite/
# madrugada pela hora do historico,
# sessoes por semana nos ultimos 30 dias,
# destaque das ultimas 24h e dos ultimos
# 30 dias) e "Score Distribution"
# (barras 1 a 10 com quantos titulos
# avaliados). Exportar diagnostico nao
# existe la; aqui o Diagnostico ja copia
# e compartilha o relatorio (81), entao
# entra salvar o mesmo relatorio em
# arquivo .txt escolhido por ele.
#
# Aqui ja existia e nao foi refeito:
# estatisticas dos dois lados, perfil/
# sequencia/calendario, retrospectiva,
# Diagnostico/Testar fontes com copiar/
# compartilhar e nota por anime no
# monitoramento. O que faltava: habitos
# e distribuicao de notas nas
# estatisticas (mangas e animes, paridade
# dos dois lados) e exportar o
# diagnostico em arquivo.
#
# Calibrado pra biblioteca enorme dele:
# anime conta agregado no banco pelos
# episodios com ultima vez assistida
# (last_seen_at), sem carregar a
# biblioteca; manga usa o historico que
# a tela ja carregava pro perfil, uma
# vez so. Nota de manga vem dos trackers
# vinculados (media por obra, 1 a 10);
# nota de anime vem da nota local do
# monitoramento (1 a 10). Sem dado, a
# secao diz que ainda nao ha dado, nada
# e inventado.
#
# Diagnostico exportado nunca leva chave,
# token, senha nem lista da biblioteca:
# o relatorio (copiar, compartilhar e
# arquivo, o mesmo texto) tira titulo de
# download com erro, link e qualquer
# "token/senha/chave = valor" dos
# motivos antes de sair do aparelho.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 351\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 351 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


STATS_DATA = (
    "app/src/main/java/eu/kanade/presentation/"
    "more/stats/data/StatsData.kt"
)
STATS_STATE = (
    "app/src/main/java/eu/kanade/presentation/"
    "more/stats/StatsScreenState.kt"
)
STATS_VM = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/stats/StatsViewModel.kt"
)
STATS_UI = (
    "app/src/main/java/eu/kanade/presentation/"
    "more/stats/StatsScreenContent.kt"
)
BANCO = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/browse/anime/AnimeBanco.kt"
)
MONITORAMENTO = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/browse/anime/AnimeMonitoramento.kt"
)
DIAGNOSTICO = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/browse/anime/AnimeDiagnostico.kt"
)
ANIME_SQ = "data/src/main/sqldelight/tachiyomi/data/anime.sq"

# 1) Modelo: habitos e notas nas
#    estatisticas, pros dois lados.
editar(
    STATS_DATA,
    """    data class Trackers(
        val trackedTitleCount: Int,
        val meanScore: Double,
        val trackerCount: Int,
    ) : StatsData
""",
    """    data class Trackers(
        val trackedTitleCount: Int,
        val meanScore: Double,
        val trackerCount: Int,
    ) : StatsData

    // INKVERSE pacote 352 (ultima fatia do
    // AniZen, Apache 2.0 com credito):
    // habitos igual ao "Temporal Patterns"
    // de la. Periodo preferido pela hora
    // do historico (0 manha, 1 tarde,
    // 2 noite, 3 madrugada, -1 sem dado),
    // ritmo por semana nos ultimos 30
    // dias e destaque de 24h e de 30
    // dias. Sem historico, total zero e a
    // tela diz que ainda nao ha dado.
    data class Habitos(
        val periodoPreferido: Int,
        val porSemana: Double,
        val destaque24h: String?,
        val destaque30d: String?,
        val total: Long,
    )

    // Distribuicao de notas 1 a 10 igual ao
    // "Score Distribution" do AniZen:
    // distribuicao[0] e quantos tem nota
    // 1, ate distribuicao[9] com nota 10.
    data class Notas(
        val totalAvaliados: Long,
        val distribuicao: List<Long>,
    )
""",
)
editar(
    STATS_DATA,
    """        val animesNaAtualizacaoAutomatica: Long = 0L,
    ) : StatsData {
""",
    """        val animesNaAtualizacaoAutomatica: Long = 0L,
        // INKVERSE pacote 352: habitos e
        // notas do anime, contados em
        // paralelo igual ao resto.
        val habitos: Habitos? = null,
        val notas: Notas? = null,
    ) : StatsData {
""",
)
editar(
    STATS_STATE,
    """        val retrospectiva: StatsData.Retrospectiva? = null,
""",
    """        val retrospectiva: StatsData.Retrospectiva? = null,
        // INKVERSE pacote 352: habitos e
        // notas do manga; os do anime vao
        // dentro de StatsData.Anime.
        val habitos: StatsData.Habitos? = null,
        val notas: StatsData.Notas? = null,
""",
)

# 2) Consultas de habito do anime,
#    agregadas no banco pelos episodios
#    com ultima vez assistida. Sem
#    mudanca de esquema, sem migracao.
editar(
    ANIME_SQ,
    """ORDER BY dia;
""",
    """ORDER BY dia;

-- INKVERSE pacote 352 (ultima fatia do AniZen):
-- habitos de assistir agregados no banco, sem
-- carregar a biblioteca. Conta episodio pela
-- ultima vez assistida (last_seen_at), que e o
-- que o historico guarda por episodio.
getAnimeHabitHours:
SELECT CAST(strftime(
    '%H', last_seen_at / 1000, 'unixepoch',
    'localtime'
) AS INTEGER) AS hora, count(*) AS total
FROM anime_episode
WHERE last_seen_at IS NOT NULL AND last_seen_at > 0
GROUP BY hora;

getAnimeHabitWindow:
SELECT count(*) AS total,
    count(CASE WHEN last_seen_at > :desde30
        THEN 1 END) AS ultimos30,
    coalesce(min(last_seen_at), 0) AS primeiro
FROM anime_episode
WHERE last_seen_at IS NOT NULL AND last_seen_at > 0;

getAnimeTopWatched:
SELECT a.title AS titulo, count(*) AS total
FROM anime_episode e
JOIN anime a ON a.id = e.anime_id
WHERE e.last_seen_at IS NOT NULL
    AND e.last_seen_at > :desde
GROUP BY e.anime_id
ORDER BY total DESC, titulo
LIMIT 1;
""",
)

# 3) Nota local de todos os animes, pra
#    distribuicao. So os valores 1 a 10,
#    nenhuma url sai daqui.
editar(
    MONITORAMENTO,
    """    fun todosStatus(
""",
    """    // INKVERSE pacote 352: todas as notas
    // locais ja guardadas, so os valores
    // 1 a 10, pra distribuicao de notas
    // das estatisticas. Nenhuma url ou
    // titulo sai daqui.
    fun todasNotas(context: Context): List<Int> {
        return prefs(context).all.entries.mapNotNull {
            (chave, valor) ->
            if (!chave.startsWith("nota:")) {
                return@mapNotNull null
            }
            (valor as? Int)?.takeIf { it in 1..10 }
        }
    }

    fun todosStatus(
""",
)

# 4) Banco do anime: habitos e notas nas
#    estatisticas, com falha isolada (se
#    a contagem falhar, a secao some e o
#    resto das estatisticas continua).
editar(
    BANCO,
    """    val animesNaAtualizacaoAutomatica: Long = 0L,
)
""",
    """    val animesNaAtualizacaoAutomatica: Long = 0L,
    // INKVERSE pacote 352: habitos e notas
    // do anime pras estatisticas.
    val habitos: HabitosAnime? = null,
    val notas: NotasAnime? = null,
)

// INKVERSE pacote 352: periodo preferido
// (0 manha, 1 tarde, 2 noite, 3 madrugada,
// -1 sem dado), ritmo por semana nos
// ultimos 30 dias e destaque de 24h/30d,
// igual ao AniZen (Apache 2.0, credito).
data class HabitosAnime(
    val periodoPreferido: Int,
    val porSemana: Double,
    val destaque24h: String?,
    val destaque30d: String?,
    val total: Long,
)

data class NotasAnime(
    val totalAvaliados: Long,
    val distribuicao: List<Long>,
)
""",
)
editar(
    BANCO,
    """        val diasAssistidos = queries
            .getAnimeWatchedDays(deslocamentoMs)
            .awaitAsList()
""",
    """        val diasAssistidos = queries
            .getAnimeWatchedDays(deslocamentoMs)
            .awaitAsList()
        // INKVERSE pacote 352: habitos e
        // notas com falha isolada; se a
        // contagem falhar, so a secao some.
        val habitos = runCatching {
            val agora = System.currentTimeMillis()
            val diaMs = 86_400_000L
            val horas = queries.getAnimeHabitHours {
                    hora, total ->
                hora to total
            }.awaitAsList()
            val janela = queries.getAnimeHabitWindow(
                agora - 30 * diaMs,
            ) { total, ultimos30, primeiro ->
                Triple(total, ultimos30, primeiro)
            }.awaitAsOne()
            val horaTopo = horas.maxByOrNull { it.second }
                ?.first?.toInt()
            val periodo = when (horaTopo) {
                null -> -1
                in 5..11 -> 0
                in 12..17 -> 1
                in 18..22 -> 2
                else -> 3
            }
            val dias = if (janela.third > 0L) {
                ((agora - janela.third) / diaMs)
                    .coerceIn(7L, 30L)
            } else {
                30L
            }
            HabitosAnime(
                periodoPreferido = periodo,
                porSemana = if (janela.second > 0L) {
                    janela.second.toDouble() /
                        (dias.toDouble() / 7.0)
                } else {
                    0.0
                },
                destaque24h = queries
                    .getAnimeTopWatched(agora - diaMs) {
                            titulo, _ ->
                        titulo
                    }
                    .awaitAsOneOrNull(),
                destaque30d = queries
                    .getAnimeTopWatched(
                        agora - 30 * diaMs,
                    ) { titulo, _ ->
                        titulo
                    }
                    .awaitAsOneOrNull(),
                total = janela.first,
            )
        }.getOrNull()
        val notasLocais = runCatching {
            AnimeMonitoramento.todasNotas(context)
        }.getOrDefault(emptyList())
        val notas = NotasAnime(
            totalAvaliados = notasLocais.size.toLong(),
            distribuicao = (1..10).map { nota ->
                notasLocais.count { it == nota }.toLong()
            },
        )
""",
)
editar(
    BANCO,
    """            fontesMaisAssistidas = fontes,
        )
""",
    """            fontesMaisAssistidas = fontes,
            habitos = habitos,
            notas = notas,
        )
""",
)

# 5) ViewModel: habitos e notas do manga
#    do historico e dos trackers que a
#    tela ja carregava; anime mapeado do
#    banco.
editar(
    STATS_VM,
    """import tachiyomi.domain.history.interactor.GetTotalReadDuration
""",
    """import tachiyomi.domain.history.interactor.GetTotalReadDuration
import tachiyomi.domain.history.model.HistoryWithRelations
""",
)
editar(
    STATS_VM,
    """import tachiyomi.source.local.isLocal
""",
    """import tachiyomi.source.local.isLocal
import kotlin.math.roundToInt
""",
)
editar(
    STATS_VM,
    """            val profileStatData = getProfileStatData()
""",
    """            // INKVERSE pacote 352: historico
            // carregado uma vez so, pro perfil
            // e pros habitos de leitura.
            val historico = getHistory.subscribe("")
                .first()
            val profileStatData =
                getProfileStatData(historico)
            val habitosStatData =
                getHabitosManga(historico)
            val notasStatData =
                getNotasManga(scoredMangaTrackerMap)
""",
)
editar(
    STATS_VM,
    """                    retrospectiva = retrospectivaStatData,
                )
""",
    """                    retrospectiva = retrospectivaStatData,
                    habitos = habitosStatData,
                    notas = notasStatData,
                )
""",
)
editar(
    STATS_VM,
    """                animesNaAtualizacaoAutomatica =
                dados.animesNaAtualizacaoAutomatica,
            )
""",
    """                animesNaAtualizacaoAutomatica =
                dados.animesNaAtualizacaoAutomatica,
                habitos = dados.habitos?.let { habitos ->
                    StatsData.Habitos(
                        periodoPreferido =
                        habitos.periodoPreferido,
                        porSemana = habitos.porSemana,
                        destaque24h = habitos.destaque24h,
                        destaque30d = habitos.destaque30d,
                        total = habitos.total,
                    )
                },
                notas = dados.notas?.let { notas ->
                    StatsData.Notas(
                        totalAvaliados =
                        notas.totalAvaliados,
                        distribuicao = notas.distribuicao,
                    )
                },
            )
""",
)
editar(
    STATS_VM,
    """    private suspend fun getProfileStatData(): StatsData.Profile {
        val timeZone = java.util.TimeZone.getDefault()
        fun epochDay(millis: Long): Long {
            return (millis + timeZone.getOffset(millis)) / 86_400_000L
        }
        val readingDays = getHistory.subscribe("")
            .first()
            .mapNotNull { it.readAt?.toEpochMilliseconds() }
""",
    """    // INKVERSE pacote 352: habitos de
    // leitura igual ao AniZen (Apache 2.0,
    // credito): periodo preferido pela
    // hora, ritmo por semana nos ultimos
    // 30 dias e destaque de 24h e de 30d,
    // do historico ja carregado.
    private fun getHabitosManga(
        historico: List<HistoryWithRelations>,
    ): StatsData.Habitos {
        val agora = System.currentTimeMillis()
        val diaMs = 86_400_000L
        val tempos = historico.mapNotNull {
            it.readAt?.toEpochMilliseconds()
        }.filter { it > 0L }
        val horaTopo = tempos.map { tempo ->
            java.util.Calendar.getInstance().apply {
                timeInMillis = tempo
            }.get(java.util.Calendar.HOUR_OF_DAY)
        }.groupingBy { it }.eachCount()
            .maxByOrNull { it.value }?.key
        val periodo = when (horaTopo) {
            null -> -1
            in 5..11 -> 0
            in 12..17 -> 1
            in 18..22 -> 2
            else -> 3
        }
        val ultimos30 = tempos.count {
            it > agora - 30 * diaMs
        }
        val primeiro = tempos.minOrNull() ?: 0L
        val dias = if (primeiro > 0L) {
            ((agora - primeiro) / diaMs).coerceIn(7L, 30L)
        } else {
            30L
        }
        fun destaque(desde: Long): String? {
            return historico.filter {
                (it.readAt?.toEpochMilliseconds() ?: 0L) >
                    desde
            }.groupingBy { it.mangaId }.eachCount()
                .maxByOrNull { it.value }
                ?.let { topo ->
                    historico.firstOrNull {
                        it.mangaId == topo.key
                    }?.title
                }
        }
        return StatsData.Habitos(
            periodoPreferido = periodo,
            porSemana = if (ultimos30 > 0) {
                ultimos30.toDouble() /
                    (dias.toDouble() / 7.0)
            } else {
                0.0
            },
            destaque24h = destaque(agora - diaMs),
            destaque30d = destaque(agora - 30 * diaMs),
            total = tempos.size.toLong(),
        )
    }

    // INKVERSE pacote 352: distribuicao de
    // notas do manga pelos trackers
    // vinculados, media por obra arredondada
    // pra 1 a 10, igual ao AniZen.
    private fun getNotasManga(
        scoredMangaTrackerMap: Map<Long, List<Track>>,
    ): StatsData.Notas {
        val notas = scoredMangaTrackerMap.values.map {
            tracks ->
            tracks.map(::get10PointScore).average()
                .roundToInt().coerceIn(1, 10)
        }
        return StatsData.Notas(
            totalAvaliados = notas.size.toLong(),
            distribuicao = (1..10).map { nota ->
                notas.count { it == nota }.toLong()
            },
        )
    }

    private fun getProfileStatData(
        historico: List<HistoryWithRelations>,
    ): StatsData.Profile {
        val timeZone = java.util.TimeZone.getDefault()
        fun epochDay(millis: Long): Long {
            return (millis + timeZone.getOffset(millis)) / 86_400_000L
        }
        val readingDays = historico
            .mapNotNull { it.readAt?.toEpochMilliseconds() }
""",
)

# 6) Tela: secoes de habitos e notas nos
#    dois lados, nos mesmos cartoes.
editar(
    STATS_UI,
    """import androidx.compose.foundation.layout.fillMaxWidth
""",
    """import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
""",
)
editar(
    STATS_UI,
    """            item {
                TrackerStats(state.trackers)
            }
""",
    """            item {
                TrackerStats(state.trackers)
            }
            item {
                HabitosSection(state.habitos)
            }
            item {
                NotasSection(state.notas)
            }
""",
)
editar(
    STATS_UI,
    """    // INKVERSE pacote 206: bloco de trackers e de
""",
    """    item {
        HabitosSection(data.habitos)
    }
    item {
        NotasSection(data.notas)
    }
    // INKVERSE pacote 206: bloco de trackers e de
""",
)
editar(
    STATS_UI,
    """private fun notaTempoAnime(
""",
    """// INKVERSE pacote 352 (ultima fatia do
// AniZen, Apache 2.0 com credito): habitos
// igual ao "Temporal Patterns" de la, nos
// dois lados. Sem historico, diz que ainda
// nao ha dado em vez de inventar numero.
@Composable
private fun LazyItemScope.HabitosSection(
    data: StatsData.Habitos?,
) {
    SectionCard {
        Text(
            text = stringResource(
                MR.strings.ink_stats_habitos,
            ),
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold,
        )
        Spacer(Modifier.height(12.dp))
        if (data == null || data.total == 0L) {
            Text(
                text = stringResource(
                    MR.strings.ink_stats_habitos_sem_dados,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme
                    .colorScheme.onSurfaceVariant,
            )
        } else {
            Row {
                StatsItem(
                    stringResource(
                        when (data.periodoPreferido) {
                            0 -> MR.strings.ink_stats_manha
                            1 -> MR.strings.ink_stats_tarde
                            2 -> MR.strings.ink_stats_noite
                            3 -> MR.strings
                                .ink_stats_madrugada
                            else -> MR.strings
                                .ink_stats_habitos_sem_dados
                        },
                    ),
                    stringResource(
                        MR.strings
                            .ink_stats_periodo_preferido,
                    ),
                )
                StatsItem(
                    "%.1f".format(
                        Locale.getDefault(),
                        data.porSemana,
                    ),
                    stringResource(
                        MR.strings.ink_stats_por_semana,
                    ),
                )
                StatsItem(
                    formatarNumeroLongoInkverse(data.total),
                    stringResource(
                        MR.strings.ink_stats_total_historico,
                    ),
                )
            }
            if (data.destaque24h != null) {
                Spacer(Modifier.height(8.dp))
                Text(
                    text = stringResource(
                        MR.strings.ink_stats_destaque_24h,
                    ) + ": " + data.destaque24h,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme
                        .colorScheme.onSurfaceVariant,
                    maxLines = 1,
                )
            }
            if (data.destaque30d != null) {
                Spacer(Modifier.height(4.dp))
                Text(
                    text = stringResource(
                        MR.strings.ink_stats_destaque_30d,
                    ) + ": " + data.destaque30d,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme
                        .colorScheme.onSurfaceVariant,
                    maxLines = 1,
                )
            }
        }
    }
}

// INKVERSE pacote 352: distribuicao de
// notas 1 a 10 em barras roxo/ciano, igual
// ao "Score Distribution" do AniZen, nos
// dois lados. Sem nota, diz que ainda nao
// ha dado.
@Composable
private fun LazyItemScope.NotasSection(
    data: StatsData.Notas?,
) {
    SectionCard {
        Text(
            text = stringResource(
                MR.strings.ink_stats_notas,
            ),
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold,
        )
        Spacer(Modifier.height(12.dp))
        if (data == null || data.totalAvaliados == 0L) {
            Text(
                text = stringResource(
                    MR.strings.ink_stats_notas_sem_dados,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme
                    .colorScheme.onSurfaceVariant,
            )
        } else {
            val maior = data.distribuicao.maxOrNull()
                ?.coerceAtLeast(1L) ?: 1L
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(140.dp),
                horizontalArrangement =
                    Arrangement.spacedBy(6.dp),
                verticalAlignment = Alignment.Bottom,
            ) {
                data.distribuicao.forEachIndexed {
                        indice, total ->
                    Column(
                        modifier = Modifier.weight(1f),
                        horizontalAlignment =
                            Alignment.CenterHorizontally,
                    ) {
                        if (total > 0L) {
                            Text(
                                text =
                                    formatarNumeroLongoInkverse(
                                        total,
                                    ),
                                style = MaterialTheme
                                    .typography.labelSmall,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme
                                    .colorScheme.primary,
                                maxLines = 1,
                            )
                        }
                        Spacer(Modifier.height(4.dp))
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .fillMaxHeight(
                                    (total.toFloat() /
                                        maior.toFloat())
                                        .coerceAtLeast(0.02f),
                                )
                                .clip(
                                    RoundedCornerShape(
                                        topStart = 6.dp,
                                        topEnd = 6.dp,
                                    ),
                                )
                                .background(
                                    Brush.verticalGradient(
                                        listOf(
                                            InkRoxo,
                                            InkCiano,
                                        ),
                                    ),
                                ),
                        )
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = (indice + 1).toString(),
                            style = MaterialTheme
                                .typography.labelMedium,
                            fontWeight = if (total > 0L) {
                                FontWeight.Bold
                            } else {
                                FontWeight.Normal
                            },
                        )
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Text(
                text = stringResource(
                    MR.strings.ink_stats_notas_base,
                    formatarNumeroLongoInkverse(
                        data.totalAvaliados,
                    ),
                ),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme
                    .colorScheme.onSurfaceVariant,
                textAlign = TextAlign.Center,
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

private fun notaTempoAnime(
""",
)

# 7) Diagnostico: exportar o relatorio em
#    arquivo .txt escolhido por ele, e o
#    relatorio sem titulo de biblioteca,
#    sem link e sem segredo.
editar(
    DIAGNOSTICO,
    """import android.os.Build
""",
    """import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
""",
)
editar(
    DIAGNOSTICO,
    """import mihon.icons.materialsymbols.rounded.ContentCopy
""",
    """import mihon.icons.materialsymbols.rounded.ContentCopy
import mihon.icons.materialsymbols.rounded.Download
""",
)
editar(
    DIAGNOSTICO,
    """    val tituloDiagnostico =
        stringResource(MR.strings.ink_diagnostico)
""",
    """    val tituloDiagnostico =
        stringResource(MR.strings.ink_diagnostico)
    // INKVERSE pacote 352: exportar o mesmo
    // relatorio em arquivo .txt no lugar
    // que ele escolher. O texto ja sai sem
    // chave, token, senha nem lista da
    // biblioteca (montarRelatorio limpa).
    var relatorioExportar by remember {
        mutableStateOf<String?>(null)
    }
    val exportarLauncher =
        rememberLauncherForActivityResult(
            contract = ActivityResultContracts
                .CreateDocument("text/plain"),
        ) { uri ->
            val textoExportar = relatorioExportar
            relatorioExportar = null
            if (uri != null && textoExportar != null) {
                val gravou = runCatching {
                    context.contentResolver
                        .openOutputStream(uri)
                        ?.use { saida ->
                            saida.write(
                                textoExportar
                                    .toByteArray(
                                        Charsets.UTF_8,
                                    ),
                            )
                        } ?: error("sem saida")
                }.isSuccess
                context.toast(
                    if (gravou) {
                        MR.strings
                            .ink_diagnostico_exportado
                    } else {
                        MR.strings
                            .ink_diagnostico_exportar_erro
                    },
                )
            }
        }
""",
)
editar(
    DIAGNOSTICO,
    """                    onCompartilhar = {
                        val intent = Intent(Intent.ACTION_SEND).apply {
                            type = "text/plain"
                            putExtra(Intent.EXTRA_TEXT, relatorio)
                        }
                        runCatching {
                            context.startActivity(
                                Intent.createChooser(intent, null),
                            )
                        }
                    },
""",
    """                    onCompartilhar = {
                        val intent = Intent(Intent.ACTION_SEND).apply {
                            type = "text/plain"
                            putExtra(Intent.EXTRA_TEXT, relatorio)
                        }
                        runCatching {
                            context.startActivity(
                                Intent.createChooser(intent, null),
                            )
                        }
                    },
                    onExportar = {
                        relatorioExportar = relatorio
                        runCatching {
                            exportarLauncher.launch(
                                "inkverse-diagnostico.txt",
                            )
                        }
                    },
""",
)
editar(
    DIAGNOSTICO,
    """    onCopiar: () -> Unit,
    onCompartilhar: () -> Unit,
): List<Preference> {
""",
    """    onCopiar: () -> Unit,
    onCompartilhar: () -> Unit,
    onExportar: () -> Unit,
): List<Preference> {
""",
)
editar(
    DIAGNOSTICO,
    """                    onClick = onCompartilhar,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_app_aparelho),
""",
    """                    onClick = onCompartilhar,
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_exportar,
                    ),
                    widget = {
                        IconButton(onClick = onExportar) {
                            Icon(
                                imageVector =
                                MaterialSymbols.Rounded.Download,
                                tint = MaterialTheme.colorScheme.primary,
                                contentDescription = stringResource(
                                    MR.strings
                                        .ink_diagnostico_exportar,
                                ),
                            )
                        }
                    },
                    onClick = onExportar,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_app_aparelho),
""",
)
# Relatorio limpo: motivo sem link nem
# segredo, download com erro sem titulo.
editar(
    DIAGNOSTICO,
    """// Mesmo relatorio da tela, em texto simples pra copiar ou
// compartilhar quando der problema. So o que ja aparece na
// tela, nenhum dado pessoal alem disso.
""",
    """// INKVERSE pacote 352: motivo que sai no
// relatorio sem link e sem segredo. Link
// de loja/fonte pode carregar chave na
// query, e motivo de erro pode repetir
// token ou senha; nada disso sai daqui.
private fun limparMotivoDiagnostico(
    motivo: String,
): String {
    return motivo
        .replace(Regex("https?://\\\\S+"), "[link]")
        .replace(
            Regex(
                "(?i)(token|senha|password|chave|key)" +
                    "\\\\s*[:=]\\\\s*\\\\S+",
            ),
            "$1: [oculto]",
        )
}

// Mesmo relatorio da tela, em texto simples pra copiar,
// compartilhar ou exportar em arquivo quando der problema.
// Nunca leva chave, token, senha nem lista da biblioteca:
// titulo de download com erro vira generico e motivo passa
// por limparMotivoDiagnostico.
""",
)
editar(
    DIAGNOSTICO,
    """                "- " + repositorio.nome + ": " +
                    stringResource(MR.strings.ink_diagnostico_nao_lendo) +
                    ": " + (repositorio.erro ?: "")
""",
    """                "- " + repositorio.nome + ": " +
                    stringResource(MR.strings.ink_diagnostico_nao_lendo) +
                    ": " + limparMotivoDiagnostico(
                        repositorio.erro ?: "",
                    )
""",
)
editar(
    DIAGNOSTICO,
    """        for (teste in testes) {
            linhas += "- " + teste.nome + ": " + textoTesteFonte(teste)
        }
""",
    """        for (teste in testes) {
            linhas += "- " + teste.nome + ": " +
                limparMotivoDiagnostico(
                    textoTesteFonte(teste),
                )
        }
""",
)
editar(
    DIAGNOSTICO,
    """        for ((titulo, motivo) in erros) {
            linhas += "- " + titulo + ": " + motivo
        }
""",
    """        val titulosDownload = dados.downloadsComErro
            .map { it.first }.toSet()
        for ((titulo, motivo) in erros) {
            // Titulo da biblioteca nao sai no
            // relatorio: download com erro vira
            // generico, so o motivo limpo fica.
            val tituloRelatorio = if (
                titulo in titulosDownload
            ) {
                stringResource(
                    MR.strings
                        .ink_diagnostico_download_com_erro,
                )
            } else {
                titulo
            }
            linhas += "- " + tituloRelatorio + ": " +
                limparMotivoDiagnostico(motivo)
        }
""",
)

# 8) Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        ("ink_stats_habitos", "Habits"),
        (
            "ink_stats_habitos_sem_dados",
            "No history yet to show habits.",
        ),
        ("ink_stats_periodo_preferido", "Preferred time"),
        ("ink_stats_manha", "Morning"),
        ("ink_stats_tarde", "Afternoon"),
        ("ink_stats_noite", "Evening"),
        ("ink_stats_madrugada", "Late night"),
        ("ink_stats_por_semana", "Per week (30 days)"),
        ("ink_stats_total_historico", "In history"),
        ("ink_stats_destaque_24h", "Top in the last 24h"),
        ("ink_stats_destaque_30d", "Top in the last 30 days"),
        ("ink_stats_notas", "Score distribution"),
        (
            "ink_stats_notas_sem_dados",
            "No rated titles yet.",
        ),
        (
            "ink_stats_notas_base",
            "Based on %1$s rated titles",
        ),
        (
            "ink_diagnostico_exportar",
            "Export report to a file",
        ),
        ("ink_diagnostico_exportado", "Report exported."),
        (
            "ink_diagnostico_exportar_erro",
            "Could not export the report.",
        ),
        (
            "ink_diagnostico_download_com_erro",
            "Download with an error",
        ),
    ],
    "pt-rBR": [
        ("ink_stats_habitos", "Hábitos"),
        (
            "ink_stats_habitos_sem_dados",
            "Ainda não há histórico pra mostrar os hábitos.",
        ),
        ("ink_stats_periodo_preferido", "Período preferido"),
        ("ink_stats_manha", "Manhã"),
        ("ink_stats_tarde", "Tarde"),
        ("ink_stats_noite", "Noite"),
        ("ink_stats_madrugada", "Madrugada"),
        ("ink_stats_por_semana", "Por semana (30 dias)"),
        ("ink_stats_total_historico", "No histórico"),
        (
            "ink_stats_destaque_24h",
            "Destaque das últimas 24h",
        ),
        (
            "ink_stats_destaque_30d",
            "Destaque dos últimos 30 dias",
        ),
        ("ink_stats_notas", "Distribuição de notas"),
        (
            "ink_stats_notas_sem_dados",
            "Ainda não há título avaliado.",
        ),
        (
            "ink_stats_notas_base",
            "Com base em %1$s título(s) avaliado(s)",
        ),
        (
            "ink_diagnostico_exportar",
            "Exportar relatório em arquivo",
        ),
        (
            "ink_diagnostico_exportado",
            "Relatório exportado.",
        ),
        (
            "ink_diagnostico_exportar_erro",
            "Não deu pra exportar o relatório.",
        ),
        (
            "ink_diagnostico_download_com_erro",
            "Download com erro",
        ),
    ],
    "pt": [
        ("ink_stats_habitos", "Hábitos"),
        (
            "ink_stats_habitos_sem_dados",
            "Ainda não há histórico para mostrar os hábitos.",
        ),
        ("ink_stats_periodo_preferido", "Período preferido"),
        ("ink_stats_manha", "Manhã"),
        ("ink_stats_tarde", "Tarde"),
        ("ink_stats_noite", "Noite"),
        ("ink_stats_madrugada", "Madrugada"),
        ("ink_stats_por_semana", "Por semana (30 dias)"),
        ("ink_stats_total_historico", "No histórico"),
        (
            "ink_stats_destaque_24h",
            "Destaque das últimas 24h",
        ),
        (
            "ink_stats_destaque_30d",
            "Destaque dos últimos 30 dias",
        ),
        ("ink_stats_notas", "Distribuição de notas"),
        (
            "ink_stats_notas_sem_dados",
            "Ainda não há título avaliado.",
        ),
        (
            "ink_stats_notas_base",
            "Com base em %1$s título(s) avaliado(s)",
        ),
        (
            "ink_diagnostico_exportar",
            "Exportar relatório em ficheiro",
        ),
        (
            "ink_diagnostico_exportado",
            "Relatório exportado.",
        ),
        (
            "ink_diagnostico_exportar_erro",
            "Não foi possível exportar o relatório.",
        ),
        (
            "ink_diagnostico_download_com_erro",
            "Download com erro",
        ),
    ],
}
for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    for nome, valor in textos:
        if f'name="{nome}"' in texto:
            continue
        linhas = texto.splitlines(keepends=True)
        nomes_grupo = [n for n, _ in textos]
        for i, linha in enumerate(linhas):
            if 'name="ink_stats_anime_atualizacao_limite"' in linha:
                antes = nomes_grupo[: nomes_grupo.index(nome)]
                j = i + 1
                while j < len(linhas) and any(
                    f'name="{n}"' in linhas[j] for n in antes
                ):
                    j += 1
                linhas.insert(
                    j,
                    f'    <string name="{nome}">{valor}</string>\n',
                )
                break
        else:
            print(f"Ancora de texto nao achada em {caminho}")
            sys.exit(1)
        texto = "".join(linhas)
    p.write_text(texto, encoding="utf-8")

# 9) Documento da fatia.
criar(
    "docs/architecture/INKVERSE-HABITOS-DIAGNOSTICO-NOTAS-352.md",
    """# Habitos, diagnostico e notas (352)

"Proximo" dele de 2027-01-02 07:37,
fechando a fila registrada do AniZen
(339): estatisticas de habito, exportar
diagnostico e distribuicao de notas.
Fora da fila continuam cor pela capa,
assistente de IA, sincronizacao retirada
por ele e Discord sem conta no app.

AniZen conferido no repositorio
(github.com/salmanbappi/AniZen, LICENSE
Apache 2.0, adaptar com credito): la as
estatisticas tem "Temporal Patterns"
(periodo preferido pela hora do
historico, sessoes por semana nos
ultimos 30 dias, destaque de 24h e de
30 dias) e "Score Distribution" (barras
1 a 10). Exportar diagnostico nao
existe la.

Aqui ja existia e nao foi refeito:
estatisticas dos dois lados, perfil,
sequencia, calendario, retrospectiva,
Diagnostico/Testar fontes com copiar e
compartilhar, e nota por anime no
monitoramento. Entrou: habitos e
distribuicao de notas nas estatisticas
dos dois lados e exportar o diagnostico
em arquivo .txt escolhido por ele.

Calibrado pra biblioteca enorme: anime
conta agregado no banco pelos episodios
com ultima vez assistida, sem carregar a
biblioteca e sem migracao; manga usa o
historico que a tela ja carregava, uma
vez so. Nota de manga vem dos trackers
vinculados (media por obra, 1 a 10);
nota de anime vem da nota local do
monitoramento. Sem dado, a secao diz
que ainda nao ha dado.

Diagnostico exportado nunca leva chave,
token, senha nem lista da biblioteca: o
mesmo relatorio de copiar, compartilhar
e arquivo tira titulo de download com
erro, link e "token/senha/chave = valor"
dos motivos antes de sair do aparelho.

Fila do AniZen fechada com esta fatia.
""",
    "Habitos, diagnostico e notas (352)",
)

# 10) CHANGELOG e NOVIDADES.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 352\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 352\n"
        + "- Estatisticas de habito, exportar\n"
        + "  diagnostico e distribuicao de\n"
        + "  notas, proximo dele de 2027-01-02\n"
        + "  fechando a fila registrada do\n"
        + "  AniZen (339). AniZen conferido\n"
        + "  (Apache 2.0, credito): Temporal\n"
        + "  Patterns e Score Distribution nas\n"
        + "  estatisticas. Aqui habitos (periodo\n"
        + "  preferido, ritmo por semana em 30\n"
        + "  dias, destaque 24h/30d) e notas\n"
        + "  1 a 10 em barras nos dois lados;\n"
        + "  anime agregado no banco sem\n"
        + "  migracao, manga do historico ja\n"
        + "  carregado e dos trackers, nota de\n"
        + "  anime da nota local. Diagnostico\n"
        + "  exporta o relatorio em .txt e o\n"
        + "  relatorio sai sem chave, token,\n"
        + "  senha, link nem titulo da\n"
        + "  biblioteca. Textos novos nos tres\n"
        + "  idiomas. Fila do AniZen fechada.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "As estatísticas ganharam seus hábitos"
if guarda not in texto:
    item = (
        "- " + guarda + " e a distribuição "
        "de notas, nos mangás e nos animes: "
        "período preferido, ritmo por semana, "
        "destaque das últimas 24h e dos "
        "últimos 30 dias, e as notas de 1 a "
        "10 em barras. E o Diagnóstico agora "
        "exporta o relatório em arquivo, sem "
        "chave, senha nem lista da sua "
        "biblioteca.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Statistics now show your habits" not in texto:
    item = (
        "- Statistics now show your habits "
        "and score distribution, for manga "
        "and anime: preferred time, pace per "
        "week, top title in the last 24h and "
        "30 days, and scores from 1 to 10 as "
        "bars. Diagnostics can also export "
        "its report to a file, with no key, "
        "password or library list in it.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 352 aplicado.")
