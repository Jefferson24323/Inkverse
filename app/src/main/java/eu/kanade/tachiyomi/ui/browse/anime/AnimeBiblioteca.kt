package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.res.Configuration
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
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.fragment.app.FragmentActivity
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation3.runtime.result.ResultEffect
import coil3.compose.AsyncImage
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.more.onboarding.GETTING_STARTED_URL
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.ui.library.LibraryTab
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.AuthenticatorUtil.authenticate
import eu.kanade.tachiyomi.util.system.AuthenticatorUtil.isAuthenticationSupported
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.Help
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.rounded.Security
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.FastScrollLazyColumn
import tachiyomi.presentation.core.components.FastScrollLazyVerticalGrid
import tachiyomi.presentation.core.components.material.PullRefresh
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.EmptyScreen
import tachiyomi.presentation.core.screens.EmptyScreenAction
import java.io.File
import java.text.Normalizer
import kotlin.random.Random

// INKVERSE auditoria 20: Biblioteca de animes com as mesmas
// configuracoes da Biblioteca de mangas, no padrao AniZen:
// busca, folha Filtrar/Ordenar/Visualizar/Grupo e menu com item
// aleatorio. Pacote 25: abas de categoria (Todas + categorias
// com contagem), grupo Categorias, segurar na capa pra atribuir
// e Editar categorias no menu. Selo de baixado na capa quando
// ha episodio concluido daquele anime. So opcoes com acao real.

private const val PREFS_BIBLIOTECA = "inkverse_anime"

@Composable
fun BibliotecaComAnimes() {
    var midia by lembrarMidiaDivisao("biblioteca")

    // INKVERSE pacote 97: atalho Biblioteca de
    // animes abre ja na divisao Animes.
    ResultEffect<MostrarAnimesBibliotecaEvent> {
        midia = 1
    }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        DivisaoMangasAnimes(midia = midia, onMudar = { midia = it })
        Box(modifier = Modifier.weight(1f)) {
            if (midia == 0) {
                LibraryTab()
            } else {
                BibliotecaAnimesContent()
            }
        }
    }
}

// INKVERSE pacote 202 (paridade manga x anime): filtros
// tri-estado iguais aos da Biblioteca de mangas:
// 0 desligado, 1 so esses, 2 esconder esses.
private data class ConfigBibliotecaAnimes(
    val naoVisto: Int = 0,
    val iniciados: Int = 0,
    val continuar: Int = 0,
    val concluidos: Int = 0,
    val emAndamento: Int = 0,
    val soBaixados: Int = 0,
    val comTracker: Int = 0,
    val audio: Int = 0,
    val fonteId: Long = -1L,
    val ordem: Int = 0,
    val crescente: Boolean = true,
    val ordenacaoPorCategoria: Boolean = false,
    val categoriaPadraoId: Long = -1L,
    val modo: Int = 0,
    val colunasRetrato: Int = 0,
    val colunasPaisagem: Int = 0,
    val seloNaoVistos: Boolean = true,
    val seloBaixados: Boolean = true,
    val seloIdioma: Boolean = false,
    val botaoContinuar: Boolean = false,
    val grupo: Int = 0,
)

private fun lerTri(
    prefs: android.content.SharedPreferences,
    chave: String,
): Int {
    if (prefs.contains(chave + "_tri")) {
        return prefs.getInt(chave + "_tri", 0).coerceIn(0, 2)
    }
    // Escolha antiga (liga/desliga) vira "so esses".
    return if (prefs.getBoolean(chave, false)) 1 else 0
}

private fun passaTri(estado: Int, predicado: Boolean): Boolean {
    return when (estado) {
        1 -> predicado
        2 -> !predicado
        else -> true
    }
}

private fun normalizarBusca(texto: String): String {
    return Normalizer.normalize(texto, Normalizer.Form.NFD)
        .replace(Regex("\\p{Mn}+"), "")
        .lowercase()
}

private fun lerConfig(context: Context): ConfigBibliotecaAnimes {
    val prefs = context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
    val colunasAntigas = prefs.getInt("bib_colunas", 0)
    return ConfigBibliotecaAnimes(
        naoVisto = lerTri(prefs, "bib_nao_visto"),
        iniciados = lerTri(prefs, "bib_iniciados"),
        continuar = lerTri(prefs, "bib_continuar"),
        concluidos = lerTri(prefs, "bib_concluidos"),
        emAndamento = lerTri(prefs, "bib_em_andamento"),
        soBaixados = lerTri(prefs, "bib_so_baixados"),
        comTracker = lerTri(prefs, "bib_com_tracker"),
        audio = prefs.getInt("bib_audio", 0).coerceIn(0, 2),
        fonteId = prefs.getLong("bib_fonte", -1L),
        ordem = prefs.getInt("bib_ordem", 0),
        crescente = prefs.getBoolean("bib_crescente", true),
        ordenacaoPorCategoria = prefs.getBoolean(
            "bib_ordem_por_categoria",
            false,
        ),
        categoriaPadraoId = AnimeBanco.categoriaPadrao(context),
        modo = prefs.getInt("bib_modo", 0),
        colunasRetrato = prefs.getInt(
            "bib_colunas_retrato",
            colunasAntigas,
        ),
        colunasPaisagem = prefs.getInt(
            "bib_colunas_paisagem",
            colunasAntigas,
        ),
        seloNaoVistos = prefs.getBoolean("bib_selo", true),
        seloBaixados = prefs.getBoolean("bib_selo_baixados", true),
        seloIdioma = prefs.getBoolean("bib_selo_idioma", false),
        botaoContinuar = prefs.getBoolean(
            "bib_botao_continuar",
            false,
        ),
        grupo = prefs.getInt("bib_grupo", 0),
    )
}

private fun salvarConfig(context: Context, config: ConfigBibliotecaAnimes) {
    context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
        .edit()
        .putInt("bib_nao_visto_tri", config.naoVisto)
        .putInt("bib_iniciados_tri", config.iniciados)
        .putInt("bib_continuar_tri", config.continuar)
        .putInt("bib_concluidos_tri", config.concluidos)
        .putInt("bib_em_andamento_tri", config.emAndamento)
        .putInt("bib_so_baixados_tri", config.soBaixados)
        .putInt("bib_com_tracker_tri", config.comTracker)
        .putInt("bib_audio", config.audio)
        .putLong("bib_fonte", config.fonteId)
        .putInt("bib_ordem", config.ordem)
        .putBoolean("bib_crescente", config.crescente)
        .putBoolean(
            "bib_ordem_por_categoria",
            config.ordenacaoPorCategoria,
        )
        .putInt("bib_modo", config.modo)
        .putInt("bib_colunas_retrato", config.colunasRetrato)
        .putInt("bib_colunas_paisagem", config.colunasPaisagem)
        .putBoolean("bib_selo", config.seloNaoVistos)
        .putBoolean("bib_selo_baixados", config.seloBaixados)
        .putBoolean("bib_selo_idioma", config.seloIdioma)
        .putBoolean("bib_botao_continuar", config.botaoContinuar)
        .putInt("bib_grupo", config.grupo)
        .apply()
}

private fun rotuloEstado(status: Long): String = when (status) {
    1L -> "Em andamento"
    2L, 4L -> "Concluído"
    5L -> "Cancelado"
    6L -> "Em hiato"
    7L -> "Em breve"
    else -> "Desconhecido"
}

