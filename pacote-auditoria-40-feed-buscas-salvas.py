#!/usr/bin/env python3
# INKVERSE pacote 40 - feed de buscas salvas estilo AniZen:
# salvar a listagem atual da fonte (Popular, Recentes ou
# busca com termo + filtros) com nome editavel, pelo menu da
# tela da fonte ou pelo icone salvar da folha de filtros
# (igual ao AniZen); buscas salvas da fonte viram chips ao
# lado de Popular/Recentes/Filtrar; tela Feed no icone de
# jornal no topo de Navegar -> Animes -> Fontes, ao lado da
# busca global, agrupada por busca salva com capas e titulo
# traduzido, renomear/excluir com confirmacao. Filtros sao
# serializados por nome/tipo/estado (mesmo desenho do
# FilterSerializer do AniZen, Apache 2.0, adaptado com
# org.json manual e limites de indice), guardados em
# SharedPreferences JSON sem tabela nova. Feed atualiza so
# ao abrir a tela ou tocar em atualizar: nada em segundo
# plano, sem WorkManager. Max 3 buscas por vez, timeout de
# 60s por fonte (chamarFonte), teto de 20 capas por busca,
# erro de uma nao trava as outras. Fonte desinstalada,
# oculta ou 18+ mostra aviso em portugues e pode ser
# excluida (oculta/18+ tem "mostrar mesmo assim").
# Idempotente e de estado parcialmente aplicado: edicao ja
# aplicada e reconhecida e pulada; ancora faltando sem a
# edicao aplicada aborta sem escrever nada. Construido
# sobre o pacote 39, sem tocar em AnimeDetailsScreen.kt.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
BROWSE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBrowseTab.kt"
)
FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeSourceScreen.kt"
)
FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeFeed.kt"
)
README = "README.md"

EDICOES = []


def edicao(arquivo, marcador, antigo, novo):
    EDICOES.append((arquivo, marcador, antigo, novo))


# --- Navegar -> Animes -> Fontes: icone e estado do Feed ---
edicao(
    BROWSE,
    "rounded.Newspaper",
    "import mihon.icons.materialsymbols.rounded.Keep\n"
    "import mihon.icons.materialsymbols.rounded.Public",
    "import mihon.icons.materialsymbols.rounded.Keep\n"
    "import mihon.icons.materialsymbols.rounded.Newspaper\n"
    "import mihon.icons.materialsymbols.rounded.Public",
)
edicao(
    BROWSE,
    "var mostrarFeed by mutableStateOf(false)",
    "    var mostrarBuscaGlobal by mutableStateOf(false)",
    "    var mostrarBuscaGlobal by mutableStateOf(false)\n"
    "    // INKVERSE (auditoria 40): feed de buscas salvas.\n"
    "    var mostrarFeed by mutableStateOf(false)",
)
edicao(
    BROWSE,
    'title = "Feed de buscas salvas"',
    """        actions = listOf(
            AppBar.Action(
                title = stringResource(MR.strings.action_global_search),""",
    """        actions = listOf(
            // INKVERSE (auditoria 40): feed de buscas salvas
            // no topo de Fontes, ao lado da busca global. No
            // AniZen o Feed e aba propria; aqui fica neste
            // icone pra nao mexer na barra unica Mangas|Animes
            // nem nas abas Fontes/Extensoes.
            AppBar.Action(
                title = "Feed de buscas salvas",
                icon = MaterialSymbols.Rounded.Newspaper,
                onClick = { estado.mostrarFeed = true },
            ),
            AppBar.Action(
                title = stringResource(MR.strings.action_global_search),""",
)
edicao(
    BROWSE,
    "AnimeFeedContent(",
    """    if (estado.mostrarBuscaGlobal) {
        AnimeBuscaGlobalContent(""",
    """    if (estado.mostrarFeed) {
        AnimeFeedContent(
            estado = estado,
            contentPadding = contentPadding,
        )
        return
    }

    if (estado.mostrarBuscaGlobal) {
        AnimeBuscaGlobalContent(""",
)

