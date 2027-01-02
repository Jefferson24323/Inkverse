package eu.kanade.tachiyomi.ui.browse.anime

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyGridState
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.BottomSheetDefaults
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SheetValue
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TriStateCheckbox
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.ColorPainter
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.state.ToggleableState
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import coil3.compose.AsyncImage
import eu.kanade.presentation.components.SearchToolbar
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredroundedfilled.ViewList
import mihon.icons.materialsymbols.rounded.BookmarkAdd
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.FlipToBack
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Save
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.SelectAll
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.roundedfilled.CheckCircle
import mihon.icons.materialsymbols.roundedfilled.Favorite
import mihon.icons.materialsymbols.roundedfilled.ViewModule
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

/**
 * INKVERSE - Tela da fonte de anime (fase 2b).
 *
 * Populares, Recentes (quando a fonte suporta) e busca com os filtros
 * da própria fonte, em grade de capas. Tocar num anime abre os
 * detalhes (pacote 2b-2). Sem banco: os animes vistos ficam em memória.
 */

private enum class ListagemAnime { POPULARES, RECENTES, BUSCA }

// INKVERSE pacote 266: estado da fonte aberta fora
// do composable. Antes morava em remember local e
// era descartado ao abrir os detalhes; na volta a
// listagem reiniciava sem busca nem filtro. Agora
// mora aqui, segurado pelo ViewModel da entrada de
// navegacao, igual ao BrowseSourceViewModel do
// manga: voltar mantem busca, filtros, paginas
// carregadas e rolagem. Pacote 337: sair e
// reabrir a mesma fonte continua de onde
// estava (AnimeFonteEstadoGuardado).
private class AnimeFonteEstado(
    fonteId: Long,
    recentesInicial: Boolean,
    buscaInicial: String?,
    buscasSalvas: List<BuscaSalvaFeed>,
) {
    val carregada = mutableStateOf(AnimeFontes.fonte(fonteId))
    val listagem = mutableStateOf(
        when {
            !buscaInicial.isNullOrBlank() -> ListagemAnime.BUSCA
            recentesInicial -> ListagemAnime.RECENTES
            else -> ListagemAnime.POPULARES
        },
    )
    val mostrarBusca = mutableStateOf(!buscaInicial.isNullOrBlank())
    val modoLista = mutableStateOf(false)
    val busca = mutableStateOf(buscaInicial.orEmpty())
    val filtros = mutableStateOf<AnimeFilterList?>(null)
    val animes = mutableStateOf<List<SAnime>>(emptyList())
    val pagina = mutableStateOf(0)
    val temProxima = mutableStateOf(false)
    val carregando = mutableStateOf(true)
    val carregandoMais = mutableStateOf(false)
    val erro = mutableStateOf<String?>(null)
    val erroPaginacao = mutableStateOf<String?>(null)
    val geracao = mutableStateOf(0)
    val tarefa = mutableStateOf<Job?>(null)
    val grade = LazyGridState()
    val lista = LazyListState()
    val selecionados = mutableStateOf<Set<String>>(emptySet())
    val buscasSalvasFonte = mutableStateOf(buscasSalvas)
    val versaoSelo = mutableStateOf(0)
    val mostrarOcultosBiblioteca = mutableStateOf(false)
    // INKVERSE pacote 318: sem contador de teto de
    // paginas automaticas; procura ate o fim.
}

private class AnimeFonteEstadoViewModel(
    val estado: AnimeFonteEstado,
) : ViewModel()

// INKVERSE pacote 337: estado guardado por
// fonte fora da entrada de navegacao. Antes
// sair da fonte descartava tudo: reabrir
// voltava pra pagina 1 e, com ocultar na
// biblioteca ligado, a tela "Procurando
// titulos fora da sua biblioteca" revarria
// as paginas ja adicionadas desde o comeco
// (print dele de 2027-01-02). Agora reabrir
// a mesma fonte continua de onde estava:
// listagem, busca, filtros, paginas e
// rolagem, e a procura retoma da pagina
// carregada. Entrada com busca ou Recentes
// pedidos so reusa se for o mesmo pedido;
// pedido diferente comeca a listagem nova.
// Guarda as ultimas fontes abertas, so em
// memoria; fechar o app descarta.
private object AnimeFonteEstadoGuardado {
    private val estados =
        LinkedHashMap<Long, AnimeFonteEstado>()