// INKVERSE pacote 310: busca da Biblioteca de
// animes segurada pelo ViewModel da entrada
// (padrao do 266): abrir um anime e voltar
// mantem o texto escrito e o campo aberto.
private class BibliotecaAnimesBuscaViewModel : ViewModel() {
    val buscaAberta = mutableStateOf(false)
    val busca = mutableStateOf("")
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun BibliotecaAnimesContent() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }
    var carregou by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 53): erro de leitura nao vira
    // biblioteca vazia; fica guardado pra tela mostrar o
    // motivo com "Tentar de novo".
    var erroCarregar by remember { mutableStateOf<String?>(null) }
    var recarregar by remember { mutableIntStateOf(0) }
    // INKVERSE pacote 271: carimbo da ultima leitura
    // boa da biblioteca. Voltar pra tela com o mesmo
    // carimbo nao rele as ~94 mil linhas.
    var carimboCarregado by remember {
        mutableStateOf<String?>(null)
    }
    var config by remember { mutableStateOf(lerConfig(context)) }
    val buscaVm: BibliotecaAnimesBuscaViewModel = viewModel()
    var buscaAberta by buscaVm.buscaAberta
    var busca by buscaVm.busca
    var mostrarFolha by remember { mutableStateOf(false) }
    var menuAberto by remember { mutableStateOf(false) }
    var sementeAleatoria by remember { mutableLongStateOf(System.nanoTime()) }
    var nomesFontes by remember { mutableStateOf<Map<Long, String>>(emptyMap()) }
    var idiomasFontes by remember {
        mutableStateOf<Map<Long, String>>(emptyMap())
    }
    var mostrarAtualizacoes by remember { mutableStateOf(false) }
    var mostrarDialogoAtualizar by remember { mutableStateOf(false) }
    val estadoAtualizacao by AnimeAtualizador.estado.collectAsState()
    val downloads by AnimeDownloads.itens.collectAsState()
    // INKVERSE pacote 193 (paridade mangá x anime): o
    // interruptor global "Somente disponiveis offline"
    // (Mais, o mesmo do mangá) vale tambem na Biblioteca
    // de Animes, ao vivo, sem opcao duplicada. O filtro
    // "So baixados" da folha continua valendo por cima.
    val somenteOfflinePref = remember {
        context.applicationContext.appGraph
            .basePreferences.downloadedOnly
    }
    val somenteOffline by somenteOfflinePref.changes()
        .collectAsState(initial = somenteOfflinePref.get())
    // Um conjunto por emissao do motor: capa e filtro "So
    // baixados" so consultam o par fonte+url, sem varrer a
    // lista de downloads a cada anime (nada de N+1 com a
    // biblioteca grande). So conta download concluido com o
    // arquivo ainda no aparelho, igual ao assistir offline.
    val animesBaixados = remember(downloads) {
        downloads.filter { item ->
            val arquivo = item.arquivo
            item.estado == EstadoDownloadAnime.CONCLUIDO &&
                arquivo != null &&
                File(arquivo).let { it.exists() && it.length() > 0 }
        }.map { it.fonteId to it.animeUrl }.toSet()
    }
    LaunchedEffect(Unit) {
        runCatching { AnimeDownloads.inicializar(context) }
    }
    val escopo = rememberCoroutineScope()
    var categorias by remember {
        mutableStateOf<List<CategoriaAnime>>(emptyList())
    }
    var atribuicoes by remember {
        mutableStateOf<Map<Long, Set<Long>>>(emptyMap())
    }
    var categoriaSelecionada by remember {
        mutableStateOf<Long?>(
            context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
                .getLong("bib_categoria", -1L)
                .takeIf { it >= 0 },
        )
    }
    var mostrarEditarCategorias by remember { mutableStateOf(false) }
    // INKVERSE pacote 95: categorias protegidas com
    // digital/PIN (item 23 do PDF de sugestoes),
    // reaproveitando o AuthenticatorUtil do Mihon.
    // Desbloqueada vale so nesta sessao da tela:
    // sair do app tranca de novo.
    var categoriasBloqueadas by remember {
        mutableStateOf(categoriasBloqueadas(context))
    }
    var categoriasDesbloqueadas by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var atribuicoesCarregadas by remember {
        mutableStateOf(false)
    }
    val textoSemBiometria =
        stringResource(MR.strings.ink_sem_biometria_pin)
    val textoConfirmar =
        stringResource(MR.strings.ink_confirmar_biometria)
    val textoProteger =
        stringResource(MR.strings.ink_proteger_categoria)
    val textoDesproteger =
        stringResource(MR.strings.ink_desproteger_categoria)
    val textoDesbloquear =
        stringResource(MR.strings.ink_desbloquear_categoria)
    val textoProtegida =
        stringResource(MR.strings.ink_categoria_agora_protegida)
    val textoProtecaoRemovida =
        stringResource(MR.strings.ink_protecao_removida)
    // INKVERSE pacote 194 (paridade manga x anime):
    // selecao em lote igual a Biblioteca de mangas:
    // segurar entra na selecao, tocar alterna, segurar
    // de novo marca o intervalo ate o ultimo tocado.
    var selecionados by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var ultimoSelecionadoId by remember {
        mutableStateOf<Long?>(null)
    }
    var mostrarCategoriasLote by remember {
        mutableStateOf(false)
    }
    var mostrarPastasLote by remember {
        mutableStateOf(false)
    }
    var confirmarRemoverLote by remember {
        mutableStateOf(false)
    }
    var confirmarApagarDownloadsLote by remember {
        mutableStateOf(false)
    }
    var mostrarMigrarLote by remember {
        mutableStateOf(false)
    }
    var processandoLote by remember {
        mutableStateOf(false)
    }
    // INKVERSE pacote 71: pastas, no mesmo padrao das
    // categorias. Segurar na capa/linha pergunta antes
    // se e Categorias ou Pastas.
    var pastas by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var atribuicoesPastas by remember {
        mutableStateOf<Map<Long, Set<Long>>>(emptyMap())
    }
    var pastaSelecionada by remember {
        mutableStateOf<Long?>(
            context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
                .getLong("bib_pasta", -1L)
                .takeIf { it >= 0 },
        )
    }
    var mostrarEditarPastas by remember { mutableStateOf(false) }

    fun selecionarCategoria(categoriaId: Long?) {
        categoriaSelecionada = categoriaId
        val prefs = context.getSharedPreferences(
            PREFS_BIBLIOTECA,
            Context.MODE_PRIVATE,
        )
        prefs.edit()
            .putLong("bib_categoria", categoriaId ?: -1L)
            .apply()
        // INKVERSE pacote 202: ordenacao por categoria,
        // igual ao manga (categorizedDisplaySettings):
        // cada categoria guarda a sua ordem; sem escolha
        // guardada, vale a ordem geral.
        if (config.ordenacaoPorCategoria && categoriaId != null) {
            val ordem = prefs.getInt(
                "bib_ordem_cat_" + categoriaId,
                config.ordem,
            )
            val crescente = prefs.getBoolean(
                "bib_crescente_cat_" + categoriaId,
                config.crescente,
            )
            if (ordem != config.ordem ||
                crescente != config.crescente
            ) {
                config = config.copy(
                    ordem = ordem,
                    crescente = crescente,
                )
                salvarConfig(context, config)
            }
        }
    }

    fun selecionarPasta(pastaId: Long?) {
        pastaSelecionada = pastaId
        context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
            .edit()
            .putLong("bib_pasta", pastaId ?: -1L)
            .apply()
    }

    fun pedirAutenticacao(
        titulo: String,
        onConfirmado: () -> Unit,
    ) {
        if (!context.isAuthenticationSupported()) {
            context.toast(textoSemBiometria)
            return
        }
        escopo.launch {
            val confirmado = runCatching {
                (context as FragmentActivity).authenticate(
                    title = titulo,
                    subtitle = textoConfirmar,
                )
            }.getOrDefault(false)
            if (confirmado) onConfirmado()
        }
    }

    fun desbloquearCategoria(
        categoriaId: Long,
        onDesbloqueada: () -> Unit = {},
    ) {
        if (!context.isAuthenticationSupported()) {
            // Sem digital/PIN no aparelho nao ha como
            // confirmar; avisa e abre, pra categoria
            // nao ficar presa pra sempre.
            context.toast(textoSemBiometria)
            categoriasDesbloqueadas =
                categoriasDesbloqueadas + categoriaId
            onDesbloqueada()
            return
        }
        pedirAutenticacao(textoDesbloquear) {
            categoriasDesbloqueadas =
                categoriasDesbloqueadas + categoriaId
            onDesbloqueada()
        }
    }

    fun selecionarCategoriaComBloqueio(categoriaId: Long) {
        if (categoriaId in categoriasBloqueadas &&
            categoriaId !in categoriasDesbloqueadas
        ) {
            desbloquearCategoria(categoriaId) {
                selecionarCategoria(categoriaId)
            }
        } else {
            selecionarCategoria(categoriaId)
        }
    }

    fun alternarBloqueioCategoria(categoria: CategoriaAnime) {
        val protegida = categoria.id in categoriasBloqueadas
        if (!context.isAuthenticationSupported()) {
            context.toast(textoSemBiometria)
            if (protegida) {
                definirCategoriaBloqueada(
                    context,
                    categoria.id,
                    false,
                )
                categoriasBloqueadas =
                    categoriasBloqueadas - categoria.id
            }
            return
        }
        pedirAutenticacao(
            if (protegida) textoDesproteger else textoProteger,
        ) {
            definirCategoriaBloqueada(
                context,
                categoria.id,
                !protegida,
            )
            categoriasBloqueadas = if (protegida) {
                categoriasBloqueadas - categoria.id
            } else {
                categoriasBloqueadas + categoria.id
            }
            if (!protegida) {
                // Acabou de confirmar: continua vendo
                // nesta sessao; na proxima abertura a
                // categoria ja pede confirmacao.
                categoriasDesbloqueadas =
                    categoriasDesbloqueadas + categoria.id
            }
            context.toast(
                if (protegida) {
                    textoProtecaoRemovida
                } else {
                    textoProtegida
                },
            )
        }
    }

    fun atualizar(nova: ConfigBibliotecaAnimes) {
        config = nova
        salvarConfig(context, nova)
        AnimeBanco.definirCategoriaPadrao(
            context,
            nova.categoriaPadraoId,
        )
        val categoria = categoriaSelecionada
        if (nova.ordenacaoPorCategoria && categoria != null) {
            context.getSharedPreferences(
                PREFS_BIBLIOTECA,
                Context.MODE_PRIVATE,
            ).edit()
                .putInt("bib_ordem_cat_" + categoria, nova.ordem)
                .putBoolean(
                    "bib_crescente_cat_" + categoria,
                    nova.crescente,
                )
                .apply()
        }
    }

    // INKVERSE (auditoria 53): nenhum filtro, busca ou
    // categoria persistidos escondem a biblioteca inteira
    // sem saida; o estado vazio oferece limpar tudo.
    fun limparFiltros() {
        busca = ""
        selecionarCategoria(null)
        selecionarPasta(null)
        atualizar(
            config.copy(
                naoVisto = 0,
                iniciados = 0,
                continuar = 0,
                concluidos = 0,
                emAndamento = 0,
                soBaixados = 0,
                comTracker = 0,
                audio = 0,
                fonteId = -1L,
            ),
        )
    }

    fun abrir(anime: AnimeSalvo) {
        AnimeFontes.lembrarAnime(
            anime.fonteId,
            SAnime.create().apply {
                url = anime.url
                title = anime.titulo
                thumbnail_url = anime.capa
            },
        )
        navigator.push(AnimeDetailsRoute(anime.fonteId, anime.url))
    }

    // INKVERSE pacote 202: botao continuar na capa,
    // igual ao manga: abre o episodio em andamento ou
    // o proximo nao assistido, na posicao salva, pelo
    // mesmo caminho do Historico. Sem episodio salvo,
    // abre os detalhes.
    fun continuarDaCapa(anime: AnimeSalvo) {
        escopo.launch {
            val item = runCatching {
                AnimeBanco.episodioParaContinuar(context, anime)
            }.getOrNull()
            if (item == null) {
                abrir(anime)
            } else {
                val erro = retomarEpisodioSalvo(context, item)
                if (erro != null) context.toast(erro)
            }
        }
    }

    LaunchedEffect(recarregar) {
        // INKVERSE (auditoria 53): antes era runCatching
        // devolvendo lista vazia em qualquer falha, inclusive
        // cancelamento da leitura pesada (94 mil itens) -
        // a tela mostrava "Biblioteca 0" como se nao houvesse
        // nada salvo. Agora cancelamento propaga, erro vira
        // mensagem com tentar de novo e a lista anterior
        // fica na tela.
        // INKVERSE pacote 271: carimbo igual ao da
        // ultima leitura boa e nada mudou do que a
        // tela mostra; pula a releitura inteira
        // (biblioteca, categorias, pastas e indice
        // de busca). Erro anterior nunca pula: o
        // tentar de novo continua forcando.
        val carimbo = try {
            AnimeBanco.carimboBiblioteca(context)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
        if (carimbo != null && carimbo == carimboCarregado &&
            carregou && erroCarregar == null
        ) {
            return@LaunchedEffect
        }
        try {
            val lidos = AnimeBanco.biblioteca(context)
            animes = lidos
            erroCarregar = null
            carregou = true
            carimboCarregado = carimbo
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            erroCarregar = e.message ?: e.javaClass.simpleName
            carregou = true
        }
        try {
            categorias = AnimeBanco.categorias(context)
            // INKVERSE pacote 207: atribuicoes so quando
            // ha categoria; sem nenhuma, nao ler as
            // ligacoes da biblioteca inteira a toa.
            atribuicoes = if (categorias.isEmpty()) {
                emptyMap()
            } else {
                AnimeBanco.atribuicoesBiblioteca(context)
            }
            atribuicoesCarregadas = true
            // Categoria excluida nao deixa a aba presa numa
            // que sumiu.
            val selecionada = categoriaSelecionada
            if (selecionada != null &&
                categorias.none { it.id == selecionada }
            ) {
                selecionarCategoria(null)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // Categoria nao esconde a biblioteca: sem elas a
            // lista continua aparecendo na aba Todas.
            atribuicoesCarregadas = true
        }
        try {
            pastas = AnimeBanco.pastas(context)
            // INKVERSE pacote 207: idem pras pastas.
            atribuicoesPastas = if (pastas.isEmpty()) {
                emptyMap()
            } else {
                AnimeBanco.atribuicoesPastas(context)
            }
            // Pasta excluida nao deixa a aba presa numa
            // que sumiu.
            val selecionada = pastaSelecionada
            if (selecionada != null &&
                pastas.none { it.id == selecionada }
            ) {
                selecionarPasta(null)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // Pasta nao esconde a biblioteca: sem elas a
            // lista continua aparecendo.
        }
    }
    var retomouUmaVez by remember { mutableStateOf(false) }
    // INKVERSE pacote 95: sair do app tranca as
    // categorias protegidas de novo.
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        categoriasDesbloqueadas = emptySet()
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        // A primeira retomada e a abertura da tela: nao
        // cancela a leitura inicial pedindo outra. Voltar
        // de detalhes/fonte continua recarregando.
        if (retomouUmaVez) {
            recarregar++
        } else {
            retomouUmaVez = true
        }
    }
    LaunchedEffect(estadoAtualizacao.rodando) {
        if (!estadoAtualizacao.rodando &&
            estadoAtualizacao.mensagemFinal != null
        ) {
            recarregar++
        }
    }
    // Nome das fontes so quando agrupar/filtrar por fonte.
    LaunchedEffect(config.grupo, mostrarFolha, config.seloIdioma) {
        if ((
                config.grupo == 1 || mostrarFolha ||
                    config.seloIdioma
                ) && nomesFontes.isEmpty()
        ) {
            runCatching { AnimeFontes.carregar(context) }
            nomesFontes = AnimeFontes.fontes.associate { it.id to it.nome }
            idiomasFontes = AnimeFontes.fontes.associate {
                it.id to it.idioma
            }
        }
    }
    // INKVERSE pacote 202: indice de busca sem acento
    // (titulo, autor, artista e generos), montado fora
    // da thread da tela uma vez por leitura da
    // biblioteca; digitar nao normaliza 94 mil titulos.
    var indiceBusca by remember {
        mutableStateOf<Map<Long, String>>(emptyMap())
    }
    LaunchedEffect(animes) {
        indiceBusca = withContext(Dispatchers.Default) {
            animes.associate { anime ->
                anime.id to normalizarBusca(
                    listOfNotNull(
                        anime.titulo,
                        anime.autor,
                        anime.artista,
                        anime.generos,
                    ).joinToString(" "),
                )
            }
        }
    }

    // INKVERSE pacote 202: filtrar, buscar e ordenar
    // fora da thread da tela (94 mil animes); a lista
    // anterior fica na tela enquanto a nova calcula.
    var filtrados by remember {
        mutableStateOf<List<AnimeSalvo>>(emptyList())
    }
    var filtroPronto by remember { mutableStateOf(false) }
    LaunchedEffect(
        animes,
        config,
        busca,
        indiceBusca,
        sementeAleatoria,
        categoriaSelecionada,
        atribuicoes,
        pastaSelecionada,
        atribuicoesPastas,
        animesBaixados,
        somenteOffline,
        categoriasBloqueadas,
        categoriasDesbloqueadas,
        atribuicoesCarregadas,
    ) {
        filtrados = withContext(Dispatchers.Default) {
            var lista = animes
            // INKVERSE pacote 95: anime de categoria
            // protegida e ainda nao desbloqueada nao
            // aparece nem em Todas nem na busca. Sem as
            // atribuicoes lidas ainda, nada aparece ate
            // a leitura terminar, pra nao vazar capa.
            val bloqueadasFechadas = categoriasBloqueadas -
                categoriasDesbloqueadas
            if (bloqueadasFechadas.isNotEmpty()) {
                lista = if (!atribuicoesCarregadas) {
                    emptyList()
                } else {
                    lista.filter { anime ->
                        atribuicoes[anime.id].orEmpty()
                            .none { it in bloqueadasFechadas }
                    }
                }
            }
            val categoria = categoriaSelecionada
            if (categoria != null) {
                lista = lista.filter {
                    categoria in atribuicoes[it.id].orEmpty()
                }
            }
            val pasta = pastaSelecionada
            if (pasta != null) {
                lista = lista.filter {
                    pasta in atribuicoesPastas[it.id].orEmpty()
                }
            }
            if (busca.isNotBlank()) {
                val termo = normalizarBusca(busca.trim())
                lista = lista.filter { anime ->
                    val texto = indiceBusca[anime.id]
                        ?: normalizarBusca(anime.titulo)
                    termo.split(" ").all { parte ->
                        parte.isEmpty() || texto.contains(parte)
                    }
                }
            }
            lista = lista.filter {
                passaTri(config.naoVisto, it.naoAssistidos > 0)
            }
            lista = lista.filter {
                passaTri(
                    config.iniciados,
                    it.assistidos > 0 || it.emProgresso,
                )
            }
            lista = lista.filter {
                passaTri(config.continuar, it.emProgresso)
            }
            lista = lista.filter {
                passaTri(
                    config.concluidos,
                    it.status == 2L || it.status == 4L,
                )
            }
            lista = lista.filter {
                passaTri(config.emAndamento, it.status == 1L)
            }
            if (somenteOffline) {
                lista = lista.filter {
                    (it.fonteId to it.url) in animesBaixados
                }
            } else {
                lista = lista.filter {
                    passaTri(
                        config.soBaixados,
                        (it.fonteId to it.url) in animesBaixados,
                    )
                }
            }
            // INKVERSE pacote 103: dublado/legendado pelo
            // marcador no titulo que a fonte da. Sem
            // marcador, o anime nao entra em nenhum dos
            // dois filtros.
            if (config.audio != FiltroAudioAnime.TODOS) {
                lista = lista.filter {
                    FiltroAudioAnime.corresponde(config.audio, it.titulo)
                }
            }
            // INKVERSE pacote 281: com tracker
            // vinculado, igual ao filtro de
            // tracking do manga. So le as chaves
            // de vinculo quando o filtro esta
            // ligado; nada sai do aparelho.
            if (config.comTracker != 0) {
                val vinculados =
                    AnimeTrackers.chavesVinculadas(context)
                lista = lista.filter {
                    passaTri(
                        config.comTracker,
                        (it.fonteId to it.url) in vinculados,
                    )
                }
            }
            if (config.fonteId >= 0) lista = lista.filter { it.fonteId == config.fonteId }
            val ordenada = when (config.ordem) {
                1 -> lista.sortedBy { it.totalEpisodios }
                2 -> lista.sortedBy { it.vistoPorUltimo }
                3 -> lista.sortedBy { it.naoAssistidos }
                4 -> lista.sortedBy { it.ultimoEpisodioEm }
                5 -> lista.sortedBy { it.incluidoEm }
                6 -> lista.shuffled(Random(sementeAleatoria))
                7 -> lista.sortedBy { it.assistidos }
                else -> lista.sortedBy { it.titulo.lowercase() }
            }
            if (config.ordem != 6 && !config.crescente) {
                ordenada.reversed()
            } else {
                ordenada
            }
        }
        filtroPronto = true
    }
    // INKVERSE pacote 305: primeiros titulos da
    // lista filtrada traduzem em lote em segundo
    // plano, pelo mesmo tradutor das outras
    // telas; rolar mostra do cache, sem esperar
    // item a item.
    TraducaoAutomatica.TraduzirTitulosDaBiblioteca(
        filtrados.take(160).map { it.titulo },
    )
    // INKVERSE pacote 95: grupo de categoria protegida
    // fechada nao aparece no agrupamento (pacote 188:
    // calculado dentro do agrupamento memorizado).
    val categoriaFechada = categoriaSelecionada?.takeIf {
        it in categoriasBloqueadas &&
            it !in categoriasDesbloqueadas
    }
    val filtroAtivo = config.naoVisto != 0 ||
        config.iniciados != 0 || config.continuar != 0 ||
        config.concluidos != 0 || config.emAndamento != 0 ||
        config.soBaixados != 0 ||
        config.comTracker != 0 ||
        somenteOffline ||
        config.audio != FiltroAudioAnime.TODOS ||
        config.fonteId >= 0 || busca.isNotBlank() ||
        categoriaSelecionada != null || pastaSelecionada != null
    // INKVERSE pacote 188 (v55): resumo da Biblioteca de
    // animes igual ao do manga, contado numa passada so e
    // memorizado; anime de categoria protegida fechada
    // nao entra na contagem, pra nao vazar nem o numero.
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    // INKVERSE pacote 207: resumo contado fora da
    // thread da tela (94 mil animes); o anterior fica
    // na tela enquanto o novo calcula.
    var resumoAnimes by remember {
        mutableStateOf(
            ResumoBibliotecaAnimes(0, 0, 0, 0, 0, 0L, 0L),
        )
    }
    LaunchedEffect(
        animes,
        atribuicoes,
        categoriasBloqueadas,
        categoriasDesbloqueadas,
        atribuicoesCarregadas,
    ) {
        resumoAnimes = withContext(Dispatchers.Default) {
            val fechadas = categoriasBloqueadas -
                categoriasDesbloqueadas
            var total = 0
            var continuar = 0
            var andamento = 0
            var concluidos = 0
            var naoVistos = 0
            var episodios = 0L
            var assistidos = 0L
            if (fechadas.isEmpty() || atribuicoesCarregadas) {
                animes.forEach { anime ->
                    val protegido = fechadas.isNotEmpty() &&
                        atribuicoes[anime.id].orEmpty()
                            .any { it in fechadas }
                    if (!protegido) {
                        total++
                        if (anime.emProgresso) continuar++
                        if (anime.status == 1L) andamento++
                        if (anime.status == 2L ||
                            anime.status == 4L
                        ) {
                            concluidos++
                        }
                        if (anime.totalEpisodios > 0 &&
                            anime.naoAssistidos > 0
                        ) {
                            naoVistos++
                        }
                        episodios +=
                            anime.totalEpisodios.coerceAtLeast(0L)
                        assistidos +=
                            anime.assistidos.coerceAtLeast(0L)
                    }
                }
            }
            ResumoBibliotecaAnimes(
                total = total,
                continuar = continuar,
                andamento = andamento,
                concluidos = concluidos,
                naoVistos = naoVistos,
                episodiosAssistidos = assistidos,
                episodiosTotal = episodios,
            )
        }
    }
    // INKVERSE pacote 188 (v55): agrupamento e lista de
    // fontes da folha memorizados; antes a biblioteca
    // inteira era reagrupada a cada recomposicao.
    // INKVERSE pacote 207: agrupamento e lista de
    // fontes fora da thread da tela; o anterior fica
    // na tela enquanto o novo calcula.
    var gruposBiblioteca by remember {
        mutableStateOf<List<Pair<String?, List<AnimeSalvo>>>>(
            emptyList(),
        )
    }
    LaunchedEffect(
        filtrados,
        config.grupo,
        nomesFontes,
        categorias,
        categoriasBloqueadas,
        categoriasDesbloqueadas,
        atribuicoes,
    ) {
        gruposBiblioteca = withContext(Dispatchers.Default) {
            agrupar(
                filtrados,
                config.grupo,
                nomesFontes,
                categorias.filter {
                    it.id !in categoriasBloqueadas ||
                        it.id in categoriasDesbloqueadas
                },
                atribuicoes,
            )
        }
    }
    var fontesFolha by remember {
        mutableStateOf<List<Pair<Long, String>>>(emptyList())
    }
    LaunchedEffect(animes, nomesFontes) {
        fontesFolha = withContext(Dispatchers.Default) {
            animes.map { it.fonteId }.distinct()
                .map { id -> id to (nomesFontes[id] ?: "Fonte $id") }
                .sortedBy { it.second.lowercase() }
        }
    }

    // INKVERSE pacote 194: selecao em lote. Intervalo
    // segue a ordem visivel (filtrados); selecionar
    // tudo/inverter valem pro que esta na tela com os
    // filtros atuais, igual ao manga na categoria aberta.
    fun alternarSelecao(anime: AnimeSalvo) {
        selecionados = if (anime.id in selecionados) {
            selecionados - anime.id
        } else {
            selecionados + anime.id
        }
        ultimoSelecionadoId = anime.id
    }

    fun segurarAnime(anime: AnimeSalvo) {
        val ancora = ultimoSelecionadoId
        if (selecionados.isEmpty() || ancora == null) {
            selecionados = selecionados + anime.id
        } else {
            val idsVisiveis = filtrados.map { it.id }
            val de = idsVisiveis.indexOf(ancora)
            val ate = idsVisiveis.indexOf(anime.id)
            selecionados = if (de >= 0 && ate >= 0) {
                val intervalo = idsVisiveis.subList(
                    minOf(de, ate),
                    maxOf(de, ate) + 1,
                )
                selecionados + intervalo
            } else {
                selecionados + anime.id
            }
        }
        ultimoSelecionadoId = anime.id
    }

    fun limparSelecao() {
        selecionados = emptySet()
        ultimoSelecionadoId = null
    }

    fun marcarSelecionados(assistido: Boolean) {
        if (processandoLote || selecionados.isEmpty()) return
        val ids = selecionados.toList()
        processandoLote = true
        escopo.launch {
            try {
                AnimeBanco.marcarAnimesAssistidos(
                    context,
                    ids,
                    assistido,
                )
                limparSelecao()
                recarregar++
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                context.toast(e.message ?: e.javaClass.simpleName)
            } finally {
                processandoLote = false
            }
        }
    }

    if (mostrarAtualizacoes) {
        AtualizacoesAnimesContent(
            onVoltar = {
                mostrarAtualizacoes = false
                recarregar++
            },
        )
        return
    }
    if (mostrarDialogoAtualizar) {
        DialogoAtualizarBibliotecaAnimes(
            totalBiblioteca = animes.size,
            // INKVERSE pacote 207: contagem memorizada,
            // sem varrer os ~94 mil a cada recomposicao
            // do dialogo.
            totalAssistindo = remember(animes) {
                animes.count {
                    it.assistidos > 0 || it.emProgresso
                }
            },
            onFechar = { mostrarDialogoAtualizar = false },
            onConfirmar = { somenteAssistindo ->
                mostrarDialogoAtualizar = false
                AnimeAtualizador.iniciar(
                    context,
                    somenteAssistindo,
                )
            },
        )
    }
    Column(modifier = Modifier.fillMaxSize()) {
        BannerAtualizacaoAnimes()
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 16.dp, end = 4.dp, top = 8.dp),
        ) {
            Text(
                text = stringResource(MR.strings.ink_biblioteca),
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.width(8.dp))
            Text(
                // INKVERSE (auditoria 53): com filtro a
                // contagem mostra "X de Y", pra nunca parecer
                // que a biblioteca esvaziou.
                text = if (filtrados.size == animes.size) {
                    animes.size.toString()
                } else {
                    filtrados.size.toString() + " de " +
                        animes.size.toString()
                },
                style = MaterialTheme.typography.labelLarge,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier
                    .clip(RoundedCornerShape(50))
                    .background(MaterialTheme.colorScheme.surfaceContainerHigh)
                    .padding(horizontal = 10.dp, vertical = 4.dp),
            )
            Spacer(Modifier.weight(1f))
            IconButton(onClick = { buscaAberta = !buscaAberta }) {
                Icon(MaterialSymbols.Rounded.Search, contentDescription = stringResource(MR.strings.ink_buscar))
            }
            IconButton(onClick = { mostrarFolha = true }) {
                Icon(
                    MaterialSymbols.Rounded.FilterList,
                    contentDescription = stringResource(MR.strings.ink_filtrar_ordenar_e_visualizar),
                    tint = if (filtroAtivo) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }
            Box {
                IconButton(onClick = { menuAberto = true }) {
                    Icon(
                        MaterialSymbols.Rounded.MoreVert,
                        contentDescription = stringResource(MR.strings.ink_mais_opcoes),
                    )
                }
                DropdownMenu(
                    expanded = menuAberto,
                    onDismissRequest = { menuAberto = false },
                ) {
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_atualizar_biblioteca)) },
                        onClick = {
                            menuAberto = false
                            mostrarDialogoAtualizar = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_ver_atualizacoes)) },
                        onClick = {
                            menuAberto = false
                            mostrarAtualizacoes = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_abrir_um_item_aleatorio)) },
                        onClick = {
                            menuAberto = false
                            filtrados.randomOrNull()?.let { abrir(it) }
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_embaralhar_ordem)) },
                        onClick = {
                            menuAberto = false
                            sementeAleatoria = System.nanoTime()
                            atualizar(config.copy(ordem = 6))
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_editar_categorias)) },
                        onClick = {
                            menuAberto = false
                            mostrarEditarCategorias = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_editar_pastas)) },
                        onClick = {
                            menuAberto = false
                            mostrarEditarPastas = true
                        },
                    )
                }
            }
        }
        if (selecionados.isNotEmpty()) {
            // INKVERSE pacote 194: barra da selecao em
            // lote, com as mesmas acoes da Biblioteca de
            // mangas. Remover e apagar downloads pedem
            // confirmacao antes.
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 8.dp, vertical = 4.dp),
            ) {
                IconButton(
                    onClick = { limparSelecao() },
                    enabled = !processandoLote,
                ) {
                    Icon(
                        MaterialSymbols.Rounded.Close,
                        contentDescription = stringResource(
                            MR.strings.ink_limpar_selecao,
                        ),
                    )
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_selecionados_contagem,
                        selecionados.size,
                    ),
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                )
                TextButton(
                    onClick = {
                        selecionados =
                            filtrados.map { it.id }.toSet()
                    },
                    enabled = !processandoLote,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_selecionar_todos,
                        ),
                    )
                }
                TextButton(
                    onClick = {
                        val visiveis =
                            filtrados.map { it.id }.toSet()
                        selecionados =
                            visiveis - selecionados
                    },
                    enabled = !processandoLote,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_inverter_selecao,
                        ),
                    )
                }
                TextButton(
                    onClick = { mostrarCategoriasLote = true },
                    enabled = !processandoLote,
                ) {
                    Text(stringResource(MR.strings.ink_categorias))
                }
                TextButton(
                    onClick = { mostrarPastasLote = true },
                    enabled = !processandoLote,
                ) {
                    Text(stringResource(MR.strings.ink_pastas))
                }
                TextButton(
                    onClick = { marcarSelecionados(true) },
                    enabled = !processandoLote,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_marcar_como_assistido,
                        ),
                    )
                }
                TextButton(
                    onClick = { marcarSelecionados(false) },
                    enabled = !processandoLote,
                ) {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_marcar_como_nao_assistido,
                        ),
                    )
                }
                TextButton(
                    onClick = {
                        confirmarApagarDownloadsLote = true
                    },
                    enabled = !processandoLote,
                ) {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_apagar_downloads_selecionados,
                        ),
                    )
                }
                TextButton(
                    onClick = { mostrarMigrarLote = true },
                    enabled = !processandoLote,
                ) {
                    Text(stringResource(MR.strings.ink_migrar))
                }
                TextButton(
                    onClick = { confirmarRemoverLote = true },
                    enabled = !processandoLote,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_remover_da_biblioteca,
                        ),
                    )
                }
            }
        }
        if (buscaAberta) {
            OutlinedTextField(
                value = busca,
                onValueChange = { busca = it },
                placeholder = { Text(stringResource(MR.strings.ink_pesquisar_na_biblioteca)) },
                singleLine = true,
                trailingIcon = {
                    if (busca.isNotEmpty()) {
                        IconButton(onClick = { busca = "" }) {
                            Icon(
                                MaterialSymbols.Rounded.Close,
                                contentDescription = stringResource(MR.strings.ink_limpar),
                            )
                        }
                    }
                },
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        if (categorias.isNotEmpty()) {
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 4.dp),
            ) {
                if (principal) {
                    PilulaNeonBiblioteca(
                        rotulo = "Todas (${animes.size})",
                        selecionada = categoriaSelecionada == null,
                        onClick = { selecionarCategoria(null) },
                    )
                } else {
                    FilterChip(
                        selected = categoriaSelecionada == null,
                        onClick = { selecionarCategoria(null) },
                        label = { Text("Todas (${animes.size})") },
                    )
                }
                categorias.forEach { categoria ->
                    val protegida =
                        categoria.id in categoriasBloqueadas
                    val fechada = protegida &&
                        categoria.id !in categoriasDesbloqueadas
                    if (principal) {
                        PilulaNeonBiblioteca(
                            rotulo = if (fechada) {
                                TraducaoAutomatica
                                    .textoTraduzido(categoria.nome)
                            } else {
                                TraducaoAutomatica
                                    .textoTraduzido(categoria.nome) +
                                    " (${categoria.total})"
                            },
                            selecionada =
                            categoriaSelecionada == categoria.id,
                            protegida = protegida,
                            onClick = {
                                selecionarCategoriaComBloqueio(
                                    categoria.id,
                                )
                            },
                        )
                    } else {
                        FilterChip(
                            selected =
                            categoriaSelecionada == categoria.id,
                            onClick = {
                                selecionarCategoriaComBloqueio(
                                    categoria.id,
                                )
                            },
                            leadingIcon = if (protegida) {
                                {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .Rounded.Security,
                                        contentDescription =
                                        stringResource(
                                            MR.strings
                                                .ink_categoria_protegida,
                                        ),
                                        modifier =
                                        Modifier.size(18.dp),
                                    )
                                }
                            } else {
                                null
                            },
                            label = {
                                Text(
                                    if (fechada) {
                                        TraducaoAutomatica
                                            .textoTraduzido(
                                                categoria.nome,
                                            )
                                    } else {
                                        TraducaoAutomatica
                                            .textoTraduzido(
                                                categoria.nome,
                                            ) +
                                            " (${categoria.total})"
                                    },
                                )
                            },
                        )
                    }
                }
            }
        }
        if (pastas.isNotEmpty()) {
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 4.dp),
            ) {
                if (principal) {
                    PilulaNeonBiblioteca(
                        rotulo = stringResource(
                            MR.strings.ink_todas_as_pastas,
                        ),
                        selecionada = pastaSelecionada == null,
                        onClick = { selecionarPasta(null) },
                    )
                } else {
                    FilterChip(
                        selected = pastaSelecionada == null,
                        onClick = { selecionarPasta(null) },
                        label = {
                            Text(
                                stringResource(
                                    MR.strings.ink_todas_as_pastas,
                                ),
                            )
                        },
                    )
                }
                pastas.forEach { pasta ->
                    if (principal) {
                        PilulaNeonBiblioteca(
                            rotulo = "${pasta.nome} (${pasta.total})",
                            selecionada =
                            pastaSelecionada == pasta.id,
                            onClick = { selecionarPasta(pasta.id) },
                        )
                    } else {
                        FilterChip(
                            selected = pastaSelecionada == pasta.id,
                            onClick = { selecionarPasta(pasta.id) },
                            label = {
                                Text("${pasta.nome} (${pasta.total})")
                            },
                        )
                    }
                }
            }
        }
        if (principal && carregou && animes.isNotEmpty() &&
            categoriaFechada == null
        ) {
            // INKVERSE pacote 188 (v55): cartoes de resumo
            // neon iguais aos do manga; tocar filtra de
            // verdade usando os filtros que ja existiam.
            val cartoesResumo = listOf(
                Triple(
                    stringResource(MR.strings.ink_animes),
                    resumoAnimes.total.toString(),
                    config.continuar == 0 &&
                        config.emAndamento == 0 &&
                        config.concluidos == 0 &&
                        config.naoVisto == 0,
                ),
                Triple(
                    stringResource(
                        MR.strings.ink_continuar_assistindo,
                    ),
                    resumoAnimes.continuar.toString(),
                    config.continuar == 1,
                ),
                Triple(
                    stringResource(MR.strings.ink_em_andamento),
                    resumoAnimes.andamento.toString(),
                    config.emAndamento == 1,
                ),
                Triple(
                    stringResource(MR.strings.ink_concluido),
                    resumoAnimes.concluidos.toString(),
                    config.concluidos == 1,
                ),
                Triple(
                    stringResource(MR.strings.ink_nao_visto),
                    resumoAnimes.naoVistos.toString(),
                    config.naoVisto == 1,
                ),
                Triple(
                    stringResource(MR.strings.ink_episodios),
                    resumoAnimes.episodiosAssistidos
                        .toString() + "/" +
                        resumoAnimes.episodiosTotal.toString(),
                    false,
                ),
            )
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                cartoesResumo.forEachIndexed { indice, cartao ->
                    val (rotulo, valor, ativo) = cartao
                    Surface(
                        modifier = if (indice <= 4) {
                            Modifier.clickable {
                                atualizar(
                                    when (indice) {
                                        0 -> config.copy(
                                            continuar = 0,
                                            emAndamento = 0,
                                            concluidos = 0,
                                            naoVisto = 0,
                                        )
                                        1 -> config.copy(
                                            continuar = if (
                                                config.continuar == 1
                                            ) {
                                                0
                                            } else {
                                                1
                                            },
                                        )
                                        2 -> config.copy(
                                            emAndamento = if (
                                                config.emAndamento == 1
                                            ) {
                                                0
                                            } else {
                                                1
                                            },
                                        )
                                        3 -> config.copy(
                                            concluidos = if (
                                                config.concluidos == 1
                                            ) {
                                                0
                                            } else {
                                                1
                                            },
                                        )
                                        else -> config.copy(
                                            naoVisto = if (
                                                config.naoVisto == 1
                                            ) {
                                                0
                                            } else {
                                                1
                                            },
                                        )
                                    },
                                )
                            }
                        } else {
                            Modifier
                        },
                        shape = RoundedCornerShape(16.dp),
                        color = MaterialTheme.colorScheme
                            .surfaceContainerLow,
                        border = BorderStroke(
                            width = if (ativo) 2.dp else 1.dp,
                            brush = Brush.horizontalGradient(
                                listOf(
                                    Color(0xFF7C3AED),
                                    Color(0xFF06B6D4),
                                ),
                            ),
                        ),
                    ) {
                        Column(
                            modifier = Modifier.padding(
                                horizontal = 14.dp,
                                vertical = 10.dp,
                            ),
                        ) {
                            Text(
                                text = valor,
                                style = MaterialTheme.typography
                                    .titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
                            Text(
                                text = rotulo,
                                style = MaterialTheme.typography
                                    .labelSmall,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                }
            }
        }
        if (!carregou && erroCarregar == null) {
            // INKVERSE (auditoria 53): carregando nao e
            // biblioteca vazia; com 94 mil itens a leitura
            // leva um tempo e a tela diz isso.
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    CircularProgressIndicator()
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_carregando_sua_biblioteca),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        } else if (erroCarregar != null && animes.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        text = "Não consegui ler sua biblioteca.\n\n" +
                            "Seus animes salvos não foram apagados. " +
                            "Toque em tentar de novo.\n\n" +
                            "Detalhe: " + (erroCarregar ?: ""),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(onClick = { recarregar++ }) {
                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                    }
                }
            }
        } else if (categoriaFechada != null) {
            // INKVERSE pacote 95: categoria protegida
            // selecionada (ex.: ficou guardada da
            // ultima vez) pede confirmacao antes de
            // mostrar qualquer capa.
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Security,
                        contentDescription = null,
                        modifier = Modifier.size(48.dp),
                        tint = MaterialTheme.colorScheme.primary,
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_categoria_protegida,
                        ),
                        style = MaterialTheme.typography.titleMedium,
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = stringResource(
                            MR.strings
                                .ink_categoria_protegida_descricao,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                        textAlign = TextAlign.Center,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(
                        onClick = {
                            desbloquearCategoria(categoriaFechada)
                        },
                    ) {
                        Text(
                            stringResource(MR.strings.ink_desbloquear),
                        )
                    }
                }
            }
        } else if (filtrados.isEmpty() && !filtroPronto) {
            Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center,
            ) {
                CircularProgressIndicator()
            }
        } else if (animes.isEmpty()) {
            // INKVERSE pacote 365: biblioteca de animes
            // vazia mostra a mesma informacao do manga:
            // carinha, texto de biblioteca vazia e Guia
            // de introducao abrindo o mesmo lugar.
            val handler = LocalUriHandler.current
            EmptyScreen(
                stringRes = MR.strings.information_empty_library,
                actions = listOf(
                    EmptyScreenAction(
                        stringRes = MR.strings.getting_started_guide,
                        icon = MaterialSymbols.AutoMirroredRounded.Help,
                        onClick = { handler.openUri(GETTING_STARTED_URL) },
                    ),
                ),
            )
        } else if (filtrados.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        text = if (config.soBaixados == 1 || somenteOffline) {
                            stringResource(MR.strings.ink_nenhum_anime_com_episodio_baixado)
                        } else {
                            stringResource(MR.strings.ink_nenhum_anime_com_esses_filtros)
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(onClick = { limparFiltros() }) {
                        Text(stringResource(MR.strings.ink_limpar_filtros_e_busca))
                    }
                }
            }
        } else if (config.modo == 2) {
            // INKVERSE pacote 191: puxar pra baixo atualiza
            // a biblioteca de animes, igual ao manga.
            PullRefresh(
                refreshing = estadoAtualizacao.rodando,
                enabled = !estadoAtualizacao.rodando,
                onRefresh = {
                    AnimeAtualizador.iniciar(context, false)
                },
            ) {
                FastScrollLazyColumn(
                    contentPadding = PaddingValues(12.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                    modifier = Modifier.fillMaxSize(),
                ) {
                    gruposBiblioteca.forEach { (rotulo, itens) ->
                        if (rotulo != null) {
                            item(key = "grupo-$rotulo") { TituloGrupo(rotulo) }
                        }
                        items(itens, key = { it.id }) { anime ->
                            LinhaAnimeBiblioteca(
                                anime = anime,
                                seloNaoVistos = config.seloNaoVistos,
                                seloBaixados = config.seloBaixados,
                                idioma = if (config.seloIdioma) {
                                    idiomasFontes[anime.fonteId]
                                } else {
                                    null
                                },
                                botaoContinuar =
                                config.botaoContinuar &&
                                    selecionados.isEmpty(),
                                onContinuar = {
                                    continuarDaCapa(anime)
                                },
                                temBaixado = (anime.fonteId to anime.url) in
                                    animesBaixados,
                                selecionado = anime.id in selecionados,
                                onClick = {
                                    if (selecionados.isEmpty()) {
                                        abrir(anime)
                                    } else {
                                        alternarSelecao(anime)
                                    }
                                },
                                onLongClick = { segurarAnime(anime) },
                            )
                        }
                    }
                }
            }
        } else {
            PullRefresh(
                refreshing = estadoAtualizacao.rodando,
                enabled = !estadoAtualizacao.rodando,
                onRefresh = {
                    AnimeAtualizador.iniciar(context, false)
                },
            ) {
                val paisagem = LocalConfiguration.current
                    .orientation ==
                    Configuration.ORIENTATION_LANDSCAPE
                val colunasGrade = if (paisagem) {
                    config.colunasPaisagem
                } else {
                    config.colunasRetrato
                }
                FastScrollLazyVerticalGrid(
                    columns = if (colunasGrade > 0) {
                        GridCells.Fixed(colunasGrade)
                    } else {
                        GridCells.Adaptive(minSize = 110.dp)
                    },
                    contentPadding = PaddingValues(12.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                    modifier = Modifier.fillMaxSize(),
                ) {
                    gruposBiblioteca.forEach { (rotulo, itens) ->
                        if (rotulo != null) {
                            item(key = "grupo-$rotulo", span = { GridItemSpan(maxLineSpan) }) {
                                TituloGrupo(rotulo)
                            }
                        }
                        items(itens, key = { it.id }) { anime ->
                            CapaAnimeBiblioteca(
                                anime = anime,
                                config = config,
                                idioma = if (config.seloIdioma) {
                                    idiomasFontes[anime.fonteId]
                                } else {
                                    null
                                },
                                onContinuar = if (
                                    config.botaoContinuar &&
                                    selecionados.isEmpty()
                                ) {
                                    { continuarDaCapa(anime) }
                                } else {
                                    null
                                },
                                temBaixado = (anime.fonteId to anime.url) in
                                    animesBaixados,
                                selecionado = anime.id in selecionados,
                                onClick = {
                                    if (selecionados.isEmpty()) {
                                        abrir(anime)
                                    } else {
                                        alternarSelecao(anime)
                                    }
                                },
                                onLongClick = { segurarAnime(anime) },
                            )
                        }
                    }
                }
            }
        }
    }

    if (mostrarFolha) {
        ModalBottomSheet(onDismissRequest = { mostrarFolha = false }) {
            FolhaConfigBiblioteca(
                config = config,
                fontes = fontesFolha,
                categorias = categorias.filter {
                    it.id !in categoriasBloqueadas ||
                        it.id in categoriasDesbloqueadas
                },
                onMudar = { atualizar(it) },
            )
        }
    }

    if (mostrarEditarCategorias) {
        EditarCategoriasAnime(
            bloqueadas = categoriasBloqueadas,
            onAlternarBloqueio = { categoria ->
                alternarBloqueioCategoria(categoria)
            },
            onMudou = { recarregar++ },
            onFechar = { mostrarEditarCategorias = false },
        )
    }

    if (mostrarCategoriasLote) {
        // Soma as categorias escolhidas a todos os
        // selecionados, sem tirar as que cada um ja tem.
        DialogoCategoriasAnime(
            iniciais = emptySet(),
            onSalvar = { escolhidas ->
                val ids = selecionados.toList()
                mostrarCategoriasLote = false
                escopo.launch {
                    runCatching {
                        AnimeBanco.atribuirCategorias(
                            context,
                            ids,
                            escolhidas,
                        )
                        limparSelecao()
                        recarregar++
                    }
                }
            },
            onFechar = { mostrarCategoriasLote = false },
        )
    }

    if (mostrarEditarPastas) {
        EditarPastasAnime(
            onMudou = { recarregar++ },
            onFechar = { mostrarEditarPastas = false },
        )
    }

    if (mostrarPastasLote) {
        DialogoPastasAnime(
            iniciais = emptySet(),
            onSalvar = { escolhidas ->
                val ids = selecionados.toList()
                mostrarPastasLote = false
                escopo.launch {
                    runCatching {
                        AnimeBanco.atribuirPastas(
                            context,
                            ids,
                            escolhidas,
                        )
                        limparSelecao()
                        recarregar++
                    }
                }
            },
            onFechar = { mostrarPastasLote = false },
        )
    }

    if (confirmarRemoverLote) {
        AlertDialog(
            onDismissRequest = { confirmarRemoverLote = false },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_remover_da_biblioteca,
                    ),
                )
            },
            text = {
                Text(
                    stringResource(
                        MR.strings
                            .ink_remover_da_biblioteca_confirmar,
                        selecionados.size.toString(),
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        val ids = selecionados.toList()
                        confirmarRemoverLote = false
                        processandoLote = true
                        escopo.launch {
                            try {
                                AnimeBanco
                                    .removerAnimesDaBiblioteca(
                                        context,
                                        ids,
                                    )
                                limparSelecao()
                                recarregar++
                            } catch (e: CancellationException) {
                                throw e
                            } catch (e: Exception) {
                                context.toast(
                                    e.message
                                        ?: e.javaClass.simpleName,
                                )
                            } finally {
                                processandoLote = false
                            }
                        }
                    },
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_remover_da_biblioteca,
                        ),
                    )
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { confirmarRemoverLote = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    if (confirmarApagarDownloadsLote) {
        AlertDialog(
            onDismissRequest = {
                confirmarApagarDownloadsLote = false
            },
            title = {
                Text(
                    stringResource(
                        MR.strings
                            .ink_apagar_downloads_selecionados,
                    ),
                )
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.ink_apagar_downloads_confirmar,
                        selecionados.size.toString(),
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        val ids = downloads
                            .filter { it.animeId in selecionados }
                            .map { it.id }
                        confirmarApagarDownloadsLote = false
                        AnimeDownloads.apagarDownloads(
                            context,
                            ids,
                        )
                        limparSelecao()
                        recarregar++
                    },
                ) {
                    Text(stringResource(MR.strings.ink_apagar))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = {
                        confirmarApagarDownloadsLote = false
                    },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    if (mostrarMigrarLote) {
        // Reusa a migracao em lote do pacote 190; origem
        // mista (varias fontes) entra com -1, entao todas
        // as fontes instaladas sao destino possivel e
        // quem ja esta na fonte escolhida e pulado pelo
        // proprio migrarAnime.
        DialogoMigracaoLoteAnime(
            animes = remember(selecionados, animes) {
                animes.filter { it.id in selecionados }
            },
            fonteOrigemId = -1L,
            onFechar = { mostrarMigrarLote = false },
            onConcluido = { migrados ->
                selecionados = selecionados - migrados
                recarregar++
            },
        )
    }
}

private fun agrupar(
    lista: List<AnimeSalvo>,
    grupo: Int,
    nomesFontes: Map<Long, String>,
    categorias: List<CategoriaAnime>,
    atribuicoes: Map<Long, Set<Long>>,
): List<Pair<String?, List<AnimeSalvo>>> = when (grupo) {
    1 -> lista.groupBy { nomesFontes[it.fonteId] ?: "Fonte ${it.fonteId}" }
        .entries.sortedBy { it.key.lowercase() }
        .map { it.key to it.value }
    2 -> lista.groupBy { rotuloEstado(it.status) }
        .entries.sortedBy { it.key }
        .map { it.key to it.value }
    3 -> {
        // Igual ao manga: anime em varias categorias aparece em
        // cada uma; quem nao tem nenhuma cai em Sem categoria.
        val porCategoria = categorias.map { categoria ->
            categoria.nome to lista.filter {
                categoria.id in atribuicoes[it.id].orEmpty()
            }
        }.filter { it.second.isNotEmpty() }
        val semCategoria = lista.filter {
            atribuicoes[it.id].isNullOrEmpty()
        }
        if (semCategoria.isEmpty()) {
            porCategoria
        } else {
            porCategoria + ("Sem categoria" to semCategoria)
        }
    }
    else -> listOf(null to lista)
}

// INKVERSE pacote 188 (v55): pilula de categoria/pasta
// com gradiente no selecionado, igual aos formatos da
// Biblioteca de mangas.
@Composable
private fun PilulaNeonBiblioteca(
    rotulo: String,
    selecionada: Boolean,
    protegida: Boolean = false,
    onClick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(50))
            .then(
                if (selecionada) {
                    Modifier.background(
                        brush = Brush.horizontalGradient(
                            listOf(
                                Color(0xFF7C3AED),
                                Color(0xFF06B6D4),
                            ),
                        ),
                    )
                } else {
                    Modifier.background(
                        MaterialTheme.colorScheme
                            .surfaceContainerHigh,
                    )
                },
            )
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 8.dp),
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            if (protegida) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Security,
                    contentDescription = stringResource(
                        MR.strings.ink_categoria_protegida,
                    ),
                    modifier = Modifier.size(16.dp),
                    tint = if (selecionada) {
                        Color.White
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
            Text(
                text = rotulo,
                style = MaterialTheme.typography.labelLarge,
                fontWeight = if (selecionada) {
                    FontWeight.Bold
                } else {
                    FontWeight.Normal
                },
                color = if (selecionada) {
                    Color.White
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
            )
        }
    }
}

