#!/usr/bin/env python3
# INKVERSE pacote 187 - v54 recomendacoes inteligentes.
# O Jefferson disse "Proximo": a v54 do documento mestre
# dele (evolucao da personalizacao e descoberta). A secao
# "Para voce" do Inicio passa a ranquear de verdade com o
# motor que ja existe no codigo (v47-v52): coleta
# automatica das interacoes reais ja resolvidas (historico
# de leitura de manga + historico de anime, generos e
# formato) no armazenamento persistente limitado, perfil
# aprendido com peso por genero e decaimento de 30 dias,
# novidades ranqueadas primeiro com os generos que
# combinaram, sem repetir o que ja esta no Continuar.
# Sem perfil ou em modo anonimo nada e coletado e a
# secao volta a ordem normal. Consulta de anime limitada
# a 200 historicos recentes, sem migracao, sem varrer a
# biblioteca inteira, calculo fora da thread da tela.
# So layout principal. Exige o pacote 186 aplicado
# (antes dele aborta sem escrever; subindo junto, a
# rodada roda o 186 primeiro). Rodar de novo nao duplica.
# Arquivo diferente do esperado aborta sem escrever nada.
# Nao altera .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [
 [
  "CHANGELOG.md",
  "  idioma (inglês, português e pt-BR), sem referência\n  quebrada. Sem migração.\n",
  "  idioma (inglês, português e pt-BR), sem referência\n  quebrada. Sem migração.\n\n## INKVERSE pacote 187 — v54 recomendações inteligentes\n\n- \"Para você\" do Início ranqueado de verdade no layout\n  principal, usando o motor de recomendações que já\n  existia no código (v47-v52): perfil aprendido dos\n  gêneros do histórico real de leitura e de anime\n  assistido, com peso por gênero, decaimento de 30 dias\n  e formato preferido. Coleta automática ligada: cada\n  leitura/assistido recente vira interação persistida\n  limitada (500), sem duplicar a mesma leitura.\n- Novidades ranqueadas primeiro, com os gêneros que\n  combinaram no cartão e o subtítulo com os gêneros do\n  perfil; o que já está no Continuar não repete. Sem\n  perfil (primeiro uso) ou em modo anônimo, nada é\n  coletado e a seção volta à ordem normal.\n- Consulta nova limitada no anime.sq (200 históricos\n  recentes), sem migração e sem varrer a biblioteca\n  inteira; cálculo fora da thread da tela. Texto novo\n  como recurso de idioma nos três idiomas.\n"
 ],
 [
  "NOVIDADES.md",
  "- Visual novo neon roxo e ciano nas cinco telas: Início com banner Em alta do que você está lendo, atalhos, Para você e Animes Recomendados; Biblioteca com cartões e gêneros; Histórico com grupos Hoje/Ontem/Mais antigo e contagem; Navegar com fontes em cartões; Mais com logo e itens em cartões.\n- Cabeçalho só com o nome INKVERSE, sem lema.\n\n## English\n",
  "- Visual novo neon roxo e ciano nas cinco telas: Início com banner Em alta do que você está lendo, atalhos, Para você e Animes Recomendados; Biblioteca com cartões e gêneros; Histórico com grupos Hoje/Ontem/Mais antigo e contagem; Navegar com fontes em cartões; Mais com logo e itens em cartões.\n- Cabeçalho só com o nome INKVERSE, sem lema.\n- A seção Para você do Início agora recomenda de verdade: ela aprende os gêneros do que você lê e assiste e mostra primeiro as novidades que combinam com você, sem repetir o que já está no Continuar.\n\n## English\n"
 ],
 [
  "NOVIDADES.md",
  "- New purple and cyan neon look across all five screens: Home with a Trending banner from what you are reading, shortcuts, For you and Recommended Anime; Library with cards and genres; History with Today/Yesterday/Older groups and counts; Browse with sources in cards; More with logo and items in cards.\n- Header with just the INKVERSE name, no motto.\n",
  "- New purple and cyan neon look across all five screens: Home with a Trending banner from what you are reading, shortcuts, For you and Recommended Anime; Library with cards and genres; History with Today/Yesterday/Older groups and counts; Browse with sources in cards; More with logo and items in cards.\n- Header with just the INKVERSE name, no motto.\n- The For you section on Home now truly recommends: it learns the genres of what you read and watch and shows first the new chapters that match you, without repeating what is already in Continue.\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "import eu.kanade.tachiyomi.ui.browse.anime.SecaoQueroAssistirDepois\nimport eu.kanade.tachiyomi.ui.browse.anime.SecaoSortearEpisodio\nimport eu.kanade.tachiyomi.ui.history.HistoryViewModel\nimport eu.kanade.tachiyomi.ui.home.TabEvent\nimport eu.kanade.tachiyomi.ui.inicio.continuefeed.SecaoContinuarUnificado\nimport eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta\nimport eu.kanade.tachiyomi.ui.main.MainActivity\n",
  "import eu.kanade.tachiyomi.ui.browse.anime.SecaoQueroAssistirDepois\nimport eu.kanade.tachiyomi.ui.browse.anime.SecaoSortearEpisodio\nimport eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo\nimport eu.kanade.tachiyomi.ui.history.HistoryViewModel\nimport eu.kanade.tachiyomi.ui.home.TabEvent\nimport eu.kanade.tachiyomi.ui.inicio.continuefeed.SecaoContinuarUnificado\nimport eu.kanade.tachiyomi.ui.inicio.discovery.LeituraRecenteInicio\nimport eu.kanade.tachiyomi.ui.inicio.discovery.RecomendacaoInicio\nimport eu.kanade.tachiyomi.ui.inicio.discovery.RecomendacoesInicioViewModel\nimport eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta\nimport eu.kanade.tachiyomi.ui.main.MainActivity\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "            newChapterIds = capitulosNovos.map { it.update.chapterId },\n        )\n    }\n\n",
  "            newChapterIds = capitulosNovos.map { it.update.chapterId },\n        )\n    }\n\n    // INKVERSE pacote 187 (v54): recomendacoes inteligentes\n    // no layout principal. O perfil vem do historico real\n    // dele (leitura e anime assistido) e ranqueia as\n    // novidades da secao Para voce, sem repetir o Continuar.\n    val recomendacoesViewModel =\n        metroViewModel<RecomendacoesInicioViewModel>()\n    val recomendacoesState by recomendacoesViewModel.state\n        .collectAsStateWithLifecycle()\n    val idsNovidades = novidades.map { it.mangaId }\n    val leiturasRecentes = recentes.orEmpty().map { item ->\n        LeituraRecenteInicio(\n            mangaId = item.mangaId,\n            lidoEmMs = item.readAt?.toEpochMilliseconds() ?: 0L,\n        )\n    }\n    LaunchedEffect(idsNovidades, leiturasRecentes, layout) {\n        if (layout == AppLayout.INKVERSE) {\n            recomendacoesViewModel.atualizar(\n                candidatosIds = idsNovidades,\n                recentes = leiturasRecentes,\n                anonimo = modoAnonimoAtivo(context),\n            )\n        }\n    }\n\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "                                    novidades = novidades,\n                                    layout = layout,\n                                    onVerTudo = {\n                                        resultEventBus.sendResult<TabEvent>(\n",
  "                                    novidades = novidades,\n                                    layout = layout,\n                                    recomendacoes =\n                                    recomendacoesState.recomendacoes,\n                                    generosTop =\n                                    recomendacoesState.generosTop,\n                                    excluirIds = leiturasRecentes\n                                        .map { it.mangaId }.toSet(),\n                                    onVerTudo = {\n                                        resultEventBus.sendResult<TabEvent>(\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "                                novidades = novidades,\n                                layout = layout,\n                                onVerTudo = {\n                                    resultEventBus\n",
  "                                novidades = novidades,\n                                layout = layout,\n                                recomendacoes =\n                                recomendacoesState.recomendacoes,\n                                generosTop =\n                                recomendacoesState.generosTop,\n                                excluirIds = leiturasRecentes\n                                    .map { it.mangaId }.toSet(),\n                                onVerTudo = {\n                                    resultEventBus\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "    onVerTudo: () -> Unit,\n    onAbrirManga: (Long) -> Unit,\n) {\n    Column(\n        verticalArrangement = Arrangement.spacedBy(\n",
  "    onVerTudo: () -> Unit,\n    onAbrirManga: (Long) -> Unit,\n    recomendacoes: List<RecomendacaoInicio> = emptyList(),\n    generosTop: List<String> = emptyList(),\n    excluirIds: Set<Long> = emptySet(),\n) {\n    // INKVERSE pacote 187 (v54): no layout principal, a\n    // secao Para voce mostra primeiro as novidades\n    // ranqueadas pelo perfil de generos dele e depois o\n    // resto, sem repetir o que ja esta no Continuar. Sem\n    // perfil (primeiro uso ou modo anonimo), ordem normal.\n    val principal = layout == AppLayout.INKVERSE\n    val generosPorManga = recomendacoes.associate {\n        it.mangaId to it.generosCombinados\n    }\n    val exibidas = if (principal && recomendacoes.isNotEmpty()) {\n        val porId = novidades.associateBy { it.mangaId }\n        val ranqueadas = recomendacoes.mapNotNull { porId[it.mangaId] }\n        val resto = novidades.filter {\n            it.mangaId !in generosPorManga && it.mangaId !in excluirIds\n        }\n        (ranqueadas + resto).ifEmpty { novidades }\n    } else {\n        novidades\n    }\n    Column(\n        verticalArrangement = Arrangement.spacedBy(\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "            }\n        }\n        if (novidades.isEmpty()) {\n            Text(\n                text = stringResource(\n",
  "            }\n        }\n        if (principal && generosTop.isNotEmpty()) {\n            Text(\n                text = stringResource(\n                    MR.strings.ink_baseado_no_que_voce_le,\n                ) + \" \" + generosTop.joinToString(\", \"),\n                style = MaterialTheme.typography.bodySmall,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n        }\n        if (exibidas.isEmpty()) {\n            Text(\n                text = stringResource(\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "                ),\n            ) {\n                items(novidades, key = { it.mangaId }) { item ->\n                    Column(\n                        modifier = Modifier.width(\n",
  "                ),\n            ) {\n                items(exibidas, key = { it.mangaId }) { item ->\n                    Column(\n                        modifier = Modifier.width(\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "                        )\n                        Text(\n                            text = item.chapterName,\n                            style = MaterialTheme.typography.labelSmall,\n                            color = MaterialTheme.colorScheme.primary,\n",
  "                        )\n                        Text(\n                            text = generosPorManga[item.mangaId]\n                                ?.takeIf { it.isNotEmpty() }\n                                ?.joinToString(\" \\u00b7 \")\n                                ?: item.chapterName,\n                            style = MaterialTheme.typography.labelSmall,\n                            color = MaterialTheme.colorScheme.primary,\n"
 ],
 [
  "data/src/main/sqldelight/tachiyomi/data/anime.sq",
  "WHERE e.seen = 1\nGROUP BY a.id;\n",
  "WHERE e.seen = 1\nGROUP BY a.id;\n\n-- INKVERSE pacote 187 (v54): generos do historico de\n-- anime recente pra alimentar o perfil de recomendacoes\n-- da Home. Consulta limitada aos 200 mais recentes: nao\n-- varre a biblioteca de animes inteira. Sem migracao.\ngetAnimeGenerosRecomendacao:\nSELECT a.id, a.source_id, a.genre, h.watched_at\nFROM anime_history h\nJOIN anime a ON a.id = h.anime_id\nWHERE a.genre IS NOT NULL AND a.genre != ''\nORDER BY h.watched_at DESC\nLIMIT 200;\n"
 ],
 [
  "i18n/src/commonMain/moko-resources/base/strings.xml",
  "    <string name=\"ink_dias_atras\">days ago</string>\n    <string name=\"ink_acessado_agora\">Accessed now</string>\n</resources>\n",
  "    <string name=\"ink_dias_atras\">days ago</string>\n    <string name=\"ink_acessado_agora\">Accessed now</string>\n    <string name=\"ink_baseado_no_que_voce_le\">Based on what you read and watch:</string>\n</resources>\n"
 ],
 [
  "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
  "    <string name=\"ink_dias_atras\">dias atrás</string>\n    <string name=\"ink_acessado_agora\">Acessado agora</string>\n</resources>\n",
  "    <string name=\"ink_dias_atras\">dias atrás</string>\n    <string name=\"ink_acessado_agora\">Acessado agora</string>\n    <string name=\"ink_baseado_no_que_voce_le\">Baseado no que você lê e assiste:</string>\n</resources>\n"
 ],
 [
  "i18n/src/commonMain/moko-resources/pt/strings.xml",
  "    <string name=\"ink_dias_atras\">dias atrás</string>\n    <string name=\"ink_acessado_agora\">Acessado agora</string>\n</resources>\n",
  "    <string name=\"ink_dias_atras\">dias atrás</string>\n    <string name=\"ink_acessado_agora\">Acessado agora</string>\n    <string name=\"ink_baseado_no_que_voce_le\">Baseado no que você lê e assiste:</string>\n</resources>\n"
 ]
]

ARQUIVOS_NOVOS = {
 "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/RecomendacoesInicioViewModel.kt": "package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport androidx.lifecycle.ViewModel\nimport androidx.lifecycle.viewModelScope\nimport app.cash.sqldelight.async.coroutines.awaitAsList\nimport app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport app.inkverse.feature.home.discovery.HomeCatalogItem\nimport app.inkverse.feature.home.discovery.HomePreferenceInteraction\nimport app.inkverse.feature.home.discovery.HomePreferenceInteractionType\nimport app.inkverse.feature.home.discovery.HomeRecommendationPolicy\nimport app.inkverse.feature.home.discovery.HomeRecommendationProfileProvider\nimport app.inkverse.feature.home.discovery.PersistentHomePreferenceInteractionStore\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadContentClassifier\nimport app.inkverse.feature.read.domain.ReadContentTypeOverride\nimport dev.zacsweers.metro.AppScope\nimport dev.zacsweers.metro.ContributesIntoMap\nimport dev.zacsweers.metro.Inject\nimport dev.zacsweers.metro.binding\nimport dev.zacsweers.metrox.viewmodel.ViewModelKey\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.Job\nimport kotlinx.coroutines.flow.MutableStateFlow\nimport kotlinx.coroutines.flow.StateFlow\nimport kotlinx.coroutines.flow.asStateFlow\nimport kotlinx.coroutines.flow.update\nimport kotlinx.coroutines.launch\nimport tachiyomi.core.common.preference.PreferenceStore\nimport tachiyomi.data.Database\nimport tachiyomi.domain.manga.model.Manga\nimport tachiyomi.domain.manga.repository.MangaRepository\nimport java.util.Locale\n\n/** Leitura recente resolvida pela tela: obra e quando foi lida. */\ndata class LeituraRecenteInicio(\n    val mangaId: Long,\n    val lidoEmMs: Long,\n)\n\n/** Obra das novidades ranqueada pelo perfil real de gêneros. */\ndata class RecomendacaoInicio(\n    val mangaId: Long,\n    val generosCombinados: List<String>,\n)\n\n/** UI state da seção \"Para você\" ranqueada do Início. */\ndata class RecomendacoesInicioUiState(\n    val recomendacoes: List<RecomendacaoInicio> = emptyList(),\n    val generosTop: List<String> = emptyList(),\n)\n\n// INKVERSE pacote 187 (v54): recomendacoes inteligentes de\n// verdade na Home, usando o motor que ja existe no codigo\n// (v47-v52). A coleta automatica grava as interacoes reais\n// ja resolvidas (historico de leitura de manga e historico\n// de anime, com generos e formato) no armazenamento\n// persistente limitado; o perfil aprendido (peso por genero\n// com decaimento de 30 dias + formato preferido) ranqueia\n// as novidades da biblioteca. O que ja esta no Continuar\n// fica de fora. Tudo limitado (candidatos e recentes da\n// tela, 200 animes do historico) e fora da thread da tela:\n// nada varre a biblioteca inteira. Em modo anonimo nada e\n// coletado nem recomendado, e a secao volta a ordem normal.\n@Inject\n@ViewModelKey\n@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())\nclass RecomendacoesInicioViewModel(\n    private val mangaRepository: MangaRepository,\n    private val database: Database,\n    preferenceStore: PreferenceStore,\n) : ViewModel() {\n\n    private val interactionStore =\n        PersistentHomePreferenceInteractionStore(preferenceStore)\n    private val profileProvider =\n        HomeRecommendationProfileProvider(interactionStore)\n    private val _state = MutableStateFlow(RecomendacoesInicioUiState())\n    val state: StateFlow<RecomendacoesInicioUiState> = _state.asStateFlow()\n    private var job: Job? = null\n    private var ultimaChave: String? = null\n\n    fun atualizar(\n        candidatosIds: List<Long>,\n        recentes: List<LeituraRecenteInicio>,\n        anonimo: Boolean,\n    ) {\n        val chave = candidatosIds.joinToString(\",\") + \"|\" +\n            recentes.joinToString(\",\") { it.mangaId.toString() } +\n            \"|\" + anonimo\n        if (chave == ultimaChave) return\n        ultimaChave = chave\n        job?.cancel()\n        if (anonimo || candidatosIds.isEmpty()) {\n            _state.update { RecomendacoesInicioUiState() }\n            return\n        }\n        job = viewModelScope.launch(Dispatchers.IO) {\n            try {\n                val estado = calcular(candidatosIds, recentes)\n                _state.update { estado }\n            } catch (error: CancellationException) {\n                throw error\n            } catch (_: Exception) {\n                // Falha suave: sem ranking, a secao mostra as\n                // novidades na ordem normal.\n                _state.update { RecomendacoesInicioUiState() }\n            }\n        }\n    }\n\n    private suspend fun calcular(\n        candidatosIds: List<Long>,\n        recentes: List<LeituraRecenteInicio>,\n    ): RecomendacoesInicioUiState {\n        val candidatos = candidatosIds.take(MAX_CANDIDATOS)\n            .mapNotNull { id ->\n                runCatching { mangaRepository.getMangaById(id) }\n                    .getOrNull()\n            }\n        if (candidatos.isEmpty()) return RecomendacoesInicioUiState()\n\n        val generosOriginais = mutableMapOf<String, String>()\n        fun registrarGeneros(generos: List<String>) {\n            generos.forEach { genero ->\n                val chave = genero.trim().lowercase(Locale.ROOT)\n                if (chave.isNotEmpty() && chave !in generosOriginais) {\n                    generosOriginais[chave] = genero.trim()\n                }\n            }\n        }\n        candidatos.forEach { registrarGeneros(generosDe(it)) }\n\n        // Coleta automatica: leitura recente de manga vira\n        // interacao resolvida (fonte + obra, generos, formato\n        // e quando leu). Gravar de novo a mesma leitura nao\n        // duplica: o armazenamento descarta duplicata exata.\n        val interacoes = mutableListOf<HomePreferenceInteraction>()\n        val idsContinuar = mutableSetOf<String>()\n        recentes.take(MAX_RECENTES).forEach { recente ->\n            val manga = runCatching {\n                mangaRepository.getMangaById(recente.mangaId)\n            }.getOrNull() ?: return@forEach\n            registrarGeneros(generosDe(manga))\n            val itemId = manga.source.toString() + \":\" + manga.id\n            idsContinuar += itemId\n            interacoes += HomePreferenceInteraction(\n                itemId = itemId,\n                format = formatoDe(manga),\n                genreIds = generosDe(manga).toSet(),\n                type = HomePreferenceInteractionType\n                    .READ_OR_WATCH_PROGRESS,\n                occurredAtEpochMs = recente.lidoEmMs.coerceAtLeast(0L),\n            )\n        }\n\n        // Historico de anime entra no mesmo perfil: generos\n        // do que ele assistiu pesam junto com os de manga.\n        val animes = database.animeQueries\n            .getAnimeGenerosRecomendacao { id, fonteId, genero, vistoEm ->\n                AnimeGeneroLinha(id, fonteId, genero, vistoEm)\n            }\n            .awaitAsList()\n        animes.forEach { linha ->\n            val generos = linha.genero.orEmpty()\n                .split(',')\n                .map { it.trim() }\n                .filter { it.isNotBlank() }\n                .distinct()\n            if (generos.isEmpty()) return@forEach\n            registrarGeneros(generos)\n            interacoes += HomePreferenceInteraction(\n                itemId = \"anime:\" + linha.fonteId + \":\" + linha.id,\n                format = HomeCatalogFormat.ANIME,\n                genreIds = generos.toSet(),\n                type = HomePreferenceInteractionType\n                    .READ_OR_WATCH_PROGRESS,\n                occurredAtEpochMs = linha.vistoEm.coerceAtLeast(0L),\n            )\n        }\n        interacoes.forEach(interactionStore::append)\n\n        val perfil = profileProvider.getProfile(\n            nowEpochMs = System.currentTimeMillis(),\n            excludedItemIds = idsContinuar,\n        )\n        if (perfil.genreWeights.isEmpty()) {\n            return RecomendacoesInicioUiState()\n        }\n\n        val catalogo = candidatos.map { manga ->\n            HomeCatalogItem(\n                id = manga.source.toString() + \":\" + manga.id,\n                title = manga.title,\n                format = formatoDe(manga),\n                genreIds = generosDe(manga).toSet(),\n            )\n        }\n        val ranqueadas = HomeRecommendationPolicy.rank(\n            catalogue = catalogo,\n            profile = perfil,\n            limit = MAX_CANDIDATOS,\n        )\n        val generosTop = perfil.genreWeights.entries\n            .sortedByDescending { it.value }\n            .take(3)\n            .map { generosOriginais[it.key] ?: it.key }\n        return RecomendacoesInicioUiState(\n            recomendacoes = ranqueadas.mapNotNull { recomendacao ->\n                val mangaId = recomendacao.item.id\n                    .substringAfterLast(':')\n                    .toLongOrNull()\n                    ?: return@mapNotNull null\n                RecomendacaoInicio(\n                    mangaId = mangaId,\n                    generosCombinados = recomendacao.matchedGenres\n                        .map { generosOriginais[it] ?: it }\n                        .sorted(),\n                )\n            },\n            generosTop = generosTop,\n        )\n    }\n\n    private fun generosDe(manga: Manga): List<String> =\n        manga.genre.orEmpty()\n            .map { it.trim() }\n            .filter { it.isNotBlank() && !it.startsWith(\"[[\") }\n            .distinct()\n\n    private fun formatoDe(manga: Manga): HomeCatalogFormat =\n        when (\n            ReadContentClassifier.classify(\n                title = manga.title,\n                genres = manga.genre.orEmpty(),\n                manualOverride = ReadContentTypeOverride\n                    .read(manga.notes),\n            )\n        ) {\n            ReadContentType.MANGA -> HomeCatalogFormat.MANGA\n            ReadContentType.MANHWA -> HomeCatalogFormat.MANHWA\n            ReadContentType.MANHUA -> HomeCatalogFormat.MANHUA\n            ReadContentType.COMIC -> HomeCatalogFormat.COMIC\n        }\n\n    private companion object {\n        const val MAX_CANDIDATOS = 12\n        const val MAX_RECENTES = 30\n    }\n}\n\nprivate data class AnimeGeneroLinha(\n    val id: Long,\n    val fonteId: Long,\n    val genero: String?,\n    val vistoEm: Long,\n)\n"
}

def main():
    changelog = RAIZ / "CHANGELOG.md"
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE pacote 186" not in texto_changelog:
        print("Pacote 186 ainda nao aplicado; nada foi escrito.")
        return 1

    # Confere tudo antes de escrever qualquer arquivo.
    conteudos = {}
    for caminho, antigo, novo in EDICOES:
        if caminho not in conteudos:
            conteudos[caminho] = (RAIZ / caminho).read_text(
                encoding="utf-8"
            )
        atual = conteudos[caminho]
        if novo in atual:
            continue
        if atual.count(antigo) != 1:
            print("Trecho nao encontrado uma unica vez em " + caminho)
            print("Nada foi escrito.")
            return 1
    for caminho, conteudo in ARQUIVOS_NOVOS.items():
        destino = RAIZ / caminho
        if destino.exists():
            if destino.read_text(encoding="utf-8") != conteudo:
                print("Arquivo novo ja existe diferente: " + caminho)
                print("Nada foi escrito.")
                return 1

    for caminho, antigo, novo in EDICOES:
        atual = conteudos[caminho]
        if novo in atual:
            continue
        if atual.count(antigo) != 1:
            print("Trecho sumiu ao aplicar em " + caminho)
            print("Nada foi escrito.")
            return 1
        conteudos[caminho] = atual.replace(antigo, novo, 1)

    for caminho, texto in conteudos.items():
        (RAIZ / caminho).write_text(texto, encoding="utf-8")
    for caminho, conteudo in ARQUIVOS_NOVOS.items():
        destino = RAIZ / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")

    print("Pacote 187 aplicado: v54 recomendacoes inteligentes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