# --- Tela da fonte: salvar no Feed + chips das salvas ---
edicao(
    FONTE,
    "rounded.BookmarkAdd",
    "import mihon.icons.materialsymbols.rounded.Close",
    "import mihon.icons.materialsymbols.rounded.BookmarkAdd\n"
    "import mihon.icons.materialsymbols.rounded.Close",
)
edicao(
    FONTE,
    "var mostrarSalvarFeed by remember",
    "    var mostrarCategoriasSelecao by remember { mutableStateOf(false) }",
    "    var mostrarCategoriasSelecao by remember { mutableStateOf(false) }\n"
    "    // INKVERSE (auditoria 40): salvar a listagem atual no\n"
    "    // Feed e chips das buscas ja salvas desta fonte.\n"
    "    var mostrarSalvarFeed by remember { mutableStateOf(false) }\n"
    "    var buscasSalvasFonte by remember {\n"
    "        mutableStateOf(\n"
    "            AnimeFeed.carregar(context)\n"
    "                .filter { it.fonteId == fonteId },\n"
    "        )\n"
    "    }",
)
edicao(
    FONTE,
    "fun salvarNoFeed(nome: String)",
    """    LaunchedEffect(mostrarBusca) {
        if (mostrarBusca) focoBusca.requestFocus()
    }""",
    """    // INKVERSE (auditoria 40): salva a listagem atual no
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
                    (if (termo.isBlank()) {
                        " com os filtros atuais"
                    } else {
                        " buscando \\"" + termo + "\\" com os filtros atuais"
                    }) + " no Feed."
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

    LaunchedEffect(mostrarBusca) {
        if (mostrarBusca) focoBusca.requestFocus()
    }""",
)
edicao(
    FONTE,
    'text = { Text("Salvar no Feed") }',
    """                ) {
                    DropdownMenuItem(
                        text = { Text("Atualizar") },""",
    """                ) {
                    DropdownMenuItem(
                        text = { Text("Salvar no Feed") },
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
                        text = { Text("Atualizar") },""",
)
edicao(
    FONTE,
    "buscasSalvasFonte.forEach { salva ->",
    """            ChipListagemAnime(
                rotulo = "Filtrar",
                icone = MaterialSymbols.Rounded.FilterList,
                selecionado = listagem == ListagemAnime.BUSCA,
                onClick = { abrirFiltros() },
            )
        }""",
    """            ChipListagemAnime(
                rotulo = "Filtrar",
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
        }""",
)
# Icone salvar da folha de filtros: no AniZen ele abre o
# dialogo de salvar a busca (antes aqui ele so filtrava,
# igual ao botao Filtrar do lado).
edicao(
    FONTE,
    '"Salvar busca no Feed"',
    """                    IconButton(
                        onClick = {
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            carregarPagina(proxima = false)
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Save,
                            contentDescription = "Salvar filtros e filtrar",
                        )
                    }""",
    """                    IconButton(
                        onClick = {
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            mostrarSalvarFeed = true
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Save,
                            contentDescription = "Salvar busca no Feed",
                        )
                    }""",
)
edicao(
    FONTE,
    "DialogoNomeBuscaFeed(",
    """        if (mostrarCategoriasSelecao) {
            DialogoCategoriasAnime(""",
    """        if (mostrarSalvarFeed) {
            DialogoNomeBuscaFeed(
                titulo = "Salvar no Feed",
                nomeInicial = AnimeFeed.nomeAutomatico(
                    fonteNome = carregada?.nome,
                    modo = modoAtualFeed(),
                    termo = busca.trim(),
                ),
                textoConfirmar = "Salvar",
                descricao = descricaoSalvarFeed(),
                onSalvar = { nome ->
                    mostrarSalvarFeed = false
                    salvarNoFeed(nome)
                },
                onFechar = { mostrarSalvarFeed = false },
            )
        }

        if (mostrarCategoriasSelecao) {
            DialogoCategoriasAnime(""",
)

# --- README: credito do comportamento de referencia ---
edicao(
    README,
    "o feed de buscas salvas",
    "dos detalhes de anime e da busca global, a migração",
    "dos detalhes de anime, da busca global e do feed de "
    "buscas salvas, a migração",
)


