#!/usr/bin/env python3
# INKVERSE pacote 163 - Inicio organizado e ajustes dos prints
# (pedido do Jefferson em 2026-12-30, com prints do aparelho):
# 1. Elementos grandes compactados: saudacao, campo do Descobrir
#    conteudo em uma linha, capas/cartões das fileiras menores,
#    espacamento entre secoes menor em todos os layouts.
# 2. "Incluir fontes 18+" saiu da busca global e foi pra
#    Configuracoes -> Navegar, ja ativado (preferencia guardada,
#    ligada por padrao; desligar la fica desligado).
# 3. Anime da temporada, lupa de Fontes e atalho do icone abrem a
#    busca global de anime em tela propria (rota nova, igual a de
#    manga), ja com o titulo buscando, sem empilhar outra lupa
#    embaixo do cabecalho do Navegar.
# 4. Inicio organizado: sem botoes que repetiam a barra de baixo,
#    ordem limpa das secoes e bloco de estado vazio compacto, so
#    quando nao ha nada pra continuar nem novidade.
# Construido sobre o main com 11-162, sem desfazer nada. Exige o
# pacote 162 aplicado. Idempotente: trecho ja aplicado e pulado,
# trecho diferente aborta sem escrever nada (confere tudo antes).
import pathlib
import re
import sys

