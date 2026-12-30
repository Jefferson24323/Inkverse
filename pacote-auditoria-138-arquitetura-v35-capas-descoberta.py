#!/usr/bin/env python3
# INKVERSE pacote 138 - arquitetura v35: capas na
# descoberta (coverUrl no modelo unificado, thumbnail_url
# da fonte instalada, AsyncImage do Coil 3 com placeholder
# neutro). Construido sobre o main com pacotes 11-137;
# nao desfaz nada. MUDA A TELA.
# Conferido no main (377d37f, 129 na raiz aplicando,
# 130-137 prontos): coil3.compose.AsyncImage ja usado no
# app (ex. ContinuarAssistindo) e SManga.thumbnail_url
# existe (String?). Ancoras pos-136/137: o import weight
# do zip NAO volta (weight e membro do RowScope na coluna
# de texto, sem import).
# Ajustes vs zip: imports novos reordenados pro spotless
# (Box/fillMaxSize/height/width entre os layout; Alignment/
# clip/ContentScale entre os ui; coil3 depois de
# app.inkverse e antes de dev.zacsweers); Box/Alignment
# qualificados inline do zip viraram import; placeholder
# usa fillMaxSize em vez de fillMaxWidth().weight(1f)
# dentro do Card (escopo de coluna); linha dos generos
# quebrada (<=120, licao do 113).
# Doc verbatim do zip. Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 34 aplicada antes. Rodar de novo
# nao duplica; arquivo diferente ou ancora nao unica aborta
# sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-DISCOVERY-COVERS-STEP-35.md': '# INKVERSE v35 — Discovery cover cards\n\n## Scope\n\nThis step carries source-provided manga cover URLs into the unified discovery model and renders them in the Home discovery results.\n\n## Data flow\n\n`HttpSource` search result (`SManga.thumbnail_url`) → `HomeCatalogSourceEntry.coverUrl` → `HomeCatalogAdapter` → `HomeCatalogItem.coverUrl` → Coil 3 `AsyncImage` in `SecaoDescoberta`.\n\n## Reliability\n\nThe URL is optional. Blank values are normalized to `null`, and the UI displays a neutral placeholder when a provider does not return a cover. The app does not synthesize cover URLs or claim a cover exists when metadata is absent.\n\n## Remaining work\n\nThe result card does not yet open a detail screen. A follow-up step must define a typed navigation payload and resolve the source/content identity through the existing source and manga navigation architecture. Anime catalogue integration and remote pagination are also outside this step.\n'}
EDITS = [('feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt', '    val subtitle: String? = null,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String> = emptySet(),\n) {\n    init {\n        require(id.isNotBlank())', '    val subtitle: String? = null,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String> = emptySet(),\n    val coverUrl: String? = null,\n) {\n    init {\n        require(id.isNotBlank())'), ('feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt', '    val subtitle: String? = null,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String> = emptySet(),\n) {\n    init {\n        require(sourceKey.isNotBlank())', '    val subtitle: String? = null,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String> = emptySet(),\n    val coverUrl: String? = null,\n) {\n    init {\n        require(sourceKey.isNotBlank())'), ('feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt', '                    .map { it.lowercase(Locale.ROOT) }\n                    .toSet(),\n            )', '                    .map { it.lowercase(Locale.ROOT) }\n                    .toSet(),\n                coverUrl = entry.coverUrl?.trim()?.takeIf(String::isNotEmpty),\n            )'), ('feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeDiscoveryTest.kt', '                    genreIds = setOf(" ACTION ", "fantasy"),\n                ),', '                    genreIds = setOf(" ACTION ", "fantasy"),\n                    coverUrl = " https://cdn.example/cover.jpg ",\n                ),'), ('feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeDiscoveryTest.kt', '        assertEquals(setOf("action", "fantasy"), result.single().genreIds)\n', '        assertEquals(setOf("action", "fantasy"), result.single().genreIds)\n        assertEquals("https://cdn.example/cover.jpg", result.single().coverUrl)\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/InstalledSourceHomeSearchProvider.kt', '                genreIds = genres.toSet(),\n            )', '                genreIds = genres.toSet(),\n                coverUrl = manga.thumbnail_url,\n            )'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.padding\n', 'import androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.width\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import androidx.compose.ui.Modifier\nimport androidx.compose.ui.unit.dp\n', 'import androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clip\nimport androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.unit.dp\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport dev.zacsweers.metrox.viewmodel.metroViewModel\n', 'import app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport coil3.compose.AsyncImage\nimport dev.zacsweers.metrox.viewmodel.metroViewModel\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {\n                        Text(item.title, style = MaterialTheme.typography.titleSmall)\n                        Text(\n                            "${item.format.label()} · ${item.id.substringBefore(\':\')}",\n                            style = MaterialTheme.typography.bodySmall,\n                            color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        )\n                        item.subtitle?.let {\n                            Text(it, style = MaterialTheme.typography.bodySmall)\n                        }\n                    }\n', '                    Row(\n                        modifier = Modifier.padding(12.dp),\n                        horizontalArrangement = Arrangement.spacedBy(12.dp),\n                    ) {\n                        if (!item.coverUrl.isNullOrBlank()) {\n                            AsyncImage(\n                                model = item.coverUrl,\n                                contentDescription = "Capa de ${item.title}",\n                                contentScale = ContentScale.Crop,\n                                modifier = Modifier\n                                    .width(76.dp)\n                                    .height(108.dp)\n                                    .clip(RoundedCornerShape(8.dp)),\n                            )\n                        } else {\n                            Card(\n                                modifier = Modifier.width(76.dp).height(108.dp),\n                                shape = RoundedCornerShape(8.dp),\n                                colors = CardDefaults.cardColors(\n                                    containerColor = MaterialTheme.colorScheme.surfaceContainerHighest,\n                                ),\n                            ) {\n                                Box(modifier = Modifier.fillMaxSize()) {\n                                    Text(\n                                        text = "▤",\n                                        modifier = Modifier.align(Alignment.Center),\n                                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                                        style = MaterialTheme.typography.headlineMedium,\n                                    )\n                                }\n                            }\n                        }\n                        Column(\n                            modifier = Modifier.weight(1f),\n                            verticalArrangement = Arrangement.spacedBy(4.dp),\n                        ) {\n                            Text(item.title, style = MaterialTheme.typography.titleSmall)\n                            Text(\n                                "${item.format.label()} · ${item.id.substringBefore(\':\')}",\n                                style = MaterialTheme.typography.bodySmall,\n                                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                            )\n                            item.subtitle?.let {\n                                Text(it, style = MaterialTheme.typography.bodySmall)\n                            }\n                            if (item.genreIds.isNotEmpty()) {\n                                Text(\n                                    item.genreIds.take(3)\n                                        .joinToString(" · ") { it.replaceFirstChar(Char::uppercase) },\n                                    style = MaterialTheme.typography.labelSmall,\n                                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                                )\n                            }\n                        }\n                    }\n')]
CHANGELOG = '\n## INKVERSE etapa 35 — capas na descoberta\n\n- `HomeCatalogSourceEntry`/`HomeCatalogItem` ganham `coverUrl` opcional, normalizado no adaptador (em branco vira `null`); o provedor de fontes instaladas transporta `SManga.thumbnail_url`, sem sintetizar URL de capa.\n- Os cartões de resultado da descoberta exibem a capa com Coil 3 `AsyncImage` (76×108, recorte) ou um placeholder neutro quando a fonte não fornece capa, junto de até três gêneros.\n- Limites: o cartão ainda não abre a tela de detalhes (falta o payload de navegação tipado); integração de catálogo de anime e paginação remota fora desta etapa.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 34" not in changelog:
        print("ABORTA: etapa 34 nao aplicada (pacote 137); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-DISCOVERY-STEP-34.md") is None:
        print("ABORTA: doc da etapa 34 nao existe (pacote 137); nada foi escrito.")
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
    if "etapa 35" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
