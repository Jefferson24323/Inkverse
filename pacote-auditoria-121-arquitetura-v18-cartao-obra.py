#!/usr/bin/env python3
# INKVERSE pacote 121 - arquitetura v18: cartao INKVERSE na tela
# da obra (InkverseMangaOverview nos layouts compacto e tablet do
# MangaScreen), com formato do classificador (override manual das
# anotacoes incluido) e progresso lidos/total dos capitulos ja
# carregados. Construido sobre o main com pacotes 11-120; nao
# desfaz nada. Conferido no main: ancoras MangaInfoBox
# isTabletUi=false/true unicas, state.manga/state.chapters
# (List<ChapterList.Item>, it.chapter.read), imports do arquivo
# novo em ordem spotless (app.inkverse depois de androidx, antes
# de tachiyomi) e LinearProgressIndicator(progress = { }) e a API
# ja usada no projeto (ContinuarAssistindo). Textos fixos em
# portugues (limite do pacote 75). Ajustes vs zip: linhas longas
# quebradas <=120 sem quebrar sintaxe (licao 113); secao do
# CHANGELOG no fim, padrao das etapas. Exige etapa 17 aplicada
# antes. Rodar de novo nao duplica; arquivo diferente aborta sem
# escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = "docs/architecture/INKVERSE-MANGA-OVERVIEW-STEP-18.md"
OV_REL = "app/src/main/java/eu/kanade/presentation/manga/InkverseMangaOverview.kt"
MS_REL = "app/src/main/java/eu/kanade/presentation/manga/MangaScreen.kt"