PATCH = r'''
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e626f1a..bc8f440 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -1249,3 +1249,9 @@ Same as v0.19.6
 ## INKVERSE pacote 162 — contador de dados móveis (item 41 do PDF)
 
 - Contador de dados móveis em Mais -> Downloads de anime: mostra quanto o INKVERSE gastou hoje, neste mês e no total em rede medida (dados móveis), com o Wi-Fi separado e botão pra zerar com confirmação. A conta usa os contadores de tráfego do próprio Android pro app, então streaming, downloads de anime e leitura entram juntos; nasce zerado, sem permissão nova, e é uma estimativa — não é a fatura da operadora. Extensões são outros apps e não entram na conta.
+
+## INKVERSE pacote 163 — Início organizado e ajustes dos prints
+
+- Início mais compacto e organizado: saudação menor, sem os botões que repetiam a barra de baixo, ordem limpa (Descobrir conteúdo, Continuar lendo e assistindo, Animes da temporada, Quero assistir depois, Sortear, Novidades e Seu universo), campo de pesquisa do Descobrir conteúdo em uma linha só, capas e cartões menores em todos os layouts e o bloco "Seu próximo universo" compacto, só quando não há nada pra continuar nem novidade.
+- "Incluir fontes 18+" saiu da busca global de anime e foi pra Configurações -> Navegar, já ativado; a busca lê essa preferência sem mostrar o interruptor na tela.
+- Tocar num anime da temporada (e a lupa de Fontes e o atalho do ícone) abre a busca global de anime em tela própria, igual à de mangá, já com o título buscando — sem empilhar outra lupa embaixo do cabeçalho do Navegar.
diff --git a/app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsBrowseScreen.kt b/app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsBrowseScreen.kt
index ac00a00..1fa3919 100644
--- a/app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsBrowseScreen.kt
+++ b/app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsBrowseScreen.kt
@@ -8,6 +8,7 @@ import androidx.compose.runtime.remember
 import androidx.compose.ui.platform.LocalContext
 import androidx.fragment.app.FragmentActivity
 import eu.kanade.presentation.more.settings.Preference
+import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
 import eu.kanade.tachiyomi.util.TraducaoAutomatica
 import eu.kanade.tachiyomi.util.system.AuthenticatorUtil.authenticate
 import kotlinx.serialization.Serializable
@@ -122,6 +123,19 @@ data object SettingsBrowseScreen : SearchableSettings {
                     Preference.PreferenceItem.InfoPreference(stringResource(MR.strings.content_warnings_info)),
                 ),
             ),
+            Preference.PreferenceGroup(
+                title = stringResource(MR.strings.ink_busca_global),
+                preferenceItems = listOf(
+                    Preference.PreferenceItem.SwitchPreference(
+                        preference = BuscaAnimePreferencias
+                            .preferenciaIncluirFontes18(context),
+                        title = stringResource(MR.strings.ink_incluir_fontes_18),
+                        subtitle = stringResource(
+                            MR.strings.ink_incluir_fontes_18_resumo,
+                        ),
+                    ),
+                ),
+            ),
             Preference.PreferenceGroup(
                 title = "Tradução automática (INKVERSE)",
                 preferenceItems = listOf(
diff --git a/app/src/main/java/eu/kanade/presentation/theme/AppLayoutTokens.kt b/app/src/main/java/eu/kanade/presentation/theme/AppLayoutTokens.kt
index 8072089..e7d6cc2 100644
--- a/app/src/main/java/eu/kanade/presentation/theme/AppLayoutTokens.kt
+++ b/app/src/main/java/eu/kanade/presentation/theme/AppLayoutTokens.kt
@@ -249,12 +249,12 @@ val AppLayout.gradienteDestaque: List<Color>
 // Espacamento entre secoes do Inicio e entre capas da grade.
 val AppLayout.espacamentoSecoes: Dp
     get() = when (this) {
-        AppLayout.INKVERSE -> 16.dp
-        AppLayout.NETFLIX -> 20.dp
-        AppLayout.CRUNCHYROLL -> 18.dp
-        AppLayout.KOTOTORO -> 20.dp
-        AppLayout.PRIME_VIDEO -> 18.dp
-        AppLayout.DISNEY -> 20.dp
+        AppLayout.INKVERSE -> 12.dp
+        AppLayout.NETFLIX -> 14.dp
+        AppLayout.CRUNCHYROLL -> 12.dp
+        AppLayout.KOTOTORO -> 14.dp
+        AppLayout.PRIME_VIDEO -> 12.dp
+        AppLayout.DISNEY -> 14.dp
     }
 
 val AppLayout.espacamentoGrade: Dp
@@ -282,12 +282,12 @@ val AppLayout.larguraMinimaGrade: Dp
 // Largura da capa nas fileiras do Inicio.
 val AppLayout.larguraCapaFileira: Dp
     get() = when (this) {
-        AppLayout.INKVERSE -> 110.dp
-        AppLayout.NETFLIX -> 132.dp
-        AppLayout.CRUNCHYROLL -> 124.dp
-        AppLayout.KOTOTORO -> 118.dp
-        AppLayout.PRIME_VIDEO -> 128.dp
-        AppLayout.DISNEY -> 128.dp
+        AppLayout.INKVERSE -> 96.dp
+        AppLayout.NETFLIX -> 112.dp
+        AppLayout.CRUNCHYROLL -> 104.dp
+        AppLayout.KOTOTORO -> 100.dp
+        AppLayout.PRIME_VIDEO -> 108.dp
+        AppLayout.DISNEY -> 108.dp
     }
 
 // Titulo de secao grande e forte, como nos streamings.
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt
index 61dfcf3..3a9af34 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt
@@ -12,9 +12,7 @@ import androidx.navigation3.runtime.result.ResultEffect
 import dev.zacsweers.metrox.viewmodel.metroViewModel
 import eu.kanade.presentation.components.TabbedScreen
 import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoState
-import eu.kanade.tachiyomi.ui.browse.anime.BuscarAnimeTemporadaEvent
 import eu.kanade.tachiyomi.ui.browse.anime.DivisaoMangasAnimes
-import eu.kanade.tachiyomi.ui.browse.anime.MostrarBuscaGlobalAnimeEvent
 import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab
 import eu.kanade.tachiyomi.ui.browse.anime.animeMigrateTab
 import eu.kanade.tachiyomi.ui.browse.anime.animeSourcesTab
@@ -93,24 +91,6 @@ fun BrowseTab() {
         mangaState.scrollToPage(1)
     }
 
-    // INKVERSE pacote 97: atalho Buscar anime abre
-    // a busca global de anime, em Animes -> Fontes.
-    ResultEffect<MostrarBuscaGlobalAnimeEvent> {
-        midia = 1
-        animeEstado.mostrarBuscaGlobal = true
-        animeState.scrollToPage(0)
-    }
-
-    // INKVERSE pacote 98: anime da temporada abre a
-    // busca global ja com o titulo, buscando nas
-    // fontes instaladas.
-    ResultEffect<BuscarAnimeTemporadaEvent> {
-        midia = 1
-        animeEstado.termoBuscaGlobalPendente = it.titulo
-        animeEstado.mostrarBuscaGlobal = true
-        animeState.scrollToPage(0)
-    }
-
     ResultEffect<Unit>(resultKey = TopLevelRoute.Browse.reselectEventKey) {
         navigator.push(GlobalSearchRoute())
     }
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt
index 1d43b8f..0090321 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt
@@ -14,6 +14,8 @@ import kotlinx.coroutines.CoroutineScope
 import kotlinx.coroutines.Dispatchers
 import kotlinx.coroutines.launch
 import kotlinx.coroutines.withContext
+import mihon.core.navigation.AnimeGlobalSearchRoute
+import mihon.core.navigation.LocalNavigator
 import mihon.icons.materialsymbols.MaterialSymbols
 import mihon.icons.materialsymbols.rounded.FilterList
 import mihon.icons.materialsymbols.rounded.Newspaper
@@ -59,7 +61,6 @@ class AnimeCatalogoState {
     var fontesDesativadas by mutableStateOf<Set<String>>(emptySet())
     var mostrarFiltroFontes by mutableStateOf(false)
     var mostrarFiltroExtensoes by mutableStateOf(false)
-    var mostrarBuscaGlobal by mutableStateOf(false)
 
     // INKVERSE pacote 98: titulo vindo dos animes da
     // temporada; a busca global abre com ele e ja
@@ -388,6 +389,7 @@ class AnimeCatalogoState {
 @Composable
 fun animeSourcesTab(estado: AnimeCatalogoState): TabContent {
     val context = LocalContext.current
+    val navigator = LocalNavigator.current
     val escopo = rememberCoroutineScope()
     return TabContent(
         titleRes = MR.strings.label_sources,
@@ -406,7 +408,7 @@ fun animeSourcesTab(estado: AnimeCatalogoState): TabContent {
             AppBar.Action(
                 title = stringResource(MR.strings.action_global_search),
                 icon = MaterialSymbols.Rounded.TravelExplore,
-                onClick = { estado.mostrarBuscaGlobal = true },
+                onClick = { navigator.push(AnimeGlobalSearchRoute()) },
             ),
             AppBar.Action(
                 title = stringResource(MR.strings.action_filter),
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt
index a9133e0..d95434b 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt
@@ -1,5 +1,6 @@
 package eu.kanade.tachiyomi.ui.browse.anime
 
+import android.content.Context
 import androidx.activity.compose.BackHandler
 import androidx.compose.foundation.background
 import androidx.compose.foundation.clickable
@@ -30,7 +31,6 @@ import androidx.compose.material3.Icon
 import androidx.compose.material3.IconButton
 import androidx.compose.material3.MaterialTheme
 import androidx.compose.material3.OutlinedTextField
-import androidx.compose.material3.Switch
 import androidx.compose.material3.Text
 import androidx.compose.material3.TextButton
 import androidx.compose.runtime.Composable
@@ -59,6 +59,7 @@ import coil3.compose.AsyncImage
 import eu.kanade.tachiyomi.animesource.model.AnimeFilter
 import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
 import eu.kanade.tachiyomi.animesource.model.SAnime
+import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
 import eu.kanade.tachiyomi.util.TraducaoAutomatica
 import kotlinx.coroutines.CancellationException
 import kotlinx.coroutines.Dispatchers
@@ -78,6 +79,7 @@ import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
 import mihon.icons.materialsymbols.rounded.Close
 import mihon.icons.materialsymbols.rounded.Search
 import tachiyomi.i18n.MR
+import tachiyomi.presentation.core.components.material.Scaffold
 import tachiyomi.presentation.core.i18n.stringResource
 
 // INKVERSE - Busca global de animes (auditoria 31).
@@ -110,10 +112,38 @@ private const val FONTES_AO_MESMO_TEMPO = 4
 // pelo botao "Abrir fonte" do cabecalho do grupo.
 private const val RESULTADOS_POR_FONTE = 30
 
+// INKVERSE pacote 163: tela propria da busca global de anime,
+// aberta pela lupa de Fontes, pelo atalho do icone e ao tocar num
+// anime da temporada (ja com o titulo, buscando). Sem o cabecalho
+// e as abas do Navegar por cima, como a busca global de manga.
+@Composable
+fun AnimeBuscaGlobalScreen(termoInicial: String = "") {
+    val context = LocalContext.current
+    val navigator = LocalNavigator.current
+    val estado = remember {
+        AnimeCatalogoState().apply {
+            termoBuscaGlobalPendente = termoInicial.ifBlank { null }
+            fontesDesativadas = context
+                .getSharedPreferences(AnimeFontes.PREFS_ANIME, Context.MODE_PRIVATE)
+                .getStringSet("fontes_desativadas", emptySet())
+                .orEmpty()
+                .toSet()
+        }
+    }
+    Scaffold { contentPadding ->
+        AnimeBuscaGlobalContent(
+            estado = estado,
+            contentPadding = contentPadding,
+            onVoltar = { navigator.pop() },
+        )
+    }
+}
+
 @Composable
 fun AnimeBuscaGlobalContent(
     estado: AnimeCatalogoState,
     contentPadding: PaddingValues,
+    onVoltar: (() -> Unit)? = null,
 ) {
     val context = LocalContext.current
     val navigator = LocalNavigator.current
@@ -124,8 +154,11 @@ fun AnimeBuscaGlobalContent(
         mutableStateOf(estado.termoBuscaGlobalPendente.orEmpty())
     }
     var termoBuscado by remember { mutableStateOf("") }
-    var incluirAdultas by remember {
-        mutableStateOf(estado.soAdultasFontes)
+    // INKVERSE pacote 163: o interruptor saiu daqui e foi pra
+    // Configuracoes -> Navegar, ja ativado; a busca so le a
+    // preferencia guardada.
+    val incluirAdultas = remember {
+        BuscaAnimePreferencias.incluirFontes18(context)
     }
     // INKVERSE pacote 103: mesma escolha guardada
     // da Biblioteca de animes.
@@ -141,7 +174,7 @@ fun AnimeBuscaGlobalContent(
 
     fun voltar() {
         tarefa?.cancel()
-        estado.mostrarBuscaGlobal = false
+        onVoltar?.invoke()
     }
 
     fun abrirAnime(fonte: FonteAnimeCarregada, anime: SAnime) {
@@ -295,6 +328,7 @@ fun AnimeBuscaGlobalContent(
     Column(
         modifier = Modifier
             .fillMaxSize()
+            .padding(top = contentPadding.calculateTopPadding())
             .padding(horizontal = 16.dp),
     ) {
         Row(
@@ -374,26 +408,6 @@ fun AnimeBuscaGlobalContent(
                 Text(text = stringResource(MR.strings.ink_buscar), color = Color.White)
             }
         }
-        Row(
-            modifier = Modifier.fillMaxWidth(),
-            verticalAlignment = Alignment.CenterVertically,
-        ) {
-            Text(
-                text = stringResource(MR.strings.ink_incluir_fontes_18),
-                style = MaterialTheme.typography.bodyMedium,
-                color = MaterialTheme.colorScheme.onSurface,
-                modifier = Modifier.weight(1f),
-            )
-            Switch(
-                checked = incluirAdultas,
-                onCheckedChange = { novo ->
-                    incluirAdultas = novo
-                    if (termoBuscado.isNotBlank()) {
-                        executarBusca(termoBuscado, novo)
-                    }
-                },
-            )
-        }
         Row(
             horizontalArrangement = Arrangement.spacedBy(8.dp),
             modifier = Modifier.padding(top = 4.dp),
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDivisaoMidia.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDivisaoMidia.kt
index 9e77475..ce84c8e 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDivisaoMidia.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDivisaoMidia.kt
@@ -127,11 +127,3 @@ private fun OpcaoDivisao(
 // estes eventos e a tela certa abre ja em Animes,
 // mesmo com o app aberto em Mangas.
 data object MostrarAnimesBibliotecaEvent
-
-data object MostrarBuscaGlobalAnimeEvent
-
-// INKVERSE pacote 98: tocar num anime da temporada
-// (item 27 do PDF de sugestoes) abre a busca global
-// de anime ja com o titulo e buscando nas fontes
-// instaladas.
-data class BuscarAnimeTemporadaEvent(val titulo: String)
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFontesTab.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFontesTab.kt
index 5aa8770..165a138 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFontesTab.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFontesTab.kt
@@ -260,14 +260,6 @@ internal fun AnimeFontesContent(estado: AnimeCatalogoState, contentPadding: Padd
         return
     }
 
-    if (estado.mostrarBuscaGlobal) {
-        AnimeBuscaGlobalContent(
-            estado = estado,
-            contentPadding = contentPadding,
-        )
-        return
-    }
-
     Column(modifier = Modifier.fillMaxSize()) {
         if (estado.carregandoFontes) {
             Text(
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimesTemporada.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimesTemporada.kt
index ec53857..c2bb938 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimesTemporada.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimesTemporada.kt
@@ -317,7 +317,7 @@ fun SecaoAnimesTemporada(onBuscar: (String) -> Unit) {
                 }
             }
             else -> {
-                LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
+                LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                     items(animes, key = { it.tituloBusca }) { anime ->
                         CartaoAnimeTemporada(
                             anime = anime,
@@ -335,7 +335,7 @@ private fun CartaoAnimeTemporada(
     anime: AnimeTemporada,
     onClick: () -> Unit,
 ) {
-    Column(modifier = Modifier.width(110.dp)) {
+    Column(modifier = Modifier.width(92.dp)) {
         Box(
             modifier = Modifier
                 .fillMaxWidth()
@@ -363,7 +363,7 @@ private fun CartaoAnimeTemporada(
                 )
             }
         }
-        Spacer(Modifier.height(6.dp))
+        Spacer(Modifier.height(4.dp))
         Text(
             text = anime.titulo,
             style = MaterialTheme.typography.bodySmall,
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/QueroAssistirDepois.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/QueroAssistirDepois.kt
index 0c69503..1110f98 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/QueroAssistirDepois.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/QueroAssistirDepois.kt
@@ -116,7 +116,7 @@ private fun CartaoQueroAssistirDepois(
     onTirarDaLista: () -> Unit,
 ) {
     var menuAberto by remember { mutableStateOf(false) }
-    Column(modifier = Modifier.width(120.dp)) {
+    Column(modifier = Modifier.width(100.dp)) {
         Box(
             modifier = Modifier
                 .fillMaxWidth()
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/SortearEpisodio.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/SortearEpisodio.kt
index d5845d8..ee7f77a 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/SortearEpisodio.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/SortearEpisodio.kt
@@ -108,8 +108,8 @@ fun SecaoSortearEpisodio() {
         },
     ) {
         Row(
-            modifier = Modifier.padding(16.dp),
-            horizontalArrangement = Arrangement.spacedBy(16.dp),
+            modifier = Modifier.padding(12.dp),
+            horizontalArrangement = Arrangement.spacedBy(12.dp),
             verticalAlignment = Alignment.CenterVertically,
         ) {
             Column(
@@ -127,7 +127,7 @@ fun SecaoSortearEpisodio() {
                     } else {
                         stringResource(MR.strings.ink_sortear_descricao)
                     },
-                    style = MaterialTheme.typography.bodyMedium,
+                    style = MaterialTheme.typography.bodySmall,
                     color = MaterialTheme.colorScheme.onSurfaceVariant,
                 )
             }
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt
index 4d4b104..a5e528f 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt
@@ -69,10 +69,8 @@ import eu.kanade.tachiyomi.R
 import eu.kanade.tachiyomi.ui.browse.BrowseShowExtensionsEvent
 import eu.kanade.tachiyomi.ui.browse.BrowseTab
 import eu.kanade.tachiyomi.ui.browse.anime.BibliotecaComAnimes
-import eu.kanade.tachiyomi.ui.browse.anime.BuscarAnimeTemporadaEvent
 import eu.kanade.tachiyomi.ui.browse.anime.HistoricoComAnimes
 import eu.kanade.tachiyomi.ui.browse.anime.MostrarAnimesBibliotecaEvent
-import eu.kanade.tachiyomi.ui.browse.anime.MostrarBuscaGlobalAnimeEvent
 import eu.kanade.tachiyomi.ui.inicio.InicioTab
 import eu.kanade.tachiyomi.ui.library.LibrarySearchEvent
 import eu.kanade.tachiyomi.ui.more.MoreTab
@@ -82,6 +80,7 @@ import kotlinx.coroutines.flow.combine
 import kotlinx.serialization.Serializable
 import mihon.app.di.appGraph
 import mihon.core.navigation.AnimeDownloadsRoute
+import mihon.core.navigation.AnimeGlobalSearchRoute
 import mihon.core.navigation.DownloadQueueRoute
 import mihon.core.navigation.LocalNavigator
 import mihon.core.navigation.MangaRoute
@@ -300,15 +299,16 @@ fun HomeScreen() {
             }
             is TabEvent.More -> TopLevelRoute.More
             TabEvent.AnimeDownloads -> TopLevelRoute.Inicio
+            // INKVERSE pacote 163: a busca global de anime e tela
+            // propria; abre direto nela, sem trocar de aba nem
+            // empilhar outra lupa no Navegar.
             TabEvent.AnimeSearch -> {
-                resultEventBus.sendResult(MostrarBuscaGlobalAnimeEvent)
-                TopLevelRoute.Browse
+                navigator.push(AnimeGlobalSearchRoute())
+                tabNavigator.current
             }
             is TabEvent.AnimeSearchQuery -> {
-                resultEventBus.sendResult(
-                    BuscarAnimeTemporadaEvent(it.titulo),
-                )
-                TopLevelRoute.Browse
+                navigator.push(AnimeGlobalSearchRoute(it.titulo))
+                tabNavigator.current
             }
         }
         tabNavigator.replaceAll(route)
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt
index 0dabf0e..f94fa37 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt
@@ -17,11 +17,9 @@ import androidx.compose.foundation.lazy.items
 import androidx.compose.foundation.rememberScrollState
 import androidx.compose.foundation.shape.RoundedCornerShape
 import androidx.compose.foundation.verticalScroll
-import androidx.compose.material3.Button
 import androidx.compose.material3.Card
 import androidx.compose.material3.CardDefaults
 import androidx.compose.material3.MaterialTheme
-import androidx.compose.material3.OutlinedButton
 import androidx.compose.material3.SnackbarHost
 import androidx.compose.material3.SnackbarHostState
 import androidx.compose.material3.Text
@@ -53,7 +51,6 @@ import eu.kanade.presentation.theme.espacamentoSecoes
 import eu.kanade.presentation.theme.gradienteDestaque
 import eu.kanade.presentation.theme.gradienteHeroi
 import eu.kanade.presentation.theme.larguraCapaFileira
-import eu.kanade.presentation.theme.tituloSecaoGrande
 import eu.kanade.tachiyomi.R
 import eu.kanade.tachiyomi.ui.browse.anime.SecaoAnimesTemporada
 import eu.kanade.tachiyomi.ui.browse.anime.SecaoQueroAssistirDepois
@@ -66,6 +63,7 @@ import eu.kanade.tachiyomi.ui.main.MainActivity
 import eu.kanade.tachiyomi.ui.reader.ReaderActivity
 import eu.kanade.tachiyomi.ui.updates.UpdatesViewModel
 import kotlinx.coroutines.flow.collectLatest
+import mihon.core.navigation.AnimeGlobalSearchRoute
 import mihon.core.navigation.LocalNavigator
 import mihon.core.navigation.MangaRoute
 import tachiyomi.core.common.i18n.stringResource
@@ -140,7 +138,7 @@ fun InicioTab() {
                 .background(Brush.verticalGradient(layout.gradienteHeroi))
                 .padding(contentPadding)
                 .verticalScroll(rememberScrollState())
-                .padding(16.dp),
+                .padding(horizontal = 12.dp, vertical = 8.dp),
             verticalArrangement = Arrangement.spacedBy(layout.espacamentoSecoes),
         ) {
             val agora = remember { Calendar.getInstance() }
@@ -157,80 +155,54 @@ fun InicioTab() {
                     .replaceFirstChar { it.uppercase() }
             }
 
-            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
+            Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                 SaudacaoTexto(saudacao)
                 Text(
                     text = dataHoje,
-                    style = MaterialTheme.typography.bodyMedium,
+                    style = MaterialTheme.typography.bodySmall,
                     color = MaterialTheme.colorScheme.onSurfaceVariant,
                 )
             }
 
-            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
-                item {
-                    OutlinedButton(
-                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) },
-                    ) {
-                        Text(stringResource(MR.strings.ink_biblioteca))
-                    }
-                }
-                item {
-                    OutlinedButton(
-                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.History) },
-                    ) {
-                        Text(stringResource(MR.strings.ink_historico))
-                    }
-                }
-                item {
-                    OutlinedButton(
-                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Browse()) },
-                    ) {
-                        Text(stringResource(MR.strings.ink_navegar))
-                    }
-                }
-                item {
-                    OutlinedButton(
-                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Updates) },
-                    ) {
-                        Text(stringResource(MR.strings.ink_atualizacoes))
-                    }
-                }
-            }
-
             SecaoDescoberta()
 
             SecaoContinuarUnificado()
 
-            SecaoQueroAssistirDepois()
-
-            SecaoSortearEpisodio()
-
             SecaoAnimesTemporada(
                 onBuscar = { titulo ->
-                    resultEventBus.sendResult<TabEvent>(
-                        TabEvent.AnimeSearchQuery(titulo),
-                    )
+                    navigator.push(AnimeGlobalSearchRoute(titulo))
                 },
             )
 
-            if (recentes != null && recentes.isEmpty()) {
-                Text(
-                    stringResource(MR.strings.ink_seu_proximo_universo_comeca_aqui),
-                    style = MaterialTheme.typography.headlineMedium,
-                )
-                Text(stringResource(MR.strings.ink_leia_um_quadrinho_e_ele))
-                Button(onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) }) {
-                    Text(stringResource(MR.strings.ink_abrir_a_biblioteca))
+            SecaoQueroAssistirDepois()
+
+            SecaoSortearEpisodio()
+
+            if (recentes != null && recentes.isEmpty() && novidades.isEmpty()) {
+                Row(verticalAlignment = Alignment.CenterVertically) {
+                    Column(modifier = Modifier.weight(1f)) {
+                        Text(
+                            stringResource(MR.strings.ink_seu_proximo_universo_comeca_aqui),
+                            style = MaterialTheme.typography.titleSmall,
+                            fontWeight = FontWeight.Bold,
+                        )
+                        Text(
+                            stringResource(MR.strings.ink_leia_um_quadrinho_e_ele),
+                            style = MaterialTheme.typography.bodySmall,
+                            color = MaterialTheme.colorScheme.onSurfaceVariant,
+                        )
+                    }
+                    TextButton(
+                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) },
+                    ) {
+                        Text(stringResource(MR.strings.ink_abrir_a_biblioteca))
+                    }
                 }
             }
             Row(verticalAlignment = Alignment.CenterVertically) {
                 Text(
                     text = stringResource(MR.strings.ink_novidades_pra_voce),
-                    style = if (layout.tituloSecaoGrande) {
-                        MaterialTheme.typography.titleLarge
-                    } else {
-                        MaterialTheme.typography.titleMedium
-                    },
+                    style = MaterialTheme.typography.titleMedium,
                     fontWeight = FontWeight.Bold,
                     modifier = Modifier.weight(1f),
                 )
@@ -288,18 +260,18 @@ fun InicioTab() {
                 ),
             ) {
                 Column(
-                    modifier = Modifier.padding(16.dp),
-                    verticalArrangement = Arrangement.spacedBy(6.dp),
+                    modifier = Modifier.padding(12.dp),
+                    verticalArrangement = Arrangement.spacedBy(4.dp),
                 ) {
                     Text(
                         text = stringResource(MR.strings.ink_seu_universo),
-                        style = MaterialTheme.typography.titleMedium,
+                        style = MaterialTheme.typography.titleSmall,
                         fontWeight = FontWeight.Bold,
                     )
                     Text(
                         text = "${dashboard.recentlyReadWorkCount} obras acessadas recentemente · " +
                             "${dashboard.newChapterCount} capítulos novos esperando",
-                        style = MaterialTheme.typography.bodyMedium,
+                        style = MaterialTheme.typography.bodySmall,
                         color = MaterialTheme.colorScheme.onSurfaceVariant,
                     )
                 }
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/SaudacaoTexto.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/SaudacaoTexto.kt
index 50fdc23..a6c1548 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/SaudacaoTexto.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/SaudacaoTexto.kt
@@ -32,7 +32,7 @@ fun SaudacaoTexto(saudacao: String) {
 
     Text(
         text = if (nome.isNullOrEmpty()) saudacao else "$saudacao, $nome",
-        style = MaterialTheme.typography.headlineMedium,
+        style = MaterialTheme.typography.titleLarge,
         fontWeight = FontWeight.Bold,
         modifier = Modifier.clickable {
             digitado = nome.orEmpty()
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/continuefeed/SecaoContinuarUnificado.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/continuefeed/SecaoContinuarUnificado.kt
index a3c58c1..36a03be 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/continuefeed/SecaoContinuarUnificado.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/continuefeed/SecaoContinuarUnificado.kt
@@ -115,7 +115,7 @@ fun SecaoContinuarUnificado() {
         actionError?.let { message ->
             Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
         }
-        LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
+        LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
             items(visibleEntries, key = { it.stableKey }) { entry ->
                 CartaoProgressoUnificado(
                     entry = entry,
@@ -169,7 +169,7 @@ private fun CartaoProgressoUnificado(
     isActive: Boolean,
     onClick: () -> Unit,
 ) {
-    Column(modifier = Modifier.width(164.dp)) {
+    Column(modifier = Modifier.width(132.dp)) {
         Box(
             modifier = Modifier
                 .fillMaxWidth()
@@ -195,7 +195,7 @@ private fun CartaoProgressoUnificado(
             }
             Box(
                 modifier = Modifier
-                    .size(38.dp)
+                    .size(30.dp)
                     .clip(CircleShape)
                     .background(Color.Black.copy(alpha = 0.58f)),
                 contentAlignment = Alignment.Center,
diff --git a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt
index 30f8411..c5824a5 100644
--- a/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt
+++ b/app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt
@@ -43,20 +43,28 @@ fun SecaoDescoberta() {
     val navigator = LocalNavigator.current
     val state by viewModel.state.collectAsStateWithLifecycle()
 
-    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
+    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
         Text("Descobrir conteúdo", style = MaterialTheme.typography.titleMedium)
-        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
+        Row(
+            horizontalArrangement = Arrangement.spacedBy(8.dp),
+            verticalAlignment = Alignment.CenterVertically,
+        ) {
             OutlinedTextField(
                 value = state.query,
                 onValueChange = viewModel::updateQuery,
-                modifier = Modifier.weight(1f),
+                modifier = Modifier.weight(1f).height(52.dp),
                 singleLine = true,
-                label = { Text("Pesquisar mangás e quadrinhos") },
+                placeholder = {
+                    Text(
+                        "Pesquisar mangás e quadrinhos",
+                        maxLines = 1,
+                    )
+                },
             )
             Button(
                 onClick = viewModel::search,
                 enabled = !state.isSearching && state.query.isNotBlank(),
-                modifier = Modifier.padding(top = 8.dp),
+                modifier = Modifier.height(52.dp),
             ) { Text("Buscar") }
         }
 
@@ -128,7 +136,7 @@ fun SecaoDescoberta() {
                     ),
                 ) {
                     Row(
-                        modifier = Modifier.padding(12.dp),
+                        modifier = Modifier.padding(10.dp),
                         horizontalArrangement = Arrangement.spacedBy(12.dp),
                     ) {
                         if (!item.coverUrl.isNullOrBlank()) {
@@ -137,13 +145,13 @@ fun SecaoDescoberta() {
                                 contentDescription = "Capa de ${item.title}",
                                 contentScale = ContentScale.Crop,
                                 modifier = Modifier
-                                    .width(76.dp)
-                                    .height(108.dp)
+                                    .width(56.dp)
+                                    .height(80.dp)
                                     .clip(RoundedCornerShape(8.dp)),
                             )
                         } else {
                             Card(
-                                modifier = Modifier.width(76.dp).height(108.dp),
+                                modifier = Modifier.width(56.dp).height(80.dp),
                                 shape = RoundedCornerShape(8.dp),
                                 colors = CardDefaults.cardColors(
                                     containerColor = MaterialTheme.colorScheme.surfaceContainerHighest,
diff --git a/app/src/main/java/eu/kanade/tachiyomi/util/BuscaAnimePreferencias.kt b/app/src/main/java/eu/kanade/tachiyomi/util/BuscaAnimePreferencias.kt
new file mode 100644
index 0000000..2331232
--- /dev/null
+++ b/app/src/main/java/eu/kanade/tachiyomi/util/BuscaAnimePreferencias.kt
@@ -0,0 +1,76 @@
+package eu.kanade.tachiyomi.util
+
+import android.content.Context
+import android.content.SharedPreferences
+import kotlinx.coroutines.CoroutineScope
+import kotlinx.coroutines.flow.Flow
+import kotlinx.coroutines.flow.MutableStateFlow
+import kotlinx.coroutines.flow.StateFlow
+import tachiyomi.core.common.preference.Preference
+
+// INKVERSE pacote 163: "Incluir fontes 18+" da busca global de
+// anime saiu da tela de busca e foi pra Configuracoes -> Navegar,
+// ja ativado (pedido do Jefferson nos prints de 2026-12-30).
+// Antes a escolha vivia so na tela e nascia desligada a cada
+// abertura; agora e preferencia guardada, ligada por padrao, e
+// quem desligar nas configuracoes fica desligado.
+object BuscaAnimePreferencias {
+
+    private const val PREFS = "inkverse_busca_anime"
+    private const val CHAVE_INCLUIR_18 = "incluir_fontes_18"
+
+    fun incluirFontes18(context: Context): Boolean {
+        return prefs(context).getBoolean(CHAVE_INCLUIR_18, true)
+    }
+
+    fun preferenciaIncluirFontes18(context: Context): Preference<Boolean> {
+        return PreferenciaLocal(
+            prefs = prefs(context),
+            chave = CHAVE_INCLUIR_18,
+            padrao = true,
+            ler = { p, chave, padrao -> p.getBoolean(chave, padrao) },
+            gravar = { editor, chave, valor -> editor.putBoolean(chave, valor) },
+        )
+    }
+
+    private fun prefs(context: Context): SharedPreferences {
+        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
+    }
+
+    // Preferencia simples sobre o SharedPreferences proprio, no
+    // formato que a tela de configuracoes do app espera (mesmo
+    // padrao da traducao automatica).
+    private class PreferenciaLocal<T>(
+        private val prefs: SharedPreferences,
+        private val chave: String,
+        private val padrao: T,
+        private val ler: (SharedPreferences, String, T) -> T,
+        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,
+    ) : Preference<T> {
+        private val fluxo = MutableStateFlow(get())
+
+        override fun key(): String = chave
+
+        override fun get(): T = ler(prefs, chave, padrao)
+
+        override fun set(value: T) {
+            val editor = prefs.edit()
+            gravar(editor, chave, value)
+            editor.apply()
+            fluxo.value = value
+        }
+
+        override fun isSet(): Boolean = prefs.contains(chave)
+
+        override fun delete() {
+            prefs.edit().remove(chave).apply()
+            fluxo.value = padrao
+        }
+
+        override fun defaultValue(): T = padrao
+
+        override fun changes(): Flow<T> = fluxo
+
+        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo
+    }
+}
diff --git a/app/src/main/java/mihon/core/navigation/AppNavGraph.kt b/app/src/main/java/mihon/core/navigation/AppNavGraph.kt
index 92d6346..952e58b 100644
--- a/app/src/main/java/mihon/core/navigation/AppNavGraph.kt
+++ b/app/src/main/java/mihon/core/navigation/AppNavGraph.kt
@@ -24,6 +24,7 @@ import eu.kanade.presentation.more.settings.screen.data.RestoreBackupScreen
 import eu.kanade.presentation.more.settings.screen.debug.BackupSchemaScreen
 import eu.kanade.presentation.more.settings.screen.debug.DebugInfoScreen
 import eu.kanade.presentation.more.settings.screen.debug.WorkerInfoScreen
+import eu.kanade.tachiyomi.ui.browse.anime.AnimeBuscaGlobalScreen
 import eu.kanade.tachiyomi.ui.browse.anime.AnimeDetailsScreen
 import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloadsScreen
 import eu.kanade.tachiyomi.ui.browse.anime.AnimeSourceScreen
@@ -107,6 +108,9 @@ fun EntryProviderScope<NavKey>.appEntries() {
     entry<AnimeSourceRoute> { route ->
         AnimeSourceScreen(route.sourceId, route.recentes)
     }
+    entry<AnimeGlobalSearchRoute> { route ->
+        AnimeBuscaGlobalScreen(route.searchQuery)
+    }
     entry<AnimeDetailsRoute> { route ->
         AnimeDetailsScreen(route.sourceId, route.animeUrl)
     }
diff --git a/core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt b/core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt
index 0534f92..e50010a 100644
--- a/core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt
+++ b/core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt
@@ -62,6 +62,15 @@ data class AnimeSourceRoute(
     val recentes: Boolean = false,
 ) : NavKey
 
+// INKVERSE pacote 163: busca global de anime em tela propria,
+// igual a busca global de manga (GlobalSearchRoute). Antes ela
+// abria embutida na aba Fontes, embaixo do cabecalho do Navegar,
+// e tocar num anime da temporada empilhava essa segunda lupa.
+@Serializable
+data class AnimeGlobalSearchRoute(
+    val searchQuery: String = "",
+) : NavKey
+
 @Serializable
 data class AnimeDetailsRoute(
     val sourceId: Long,
diff --git a/i18n/src/commonMain/moko-resources/base/strings.xml b/i18n/src/commonMain/moko-resources/base/strings.xml
index 1881901..af14ad8 100644
--- a/i18n/src/commonMain/moko-resources/base/strings.xml
+++ b/i18n/src/commonMain/moko-resources/base/strings.xml
@@ -1496,6 +1496,7 @@
     <string name="ink_imagem_e_decodificador">Image and decoder</string>
     <string name="ink_imagem_mais_nitida_ao_ampliar_ewa_lanczos">Sharper image when upscaling (ewa_lanczos); uses more battery</string>
     <string name="ink_incluir_fontes_18">Include 18+ sources</string>
+    <string name="ink_incluir_fontes_18_resumo">Adult anime sources also enter the global anime search.</string>
     <string name="ink_ingles_primeiro">English first</string>
     <string name="ink_iniciados">Started</string>
     <string name="ink_iniciar">Start</string>
diff --git a/i18n/src/commonMain/moko-resources/pt-rBR/strings.xml b/i18n/src/commonMain/moko-resources/pt-rBR/strings.xml
index 5d7d5d9..172a2cd 100644
--- a/i18n/src/commonMain/moko-resources/pt-rBR/strings.xml
+++ b/i18n/src/commonMain/moko-resources/pt-rBR/strings.xml
@@ -1303,6 +1303,7 @@
     <string name="ink_imagem_e_decodificador">Imagem e decodificador</string>
     <string name="ink_imagem_mais_nitida_ao_ampliar_ewa_lanczos">Imagem mais nítida ao ampliar (ewa_lanczos); usa mais bateria</string>
     <string name="ink_incluir_fontes_18">Incluir fontes 18+</string>
+    <string name="ink_incluir_fontes_18_resumo">Fontes adultas de anime também entram na busca global de anime.</string>
     <string name="ink_ingles_primeiro">Inglês primeiro</string>
     <string name="ink_iniciados">Iniciados</string>
     <string name="ink_iniciar">Iniciar</string>
diff --git a/i18n/src/commonMain/moko-resources/pt/strings.xml b/i18n/src/commonMain/moko-resources/pt/strings.xml
index 16c4089..52ddc7c 100644
--- a/i18n/src/commonMain/moko-resources/pt/strings.xml
+++ b/i18n/src/commonMain/moko-resources/pt/strings.xml
@@ -1220,6 +1220,7 @@
     <string name="ink_imagem_e_decodificador">Imagem e decodificador</string>
     <string name="ink_imagem_mais_nitida_ao_ampliar_ewa_lanczos">Imagem mais nítida ao ampliar (ewa_lanczos); usa mais bateria</string>
     <string name="ink_incluir_fontes_18">Incluir fontes 18+</string>
+    <string name="ink_incluir_fontes_18_resumo">Fontes adultas de anime também entram na busca global de anime.</string>
     <string name="ink_ingles_primeiro">Inglês primeiro</string>
     <string name="ink_iniciados">Iniciados</string>
     <string name="ink_iniciar">Iniciar</string>
'''

