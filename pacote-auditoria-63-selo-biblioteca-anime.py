#!/usr/bin/env python3
# INKVERSE - auditoria 63: selo "na biblioteca" nas
# capas de anime, igual ao manga (relato do Jefferson
# 2026-12-29 07:40: "a parte de animes nao ta mostrando
# oq ta na biblioteca que nem o manga"; print da capa de
# manga com o selo no canto superior esquerdo).
# No manga o selo e o InLibraryBadge (CollectionsBookmark
# sobre BadgeGroup com respiro de 4dp no topo esquerdo) e
# a capa de quem ja esta na biblioteca fica apagada
# (alpha 0.34, BrowseFavoriteCoverAlpha). Nas grades de
# anime nao havia nada disso.
# Correcao: mesmo selo e mesma capa apagada na fonte
# aberta (grade e lista), busca global, Feed e
# relacionados dos detalhes. A conferencia e leve: so
# as urls que estao na tela, pelo indice unico
# (fonte, url) do banco, em lotes e fora da thread
# principal - nada de carregar a biblioteca inteira
# (94 mil itens) pra desenhar selo. Voltar dos detalhes
# ou salvar a selecao recarrega o selo na hora.
# Construido sobre o main com 11-61 aplicados + pacote
# 62 (episodios referencia + aba Migrar) aplicado na
# copia de teste. Idempotente e de estado parcialmente
# aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"

ARQUIVO_NOVO = RAIZ / (ANIME + "AnimeSeloBiblioteca.kt")
CONTEUDO_NOVO = r'''package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.CancellationException
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.CollectionsBookmark
import tachiyomi.presentation.core.components.Badge
import tachiyomi.presentation.core.components.BadgeGroup

// INKVERSE (auditoria 63): selo "na biblioteca" nas capas
// de anime, igual ao do manga (InLibraryBadge): mesmo
// icone, mesmo fundo e mesmo respiro no canto superior
// esquerdo. Quem chama posiciona com Modifier.align e
// apaga a capa (alpha 0.34, igual ao manga) quando o
// anime ja esta salvo.
@Composable
fun SeloNaBibliotecaAnime(modifier: Modifier = Modifier) {
    BadgeGroup(modifier = modifier.padding(4.dp)) {
        Badge(
            imageVector = MaterialSymbols.Rounded.CollectionsBookmark,
        )
    }
}

// Quais destes animes ja estao na biblioteca nesta fonte.
// Consulta leve so das urls da tela (AnimeBanco), fora da
// thread principal. Voltar dos detalhes, onde da pra
// salvar ou remover, recarrega; versao forca recarregar
// depois de salvar a selecao na tela da fonte.
@Composable
fun urlsNaBibliotecaAnime(
    fonteId: Long,
    animes: List<SAnime>,
    versao: Int = 0,
): Set<String> {
    val context = LocalContext.current
    var resultado by remember(fonteId) {
        mutableStateOf<Set<String>>(emptySet())
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, versao, retomada) {
        resultado = try {
            AnimeBanco.urlsNaBiblioteca(context, fonteId, urls)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptySet()
        }
    }
    return resultado
}
'''

IMPORT_ALPHA = (
    "import androidx.compose.ui.Modifier\n"
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.Modifier\n"
    "import androidx.compose.ui.draw.alpha\n"
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.draw.alpha",
)

CAPA_APAGADA = "alpha(if (naBiblioteca) 0.34f else 1f)"

