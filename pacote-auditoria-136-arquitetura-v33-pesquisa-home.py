#!/usr/bin/env python3
# INKVERSE pacote 136 - arquitetura v33: pesquisa na Home
# (secao "Descobrir conteudo" no Inicio com campo de pesquisa
# multi-fonte, resumo das fontes e ate 12 resultados; ainda
# sem navegacao pra obra). Construido sobre o main com
# pacotes 11-135; nao desfaz nada.
# Conferido no main (49c376b, 127 na raiz aplicando, etapa
# 23 aplicada): padrao Metro de ViewModel igual ao
# UpcomingViewModel (@Inject/@ViewModelKey/
# @ContributesIntoMap(AppScope, binding<ViewModel>()) e
# metroViewModel<T>() + collectAsStateWithLifecycle, como
# UpdatesTab); surfaceContainerLow ja usado no InicioTab;
# Modifier.weight dentro da Row sem import (weight e membro
# do RowScope). Ajustes vs zip: imports reordenados pro
# spotless nos dois arquivos novos (app.inkverse depois de
# androidx e antes de dev.zacsweers) e no InicioTab (import
# da secao depois de ui.home e antes de ui.main; o zip punha
# entre ui.history e ui.home); removido o import
# androidx.compose.foundation.layout.weight do zip, que nao
# existe e quebraria a compilacao; comentario do limite de
# idioma (pacote 75) na secao, textos fixos em portugues.
# Doc verbatim do zip. Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 32 aplicada antes. Rodar de novo
# nao duplica; arquivo diferente ou ancora nao unica aborta
# sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
INICIO = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt"
IMPORT_ANCHOR = "import eu.kanade.tachiyomi.ui.home.TabEvent\n"
IMPORT_LINE = "import eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta\n"
CALL_ANCHOR = "            SecaoContinuarAssistindo()\n"
CALL_BLOCK = "            SecaoDescoberta()\n\n            SecaoContinuarAssistindo()\n"

