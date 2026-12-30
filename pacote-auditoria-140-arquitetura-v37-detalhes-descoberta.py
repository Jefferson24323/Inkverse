#!/usr/bin/env python3
# INKVERSE pacote 140 - arquitetura v37: detalhes
# individuais na descoberta (rota + tela de detalhes da
# obra). Construido sobre o main com pacotes 11-139; nao
# desfaz nada. MUDA A TELA.
# Conferido no main (0ef65a1, 139 na raiz aplicando;
# ancoras pos-139 aplicadas no clone): AppRoutes usa
# @Serializable/NavKey (BrowseSourceRoute como modelo);
# AppNavGraph entry<...> padrao; appGraph.sourceManager
# existe e getOrStub(sourceId) e suspend, devolvendo
# Source (stub nao e HttpSource, cai no erro da tela);
# SManga.create()/status Int com constantes/genres/
# description/thumbnail_url; navigator.pop() existe.
# AJUSTE IMPORTANTE vs zip: fetchMangaDetails e
# fetchChapterList devolvem Observable (API depreciada),
# nao o valor direto como o zip chamava - nao compilaria.
# A tela usa a API suspensa atual getMangaUpdate(seed,
# emptyList(), fetchDetails = true, fetchChapters = true)
# e update.manga()/update.chapters(), como o
# UpdateMangaFromRemote; falha nos capitulos mantem os
# detalhes (lista vazia), como o doc pede.
# Outros ajustes: CancellationException relancada (o catch
# generico do zip engolia o cancelamento); imports da
# tela nova e do AppNavGraph reordenados pro spotless (o
# zip punha o import da tela entre browse.source e
# globalsearch); status exibido com rotulo em portugues
# em vez do numero cru; linha do navigator.push quebrada
# (<=120, licao do 113); textos fixos em portugues
# (limite do pacote 75).
# Limites: obra nao entra na biblioteca e capitulos nao
# abrem o leitor; adicionar a biblioteca e a proxima
# integracao (NetworkToLocalManga).
# Doc verbatim do zip. Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 36 aplicada antes. Rodar de
# novo nao duplica; arquivo diferente ou ancora nao unica
# aborta sem escrever (confere tudo antes).

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/DISCOVERY-DETAILS-STEP-37.md': '# INKVERSE — etapa 37: detalhes individuais na descoberta\n\n## Entrega\n\nA descoberta passa a navegar para `DiscoveryMangaDetailsRoute(sourceId, mangaUrl, title)`. A tela resolve a fonte instalada através do `SourceManager`, consulta `fetchMangaDetails` e tenta carregar `fetchChapterList` em IO.\n\n## Dados exibidos\n\n- Capa e título;\n- Autor e artista, quando fornecidos;\n- Status e gêneros;\n- Sinopse (ou aviso quando ausente);\n- Lista de capítulos e quantidade retornada.\n\n## Comportamento de falha\n\nFonte ausente/incompatível e falhas de consulta são exibidas como erro na tela. Falha ao buscar capítulos mantém os detalhes e mostra lista vazia.\n\n## Limitações conhecidas\n\nA obra ainda não é inserida na base local, não aparece na biblioteca e os capítulos ainda não navegam para o leitor. A ação de adicionar à biblioteca fica para a integração seguinte com `NetworkToLocalManga` e o fluxo já existente de leitura. A compilação precisa ser confirmada em ambiente com a distribuição Gradle disponível.\n', 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt': 'package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.material3.Button\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.unit.dp\nimport coil3.compose.AsyncImage\nimport eu.kanade.tachiyomi.source.model.SChapter\nimport eu.kanade.tachiyomi.source.model.SManga\nimport eu.kanade.tachiyomi.source.online.HttpSource\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport mihon.app.di.appGraph\nimport mihon.core.navigation.LocalNavigator\n\nprivate data class DiscoveryMangaDetailsState(\n    val manga: SManga? = null,\n    val chapters: List<SChapter> = emptyList(),\n    val loading: Boolean = true,\n    val error: String? = null,\n)\n\n// Textos fixos em português (limite do pacote 75: extração pra\n// recursos de idioma fica pra uma passada futura).\n@Composable\nfun DiscoveryMangaDetailsScreen(sourceId: Long, mangaUrl: String, title: String) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n    var state by remember(sourceId, mangaUrl) { mutableStateOf(DiscoveryMangaDetailsState()) }\n\n    LaunchedEffect(sourceId, mangaUrl) {\n        state = DiscoveryMangaDetailsState()\n        try {\n            val source = context.appGraph.sourceManager.getOrStub(sourceId) as? HttpSource\n                ?: error("Esta fonte não está disponível ou não é uma fonte online.")\n            val result = withContext(Dispatchers.IO) {\n                val seed = SManga.create().apply {\n                    url = mangaUrl\n                    this.title = title\n                }\n                // API suspensa atual (fetchMangaDetails/fetchChapterList\n                // devolvem Observable e estão depreciadas).\n                val update = source.getMangaUpdate(\n                    manga = seed,\n                    chapters = emptyList(),\n                    fetchDetails = true,\n                    fetchChapters = true,\n                )\n                val details = update.manga()\n                val chapters = try {\n                    update.chapters()\n                } catch (error: CancellationException) {\n                    throw error\n                } catch (error: Exception) {\n                    // Falha nos capítulos mantém os detalhes.\n                    emptyList()\n                }\n                details to chapters\n            }\n            state = DiscoveryMangaDetailsState(result.first, result.second, loading = false)\n        } catch (error: CancellationException) {\n            throw error\n        } catch (error: Exception) {\n            state = DiscoveryMangaDetailsState(\n                loading = false,\n                error = error.message ?: "Não foi possível carregar os detalhes.",\n            )\n        }\n    }\n\n    LazyColumn(\n        modifier = Modifier.fillMaxSize().padding(16.dp),\n        verticalArrangement = Arrangement.spacedBy(12.dp),\n    ) {\n        item {\n            Button(onClick = { navigator.pop() }) { Text("Voltar") }\n            Text(\n                state.manga?.title?.takeIf(String::isNotBlank) ?: title,\n                style = MaterialTheme.typography.headlineSmall,\n            )\n        }\n        if (state.loading) {\n            item { CircularProgressIndicator() }\n        }\n        state.error?.let { message ->\n            item { Text(message, color = MaterialTheme.colorScheme.error) }\n        }\n        state.manga?.let { manga ->\n            if (!manga.thumbnail_url.isNullOrBlank()) {\n                item {\n                    AsyncImage(\n                        model = manga.thumbnail_url,\n                        contentDescription = "Capa de ${manga.title}",\n                        contentScale = ContentScale.Fit,\n                        modifier = Modifier.fillMaxWidth().height(240.dp),\n                    )\n                }\n            }\n            item {\n                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {\n                    manga.author?.takeIf(String::isNotBlank)?.let { Text("Autor: $it") }\n                    manga.artist?.takeIf(String::isNotBlank)?.let { Text("Artista: $it") }\n                    Text("Status: ${statusLabel(manga.status)}")\n                    if (manga.genres.isNotEmpty()) {\n                        Text(manga.genres.joinToString(" · "))\n                    }\n                    Text(\n                        manga.description?.takeIf(String::isNotBlank)\n                            ?: "Esta fonte não forneceu uma sinopse.",\n                    )\n                }\n            }\n            item {\n                Text(\n                    "Capítulos (${state.chapters.size})",\n                    style = MaterialTheme.typography.titleMedium,\n                )\n            }\n            items(state.chapters) { chapter ->\n                Row(modifier = Modifier.fillMaxWidth().padding(vertical = 6.dp)) {\n                    Text(chapter.name, style = MaterialTheme.typography.bodyMedium)\n                }\n            }\n        }\n    }\n}\n\nprivate fun statusLabel(status: Int): String = when (status) {\n    SManga.ONGOING -> "Em andamento"\n    SManga.COMPLETED -> "Concluído"\n    SManga.LICENSED -> "Licenciado"\n    SManga.PUBLISHING_FINISHED -> "Publicação encerrada"\n    SManga.CANCELLED -> "Cancelado"\n    SManga.ON_HIATUS -> "Em hiato"\n    SManga.DROPPED -> "Abandonado"\n    SManga.UPCOMING -> "Em breve"\n    else -> "Desconhecido"\n}\n'}
EDITS = [('core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt', '@Serializable\ndata class BrowseSourceRoute(\n    val sourceId: Long,\n    val listingQuery: String?,\n) : NavKey\n', '@Serializable\ndata class BrowseSourceRoute(\n    val sourceId: Long,\n    val listingQuery: String?,\n) : NavKey\n\n// INKVERSE etapa 37: detalhes individuais da descoberta.\n@Serializable\ndata class DiscoveryMangaDetailsRoute(\n    val sourceId: Long,\n    val mangaUrl: String,\n    val title: String,\n) : NavKey\n'), ('app/src/main/java/mihon/core/navigation/AppNavGraph.kt', 'import eu.kanade.tachiyomi.ui.home.HomeScreen\nimport eu.kanade.tachiyomi.ui.manga.MangaScreen\n', 'import eu.kanade.tachiyomi.ui.home.HomeScreen\nimport eu.kanade.tachiyomi.ui.inicio.discovery.DiscoveryMangaDetailsScreen\nimport eu.kanade.tachiyomi.ui.manga.MangaScreen\n'), ('app/src/main/java/mihon/core/navigation/AppNavGraph.kt', '    entry<BrowseSourceRoute> { route ->\n', '    entry<DiscoveryMangaDetailsRoute> { route ->\n        DiscoveryMangaDetailsScreen(route.sourceId, route.mangaUrl, route.title)\n    }\n    entry<BrowseSourceRoute> { route ->\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import mihon.core.navigation.BrowseSourceRoute\n', 'import mihon.core.navigation.DiscoveryMangaDetailsRoute\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '                                navigator.push(BrowseSourceRoute(it, listingQuery = item.title))\n', "                                navigator.push(\n                                    DiscoveryMangaDetailsRoute(\n                                        it,\n                                        item.id.substringAfter(':'),\n                                        item.title,\n                                    ),\n                                )\n"), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '                                    "Toque para abrir esta fonte"\n', '                                    "Toque para ver detalhes da obra"\n')]
CHANGELOG = '\n## INKVERSE etapa 37 — detalhes individuais na descoberta\n\n- Adicionada a rota serializável `DiscoveryMangaDetailsRoute` (fonte + URL original da obra + título) e a tela de detalhes da descoberta, registrada no `AppNavGraph`; tocar num cartão agora abre a ficha da obra em vez da busca da fonte.\n- A tela resolve a fonte instalada pelo `SourceManager` e consulta detalhes e capítulos em IO pela API suspensa atual (`getMangaUpdate`); exibe capa, título, autor, artista, status, gêneros, sinopse e a lista de capítulos retornada. Falha de fonte aparece como erro na tela; falha nos capítulos mantém os detalhes com lista vazia.\n- Limites: a obra ainda não é inserida na base local nem aparece na biblioteca, e os capítulos ainda não navegam para o leitor; adicionar à biblioteca fica pra integração seguinte com `NetworkToLocalManga` e o fluxo de leitura existente.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 36" not in changelog:
        print("ABORTA: etapa 36 nao aplicada (pacote 139); nada foi escrito.")
        return 1
    if ler("docs/architecture/DISCOVERY-NAVIGATION-STEP-36.md") is None:
        print("ABORTA: doc da etapa 36 nao existe (pacote 139); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    novos = {}
    for rel, antigo, novo in EDITS:
        atual = novos.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            novos[rel] = atual
            continue
        if atual.count(antigo) != 1:
            print(f"ABORTA: ancora nao unica em {rel}: {antigo[:60]!r}; nada foi escrito.")
            return 1
        novos[rel] = atual.replace(antigo, novo)
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in novos.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 37" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 140")
    return 0


if __name__ == "__main__":
    sys.exit(main())
