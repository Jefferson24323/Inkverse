package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import eu.kanade.tachiyomi.animesource.model.AnimesPage
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.CancellationException
import mihon.app.di.appGraph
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

// INKVERSE pacote 342: quais urls ja foram
// conferidas na biblioteca e quais estao
// salvas, num estado so, atualizado de uma
// vez. Antes titulo de pagina nova aparecia
// na grade antes de a consulta voltar e
// sumia quando ela voltava: a tela piscava
// pagina a pagina (video dele na MissAV).
// Com as conferidas, quem oculta so mostra
// titulo ja conferido e fora da biblioteca.
data class EstadoBibliotecaAnime(
    val naBiblioteca: Set<String>,
    val conferidas: Set<String>,
)

// Quais destes animes ja estao na biblioteca nesta fonte.
// Consulta leve so das urls da tela (AnimeBanco), fora da
// thread principal. Voltar dos detalhes, onde da pra
// salvar ou remover, recarrega; versao forca recarregar
// depois de salvar a selecao na tela da fonte. Pagina
// nova so consulta as urls pendentes, nao a lista
// inteira de novo.
@Composable
fun estadoBibliotecaAnime(
    fonteId: Long,
    animes: List<SAnime>,
    versao: Int = 0,
): EstadoBibliotecaAnime {
    val context = LocalContext.current
    var estado by remember(fonteId) {
        mutableStateOf(
            EstadoBibliotecaAnime(emptySet(), emptySet()),
        )
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    var versaoVista by remember(fonteId) {
        mutableStateOf<Int?>(null)
    }
    var retomadaVista by remember(fonteId) {
        mutableStateOf<Int?>(null)
    }
    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, versao, retomada) {
        val forcar = versaoVista != versao ||
            retomadaVista != retomada
        val pendentes = if (forcar) {
            urls
        } else {
            urls.filter { it !in estado.conferidas }
        }
        if (pendentes.isEmpty()) {
            versaoVista = versao
            retomadaVista = retomada
            return@LaunchedEffect
        }
        val achadas = try {
            AnimeBanco.urlsNaBiblioteca(
                context,
                fonteId,
                pendentes,
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
        versaoVista = versao
        retomadaVista = retomada
        estado = when {
            // Falha na consulta mostra tudo, como
            // antes, sem travar a procura.
            achadas == null -> EstadoBibliotecaAnime(
                emptySet(),
                urls.toSet(),
            )
            forcar -> EstadoBibliotecaAnime(
                achadas,
                urls.toSet(),
            )
            else -> EstadoBibliotecaAnime(
                estado.naBiblioteca + achadas,
                estado.conferidas + pendentes,
            )
        }
    }
    return estado
}

@Composable
fun urlsNaBibliotecaAnime(
    fonteId: Long,
    animes: List<SAnime>,
    versao: Int = 0,
): Set<String> {
    return estadoBibliotecaAnime(
        fonteId = fonteId,
        animes = animes,
        versao = versao,
    ).naBiblioteca
}

// INKVERSE pacote 71: capa personalizada pra busca
// global, Feed e tela da fonte, onde a capa vem do
// SAnime e nao do banco. Consulta leve por capa (fonte
// + url); falha ou ausencia devolve null e a tela usa
// a capa da fonte. Voltar dos detalhes recarrega, pra
// capa trocada la aparecer aqui sem reiniciar o app.
@Composable
fun capaPersonalizadaAnime(fonteId: Long, url: String): String? {
    val context = LocalContext.current
    var resultado by remember(fonteId, url) {
        mutableStateOf<String?>(null)
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    LaunchedEffect(fonteId, url, retomada) {
        resultado = try {
            AnimeBanco.capaPersonalizada(context, fonteId, url)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }
    return resultado
}

// INKVERSE pacote 207 (paridade, leva 15): capas
// personalizadas da lista inteira numa consulta so,
// igual ao selo acima; antes era uma consulta por
// capa. Voltar dos detalhes recarrega, pra capa
// trocada la aparecer aqui sem reiniciar o app.
@Composable
fun capasPersonalizadasAnime(
    fonteId: Long,
    animes: List<SAnime>,
): Map<String, String> {
    val context = LocalContext.current
    var resultado by remember(fonteId) {
        mutableStateOf<Map<String, String>>(emptyMap())
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, retomada) {
        resultado = try {
            AnimeBanco.capasPersonalizadas(context, fonteId, urls)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptyMap()
        }
    }
    return resultado
}

// INKVERSE pacote 192: a opcao "Ocultar titulos que ja
// estao na biblioteca" (Configuracoes -> Navegar, a mesma
// do manga, browse_hide_in_library_items) valendo tambem
// no anime: fonte aberta, busca global, Feed e busca
// unica escondem o que ja esta salvo. Leitura ao vivo:
// ligar ou desligar nas configuracoes reflete na tela
// aberta, sem reiniciar o app.
@Composable
fun ocultarNaBibliotecaAnime(): Boolean {
    val context = LocalContext.current
    val preferencia = remember {
        context.applicationContext.appGraph
            .sourcePreferences.hideInLibraryItems
    }
    val ocultar by preferencia.changes()
        .collectAsState(initial = preferencia.get())
    return ocultar
}

// INKVERSE pacote 318: sem teto de paginas. O
// teto de 10 do pacote 265 fazia a tela parar no
// meio da fonte e avisar que todos ja estavam na
// biblioteca sem ter conferido o resto. Agora
// procura ate achar titulo de fora ou a fonte
// acabar; pagina repetida ou vazia para (269).

// Leitura fora de composable, pra quem busca pagina
// decidir se continua procurando.
fun ocultarNaBibliotecaAnimeAgora(context: Context): Boolean {
    return context.applicationContext.appGraph
        .sourcePreferences.hideInLibraryItems.get()
}

// INKVERSE pacote 265: com ocultar ligado, pagina
// toda ja salva nao para a busca: carrega as
// proximas paginas ate achar titulo fora da
// biblioteca ou a fonte acabar (pacote 318, sem
// teto). Devolve os de fora primeiro, pra fileira
// mostrar o que ele ainda nao colocou na
// biblioteca; se nao achou nenhum, devolve todos
// os ocultos, pra contagem do aviso ser a de
// verdade. Com ocultar desligado, e a primeira
// pagina so.
suspend fun buscarAnimesAteVisivel(
    context: Context,
    fonteId: Long,
    limite: Int,
    buscarPagina: suspend (Int) -> AnimesPage,
): List<SAnime> {
    val ocultar = ocultarNaBibliotecaAnimeAgora(context)
    val acumulados = mutableListOf<SAnime>()
    var pagina = 1
    var unicosAntes = 0
    while (true) {
        val resultado = buscarPagina(pagina)
        acumulados += sanitizarAnimes(resultado.animes)
        val unicos = acumulados.distinctBy { it.url }
        if (!ocultar) return unicos.take(limite)
        val naBiblioteca = try {
            AnimeBanco.urlsNaBiblioteca(
                context,
                fonteId,
                unicos.map { it.url },
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptySet()
        }
        val visiveis = unicos.filter { it.url !in naBiblioteca }
        // INKVERSE pacote 269: pagina repetida ou
        // vazia com hasNextPage verdadeiro para aqui,
        // sem gastar o teto de paginas no prazo de
        // cada uma.
        if (visiveis.isNotEmpty() || !resultado.hasNextPage ||
            unicos.size == unicosAntes
        ) {
            val ocultos = unicos.filter { it.url in naBiblioteca }
            return if (visiveis.isEmpty()) {
                ocultos
            } else {
                (visiveis + ocultos).take(limite)
            }
        }
        unicosAntes = unicos.size
        pagina++
    }
}
