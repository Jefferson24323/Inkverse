#!/usr/bin/env python3
# INKVERSE pacote 171 - item 59 do PDF de sugestoes, o
# ultimo viavel: busca unica manga+anime. Uma lupa so
# procura nas fontes instaladas de manga e de anime ao
# mesmo tempo (tela nova BuscaUnificada.kt), reaproveitando
# a busca global de manga (fontes habilitadas, fixadas
# primeiro) e a de anime do pacote 163 (18+ lendo
# Configuracoes -> Navegar, ja ativado). Resultado
# agrupado por fonte com selo Manga/Anime, filtro
# Todos/Mangas/Animes, filtro dublado/legendado do lado
# anime e toque abrindo a ficha certa de cada lado.
# Buscas em paralelo com limite compartilhado (4 fontes)
# e erro por fonte sem derrubar o resto. As lupas do
# Navegar (mangas e animes), do Iniciar/atalho e dos
# animes da temporada abrem esta mesma tela; as telas
# antigas continuam pros caminhos especificos (deeplink,
# biblioteca, migracao). Construido sobre o main com
# 11-170, sem desfazer nada. Idempotente e de estado
# parcial: confere tudo antes de escrever; ancora
# ausente ou repetida e arquivo novo diferente abortam
# sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {
    'app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt': 'package eu.kanade.tachiyomi.ui.browse\n\nimport android.content.Context\nimport androidx.activity.compose.BackHandler\nimport androidx.compose.foundation.background\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.aspectRatio\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.foundation.layout.width\nimport androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.LazyRow\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.foundation.text.KeyboardActions\nimport androidx.compose.foundation.text.KeyboardOptions\nimport androidx.compose.material3.Button\nimport androidx.compose.material3.ButtonDefaults\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.FilterChip\nimport androidx.compose.material3.Icon\nimport androidx.compose.material3.IconButton\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Surface\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.DisposableEffect\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableIntStateOf\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.alpha\nimport androidx.compose.ui.draw.clip\nimport androidx.compose.ui.focus.FocusRequester\nimport androidx.compose.ui.focus.focusRequester\nimport androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.text.input.ImeAction\nimport androidx.compose.ui.text.style.TextOverflow\nimport androidx.compose.ui.unit.dp\nimport coil3.compose.AsyncImage\nimport eu.kanade.tachiyomi.animesource.model.AnimeFilter\nimport eu.kanade.tachiyomi.animesource.model.AnimeFilterList\nimport eu.kanade.tachiyomi.animesource.model.SAnime\nimport eu.kanade.tachiyomi.source.Source\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\nimport eu.kanade.tachiyomi.ui.browse.anime.FiltroAudioAnime\nimport eu.kanade.tachiyomi.ui.browse.anime.FonteAnimeCarregada\nimport eu.kanade.tachiyomi.ui.browse.anime.SeloNaBibliotecaAnime\nimport eu.kanade.tachiyomi.ui.browse.anime.chamarFonte\nimport eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte\nimport eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo\nimport eu.kanade.tachiyomi.ui.browse.anime.sanitizarAnimes\nimport eu.kanade.tachiyomi.util.BuscaAnimePreferencias\nimport eu.kanade.tachiyomi.util.TraducaoAutomatica\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.Job\nimport kotlinx.coroutines.async\nimport kotlinx.coroutines.awaitAll\nimport kotlinx.coroutines.coroutineScope\nimport kotlinx.coroutines.launch\nimport kotlinx.coroutines.sync.Semaphore\nimport kotlinx.coroutines.sync.withPermit\nimport kotlinx.coroutines.withContext\nimport kotlinx.coroutines.withTimeoutOrNull\nimport mihon.app.di.appGraph\nimport mihon.core.navigation.AnimeDetailsRoute\nimport mihon.core.navigation.AnimeSourceRoute\nimport mihon.core.navigation.BrowseSourceRoute\nimport mihon.core.navigation.LocalNavigator\nimport mihon.core.navigation.MangaRoute\nimport mihon.domain.manga.model.toDomainManga\nimport mihon.icons.materialsymbols.MaterialSymbols\nimport mihon.icons.materialsymbols.automirroredrounded.ArrowBack\nimport mihon.icons.materialsymbols.rounded.Close\nimport mihon.icons.materialsymbols.rounded.Search\nimport tachiyomi.domain.manga.model.Manga\nimport tachiyomi.domain.source.model.legacyLang\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.components.material.Scaffold\nimport tachiyomi.presentation.core.i18n.stringResource\nimport tachiyomi.source.local.isLocal\n\n// INKVERSE pacote 171 (item 59 do PDF): busca unica\n// manga+anime. E a mesma lupa de sempre, ampliada: um\n// texto so procura nas fontes instaladas de manga e de\n// anime ao mesmo tempo, reaproveitando a busca global de\n// manga (fontes habilitadas, fixadas primeiro) e a de\n// anime (pacote 163, 18+ lendo Configuracoes -> Navegar,\n// ja ativado). Resultado agrupado por fonte com selo\n// Manga/Anime, filtro Todos/Mangas/Animes e o filtro\n// dublado/legendado do lado anime. Tocar abre a ficha\n// certa de cada lado. Buscas em paralelo com limite\n// compartilhado e erro por fonte sem derrubar o resto;\n// as telas antigas continuam existindo pros caminhos\n// especificos (deeplink, biblioteca, migracao).\n\nprivate const val MIDIA_TODOS = -1\nprivate const val MIDIA_MANGA = 0\nprivate const val MIDIA_ANIME = 1\n\n// No maximo 4 fontes buscando ao mesmo tempo somando os\n// dois lados, igual a busca global de anime.\nprivate const val FONTES_AO_MESMO_TEMPO_UNIFICADA = 4\n\n// Teto por fonte na fileira de capas; o resto fica na\n// fonte, pelo botao "Abrir fonte" do grupo.\nprivate const val RESULTADOS_POR_FONTE_UNIFICADA = 30\n\nprivate data class ItemBuscaUnificada(\n    val titulo: String,\n    val capa: String?,\n    val url: String,\n    val naBiblioteca: Boolean,\n    val manga: Manga? = null,\n    val anime: SAnime? = null,\n)\n\nprivate data class ResultadoBuscaUnificada(\n    val midia: Int,\n    val fonteId: Long,\n    val nome: String,\n    val idioma: String,\n    val adulta: Boolean = false,\n    val itens: List<ItemBuscaUnificada> = emptyList(),\n    val erro: String? = null,\n    val carregando: Boolean = true,\n    val ocultosAudio: Int = 0,\n)\n\n@Composable\nfun BuscaUnificadaScreen(\n    termoInicial: String = "",\n    midiaInicial: Int = MIDIA_TODOS,\n) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n    val escopo = rememberCoroutineScope()\n    val focoBusca = remember { FocusRequester() }\n\n    var busca by remember { mutableStateOf(termoInicial) }\n    var termoBuscado by remember { mutableStateOf("") }\n    var midia by remember { mutableIntStateOf(midiaInicial) }\n    val incluirAdultas = remember {\n        BuscaAnimePreferencias.incluirFontes18(context)\n    }\n    var filtroAudio by remember {\n        mutableIntStateOf(FiltroAudioAnime.ler(context))\n    }\n    var resultados by remember {\n        mutableStateOf<List<ResultadoBuscaUnificada>>(emptyList())\n    }\n    var buscando by remember { mutableStateOf(false) }\n    var carregandoFontes by remember { mutableStateOf(true) }\n    var totalFontes by remember { mutableIntStateOf(0) }\n    var tarefa by remember { mutableStateOf<Job?>(null) }\n    var geracao by remember { mutableIntStateOf(0) }\n\n    fun fontesManga(): List<Source> {\n        val preferencias = context.appGraph.sourcePreferences\n        val idiomas = preferencias.enabledLanguages.get()\n        val desativadas = preferencias.disabledSources.get()\n        val fixadas = preferencias.pinnedSources.get()\n        return context.appGraph.sourceManager.getAll()\n            .filter { fonte ->\n                (fonte.legacyLang in idiomas || fonte.isLocal()) &&\n                    "${fonte.id}" !in desativadas\n            }\n            .sortedWith(\n                compareBy(\n                    { "${it.id}" !in fixadas },\n                    { "${it.name.lowercase()} (${it.legacyLang})" },\n                ),\n            )\n    }\n\n    fun fontesAnime(): List<FonteAnimeCarregada> {\n        val desativadas = context\n            .getSharedPreferences(AnimeFontes.PREFS_ANIME, Context.MODE_PRIVATE)\n            .getStringSet("fontes_desativadas", emptySet())\n            .orEmpty()\n        return AnimeFontes.fontes.filter { carregada ->\n            "fonte:" + carregada.id !in desativadas &&\n                carregada.pacote !in desativadas &&\n                (incluirAdultas || !carregada.adulta)\n        }\n    }\n\n    fun executarBusca(textoAlvo: String) {\n        val texto = textoAlvo.trim()\n        if (texto.isBlank()) return\n        geracao++\n        val minhaGeracao = geracao\n        tarefa?.cancel()\n        termoBuscado = texto\n        val mangas = fontesManga()\n        val animes = fontesAnime()\n        val iniciais = mangas.map { fonte ->\n            ResultadoBuscaUnificada(\n                midia = MIDIA_MANGA,\n                fonteId = fonte.id,\n                nome = fonte.name,\n                idioma = fonte.legacyLang,\n            )\n        } + animes.map { carregada ->\n            ResultadoBuscaUnificada(\n                midia = MIDIA_ANIME,\n                fonteId = carregada.id,\n                nome = carregada.nome,\n                idioma = carregada.idioma,\n                adulta = carregada.adulta,\n            )\n        }\n        resultados = iniciais\n        buscando = iniciais.isNotEmpty()\n        if (iniciais.isEmpty()) return\n\n        fun publicar(resultado: ResultadoBuscaUnificada) {\n            if (minhaGeracao != geracao) return\n            resultados = resultados.map { atual ->\n                if (atual.midia == resultado.midia &&\n                    atual.fonteId == resultado.fonteId\n                ) {\n                    resultado\n                } else {\n                    atual\n                }\n            }\n        }\n\n        tarefa = escopo.launch {\n            try {\n                val permissoes = Semaphore(FONTES_AO_MESMO_TEMPO_UNIFICADA)\n                coroutineScope {\n                    val buscasManga = mangas.map { fonte ->\n                        async {\n                            permissoes.withPermit {\n                                publicar(buscarNaFonteManga(context, fonte, texto))\n                            }\n                        }\n                    }\n                    val buscasAnime = animes.map { carregada ->\n                        async {\n                            permissoes.withPermit {\n                                publicar(buscarNaFonteAnime(context, carregada, texto))\n                            }\n                        }\n                    }\n                    (buscasManga + buscasAnime).awaitAll()\n                }\n            } catch (e: CancellationException) {\n                throw e\n            } finally {\n                if (minhaGeracao == geracao) {\n                    buscando = false\n                }\n            }\n        }\n    }\n\n    LaunchedEffect(Unit) {\n        focoBusca.requestFocus()\n        if (AnimeFontes.fontes.isEmpty()) {\n            AnimeFontes.carregar(context)\n        }\n        totalFontes = fontesManga().size + fontesAnime().size\n        carregandoFontes = false\n        if (termoInicial.isNotBlank()) {\n            executarBusca(termoInicial)\n        }\n    }\n\n    DisposableEffect(Unit) {\n        onDispose { tarefa?.cancel() }\n    }\n\n    BackHandler {\n        tarefa?.cancel()\n        navigator.pop()\n    }\n\n    val resultadosFiltrados = remember(resultados, midia, filtroAudio) {\n        resultados\n            .filter { midia == MIDIA_TODOS || it.midia == midia }\n            .map { resultado ->\n                if (resultado.midia != MIDIA_ANIME ||\n                    filtroAudio == FiltroAudioAnime.TODOS\n                ) {\n                    resultado\n                } else {\n                    val visiveis = resultado.itens.filter { item ->\n                        FiltroAudioAnime.corresponde(\n                            filtroAudio,\n                            item.titulo,\n                            item.anime?.genre,\n                        )\n                    }\n                    resultado.copy(\n                        itens = visiveis,\n                        ocultosAudio = resultado.itens.size - visiveis.size,\n                    )\n                }\n            }\n    }\n    val prontas = resultados.count { !it.carregando }\n    val comResultado = resultadosFiltrados.count { it.itens.isNotEmpty() }\n\n    Scaffold { contentPadding ->\n        Column(\n            modifier = Modifier\n                .fillMaxSize()\n                .padding(top = contentPadding.calculateTopPadding())\n                .padding(horizontal = 16.dp),\n        ) {\n            Row(\n                modifier = Modifier.fillMaxWidth(),\n                verticalAlignment = Alignment.CenterVertically,\n            ) {\n                IconButton(\n                    onClick = {\n                        tarefa?.cancel()\n                        navigator.pop()\n                    },\n                ) {\n                    Icon(\n                        imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,\n                        contentDescription = stringResource(MR.strings.ink_voltar),\n                    )\n                }\n                Column(modifier = Modifier.weight(1f)) {\n                    Text(\n                        text = stringResource(MR.strings.ink_busca_unica),\n                        style = MaterialTheme.typography.titleLarge,\n                        fontWeight = FontWeight.Bold,\n                        color = MaterialTheme.colorScheme.onSurface,\n                    )\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_em_todas_fontes_manga_anime,\n                        ),\n                        style = MaterialTheme.typography.bodySmall,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n            }\n            Spacer(Modifier.height(8.dp))\n            Row(verticalAlignment = Alignment.CenterVertically) {\n                OutlinedTextField(\n                    value = busca,\n                    onValueChange = { busca = it },\n                    placeholder = {\n                        Text(stringResource(MR.strings.ink_nome_da_obra))\n                    },\n                    leadingIcon = {\n                        Icon(\n                            imageVector = MaterialSymbols.Rounded.Search,\n                            contentDescription = null,\n                        )\n                    },\n                    trailingIcon = if (busca.isNotEmpty()) {\n                        {\n                            IconButton(onClick = { busca = "" }) {\n                                Icon(\n                                    imageVector = MaterialSymbols.Rounded.Close,\n                                    contentDescription = stringResource(\n                                        MR.strings.ink_limpar,\n                                    ),\n                                )\n                            }\n                        }\n                    } else {\n                        null\n                    },\n                    singleLine = true,\n                    shape = RoundedCornerShape(50),\n                    keyboardOptions = KeyboardOptions(\n                        imeAction = ImeAction.Search,\n                    ),\n                    keyboardActions = KeyboardActions(\n                        onSearch = { executarBusca(busca) },\n                    ),\n                    modifier = Modifier\n                        .weight(1f)\n                        .focusRequester(focoBusca),\n                )\n                Spacer(Modifier.width(8.dp))\n                Button(\n                    onClick = { executarBusca(busca) },\n                    shape = RoundedCornerShape(50),\n                    colors = ButtonDefaults.buttonColors(\n                        containerColor = Color.Transparent,\n                    ),\n                    modifier = Modifier.background(\n                        brush = Brush.horizontalGradient(\n                            listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),\n                        ),\n                        shape = RoundedCornerShape(50),\n                    ),\n                ) {\n                    Text(\n                        text = stringResource(MR.strings.ink_buscar),\n                        color = Color.White,\n                    )\n                }\n            }\n            Row(\n                horizontalArrangement = Arrangement.spacedBy(8.dp),\n                modifier = Modifier.padding(top = 4.dp),\n            ) {\n                listOf(\n                    MIDIA_TODOS to MR.strings.ink_todos,\n                    MIDIA_MANGA to MR.strings.ink_mangas,\n                    MIDIA_ANIME to MR.strings.ink_animes,\n                ).forEach { (valor, rotulo) ->\n                    FilterChip(\n                        selected = midia == valor,\n                        onClick = { midia = valor },\n                        label = { Text(stringResource(rotulo)) },\n                    )\n                }\n            }\n            if (midia != MIDIA_MANGA) {\n                Row(\n                    horizontalArrangement = Arrangement.spacedBy(8.dp),\n                ) {\n                    listOf(\n                        MR.strings.ink_todos,\n                        MR.strings.ink_dublado,\n                        MR.strings.ink_legendado,\n                    ).forEachIndexed { indice, rotulo ->\n                        FilterChip(\n                            selected = filtroAudio == indice,\n                            onClick = {\n                                filtroAudio = indice\n                                FiltroAudioAnime.salvar(context, indice)\n                            },\n                            label = { Text(stringResource(rotulo)) },\n                        )\n                    }\n                }\n                Text(\n                    text = stringResource(\n                        MR.strings.ink_filtro_audio_explicacao,\n                    ),\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    modifier = Modifier.padding(top = 4.dp),\n                )\n            }\n            when {\n                carregandoFontes -> {\n                    Spacer(Modifier.height(16.dp))\n                    Row(verticalAlignment = Alignment.CenterVertically) {\n                        CircularProgressIndicator(\n                            modifier = Modifier.size(20.dp),\n                        )\n                        Spacer(Modifier.width(12.dp))\n                        Text(\n                            text = stringResource(\n                                MR.strings.ink_carregando_fontes_instaladas,\n                            ),\n                            style = MaterialTheme.typography.bodyMedium,\n                            color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        )\n                    }\n                }\n                totalFontes == 0 -> {\n                    Spacer(Modifier.height(16.dp))\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_nenhuma_fonte_instalada_buscar,\n                        ),\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n                termoBuscado.isBlank() -> {\n                    Spacer(Modifier.height(16.dp))\n                    Text(\n                        text = "Digite o nome e toque em Buscar: o " +\n                            "INKVERSE procura em " +\n                            totalFontes.toString() +\n                            " fonte(s) de mangá e anime ao mesmo " +\n                            "tempo e agrupa o resultado por fonte, " +\n                            "com selo Mangá ou Anime. Fonte oculta " +\n                            "pelo filtro de fontes fica de fora.",\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n                resultados.isEmpty() -> {\n                    Spacer(Modifier.height(16.dp))\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_nenhuma_fonte_entrou_nesta_busca,\n                        ),\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n                else -> {\n                    Spacer(Modifier.height(4.dp))\n                    Row(verticalAlignment = Alignment.CenterVertically) {\n                        Text(\n                            text = if (buscando) {\n                                "Buscando \\"" + termoBuscado + "\\" em " +\n                                    resultados.size.toString() +\n                                    " fonte(s)... " + prontas.toString() +\n                                    " pronta(s)"\n                            } else {\n                                "\\"" + termoBuscado + "\\": resultado em " +\n                                    comResultado.toString() + " de " +\n                                    resultadosFiltrados.size.toString() +\n                                    " fonte(s)"\n                            },\n                            style = MaterialTheme.typography.bodySmall,\n                            color = MaterialTheme.colorScheme.onSurfaceVariant,\n                            modifier = Modifier.weight(1f),\n                        )\n                        if (buscando) {\n                            TextButton(\n                                onClick = {\n                                    geracao++\n                                    tarefa?.cancel()\n                                    buscando = false\n                                    resultados = resultados.map {\n                                        if (it.carregando) {\n                                            it.copy(\n                                                carregando = false,\n                                                erro = "Busca cancelada.",\n                                            )\n                                        } else {\n                                            it\n                                        }\n                                    }\n                                },\n                            ) {\n                                Text(stringResource(MR.strings.ink_cancelar))\n                            }\n                        }\n                    }\n                    LazyColumn(\n                        modifier = Modifier.fillMaxSize(),\n                        contentPadding = PaddingValues(\n                            bottom = contentPadding\n                                .calculateBottomPadding() + 16.dp,\n                        ),\n                    ) {\n                        items(\n                            resultadosFiltrados,\n                            key = { it.midia.toString() + ":" + it.fonteId },\n                        ) { resultado ->\n                            GrupoBuscaUnificada(\n                                resultado = resultado,\n                                onAbrirFonte = {\n                                    if (resultado.midia == MIDIA_MANGA) {\n                                        navigator.push(\n                                            BrowseSourceRoute(\n                                                resultado.fonteId,\n                                                termoBuscado,\n                                            ),\n                                        )\n                                    } else {\n                                        if (!modoAnonimoAtivo(context)) {\n                                            AnimeFontes.registrarUltimaFonte(\n                                                context,\n                                                resultado.fonteId,\n                                            )\n                                        }\n                                        navigator.push(\n                                            AnimeSourceRoute(resultado.fonteId),\n                                        )\n                                    }\n                                },\n                                onAbrirItem = { item ->\n                                    val manga = item.manga\n                                    val anime = item.anime\n                                    if (manga != null) {\n                                        navigator.push(\n                                            MangaRoute(manga.id, true),\n                                        )\n                                    } else if (anime != null) {\n                                        AnimeFontes.lembrarAnime(\n                                            resultado.fonteId,\n                                            anime,\n                                        )\n                                        navigator.push(\n                                            AnimeDetailsRoute(\n                                                resultado.fonteId,\n                                                anime.url,\n                                            ),\n                                        )\n                                    }\n                                },\n                            )\n                        }\n                    }\n                }\n            }\n        }\n    }\n}\n\nprivate suspend fun buscarNaFonteManga(\n    context: Context,\n    fonte: Source,\n    texto: String,\n): ResultadoBuscaUnificada {\n    val base = ResultadoBuscaUnificada(\n        midia = MIDIA_MANGA,\n        fonteId = fonte.id,\n        nome = fonte.name,\n        idioma = fonte.legacyLang,\n    )\n    return try {\n        val pagina = withTimeoutOrNull(60_000) {\n            withContext(Dispatchers.IO) {\n                fonte.getSearchManga(1, texto, fonte.getFilterList())\n            }\n        } ?: return base.copy(\n            erro = "A fonte demorou demais pra responder.",\n            carregando = false,\n        )\n        val obras = pagina.mangas\n            .map { it.toDomainManga(fonte.id) }\n            .distinctBy { it.url }\n            .take(RESULTADOS_POR_FONTE_UNIFICADA)\n        val locais = withContext(Dispatchers.IO) {\n            context.appGraph.networkToLocalManga(obras)\n        }\n        base.copy(\n            itens = locais.map { manga ->\n                ItemBuscaUnificada(\n                    titulo = manga.title,\n                    capa = manga.thumbnailUrl,\n                    url = manga.url,\n                    naBiblioteca = manga.favoriteAt != null,\n                    manga = manga,\n                )\n            },\n            carregando = false,\n        )\n    } catch (e: CancellationException) {\n        throw e\n    } catch (e: Throwable) {\n        base.copy(\n            erro = (e.message ?: "Erro ao buscar nesta fonte.")\n                .substringBefore("\\n"),\n            carregando = false,\n        )\n    }\n}\n\nprivate suspend fun buscarNaFonteAnime(\n    context: Context,\n    carregada: FonteAnimeCarregada,\n    texto: String,\n): ResultadoBuscaUnificada {\n    val base = ResultadoBuscaUnificada(\n        midia = MIDIA_ANIME,\n        fonteId = carregada.id,\n        nome = carregada.nome,\n        idioma = carregada.idioma,\n        adulta = carregada.adulta,\n    )\n    return try {\n        val pagina = chamarFonte {\n            withContext(Dispatchers.IO) {\n                val fonte = carregada.fonte\n                val filtros = try {\n                    fonte.getFilterList()\n                } catch (e: Throwable) {\n                    AnimeFilterList()\n                }\n                val uteis = AnimeFilterList(\n                    filtros.filter {\n                        it !is AnimeFilter.Header &&\n                            it !is AnimeFilter.Separator\n                    },\n                )\n                fonte.getSearchAnime(1, texto, uteis)\n            }\n        }\n        val animes = sanitizarAnimes(pagina.animes)\n            .take(RESULTADOS_POR_FONTE_UNIFICADA)\n        val naBiblioteca = try {\n            AnimeBanco.urlsNaBiblioteca(\n                context,\n                carregada.id,\n                animes.map { it.url },\n            )\n        } catch (e: CancellationException) {\n            throw e\n        } catch (e: Throwable) {\n            emptySet()\n        }\n        base.copy(\n            itens = animes.map { anime ->\n                ItemBuscaUnificada(\n                    titulo = anime.title,\n                    capa = anime.thumbnail_url,\n                    url = anime.url,\n                    naBiblioteca = anime.url in naBiblioteca,\n                    anime = anime,\n                )\n            },\n            carregando = false,\n        )\n    } catch (e: CancellationException) {\n        throw e\n    } catch (e: Throwable) {\n        base.copy(\n            erro = mensagemErroFonte(e).substringBefore("\\n"),\n            carregando = false,\n        )\n    }\n}\n\n@Composable\nprivate fun GrupoBuscaUnificada(\n    resultado: ResultadoBuscaUnificada,\n    onAbrirFonte: () -> Unit,\n    onAbrirItem: (ItemBuscaUnificada) -> Unit,\n) {\n    Column(modifier = Modifier.fillMaxWidth()) {\n        Row(\n            modifier = Modifier\n                .fillMaxWidth()\n                .padding(top = 16.dp, bottom = 8.dp),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            Column(modifier = Modifier.weight(1f)) {\n                Row(verticalAlignment = Alignment.CenterVertically) {\n                    Text(\n                        text = resultado.nome,\n                        style = MaterialTheme.typography.titleMedium,\n                        fontWeight = FontWeight.SemiBold,\n                        maxLines = 1,\n                        overflow = TextOverflow.Ellipsis,\n                        color = MaterialTheme.colorScheme.onSurface,\n                        modifier = Modifier.weight(1f, fill = false),\n                    )\n                    Spacer(Modifier.width(8.dp))\n                    SeloMidiaBuscaUnificada(resultado.midia)\n                }\n                Text(\n                    text = rotuloIdiomaBuscaUnificada(resultado.idioma) +\n                        if (resultado.adulta) " \\u2022 18+" else "",\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            TextButton(onClick = onAbrirFonte) {\n                Text(stringResource(MR.strings.ink_abrir_fonte))\n            }\n        }\n        when {\n            resultado.carregando -> {\n                Row(verticalAlignment = Alignment.CenterVertically) {\n                    CircularProgressIndicator(\n                        modifier = Modifier.size(18.dp),\n                    )\n                    Spacer(Modifier.width(10.dp))\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_buscando_nesta_fonte,\n                        ),\n                        style = MaterialTheme.typography.bodySmall,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n            }\n            resultado.erro != null -> {\n                Text(\n                    text = resultado.erro,\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.error,\n                )\n            }\n            resultado.itens.isEmpty() -> {\n                Text(\n                    text = stringResource(\n                        if (resultado.ocultosAudio > 0) {\n                            MR.strings.ink_nada_audio_nesta_fonte\n                        } else {\n                            MR.strings.ink_nenhum_resultado_nesta_fonte\n                        },\n                    ),\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            else -> {\n                LazyRow(\n                    horizontalArrangement = Arrangement.spacedBy(8.dp),\n                ) {\n                    items(\n                        resultado.itens,\n                        key = { it.url },\n                    ) { item ->\n                        CapaBuscaUnificada(\n                            midia = resultado.midia,\n                            item = item,\n                            onClick = { onAbrirItem(item) },\n                        )\n                    }\n                }\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun SeloMidiaBuscaUnificada(midia: Int) {\n    Surface(\n        shape = RoundedCornerShape(50),\n        color = if (midia == MIDIA_ANIME) {\n            MaterialTheme.colorScheme.primaryContainer\n        } else {\n            MaterialTheme.colorScheme.secondaryContainer\n        },\n    ) {\n        Text(\n            text = stringResource(\n                if (midia == MIDIA_ANIME) {\n                    MR.strings.ink_anime\n                } else {\n                    MR.strings.ink_manga\n                },\n            ),\n            style = MaterialTheme.typography.labelSmall,\n            fontWeight = FontWeight.Bold,\n            color = if (midia == MIDIA_ANIME) {\n                MaterialTheme.colorScheme.onPrimaryContainer\n            } else {\n                MaterialTheme.colorScheme.onSecondaryContainer\n            },\n            modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp),\n        )\n    }\n}\n\n@Composable\nprivate fun CapaBuscaUnificada(\n    midia: Int,\n    item: ItemBuscaUnificada,\n    onClick: () -> Unit,\n) {\n    val degradeTitulo = Brush.verticalGradient(\n        colors = listOf(\n            Color.Transparent,\n            Color.Black.copy(alpha = 0.85f),\n        ),\n    )\n    Box(\n        modifier = Modifier\n            .width(96.dp)\n            .aspectRatio(0.68f)\n            .clip(RoundedCornerShape(14.dp))\n            .background(MaterialTheme.colorScheme.surfaceVariant)\n            .clickable(onClick = onClick),\n        contentAlignment = Alignment.Center,\n    ) {\n        if (!item.capa.isNullOrBlank()) {\n            AsyncImage(\n                model = item.capa,\n                contentDescription = item.titulo,\n                contentScale = ContentScale.Crop,\n                modifier = Modifier\n                    .fillMaxSize()\n                    .alpha(if (item.naBiblioteca) 0.34f else 1f),\n            )\n        } else {\n            Text(\n                text = item.titulo.take(1).uppercase(),\n                style = MaterialTheme.typography.headlineLarge,\n                fontWeight = FontWeight.Bold,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n        }\n        Box(\n            modifier = Modifier\n                .fillMaxWidth()\n                .height(64.dp)\n                .align(Alignment.BottomCenter)\n                .background(degradeTitulo),\n        )\n        Text(\n            text = TraducaoAutomatica.textoTraduzido(item.titulo),\n            style = MaterialTheme.typography.bodySmall,\n            fontWeight = FontWeight.Bold,\n            color = Color.White,\n            maxLines = 2,\n            overflow = TextOverflow.Ellipsis,\n            modifier = Modifier\n                .align(Alignment.BottomStart)\n                .padding(horizontal = 8.dp, vertical = 8.dp),\n        )\n        Box(\n            modifier = Modifier\n                .align(Alignment.TopEnd)\n                .padding(6.dp),\n        ) {\n            SeloMidiaBuscaUnificada(midia)\n        }\n        if (item.naBiblioteca && midia == MIDIA_ANIME) {\n            SeloNaBibliotecaAnime(\n                modifier = Modifier.align(Alignment.TopStart),\n            )\n        }\n    }\n}\n\nprivate fun rotuloIdiomaBuscaUnificada(idioma: String): String =\n    when (idioma) {\n        "all" -> "Múltiplos"\n        "pt-BR", "pt" -> "Português"\n        "en" -> "Inglês"\n        "es" -> "Espanhol"\n        "ja" -> "Japonês"\n        "ko" -> "Coreano"\n        "zh" -> "Chinês"\n        "" -> "Idioma da fonte"\n        else -> idioma.uppercase()\n    }\n',
}

