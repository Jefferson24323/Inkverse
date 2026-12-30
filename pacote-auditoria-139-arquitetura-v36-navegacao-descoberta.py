#!/usr/bin/env python3
# INKVERSE pacote 139 - arquitetura v36: navegacao a
# partir da descoberta (cartao clicavel abre a fonte com
# o titulo como consulta). Construido sobre o main com
# pacotes 11-138; nao desfaz nada. MUDA A TELA.
# Conferido no main (36a291e, 130 na raiz aplicando,
# 131-138 prontos): BrowseSourceRoute(sourceId: Long,
# listingQuery: String?) em core/navigation, uso existente
# navigator.push(BrowseSourceRoute(id, query)) em
# SourcesTab/GlobalSearchScreen e LocalNavigator.current.
# Ancoras pos-138 (imports reordenados, sem import weight).
# Ajustes vs zip: imports novos reordenados pro spotless
# (foundation.clickable antes de foundation.layout;
# mihon.core.navigation depois de dev.zacsweers, nao entre
# dev e app.inkverse como no zip); listingQuery nomeado;
# texto "Toque para abrir esta fonte" quebrado em if/else
# multilinha (<=120, licao do 113).
# Limite: abre a busca da fonte pelo titulo, nao a ficha
# exata da obra; nada entra na biblioteca.
# Doc verbatim do zip. Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 35 aplicada antes. Rodar de novo
# nao duplica; arquivo diferente ou ancora nao unica aborta
# sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/DISCOVERY-NAVIGATION-STEP-36.md': '# INKVERSE — Etapa 36: navegação a partir da descoberta\n\n## Alteração\n\nOs cartões em `SecaoDescoberta` agora podem ser acionados. O identificador estável do catálogo usa o formato `sourceId:contentUrl`; a interface extrai o ID numérico da fonte e abre `BrowseSourceRoute(sourceId, listingQuery = title)`.\n\n## Limitação\n\nA navegação reutiliza a rota existente de navegação da fonte. Portanto, abre a busca da fonte pelo título, não a tela individual exata do resultado. Não foi criada uma ficha de detalhes fictícia nem foi inserida uma obra na biblioteca sem passar pelo fluxo de persistência existente.\n\n## Próximo passo\n\nCriar uma rota de detalhe remoto que receba `sourceId` e URL do conteúdo, carregue `fetchMangaDetails`, e reutilize os fluxos existentes de persistência e adição à biblioteca.\n'}
EDITS = [('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import androidx.compose.foundation.layout.Arrangement\n', 'import androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', 'import dev.zacsweers.metrox.viewmodel.metroViewModel\n', 'import dev.zacsweers.metrox.viewmodel.metroViewModel\nimport mihon.core.navigation.BrowseSourceRoute\nimport mihon.core.navigation.LocalNavigator\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '    val viewModel = metroViewModel<DiscoveryViewModel>()\n    val state by viewModel.state.collectAsStateWithLifecycle()\n', '    val viewModel = metroViewModel<DiscoveryViewModel>()\n    val navigator = LocalNavigator.current\n    val state by viewModel.state.collectAsStateWithLifecycle()\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '            visibleItems.forEach { item ->\n                Card(\n                    modifier = Modifier.fillMaxWidth(),\n', "            visibleItems.forEach { item ->\n                val sourceId = item.id.substringBefore(':').toLongOrNull()\n                Card(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .clickable(enabled = sourceId != null) {\n                            sourceId?.let {\n                                navigator.push(BrowseSourceRoute(it, listingQuery = item.title))\n                            }\n                        },\n"), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '                                "${item.format.label()} · ${item.id.substringBefore(\':\')}",\n', '                                "${item.format.label()} · Fonte ${item.id.substringBefore(\':\')}",\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt', '                            item.subtitle?.let {\n                                Text(it, style = MaterialTheme.typography.bodySmall)\n                            }\n                            if (item.genreIds.isNotEmpty()) {\n', '                            item.subtitle?.let {\n                                Text(it, style = MaterialTheme.typography.bodySmall)\n                            }\n                            Text(\n                                if (sourceId != null) {\n                                    "Toque para abrir esta fonte"\n                                } else {\n                                    "Fonte indisponível"\n                                },\n                                style = MaterialTheme.typography.labelSmall,\n                                color = MaterialTheme.colorScheme.primary,\n                            )\n                            if (item.genreIds.isNotEmpty()) {\n')]
CHANGELOG = '\n## INKVERSE etapa 36 — navegação a partir da descoberta\n\n- Os cartões de descoberta agora são acionáveis quando o identificador da fonte pode ser interpretado como ID numérico; ao tocar, abre a tela da fonte (`BrowseSourceRoute`) com o título como consulta inicial, e a interface sinaliza quando a fonte não pode ser resolvida.\n- Limite deliberado: abre a busca da fonte pelo título, não a ficha exata da obra, e não insere nada na biblioteca. A rota de detalhe remoto (`sourceId` + URL do conteúdo, `fetchMangaDetails`) é a próxima etapa.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 35" not in changelog:
        print("ABORTA: etapa 35 nao aplicada (pacote 138); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-DISCOVERY-COVERS-STEP-35.md") is None:
        print("ABORTA: doc da etapa 35 nao existe (pacote 138); nada foi escrito.")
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
    if "etapa 36" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 139")
    return 0


if __name__ == "__main__":
    sys.exit(main())