    fun obter(
        fonteId: Long,
        recentesInicial: Boolean,
        buscaInicial: String?,
        generoInicial: Boolean,
        criar: () -> AnimeFonteEstado,
    ): AnimeFonteEstado {
        val guardado = estados[fonteId]
        val mesmoPedido = guardado != null && when {
            !buscaInicial.isNullOrBlank() ->
                guardado.busca.value == buscaInicial &&
                    guardado.listagem.value ==
                    ListagemAnime.BUSCA
            recentesInicial ->
                guardado.listagem.value ==
                    ListagemAnime.RECENTES
            generoInicial -> false
            else -> true
        }
        val estado = if (guardado != null && mesmoPedido) {
            guardado
        } else {
            criar()
        }
        // Tarefa da entrada anterior foi cancelada
        // ao sair; nao deixar carregando preso. A
        // procura automatica retoma sozinha da
        // pagina carregada quando a tela volta.
        if (estado.tarefa.value?.isActive != true) {
            estado.carregandoMais.value = false
            if (estado.animes.value.isNotEmpty()) {
                estado.carregando.value = false
            }
        }
        estados.remove(fonteId)
        estados[fonteId] = estado
        while (estados.size > 3) {
            val antiga = estados.keys.firstOrNull {
                it != fonteId
            } ?: break
            estados.remove(antiga)
        }
        return estado
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AnimeSourceScreen(
    fonteId: Long,
    recentesInicial: Boolean = false,
    buscaInicial: String? = null,
    generoInicial: Boolean = false,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val mensagemSemEndereco = stringResource(
        MR.strings.ink_fonte_sem_endereco_webview,
    )
    // INKVERSE pacote 266: estado segurado pelo
    // ViewModel da entrada; o escopo e o dele, pra
    // carga nao cancelar ao abrir os detalhes.
    val estadoVm: AnimeFonteEstadoViewModel = viewModel(
        factory = viewModelFactory {
            initializer {
                AnimeFonteEstadoViewModel(
                    AnimeFonteEstadoGuardado.obter(
                        fonteId = fonteId,
                        recentesInicial = recentesInicial,
                        buscaInicial = buscaInicial,
                        generoInicial = generoInicial,
                    ) {
                        AnimeFonteEstado(
                            fonteId = fonteId,
                            recentesInicial = recentesInicial,
                            buscaInicial = buscaInicial,
                            buscasSalvas = AnimeFeed
                                .carregar(
                                    context.applicationContext,
                                )
                                .filter { it.fonteId == fonteId },
                        )
                    },
                )
            }
        },
    )
    val estado = estadoVm.estado
    val escopo = estadoVm.viewModelScope

    var carregada by estado.carregada
    var listagem by estado.listagem
    var mostrarBusca by estado.mostrarBusca
    var modoLista by estado.modoLista
    var busca by estado.busca
    var filtros by estado.filtros
    var mostrarFiltros by remember { mutableStateOf(false) }
    // Estados dos filtros antes de abrir a folha: cancelar
    // restaura, em vez de aplicar sem querer.
    var estadosFiltrosAntes by remember {
        mutableStateOf<List<Pair<AnimeFilter<*>, Any?>>?>(null)
    }
    var animes by estado.animes
    var pagina by estado.pagina
    var temProxima by estado.temProxima
    var carregando by estado.carregando
    var carregandoMais by estado.carregandoMais
    var erro by estado.erro
    var erroPaginacao by estado.erroPaginacao
    // Geracao + Job: resposta velha (busca anterior, pagina antiga)
    // nunca sobrescreve a listagem atual.
    var geracao by estado.geracao
    var tarefa by estado.tarefa
    val grade = estado.grade
    val lista = estado.lista

    // Selecao multipla (padrao AniZen): segurar numa capa entra
    // no modo; tocar alterna. Guarda as urls selecionadas.
    var selecionados by estado.selecionados
    var salvandoSelecao by remember { mutableStateOf(false) }
    var mostrarCategoriasSelecao by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 40): salvar a listagem atual no
    // Feed e chips das buscas ja salvas desta fonte.
    var mostrarSalvarFeed by remember { mutableStateOf(false) }
    var buscasSalvasFonte by estado.buscasSalvasFonte
    val modoSelecao = selecionados.isNotEmpty()
    // INKVERSE (auditoria 63): selo "na biblioteca" nas
    // capas, igual ao manga. versaoSelo sobe depois de
    // salvar a selecao, pra o selo aparecer na hora.
    var versaoSelo by estado.versaoSelo
    // INKVERSE pacote 258: Mostrar da pagina toda
    // oculta vale so nesta listagem; listagem nova
    // volta a ocultar, sem desligar a opcao.
    var mostrarOcultosBiblioteca by estado.mostrarOcultosBiblioteca
    // INKVERSE pacote 318: a busca automatica por
    // titulo fora da biblioteca nao tem mais teto
    // de paginas; vai ate achar ou a fonte acabar.
    // INKVERSE pacote 342: estado com as urls
    // conferidas, pra titulo nao conferido nao
    // piscar na grade antes de sumir.
    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = fonteId,
        animes = animes,
        versao = versaoSelo,
    )
    val urlsBiblioteca = estadoBiblioteca.naBiblioteca
    // INKVERSE pacote 192: com a opcao ligada, titulo que
    // ja esta na biblioteca some da listagem, igual ao
    // manga. A consulta e a mesma do selo (indice
    // fonte+url, so as urls da tela), entao nao pesa com
    // a biblioteca de 94 mil itens.
    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()
    // INKVERSE pacote 207: capas personalizadas da
    // listagem numa consulta so, nao uma por capa.
    val capasPersonalizadas = capasPersonalizadasAnime(
        fonteId = fonteId,
        animes = animes,
    )
    val animesVisiveis = remember(
        animes,
        estadoBiblioteca,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca) {
            // INKVERSE pacote 342: so titulo ja
            // conferido e fora da biblioteca
            // aparece; o nao conferido espera a
            // consulta em vez de aparecer e sumir.
            animes.filter {
                it.url in estadoBiblioteca.conferidas &&
                    it.url !in urlsBiblioteca
            }
        } else {
            animes
        }
    }

    // INKVERSE pacote 343: contador so dos
    // novos. Print dele com 418 selecionados
    // e o botao prometendo adicionar os 418,
    // incluindo ja salvo visivel na grade:
    // "a pessoa vai achar que add essa
    // quantidade toda sem ter add". Ele
    // pediu so quantos vao ser adicionados
    // de verdade, sem dizer quantos ja
    // estao salvos, igual ao AniZen, onde
    // esse contador enganando nao existe
    // (Apache 2.0, adaptado com credito).
    // Titulo ainda nao conferido nao entra
    // na conta ate a consulta voltar.
    val novosSelecionados = remember(
        selecionados,
        estadoBiblioteca,
    ) {
        selecionados.count {
            it in estadoBiblioteca.conferidas &&
                it !in urlsBiblioteca
        }
    }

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

    fun salvarSelecionados(categoriaIds: Set<Long> = emptySet()) {
        if (salvandoSelecao) return
        val escolhidos = animes.filter { it.url in selecionados }
        if (escolhidos.isEmpty()) return
        salvandoSelecao = true
        escopo.launch {
            var novos = 0
            try {
                escolhidos.forEach { anime ->
                    if (AnimeBanco.adicionarBibliotecaComCategorias(
                            context,
                            fonteId,
                            anime,
                            categoriaIds,
                        )
                    ) {
                        novos++
                    }
                }
                // INKVERSE pacote 343: aviso so
                // com quantos entraram, sem dizer
                // quantos ja estavam salvos, como
                // ele pediu e igual ao AniZen.
                context.toast(
                    when {
                        novos > 0 -> context.stringResource(
                            MR.strings
                                .ink_novos_adicionados_biblioteca,
                            novos,
                        )
                        categoriaIds.isNotEmpty() ->
                            context.stringResource(
                                MR.strings.ink_categorias_salvas,
                            )
                        else -> context.stringResource(
                            MR.strings.ink_nenhum_novo_adicionar,
                        )
                    },
                )
                selecionados = emptySet()
                versaoSelo++
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                context.toast("Não deu pra salvar na biblioteca. Tente de novo.")
            } finally {
                salvandoSelecao = false
            }
        }
    }

    fun carregarPagina(proxima: Boolean) {
        val atual = carregada ?: return
        if (proxima) {
            if (carregandoMais || !temProxima) return
            carregandoMais = true
            erroPaginacao = null
        } else {
            // Listagem nova cancela a anterior: a resposta velha
            // nao pode sobrescrever esta.
            geracao++
            tarefa?.cancel()
            selecionados = emptySet()
            mostrarOcultosBiblioteca = false
            carregando = true
            erro = null
            erroPaginacao = null
        }
        val minhaGeracao = geracao
        val paginaAlvo = if (proxima) pagina + 1 else 1
        val modo = listagem
        val texto = busca.trim()
        val filtrosAtuais = filtros
        tarefa = escopo.launch {
            try {
                val (resultado, filtrosObtidos) = chamarFonte {
                    withContext(Dispatchers.IO) {
                        val fonte = atual.fonte
                        when (modo) {
                            ListagemAnime.POPULARES ->
                                fonte.getPopularAnime(paginaAlvo) to null
                            ListagemAnime.RECENTES ->
                                fonte.getLatestUpdates(paginaAlvo) to null
                            ListagemAnime.BUSCA -> {
                                val lista = filtrosAtuais ?: fonte.getFilterList()
                                // Com texto, filtro placeholder (só
                                // Header/Separator) é descartado,
                                // como no AniZen.
                                val uteis = if (texto.isNotBlank()) {
                                    AnimeFilterList(
                                        lista.filter {
                                            it !is AnimeFilter.Header &&
                                                it !is AnimeFilter.Separator
                                        },
                                    )
                                } else {
                                    lista
                                }
                                fonte.getSearchAnime(paginaAlvo, texto, uteis) to lista
                            }
                        }
                    }
                }
                if (minhaGeracao != geracao) return@launch
                if (filtros == null && filtrosObtidos != null) {
                    filtros = filtrosObtidos
                }
                val novos = sanitizarAnimes(resultado.animes)
                if (!proxima && modo == ListagemAnime.BUSCA &&
                    texto.isNotBlank() && novos.isEmpty()
                ) {
                    // INKVERSE pacote 297: lista vazia na
                    // busca tenta as variantes igual a
                    // excecao de sem resultados.
                    throw Exception("No more results found")
                }
                val urlsAntes = animes.map { it.url }.toSet()
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos
                }
                pagina = paginaAlvo
                // INKVERSE pacote 269: fonte repetindo a
                // mesma pagina com hasNextPage verdadeiro
                // nao tem proxima de verdade; sem isto a
                // paginacao pede pagina igual sem fim.
                temProxima = resultado.hasNextPage &&
                    if (proxima) {
                        novos.any { it.url !in urlsAntes }
                    } else {
                        novos.isNotEmpty()
                    }
                erro = null
                erroPaginacao = null
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao != geracao) return@launch
                if (ehSemResultadosFonte(e)) {
                    // INKVERSE pacote 297: sem resultados
                    // nao e erro. Na busca, tenta as
                    // variantes do texto e uma vez sem
                    // os filtros padrao da fonte, que
                    // podem esconder tudo; so desiste
                    // se nenhuma trouxer titulo.
                    var achou = false
                    if (!proxima && modo == ListagemAnime.BUSCA &&
                        texto.isNotBlank()
                    ) {
                        val tentativas =
                            variantesBuscaFonte(texto)
                                .map { it to true } +
                                listOf(texto to false)
                        for ((termo, comFiltros) in tentativas) {
                            if (achou) break
                            try {
                                val resultado = chamarFonte {
                                    withContext(Dispatchers.IO) {
                                        val lista = if (comFiltros) {
                                            filtrosAtuais
                                                ?: atual.fonte
                                                    .getFilterList()
                                        } else {
                                            AnimeFilterList()
                                        }
                                        val uteis = AnimeFilterList(
                                            lista.filter {
                                                it !is AnimeFilter.Header &&
                                                    it !is
                                                        AnimeFilter.Separator
                                            },
                                        )
                                        atual.fonte.getSearchAnime(
                                            1,
                                            termo,
                                            uteis,
                                        )
                                    }
                                }
                                if (minhaGeracao != geracao) {
                                    return@launch
                                }
                                val novos =
                                    sanitizarAnimes(resultado.animes)
                                if (novos.isNotEmpty()) {
                                    animes = novos
                                    pagina = 1
                                    temProxima = resultado.hasNextPage
                                    erro = null
                                    erroPaginacao = null
                                    achou = true
                                }
                            } catch (e2: CancellationException) {
                                throw e2
                            } catch (e2: Throwable) {
                                if (!ehSemResultadosFonte(e2)) {
                                    if (minhaGeracao == geracao) {
                                        animes = emptyList()
                                        erro = mensagemErroFonte(e2)
                                    }
                                    achou = true
                                }
                            }
                        }
                    }
                    if (!achou) {
                        if (proxima) {
                            temProxima = false
                        } else {
                            animes = emptyList()
                            temProxima = false
                            erro = null
                        }
                    }
                } else if (proxima) {
                    // Erro de paginacao aparece, com tentar de novo,
                    // em vez de a lista simplesmente parar.
                    erroPaginacao = mensagemErroFonte(e)
                } else {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracao) {
                    carregando = false
                    carregandoMais = false
                }
            }
        }
    }

    fun executarBusca() {
        listagem = ListagemAnime.BUSCA
        carregarPagina(proxima = false)
    }

    fun abrirFiltros() {
        escopo.launch {
            if (filtros == null) {
                filtros = try {
                    chamarFonte {
                        withContext(Dispatchers.IO) {
                            carregada?.fonte?.getFilterList()
                        }
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    AnimeFilterList()
                }
            }
            estadosFiltrosAntes = filtros?.let { fotografarFiltros(it) }
            mostrarFiltros = true
        }
    }

    // INKVERSE (auditoria 40): salva a listagem atual no
    // Feed. Popular/Recentes salvam so o modo; busca salva
    // termo + filtros atuais serializados por nome/tipo/
    // estado (AnimeFeed), pra reaplicar igual depois.
    fun modoAtualFeed(): String = when (listagem) {
        ListagemAnime.POPULARES -> "popular"
        ListagemAnime.RECENTES -> "recentes"
        ListagemAnime.BUSCA -> "busca"
    }

    fun descricaoSalvarFeed(): String {
        val nomeFonte = carregada?.nome ?: "esta fonte"
        return when (listagem) {
            ListagemAnime.POPULARES ->
                "Vai salvar Popular de " + nomeFonte + " no Feed."
            ListagemAnime.RECENTES ->
                "Vai salvar Recentes de " + nomeFonte + " no Feed."
            ListagemAnime.BUSCA -> {
                val termo = busca.trim()
                "Vai salvar " + nomeFonte +
                    (
                        if (termo.isBlank()) {
                            " com os filtros atuais"
                        } else {
                            " buscando \"" + termo + "\" com os filtros atuais"
                        }
                        ) + " no Feed."
            }
        }
    }

    fun salvarNoFeed(nome: String) {
        val atual = carregada ?: return
        val modo = modoAtualFeed()
        val salva = AnimeFeed.adicionar(
            context = context,
            fonteId = fonteId,
            fonteNome = atual.nome,
            pacote = atual.pacote,
            nome = nome,
            termo = if (modo == "busca") busca.trim() else "",
            modo = modo,
            filtrosJson = if (modo == "busca") {
                AnimeFeed.serializarFiltros(filtros)
            } else {
                ""
            },
        )
        if (salva == null) {
            context.toast(
                "Feed cheio: exclua uma busca salva no Feed " +
                    "antes de salvar outra.",
            )
        } else {
            buscasSalvasFonte = AnimeFeed.carregar(context)
                .filter { it.fonteId == fonteId }
            context.toast("Salvo no Feed: " + salva.nome)
        }
    }

    // Tocar no chip reaplica a busca salva nesta fonte:
    // redefine os filtros, aplica os estados salvos por
    // nome/tipo e busca de novo, igual ao AniZen.
    fun aplicarBuscaSalva(salva: BuscaSalvaFeed) {
        when (salva.modo) {
            "popular" -> {
                listagem = ListagemAnime.POPULARES
                carregarPagina(proxima = false)
            }
            "recentes" -> {
                listagem = if (carregada?.suportaRecentes == true) {
                    ListagemAnime.RECENTES
                } else {
                    ListagemAnime.POPULARES
                }
                carregarPagina(proxima = false)
            }
            else -> escopo.launch {
                if (filtros == null) {
                    filtros = try {
                        chamarFonte {
                            withContext(Dispatchers.IO) {
                                carregada?.fonte?.getFilterList()
                            }
                        }
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: Throwable) {
                        AnimeFilterList()
                    }
                }
                filtros?.let { lista ->
                    redefinirFiltros(lista)
                    AnimeFeed.aplicarFiltros(lista, salva.filtrosJson)
                }
                busca = salva.termo
                mostrarBusca = salva.termo.isNotBlank()
                listagem = ListagemAnime.BUSCA
                carregarPagina(proxima = false)
            }
        }
    }

    LaunchedEffect(fonteId) {
        // Sempre passa pela carga: se uma preferencia da fonte
        // mudou (dominio/site), a instancia e recriada aqui em
        // vez de reusar a velha; sem mudanca, e so conferir o
        // cache. Abrir a fonte tambem marca a ultima utilizada.
        val anterior = carregada
        AnimeFontes.carregar(context)
        carregada = AnimeFontes.fonte(fonteId)
        if (carregada != null) {
            AnimeFontes.registrarUltimaFonte(context, fonteId)
            if (carregada !== anterior) {
                filtros = null
                animes = emptyList()
                pagina = 0
                temProxima = false
            }
        }
        // "Recentes" da aba Fontes cai pra Populares se a fonte nao
        // suportar listagem de recentes.
        if (listagem == ListagemAnime.RECENTES &&
            carregada?.suportaRecentes != true
        ) {
            listagem = ListagemAnime.POPULARES
        }
        if (carregada != null && animes.isEmpty()) {
            // INKVERSE pacote 201: genero tocado nos
            // detalhes busca na fonte igual ao manga:
            // se a fonte tem filtro com esse genero,
            // ele entra ligado e a busca vai sem texto;
            // sem filtro, busca o nome do genero.
            if (generoInicial && busca.isNotBlank()) {
                val lista = try {
                    chamarFonte {
                        withContext(Dispatchers.IO) {
                            carregada?.fonte?.getFilterList()
                        }
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    null
                }
                if (lista != null) {
                    filtros = lista
                    if (aplicarGeneroNosFiltrosAnime(lista, busca)) {
                        busca = ""
                        mostrarBusca = false
                    }
                }
            }
            carregarPagina(proxima = false)
        }
    }

    // INKVERSE pacote 265: pagina inteira ja na
    // biblioteca nao para no aviso; carrega a
    // proxima sozinho ate achar titulo de fora, a
    // fonte acabar ou dar erro de paginacao.
    // Pacote 318: sem teto de paginas, pra o aviso
    // de todos ocultos so sair quando for verdade.
    LaunchedEffect(
        animesVisiveis.isEmpty(),
        animes.isEmpty(),
        temProxima,
        carregando,
        carregandoMais,
        pagina,
        erroPaginacao,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
        estadoBiblioteca.conferidas.size,
    ) {
        // INKVERSE pacote 342: a procura so pede
        // a proxima pagina depois de conferir a
        // atual na biblioteca; antes disparava
        // com a consulta ainda andando e
        // carregava pagina a mais a cada piscada.
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca &&
            animes.isNotEmpty() && animesVisiveis.isEmpty() &&
            animes.all { it.url in estadoBiblioteca.conferidas } &&
            temProxima && !carregando && !carregandoMais &&
            erroPaginacao == null
        ) {
            carregarPagina(proxima = true)
        }
    }

    // Paginacao ao chegar perto do fim da grade.
    // INKVERSE pacote 319: sem distinctUntilChanged
    // e reiniciando a cada pagina/visiveis. Com
    // poucos titulos visiveis a tela nao enche,
    // "perto do fim" fica verdadeiro direto e o
    // distinct bloqueava as paginas seguintes: a
    // fonte parava com um titulo so (print dele).
    // Com erro de paginacao aberto nao pede de
    // novo sozinho; o tentar de novo fica na tela.
    LaunchedEffect(
        grade,
        temProxima,
        pagina,
        carregandoMais,
        erroPaginacao,
        animesVisiveis.size,
    ) {
        snapshotFlow {
            val info = grade.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 6 && info.totalItemsCount > 0
        }.collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando &&
                !carregandoMais && erroPaginacao == null
            ) {
                carregarPagina(proxima = true)
            }
        }
    }

    // INKVERSE pacote 319: mesmo gatilho da grade
    // no modo lista, sem distinctUntilChanged.
    LaunchedEffect(
        lista,
        temProxima,
        pagina,
        carregandoMais,
        erroPaginacao,
        animesVisiveis.size,
    ) {
        snapshotFlow {
            val info = lista.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 4 && info.totalItemsCount > 0
        }.collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando &&
                !carregandoMais && erroPaginacao == null
            ) {
                carregarPagina(proxima = true)
            }
        }
    }

    BackHandler(enabled = modoSelecao) {
        selecionados = emptySet()
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        // INKVERSE pacote 334: busca na fonte igual
        // ao AniZen e a fonte de manga, com o
        // SearchToolbar trocando o titulo pelo campo
        // "Pesquisar..." na barra do topo (Apache
        // 2.0, adaptado com credito). O estado e a
        // busca sao os mesmos de antes.
        SearchToolbar(
            searchQuery = if (mostrarBusca) busca else null,
            onChangeSearchQuery = { novo ->
                if (novo == null) {
                    mostrarBusca = false
                } else {
                    mostrarBusca = true
                    busca = novo
                }
            },
            titleContent = {
                Text(
                    text = if (modoSelecao) {
                        // INKVERSE pacote 343: so os
                        // novos, nao a selecao inteira.
                        novosSelecionados.toString()
                    } else {
                        carregada?.nome
                            ?: stringResource(MR.strings.ink_fonte_de_anime)
                    },
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            },
            navigateUp = {
                if (modoSelecao) {
                    selecionados = emptySet()
                } else {
                    navigator.pop()
                }
            },
            onSearch = { termo ->
                busca = termo
                executarBusca()
            },
            onClickCloseSearch = { mostrarBusca = false },
            actions = {
                if (modoSelecao) {
                    IconButton(
                        onClick = {
                            // INKVERSE pacote 342: seleciona
                            // so o que esta visivel na tela,
                            // igual ao AniZen. Antes pegava
                            // tambem os ocultos ja salvos
                            // acumulados pela procura, e o
                            // aviso dizia centenas ja na
                            // biblioteca sem ele ver.
                            selecionados = animesVisiveis
                                .map { it.url }.toSet()
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.SelectAll,
                            contentDescription = stringResource(
                                MR.strings.ink_selecionar_tudo,
                            ),
                        )
                    }
                    IconButton(
                        onClick = {
                            // INKVERSE pacote 342: inverter
                            // tambem so nos visiveis.
                            val todas = animesVisiveis
                                .map { it.url }.toSet()
                            selecionados = todas - selecionados
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.FlipToBack,
                            contentDescription = stringResource(
                                MR.strings.ink_inverter_selecao,
                            ),
                        )
                    }
                }
                // INKVERSE pacote 177: globo da WebView na
                // fonte aberta, igual a fonte de manga aberta.
                if (!modoSelecao) {
                    IconButton(
                        onClick = {
                            abrirWebViewFonteAnime(
                                context = context,
                                navigator = navigator,
                                nome = carregada?.nome
                                    ?: "Fonte de anime",
                                fonteHttp = carregada?.fonte
                                    as? AnimeHttpSource,
                                siteUrl = null,
                                sourceId = fonteId,
                                mensagemSemEndereco =
                                mensagemSemEndereco,
                            )
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Public,
                            contentDescription = stringResource(
                                MR.strings.action_open_in_web_view,
                            ),
                        )
                    }
                }
                IconButton(onClick = { modoLista = !modoLista }) {
                    Icon(
                        imageVector = if (modoLista) {
                            MaterialSymbols.RoundedFilled.ViewModule
                        } else {
                            MaterialSymbols.AutoMirroredRoundedFilled.ViewList
                        },
                        contentDescription = if (modoLista) {
                            stringResource(MR.strings.ink_ver_em_grade)
                        } else {
                            stringResource(MR.strings.ink_ver_em_lista)
                        },
                    )
                }
                // Tres pontos igual ao print: Atualizar e, quando a
                // fonte tem configuracoes proprias, Configuracoes.
                var menuFonteAberto by remember { mutableStateOf(false) }
                Box {
                    IconButton(onClick = { menuFonteAberto = true }) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.MoreVert,
                            contentDescription = stringResource(
                                MR.strings.ink_mais_opcoes,
                            ),
                        )
                    }
                    DropdownMenu(
                        expanded = menuFonteAberto,
                        onDismissRequest = { menuFonteAberto = false },
                    ) {
                        DropdownMenuItem(
                            text = {
                                Text(stringResource(MR.strings.ink_salvar_no_feed))
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.BookmarkAdd,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                mostrarSalvarFeed = true
                            },
                        )
                        DropdownMenuItem(
                            text = {
                                Text(stringResource(MR.strings.ink_atualizar))
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Refresh,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                carregarPagina(proxima = false)
                            },
                        )
                        // INKVERSE (auditoria 54): configuracoes
                        // sempre no menu, com tela do INKVERSE
                        // quando a fonte nao tem a propria.
                        DropdownMenuItem(
                            text = {
                                Text(
                                    stringResource(
                                        MR.strings.ink_configuracoes_da_fonte,
                                    ),
                                )
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Settings,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                navigator.push(
                                    AnimeSourcePreferencesRoute(
                                        sourceId = fonteId,
                                        pacote = carregada?.pacote,
                                        nome = carregada?.nome,
                                    ),
                                )
                            },
                        )
                    }
                }
            },
        )

        if (carregada == null && !carregando) {
            Text(
                text = stringResource(MR.strings.ink_esta_fonte_nao_esta_mais),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(16.dp),
            )
            return@Column
        }

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            ChipListagemAnime(
                rotulo = stringResource(MR.strings.ink_popular),
                icone = MaterialSymbols.RoundedFilled.Favorite,
                selecionado = listagem == ListagemAnime.POPULARES,
                onClick = {
                    listagem = ListagemAnime.POPULARES
                    carregarPagina(proxima = false)
                },
            )
            if (carregada?.suportaRecentes == true) {
                ChipListagemAnime(
                    rotulo = stringResource(MR.strings.ink_recentes),
                    icone = MaterialSymbols.Rounded.Schedule,
                    selecionado = listagem == ListagemAnime.RECENTES,
                    onClick = {
                        listagem = ListagemAnime.RECENTES
                        carregarPagina(proxima = false)
                    },
                )
            }
            ChipListagemAnime(
                rotulo = stringResource(MR.strings.ink_filtrar),
                icone = MaterialSymbols.Rounded.FilterList,
                selecionado = listagem == ListagemAnime.BUSCA,
                onClick = { abrirFiltros() },
            )
            // INKVERSE (auditoria 40): buscas salvas desta
            // fonte como chips, igual ao AniZen. Renomear e
            // excluir ficam na tela do Feed.
            buscasSalvasFonte.forEach { salva ->
                ChipListagemAnime(
                    rotulo = salva.nome,
                    icone = MaterialSymbols.Rounded.BookmarkAdd,
                    selecionado = false,
                    onClick = { aplicarBuscaSalva(salva) },
                )
            }
        }
        Spacer(Modifier.height(8.dp))

        when {
            carregando && animes.isEmpty() -> {
                // INKVERSE pacote 334: grade de cartoes
                // de carregamento igual ao print, no
                // lugar da rodinha no meio da tela.
                LazyVerticalGrid(
                    columns = GridCells.Fixed(3),
                    contentPadding = PaddingValues(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                    userScrollEnabled = false,
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth(),
                ) {
                    items(9) {
                        Column {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .aspectRatio(0.7f)
                                    .clip(RoundedCornerShape(12.dp))
                                    .background(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                            )
                            Spacer(Modifier.height(8.dp))
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth(0.85f)
                                    .height(12.dp)
                                    .clip(RoundedCornerShape(6.dp))
                                    .background(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                            )
                            Spacer(Modifier.height(6.dp))
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth(0.55f)
                                    .height(12.dp)
                                    .clip(RoundedCornerShape(6.dp))
                                    .background(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                            )
                        }
                    }
                }
            }
            erro != null && animes.isEmpty() -> {
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Text(
                        text = erro.orEmpty(),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.error,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(onClick = { carregarPagina(proxima = false) }) {
                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                    }
                }
            }
            animes.isEmpty() -> {
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Text(
                        text = stringResource(
                            when {
                                listagem == ListagemAnime.BUSCA ->
                                    MR.strings.ink_nenhum_anime_encontrado_com_essa
                                listagem == ListagemAnime.RECENTES &&
                                    carregada?.suportaRecentes != true ->
                                    MR.strings.ink_fonte_sem_recentes
                                listagem == ListagemAnime.RECENTES ->
                                    MR.strings.ink_recentes_vazio_fonte
                                else ->
                                    MR.strings.ink_a_fonte_nao_devolveu_nenhum
                            },
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (listagem != ListagemAnime.BUSCA) {
                        Spacer(Modifier.height(16.dp))
                        Button(
                            onClick = { carregarPagina(proxima = false) },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_tentar_de_novo,
                                ),
                            )
                        }
                    }
                    if (listagem == ListagemAnime.RECENTES) {
                        Spacer(Modifier.height(8.dp))
                        TextButton(
                            onClick = {
                                listagem = ListagemAnime.POPULARES
                                carregarPagina(proxima = false)
                            },
                        ) {
                            Text(stringResource(MR.strings.ink_popular))
                        }
                    }
                }
            }
            // INKVERSE pacote 342: procura dentro da grade.
            else -> {
                if (modoLista) {
                    LazyColumn(
                        state = lista,
                        contentPadding = PaddingValues(
                            start = 16.dp,
                            end = 16.dp,
                            top = 8.dp,
                            bottom = 24.dp,
                        ),
                        verticalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth(),
                    ) {
                        if (animesVisiveis.isEmpty()) {
                            item(key = "procurando-fora") {
                                AvisoProcurandoForaBiblioteca(
                                    procurando = carregandoMais ||
                                        (
                                            temProxima &&
                                                erroPaginacao == null
                                            ),
                                    ocultos = animes.size,
                                    onMostrar = {
                                        mostrarOcultosBiblioteca =
                                            true
                                    },
                                )
                            }
                        }
                        animesVisiveis.forEach { anime ->
                            item(key = anime.url) {
                                ItemAnimeLista(
                                    fonteId = fonteId,
                                    capaPersonalizada =
                                    capasPersonalizadas[anime.url],
                                    anime = anime,
                                    selecionado = anime.url in selecionados,
                                    naBiblioteca = anime.url in urlsBiblioteca,
                                    onClick = { abrirAnime(anime) },
                                    onLongClick = { alternarSelecao(anime) },
                                )
                            }
                        }
                        if (carregandoMais) {
                            item(key = "carregando-mais") {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        // INKVERSE pacote 319: poucos
                        // visiveis com proxima pagina ganham
                        // Carregar mais na mao; fonte que
                        // acabou diz que e o fim da lista.
                        if (!carregandoMais &&
                            erroPaginacao == null &&
                            (
                                !temProxima ||
                                    animesVisiveis.size < 12
                                )
                        ) {
                            item(key = "fim-ou-mais") {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment =
                                    Alignment.CenterHorizontally,
                                ) {
                                    if (temProxima) {
                                        Button(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = true,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_carregar_mais,
                                                ),
                                            )
                                        }
                                    } else {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fim_da_fonte,
                                            ),
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                        Spacer(Modifier.height(8.dp))
                                        TextButton(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = false,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_atualizar,
                                                ),
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
                            item(key = "erro-paginacao") {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                ) {
                                    Text(
                                        text = mensagem,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                    Spacer(Modifier.height(8.dp))
                                    Button(
                                        onClick = { carregarPagina(proxima = true) },
                                    ) {
                                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                                    }
                                }
                            }
                        }
                    }
                } else {
                    LazyVerticalGrid(
                        // INKVERSE pacote 167: grade adaptativa,
                        // mais colunas em tablet/celular deitado
                        // sem esticar a capa.
                        columns = GridCells.Adaptive(minSize = 110.dp),
                        state = grade,
                        contentPadding = PaddingValues(
                            start = 16.dp,
                            end = 16.dp,
                            top = 8.dp,
                            bottom = 24.dp,
                        ),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth(),
                    ) {
                        if (animesVisiveis.isEmpty()) {
                            item(
                                key = "procurando-fora",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                AvisoProcurandoForaBiblioteca(
                                    procurando = carregandoMais ||
                                        (
                                            temProxima &&
                                                erroPaginacao == null
                                            ),
                                    ocultos = animes.size,
                                    onMostrar = {
                                        mostrarOcultosBiblioteca =
                                            true
                                    },
                                )
                            }
                        }
                        items(animesVisiveis, key = { it.url }) { anime ->
                            ItemAnimeGrade(
                                fonteId = fonteId,
                                capaPersonalizada =
                                capasPersonalizadas[anime.url],
                                anime = anime,
                                selecionado = anime.url in selecionados,
                                naBiblioteca = anime.url in urlsBiblioteca,
                                onClick = { abrirAnime(anime) },
                                onLongClick = { alternarSelecao(anime) },
                            )
                        }
                        if (carregandoMais) {
                            item(span = { GridItemSpan(maxLineSpan) }) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        // INKVERSE pacote 319: mesmo rodape
                        // da lista, na grade.
                        if (!carregandoMais &&
                            erroPaginacao == null &&
                            (
                                !temProxima ||
                                    animesVisiveis.size < 12
                                )
                        ) {
                            item(
                                key = "fim-ou-mais",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment =
                                    Alignment.CenterHorizontally,
                                ) {
                                    if (temProxima) {
                                        Button(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = true,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_carregar_mais,
                                                ),
                                            )
                                        }
                                    } else {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fim_da_fonte,
                                            ),
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                        Spacer(Modifier.height(8.dp))
                                        TextButton(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = false,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_atualizar,
                                                ),
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
                            item(
                                key = "erro-paginacao",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                ) {
                                    Text(
                                        text = mensagem,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                    Spacer(Modifier.height(8.dp))
                                    Button(
                                        onClick = { carregarPagina(proxima = true) },
                                    ) {
                                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        if (modoSelecao) {
            Surface(
                color = MaterialTheme.colorScheme.surfaceContainer,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .navigationBarsPadding(),
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier
                            .weight(1f)
                            .clickable(
                                enabled = !salvandoSelecao &&
                                    novosSelecionados > 0,
                            ) {
                                salvarSelecionados()
                            }
                            .padding(vertical = 10.dp),
                    ) {
                        if (salvandoSelecao) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(24.dp),
                            )
                        } else {
                            // INKVERSE (auditoria 58b): coracao
                            // de favoritar preenchido, igual ao
                            // dos detalhes, junto do nome.
                            Icon(
                                imageVector = MaterialSymbols
                                    .RoundedFilled.Favorite,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.primary,
                            )
                        }
                        Text(
                            // INKVERSE pacote 343: so
                            // quantos vao entrar de
                            // verdade, sem contar ja
                            // salvo.
                            text = stringResource(
                                MR.strings
                                    .ink_adicionar_novos_biblioteca,
                                novosSelecionados,
                            ),
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier
                            .weight(1f)
                            .clickable(enabled = !salvandoSelecao) {
                                mostrarCategoriasSelecao = true
                            }
                            .padding(vertical = 10.dp),
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Edit,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.primary,
                        )
                        Text(
                            text = stringResource(MR.strings.ink_categorias),
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
            }
        }

        if (mostrarSalvarFeed) {
            DialogoNomeBuscaFeed(
                titulo = stringResource(MR.strings.ink_salvar_no_feed),
                nomeInicial = AnimeFeed.nomeAutomatico(
                    fonteNome = carregada?.nome,
                    modo = modoAtualFeed(),
                    termo = busca.trim(),
                ),
                textoConfirmar = stringResource(MR.strings.ink_salvar),
                descricao = descricaoSalvarFeed(),
                onSalvar = { nome ->
                    mostrarSalvarFeed = false
                    salvarNoFeed(nome)
                },
                onFechar = { mostrarSalvarFeed = false },
            )
        }

        if (mostrarCategoriasSelecao) {
            DialogoCategoriasAnime(
                iniciais = emptySet(),
                onSalvar = { escolhidas ->
                    salvarSelecionados(escolhidas)
                },
                onFechar = { mostrarCategoriasSelecao = false },
            )
        }
    }

    if (mostrarFiltros) {
        // INKVERSE (auditoria 58b): folha em meia-altura,
        // como ele pediu - nao abre toda. Arrastar a alca
        // pra cima expande, pra baixo recolhe ou fecha, e
        // a setinha com a dica mostra que tem mais filtro
        // rolando embaixo. Tocar na alca alterna tambem.
        val estadoFolhaFiltros = rememberModalBottomSheetState(
            skipPartiallyExpanded = false,
        )
        val escopoFolhaFiltros = rememberCoroutineScope()
        ModalBottomSheet(
            sheetState = estadoFolhaFiltros,
            dragHandle = {
                val expandida =
                    estadoFolhaFiltros.currentValue == SheetValue.Expanded
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            escopoFolhaFiltros.launch {
                                if (expandida) {
                                    estadoFolhaFiltros.partialExpand()
                                } else {
                                    estadoFolhaFiltros.expand()
                                }
                            }
                        }
                        .padding(bottom = 4.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    BottomSheetDefaults.DragHandle()
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = if (expandida) {
                                MaterialSymbols.Rounded.KeyboardArrowDown
                            } else {
                                MaterialSymbols.Rounded.KeyboardArrowUp
                            },
                            contentDescription = null,
                            modifier = Modifier.size(16.dp),
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Text(
                            text = if (expandida) {
                                stringResource(MR.strings.ink_arraste_para_baixo_para_recolher)
                            } else {
                                stringResource(MR.strings.ink_arraste_para_cima_para_ver)
                            },
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            },
            onDismissRequest = {
                // Fechar sem filtrar desfaz o que foi mexido.
                estadosFiltrosAntes?.let { restaurarFiltros(it) }
                estadosFiltrosAntes = null
                mostrarFiltros = false
            },
        ) {
            // Folha igual a do AniZen: Redefinir/salvar/Filtrar
            // fixos no topo e os filtros rolando embaixo, pra lista
            // de opcoes aberta nao esconder o rodape.
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .fillMaxHeight(0.9f)
                    .padding(horizontal = 16.dp)
                    .navigationBarsPadding(),
            ) {
                val lista = filtros
                var versaoFiltros by remember { mutableStateOf(0) }
                // Rotulos e opcoes da fonte traduzidos em lote
                // (Sort/Category/Tag em chines/ingles viram
                // portugues); enquanto nao chega, fica o original.
                val contextoFiltro = LocalContext.current
                var traducoesFiltro by remember {
                    mutableStateOf<Map<String, String>>(emptyMap())
                }
                LaunchedEffect(lista) {
                    if (!lista.isNullOrEmpty()) {
                        traducoesFiltro = TraducaoAutomatica.traduzirVarios(
                            contextoFiltro,
                            textosDosFiltros(lista),
                        )
                    }
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    TextButton(
                        onClick = {
                            lista?.let { redefinirFiltros(it) }
                            versaoFiltros++
                        },
                    ) {
                        Text(stringResource(MR.strings.ink_redefinir))
                    }
                    Spacer(Modifier.weight(1f))
                    IconButton(
                        onClick = {
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            mostrarSalvarFeed = true
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Save,
                            contentDescription = stringResource(MR.strings.ink_salvar_busca_no_feed),
                        )
                    }
                    Button(
                        onClick = {
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            carregarPagina(proxima = false)
                        },
                        shape = RoundedCornerShape(50),
                    ) {
                        Text(stringResource(MR.strings.ink_filtrar))
                    }
                }
                HorizontalDivider()
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .weight(1f)
                        .verticalScroll(rememberScrollState())
                        .padding(vertical = 8.dp),
                ) {
                    if (lista.isNullOrEmpty()) {
                        Text(
                            text = stringResource(MR.strings.ink_esta_fonte_nao_oferece_filtros),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    } else {
                        // key() remonta as linhas ao redefinir, pra os
                        // campos mostrarem o estado limpo.
                        androidx.compose.runtime.key(versaoFiltros) {
                            lista.forEach { filtro ->
                                LinhaFiltro(filtro, traducoesFiltro)
                            }
                        }
                    }
                    Spacer(Modifier.height(24.dp))
                }
            }
        }
    }
}

@Composable
private fun ChipListagemAnime(
    rotulo: String,
    icone: ImageVector,
    selecionado: Boolean,
    onClick: () -> Unit,
) {
    FilterChip(
        selected = selecionado,
        onClick = onClick,
        leadingIcon = {
            Icon(
                imageVector = icone,
                contentDescription = null,
                modifier = Modifier.size(FilterChipDefaults.IconSize),
            )
        },
        label = { Text(rotulo) },
    )
}

// INKVERSE pacote 342: aviso de procura por
// titulo fora da biblioteca dentro da grade,
// sem a grade sumir por baixo (segundo video
// dele). Mostrar continua a um toque.
@Composable
private fun AvisoProcurandoForaBiblioteca(
    procurando: Boolean,
    ocultos: Int,
    onMostrar: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (procurando) {
            CircularProgressIndicator()
            Spacer(Modifier.height(16.dp))
        }
        Text(
            text = if (procurando) {
                stringResource(
                    MR.strings.ink_procurando_fora_biblioteca,
                )
            } else {
                stringResource(
                    MR.strings.ink_todos_ocultos_contagem,
                    ocultos,
                )
            },
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(16.dp))
        Button(onClick = onMostrar) {
            Text(stringResource(MR.strings.ink_mostrar))
        }
    }
}

/** Capa arredondada com o titulo por cima, sobre degrade. */
@Composable
private fun ItemAnimeGrade(
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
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
        contentAlignment = Alignment.Center,
    ) {
        val capa = capaPersonalizada ?: anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto (cliente/cabecalhos/cache),
                // nao a URL crua.
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = naBiblioteca &&
                        capaPersonalizada == null,
                ),
                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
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
                .height(88.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(anime.title),
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 10.dp, vertical = 10.dp),
        )
        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
        // INKVERSE pacote 229 (Etapa 5): tipo do Play
        // no cartao do catalogo; some na selecao, onde
        // o canto e do marcador de selecionado.
        if (!selecionado) {
            SeloTipoPlay(
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(6.dp),
            )
        }
        if (selecionado) {
            Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                contentDescription = stringResource(MR.strings.ink_selecionado),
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

/** Mesmo anime em lista: cartao com capa pequena e titulo ao lado. */
@Composable
private fun ItemAnimeLista(
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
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
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(10.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(width = 56.dp, height = 80.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                val capa = capaPersonalizada ?: anime.thumbnail_url
                if (!capa.isNullOrBlank()) {
                    AsyncImage(
                        // INKVERSE pacote 340: capa com a fonte
                        // junto (cliente/cabecalhos/cache),
                        // nao a URL crua.
                        model = CapaFonteAnime(
                            fonteId = fonteId,
                            url = capa,
                            naBiblioteca = naBiblioteca &&
                                capaPersonalizada == null,
                        ),
                        placeholder = ColorPainter(
                            MaterialTheme.colorScheme.surfaceVariant,
                        ),
                        error = ColorPainter(
                            MaterialTheme.colorScheme.surfaceVariant,
                        ),
                        contentDescription = anime.title,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier
                            .fillMaxSize()
                            .alpha(if (naBiblioteca) 0.34f else 1f),
                    )
                } else {
                    Text(
                        text = anime.title.take(1).uppercase(),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                if (naBiblioteca) {
                    SeloNaBibliotecaAnime(
                        modifier = Modifier.align(Alignment.TopStart),
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = TraducaoAutomatica
                        .textoTraduzido(anime.title),
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 3,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(4.dp))
                SeloTipoPlay()
            }
            if (selecionado) {
                Spacer(Modifier.width(8.dp))
                Icon(
                    imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                    contentDescription = stringResource(MR.strings.ink_selecionado),
                    tint = MaterialTheme.colorScheme.primary,
                )
            }
        }
    }
}

/**
 * Fotografa o estado de cada filtro (inclusive filhos de Group),
 * pra folha de filtros poder cancelar sem aplicar. Copiar os
 * filtros em si nao da: sao subclasses abstratas da extensao.
 */
private fun fotografarFiltros(
    filtros: List<AnimeFilter<*>>,
): List<Pair<AnimeFilter<*>, Any?>> {
    val foto = mutableListOf<Pair<AnimeFilter<*>, Any?>>()
    for (filtro in filtros) {
        foto += filtro to filtro.state
        val filhos = (filtro as? AnimeFilter.Group<*>)?.state
        @Suppress("UNCHECKED_CAST")
        (filhos as? List<AnimeFilter<*>>)?.let { foto += fotografarFiltros(it) }
    }
    return foto
}

// Volta cada filtro ao estado inicial (botao Redefinir).
private fun redefinirFiltros(filtros: List<AnimeFilter<*>>) {
    for (filtro in filtros) {
        when (filtro) {
            is AnimeFilter.Text -> filtro.state = ""
            is AnimeFilter.CheckBox -> filtro.state = false
            is AnimeFilter.TriState ->
                filtro.state = AnimeFilter.TriState.STATE_IGNORE
            is AnimeFilter.Select<*> -> filtro.state = 0
            is AnimeFilter.Sort -> filtro.state = null
            is AnimeFilter.Group<*> -> {
                @Suppress("UNCHECKED_CAST")
                (filtro.state as? List<AnimeFilter<*>>)?.let {
                    redefinirFiltros(it)
                }
            }
            else -> Unit
        }
    }
}

private fun restaurarFiltros(foto: List<Pair<AnimeFilter<*>, Any?>>) {
    for ((filtro, estado) in foto) {
        @Suppress("UNCHECKED_CAST")
        (filtro as AnimeFilter<Any?>).state = estado
    }
}

// Todos os textos visiveis dos filtros, pra traduzir em lote.
private fun textosDosFiltros(filtros: List<AnimeFilter<*>>): List<String> {
    val textos = mutableListOf<String>()
    for (filtro in filtros) {
        textos += filtro.name
        when (filtro) {
            is AnimeFilter.Select<*> ->
                textos += filtro.values.map { it.toString() }
            is AnimeFilter.Sort -> textos += filtro.values.toList()
            is AnimeFilter.Group<*> -> {
                @Suppress("UNCHECKED_CAST")
                (filtro.state as? List<AnimeFilter<*>>)?.let {
                    textos += textosDosFiltros(it)
                }
            }
            else -> Unit
        }
    }
    return textos
}

/**
 * Campo Select/Sort da folha de filtros: tocar abre as opcoes
 * expandidas dentro da propria folha, igual ao AniZen, com a
 * opcao atual marcada; tocar numa opcao escolhe e fecha. Antes
 * era um menu flutuante aberto por clickable num campo somente
 * leitura, que consome o toque: a lista nem sempre abria e,
 * quando abria, cobria os outros campos.
 */
@Composable
private fun CampoFiltroComOpcoes(
    rotulo: String,
    valorAtual: String,
    aberto: Boolean,
    onAlternar: () -> Unit,
    opcoes: List<String>,
    indiceSelecionado: Int,
    onEscolher: (Int) -> Unit,
) {
    Box(modifier = Modifier.padding(vertical = 4.dp)) {
        OutlinedTextField(
            value = valorAtual,
            onValueChange = {},
            readOnly = true,
            label = { Text(rotulo) },
            trailingIcon = {
                Icon(
                    imageVector = if (aberto) {
                        MaterialSymbols.Rounded.KeyboardArrowUp
                    } else {
                        MaterialSymbols.Rounded.KeyboardArrowDown
                    },
                    contentDescription = null,
                )
            },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        // O campo somente leitura consome o toque (foco/selecao);
        // esta camada transparente por cima e quem recebe o clique.
        Box(
            modifier = Modifier
                .matchParentSize()
                .clickable { onAlternar() },
        )
    }
    if (aberto) {
        Surface(
            shape = RoundedCornerShape(12.dp),
            color = MaterialTheme.colorScheme.surfaceContainerLow,
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 4.dp, bottom = 8.dp),
        ) {
            // INKVERSE (auditoria 58): sem teto de altura
            // nem rolagem propria - as opcoes rolam junto
            // com a folha, ate o fim. Antes parava em
            // 320dp com rolagem aninhada e parecia cortado
            // na metade.
            Column(modifier = Modifier.fillMaxWidth()) {
                opcoes.forEachIndexed { indice, opcao ->
                    val atual = indice == indiceSelecionado
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { onEscolher(indice) }
                            .padding(horizontal = 12.dp, vertical = 10.dp),
                    ) {
                        RadioButton(selected = atual, onClick = null)
                        Spacer(Modifier.width(8.dp))
                        Text(
                            text = opcao,
                            style = MaterialTheme.typography.bodyMedium,
                            fontWeight = if (atual) {
                                FontWeight.Bold
                            } else {
                                FontWeight.Normal
                            },
                            color = if (atual) {
                                MaterialTheme.colorScheme.primary
                            } else {
                                MaterialTheme.colorScheme.onSurface
                            },
                            modifier = Modifier.weight(1f),
                        )
                    }
                }
            }
        }
    }
}

/** Um filtro da fonte, nos 8 tipos que a API define. */
@Composable
private fun LinhaFiltro(
    filtro: AnimeFilter<*>,
    traducoes: Map<String, String> = emptyMap(),
) {
    // Rotulo/opcao traduzido quando houver; senao o original.
    fun t(texto: String): String = traducoes[texto] ?: texto
    when (filtro) {
        is AnimeFilter.Header -> {
            Spacer(Modifier.height(12.dp))
            Text(
                text = t(filtro.name),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
        }
        is AnimeFilter.Separator -> {
            Spacer(Modifier.height(8.dp))
            HorizontalDivider()
            Spacer(Modifier.height(8.dp))
        }
        is AnimeFilter.Text -> {
            var texto by remember(filtro) { mutableStateOf(filtro.state) }
            OutlinedTextField(
                value = texto,
                onValueChange = {
                    texto = it
                    filtro.state = it
                },
                label = { Text(t(filtro.name)) },
                singleLine = true,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp),
            )
        }
        is AnimeFilter.CheckBox -> {
            var marcado by remember(filtro) { mutableStateOf(filtro.state) }
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        marcado = !marcado
                        filtro.state = marcado
                    }
                    .padding(vertical = 4.dp),
            ) {
                Checkbox(checked = marcado, onCheckedChange = null)
                Spacer(Modifier.width(8.dp))
                Text(t(filtro.name), style = MaterialTheme.typography.bodyMedium)
            }
        }
        is AnimeFilter.TriState -> {
            var estado by remember(filtro) { mutableStateOf(filtro.state) }
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        estado = when (estado) {
                            AnimeFilter.TriState.STATE_IGNORE ->
                                AnimeFilter.TriState.STATE_INCLUDE
                            AnimeFilter.TriState.STATE_INCLUDE ->
                                AnimeFilter.TriState.STATE_EXCLUDE
                            else -> AnimeFilter.TriState.STATE_IGNORE
                        }
                        filtro.state = estado
                    }
                    .padding(vertical = 4.dp),
            ) {
                TriStateCheckbox(
                    state = when (estado) {
                        AnimeFilter.TriState.STATE_INCLUDE -> ToggleableState.On
                        AnimeFilter.TriState.STATE_EXCLUDE -> ToggleableState.Indeterminate
                        else -> ToggleableState.Off
                    },
                    onClick = null,
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = t(filtro.name) + when (estado) {
                        AnimeFilter.TriState.STATE_INCLUDE -> " (incluir)"
                        AnimeFilter.TriState.STATE_EXCLUDE -> " (excluir)"
                        else -> ""
                    },
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
        is AnimeFilter.Select<*> -> {
            var selecionado by remember(filtro) { mutableStateOf(filtro.state) }
            var aberto by remember(filtro) { mutableStateOf(false) }
            CampoFiltroComOpcoes(
                rotulo = t(filtro.name),
                valorAtual = t(
                    filtro.values.getOrNull(selecionado)?.toString() ?: "",
                ),
                aberto = aberto,
                onAlternar = { aberto = !aberto },
                opcoes = filtro.values.map { t(it.toString()) },
                indiceSelecionado = selecionado,
                onEscolher = { indice ->
                    selecionado = indice
                    filtro.state = indice
                    aberto = false
                },
            )
        }
        is AnimeFilter.Sort -> {
            var selecao by remember(filtro) { mutableStateOf(filtro.state) }
            var aberto by remember(filtro) { mutableStateOf(false) }
            CampoFiltroComOpcoes(
                rotulo = t(filtro.name),
                valorAtual = selecao?.let { atual ->
                    filtro.values.getOrNull(atual.index)
                        ?.let {
                            t(it) + if (atual.ascending) " \u2191" else " \u2193"
                        }
                } ?: stringResource(MR.strings.ink_padrao_da_fonte),
                aberto = aberto,
                onAlternar = { aberto = !aberto },
                opcoes = listOf(stringResource(MR.strings.ink_padrao_da_fonte)) +
                    filtro.values.mapIndexed { indice, valor ->
                        t(valor) + when {
                            selecao?.index != indice -> ""
                            selecao?.ascending == true -> " \u2191"
                            else -> " \u2193"
                        }
                    },
                indiceSelecionado = (selecao?.index ?: -1) + 1,
                onEscolher = { indice ->
                    if (indice == 0) {
                        selecao = null
                        filtro.state = null
                    } else {
                        // Tocar de novo na mesma opcao inverte a
                        // direcao, como antes.
                        val real = indice - 1
                        val atual = selecao
                        val nova = if (atual?.index == real) {
                            AnimeFilter.Sort.Selection(real, !atual.ascending)
                        } else {
                            AnimeFilter.Sort.Selection(real, true)
                        }
                        selecao = nova
                        filtro.state = nova
                    }
                    aberto = false
                },
            )
        }
        is AnimeFilter.Group<*> -> {
            var expandido by remember(filtro) { mutableStateOf(true) }
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { expandido = !expandido }
                    .padding(vertical = 12.dp),
            ) {
                Text(
                    text = t(filtro.name),
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                )
                Icon(
                    imageVector = if (expandido) {
                        MaterialSymbols.Rounded.KeyboardArrowUp
                    } else {
                        MaterialSymbols.Rounded.KeyboardArrowDown
                    },
                    contentDescription = if (expandido) {
                        "Recolher " + t(filtro.name)
                    } else {
                        "Expandir " + t(filtro.name)
                    },
                )
            }
            if (expandido) {
                @Suppress("UNCHECKED_CAST")
                (filtro.state as? List<AnimeFilter<*>>)?.forEach { filho ->
                    LinhaFiltro(filho, traducoes)
                }
            }
        }
        else -> {
            Text(
                text = t(filtro.name),
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(vertical = 4.dp),
            )
        }
    }
}

// INKVERSE pacote 201: liga o filtro de genero da fonte
// com o nome tocado nos detalhes, igual ao searchGenre do
// manga (grupo com TriState/CheckBox do genero, ou Select
// com o genero entre os valores). Devolve se achou.
private fun aplicarGeneroNosFiltrosAnime(
    filtros: AnimeFilterList,
    genero: String,
): Boolean {
    for (filtro in filtros) {
        when (filtro) {
            is AnimeFilter.Group<*> -> {
                val filhos = filtro.state.filterIsInstance<AnimeFilter<*>>()
                for (filho in filhos) {
                    if (filho.name.equals(genero, ignoreCase = true)) {
                        when (filho) {
                            is AnimeFilter.TriState ->
                                filho.state = AnimeFilter.TriState.STATE_INCLUDE
                            is AnimeFilter.CheckBox -> filho.state = true
                            else -> {}
                        }
                        return true
                    }
                }
            }
            is AnimeFilter.Select<*> -> {
                val indice = filtro.values.filterIsInstance<String>()
                    .indexOfFirst { it.equals(genero, ignoreCase = true) }
                if (indice != -1) {
                    filtro.state = indice
                    return true
                }
            }
            else -> {}
        }
    }
    return false
}