EDITS = [
    # Rota nova da busca unica, ao lado da de anime.
    (
        "core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt",
        "@Serializable\ndata class AnimeGlobalSearchRoute(\n"
        "    val searchQuery: String = \"\",\n"
        ") : NavKey\n",
        "@Serializable\ndata class AnimeGlobalSearchRoute(\n"
        "    val searchQuery: String = \"\",\n"
        ") : NavKey\n"
        "\n"
        "// INKVERSE pacote 171 (item 59 do PDF): busca unica\n"
        "// manga+anime, a mesma lupa ampliada. midia: -1 todos,\n"
        "// 0 so mangas, 1 so animes (filtro inicial da tela).\n"
        "@Serializable\n"
        "data class BuscaUnificadaRoute(\n"
        "    val searchQuery: String = \"\",\n"
        "    val midia: Int = -1,\n"
        ") : NavKey\n",
        1,
    ),
    # Entrada da tela no grafo de navegacao.
    (
        "app/src/main/java/mihon/core/navigation/AppNavGraph.kt",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeBuscaGlobalScreen\n",
        "import eu.kanade.tachiyomi.ui.browse.BuscaUnificadaScreen\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeBuscaGlobalScreen\n",
        1,
    ),
    (
        "app/src/main/java/mihon/core/navigation/AppNavGraph.kt",
        "    entry<AnimeGlobalSearchRoute> { route ->\n"
        "        AnimeBuscaGlobalScreen(route.searchQuery)\n"
        "    }\n",
        "    entry<AnimeGlobalSearchRoute> { route ->\n"
        "        AnimeBuscaGlobalScreen(route.searchQuery)\n"
        "    }\n"
        "    entry<BuscaUnificadaRoute> { route ->\n"
        "        BuscaUnificadaScreen(route.searchQuery, route.midia)\n"
        "    }\n",
        1,
    ),
    # Lupa de Fontes (mangas) abre a busca unica em Mangas.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/source/SourcesTab.kt",
        "import mihon.core.navigation.GlobalSearchRoute\n",
        "import mihon.core.navigation.BuscaUnificadaRoute\n",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/source/SourcesTab.kt",
        "onClick = { navigator.push(GlobalSearchRoute()) },",
        "onClick = { navigator.push(BuscaUnificadaRoute(midia = 0)) },",
        1,
    ),
    # Reselecionar Navegar abre a busca unica em Tudo.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt",
        "import mihon.core.navigation.GlobalSearchRoute\n",
        "import mihon.core.navigation.BuscaUnificadaRoute\n",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt",
        "navigator.push(GlobalSearchRoute())",
        "navigator.push(BuscaUnificadaRoute())",
        1,
    ),
    # Lupa de Fontes (animes) abre a busca unica em Animes.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt",
        "import mihon.core.navigation.AnimeGlobalSearchRoute\n",
        "import mihon.core.navigation.BuscaUnificadaRoute\n",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt",
        "onClick = { navigator.push(AnimeGlobalSearchRoute()) },",
        "onClick = { navigator.push(BuscaUnificadaRoute(midia = 1)) },",
        1,
    ),
    # Atalho do icone (buscar anime) abre a mesma tela.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt",
        "import mihon.core.navigation.AnimeGlobalSearchRoute\n",
        "import mihon.core.navigation.BuscaUnificadaRoute\n",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt",
        "navigator.push(AnimeGlobalSearchRoute())",
        "navigator.push(BuscaUnificadaRoute(midia = 1))",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt",
        "navigator.push(AnimeGlobalSearchRoute(it.titulo))",
        "navigator.push(BuscaUnificadaRoute(it.titulo, 1))",
        1,
    ),
    # Animes da temporada: mesma busca, ja em Animes.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        "import mihon.core.navigation.AnimeGlobalSearchRoute\n",
        "import mihon.core.navigation.BuscaUnificadaRoute\n",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        "AnimeGlobalSearchRoute(titulo),",
        "BuscaUnificadaRoute(titulo, 1),",
        1,
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        "navigator.push(AnimeGlobalSearchRoute(titulo))",
        "navigator.push(BuscaUnificadaRoute(titulo, 1))",
        1,
    ),
]