def parse_patch(patch):
    files = []
    current = None
    hunk = None
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            current = {"path": None, "hunks": [], "new_file": False}
            files.append(current)
            hunk = None
        elif line.startswith("new file"):
            current["new_file"] = True
        elif line.startswith("+++ b/"):
            current["path"] = line[6:]
        elif line.startswith("@@ "):
            hunk = {"old": [], "new": []}
            current["hunks"].append(hunk)
        elif hunk is not None and line[:1] in (" ", "+", "-"):
            if line[0] in (" ", "-"):
                hunk["old"].append(line[1:])
            if line[0] in (" ", "+"):
                hunk["new"].append(line[1:])
    return files


def main():
    root = pathlib.Path.cwd()
    changelog = root / "CHANGELOG.md"
    if not changelog.exists() or "pacote 162" not in changelog.read_text(
        encoding="utf-8"
    ):
        print("ERRO: pacote 162 nao aplicado; nada foi escrito.")
        return 1
    planned = {}
    for entry in parse_patch(PATCH):
        path = entry["path"]
        target = root / path
        if entry["new_file"]:
            content = "\n".join(entry["hunks"][0]["new"]) + "\n"
            if target.exists():
                if target.read_text(encoding="utf-8") == content:
                    print("ja aplicado:", path)
                    continue
                print("ERRO: arquivo existente diferente:", path)
                return 1
            planned[path] = content
            continue
        if not target.exists():
            print("ERRO: arquivo nao encontrado:", path)
            return 1
        text = target.read_text(encoding="utf-8")
        original = text
        for hunk in entry["hunks"]:
            old = "\n".join(hunk["old"])
            new = "\n".join(hunk["new"])
            if new and text.count(new) == 1 and old in new:
                continue
            elif text.count(old) == 1:
                text = text.replace(old, new)
            elif new and text.count(new) == 1:
                continue
            elif not new and old not in text:
                continue
            else:
                print("ERRO: trecho nao confere em", path)
                print("Nada foi escrito.")
                return 1
        if text == original:
            print("ja aplicado:", path)
        else:
            planned[path] = text
    for path, content in planned.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print("aplicado:", path)
    print("Pacote 163 pronto:", len(planned), "arquivo(s) alterado(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
