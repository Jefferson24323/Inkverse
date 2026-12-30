#!/usr/bin/env python3
# INKVERSE pacote 129 - arquitetura v26: resumo confiavel da Home
# (HomeDashboardSummary/Policy em feature/home; contagens por ID
# deduplicado no InicioTab, texto "obras acessadas recentemente").
# Construido sobre o main com pacotes 11-128; nao desfaz nada.
# Conferido: feature/home ja tem dependencia de teste (v4); teste
# do zip ja em JUnit Jupiter; mangaId/chapterId sao Long; app ja
# depende de projects.feature.home. Ajuste vs zip: import
# app.inkverse reordenado pro spotless (zip punha entre imports
# androidx). Linhas Kotlin novas <=120 sem quebrar sintaxe
# (licao 113). Secao do CHANGELOG no fim, padrao das etapas.
# Exige etapa 25 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente aborta sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
NEW_FILES = {'docs/architecture/HOME-DASHBOARD-STEP-26.md': '# INKVERSE — Etapa 26: resumo confiável da Home\n\n## Objetivo\n\nFortalecer a Home usando somente dados já fornecidos pelos fluxos existentes de histórico e atualizações.\n\n## Alterações\n\n- Adicionado `HomeDashboardSummary`, um snapshot imutável com contagem de obras acessadas recentemente e capítulos novos.\n- Adicionada `HomeDashboardPolicy`, que remove IDs duplicados e ignora identificadores negativos.\n- A Home agora deriva as contagens por IDs de obras e capítulos, evitando contar várias atualizações da mesma obra como várias obras recentes.\n- O texto do cartão inferior foi ajustado para dizer “obras acessadas recentemente”, evitando sugerir que a contagem representa toda a biblioteca.\n- Adicionados testes unitários para deduplicação e ausência de dados.\n\n## Limites\n\n- A Home ainda não possui um feed unificado de recomendações; nenhuma recomendação fictícia foi adicionada.\n- Os conteúdos exibidos continuam vindo dos ViewModels de histórico, atualizações e das seções de anime já existentes.\n- O resumo não substitui nem duplica os repositórios de leitura ou anime.\n\n## Validação\n\nO código e os testes foram adicionados. A execução dos testes e a compilação dependem da disponibilidade da distribuição Gradle configurada no projeto.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/domain/HomeDashboard.kt': 'package app.inkverse.feature.home.domain\n\n/** Minimal, source-backed counters used by the INKVERSE home screen. */\npublic data class HomeDashboardSummary(\n    val recentlyReadWorkCount: Int,\n    val newChapterCount: Int,\n) {\n    init {\n        require(recentlyReadWorkCount >= 0) { "recentlyReadWorkCount must be non-negative" }\n        require(newChapterCount >= 0) { "newChapterCount must be non-negative" }\n    }\n\n    public val hasRecentReading: Boolean get() = recentlyReadWorkCount > 0\n    public val hasNewChapters: Boolean get() = newChapterCount > 0\n}\n\n/** Counts unique works and unique chapter updates without creating catalogue data. */\npublic object HomeDashboardPolicy {\n    public fun summarize(\n        recentWorkIds: Iterable<Long>,\n        newChapterIds: Iterable<Long>,\n    ): HomeDashboardSummary = HomeDashboardSummary(\n        recentlyReadWorkCount = recentWorkIds.asSequence().filter { it >= 0L }.distinct().count(),\n        newChapterCount = newChapterIds.asSequence().filter { it >= 0L }.distinct().count(),\n    )\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/domain/HomeDashboardTest.kt': 'package app.inkverse.feature.home.domain\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertFalse\nimport org.junit.jupiter.api.Assertions.assertTrue\nimport org.junit.jupiter.api.Test\n\nclass HomeDashboardTest {\n    @Test\n    fun `summary counts unique works and chapter updates`() {\n        val summary = HomeDashboardPolicy.summarize(\n            recentWorkIds = listOf(4L, 4L, 8L, -1L),\n            newChapterIds = listOf(20L, 21L, 20L, -1L),\n        )\n\n        assertEquals(2, summary.recentlyReadWorkCount)\n        assertEquals(2, summary.newChapterCount)\n        assertTrue(summary.hasRecentReading)\n        assertTrue(summary.hasNewChapters)\n    }\n\n    @Test\n    fun `empty source data produces empty summary`() {\n        val summary = HomeDashboardPolicy.summarize(emptyList(), emptyList())\n\n        assertEquals(0, summary.recentlyReadWorkCount)\n        assertEquals(0, summary.newChapterCount)\n        assertFalse(summary.hasRecentReading)\n        assertFalse(summary.hasNewChapters)\n    }\n}\n'}
EDITS = {'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt': [('import androidx.navigation3.runtime.result.LocalResultEventBus\nimport dev.zacsweers.metrox.viewmodel.metroViewModel\n', 'import androidx.navigation3.runtime.result.LocalResultEventBus\nimport app.inkverse.feature.home.domain.HomeDashboardPolicy\nimport dev.zacsweers.metrox.viewmodel.metroViewModel\n', 1), ('    val capitulosNovos = updatesState.items.count { !it.update.read }\n', '    val capitulosNovos = updatesState.items.filter { !it.update.read }\n', 1), ('        ?.distinctBy { it.mangaId }\n        ?.take(12)\n\n    val continuar', '        ?.distinctBy { it.mangaId }\n        ?.take(12)\n\n    val dashboard = remember(recentes, capitulosNovos) {\n        HomeDashboardPolicy.summarize(\n            recentWorkIds = recentes.orEmpty().map { it.mangaId },\n            newChapterIds = capitulosNovos.map { it.update.chapterId },\n        )\n    }\n\n    val continuar', 1), ('                        text = "${recentes?.size ?: 0} obras na sua leitura recente · " +\n                            "$capitulosNovos capítulos novos esperando",\n', '                        text = "${dashboard.recentlyReadWorkCount} obras acessadas recentemente · " +\n                            "${dashboard.newChapterCount} capítulos novos esperando",\n', 1)]}
CHANGELOG = '\n## INKVERSE etapa 26 — resumo confiável da Home\n\n- A Home resume contagens reais deduplicadas por ID: obras acessadas recentemente (sem sugerir o total da biblioteca) e capítulos novos por ID de capítulo, ignorando identificadores negativos.\n- Agregação no domínio (`HomeDashboardSummary`/`HomeDashboardPolicy` em `feature/home`) com testes de deduplicação e ausência de dados; nenhum dado fictício de recomendação.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 25" not in changelog:
        print("ABORTA: etapa 25 nao aplicada (pacote 128); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-OVERVIEW-STEP-25.md") is None:
        print("ABORTA: doc da etapa 25 nao existe (pacote 128); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    novos = {}
    for rel, trocas in EDITS.items():
        atual = ler(rel)
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        texto = atual
        for velho, novo, qtd in trocas:
            if novo in texto:
                if texto.count(novo) != qtd or (velho in texto and velho not in novo):
                    print(f"ABORTA: {rel} em estado inesperado; nada foi escrito.")
                    return 1
            elif texto.count(velho) == qtd:
                texto = texto.replace(velho, novo)
            else:
                print(f"ABORTA: ancora em {rel} nao confere ({texto.count(velho)}x); nada foi escrito.")
                return 1
        if texto != atual:
            novos[rel] = texto
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel in EDITS:
        if rel in novos:
            (ROOT / rel).write_text(novos[rel], encoding="utf-8")
            print(f"atualizado: {rel}")
        else:
            print(f"ja aplicado: {rel}")
    if "etapa 26" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 129")
    return 0


if __name__ == "__main__":
    sys.exit(main())
