package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.ColorPainter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.AnimeSourceRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.BookmarkAdd
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.DragHandle
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Newspaper
import mihon.icons.materialsymbols.rounded.Photo
import mihon.icons.materialsymbols.rounded.Refresh
import org.json.JSONArray
import org.json.JSONObject
import sh.calvin.reorderable.ReorderableItem
import sh.calvin.reorderable.rememberReorderableLazyListState
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE - Feed de buscas salvas (auditoria 40).
//
// Mesmo desenho do feed do AniZen (Apache 2.0, adaptado): a
// pessoa salva a listagem de uma fonte (Popular, Recentes ou
// busca com termo + filtros) com um nome, e o Feed mostra as
// novidades de cada busca salva agrupadas, com capa e titulo
// traduzido. Diferencas de proposito: aqui o Feed mora no
// icone de jornal de Navegar -> Animes -> Fontes (sem aba
// nova, pra nao mexer na barra Mangas|Animes), atualiza so
// ao abrir a tela ou tocar em atualizar (nada rodando sozinho
// em segundo plano) e guarda tudo em SharedPreferences JSON,
// sem tabela nova. Os filtros sao serializados por nome,
// tipo e estado, igual ao FilterSerializer do AniZen, com
// limites de indice ao reaplicar: filtro que a fonte mudou
// ou removeu e simplesmente ignorado, sem crashar.

data class BuscaSalvaFeed(
    val id: String,
    val fonteId: Long,
    // Nome/pacote guardados pra busca salva nao sumir nem
    // crashar se a fonte for desinstalada depois.
    val fonteNome: String,
    val pacote: String,
    val nome: String,
    val termo: String,
    // "popular", "recentes" ou "busca".
    val modo: String,
    // Filtros serializados (so no modo "busca"); vazio =
    // sem filtro salvo, busca so pelo termo.
    val filtrosJson: String,
    // INKVERSE pacote 345: categoria do Feed, igual ao
    // AniZen. Vazia e a Geral; busca salva antiga, sem
    // o campo, cai nela.
    val categoria: String = "",
)

object AnimeFeed {

    private const val CHAVE = "feed_buscas_salvas_v1"
    private const val MAXIMO_SALVAS = 50
    private const val MAXIMO_NOME = 80
    private const val MAXIMO_CATEGORIA = 40
    private const val MAXIMO_TERMO = 200
    private const val MAXIMO_FILTROS_JSON = 20_000
    private val MODOS = setOf("popular", "recentes", "busca")

    fun carregar(context: Context): List<BuscaSalvaFeed> {
        val guardado = context
            .getSharedPreferences(AnimeFontes.PREFS_ANIME, Context.MODE_PRIVATE)
            .getString(CHAVE, null)
            ?: return emptyList()
        return runCatching {
            val array = JSONArray(guardado)
            val lista = mutableListOf<BuscaSalvaFeed>()
            for (i in 0 until array.length()) {
                val objeto = array.optJSONObject(i) ?: continue
                val id = objeto.optString("id")
                val nome = objeto.optString("nome").trim()
                val modo = objeto.optString("modo")
                if (id.isBlank() || nome.isBlank() || modo !in MODOS) {
                    continue
                }
                if (!objeto.has("fonteId")) continue
                lista += BuscaSalvaFeed(
                    id = id,
                    fonteId = objeto.optLong("fonteId"),
                    fonteNome = objeto.optString("fonteNome")
                        .ifBlank { "Fonte de anime" },
                    pacote = objeto.optString("pacote"),
                    nome = nome.take(MAXIMO_NOME),
                    termo = objeto.optString("termo").take(MAXIMO_TERMO),
                    modo = modo,
                    filtrosJson = objeto.optString("filtros")
                        .take(MAXIMO_FILTROS_JSON),
                    categoria = objeto.optString("categoria")
                        .trim().take(MAXIMO_CATEGORIA),
                )
            }
            lista.take(MAXIMO_SALVAS)
        }.getOrDefault(emptyList())
    }

