#!/usr/bin/env python3
# INKVERSE - pacote auditoria 14 (depois do 13): selecao
# multipla na tela da fonte de anime, no padrao do print do
# AniZen que o Jefferson mandou. Segurar numa capa entra no
# modo de selecao; tocar alterna; capa selecionada ganha
# borda e check no canto. Topo mostra a contagem, com
# selecionar tudo e inverter selecao (mesmos icones da
# selecao do manga). Barra embaixo com coracao "Adicionar
# a biblioteca" salva todos de uma vez, sem duplicar quem
# ja esta na biblioteca, com aviso do resultado. Vale em
# Popular/Recentes/busca/filtro e em grade ou lista;
# selecionar tudo pega o que ja carregou (a paginacao
# continua e a selecao fica). Trocar de listagem limpa a
# selecao. Idempotente.
import pathlib

R = pathlib.Path.cwd()

def rep(p, a, b):
    destino = R / p
    t = destino.read_text()
    if b and b in t:
        print("ja aplicado:", p)
        return
    if a not in t:
        if not b:
            print("ja aplicado:", p)
            return
        print("AVISO trecho nao encontrado em", p)
        return
    destino.write_text(t.replace(a, b, 1))
    print("aplicado:", p)

FONTE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt"
BANCO = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt"

# --- AnimeBanco: adicionar sem alternar (nao remove quem ja esta) ---
rep(BANCO, """    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
""", """    /**
     * Adiciona a biblioteca sem alternar: quem ja esta continua.
     * Devolve true se entrou agora, false se ja estava.
     */
    suspend fun adicionarBiblioteca(
        context: Context,
        fonteId: Long,
        anime: SAnime,
    ): Boolean {
        if (naBiblioteca(context, fonteId, anime.url)) return false
        val id = sincronizar(context, fonteId, anime, emptyList())
        if (id < 0) return false
        banco(context).animeQueries.setAnimeFavorite(
            favorite = 1L,
            favoriteAt = System.currentTimeMillis(),
            id = id,
        )
        return true
    }

    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
""")

# --- Imports da tela da fonte ---
rep(FONTE, """import androidx.compose.foundation.BorderStroke
""", """import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
""")
rep(FONTE, """import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
""", """import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
""")
rep(FONTE, """import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
""", """import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
""")
rep(FONTE, """import kotlinx.coroutines.CancellationException
""", """import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
""")
rep(FONTE, """import mihon.icons.materialsymbols.rounded.FilterList
""", """import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.FlipToBack
""")
rep(FONTE, """import mihon.icons.materialsymbols.rounded.Search
""", """import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.rounded.SelectAll
""")
rep(FONTE, """import mihon.icons.materialsymbols.roundedfilled.Favorite
""", """import mihon.icons.materialsymbols.roundedfilled.CheckCircle
import mihon.icons.materialsymbols.roundedfilled.Favorite
""")

# --- Estado e acoes da selecao ---
rep(FONTE, """    val grade = rememberLazyGridState()
    val lista = rememberLazyListState()
""", """    val grade = rememberLazyGridState()
    val lista = rememberLazyListState()

    // Selecao multipla (padrao AniZen): segurar numa capa entra
    // no modo; tocar alterna. Guarda as urls selecionadas.
    var selecionados by remember { mutableStateOf<Set<String>>(emptySet()) }
    var salvandoSelecao by remember { mutableStateOf(false) }
    val modoSelecao = selecionados.isNotEmpty()

    fun alternarSelecao(anime: SAnime) {
        selecionados = if (anime.url in selecionados) {
            selecionados - anime.url
        } else {
            selecionados + anime.url
        }
    }

    fun abrirAnime(anime: SAnime) {
        if (modoSelecao) {
            alternarSelecao(anime)
        } else {
            AnimeFontes.lembrarAnime(fonteId, anime)
            navigator.push(AnimeDetailsRoute(fonteId, anime.url))
        }
    }

    fun salvarSelecionados() {
        if (salvandoSelecao) return
        val escolhidos = animes.filter { it.url in selecionados }
        if (escolhidos.isEmpty()) return
        salvandoSelecao = true
        escopo.launch {
            var novos = 0
            var jaEstavam = 0
            try {
                escolhidos.forEach { anime ->
                    if (AnimeBanco.adicionarBiblioteca(context, fonteId, anime)) {
                        novos++
                    } else {
                        jaEstavam++
                    }
                }
                context.toast(
                    when {
                        jaEstavam == 0 ->
                            "$novos anime(s) adicionado(s) à biblioteca."
                        novos == 0 ->
                            "Todos já estavam na biblioteca."
                        else ->
                            "$novos adicionado(s); " +
                                "$jaEstavam já estava(m) na biblioteca."
                    },
                )
                selecionados = emptySet()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                context.toast("Não deu pra salvar na biblioteca. Tente de novo.")
            } finally {
                salvandoSelecao = false
            }
        }
    }
""")

# Trocar de listagem (Popular/Recentes/busca/filtro) limpa a
# selecao; paginar mantem.
rep(FONTE, """            geracao++
            tarefa?.cancel()
""", """            geracao++
            tarefa?.cancel()
            selecionados = emptySet()
""")

# Voltar do aparelho sai do modo de selecao antes de sair da tela.
rep(FONTE, """    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
""", """    BackHandler(enabled = modoSelecao) {
        selecionados = emptySet()
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
""")

