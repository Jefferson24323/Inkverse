package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import kotlinx.coroutines.CancellationException

// INKVERSE pacote 157 (item 36 do PDF de sugestoes):
// baixar automaticamente os proximos episodios.
// Nasce desligado nas opcoes de Downloads de anime;
// ligado, ao abrir um episodio no player os seguintes
// entram na fila que ja existe, resolvendo servidor e
// qualidade do mesmo jeito da troca de episodio. Quem
// ja esta baixado, na fila, pausado ou com erro nao
// duplica nem e reativado sozinho: a pausa dele e
// respeitada e erro nao vira tentativa em loop a cada
// abertura. Com "baixar so no Wi-Fi" ligado e sem
// Wi-Fi, nem resolve servidor, pra nao gastar dados
// moveis. Falha de um episodio nao trava os outros nem
// o episodio tocando. Devolve quantos entraram na fila.
suspend fun baixarProximosTresAutomatico(
    context: Context,
    fonteId: Long,
    animeId: Long,
    animeUrl: String,
    animeTitulo: String,
    episodios: List<EpisodioSalvo>,
    episodioAtualId: Long,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
): Int {
    val app = context.applicationContext
    // INKVERSE pacote 204: baixar adiantado com numero a
    // escolha, igual ao manga (0 desliga; quem tinha os
    // proximos 3 ligados continua com 3).
    val quantidadeGeral =
        AnimeDownloads.baixarAdiantadoQuantidade(app)
    // INKVERSE pacote 294: automacao por obra
    // do Moku. Com o geral desligado, o anime
    // que ele ligou nos detalhes baixa os
    // proximos 3; com o geral ligado, vale o
    // numero geral, como antes.
    val quantidade = if (quantidadeGeral > 0) {
        quantidadeGeral
    } else if (AnimeDownloads.automacaoBaixarAnime(app, animeId)) {
        3
    } else {
        0
    }
    if (quantidade <= 0) return 0
    if (!AnimeDownloads.podeBaixarAutomaticoAgora(app)) return 0
    if (fonteId < 0 || animeUrl.isBlank()) return 0
    val ordenados = episodios.sortedWith(
        compareBy<EpisodioSalvo> { it.numero }
            .thenBy { it.nome.lowercase() },
    )
    val indiceAtual = ordenados.indexOfFirst {
        it.id == episodioAtualId
    }
    if (indiceAtual < 0) return 0
    val proximos = ordenados.drop(indiceAtual + 1).take(quantidade)
    var entraram = 0
    for (episodio in proximos) {
        try {
            val existente = AnimeDownloads.itemDe(
                app,
                fonteId,
                animeUrl,
                episodio.url,
            )
            if (existente != null) continue
            val escolhido = resolverEpisodioVizinho(
                context = app,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                episodio = episodio,
                servidorPreferido = servidorPreferido,
                qualidadePreferida = qualidadePreferida,
            ) ?: continue
            val erro = AnimeDownloads.enfileirar(
                context = app,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = null,
                episodioUrl = episodio.url,
                episodioNome = episodio.nome.ifBlank {
                    if (episodio.numero > 0) {
                        val numero = episodio.numero
                        "Episódio " + if (numero % 1.0 == 0.0) {
                            numero.toInt().toString()
                        } else {
                            numero.toString().replace(".", ",")
                        }
                    } else {
                        "Episódio"
                    }
                },
                episodioNumero = episodio.numero,
                animeId = animeId,
                episodioId = episodio.id,
                escolhivel = escolhido,
            )
            if (erro == null) entraram++
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Servidor que falhou fica pra proxima abertura
            // ou pro download manual; nada aparece na tela.
        }
    }
    return entraram
}