NEW_FILES = {'docs/architecture/HOME-DISCOVERY-STEP-33.md': '# INKVERSE — Etapa 33: pesquisa na Home\n\n## Escopo\n\nA etapa conecta a pesquisa multi-fonte existente a uma experiência inicial na Home.\n\n## Implementação\n\n- `DiscoveryViewModel` mantém consulta, carregamento, resultado e erro.\n- O ViewModel cria provedores a partir das fontes online disponíveis via `SourceManager`.\n- `HomeCatalogSearchCoordinator` executa as fontes em paralelo e isola falhas individuais.\n- `SecaoDescoberta` apresenta o campo de pesquisa, resumo das fontes e até 12 resultados.\n- `InicioTab` incorpora a seção de descoberta.\n\n## Limitações\n\n- A abertura de detalhes ainda não está conectada: os resultados são apresentados como informação, sem navegação para a obra.\n- A API `HttpSource` utilizada representa fontes de mangá/quadrinhos; não é uma integração de catálogo de anime.\n- Não há filtros interativos de formato/gênero nesta etapa.\n- Compilação Android e testes instrumentados devem ser executados em ambiente com dependências Gradle disponíveis.\n', 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt': 'package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport androidx.lifecycle.ViewModel\nimport androidx.lifecycle.viewModelScope\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchCoordinator\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchProvider\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchResult\nimport dev.zacsweers.metro.AppScope\nimport dev.zacsweers.metro.ContributesIntoMap\nimport dev.zacsweers.metro.Inject\nimport dev.zacsweers.metro.binding\nimport dev.zacsweers.metrox.viewmodel.ViewModelKey\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Job\nimport kotlinx.coroutines.flow.MutableStateFlow\nimport kotlinx.coroutines.flow.StateFlow\nimport kotlinx.coroutines.flow.asStateFlow\nimport kotlinx.coroutines.flow.update\nimport kotlinx.coroutines.launch\nimport tachiyomi.domain.source.service.SourceManager\n\n/** UI state for the INKVERSE discovery section. */\ndata class DiscoveryUiState(\n    val query: String = "",\n    val isSearching: Boolean = false,\n    val result: HomeCatalogSearchResult? = null,\n    val errorMessage: String? = null,\n)\n\n@Inject\n@ViewModelKey\n@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())\nclass DiscoveryViewModel(\n    private val sourceManager: SourceManager,\n) : ViewModel() {\n\n    private val coordinator = HomeCatalogSearchCoordinator()\n    private val _state = MutableStateFlow(DiscoveryUiState())\n    private var searchJob: Job? = null\n    val state: StateFlow<DiscoveryUiState> = _state.asStateFlow()\n\n    fun updateQuery(query: String) {\n        _state.update { it.copy(query = query.take(120), errorMessage = null) }\n    }\n\n    fun search() {\n        val query = state.value.query.trim().take(120)\n        if (query.isBlank()) {\n            _state.update { it.copy(result = null, isSearching = false, errorMessage = null) }\n            return\n        }\n\n        searchJob?.cancel()\n        searchJob = viewModelScope.launch {\n            _state.update { it.copy(isSearching = true, errorMessage = null) }\n            try {\n                val providers: List<HomeCatalogSearchProvider> =\n                    InstalledSourceHomeSearchProviderFactory(sourceManager).create()\n                val result = coordinator.search(query, providers)\n                _state.update { it.copy(isSearching = false, result = result) }\n            } catch (error: CancellationException) {\n                throw error\n            } catch (error: Exception) {\n                _state.update {\n                    it.copy(\n                        isSearching = false,\n                        errorMessage = error.message?.takeIf(String::isNotBlank)\n                            ?: "Não foi possível pesquisar agora.",\n                    )\n                }\n            }\n        }\n    }\n}\n', 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt': 'package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.material3.Button\nimport androidx.compose.material3.Card\nimport androidx.compose.material3.CardDefaults\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.getValue\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.unit.dp\nimport androidx.lifecycle.compose.collectAsStateWithLifecycle\nimport app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport dev.zacsweers.metrox.viewmodel.metroViewModel\n\n// Textos fixos em português (limite do pacote 75: extração pra\n// recursos de idioma fica pra uma passada futura).\n@Composable\nfun SecaoDescoberta() {\n    val viewModel = metroViewModel<DiscoveryViewModel>()\n    val state by viewModel.state.collectAsStateWithLifecycle()\n\n    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {\n        Text("Descobrir conteúdo", style = MaterialTheme.typography.titleMedium)\n        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {\n            OutlinedTextField(\n                value = state.query,\n                onValueChange = viewModel::updateQuery,\n                modifier = Modifier.weight(1f),\n                singleLine = true,\n                label = { Text("Pesquisar mangás e quadrinhos") },\n            )\n            Button(\n                onClick = viewModel::search,\n                enabled = !state.isSearching && state.query.isNotBlank(),\n                modifier = Modifier.padding(top = 8.dp),\n            ) { Text("Buscar") }\n        }\n\n        if (state.isSearching) {\n            CircularProgressIndicator()\n        }\n        state.errorMessage?.let {\n            Text(it, color = MaterialTheme.colorScheme.error)\n        }\n        state.result?.let { result ->\n            Text(\n                "${result.items.size} resultados · ${result.successfulSourceCount} fontes consultadas",\n                style = MaterialTheme.typography.bodySmall,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n            if (result.failedSourceCount > 0) {\n                Text(\n                    "${result.failedSourceCount} fonte(s) não responderam.",\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.error,\n                )\n            }\n            result.items.take(12).forEach { item ->\n                Card(\n                    modifier = Modifier.fillMaxWidth(),\n                    shape = RoundedCornerShape(12.dp),\n                    colors = CardDefaults.cardColors(\n                        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,\n                    ),\n                ) {\n                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {\n                        Text(item.title, style = MaterialTheme.typography.titleSmall)\n                        Text(\n                            "${item.format.label()} · ${item.id.substringBefore(\':\')}",\n                            style = MaterialTheme.typography.bodySmall,\n                            color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        )\n                        item.subtitle?.let {\n                            Text(it, style = MaterialTheme.typography.bodySmall)\n                        }\n                    }\n                }\n            }\n            if (result.items.isEmpty() && result.failedSourceCount == 0) {\n                Text("Nenhum resultado encontrado.", style = MaterialTheme.typography.bodyMedium)\n            }\n        }\n    }\n}\n\nprivate fun HomeCatalogFormat.label(): String = when (this) {\n    HomeCatalogFormat.ALL -> "Todos"\n    HomeCatalogFormat.MANGA -> "Mangá"\n    HomeCatalogFormat.MANHWA -> "Manhwa"\n    HomeCatalogFormat.MANHUA -> "Manhua"\n    HomeCatalogFormat.COMIC -> "HQ"\n    HomeCatalogFormat.ANIME -> "Anime"\n}\n'}
CHANGELOG = '\n## INKVERSE etapa 33 — pesquisa na Home\n\n- `DiscoveryViewModel` mantém consulta, carregamento, resultado e erro, criando os provedores a partir das fontes online do `SourceManager` e executando a pesquisa multi-fonte com falhas isoladas por fonte.\n- Nova seção `SecaoDescoberta` no Início: campo de pesquisa, resumo das fontes consultadas/que falharam e até 12 resultados (título, formato, fonte e subtítulo).\n- Limites: resultados ainda sem navegação pra obra, sem filtros interativos de formato/gênero e só fontes de mangá/quadrinhos (`HttpSource`); anime não entra nesta etapa.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 32" not in changelog:
        print("ABORTA: etapa 32 nao aplicada (pacote 135); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-REAL-SOURCE-SEARCH-STEP-32.md") is None:
        print("ABORTA: doc da etapa 32 nao existe (pacote 135); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    inicio = ler(INICIO)
    if inicio is None:
        print(f"ABORTA: {INICIO} nao existe; nada foi escrito.")
        return 1
    novo_inicio = inicio
    if IMPORT_LINE not in novo_inicio:
        if novo_inicio.count(IMPORT_ANCHOR) != 1:
            print("ABORTA: ancora do import no InicioTab nao e unica; nada foi escrito.")
            return 1
        novo_inicio = novo_inicio.replace(IMPORT_ANCHOR, IMPORT_ANCHOR + IMPORT_LINE)
    if "SecaoDescoberta()" not in novo_inicio:
        if novo_inicio.count(CALL_ANCHOR) != 1:
            print("ABORTA: ancora da chamada no InicioTab nao e unica; nada foi escrito.")
            return 1
        novo_inicio = novo_inicio.replace(CALL_ANCHOR, CALL_BLOCK)
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if novo_inicio == inicio:
        print(f"ja aplicado: {INICIO}")
    else:
        (ROOT / INICIO).write_text(novo_inicio, encoding="utf-8")
        print(f"atualizado: {INICIO}")
    if "etapa 33" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 136")
    return 0


if __name__ == "__main__":
    sys.exit(main())
