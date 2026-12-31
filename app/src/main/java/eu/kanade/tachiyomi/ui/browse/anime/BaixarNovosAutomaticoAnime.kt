package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import kotlinx.coroutines.CancellationException

// INKVERSE pacote 198 (paridade manga x anime, leva 6):
// baixar episodio novo automaticamente, igual ao
// "baixar capitulos novos" do manga
// (FilterChaptersForDownload): categorias incluir/
// excluir, so nao assistidos e teto por rodada. Nasce
// DESLIGADO por causa da biblioteca gigante dele; quem
// liga e ele, em Mais -> Downloads de anime. Respeita
// Wi-Fi, madrugada, limite de espaco, so carregando e
// modo anonimo: fora das condicoes nem resolve servidor.
// Anime de categoria protegida nao entra (a fila de
// downloads mostraria o titulo). Quem ja esta baixado,
// na fila, pausado ou com erro nao duplica nem e
// reativado sozinho. Devolve quantos entraram na fila.
suspend fun baixarEpisodiosNovosAutomatico(
    context: Context,
    episodioIds: List<Long>,
): Int {
    val app = context.applicationContext
    if (episodioIds.isEmpty()) return 0
    if (!AnimeDownloads.baixarNovosAutomatico(app)) return 0
    if (modoAnonimoAtivo(app)) return 0
    if (!AnimeDownloads.podeBaixarAutomaticoAgora(app)) return 0
    val ids = episodioIds.toSet()
    val itens = runCatching { AnimeBanco.atualizações(app) }
        .getOrDefault(emptyList())
        .filter { it.episodioId in ids }
    if (itens.isEmpty()) return 0
    val incluir = AnimeDownloads.baixarNovosCategoriasIncluir(app)
    val excluir = AnimeDownloads.baixarNovosCategoriasExcluir(app)
    val soNaoAssistidos =
        AnimeDownloads.baixarNovosSoNaoAssistidos(app)
    val teto = AnimeDownloads.baixarNovosTeto(app)
    val categoriasCache = mutableMapOf<Long, Set<Long>>()
    val episodiosCache =
        mutableMapOf<Long, Map<String, EpisodioSalvo>>()
    var considerados = 0
    var entraram = 0
    for (item in itens) {
        if (considerados >= teto) break
        try {
            val categorias = categoriasCache.getOrPut(item.animeId) {
                runCatching {
                    AnimeBanco.categoriasDoAnime(app, item.animeId)
                }.getOrDefault(emptySet())
                    .ifEmpty { setOf(0L) }
            }
            // Igual ao manga: excluida manda; sem incluir
            // escolhido vale todas; com incluir, so as dele.
            val categoriaOk = when {
                categorias.any { it in excluir } -> false
                incluir.isEmpty() -> true
                else -> categorias.any { it in incluir }
            }
            if (!categoriaOk) continue
            if (soNaoAssistidos) {
                val episodios = episodiosCache.getOrPut(item.animeId) {
                    runCatching {
                        AnimeBanco.episodiosSalvos(app, item.animeId)
                    }.getOrDefault(emptyMap())
                }
                val salvo = episodios[item.episodioUrl]
                val numeroAssistido = episodios.values.any {
                    it.assistido &&
                        item.episodioNumero > 0 &&
                        it.numero == item.episodioNumero
                }
                if (salvo?.assistido == true || numeroAssistido) {
                    continue
                }
            }
            val existente = AnimeDownloads.itemDe(
                app,
                item.fonteId,
                item.animeUrl,
                item.episodioUrl,
            )
            if (existente != null) continue
            considerados++
            val erro = baixarAtualizacaoAnime(app, item)
            if (erro == null) entraram++
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Servidor que falhou fica na lista de
            // Atualizacoes pra baixar manualmente.
        }
    }
    return entraram
}

// INKVERSE pacote 198: apagar depois de assistir
// mantendo os ultimos N, igual ao removeAfterReadSlots
// do manga. A opcao ja existia (apagar ao terminar);
// agora ele escolhe quantos dos ultimos assistidos
// ficam no aparelho (0 = apaga o que acabou, como
// antes). So apaga com a opcao ligada por ele, fora do
// modo anonimo, e nunca anime de categoria ou pasta
// protegida por ele, nem episodio ainda nao assistido.
suspend fun apagarDepoisAssistirMantendo(
    context: Context,
    episodioId: Long,
) {
    val app = context.applicationContext
    if (episodioId <= 0) return
    if (!AnimeDownloads.apagarDepoisAssistir(app)) return
    if (modoAnonimoAtivo(app)) return
    val atual = AnimeDownloads.downloadConcluidoPorEpisodio(
        app,
        episodioId,
    ) ?: return
    val manter = AnimeDownloads.manterUltimosAssistidos(app)
    if (atual.animeId <= 0) {
        // Sem anime salvo nao da pra ordenar: so o
        // comportamento antigo (manter 0) apaga.
        if (manter == 0) AnimeDownloads.apagar(app, atual.id)
        return
    }
    val categorias = runCatching {
        AnimeBanco.categoriasDoAnime(app, atual.animeId)
    }.getOrDefault(emptySet()).ifEmpty { setOf(0L) }
    if (categorias.any {
            it in AnimeDownloads.apagarCategoriasProtegidas(app)
        }
    ) {
        return
    }
    val pastas = runCatching {
        AnimeBanco.pastasDoAnime(app, atual.animeId)
    }.getOrDefault(emptySet())
    if (pastas.any {
            it in AnimeDownloads.apagarPastasProtegidas(app)
        }
    ) {
        return
    }
    val episodios = runCatching {
        AnimeBanco.episodiosSalvos(app, atual.animeId)
    }.getOrDefault(emptyMap()).values
        .sortedWith(
            compareBy<EpisodioSalvo> { it.numero }
                .thenBy { it.nome.lowercase() },
        )
    val indiceAtual = episodios.indexOfFirst { it.id == episodioId }
    if (indiceAtual < 0) {
        if (manter == 0) AnimeDownloads.apagar(app, atual.id)
        return
    }
    val alvo = episodios.getOrNull(indiceAtual - manter) ?: return
    // O que acabou de assistir conta como assistido
    // mesmo se o progresso ainda nao gravou; episodio
    // anterior nao assistido nunca e apagado sozinho.
    if (alvo.id != episodioId && !alvo.assistido) return
    val downloadAlvo = AnimeDownloads.downloadConcluidoPorEpisodio(
        app,
        alvo.id,
    ) ?: return
    AnimeDownloads.apagar(app, downloadAlvo.id)
}