EDICOES = [
    (
        "data/src/main/sqldelight/tachiyomi/data/anime.sq",
        "consulta das urls na biblioteca",
        r'''getAnimeBySourceAndUrl:
SELECT id, favorite
FROM anime
WHERE source_id = :sourceId AND url = :url;
''',
        r'''getAnimeBySourceAndUrl:
SELECT id, favorite
FROM anime
WHERE source_id = :sourceId AND url = :url;

-- INKVERSE (auditoria 63): selo "na biblioteca" nas
-- capas de anime, igual ao manga. So as urls pedidas,
-- pelo indice unico (source_id, url).
getAnimeLibraryUrls:
SELECT url
FROM anime
WHERE source_id = :sourceId
    AND favorite = 1
    AND url IN :urls;
''',
        "getAnimeLibraryUrls",
    ),
    (
        ANIME + "AnimeBanco.kt",
        "imports da consulta do selo",
        r'''import kotlinx.coroutines.CancellationException
import mihon.app.di.appGraph
''',
        r'''import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
''',
        "import kotlinx.coroutines.Dispatchers",
    ),
    (
        ANIME + "AnimeBanco.kt",
        "urls na biblioteca em lotes fora da tela",
        r'''    suspend fun naBiblioteca(context: Context, fonteId: Long, url: String): Boolean {
        val salvo = banco(context).animeQueries
            .getAnimeBySourceAndUrl(fonteId, url)
            .awaitAsOneOrNull()
        return salvo?.favorite == 1L
    }
''',
        r'''    suspend fun naBiblioteca(context: Context, fonteId: Long, url: String): Boolean {
        val salvo = banco(context).animeQueries
            .getAnimeBySourceAndUrl(fonteId, url)
            .awaitAsOneOrNull()
        return salvo?.favorite == 1L
    }

    /**
     * Quais destas urls ja estao na biblioteca nesta fonte.
     * Consulta leve pelo indice unico (fonte, url), em
     * lotes e fora da thread principal: nao carrega a
     * biblioteca inteira (que passa de 94 mil itens) so
     * pra desenhar o selo nas capas.
     */
    suspend fun urlsNaBiblioteca(
        context: Context,
        fonteId: Long,
        urls: Collection<String>,
    ): Set<String> {
        val unicas = urls.filter { it.isNotBlank() }.distinct()
        if (unicas.isEmpty()) return emptySet()
        return withContext(Dispatchers.IO) {
            val queries = banco(context).animeQueries
            val achadas = mutableSetOf<String>()
            unicas.chunked(400).forEach { lote ->
                achadas += queries
                    .getAnimeLibraryUrls(fonteId, lote)
                    .awaitAsList()
            }
            achadas
        }
    }
''',
        "suspend fun urlsNaBiblioteca(",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "import do alpha na fonte",
        IMPORT_ALPHA[0],
        IMPORT_ALPHA[1],
        IMPORT_ALPHA[2],
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "estado do selo na tela da fonte",
        r'''    val modoSelecao = selecionados.isNotEmpty()
''',
        r'''    val modoSelecao = selecionados.isNotEmpty()
    // INKVERSE (auditoria 63): selo "na biblioteca" nas
    // capas, igual ao manga. versaoSelo sobe depois de
    // salvar a selecao, pra o selo aparecer na hora.
    var versaoSelo by remember { mutableStateOf(0) }
    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = fonteId,
        animes = animes,
        versao = versaoSelo,
    )
''',
        "var versaoSelo by remember",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "selo recarrega depois de salvar a selecao",
        r'''                selecionados = emptySet()
            } catch (e: CancellationException) {
''',
        r'''                selecionados = emptySet()
                versaoSelo++
            } catch (e: CancellationException) {
''',
        "versaoSelo++",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "selo na chamada da lista da fonte",
        r'''                                ItemAnimeLista(
                                    anime = anime,
                                    selecionado = anime.url in selecionados,
''',
        r'''                                ItemAnimeLista(
                                    anime = anime,
                                    selecionado = anime.url in selecionados,
                                    naBiblioteca = anime.url in urlsBiblioteca,
''',
        "naBiblioteca = anime.url in urlsBiblioteca,\n"
        "                                    onClick",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "selo na chamada da grade da fonte",
        r'''                            ItemAnimeGrade(
                                anime = anime,
                                selecionado = anime.url in selecionados,
''',
        r'''                            ItemAnimeGrade(
                                anime = anime,
                                selecionado = anime.url in selecionados,
                                naBiblioteca = anime.url in urlsBiblioteca,
''',
        "naBiblioteca = anime.url in urlsBiblioteca,\n"
        "                                onClick",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "parametro do selo na grade da fonte",
        r'''private fun ItemAnimeGrade(
    anime: SAnime,
    selecionado: Boolean,
    onClick: () -> Unit,
''',
        r'''private fun ItemAnimeGrade(
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
''',
        "private fun ItemAnimeGrade(\n"
        "    anime: SAnime,\n"
        "    selecionado: Boolean,\n"
        "    naBiblioteca: Boolean,",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "capa apagada na grade da fonte",
        r'''        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
''',
        r'''        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
''',
        "                    .alpha(if (naBiblioteca) 0.34f else 1f),",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "selo desenhado na grade da fonte",
        r'''        if (selecionado) {
            Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
''',
        r'''        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
        if (selecionado) {
            Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
''',
        "SeloNaBibliotecaAnime(",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "parametro do selo na lista da fonte",
        r'''private fun ItemAnimeLista(
    anime: SAnime,
    selecionado: Boolean,
    onClick: () -> Unit,
''',
        r'''private fun ItemAnimeLista(
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
''',
        "private fun ItemAnimeLista(\n"
        "    anime: SAnime,\n"
        "    selecionado: Boolean,\n"
        "    naBiblioteca: Boolean,",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "capa apagada na lista da fonte",
        r'''                        modifier = Modifier.fillMaxSize(),
''',
        r'''                        modifier = Modifier
                            .fillMaxSize()
                            .alpha(if (naBiblioteca) 0.34f else 1f),
''',
        "                            .alpha(if (naBiblioteca) 0.34f else 1f),",
    ),
    (
        ANIME + "AnimeSourceScreen.kt",
        "selo desenhado na lista da fonte",
        r'''                    )
                }
            }
            Spacer(Modifier.width(12.dp))
''',
        r'''                    )
                }
                if (naBiblioteca) {
                    SeloNaBibliotecaAnime(
                        modifier = Modifier.align(Alignment.TopStart),
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
''',
        "SeloNaBibliotecaAnime(\n"
        "                        modifier",
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "import do alpha na busca global",
        IMPORT_ALPHA[0],
        IMPORT_ALPHA[1],
        IMPORT_ALPHA[2],
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "estado do selo na busca global",
        r'''    val fonte = resultado.fonte
    Column(modifier = Modifier.fillMaxWidth()) {
''',
        r'''    val fonte = resultado.fonte
    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
    )
    Column(modifier = Modifier.fillMaxWidth()) {
''',
        "val urlsBiblioteca = urlsNaBibliotecaAnime(",
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "selo na chamada da busca global",
        r'''                        CapaBuscaGlobal(
                            anime = anime,
                            onClick = { onAbrirAnime(anime) },
                        )
''',
        r'''                        CapaBuscaGlobal(
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
''',
        "naBiblioteca = anime.url in urlsBiblioteca,",
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "parametro do selo na busca global",
        r'''private fun CapaBuscaGlobal(anime: SAnime, onClick: () -> Unit) {
''',
        r'''private fun CapaBuscaGlobal(
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
''',
        "private fun CapaBuscaGlobal(\n"
        "    anime: SAnime,\n"
        "    naBiblioteca: Boolean,",
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "capa apagada na busca global",
        r'''                modifier = Modifier.fillMaxSize(),
''',
        r'''                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
''',
        CAPA_APAGADA,
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "selo desenhado na busca global",
        r'''            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
    }
}

private fun rotuloIdiomaBusca''',
        r'''            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}

private fun rotuloIdiomaBusca''',
        "SeloNaBibliotecaAnime(",
    ),
    (
        ANIME + "AnimeFeed.kt",
        "import do alpha no feed",
        IMPORT_ALPHA[0],
        IMPORT_ALPHA[1],
        IMPORT_ALPHA[2],
    ),
    (
        ANIME + "AnimeFeed.kt",
        "estado do selo no feed",
        r'''    var menuAberto by remember { mutableStateOf(false) }
''',
        r'''    var menuAberto by remember { mutableStateOf(false) }
    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = salva.fonteId,
        animes = resultado?.animes ?: emptyList(),
    )
''',
        "val urlsBiblioteca = urlsNaBibliotecaAnime(",
    ),
    (
        ANIME + "AnimeFeed.kt",
        "selo na chamada do feed",
        r'''                        CapaFeed(
                            anime = anime,
                            onClick = { onAbrirAnime(anime) },
                        )
''',
        r'''                        CapaFeed(
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
''',
        "naBiblioteca = anime.url in urlsBiblioteca,",
    ),
    (
        ANIME + "AnimeFeed.kt",
        "parametro do selo no feed",
        r'''private fun CapaFeed(anime: SAnime, onClick: () -> Unit) {
''',
        r'''private fun CapaFeed(
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
''',
        "private fun CapaFeed(\n"
        "    anime: SAnime,\n"
        "    naBiblioteca: Boolean,",
    ),
    (
        ANIME + "AnimeFeed.kt",
        "capa apagada no feed",
        r'''                modifier = Modifier.fillMaxSize(),
''',
        r'''                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
''',
        CAPA_APAGADA,
    ),
    (
        ANIME + "AnimeFeed.kt",
        "selo desenhado no feed",
        r'''            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
    }
}

// Dialogo de nome da busca salva''',
        r'''            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}

// Dialogo de nome da busca salva''',
        "SeloNaBibliotecaAnime(",
    ),
    (
        ANIME + "AnimeDetailsScreen.kt",
        "fonte dos relacionados pro selo",
        r'''                                GrupoRelacionados(
                                    nome = nomeGrupo,
                                    itens = itens,
                                ) { relacionado ->
''',
        r'''                                GrupoRelacionados(
                                    fonteId = fonteId,
                                    nome = nomeGrupo,
                                    itens = itens,
                                ) { relacionado ->
''',
        "GrupoRelacionados(\n"
        "                                    fonteId = fonteId,",
    ),
    (
        ANIME + "AnimeDetailsScreen.kt",
        "parametro e estado do selo nos relacionados",
        r'''private fun GrupoRelacionados(
    nome: String,
    itens: List<SAnime>,
    onAbrir: (SAnime) -> Unit,
) {
    Column(
''',
        r'''private fun GrupoRelacionados(
    fonteId: Long,
    nome: String,
    itens: List<SAnime>,
    onAbrir: (SAnime) -> Unit,
) {
    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = fonteId,
        animes = itens,
    )
    Column(
''',
        "private fun GrupoRelacionados(\n"
        "    fonteId: Long,",
    ),
    (
        ANIME + "AnimeDetailsScreen.kt",
        "selo na chamada dos relacionados",
        r'''                CapaRelacionado(relacionado) { onAbrir(relacionado) }
''',
        r'''                CapaRelacionado(
                    anime = relacionado,
                    naBiblioteca = relacionado.url in urlsBiblioteca,
                ) { onAbrir(relacionado) }
''',
        "naBiblioteca = relacionado.url in urlsBiblioteca,",
    ),
    (
        ANIME + "AnimeDetailsScreen.kt",
        "parametro do selo nos relacionados",
        r'''private fun CapaRelacionado(anime: SAnime, onClick: () -> Unit) {
''',
        r'''private fun CapaRelacionado(
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
''',
        "private fun CapaRelacionado(\n"
        "    anime: SAnime,\n"
        "    naBiblioteca: Boolean,",
    ),
    (
        ANIME + "AnimeDetailsScreen.kt",
        "capa apagada e selo nos relacionados",
        r'''        val capa = runCatching { anime.thumbnail_url }.getOrNull()
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(72.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(anime.title),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
    }
}
''',
        r'''        val capa = runCatching { anime.thumbnail_url }.getOrNull()
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(72.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(anime.title),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}
''',
        CAPA_APAGADA,
    ),
]


def main() -> int:
    textos = {}
    for caminho, nome, antes, depois, marca in EDICOES:
        arquivo = RAIZ / caminho
        if caminho not in textos:
            if not arquivo.exists():
                print("erro: nao encontrado: " + caminho, file=sys.stderr)
                return 1
            textos[caminho] = arquivo.read_text(encoding="utf-8")
        texto = textos[caminho]
        if marca in texto:
            print("ja aplicado: " + nome)
        elif antes in texto:
            textos[caminho] = texto.replace(antes, depois, 1)
            print("aplicado: " + nome)
        else:
            print("erro: trecho nao encontrado: " + nome, file=sys.stderr)
            return 1
    for caminho, texto in textos.items():
        (RAIZ / caminho).write_text(texto, encoding="utf-8")
    if ARQUIVO_NOVO.exists() and (
        "fun SeloNaBibliotecaAnime" in
        ARQUIVO_NOVO.read_text(encoding="utf-8")
    ):
        print("ja aplicado: arquivo do selo")
    else:
        ARQUIVO_NOVO.write_text(CONTEUDO_NOVO, encoding="utf-8")
        print("aplicado: arquivo do selo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