    private fun guardar(context: Context, lista: List<BuscaSalvaFeed>) {
        val array = JSONArray()
        lista.take(MAXIMO_SALVAS).forEach { salva ->
            array.put(
                JSONObject()
                    .put("id", salva.id)
                    .put("fonteId", salva.fonteId)
                    .put("fonteNome", salva.fonteNome)
                    .put("pacote", salva.pacote)
                    .put("nome", salva.nome.take(MAXIMO_NOME))
                    .put("termo", salva.termo.take(MAXIMO_TERMO))
                    .put("modo", salva.modo)
                    .put("filtros", salva.filtrosJson.take(MAXIMO_FILTROS_JSON))
                    .put(
                        "categoria",
                        salva.categoria.trim().take(MAXIMO_CATEGORIA),
                    ),
            )
        }
        context
            .getSharedPreferences(AnimeFontes.PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putString(CHAVE, array.toString())
            .apply()
    }

    // Devolve a busca salva, ou null se o Feed ja esta cheio.
    fun adicionar(
        context: Context,
        fonteId: Long,
        fonteNome: String,
        pacote: String,
        nome: String,
        termo: String,
        modo: String,
        filtrosJson: String,
    ): BuscaSalvaFeed? {
        val atuais = carregar(context)
        if (atuais.size >= MAXIMO_SALVAS) return null
        val salva = BuscaSalvaFeed(
            id = java.util.UUID.randomUUID().toString(),
            fonteId = fonteId,
            fonteNome = fonteNome.ifBlank { "Fonte de anime" },
            pacote = pacote,
            nome = nome.trim().ifBlank {
                nomeAutomatico(fonteNome, modo, termo)
            }.take(MAXIMO_NOME),
            termo = termo.trim().take(MAXIMO_TERMO),
            modo = modo.takeIf { it in MODOS } ?: "busca",
            filtrosJson = filtrosJson.take(MAXIMO_FILTROS_JSON),
        )
        guardar(context, atuais + salva)
        return salva
    }

    fun renomear(context: Context, id: String, novoNome: String) {
        val nome = novoNome.trim().take(MAXIMO_NOME)
        if (nome.isBlank()) return
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.id == id) salva.copy(nome = nome) else salva
            },
        )
    }

    fun excluir(context: Context, id: String) {
        guardar(context, carregar(context).filter { it.id != id })
    }

    // INKVERSE pacote 345: categorias do Feed igual ao
    // AniZen, no mesmo JSON das buscas salvas.
    fun moverParaCategoria(
        context: Context,
        id: String,
        categoria: String,
    ) {
        val destino = categoria.trim().take(MAXIMO_CATEGORIA)
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.id == id) {
                    salva.copy(categoria = destino)
                } else {
                    salva
                }
            },
        )
    }

    fun renomearCategoria(
        context: Context,
        antiga: String,
        nova: String,
    ) {
        val destino = nova.trim().take(MAXIMO_CATEGORIA)
        if (antiga.isBlank() || destino.isBlank()) return
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.categoria == antiga) {
                    salva.copy(categoria = destino)
                } else {
                    salva
                }
            },
        )
    }

    // Excluir a categoria nao apaga busca nenhuma: as
    // buscas dela voltam pra Geral.
    fun excluirCategoria(context: Context, categoria: String) {
        if (categoria.isBlank()) return
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.categoria == categoria) {
                    salva.copy(categoria = "")
                } else {
                    salva
                }
            },
        )
    }

    // Guarda a ordem nova das buscas visiveis da
    // categoria aberta, sem mexer na posicao das
    // buscas das outras categorias.
    fun reordenar(context: Context, idsVisiveisOrdenados: List<String>) {
        val fila = ArrayDeque(idsVisiveisOrdenados)
        val visiveis = idsVisiveisOrdenados.toSet()
        val atuais = carregar(context)
        val porId = atuais.associateBy { it.id }
        guardar(
            context,
            atuais.map { salva ->
                if (salva.id in visiveis) {
                    porId[fila.removeFirst()] ?: salva
                } else {
                    salva
                }
            },
        )
    }

    // INKVERSE pacote 208: restaurar backup soma as
    // buscas salvas as que ja estao no aparelho, sem
    // duplicar pelo id e sem passar do limite. Busca
    // invalida do arquivo e ignorada, sem crashar.
    fun mesclarRestauradas(
        context: Context,
        restauradas: List<BuscaSalvaFeed>,
    ) {
        val atuais = carregar(context)
        val ids = atuais.map { it.id }.toMutableSet()
        val mescladas = atuais.toMutableList()
        for (salva in restauradas) {
            if (salva.id.isBlank() || salva.nome.isBlank() ||
                salva.modo !in MODOS
            ) {
                continue
            }
            if (ids.add(salva.id)) {
                mescladas += salva.copy(
                    nome = salva.nome.take(MAXIMO_NOME),
                    termo = salva.termo.take(MAXIMO_TERMO),
                    filtrosJson = salva.filtrosJson
                        .take(MAXIMO_FILTROS_JSON),
                )
            }
        }
        guardar(context, mescladas.take(MAXIMO_SALVAS))
    }

    fun nomeAutomatico(fonteNome: String?, modo: String, termo: String): String {
        val fonte = fonteNome?.takeIf { it.isNotBlank() } ?: "Fonte"
        val nome = when (modo) {
            "popular" -> fonte + " - Popular"
            "recentes" -> fonte + " - Recentes"
            else -> if (termo.isBlank()) {
                fonte + " - Filtros"
            } else {
                fonte + ": " + termo.trim()
            }
        }
        return nome.take(MAXIMO_NOME)
    }

    // Serializa os estados dos filtros por nome/tipo/estado,
    // igual ao AniZen. Cabecalho e separador nao tem estado e
    // ficam de fora. Getter de extensao que lanca nao derruba
    // o salvamento: aquele filtro simplesmente nao entra.
    fun serializarFiltros(filtros: AnimeFilterList?): String {
        if (filtros.isNullOrEmpty()) return ""
        val array = JSONArray()
        filtros.forEach { filtro ->
            serializarFiltro(filtro, 0)?.let { array.put(it) }
        }
        val texto = array.toString()
        return if (texto.length > MAXIMO_FILTROS_JSON) "" else texto
    }

    private fun serializarFiltro(
        filtro: AnimeFilter<*>,
        profundidade: Int,
    ): JSONObject? {
        if (profundidade > 4) return null
        return runCatching {
            when (filtro) {
                is AnimeFilter.Header, is AnimeFilter.Separator -> null
                is AnimeFilter.CheckBox -> JSONObject()
                    .put("nome", filtro.name)
                    .put("tipo", "CheckBox")
                    .put("estado", filtro.state)
                is AnimeFilter.TriState -> JSONObject()
                    .put("nome", filtro.name)
                    .put("tipo", "TriState")
                    .put("estado", filtro.state)
                is AnimeFilter.Text -> JSONObject()
                    .put("nome", filtro.name)
                    .put("tipo", "Text")
                    .put("estado", filtro.state.take(MAXIMO_TERMO))
                is AnimeFilter.Select<*> -> JSONObject()
                    .put("nome", filtro.name)
                    .put("tipo", "Select")
                    .put("estado", filtro.state)
                is AnimeFilter.Sort -> JSONObject()
                    .put("nome", filtro.name)
                    .put("tipo", "Sort")
                    .put(
                        "estado",
                        filtro.state?.let { selecao ->
                            JSONObject()
                                .put("indice", selecao.index)
                                .put("crescente", selecao.ascending)
                        } ?: JSONObject(),
                    )
                is AnimeFilter.Group<*> -> {
                    val filhos = JSONArray()
                    filtro.state.filterIsInstance<AnimeFilter<*>>()
                        .forEach { filho ->
                            serializarFiltro(filho, profundidade + 1)
                                ?.let { filhos.put(it) }
                        }
                    JSONObject()
                        .put("nome", filtro.name)
                        .put("tipo", "Group")
                        .put("estado", filhos)
                }
            }
        }.getOrNull()
    }

    // Reaplica os estados salvos numa lista de filtros nova
    // da fonte, casando por nome + tipo. Indice fora do
    // tamanho atual das opcoes e ignorado (a fonte pode ter
    // mudado as opcoes desde que a busca foi salva).
    fun aplicarFiltros(filtros: AnimeFilterList, filtrosJson: String) {
        if (filtrosJson.isBlank()) return
        runCatching {
            aplicarEmLista(filtros, JSONArray(filtrosJson))
        }
    }

    private fun tipoDoFiltro(filtro: AnimeFilter<*>): String = when (filtro) {
        is AnimeFilter.CheckBox -> "CheckBox"
        is AnimeFilter.TriState -> "TriState"
        is AnimeFilter.Text -> "Text"
        is AnimeFilter.Select<*> -> "Select"
        is AnimeFilter.Sort -> "Sort"
        is AnimeFilter.Group<*> -> "Group"
        else -> ""
    }

    private fun aplicarEmLista(
        lista: List<AnimeFilter<*>>,
        array: JSONArray,
    ) {
        val usados = mutableSetOf<Int>()
        for (i in 0 until array.length()) {
            val objeto = array.optJSONObject(i) ?: continue
            val nome = objeto.optString("nome")
            val tipo = objeto.optString("tipo")
            if (nome.isBlank() || tipo.isBlank()) continue
            val posicao = lista.indices.firstOrNull { indice ->
                indice !in usados &&
                    runCatching { lista[indice].name }.getOrNull() == nome &&
                    tipoDoFiltro(lista[indice]) == tipo
            } ?: continue
            usados += posicao
            aplicarFiltro(lista[posicao], objeto)
        }
    }

    private fun aplicarFiltro(filtro: AnimeFilter<*>, objeto: JSONObject) {
        runCatching {
            when (filtro) {
                is AnimeFilter.CheckBox -> {
                    if (objeto.has("estado")) {
                        filtro.state = objeto.optBoolean("estado", filtro.state)
                    }
                }
                is AnimeFilter.TriState -> {
                    val valor = objeto.optInt("estado", -1)
                    if (valor in 0..2) filtro.state = valor
                }
                is AnimeFilter.Text -> {
                    if (objeto.has("estado")) {
                        filtro.state = objeto.optString("estado")
                            .take(MAXIMO_TERMO)
                    }
                }
                is AnimeFilter.Select<*> -> {
                    val valor = objeto.optInt("estado", -1)
                    val total = runCatching { filtro.values.size }
                        .getOrDefault(0)
                    if (valor in 0 until total) filtro.state = valor
                }
                is AnimeFilter.Sort -> {
                    val estado = objeto.optJSONObject("estado")
                    val indice = estado?.optInt("indice", -1) ?: -1
                    val total = runCatching { filtro.values.size }
                        .getOrDefault(0)
                    filtro.state = if (indice in 0 until total) {
                        AnimeFilter.Sort.Selection(
                            index = indice,
                            ascending = estado
                                ?.optBoolean("crescente", true) ?: true,
                        )
                    } else {
                        null
                    }
                }
                is AnimeFilter.Group<*> -> {
                    val filhos = objeto.optJSONArray("estado")
                    if (filhos != null) {
                        aplicarEmLista(
                            filtro.state
                                .filterIsInstance<AnimeFilter<*>>(),
                            filhos,
                        )
                    }
                }
                else -> Unit
            }
        }
    }
}

