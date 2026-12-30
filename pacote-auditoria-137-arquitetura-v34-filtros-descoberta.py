#!/usr/bin/env python3
# INKVERSE pacote 137 - arquitetura v34: filtros e
# carregamento progressivo na secao de descoberta (chips de
# formato e generos derivados das fontes, 12 resultados por
# vez com "Mostrar mais"). Construido sobre o main com
# pacotes 11-136; nao desfaz nada. MUDA A TELA.
# Conferido no main (eddc6cd, 128 na raiz aplicando):
# FilterChip ja usado sem OptIn no projeto
# (MigrationConfigScreenSheet, BrowseSourceScreen;
# compose-bom 2026.12.00) e enum.entries ja usado
# (MigrationFlag.entries). Ancoras pos-136 (imports
# reordenados e sem o import weight que o zip tinha).
# Ajustes vs zip: imports novos reordenados pro spotless
# (HomeCatalogFormat/HomeDiscoveryFilter/Policy em ordem
# alfabetica no ViewModel; LazyRow/items depois de
# layout.padding e antes de shape, FilterChip entre
# CircularProgressIndicator e MaterialTheme na secao);
# linha longa do _state.update do zip quebrada em copy
# multilinha (<=120 sem quebrar sintaxe, licao do 113);
# filteredItems/availableGenres com getter em bloco.
# Doc verbatim do zip. Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 33 aplicada antes. Rodar de novo
# nao duplica; arquivo diferente ou ancora nao unica aborta
# sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {"docs/architecture/HOME-DISCOVERY-STEP-34.md": '# INKVERSE — Etapa 34: filtros e carregamento progressivo\n\n- A seção de descoberta agora oferece filtros interativos por formato.\n- Os gêneros são derivados dos metadados retornados pelas fontes consultadas; nenhum gênero é inventado.\n- É possível selecionar mais de um gênero; a política existente exige que todos os gêneros selecionados estejam presentes no item.\n- A lista apresenta 12 resultados inicialmente e permite revelar mais 12 por interação.\n- A filtragem é local sobre o conjunto de resultados retornado pela pesquisa atual; não representa paginação remota das extensões.\n- Capas e navegação para detalhes ainda não foram ligadas porque o contrato atual `HomeCatalogItem` não transporta um identificador de rota/capa tipado.\n- A seção de anime não é incluída nos provedores `HttpSource` de mangá.\n'}
EDITS = [('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt', 'import app.inkverse.feature.home.discovery.HomeCatalogSearchCoordinator\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchProvider\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchResult\n', 'import app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchCoordinator\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchProvider\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchResult\nimport app.inkverse.feature.home.discovery.HomeDiscoveryFilter\nimport app.inkverse.feature.home.discovery.HomeDiscoveryPolicy\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt', '    val errorMessage: String? = null,\n)\n', '    val errorMessage: String? = null,\n    val selectedFormat: HomeCatalogFormat = HomeCatalogFormat.ALL,\n    val selectedGenreIds: Set<String> = emptySet(),\n    val visibleItemCount: Int = 12,\n) {\n    val filteredItems\n        get() = result?.let { searchResult ->\n            HomeDiscoveryPolicy.search(\n                searchResult.items,\n                HomeDiscoveryFilter(format = selectedFormat, genreIds = selectedGenreIds),\n            )\n        }.orEmpty()\n\n    val availableGenres\n        get() = result?.items.orEmpty()\n            .flatMap { it.genreIds }\n            .map { it.trim().lowercase() }\n            .filter(String::isNotEmpty)\n            .distinct()\n            .sorted()\n}\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt', '    fun search() {\n', '    fun selectFormat(format: HomeCatalogFormat) {\n        _state.update { it.copy(selectedFormat = format, visibleItemCount = 12) }\n    }\n\n    fun toggleGenre(genreId: String) {\n        _state.update { current ->\n            val normalized = genreId.trim().lowercase()\n            val selected = if (normalized in current.selectedGenreIds) {\n                current.selectedGenreIds - normalized\n            } else {\n                current.selectedGenreIds + normalized\n            }\n            current.copy(selectedGenreIds = selected, visibleItemCount = 12)\n        }\n    }\n\n    fun showMore() {\n        _state.update { it.copy(visibleItemCount = it.visibleItemCount + 12) }\n    }\n\n    fun search() {\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt', '            _state.update { it.copy(isSearching = true, errorMessage = null) }\n', '            _state.update {\n                it.copy(\n                    isSearching = true,\n                    errorMessage = null,\n                    selectedFormat = HomeCatalogFormat.ALL,\n                    selectedGenreIds = emptySet(),\n                    visibleItemCount = 12,\n                )\n            }\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.shape.RoundedCornerShape\n', 'import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.lazy.LazyRow\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.shape.RoundedCornerShape\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.MaterialTheme\n', 'import androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.FilterChip\nimport androidx.compose.material3.MaterialTheme\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '            result.items.take(12).forEach { item ->\n', '            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {\n                items(HomeCatalogFormat.entries) { format ->\n                    FilterChip(\n                        selected = state.selectedFormat == format,\n                        onClick = { viewModel.selectFormat(format) },\n                        label = { Text(format.label()) },\n                    )\n                }\n            }\n            if (state.availableGenres.isNotEmpty()) {\n                Text("Gêneros", style = MaterialTheme.typography.labelLarge)\n                LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {\n                    items(state.availableGenres) { genre ->\n                        FilterChip(\n                            selected = genre in state.selectedGenreIds,\n                            onClick = { viewModel.toggleGenre(genre) },\n                            label = { Text(genre.replaceFirstChar { it.uppercase() }) },\n                        )\n                    }\n                }\n            }\n            val visibleItems = state.filteredItems.take(state.visibleItemCount)\n            Text(\n                "${state.filteredItems.size} resultado(s)",\n                style = MaterialTheme.typography.bodySmall,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n            visibleItems.forEach { item ->\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '            if (result.items.isEmpty() && result.failedSourceCount == 0) {\n                Text("Nenhum resultado encontrado.", style = MaterialTheme.typography.bodyMedium)\n            }\n', '            if (state.filteredItems.isEmpty() && result.failedSourceCount == 0) {\n                Text("Nenhum resultado corresponde aos filtros.", style = MaterialTheme.typography.bodyMedium)\n            }\n            if (state.filteredItems.size > state.visibleItemCount) {\n                Button(onClick = viewModel::showMore, modifier = Modifier.fillMaxWidth()) {\n                    Text("Mostrar mais resultados")\n                }\n            }\n')]
CHANGELOG = '\n## INKVERSE etapa 34 — filtros e carregamento progressivo\n\n- A seção de descoberta ganha filtros interativos por formato (FilterChips) e por gêneros derivados dos metadados retornados pelas fontes, sem gênero inventado; vários gêneros podem ser selecionados e todos precisam estar presentes no item.\n- A lista apresenta 12 resultados inicialmente e revela mais 12 por interação ("Mostrar mais resultados"); a filtragem é local sobre o resultado da pesquisa atual, sem paginação remota das extensões.\n- Limites: capas e navegação pra detalhes ainda não ligadas (o `HomeCatalogItem` não transporta rota/capa tipada) e anime fora dos provedores `HttpSource` de mangá.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 33" not in changelog:
        print("ABORTA: etapa 33 nao aplicada (pacote 136); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-DISCOVERY-STEP-33.md") is None:
        print("ABORTA: doc da etapa 33 nao existe (pacote 136); nada foi escrito.")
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
    if "etapa 34" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 137")
    return 0


if __name__ == "__main__":
    sys.exit(main())