STRINGS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        ("ink_busca_unica", "Unified search"),
        (
            "ink_em_todas_fontes_manga_anime",
            "Across all installed manga and anime sources",
        ),
        ("ink_nome_da_obra", "Title name"),
        (
            "ink_nenhuma_fonte_instalada_buscar",
            "No manga or anime source installed to search. " +
            "Install one in Browse -> Extensions.",
        ),
        ("ink_manga", "Manga"),
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        ("ink_busca_unica", "Busca única"),
        (
            "ink_em_todas_fontes_manga_anime",
            "Em todas as fontes de mangá e anime instaladas",
        ),
        ("ink_nome_da_obra", "Nome da obra"),
        (
            "ink_nenhuma_fonte_instalada_buscar",
            "Nenhuma fonte de mangá ou anime instalada pra " +
            "buscar. Instale uma em Navegar -> Extensões.",
        ),
        ("ink_manga", "Mangá"),
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        ("ink_busca_unica", "Busca única"),
        (
            "ink_em_todas_fontes_manga_anime",
            "Em todas as fontes de mangá e anime instaladas",
        ),
        ("ink_nome_da_obra", "Nome da obra"),
        (
            "ink_nenhuma_fonte_instalada_buscar",
            "Nenhuma fonte de mangá ou anime instalada pra " +
            "buscar. Instale uma em Navegar -> Extensões.",
        ),
        ("ink_manga", "Mangá"),
    ],
}