private data class ResultadoFeed(
    val animes: List<SAnime> = emptyList(),
    val erro: String? = null,
    val aviso: String? = null,
    val carregando: Boolean = true,
)

// No maximo 3 buscas salvas buscando ao mesmo tempo, igual
// ao limite das outras telas: fonte lenta nao trava as
// outras, e a rede nao recebe tudo de uma vez.
private const val BUSCAS_FEED_AO_MESMO_TEMPO = 3

// Teto de capas por busca salva na fileira do Feed.
private const val RESULTADOS_POR_BUSCA_FEED = 20

@Composable
fun AnimeFeedContent(
    estado: AnimeCatalogoState,
    contentPadding: PaddingValues,
    // INKVERSE pacote 339: dentro da aba Feed
    // do Navegar nao ha seta de voltar nem
    // voltar do sistema preso na tela.
    comoAba: Boolean = false,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()

    var buscas by remember { mutableStateOf(AnimeFeed.carregar(context)) }
    var resultados by remember {
        mutableStateOf<Map<String, ResultadoFeed>>(emptyMap())
    }
    // Buscas de fonte oculta/18+ liberadas nesta abertura da
    // tela pelo "Mostrar mesmo assim"; nao fica salvo.
    var liberadas by remember { mutableStateOf<Set<String>>(emptySet()) }
    var atualizando by remember { mutableStateOf(false) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    var geracao by remember { mutableStateOf(0) }
    var renomeando by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    var excluindo by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    // INKVERSE pacote 345: categoria aberta no Feed.
    // Nulo e Todas; vazio e a Geral.
    var categoriaSelecionada by remember {
        mutableStateOf<String?>(null)
    }
    var movendo by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    var renomeandoCategoria by remember {
        mutableStateOf<String?>(null)
    }
    var excluindoCategoria by remember {
        mutableStateOf<String?>(null)
    }
    // INKVERSE pacote 346: capa larga panorama no
    // Feed, igual ao AniZen, escolha guardada.
    var capaPanorama by remember {
        mutableStateOf(
            BuscaAnimePreferencias.capaPanoramaFeed(context),
        )
    }

    fun fonteDe(salva: BuscaSalvaFeed): FonteAnimeCarregada? {
        return estado.fontesCarregadas.firstOrNull { it.id == salva.fonteId }
    }

    // Aviso que impede a busca de rodar sozinha: fonte que
    // sumiu, fonte oculta pelo filtro ou fonte 18+ ainda nao
    // liberada nesta abertura. A busca salva continua na
    // lista, com renomear/excluir, em vez de sumir calada.
    fun avisoBloqueio(salva: BuscaSalvaFeed): String? {
        val fonte = fonteDe(salva)
            ?: return "A fonte " + salva.fonteNome + " não está " +
                "instalada ou não carregou. Reinstale a extensão " +
                "pra esta busca voltar, ou exclua a busca salva."
        val oculta = "fonte:" + fonte.id in estado.fontesDesativadas ||
            fonte.pacote in estado.fontesDesativadas
        if (oculta && salva.id !in liberadas) {
            return "A fonte " + fonte.nome + " está oculta pelo " +
                "filtro de fontes, então esta busca não rodou."
        }
        // INKVERSE pacote 193 (paridade mangá x anime): com
        // "Incluir fontes 18+" ligado nas Configuracoes, o
        // Feed roda a busca salva sem pedir liberacao toda
        // vez; desligado, o aviso continua.
        if (fonte.adulta && salva.id !in liberadas &&
            !BuscaAnimePreferencias.incluirFontes18(context)
        ) {
            return "A fonte " + fonte.nome + " é 18+, então esta " +
                "busca não rodou sozinha."
        }
        return null
    }

    fun atualizar(alvos: List<BuscaSalvaFeed>) {
        geracao++
        val minhaGeracao = geracao
        tarefa?.cancel()
        resultados = alvos.associate { salva ->
            val aviso = avisoBloqueio(salva)
            salva.id to ResultadoFeed(
                aviso = aviso,
                carregando = aviso == null,
            )
        }
        val liberadasPraBuscar = alvos.filter { avisoBloqueio(it) == null }
        atualizando = liberadasPraBuscar.isNotEmpty()
        if (liberadasPraBuscar.isEmpty()) return
        tarefa = escopo.launch {
            try {
                val permissoes = Semaphore(BUSCAS_FEED_AO_MESMO_TEMPO)
                coroutineScope {
                    liberadasPraBuscar.map { salva ->
                        async {
                            permissoes.withPermit {
                                val resultado = try {
                                    val carregada = fonteDe(salva)
                                        ?: throw IllegalStateException(
                                            "fonte sumiu",
                                        )
                                    // INKVERSE pacote 265: pagina
                                    // toda ja salva carrega a
                                    // proxima sozinha.
                                    val animes =
                                        buscarAnimesAteVisivel(
                                            context,
                                            carregada.id,
                                            RESULTADOS_POR_BUSCA_FEED,
                                        ) { paginaAlvo ->
                                            chamarFonte {
                                                withContext(
                                                    Dispatchers.IO,
                                                ) {
                                                    buscarNaFonteFeed(
                                                        carregada,
                                                        salva,
                                                        paginaAlvo,
                                                    )
                                                }
                                            }
                                        }
                                    ResultadoFeed(
                                        animes = animes,
                                        aviso = if (
                                            salva.modo == "recentes" &&
                                            !carregada.suportaRecentes
                                        ) {
                                            "Esta fonte não tem " +
                                                "Recentes; mostrando " +
                                                "Popular."
                                        } else {
                                            null
                                        },
                                        carregando = false,
                                    )
                                } catch (e: CancellationException) {
                                    throw e
                                } catch (e: Throwable) {
                                    ResultadoFeed(
                                        erro = mensagemErroFonte(e)
                                            .substringBefore("\n"),
                                        carregando = false,
                                    )
                                }
                                if (minhaGeracao == geracao) {
                                    resultados = resultados +
                                        (salva.id to resultado)
                                }
                            }
                        }
                    }.awaitAll()
                }
            } catch (e: CancellationException) {
                throw e
            } finally {
                if (minhaGeracao == geracao) {
                    atualizando = false
                }
            }
        }
    }

    fun voltar() {
        tarefa?.cancel()
        estado.mostrarFeed = false
    }

    LaunchedEffect(Unit) {
        // Garante as fontes carregadas antes de decidir o que
        // esta desinstalado; com cache quente e so conferir.
        AnimeFontes.carregar(context)
        estado.fontesCarregadas = AnimeFontes.fontes
        estado.errosFontes = AnimeFontes.erros
        buscas = AnimeFeed.carregar(context)
        atualizar(buscas)
    }

    DisposableEffect(Unit) {
        onDispose { tarefa?.cancel() }
    }

    if (!comoAba) {
        BackHandler { voltar() }
    }

    // INKVERSE pacote 345: categorias na ordem em que
    // foram criadas, igual as abas do AniZen.
    val categoriasFeed = buscas.map { it.categoria }
        .filter { it.isNotBlank() }
        .distinct()
    val buscasVisiveis = when (val aberta = categoriaSelecionada) {
        null -> buscas
        else -> buscas.filter { it.categoria == aberta }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            if (!comoAba) {
                IconButton(onClick = { voltar() }) {
                    Icon(
                        imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                        contentDescription = stringResource(MR.strings.ink_voltar),
                    )
                }
            }
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = stringResource(MR.strings.ink_feed),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = stringResource(MR.strings.ink_novidades_das_buscas_salvas),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            IconButton(
                onClick = {
                    capaPanorama = !capaPanorama
                    BuscaAnimePreferencias
                        .definirCapaPanoramaFeed(context, capaPanorama)
                },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Photo,
                    contentDescription = stringResource(
                        MR.strings.ink_feed_capa_panorama,
                    ),
                    tint = if (capaPanorama) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
            IconButton(
                onClick = {
                    buscas = AnimeFeed.carregar(context)
                    atualizar(buscas)
                },
                enabled = !atualizando && buscas.isNotEmpty(),
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Refresh,
                    contentDescription = stringResource(MR.strings.ink_atualizar_o_feed),
                )
            }
        }
        if (buscas.isEmpty()) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(horizontal = 8.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center,
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Newspaper,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.size(56.dp),
                )
                Spacer(Modifier.height(16.dp))
                Text(
                    text = stringResource(MR.strings.ink_nenhuma_busca_salva_ainda),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = stringResource(MR.strings.ink_abra_fonte_salvar_no_feed),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = { voltar() }) {
                    Text(stringResource(MR.strings.ink_ver_fontes_salvar_primeira))
                }
            }
        } else {
            if (categoriasFeed.isNotEmpty()) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    LazyRow(
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.weight(1f),
                    ) {
                        item(key = "feed-todas") {
                            FilterChip(
                                selected = categoriaSelecionada == null,
                                onClick = { categoriaSelecionada = null },
                                label = {
                                    Text(stringResource(MR.strings.ink_todas))
                                },
                            )
                        }
                        item(key = "feed-geral") {
                            FilterChip(
                                selected = categoriaSelecionada == "",
                                onClick = { categoriaSelecionada = "" },
                                label = {
                                    Text(
                                        stringResource(
                                            MR.strings.ink_feed_geral,
                                        ),
                                    )
                                },
                            )
                        }
                        items(categoriasFeed, key = { it }) { categoria ->
                            FilterChip(
                                selected = categoriaSelecionada == categoria,
                                onClick = {
                                    categoriaSelecionada = categoria
                                },
                                label = { Text(categoria) },
                            )
                        }
                    }
                    val aberta = categoriaSelecionada
                    if (!aberta.isNullOrBlank()) {
                        IconButton(
                            onClick = { renomeandoCategoria = aberta },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Edit,
                                contentDescription = stringResource(
                                    MR.strings.action_rename_category,
                                ),
                            )
                        }
                        IconButton(
                            onClick = { excluindoCategoria = aberta },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = stringResource(
                                    MR.strings.ink_excluir_categoria,
                                ),
                            )
                        }
                    }
                }
            }
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = buscasVisiveis.size.toString() +
                        " busca(s) salva(s)" +
                        if (atualizando) " - atualizando..." else "",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.weight(1f),
                )
                if (atualizando) {
                    TextButton(
                        onClick = {
                            geracao++
                            tarefa?.cancel()
                            atualizando = false
                            resultados = resultados.mapValues { entrada ->
                                if (entrada.value.carregando) {
                                    entrada.value.copy(
                                        carregando = false,
                                        erro = "Atualização cancelada.",
                                    )
                                } else {
                                    entrada.value
                                }
                            }
                        },
                    ) {
                        Text(stringResource(MR.strings.ink_cancelar))
                    }
                }
            }
            val estadoListaFeed = rememberLazyListState()
            val estadoArrastarFeed = rememberReorderableLazyListState(
                estadoListaFeed,
            ) { de, para ->
                val deIndice = buscasVisiveis.indexOfFirst {
                    it.id == de.key
                }
                val paraIndice = buscasVisiveis.indexOfFirst {
                    it.id == para.key
                }
                if (deIndice != -1 && paraIndice != -1) {
                    val visiveis = buscasVisiveis.toMutableList()
                    visiveis.add(paraIndice, visiveis.removeAt(deIndice))
                    val fila = ArrayDeque(visiveis)
                    val idsVisiveis = visiveis.map { it.id }.toSet()
                    buscas = buscas.map { salva ->
                        if (salva.id in idsVisiveis) {
                            fila.removeFirst()
                        } else {
                            salva
                        }
                    }
                    AnimeFeed.reordenar(
                        context,
                        visiveis.map { it.id },
                    )
                }
            }
            LazyColumn(
                state = estadoListaFeed,
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
            ) {
                if (buscasVisiveis.isEmpty()) {
                    item(key = "feed-categoria-vazia") {
                        Text(
                            text = stringResource(
                                MR.strings.ink_feed_categoria_vazia,
                            ),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                            modifier = Modifier.padding(top = 16.dp),
                        )
                    }
                }
                items(buscasVisiveis, key = { it.id }) { salva ->
                    val fonte = fonteDe(salva)
                    ReorderableItem(
                        state = estadoArrastarFeed,
                        key = salva.id,
                    ) {
                        GrupoFeed(
                            panorama = capaPanorama,
                            arrastar = Modifier.draggableHandle(),
                            onMoverCategoria = { movendo = salva },
                            salva = salva,
                            fonte = fonte,
                            resultado = resultados[salva.id],
                            podeLiberar = fonte != null &&
                                resultados[salva.id]?.aviso != null &&
                                resultados[salva.id]?.animes.isNullOrEmpty(),
                            onLiberar = {
                                liberadas = liberadas + salva.id
                                atualizar(buscas)
                            },
                            onTentarDeNovo = { atualizar(buscas) },
                            onAbrirFonte = {
                                if (fonte != null) {
                                    if (!modoAnonimoAtivo(context)) {
                                        estado.ultimaFonteId = fonte.id
                                    }
                                    AnimeFontes.registrarUltimaFonte(
                                        context,
                                        fonte.id,
                                    )
                                    navigator.push(AnimeSourceRoute(fonte.id))
                                }
                            },
                            onRenomear = { renomeando = salva },
                            onExcluir = { excluindo = salva },
                            onAbrirAnime = { anime ->
                                AnimeFontes.lembrarAnime(salva.fonteId, anime)
                                navigator.push(
                                    AnimeDetailsRoute(salva.fonteId, anime.url),
                                )
                            },
                        )
                    }
                }
            }
        }
    }

    renomeando?.let { salva ->
        DialogoNomeBuscaFeed(
            titulo = "Renomear busca salva",
            nomeInicial = salva.nome,
            textoConfirmar = "Salvar",
            descricao = null,
            onSalvar = { novoNome ->
                AnimeFeed.renomear(context, salva.id, novoNome)
                buscas = AnimeFeed.carregar(context)
                renomeando = null
            },
            onFechar = { renomeando = null },
        )
    }

    excluindo?.let { salva ->
        AlertDialog(
            onDismissRequest = { excluindo = null },
            title = { Text(stringResource(MR.strings.ink_excluir_busca_salva)) },
            text = {
                Text(
                    "\"" + salva.nome + "\" sai do Feed. A fonte e " +
                        "os animes da biblioteca não são apagados.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        AnimeFeed.excluir(context, salva.id)
                        buscas = AnimeFeed.carregar(context)
                        resultados = resultados - salva.id
                        excluindo = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_excluir))
                }
            },
            dismissButton = {
                TextButton(onClick = { excluindo = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    // INKVERSE pacote 345: mover a busca salva pra
    // outra categoria, com criar categoria nova no
    // mesmo dialogo, igual ao AniZen.
    movendo?.let { salva ->
        var nomeNovaCategoria by remember(salva.id) {
            mutableStateOf("")
        }
        AlertDialog(
            onDismissRequest = { movendo = null },
            title = {
                Text(stringResource(MR.strings.ink_feed_mover_categoria))
            },
            text = {
                Column {
                    TextButton(
                        onClick = {
                            AnimeFeed.moverParaCategoria(
                                context,
                                salva.id,
                                "",
                            )
                            buscas = AnimeFeed.carregar(context)
                            movendo = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(stringResource(MR.strings.ink_feed_geral))
                    }
                    categoriasFeed.forEach { categoria ->
                        TextButton(
                            onClick = {
                                AnimeFeed.moverParaCategoria(
                                    context,
                                    salva.id,
                                    categoria,
                                )
                                buscas = AnimeFeed.carregar(context)
                                movendo = null
                            },
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Text(categoria)
                        }
                    }
                    Spacer(Modifier.height(12.dp))
                    OutlinedTextField(
                        value = nomeNovaCategoria,
                        onValueChange = { nomeNovaCategoria = it },
                        label = {
                            Text(
                                stringResource(
                                    MR.strings.ink_feed_nova_categoria,
                                ),
                            )
                        },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        val destino = nomeNovaCategoria.trim().take(40)
                        AnimeFeed.moverParaCategoria(
                            context,
                            salva.id,
                            destino,
                        )
                        buscas = AnimeFeed.carregar(context)
                        categoriaSelecionada = destino
                        movendo = null
                    },
                    enabled = nomeNovaCategoria.isNotBlank(),
                ) {
                    Text(stringResource(MR.strings.ink_salvar))
                }
            },
            dismissButton = {
                TextButton(onClick = { movendo = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    renomeandoCategoria?.let { categoria ->
        DialogoNomeBuscaFeed(
            titulo = stringResource(MR.strings.action_rename_category),
            nomeInicial = categoria,
            textoConfirmar = stringResource(MR.strings.ink_salvar),
            descricao = null,
            rotulo = stringResource(MR.strings.ink_feed_nome_categoria),
            onSalvar = { novoNome ->
                AnimeFeed.renomearCategoria(
                    context,
                    categoria,
                    novoNome,
                )
                buscas = AnimeFeed.carregar(context)
                categoriaSelecionada = novoNome.trim().take(40)
                renomeandoCategoria = null
            },
            onFechar = { renomeandoCategoria = null },
        )
    }

    excluindoCategoria?.let { categoria ->
        AlertDialog(
            onDismissRequest = { excluindoCategoria = null },
            title = {
                Text(stringResource(MR.strings.ink_excluir_categoria))
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.ink_feed_excluir_categoria_texto,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        AnimeFeed.excluirCategoria(context, categoria)
                        buscas = AnimeFeed.carregar(context)
                        categoriaSelecionada = null
                        excluindoCategoria = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_excluir))
                }
            },
            dismissButton = {
                TextButton(onClick = { excluindoCategoria = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}

// Uma pagina da busca salva na fonte dela, igual a tela da
// fonte: com texto, filtro so de cabecalho/separador sai.
private suspend fun buscarNaFonteFeed(
    carregada: FonteAnimeCarregada,
    salva: BuscaSalvaFeed,
    pagina: Int = 1,
) = when (salva.modo) {
    "popular" -> carregada.fonte.getPopularAnime(pagina)
    "recentes" -> if (carregada.suportaRecentes) {
        carregada.fonte.getLatestUpdates(pagina)
    } else {
        carregada.fonte.getPopularAnime(pagina)
    }
    else -> {
        val lista = runCatching { carregada.fonte.getFilterList() }
            .getOrElse { AnimeFilterList() }
        AnimeFeed.aplicarFiltros(lista, salva.filtrosJson)
        val uteis = if (salva.termo.isNotBlank()) {
            AnimeFilterList(
                lista.filter {
                    it !is AnimeFilter.Header &&
                        it !is AnimeFilter.Separator
                },
            )
        } else {
            lista
        }
        carregada.fonte.getSearchAnime(pagina, salva.termo, uteis)
    }
}

@Composable
private fun GrupoFeed(
    panorama: Boolean,
    arrastar: Modifier,
    onMoverCategoria: () -> Unit,
    salva: BuscaSalvaFeed,
    fonte: FonteAnimeCarregada?,
    resultado: ResultadoFeed?,
    podeLiberar: Boolean,
    onLiberar: () -> Unit,
    onTentarDeNovo: () -> Unit,
    onAbrirFonte: () -> Unit,
    onRenomear: () -> Unit,
    onExcluir: () -> Unit,
    onAbrirAnime: (SAnime) -> Unit,
) {
    var menuAberto by remember { mutableStateOf(false) }
    // INKVERSE pacote 342: conferidas junto,
    // pra nao piscar igual a fonte aberta.
    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = salva.fonteId,
        animes = resultado?.animes ?: emptyList(),
    )
    val urlsBiblioteca = estadoBiblioteca.naBiblioteca
    // INKVERSE pacote 192: ocultar o que ja esta na
    // biblioteca tambem no Feed, igual ao manga.
    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()
    // INKVERSE pacote 207: capas personalizadas do
    // grupo numa consulta so, nao uma por capa.
    val capasPersonalizadas = capasPersonalizadasAnime(
        fonteId = salva.fonteId,
        animes = resultado?.animes ?: emptyList(),
    )
    val animesVisiveis = if (ocultarNaBiblioteca) {
        (resultado?.animes ?: emptyList())
            .filter {
                it.url in estadoBiblioteca.conferidas &&
                    it.url !in urlsBiblioteca
            }
    } else {
        resultado?.animes ?: emptyList()
    }
    val descricao = when (salva.modo) {
        "popular" -> "Popular"
        "recentes" -> "Recentes"
        else -> if (salva.termo.isBlank()) {
            "Filtros salvos"
        } else {
            "\"" + salva.termo + "\"" +
                if (salva.filtrosJson.isNotBlank()) " - com filtros" else ""
        }
    }
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 16.dp, bottom = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.DragHandle,
                contentDescription = stringResource(
                    MR.strings.ink_feed_arrastar_busca,
                ),
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = arrastar.padding(end = 8.dp),
            )
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = salva.nome,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = (fonte?.nome ?: salva.fonteNome) +
                        " - " + descricao +
                        if (fonte?.adulta == true) " - 18+" else "",
                    style = MaterialTheme.typography.bodySmall,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Box {
                IconButton(onClick = { menuAberto = true }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.MoreVert,
                        contentDescription = stringResource(MR.strings.ink_opcoes_da_busca_salva),
                    )
                }
                DropdownMenu(
                    expanded = menuAberto,
                    onDismissRequest = { menuAberto = false },
                ) {
                    if (fonte != null) {
                        DropdownMenuItem(
                            text = { Text(stringResource(MR.strings.ink_abrir_fonte)) },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Newspaper,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuAberto = false
                                onAbrirFonte()
                            },
                        )
                    }
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_renomear)) },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Edit,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onRenomear()
                        },
                    )
                    DropdownMenuItem(
                        text = {
                            Text(
                                stringResource(
                                    MR.strings.ink_feed_mover_categoria,
                                ),
                            )
                        },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.BookmarkAdd,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onMoverCategoria()
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_excluir_do_feed)) },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onExcluir()
                        },
                    )
                }
            }
        }
        when {
            resultado == null || resultado.carregando -> {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                    )
                    Spacer(Modifier.width(10.dp))
                    Text(
                        text = stringResource(MR.strings.ink_buscando_novidades),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            resultado.erro != null -> {
                Text(
                    text = resultado.erro,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
                TextButton(onClick = onTentarDeNovo) {
                    Text(stringResource(MR.strings.ink_tentar_de_novo))
                }
            }
            animesVisiveis.isEmpty() -> {
                Text(
                    text = resultado.aviso
                        ?: if (resultado.animes.isNotEmpty()) {
                            stringResource(
                                MR.strings.ink_todos_ocultos_contagem,
                                resultado.animes.size,
                            )
                        } else {
                            stringResource(
                                MR.strings
                                    .ink_nenhum_anime_nesta_busca_agora,
                            )
                        },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (podeLiberar) {
                    TextButton(onClick = onLiberar) {
                        Text(stringResource(MR.strings.ink_mostrar_mesmo_assim))
                    }
                }
            }
            else -> {
                if (resultado.aviso != null) {
                    Text(
                        text = resultado.aviso,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(bottom = 8.dp),
                    )
                }
                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    items(animesVisiveis, key = { it.url }) { anime ->
                        CapaFeed(
                            panorama = panorama,
                            fonteId = salva.fonteId,
                            capaPersonalizada =
                            capasPersonalizadas[anime.url],
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CapaFeed(
    panorama: Boolean,
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    val capa = capaPersonalizada
        ?: runCatching { anime.thumbnail_url }.getOrNull()
    // INKVERSE pacote 346: panorama so alarga a capa
    // cuja imagem e larga de verdade, igual ao
    // AniZen; capa em pe continua no formato livro.
    var capaLarga by remember(capa, panorama) {
        mutableStateOf(false)
    }
    Box(
        modifier = Modifier
            .width(if (capaLarga) 200.dp else 112.dp)
            .aspectRatio(if (capaLarga) 1.5f else 0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = capaPersonalizada
            ?: runCatching { anime.thumbnail_url }.getOrNull()
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto, nao a URL crua.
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
                onSuccess = { estado ->
                    val tamanho = estado.painter.intrinsicSize
                    capaLarga = panorama &&
                        tamanho.width > tamanho.height
                },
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

// Dialogo de nome da busca salva: usado ao salvar na tela
// da fonte e ao renomear no Feed.
@Composable
fun DialogoNomeBuscaFeed(
    titulo: String,
    nomeInicial: String,
    textoConfirmar: String,
    descricao: String?,
    onSalvar: (String) -> Unit,
    onFechar: () -> Unit,
    rotulo: String? = null,
) {
    var nome by remember(nomeInicial) { mutableStateOf(nomeInicial) }
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(titulo) },
        text = {
            Column {
                if (descricao != null) {
                    Text(
                        text = descricao,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                OutlinedTextField(
                    value = nome,
                    onValueChange = { nome = it },
                    label = {
                        Text(
                            rotulo
                                ?: stringResource(MR.strings.ink_nome_no_feed),
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.BookmarkAdd,
                            contentDescription = null,
                        )
                    },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        },
        confirmButton = {
            TextButton(
                onClick = { onSalvar(nome.trim().take(80)) },
                enabled = nome.isNotBlank(),
            ) {
                Text(textoConfirmar)
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text(stringResource(MR.strings.ink_cancelar))
            }
        },
    )
}