private data class ResumoBibliotecaAnimes(
    val total: Int,
    val continuar: Int,
    val andamento: Int,
    val concluidos: Int,
    val naoVistos: Int,
    val episodiosAssistidos: Long,
    val episodiosTotal: Long,
)

@Composable
private fun TituloGrupo(rotulo: String) {
    Text(
        text = TraducaoAutomatica.textoTraduzido(rotulo),
        style = MaterialTheme.typography.titleMedium,
        fontWeight = FontWeight.Bold,
        modifier = Modifier.padding(top = 8.dp, bottom = 2.dp),
    )
}

@Composable
private fun FolhaConfigBiblioteca(
    config: ConfigBibliotecaAnimes,
    fontes: List<Pair<Long, String>>,
    categorias: List<CategoriaAnime>,
    onMudar: (ConfigBibliotecaAnimes) -> Unit,
) {
    var aba by remember { mutableIntStateOf(0) }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf(
                stringResource(MR.strings.ink_filtrar),
                stringResource(MR.strings.ink_ordenar),
                stringResource(MR.strings.ink_visualizar),
                stringResource(MR.strings.ink_grupo),
            )
                .forEachIndexed { indice, rotulo ->
                    FilterChip(
                        selected = aba == indice,
                        onClick = { aba = indice },
                        label = { Text(rotulo) },
                    )
                }
        }
        Spacer(Modifier.height(12.dp))
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .verticalScroll(rememberScrollState())
                .padding(bottom = 24.dp),
        ) {
            when (aba) {
                0 -> {
                    Text(
                        text = stringResource(
                            MR.strings.ink_filtro_tri_explicacao,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_nao_visto),
                        config.naoVisto,
                    ) {
                        onMudar(config.copy(naoVisto = it))
                    }
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_iniciados),
                        config.iniciados,
                    ) {
                        onMudar(config.copy(iniciados = it))
                    }
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_continuar_assistindo),
                        config.continuar,
                    ) {
                        onMudar(config.copy(continuar = it))
                    }
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_concluido),
                        config.concluidos,
                    ) {
                        onMudar(config.copy(concluidos = it))
                    }
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_em_andamento),
                        config.emAndamento,
                    ) {
                        onMudar(config.copy(emAndamento = it))
                    }
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_so_baixados),
                        config.soBaixados,
                    ) {
                        onMudar(config.copy(soBaixados = it))
                    }
                    LinhaTriEstado(
                        stringResource(MR.strings.ink_com_tracker),
                        config.comTracker,
                    ) {
                        onMudar(config.copy(comTracker = it))
                    }
                    Spacer(Modifier.height(12.dp))
                    Text(
                        text = stringResource(MR.strings.ink_audio),
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                    )
                    Spacer(Modifier.height(8.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(
                            MR.strings.ink_todos,
                            MR.strings.ink_dublado,
                            MR.strings.ink_legendado,
                        ).forEachIndexed { indice, rotulo ->
                            FilterChip(
                                selected = config.audio == indice,
                                onClick = {
                                    onMudar(config.copy(audio = indice))
                                },
                                label = { Text(stringResource(rotulo)) },
                            )
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_filtro_audio_explicacao,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (fontes.size > 1) {
                        Spacer(Modifier.height(12.dp))
                        Text(
                            text = stringResource(MR.strings.ink_fonte),
                            style = MaterialTheme.typography.titleSmall,
                            fontWeight = FontWeight.Bold,
                        )
                        Spacer(Modifier.height(8.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            FilterChip(
                                selected = config.fonteId < 0,
                                onClick = { onMudar(config.copy(fonteId = -1L)) },
                                label = { Text(stringResource(MR.strings.ink_todas)) },
                            )
                        }
                        fontes.forEach { (id, nome) ->
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable { onMudar(config.copy(fonteId = id)) }
                                    .padding(vertical = 4.dp),
                            ) {
                                Checkbox(
                                    checked = config.fonteId == id,
                                    onCheckedChange = {
                                        onMudar(
                                            config.copy(
                                                fonteId = if (it) id else -1L,
                                            ),
                                        )
                                    },
                                )
                                Text(nome, style = MaterialTheme.typography.bodyLarge)
                            }
                        }
                    }
                }
                1 -> {
                    val ordens = listOf(
                        stringResource(MR.strings.ink_alfabeticamente),
                        stringResource(MR.strings.ink_total_de_episodios),
                        stringResource(MR.strings.ink_visto_da_ultima_vez),
                        stringResource(MR.strings.ink_contagem_de_nao_vistos),
                        stringResource(MR.strings.ink_ultimo_episodio),
                        stringResource(MR.strings.ink_data_de_inclusao),
                        stringResource(MR.strings.ink_aleatorio),
                        stringResource(
                            MR.strings.ink_contagem_de_assistidos,
                        ),
                    )
                    ordens.forEachIndexed { indice, rotulo ->
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    onMudar(
                                        if (config.ordem == indice && indice != 6) {
                                            config.copy(crescente = !config.crescente)
                                        } else {
                                            config.copy(ordem = indice)
                                        },
                                    )
                                }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = when {
                                    config.ordem != indice -> ""
                                    indice == 6 -> "•"
                                    config.crescente -> "↑"
                                    else -> "↓"
                                },
                                color = MaterialTheme.colorScheme.primary,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.width(28.dp),
                            )
                            Text(rotulo, style = MaterialTheme.typography.bodyLarge)
                        }
                    }
                    LinhaAlternar(
                        stringResource(
                            MR.strings
                                .ink_ordenacao_por_categoria,
                        ),
                        config.ordenacaoPorCategoria,
                    ) {
                        onMudar(
                            config.copy(
                                ordenacaoPorCategoria = it,
                            ),
                        )
                    }
                    Text(
                        text = stringResource(MR.strings.ink_toque_de_novo_na_ordem),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                2 -> {
                    Text(
                        text = stringResource(MR.strings.ink_modo_de_visualizacao),
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                    )
                    Spacer(Modifier.height(8.dp))
                    val modos = listOf(
                        stringResource(MR.strings.ink_grade_compacta),
                        stringResource(MR.strings.ink_grade_confortavel),
                        stringResource(MR.strings.ink_lista),
                        stringResource(MR.strings.ink_grade_somente_com_capas),
                    )
                    modos.forEachIndexed { indice, rotulo ->
                        FilterChip(
                            selected = config.modo == indice,
                            onClick = { onMudar(config.copy(modo = indice)) },
                            label = { Text(rotulo) },
                            modifier = Modifier.padding(bottom = 8.dp),
                        )
                    }
                    Spacer(Modifier.height(8.dp))
                    // INKVERSE pacote 202: colunas separadas
                    // pra retrato e paisagem, igual ao manga.
                    Text(
                        text = stringResource(
                            MR.strings.ink_colunas_retrato,
                        ),
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                    )
                    Spacer(Modifier.height(8.dp))
                    Row(
                        horizontalArrangement =
                        Arrangement.spacedBy(8.dp),
                        modifier = Modifier.horizontalScroll(
                            rememberScrollState(),
                        ),
                    ) {
                        FilterChip(
                            selected = config.colunasRetrato == 0,
                            onClick = {
                                onMudar(
                                    config.copy(colunasRetrato = 0),
                                )
                            },
                            label = {
                                Text(
                                    stringResource(
                                        MR.strings.ink_padrao,
                                    ),
                                )
                            },
                        )
                        listOf(2, 3, 4, 5, 6, 7, 8).forEach { colunas ->
                            FilterChip(
                                selected =
                                config.colunasRetrato == colunas,
                                onClick = {
                                    onMudar(
                                        config.copy(
                                            colunasRetrato = colunas,
                                        ),
                                    )
                                },
                                label = { Text(colunas.toString()) },
                            )
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_colunas_paisagem,
                        ),
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                    )
                    Spacer(Modifier.height(8.dp))
                    Row(
                        horizontalArrangement =
                        Arrangement.spacedBy(8.dp),
                        modifier = Modifier.horizontalScroll(
                            rememberScrollState(),
                        ),
                    ) {
                        FilterChip(
                            selected = config.colunasPaisagem == 0,
                            onClick = {
                                onMudar(
                                    config.copy(colunasPaisagem = 0),
                                )
                            },
                            label = {
                                Text(
                                    stringResource(
                                        MR.strings.ink_padrao,
                                    ),
                                )
                            },
                        )
                        listOf(2, 3, 4, 5, 6, 7, 8).forEach { colunas ->
                            FilterChip(
                                selected =
                                config.colunasPaisagem == colunas,
                                onClick = {
                                    onMudar(
                                        config.copy(
                                            colunasPaisagem = colunas,
                                        ),
                                    )
                                },
                                label = { Text(colunas.toString()) },
                            )
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    LinhaAlternar(stringResource(MR.strings.ink_selo_de_nao_vistos), config.seloNaoVistos) {
                        onMudar(config.copy(seloNaoVistos = it))
                    }
                    LinhaAlternar(
                        stringResource(
                            MR.strings.ink_selo_de_baixados,
                        ),
                        config.seloBaixados,
                    ) {
                        onMudar(config.copy(seloBaixados = it))
                    }
                    LinhaAlternar(
                        stringResource(MR.strings.ink_selo_de_idioma),
                        config.seloIdioma,
                    ) {
                        onMudar(config.copy(seloIdioma = it))
                    }
                    LinhaAlternar(
                        stringResource(
                            MR.strings.ink_botao_continuar_na_capa,
                        ),
                        config.botaoContinuar,
                    ) {
                        onMudar(config.copy(botaoContinuar = it))
                    }
                    if (categorias.isNotEmpty()) {
                        Spacer(Modifier.height(12.dp))
                        Text(
                            text = stringResource(
                                MR.strings.ink_categoria_padrao,
                            ),
                            style = MaterialTheme.typography
                                .titleSmall,
                            fontWeight = FontWeight.Bold,
                        )
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_categoria_padrao_explicacao,
                            ),
                            style = MaterialTheme.typography
                                .bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                        Spacer(Modifier.height(8.dp))
                        Row(
                            horizontalArrangement =
                            Arrangement.spacedBy(8.dp),
                            modifier = Modifier.horizontalScroll(
                                rememberScrollState(),
                            ),
                        ) {
                            FilterChip(
                                selected =
                                config.categoriaPadraoId < 0,
                                onClick = {
                                    onMudar(
                                        config.copy(
                                            categoriaPadraoId = -1L,
                                        ),
                                    )
                                },
                                label = {
                                    Text(
                                        stringResource(
                                            MR.strings.ink_nenhuma,
                                        ),
                                    )
                                },
                            )
                            categorias.forEach { categoria ->
                                FilterChip(
                                    selected =
                                    config.categoriaPadraoId ==
                                        categoria.id,
                                    onClick = {
                                        onMudar(
                                            config.copy(
                                                categoriaPadraoId =
                                                categoria.id,
                                            ),
                                        )
                                    },
                                    label = {
                                        Text(
                                            TraducaoAutomatica
                                                .textoTraduzido(
                                                    categoria.nome,
                                                ),
                                        )
                                    },
                                )
                            }
                        }
                    }
                }
                else -> {
                    val grupos = listOf(
                        stringResource(MR.strings.ink_nenhum),
                        stringResource(MR.strings.ink_fontes),
                        stringResource(MR.strings.ink_estado),
                        stringResource(MR.strings.ink_categorias),
                    )
                    grupos.forEachIndexed { indice, rotulo ->
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { onMudar(config.copy(grupo = indice)) }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = if (config.grupo == indice) "•" else "",
                                color = MaterialTheme.colorScheme.primary,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.width(28.dp),
                            )
                            Text(rotulo, style = MaterialTheme.typography.bodyLarge)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun LinhaAlternar(rotulo: String, marcado: Boolean, onAlternar: (Boolean) -> Unit) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onAlternar(!marcado) }
            .padding(vertical = 4.dp),
    ) {
        Checkbox(checked = marcado, onCheckedChange = onAlternar)
        Text(rotulo, style = MaterialTheme.typography.bodyLarge)
    }
}

