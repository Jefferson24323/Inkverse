#!/usr/bin/env python3
# Pacote 106 - Arquitetura v3 (contrato de navegacao)
# Sobre o main com pacotes 11-105. Adiciona docs/architecture/NAVIGATION.md
# e o contrato InkverseNavigation.kt em feature/home, verbatim do zip v3 que
# o Jefferson mandou, e a secao dele no fim do CHANGELOG.md. Nao troca a
# navegacao atual (Navigation 3 continua mandando), nao move tela nenhuma:
# e so o contrato de secoes HOME/READ/WATCH/DISCOVER/PROFILE com estado
# imutavel e reducer puro, pra integrar por adaptadores em app depois, uma
# secao de cada vez. Idempotente e de estado parcialmente aplicado; arquivo
# existente e diferente aborta sem sobrescrever nada.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {
    'docs/architecture/NAVIGATION.md': '# INKVERSE navigation shell\n\n## Purpose\n\n`feature:home` owns the framework-agnostic navigation state shared by the main app shell. It does not replace the existing Navigation 3 graph in `app` and does not directly launch reader or player activities.\n\n## Main sections\n\n- `HOME`: cross-catalogue dashboard.\n- `READ`: manga, manhwa, manhua and comics.\n- `WATCH`: anime and video experiences.\n- `DISCOVER`: cross-catalogue discovery.\n- `PROFILE`: user preferences and reading/watching statistics.\n\n## State transitions\n\n`InkverseNavigationState` stores the selected top-level section and a lightweight feature-owned back stack. `reduceInkverseNavigation` is a pure reducer and can be unit-tested without Android or Compose.\n\nFeature destinations are represented by `InkverseDestination(section, key, contentId)`. The `key` is owned by the feature and must be treated as an opaque identifier by the shell. A feature adapter in `app` is responsible for translating destinations into the existing Navigation 3 routes or legacy events.\n\n## Integration boundary\n\nThis stage adds the shared contract only. Existing Navigation 3 routes, manga reader, anime screens and player remain authoritative and unchanged. Do not route a destination to a placeholder screen. The next integration step should add adapters in `app`, then migrate one section at a time with regression checks.\n\n## Back behavior\n\n`Back` removes the last feature destination. When the stack becomes empty, the selected section returns to `HOME`. Platform back handling and predictive-back behavior remain owned by the app shell.\n',
    'feature/home/src/main/kotlin/app/inkverse/feature/home/navigation/InkverseNavigation.kt': 'package app.inkverse.feature.home.navigation\n\n/** Main areas available from the INKVERSE application shell. */\npublic enum class InkverseSection {\n    HOME,\n    READ,\n    WATCH,\n    DISCOVER,\n    PROFILE,\n}\n\n/** A destination is owned by a feature; the shell only knows its stable identifier. */\npublic data class InkverseDestination(\n    val section: InkverseSection,\n    val key: String,\n    val contentId: String? = null,\n)\n\n/** Immutable navigation state suitable for a ViewModel or a Compose state holder. */\npublic data class InkverseNavigationState(\n    val selectedSection: InkverseSection = InkverseSection.HOME,\n    val backStack: List<InkverseDestination> = emptyList(),\n) {\n    public val currentDestination: InkverseDestination?\n        get() = backStack.lastOrNull()\n}\n\n/** Events are intentionally UI-framework agnostic. */\npublic sealed interface InkverseNavigationEvent {\n    public data class SelectSection(val section: InkverseSection) : InkverseNavigationEvent\n    public data class Open(val destination: InkverseDestination) : InkverseNavigationEvent\n    public data object Back : InkverseNavigationEvent\n}\n\n/** Pure reducer: navigation transitions can be tested without Android or Compose. */\npublic fun reduceInkverseNavigation(\n    state: InkverseNavigationState,\n    event: InkverseNavigationEvent,\n): InkverseNavigationState = when (event) {\n    is InkverseNavigationEvent.SelectSection -> state.copy(selectedSection = event.section)\n    is InkverseNavigationEvent.Open -> state.copy(\n        selectedSection = event.destination.section,\n        backStack = state.backStack + event.destination,\n    )\n    InkverseNavigationEvent.Back -> state.copy(\n        backStack = state.backStack.dropLast(1),\n        selectedSection = state.backStack.dropLast(1).lastOrNull()?.section ?: InkverseSection.HOME,\n    )\n}\n',
}

SECAO_CHANGELOG = '\n## INKVERSE architecture — navigation contract\n\n- Added a framework-agnostic top-level section model for Home, Read, Watch, Discover and Profile.\n- Added immutable navigation state, feature destination identifiers and a pure event reducer in `feature:home`.\n- Documented the adapter boundary to preserve the existing Navigation 3 graph, manga reader and anime player until each integration is migrated and verified.\n'
ANCORA_CHANGELOG = "[v0.16.0]: https://github.com/mihonapp/mihon/compare/a9c7cbf...v0.16.0"


def falhar(mensagem):
    print("ERRO: " + mensagem)
    sys.exit(1)


def ler(relativo):
    caminho = RAIZ / relativo
    if not caminho.exists():
        return None
    return caminho.read_text(encoding="utf-8")


def conferir_antes():
    for relativo, conteudo in ARQUIVOS.items():
        atual = ler(relativo)
        if atual is not None and atual != conteudo:
            falhar(relativo + " ja existe com conteudo diferente; nada foi alterado.")
    changelog = ler("CHANGELOG.md")
    if changelog is None:
        falhar("CHANGELOG.md nao encontrado; nada foi alterado.")
    if "## INKVERSE architecture" in changelog and SECAO_CHANGELOG.strip() not in changelog:
        falhar("CHANGELOG.md ja tem secao de arquitetura diferente; nada foi alterado.")
    if SECAO_CHANGELOG.strip() not in changelog and changelog.count(ANCORA_CHANGELOG) != 1:
        falhar("ancora do fim do CHANGELOG.md nao e unica; nada foi alterado.")
    return changelog


def aplicar():
    changelog = conferir_antes()

    for relativo, conteudo in ARQUIVOS.items():
        caminho = RAIZ / relativo
        if caminho.exists():
            print("ja aplicado: " + relativo)
        else:
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(conteudo, encoding="utf-8")
            print("adicionado: " + relativo)

    if SECAO_CHANGELOG.strip() in changelog:
        print("ja aplicado: secao no CHANGELOG.md")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (RAIZ / "CHANGELOG.md").write_text(base + SECAO_CHANGELOG, encoding="utf-8")
        print("adicionado: secao no CHANGELOG.md")

    print("Pacote 106 aplicado: contrato de navegacao da arquitetura v3.")


if __name__ == "__main__":
    aplicar()