CONTEUDO_FEED = r'''package eu.kanade.tachiyomi.ui.browse.anime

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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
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
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Newspaper
import mihon.icons.materialsymbols.rounded.Refresh
import org.json.JSONArray
import org.json.JSONObject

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
)

object AnimeFeed {

    private const val CHAVE = "feed_buscas_salvas_v1"
    private const val MAXIMO_SALVAS = 50
    private const val MAXIMO_NOME = 80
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
                    .put("filtros", salva.filtrosJson.take(MAXIMO_FILTROS_JSON)),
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
                instalada ou não carregou. Reinstale a extensão " +
                "pra esta busca voltar, ou exclua a busca salva."
        val oculta = "fonte:" + fonte.id in estado.fontesDesativadas ||
            fonte.pacote in estado.fontesDesativadas
        if (oculta && salva.id !in liberadas) {
            return "A fonte " + fonte.nome + " está oculta pelo " +
                "filtro de fontes, então esta busca não rodou."
        }
        if (fonte.adulta && salva.id !in liberadas) {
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
                                    val pagina = chamarFonte {
                                        withContext(Dispatchers.IO) {
                                            buscarNaFonteFeed(
                                                carregada,
                                                salva,
                                            )
                                        }
                                    }
                                    ResultadoFeed(
                                        animes = sanitizarAnimes(
                                            pagina.animes,
                                        ).take(RESULTADOS_POR_BUSCA_FEED),
                                        aviso = if (
                                            salva.modo == "recentes" &&
                                            !carregada.suportaRecentes
                                        ) {
                                            Esta fonte não tem " +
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

    BackHandler { voltar() }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(onClick = { voltar() }) {
                Icon(
                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                    contentDescription = "Voltar",
                )
            }
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = "Feed",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = "Novidades das suas buscas salvas",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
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
                    contentDescription = "Atualizar o Feed",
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
                    text = "Nenhuma busca salva ainda",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = "Abra uma fonte, monte a listagem que " +
                        "você quer acompanhar (Popular, Recentes " +
                        "ou uma busca com filtros) e toque em " +
                        "Salvar no Feed no menu da fonte, ou no " +
                        "ícone de salvar da folha de filtros. " +
                        "As novidades de cada busca salva " +
                        "aparecem aqui.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = { voltar() }) {
                    Text("Ver fontes pra salvar a primeira")
                }
            }
        } else {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = buscas.size.toString() +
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
                        Text("Cancelar")
                    }
                }
            }
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
            ) {
                items(buscas, key = { it.id }) { salva ->
                    val fonte = fonteDe(salva)
                    GrupoFeed(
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
            title = { Text("Excluir busca salva?") },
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
                    Text("Excluir")
                }
            },
            dismissButton = {
                TextButton(onClick = { excluindo = null }) {
                    Text("Cancelar")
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
) = when (salva.modo) {
    "popular" -> carregada.fonte.getPopularAnime(1)
    "recentes" -> if (carregada.suportaRecentes) {
        carregada.fonte.getLatestUpdates(1)
    } else {
        carregada.fonte.getPopularAnime(1)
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
        carregada.fonte.getSearchAnime(1, salva.termo, uteis)
    }
}

@Composable
private fun GrupoFeed(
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
                        contentDescription = "Opções da busca salva",
                    )
                }
                DropdownMenu(
                    expanded = menuAberto,
                    onDismissRequest = { menuAberto = false },
                ) {
                    if (fonte != null) {
                        DropdownMenuItem(
                            text = { Text("Abrir fonte") },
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
                        text = { Text("Renomear") },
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
                        text = { Text("Excluir do Feed") },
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
                        text = "Buscando novidades...",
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
                    Text("Tentar de novo")
                }
            }
            resultado.animes.isEmpty() -> {
                Text(
                    text = resultado.aviso
                        ?: "Nenhum anime nesta busca agora.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (podeLiberar) {
                    TextButton(onClick = onLiberar) {
                        Text("Mostrar mesmo assim")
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
                    items(resultado.animes, key = { it.url }) { anime ->
                        CapaFeed(
                            anime = anime,
                            onClick = { onAbrirAnime(anime) },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CapaFeed(anime: SAnime, onClick: () -> Unit) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .width(112.dp)
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = runCatching { anime.thumbnail_url }.getOrNull()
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
                    label = { Text("Nome no Feed") },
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
                Text("Cancelar")
            }
        },
    )
}
'''


def main():
    textos = {}
    erros = []
    aplicadas = 0
    ja = 0
    for arquivo, marcador, antigo, novo in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                erros.append("arquivo nao encontrado: " + arquivo)
                textos[arquivo] = None
                continue
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if texto is None:
            continue
        if marcador in texto:
            ja += 1
            continue
        if antigo not in texto:
            erros.append(
                "ancora nao encontrada em " + arquivo + ": " + marcador
            )
            continue
        textos[arquivo] = texto.replace(antigo, novo, 1)
        aplicadas += 1
    caminho_feed = RAIZ / FEED
    feed_novo = False
    if caminho_feed.exists():
        atual = caminho_feed.read_text(encoding="utf-8")
        if "auditoria 40" in atual and "object AnimeFeed" in atual:
            ja += 1
        else:
            erros.append(
                "AnimeFeed.kt ja existe sem ser deste pacote; "
                "nada foi sobrescrito"
            )
    else:
        feed_novo = True
    if erros:
        print("Pacote 40 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    if feed_novo:
        caminho_feed.write_text(CONTEUDO_FEED, encoding="utf-8")
        aplicadas += 1
    print(
        "Pacote 40 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