// INKVERSE pacote 202: linha de filtro tri-estado
// igual a do manga: tocar gira desligado, so esses,
// esconder esses.
@Composable
private fun LinhaTriEstado(
    rotulo: String,
    estado: Int,
    onMudar: (Int) -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onMudar((estado + 1) % 3) }
            .padding(vertical = 8.dp),
    ) {
        Text(
            text = when (estado) {
                1 -> "✓"
                2 -> "✕"
                else -> ""
            },
            color = if (estado == 2) {
                MaterialTheme.colorScheme.error
            } else {
                MaterialTheme.colorScheme.primary
            },
            fontWeight = FontWeight.Bold,
            modifier = Modifier.width(28.dp),
        )
        Text(
            rotulo,
            style = MaterialTheme.typography.bodyLarge,
            modifier = Modifier.weight(1f),
        )
        Text(
            text = stringResource(
                when (estado) {
                    1 -> MR.strings.ink_filtro_so_esses
                    2 -> MR.strings.ink_filtro_esconder_esses
                    else -> MR.strings.ink_filtro_desligado
                },
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
private fun CapaAnimeBiblioteca(
    anime: AnimeSalvo,
    config: ConfigBibliotecaAnimes,
    temBaixado: Boolean = false,
    selecionado: Boolean = false,
    idioma: String? = null,
    onContinuar: (() -> Unit)? = null,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    val canto = LocalAppLayout.current.cantoCapa
    Column(
        modifier = Modifier.combinedClickable(
            onClick = onClick,
            onLongClick = onLongClick,
        ),
    ) {
        Box(
            modifier = Modifier
                .aspectRatio(0.68f)
                .clip(RoundedCornerShape(canto))
                .then(
                    if (selecionado) {
                        Modifier.border(
                            width = 3.dp,
                            color = MaterialTheme.colorScheme
                                .primary,
                            shape = RoundedCornerShape(canto),
                        )
                    } else if (principal) {
                        Modifier.border(
                            width = 1.dp,
                            brush = Brush.horizontalGradient(
                                listOf(
                                    Color(0xFF7C3AED),
                                    Color(0xFF06B6D4),
                                ),
                            ),
                            shape = RoundedCornerShape(canto),
                        )
                    } else {
                        Modifier
                    },
                )
                .background(MaterialTheme.colorScheme.surfaceVariant),
        ) {
            if (!anime.capa.isNullOrBlank()) {
                AsyncImage(
                    // INKVERSE pacote 353: capa com a fonte
                    // junto, nao a URL crua (340).
                    model = CapaFonteAnime(
                        fonteId = anime.fonteId,
                        url = anime.capa.orEmpty(),
                        naBiblioteca = true,
                    ),
                    contentDescription = anime.titulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = anime.titulo.take(1).uppercase(),
                    style = MaterialTheme.typography.headlineLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.align(Alignment.Center),
                )
            }
            if (temBaixado && config.seloBaixados) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Download,
                    contentDescription = stringResource(MR.strings.ink_tem_episodio_baixado),
                    tint = MaterialTheme.colorScheme.onPrimary,
                    modifier = Modifier
                        .align(Alignment.TopStart)
                        .padding(6.dp)
                        .background(
                            color = MaterialTheme.colorScheme.primary,
                            shape = RoundedCornerShape(50),
                        )
                        .padding(4.dp)
                        .size(14.dp),
                )
            }
            if (config.seloNaoVistos && anime.totalEpisodios > 0 && anime.naoAssistidos > 0) {
                Text(
                    text = anime.naoAssistidos.toString(),
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onPrimary,
                    modifier = Modifier
                        .align(Alignment.TopEnd)
                        .padding(6.dp)
                        .background(
                            color = MaterialTheme.colorScheme.primary,
                            shape = RoundedCornerShape(50),
                        )
                        .padding(horizontal = 8.dp, vertical = 2.dp),
                )
            }
            if (selecionado) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Check,
                    contentDescription = stringResource(
                        MR.strings.ink_selecionado,
                    ),
                    tint = MaterialTheme.colorScheme.onPrimary,
                    modifier = Modifier
                        .align(Alignment.BottomStart)
                        .padding(6.dp)
                        .background(
                            color = MaterialTheme.colorScheme
                                .primary,
                            shape = RoundedCornerShape(50),
                        )
                        .padding(4.dp)
                        .size(16.dp),
                )
            }
            if (!idioma.isNullOrBlank()) {
                Text(
                    text = idioma.uppercase(),
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onPrimary,
                    modifier = Modifier
                        .align(Alignment.BottomStart)
                        .padding(6.dp)
                        .background(
                            color = MaterialTheme.colorScheme
                                .primary,
                            shape = RoundedCornerShape(50),
                        )
                        .padding(horizontal = 6.dp, vertical = 2.dp),
                )
            }
            if ((principal && config.modo != 0) ||
                onContinuar != null
            ) {
                // INKVERSE pacote 188 (v55): play em
                // gradiente no canto da capa, igual ao
                // cartao da Biblioteca de mangas.
                // Pacote 202: com o botao continuar ligado,
                // o play assiste de onde parou.
                Icon(
                    imageVector =
                    MaterialSymbols.RoundedFilled.PlayArrow,
                    contentDescription = if (onContinuar != null) {
                        stringResource(
                            MR.strings.ink_continuar_assistindo,
                        )
                    } else {
                        null
                    },
                    tint = Color.White,
                    modifier = Modifier
                        .align(Alignment.BottomEnd)
                        .padding(6.dp)
                        .clip(RoundedCornerShape(50))
                        .background(
                            brush = Brush.horizontalGradient(
                                listOf(
                                    Color(0xFF7C3AED),
                                    Color(0xFF06B6D4),
                                ),
                            ),
                        )
                        .then(
                            if (onContinuar != null) {
                                Modifier.clickable {
                                    onContinuar()
                                }
                            } else {
                                Modifier
                            },
                        )
                        .padding(6.dp)
                        .size(16.dp),
                )
            }
            if (config.modo == 0) {
                Box(
                    modifier = Modifier
                        .align(Alignment.BottomCenter)
                        .fillMaxWidth()
                        .background(
                            Brush.verticalGradient(
                                listOf(Color.Transparent, Color.Black.copy(alpha = 0.78f)),
                            ),
                        )
                        .padding(horizontal = 8.dp, vertical = 8.dp),
                ) {
                    Text(
                        text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                        modifier = Modifier.semantics {
                            contentDescription = anime.titulo
                        },
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
        if (config.modo == 1) {
            Text(
                text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                style = MaterialTheme.typography.bodySmall,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier
                    .padding(top = 6.dp)
                    .semantics {
                        contentDescription = anime.titulo
                    },
            )
        }
    }
}

@Composable
private fun LinhaAnimeBiblioteca(
    anime: AnimeSalvo,
    seloNaoVistos: Boolean,
    temBaixado: Boolean = false,
    selecionado: Boolean = false,
    seloBaixados: Boolean = true,
    idioma: String? = null,
    botaoContinuar: Boolean = false,
    onContinuar: () -> Unit = {},
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(
                if (selecionado) {
                    MaterialTheme.colorScheme.primaryContainer
                } else {
                    MaterialTheme.colorScheme.surfaceContainerLow
                },
            )
            .combinedClickable(onClick = onClick, onLongClick = onLongClick)
            .padding(10.dp),
    ) {
        Box(
            modifier = Modifier
                .size(width = 52.dp, height = 76.dp)
                .clip(RoundedCornerShape(10.dp))
                .background(MaterialTheme.colorScheme.surfaceVariant),
            contentAlignment = Alignment.Center,
        ) {
            if (!anime.capa.isNullOrBlank()) {
                AsyncImage(
                    // INKVERSE pacote 353: capa com a fonte
                    // junto, nao a URL crua (340).
                    model = CapaFonteAnime(
                        fonteId = anime.fonteId,
                        url = anime.capa.orEmpty(),
                        naBiblioteca = true,
                    ),
                    contentDescription = anime.titulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = anime.titulo.take(1).uppercase(),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            if (temBaixado && seloBaixados) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Download,
                    contentDescription = stringResource(MR.strings.ink_tem_episodio_baixado),
                    tint = MaterialTheme.colorScheme.onPrimary,
                    modifier = Modifier
                        .align(Alignment.BottomEnd)
                        .padding(3.dp)
                        .background(
                            color = MaterialTheme.colorScheme.primary,
                            shape = RoundedCornerShape(50),
                        )
                        .padding(3.dp)
                        .size(11.dp),
                )
            }
        }
        Spacer(Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                modifier = Modifier.semantics {
                    contentDescription = anime.titulo
                },
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = rotuloEstado(anime.status) +
                    if (anime.totalEpisodios > 0) {
                        " • ${anime.totalEpisodios} episódios"
                    } else {
                        ""
                    },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        if (selecionado) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Check,
                contentDescription = stringResource(
                    MR.strings.ink_selecionado,
                ),
                tint = MaterialTheme.colorScheme.onPrimary,
                modifier = Modifier
                    .background(
                        color = MaterialTheme.colorScheme.primary,
                        shape = RoundedCornerShape(50),
                    )
                    .padding(4.dp)
                    .size(16.dp),
            )
            Spacer(Modifier.width(8.dp))
        }
        if (!idioma.isNullOrBlank()) {
            Text(
                text = idioma.uppercase(),
                style = MaterialTheme.typography.labelSmall,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onPrimary,
                modifier = Modifier
                    .background(
                        color = MaterialTheme.colorScheme.primary,
                        shape = RoundedCornerShape(50),
                    )
                    .padding(horizontal = 6.dp, vertical = 2.dp),
            )
            Spacer(Modifier.width(8.dp))
        }
        if (botaoContinuar) {
            IconButton(onClick = onContinuar) {
                Icon(
                    imageVector =
                    MaterialSymbols.RoundedFilled.PlayArrow,
                    contentDescription = stringResource(
                        MR.strings.ink_continuar_assistindo,
                    ),
                    tint = MaterialTheme.colorScheme.primary,
                )
            }
        }
        if (seloNaoVistos && anime.totalEpisodios > 0 && anime.naoAssistidos > 0) {
            Text(
                text = anime.naoAssistidos.toString(),
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onPrimary,
                modifier = Modifier
                    .background(
                        color = MaterialTheme.colorScheme.primary,
                        shape = RoundedCornerShape(50),
                    )
                    .padding(horizontal = 8.dp, vertical = 2.dp),
            )
        }
    }
}
