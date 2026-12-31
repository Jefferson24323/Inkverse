#!/usr/bin/env python3
# INKVERSE pacote 201 - paridade manga x anime (leva 9):
# busca global de anime e busca unica com os controles
# da busca global de manga (Fixadas/Todas com escolha
# guardada, Com resultado na mesma preferencia do
# manga, fixadas primeiro), Abrir fonte levando o termo
# buscado (rota de anime com buscaInicial, igual ao
# listingQuery do manga) e genero tocado nos detalhes
# buscando na fonte (filtro de genero da fonte ligado
# quando existe, senao busca o nome, igual ao manga).
# Ocultar na biblioteca (192), 18+ e filtro
# dublado/legendado continuam valendo. Exige a secao do
# pacote 200 no CHANGELOG; antes dele aborta sem
# escrever nada. Idempotente e convergente de estado
# parcial. Sem migracao, sem apagar dado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

EDICOES = [
    ('app/src/main/java/eu/kanade/tachiyomi/util/BuscaAnimePreferencias.kt',
     '    private const val CHAVE_INCLUIR_18 = "incluir_fontes_18"\n',
     '    private const val CHAVE_INCLUIR_18 = "incluir_fontes_18"\n    private const val CHAVE_SOMENTE_FIXADAS = "somente_fixadas"\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/util/BuscaAnimePreferencias.kt',
     '    fun preferenciaIncluirFontes18(context: Context): Preference<Boolean> {\n',
     '    // INKVERSE pacote 201: "Fixadas" da busca global de\n    // anime e da busca unica, igual ao filtro de fontes\n    // fixadas da busca global de manga. A escolha fica\n    // guardada; nasce em Todas pra nao esconder fonte de\n    // quem nunca fixou nenhuma.\n    fun somenteFixadas(context: Context): Boolean {\n        return prefs(context).getBoolean(CHAVE_SOMENTE_FIXADAS, false)\n    }\n\n    fun definirSomenteFixadas(context: Context, somente: Boolean) {\n        prefs(context).edit().putBoolean(CHAVE_SOMENTE_FIXADAS, somente).apply()\n    }\n\n    fun preferenciaIncluirFontes18(context: Context): Preference<Boolean> {\n'),
    ('core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt',
     '// INKVERSE fase 2b: fonte de anime aberta e detalhes do anime.\n@Serializable\ndata class AnimeSourceRoute(\n    val sourceId: Long,\n    val recentes: Boolean = false,\n) : NavKey\n',
     '// INKVERSE fase 2b: fonte de anime aberta e detalhes do anime.\n// Pacote 201: buscaInicial abre a fonte ja buscando o termo\n// (Abrir fonte da busca global/unificada, igual ao\n// listingQuery do manga); generoInicial marca que o termo\n// e um genero tocado nos detalhes, pra fonte aplicar o\n// filtro de genero dela quando tiver um, igual ao manga.\n@Serializable\ndata class AnimeSourceRoute(\n    val sourceId: Long,\n    val recentes: Boolean = false,\n    val buscaInicial: String? = null,\n    val generoInicial: Boolean = false,\n) : NavKey\n'),
    ('app/src/main/java/mihon/core/navigation/AppNavGraph.kt',
     '    entry<AnimeSourceRoute> { route ->\n        AnimeSourceScreen(route.sourceId, route.recentes)\n    }\n',
     '    entry<AnimeSourceRoute> { route ->\n        AnimeSourceScreen(\n            route.sourceId,\n            route.recentes,\n            route.buscaInicial,\n            route.generoInicial,\n        )\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
     '@OptIn(ExperimentalMaterial3Api::class)\n@Composable\nfun AnimeSourceScreen(fonteId: Long, recentesInicial: Boolean = false) {\n',
     '@OptIn(ExperimentalMaterial3Api::class)\n@Composable\nfun AnimeSourceScreen(\n    fonteId: Long,\n    recentesInicial: Boolean = false,\n    buscaInicial: String? = null,\n    generoInicial: Boolean = false,\n) {\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
     '    var listagem by remember {\n        mutableStateOf(\n            if (recentesInicial) ListagemAnime.RECENTES else ListagemAnime.POPULARES,\n        )\n    }\n    var mostrarBusca by remember { mutableStateOf(false) }\n',
     '    var listagem by remember {\n        mutableStateOf(\n            when {\n                !buscaInicial.isNullOrBlank() -> ListagemAnime.BUSCA\n                recentesInicial -> ListagemAnime.RECENTES\n                else -> ListagemAnime.POPULARES\n            },\n        )\n    }\n    var mostrarBusca by remember {\n        mutableStateOf(!buscaInicial.isNullOrBlank())\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
     '    var busca by remember { mutableStateOf("") }\n',
     '    var busca by remember { mutableStateOf(buscaInicial.orEmpty()) }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
     '        if (carregada != null && animes.isEmpty()) carregarPagina(proxima = false)\n    }\n',
     '        if (carregada != null && animes.isEmpty()) {\n            // INKVERSE pacote 201: genero tocado nos\n            // detalhes busca na fonte igual ao manga:\n            // se a fonte tem filtro com esse genero,\n            // ele entra ligado e a busca vai sem texto;\n            // sem filtro, busca o nome do genero.\n            if (generoInicial && busca.isNotBlank()) {\n                val lista = try {\n                    chamarFonte {\n                        withContext(Dispatchers.IO) {\n                            carregada?.fonte?.getFilterList()\n                        }\n                    }\n                } catch (e: CancellationException) {\n                    throw e\n                } catch (e: Throwable) {\n                    null\n                }\n                if (lista != null) {\n                    filtros = lista\n                    if (aplicarGeneroNosFiltrosAnime(lista, busca)) {\n                        busca = ""\n                        mostrarBusca = false\n                    }\n                }\n            }\n            carregarPagina(proxima = false)\n        }\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
     '                (filtro.state as? List<AnimeFilter<*>>)?.forEach { filho ->\n                    LinhaFiltro(filho, traducoes)\n                }\n            }\n        }\n        else -> {\n            Text(\n                text = t(filtro.name),\n                style = MaterialTheme.typography.bodyMedium,\n                modifier = Modifier.padding(vertical = 4.dp),\n            )\n        }\n    }\n}\n',
     '                (filtro.state as? List<AnimeFilter<*>>)?.forEach { filho ->\n                    LinhaFiltro(filho, traducoes)\n                }\n            }\n        }\n        else -> {\n            Text(\n                text = t(filtro.name),\n                style = MaterialTheme.typography.bodyMedium,\n                modifier = Modifier.padding(vertical = 4.dp),\n            )\n        }\n    }\n}\n\n// INKVERSE pacote 201: liga o filtro de genero da fonte\n// com o nome tocado nos detalhes, igual ao searchGenre do\n// manga (grupo com TriState/CheckBox do genero, ou Select\n// com o genero entre os valores). Devolve se achou.\nprivate fun aplicarGeneroNosFiltrosAnime(\n    filtros: AnimeFilterList,\n    genero: String,\n): Boolean {\n    for (filtro in filtros) {\n        when (filtro) {\n            is AnimeFilter.Group<*> -> {\n                val filhos = filtro.state.filterIsInstance<AnimeFilter<*>>()\n                for (filho in filhos) {\n                    if (filho.name.equals(genero, ignoreCase = true)) {\n                        when (filho) {\n                            is AnimeFilter.TriState ->\n                                filho.state = AnimeFilter.TriState.STATE_INCLUDE\n                            is AnimeFilter.CheckBox -> filho.state = true\n                            else -> {}\n                        }\n                        return true\n                    }\n                }\n            }\n            is AnimeFilter.Select<*> -> {\n                val indice = filtro.values.filterIsInstance<String>()\n                    .indexOfFirst { it.equals(genero, ignoreCase = true) }\n                if (indice != -1) {\n                    filtro.state = indice\n                    return true\n                }\n            }\n            else -> {}\n        }\n    }\n    return false\n}\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt',
     '                            anime?.let { DescricaoAnime(it) }\n',
     '                            anime?.let { DescricaoAnime(it, fonteId) }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt',
     '// INKVERSE (auditoria 55): sinopse expansivel e generos\n// igual ao manga (ExpandableMangaDescription): 3 linhas\n// recolhida com setinha sobre degrade, generos em pilulas\n// rolaveis recolhida e quebrando linha expandida. Tocar\n// num genero copia o genero, igual ao menu do manga.\n@Composable\nprivate fun DescricaoAnime(anime: SAnime) {\n    val context = LocalContext.current\n',
     '// INKVERSE (auditoria 55): sinopse expansivel e generos\n// igual ao manga (ExpandableMangaDescription): 3 linhas\n// recolhida com setinha sobre degrade, generos em pilulas\n// rolaveis recolhida e quebrando linha expandida.\n// Pacote 201: tocar num genero busca o genero na fonte,\n// igual ao manga (antes so copiava o genero).\n@Composable\nprivate fun DescricaoAnime(anime: SAnime, fonteId: Long) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt',
     '                        generos.forEach { genero ->\n                            PilulaGeneroAnime(genero) {\n                                context.copyToClipboard(genero, genero)\n                            }\n                        }\n',
     '                        generos.forEach { genero ->\n                            PilulaGeneroAnime(genero) {\n                                navigator.push(\n                                    AnimeSourceRoute(\n                                        fonteId,\n                                        buscaInicial = genero,\n                                        generoInicial = true,\n                                    ),\n                                )\n                            }\n                        }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt',
     '                        items(items = generos) { genero ->\n                            PilulaGeneroAnime(genero) {\n                                context.copyToClipboard(genero, genero)\n                            }\n                        }\n',
     '                        items(items = generos) { genero ->\n                            PilulaGeneroAnime(genero) {\n                                navigator.push(\n                                    AnimeSourceRoute(\n                                        fonteId,\n                                        buscaInicial = genero,\n                                        generoInicial = true,\n                                    ),\n                                )\n                            }\n                        }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt',
     'import mihon.core.navigation.LocalNavigator\n',
     'import mihon.core.navigation.AnimeSourceRoute\nimport mihon.core.navigation.LocalNavigator\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     'import mihon.core.navigation.AnimeDetailsRoute\n',
     'import mihon.app.di.appGraph\nimport mihon.core.navigation.AnimeDetailsRoute\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     '    var filtroAudio by remember {\n        mutableStateOf(FiltroAudioAnime.ler(context))\n    }\n',
     '    var filtroAudio by remember {\n        mutableStateOf(FiltroAudioAnime.ler(context))\n    }\n    // INKVERSE pacote 201: controles da busca global de\n    // manga tambem aqui: Fixadas/Todas (escolha guardada)\n    // e Com resultado (a mesma preferencia do manga,\n    // globalSearchFilterState, sem interruptor duplicado).\n    var somenteFixadas by remember {\n        mutableStateOf(BuscaAnimePreferencias.somenteFixadas(context))\n    }\n    var somenteComResultado by remember {\n        mutableStateOf(\n            context.appGraph.sourcePreferences\n                .globalSearchFilterState.get(),\n        )\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     '        termoBuscado = texto\n        val fontes = estado.fontesCarregadas.filter { carregada ->\n            val chave = "fonte:" + carregada.id\n            chave !in estado.fontesDesativadas &&\n                carregada.pacote !in estado.fontesDesativadas &&\n                (incluirAdultasAlvo || !carregada.adulta)\n        }\n',
     '        termoBuscado = texto\n        val fixadas = carregarFixadas(context)\n        val fontes = estado.fontesCarregadas.filter { carregada ->\n            val chave = "fonte:" + carregada.id\n            chave !in estado.fontesDesativadas &&\n                carregada.pacote !in estado.fontesDesativadas &&\n                (incluirAdultasAlvo || !carregada.adulta) &&\n                (!somenteFixadas || chave in fixadas ||\n                    carregada.pacote in fixadas)\n        }.sortedWith(\n            compareBy(\n                {\n                    "fonte:" + it.id !in fixadas &&\n                        it.pacote !in fixadas\n                },\n                { it.nome.lowercase() },\n            ),\n        )\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     '    val comResultado = resultadosFiltrados.count { it.animes.isNotEmpty() }\n',
     '    val comResultado = resultadosFiltrados.count { it.animes.isNotEmpty() }\n    // INKVERSE pacote 201: Com resultado esconde grupo\n    // pronto sem anime visivel (erro e vazio), igual ao\n    // manga; grupo ainda buscando continua aparecendo.\n    val resultadosVisiveis = if (somenteComResultado) {\n        resultadosFiltrados.filter { it.carregando || it.animes.isNotEmpty() }\n    } else {\n        resultadosFiltrados\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     '        Text(\n            text = stringResource(\n                MR.strings.ink_filtro_audio_explicacao,\n            ),\n',
     '        Row(\n            horizontalArrangement = Arrangement.spacedBy(8.dp),\n        ) {\n            FilterChip(\n                selected = somenteFixadas,\n                onClick = {\n                    somenteFixadas = true\n                    BuscaAnimePreferencias\n                        .definirSomenteFixadas(context, true)\n                    if (termoBuscado.isNotBlank()) {\n                        executarBusca(termoBuscado, incluirAdultas)\n                    }\n                },\n                label = { Text(stringResource(MR.strings.pinned_sources)) },\n            )\n            FilterChip(\n                selected = !somenteFixadas,\n                onClick = {\n                    somenteFixadas = false\n                    BuscaAnimePreferencias\n                        .definirSomenteFixadas(context, false)\n                    if (termoBuscado.isNotBlank()) {\n                        executarBusca(termoBuscado, incluirAdultas)\n                    }\n                },\n                label = { Text(stringResource(MR.strings.all)) },\n            )\n            FilterChip(\n                selected = somenteComResultado,\n                onClick = {\n                    somenteComResultado = !somenteComResultado\n                    context.appGraph.sourcePreferences\n                        .globalSearchFilterState\n                        .set(somenteComResultado)\n                },\n                label = { Text(stringResource(MR.strings.has_results)) },\n            )\n        }\n        Text(\n            text = stringResource(\n                MR.strings.ink_filtro_audio_explicacao,\n            ),\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     '                    items(\n                        resultadosFiltrados,\n                        key = { it.fonte.id },\n                    ) { resultado ->\n',
     '                    items(\n                        resultadosVisiveis,\n                        key = { it.fonte.id },\n                    ) { resultado ->\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
     '                                navigator.push(\n                                    AnimeSourceRoute(resultado.fonte.id),\n                                )\n',
     '                                navigator.push(\n                                    AnimeSourceRoute(\n                                        resultado.fonte.id,\n                                        buscaInicial = termoBuscado,\n                                    ),\n                                )\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     'import eu.kanade.tachiyomi.ui.browse.anime.chamarFonte\n',
     'import eu.kanade.tachiyomi.ui.browse.anime.carregarFixadas\nimport eu.kanade.tachiyomi.ui.browse.anime.chamarFonte\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '    var filtroAudio by remember {\n        mutableIntStateOf(FiltroAudioAnime.ler(context))\n    }\n',
     '    var filtroAudio by remember {\n        mutableIntStateOf(FiltroAudioAnime.ler(context))\n    }\n    // INKVERSE pacote 201: controles da busca global de\n    // manga tambem na busca unica: Fixadas/Todas valendo\n    // pros dois lados (escolha guardada) e Com resultado\n    // na mesma preferencia do manga.\n    var somenteFixadas by remember {\n        mutableStateOf(BuscaAnimePreferencias.somenteFixadas(context))\n    }\n    var somenteComResultado by remember {\n        mutableStateOf(\n            context.appGraph.sourcePreferences\n                .globalSearchFilterState.get(),\n        )\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '        return context.appGraph.sourceManager.getAll()\n            .filter { fonte ->\n                (fonte.legacyLang in idiomas || fonte.isLocal()) &&\n                    "${fonte.id}" !in desativadas\n            }\n',
     '        return context.appGraph.sourceManager.getAll()\n            .filter { fonte ->\n                (fonte.legacyLang in idiomas || fonte.isLocal()) &&\n                    "${fonte.id}" !in desativadas &&\n                    (!somenteFixadas || "${fonte.id}" in fixadas)\n            }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '        return AnimeFontes.fontes.filter { carregada ->\n            "fonte:" + carregada.id !in desativadas &&\n                carregada.pacote !in desativadas &&\n                (incluirAdultas || !carregada.adulta)\n        }\n',
     '        val fixadas = carregarFixadas(context)\n        return AnimeFontes.fontes.filter { carregada ->\n            "fonte:" + carregada.id !in desativadas &&\n                carregada.pacote !in desativadas &&\n                (incluirAdultas || !carregada.adulta) &&\n                (!somenteFixadas ||\n                    "fonte:" + carregada.id in fixadas ||\n                    carregada.pacote in fixadas)\n        }.sortedWith(\n            compareBy(\n                {\n                    "fonte:" + it.id !in fixadas &&\n                        it.pacote !in fixadas\n                },\n                { it.nome.lowercase() },\n            ),\n        )\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '    val prontas = resultados.count { !it.carregando }\n    val comResultado = resultadosFiltrados.count { it.itens.isNotEmpty() }\n',
     '    val prontas = resultados.count { !it.carregando }\n    val comResultado = resultadosFiltrados.count { it.itens.isNotEmpty() }\n    // INKVERSE pacote 201: Com resultado esconde grupo\n    // pronto sem item visivel, igual ao manga; grupo\n    // ainda buscando continua aparecendo.\n    val resultadosVisiveis = if (somenteComResultado) {\n        resultadosFiltrados.filter { it.carregando || it.itens.isNotEmpty() }\n    } else {\n        resultadosFiltrados\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '            if (midia != MIDIA_MANGA) {\n',
     '            Row(\n                horizontalArrangement = Arrangement.spacedBy(8.dp),\n            ) {\n                FilterChip(\n                    selected = somenteFixadas,\n                    onClick = {\n                        somenteFixadas = true\n                        BuscaAnimePreferencias\n                            .definirSomenteFixadas(context, true)\n                        if (termoBuscado.isNotBlank()) {\n                            executarBusca(termoBuscado)\n                        }\n                    },\n                    label = {\n                        Text(stringResource(MR.strings.pinned_sources))\n                    },\n                )\n                FilterChip(\n                    selected = !somenteFixadas,\n                    onClick = {\n                        somenteFixadas = false\n                        BuscaAnimePreferencias\n                            .definirSomenteFixadas(context, false)\n                        if (termoBuscado.isNotBlank()) {\n                            executarBusca(termoBuscado)\n                        }\n                    },\n                    label = { Text(stringResource(MR.strings.all)) },\n                )\n                FilterChip(\n                    selected = somenteComResultado,\n                    onClick = {\n                        somenteComResultado = !somenteComResultado\n                        context.appGraph.sourcePreferences\n                            .globalSearchFilterState\n                            .set(somenteComResultado)\n                    },\n                    label = {\n                        Text(stringResource(MR.strings.has_results))\n                    },\n                )\n            }\n            if (midia != MIDIA_MANGA) {\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '                        items(\n                            resultadosFiltrados,\n                            key = { it.midia.toString() + ":" + it.fonteId },\n                        ) { resultado ->\n',
     '                        items(\n                            resultadosVisiveis,\n                            key = { it.midia.toString() + ":" + it.fonteId },\n                        ) { resultado ->\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt',
     '                                        navigator.push(\n                                            AnimeSourceRoute(resultado.fonteId),\n                                        )\n',
     '                                        navigator.push(\n                                            AnimeSourceRoute(\n                                                resultado.fonteId,\n                                                buscaInicial = termoBuscado,\n                                            ),\n                                        )\n'),
]

SECAO_CHANGELOG = """
## INKVERSE pacote 201 — paridade mangá x anime (leva 9)

- Busca global de anime e busca única com os controles
  da busca global de mangá: Fixadas/Todas (escolha
  guardada, nasce em Todas, fixadas primeiro no
  resultado) e Com resultado escondendo grupo pronto
  sem item, na mesma preferência do mangá
  (globalSearchFilterState), sem interruptor duplicado.
  Na busca única, Fixadas vale pros dois lados.
- Abrir fonte da busca global e da busca única leva o
  termo buscado: a rota da fonte de anime ganhou
  buscaInicial, igual ao listingQuery do mangá, e a
  fonte abre já buscando.
- Gênero tocado nos detalhes do anime busca na fonte,
  igual ao mangá: se a fonte tem filtro com esse
  gênero (grupo TriState/CheckBox ou Select), ele
  entra ligado e a busca vai sem texto; sem filtro,
  busca o nome do gênero. Antes o toque só copiava.
- Ocultar na biblioteca (192), incluir fontes 18+ e
  filtro dublado/legendado continuam valendo nas duas
  buscas. Textos reusados dos recursos de idioma do
  mangá (Fixadas/Todas/Com resultado). Sem migração,
  sem apagar dado, função, biblioteca, histórico ou
  progresso.
"""

NOVIDADE_PT = (
    "- Busca de animes com os mesmos controles da busca de "
    "mangás: agora dá pra buscar só nas fontes fixadas ou "
    "em todas, e esconder as fontes sem resultado, tanto "
    "na busca global de animes quanto na busca única — a "
    "escolha fica salva. O botão Abrir fonte agora abre a "
    "fonte já buscando o que você digitou. E tocar num "
    "gênero nos detalhes do anime busca aquele gênero na "
    "fonte, igual aos mangás.\n"
)

NOVIDADE_EN = (
    "- Anime search with the same controls as manga search: "
    "you can now search only pinned sources or all of them, "
    "and hide sources with no results, in both the anime "
    "global search and the unified search — your choice is "
    "saved. The Open source button now opens the source "
    "already searching what you typed. And tapping a genre "
    "in the anime details searches that genre in the "
    "source, just like manga.\n"
)


def main() -> int:
    changelog = RAIZ / "CHANGELOG.md"
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE pacote 200" not in texto_changelog:
        print(
            "Pacote 201 abortado: a secao do pacote 200 "
            "ainda nao esta no CHANGELOG. Nada foi escrito."
        )
        return 1

    arquivos = {}

    def ler(caminho):
        if caminho not in arquivos:
            arquivos[caminho] = (RAIZ / caminho).read_text(
                encoding="utf-8"
            )
        return arquivos[caminho]

    for caminho, antigo, novo in EDICOES:
        texto = ler(caminho)
        if novo in texto:
            continue
        if texto.count(antigo) == 1:
            arquivos[caminho] = texto.replace(antigo, novo, 1)
        else:
            print(
                "Pacote 201 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1

    if "## INKVERSE pacote 201" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 201 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 201 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 201 aplicado: busca global e unica com "
        "Fixadas/Todas e Com resultado, Abrir fonte com o "
        "termo e genero buscando na fonte."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