DOC = '# Etapa 18 — Visão geral INKVERSE na tela da obra\n\nA tela de detalhes existente do projeto já era responsável por capa, sinopse, capítulos, ações e retomada de leitura. Esta etapa evita criar uma segunda tela paralela: acrescenta um cartão INKVERSE aos layouts compacto e tablet da tela existente.\n\n## Dados apresentados\n\n- Formato: calculado por `ReadContentClassifier`, incluindo o override manual armazenado nas notas.\n- Progresso: capítulos lidos divididos pelo total de capítulos presentes na lista carregada pela tela.\n- Estado vazio: quando nenhum capítulo está disponível, o cartão informa que o progresso está indisponível.\n\n## Limites\n\nO total corresponde aos capítulos atualmente carregados pela tela, não a um histórico paginado completo. O cartão não exibe página atual, último capítulo lido ou estatísticas de anime. O botão de continuar lendo continua sendo o fluxo legado já existente.\n\n## Arquivos\n\n- `app/src/main/java/eu/kanade/presentation/manga/InkverseMangaOverview.kt`\n- `app/src/main/java/eu/kanade/presentation/manga/MangaScreen.kt`\n'
OVERVIEW = 'package eu.kanade.presentation.manga\n\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.material3.Card\nimport androidx.compose.material3.LinearProgressIndicator\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.unit.dp\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadContentClassifier\nimport app.inkverse.feature.read.domain.ReadContentTypeOverride\nimport tachiyomi.domain.manga.model.Manga\n\n/** INKVERSE overview using only metadata and chapter state already loaded by MangaScreen. */\n@Composable\ninternal fun InkverseMangaOverview(\n    manga: Manga,\n    totalChapters: Int,\n    readChapters: Int,\n    modifier: Modifier = Modifier,\n) {\n    val contentType = ReadContentClassifier.classify(\n        title = manga.title,\n        genres = manga.genre.orEmpty(),\n        manualOverride = ReadContentTypeOverride.read(manga.notes),\n    )\n    val typeLabel = when (contentType) {\n        ReadContentType.MANGA -> "Mangá"\n        ReadContentType.MANHWA -> "Manhwa"\n        ReadContentType.MANHUA -> "Manhua"\n        ReadContentType.COMIC -> "HQ"\n    }\n    val safeTotal = totalChapters.coerceAtLeast(0)\n    val safeRead = readChapters.coerceIn(0, safeTotal.coerceAtLeast(0))\n    val progress = if (safeTotal > 0) safeRead.toFloat() / safeTotal else 0f\n\n    Card(modifier = modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp)) {\n        Column(\n            modifier = Modifier.padding(16.dp),\n            verticalArrangement = Arrangement.spacedBy(8.dp),\n        ) {\n            Row(\n                modifier = Modifier.fillMaxWidth(),\n                horizontalArrangement = Arrangement.SpaceBetween,\n            ) {\n                Text("INKVERSE", style = MaterialTheme.typography.labelLarge)\n                Text(\n                    typeLabel,\n                    style = MaterialTheme.typography.labelLarge,\n                    color = MaterialTheme.colorScheme.primary,\n                )\n            }\n            if (safeTotal > 0) {\n                LinearProgressIndicator(progress = { progress }, modifier = Modifier.fillMaxWidth())\n                // INKVERSE: textos fixos em portugues (limite do pacote 75).\n                Text(\n                    "$safeRead de $safeTotal capítulos lidos · ${(progress * 100).toInt()}%",\n                    style = MaterialTheme.typography.bodySmall,\n                )\n            } else {\n                Text("Progresso de leitura indisponível", style = MaterialTheme.typography.bodySmall)\n            }\n        }\n    }\n}\n'
CHANGELOG = '\n## INKVERSE etapa 18 — visão geral INKVERSE na tela da obra\n\n- Cartão INKVERSE nos layouts compacto e tablet da tela de detalhes existente, sem segunda tela paralela.\n- Exibe o formato calculado pelo classificador existente, respeitando a classificação manual salva nas anotações.\n- Exibe capítulos lidos/total e percentual usando os capítulos já carregados pela tela; sem capítulos, informa progresso indisponível.\n- Não cria segunda fonte de verdade nem altera o fluxo legado de leitura.\n'
MS_EDITS = [('                            isTabletUi = false,\n                            appBarPadding = topPadding,\n                            manga = state.manga,\n                            source = remember { state.source },\n                            sourceName = state.sourceName,\n                            isStubSource = remember { state.source is StubSource },\n                            onCoverClick = onCoverClicked,\n                            doSearch = onSearch,\n                        )\n', '                            isTabletUi = false,\n                            appBarPadding = topPadding,\n                            manga = state.manga,\n                            source = remember { state.source },\n                            sourceName = state.sourceName,\n                            isStubSource = remember { state.source is StubSource },\n                            onCoverClick = onCoverClicked,\n                            doSearch = onSearch,\n                        )\n                        InkverseMangaOverview(\n                            manga = state.manga,\n                            totalChapters = state.chapters.size,\n                            readChapters = state.chapters.count { it.chapter.read },\n                        )\n'), ('                            isTabletUi = true,\n                            appBarPadding = contentPadding.calculateTopPadding(),\n                            manga = state.manga,\n                            source = remember { state.source },\n                            sourceName = state.sourceName,\n                            isStubSource = remember { state.source is StubSource },\n                            onCoverClick = onCoverClicked,\n                            doSearch = onSearch,\n                        )\n', '                            isTabletUi = true,\n                            appBarPadding = contentPadding.calculateTopPadding(),\n                            manga = state.manga,\n                            source = remember { state.source },\n                            sourceName = state.sourceName,\n                            isStubSource = remember { state.source is StubSource },\n                            onCoverClick = onCoverClicked,\n                            doSearch = onSearch,\n                        )\n                        InkverseMangaOverview(\n                            manga = state.manga,\n                            totalChapters = state.chapters.size,\n                            readChapters = state.chapters.count { it.chapter.read },\n                        )\n')]

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def aplicar(texto, edits, rel):
    for velho, novo in edits:
        if novo in texto:
            continue
        if texto.count(velho) != 1:
            print(f"ABORTA: ancora nao unica/ausente em {rel}; nada foi escrito.")
            return None
        texto = texto.replace(velho, novo, 1)
    return texto


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 17" not in changelog:
        print("ABORTA: etapa 17 nao aplicada (pacote 120); nada foi escrito.")
        return 1
    if ler("docs/architecture/INKVERSE-CONTENT-TYPE-EDITOR-STEP-17.md") is None:
        print("ABORTA: doc da etapa 17 nao existe (pacote 120); nada foi escrito.")
        return 1

    novos = []
    for rel, conteudo in ((DOC_REL, DOC), (OV_REL, OVERVIEW)):
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
        novos.append((rel, conteudo, atual))

    texto = ler(MS_REL)
    if texto is None:
        print(f"ABORTA: {MS_REL} ausente; nada foi escrito.")
        return 1
    novo_ms = aplicar(texto, MS_EDITS, MS_REL)
    if novo_ms is None:
        return 1

    for rel, conteudo, atual in novos:
        if atual == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if ler(MS_REL) == novo_ms:
        print(f"ja aplicado: {MS_REL}")
    else:
        (ROOT / MS_REL).write_text(novo_ms, encoding="utf-8")
        print(f"atualizado: {MS_REL}")
    if "etapa 18" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 18)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 18)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