# --- Topo: voltar sai do modo, titulo vira contagem ---
rep(FONTE, """            IconButton(onClick = { navigator.pop() }) {
""", """            IconButton(
                onClick = {
                    if (modoSelecao) {
                        selecionados = emptySet()
                    } else {
                        navigator.pop()
                    }
                },
            ) {
""")
rep(FONTE, """                text = carregada?.nome ?: "Fonte de anime",
""", """                text = if (modoSelecao) {
                    selecionados.size.toString()
                } else {
                    carregada?.nome ?: "Fonte de anime"
                },
""")

# Selecionar tudo e inverter, antes da busca.
rep(FONTE, """            IconButton(onClick = { mostrarBusca = !mostrarBusca }) {
""", """            if (modoSelecao) {
                IconButton(
                    onClick = {
                        // Seleciona o que ja carregou na tela.
                        selecionados = animes.map { it.url }.toSet()
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.SelectAll,
                        contentDescription = "Selecionar tudo",
                    )
                }
                IconButton(
                    onClick = {
                        val todas = animes.map { it.url }.toSet()
                        selecionados = todas - selecionados
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.FlipToBack,
                        contentDescription = "Inverter seleção",
                    )
                }
            }
            IconButton(onClick = { mostrarBusca = !mostrarBusca }) {
""")

# --- Grade e lista passam selecao e segurar ---
rep(FONTE, """                        items(animes, key = { it.url }) { anime ->
                            ItemAnimeGrade(anime = anime) {
                                AnimeFontes.lembrarAnime(fonteId, anime)
                                navigator.push(AnimeDetailsRoute(fonteId, anime.url))
                            }
                        }
""", """                        items(animes, key = { it.url }) { anime ->
                            ItemAnimeGrade(
                                anime = anime,
                                selecionado = anime.url in selecionados,
                                onClick = { abrirAnime(anime) },
                                onLongClick = { alternarSelecao(anime) },
                            )
                        }
""")
rep(FONTE, """                            item(key = anime.url) {
                                ItemAnimeLista(anime = anime) {
                                    AnimeFontes.lembrarAnime(fonteId, anime)
                                    navigator.push(AnimeDetailsRoute(fonteId, anime.url))
                                }
                            }
""", """                            item(key = anime.url) {
                                ItemAnimeLista(
                                    anime = anime,
                                    selecionado = anime.url in selecionados,
                                    onClick = { abrirAnime(anime) },
                                    onLongClick = { alternarSelecao(anime) },
                                )
                            }
""")

# --- Barra de baixo: Adicionar a biblioteca ---
rep(FONTE, """            }
        }
    }

    if (mostrarFiltros) {
""", """            }
        }

        if (modoSelecao) {
            Surface(
                color = MaterialTheme.colorScheme.surfaceContainer,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    modifier = Modifier
                        .clickable(enabled = !salvandoSelecao) {
                            salvarSelecionados()
                        }
                        .navigationBarsPadding()
                        .padding(vertical = 10.dp),
                ) {
                    if (salvandoSelecao) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(24.dp),
                        )
                    } else {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Favorite,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.primary,
                        )
                    }
                    Text(
                        text = "Adicionar à biblioteca",
                        style = MaterialTheme.typography.labelLarge,
                        color = MaterialTheme.colorScheme.primary,
                    )
                }
            }
        }
    }

    if (mostrarFiltros) {
""")

# --- Capa da grade: borda, check e segurar ---
rep(FONTE, """private fun ItemAnimeGrade(anime: SAnime, onClick: () -> Unit) {
""", """private fun ItemAnimeGrade(
    anime: SAnime,
    selecionado: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""")
rep(FONTE, """            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
""", """            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .then(
                if (selecionado) {
                    Modifier.border(
                        width = 2.dp,
                        color = MaterialTheme.colorScheme.primary,
                        shape = RoundedCornerShape(16.dp),
                    )
                } else {
                    Modifier
                },
            )
            .combinedClickable(onClick = onClick, onLongClick = onLongClick),
""")
rep(FONTE, """            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 10.dp, vertical = 10.dp),
        )
    }
}
""", """            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 10.dp, vertical = 10.dp),
        )
        if (selecionado) {
            Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                contentDescription = "Selecionado",
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(6.dp)
                    .size(24.dp)
                    .background(Color.White, RoundedCornerShape(50)),
            )
        }
    }
}
""")

# --- Item da lista: borda, check e segurar ---
rep(FONTE, """private fun ItemAnimeLista(anime: SAnime, onClick: () -> Unit) {
""", """private fun ItemAnimeLista(
    anime: SAnime,
    selecionado: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""")
rep(FONTE, """        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
""", """        border = BorderStroke(
            width = if (selecionado) 2.dp else 1.dp,
            color = if (selecionado) {
                MaterialTheme.colorScheme.primary
            } else {
                MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f)
            },
        ),
        modifier = Modifier
            .fillMaxWidth()
            .combinedClickable(onClick = onClick, onLongClick = onLongClick),
""")
rep(FONTE, """            Text(
                text = anime.title,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 3,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
        }
    }
}
""", """            Text(
                text = anime.title,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 3,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            if (selecionado) {
                Spacer(Modifier.width(8.dp))
                Icon(
                    imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                    contentDescription = "Selecionado",
                    tint = MaterialTheme.colorScheme.primary,
                )
            }
        }
    }
}
""")

print("pacote 14 ok")