CHANGELOG_SECAO = (
    "\n## INKVERSE pacote 171 \u2014 busca \u00fanica mang\u00e1+anime "
    "(item 59 do PDF)\n\n"
    "- A lupa virou busca \u00fanica: um texto s\u00f3 procura nas fontes "
    "instaladas de mang\u00e1 e de anime ao mesmo tempo, com resultado "
    "agrupado por fonte, selo Mang\u00e1/Anime, filtro Todos/Mang\u00e1s/"
    "Animes e o filtro dublado/legendado do lado anime. Tocar abre a "
    "ficha certa de cada lado. As lupas do Navegar, o atalho do \u00edcone "
    "e os animes da temporada abrem esta mesma tela, j\u00e1 no filtro do "
    "lado de onde voc\u00ea veio. Com isso acabam os itens vi\u00e1veis do "
    "PDF de sugest\u00f5es.\n"
)


def main() -> int:
    # O pacote 170 precisa ter aplicado antes (os dois
    # rodam em ordem alfabetica na mesma rodada).
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("CHANGELOG.md nao encontrado; abortando.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 170" not in texto_changelog:
        print("Pacote 170 ainda nao aplicado; abortando sem escrever.")
        return 1

    # Confere tudo antes de escrever qualquer coisa.
    # Edicoes no mesmo arquivo acumulam sobre o texto ja
    # planejado, pra uma nao desfazer a anterior.
    plano = []
    planejado = {}
    for caminho, antigo, novo, esperado in EDITS:
        arquivo = ROOT / caminho
        if not arquivo.exists():
            print("Arquivo nao encontrado: " + caminho)
            return 1
        texto = planejado.get(
            arquivo, arquivo.read_text(encoding="utf-8")
        )
        if texto.count(novo) == esperado:
            planejado[arquivo] = texto
            continue
        if texto.count(antigo) != esperado:
            print("Ancora ausente ou repetida em " + caminho)
            return 1
        planejado[arquivo] = texto.replace(antigo, novo)
    for arquivo, depois in planejado.items():
        plano.append(
            (arquivo, arquivo.read_text(encoding="utf-8"), depois)
        )

    for caminho, conteudo in NEW_FILES.items():
        arquivo = ROOT / caminho
        if arquivo.exists():
            if arquivo.read_text(encoding="utf-8") != conteudo:
                print("Arquivo novo ja existe diferente: " + caminho)
                return 1
            plano.append((arquivo, conteudo, conteudo))
        else:
            plano.append((arquivo, None, conteudo))

    for caminho, textos in STRINGS.items():
        arquivo = ROOT / caminho
        if not arquivo.exists():
            print("Arquivo nao encontrado: " + caminho)
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        faltando = [
            (nome, valor)
            for nome, valor in textos
            if 'name="' + nome + '"' not in texto
        ]
        if not faltando:
            plano.append((arquivo, texto, texto))
            continue
        if texto.count("</resources>") != 1:
            print("Fechamento de recursos inesperado em " + caminho)
            return 1
        linhas = "".join(
            '    <string name="' + nome + '">' + valor + "</string>\n"
            for nome, valor in faltando
        )
        plano.append(
            (arquivo, texto, texto.replace("</resources>", linhas + "</resources>"))
        )

    if "pacote 171" in texto_changelog:
        plano.append((changelog, texto_changelog, texto_changelog))
    else:
        plano.append(
            (changelog, texto_changelog, texto_changelog.rstrip("\n") + "\n" + CHANGELOG_SECAO)
        )

    # Escreve so o que muda.
    for arquivo, antes, depois in plano:
        if antes == depois:
            continue
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(depois, encoding="utf-8")
        print("Atualizado: " + str(arquivo.relative_to(ROOT)))
    print("Pacote 171 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
