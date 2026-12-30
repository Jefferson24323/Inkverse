#!/usr/bin/env python3
# INKVERSE pacote 115 - arquitetura v12: progresso visual na
# biblioteca. Barra de progresso por obra (readCount/totalChapters)
# nos tres modos: lista, grade confortavel e grade compacta;
# oculta quando totalChapters = 0. Construido sobre o main com
# pacotes 11-114; nao desfaz nada. Componentes conferidos no main
# atual (identicos ao snapshot v11; imports Box/background/height/
# fillMaxWidth/Column ja existem no CommonMangaItem). Ajuste vs
# zip: linhas acima de 120 colunas quebradas (editorconfig).
# Exige a etapa 11 aplicada antes. Rodar de novo nao duplica.
# Arquivo existente e diferente aborta sem sobrescrever
# (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

DOC = '# INKVERSE — Etapa 12: progresso visual na biblioteca\n\n## Entrega\n\nA biblioteca existente agora apresenta uma barra de progresso por obra nos três modos de exibição: lista, grade confortável e grade compacta/sem título.\n\n## Fonte dos dados\n\nO percentual é calculado a partir do agregado já utilizado pela biblioteca:\n\n`readCount / totalChapters`\n\nO resultado é limitado ao intervalo de 0% a 100%. A barra não aparece quando `totalChapters` é zero ou desconhecido, evitando exibir um percentual enganoso.\n\n## Limites\n\n- O progresso é por capítulos, não por páginas.\n- Não há indicação do capítulo/página exatos, pois esses dados não estão disponíveis no agregado `LibraryManga`.\n- O botão de continuar lendo mantém o comportamento atual do aplicativo.\n- Esta etapa não substitui a persistência legada nem cria uma segunda fonte de verdade.\n\n## Validação\n\nA alteração foi aplicada diretamente aos componentes Compose usados pela biblioteca. A compilação Android e os testes automatizados ainda precisam ser executados em um ambiente com o Android SDK e dependências configurados.\n'

CHANGELOG = '\n## INKVERSE etapa 12 — progresso visual na biblioteca\n\n- Barra de progresso de leitura por obra nos três modos da biblioteca (lista, grade confortável e grade compacta), calculada de `readCount / totalChapters` do agregado existente.\n- Barra oculta quando o total de capítulos é zero/desconhecido; progresso por capítulos, sem segunda fonte de verdade.\n'

EDITS = [('app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt', '    onClick: () -> Unit,\n    onLongClick: () -> Unit,\n    isSelected: Boolean = false,\n    title: String? = null,\n    onClickContinueReading: (() -> Unit)? = null,\n    coverAlpha: Float = 1f,\n    coverBadgeStart: @Composable (RowScope.() -> Unit)? = null,\n    coverBadgeEnd: @Composable (RowScope.() -> Unit)? = null,\n) {\n    GridItemSelectable(\n', '    onClick: () -> Unit,\n    onLongClick: () -> Unit,\n    isSelected: Boolean = false,\n    title: String? = null,\n    onClickContinueReading: (() -> Unit)? = null,\n    readingProgress: Float? = null,\n    coverAlpha: Float = 1f,\n    coverBadgeStart: @Composable (RowScope.() -> Unit)? = null,\n    coverBadgeEnd: @Composable (RowScope.() -> Unit)? = null,\n) {\n    GridItemSelectable(\n'), ('app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt', '                        iconSize = ContinueReadingButtonIconSizeLarge,\n                        onClick = onClickContinueReading,\n                        modifier = Modifier\n                            .padding(ContinueReadingButtonGridPadding)\n                            .align(Alignment.BottomEnd),\n                    )\n                }\n            },\n        )\n    }\n', '                        iconSize = ContinueReadingButtonIconSizeLarge,\n                        onClick = onClickContinueReading,\n                        modifier = Modifier\n                            .padding(ContinueReadingButtonGridPadding)\n                            .align(Alignment.BottomEnd),\n                    )\n                }\n                if (readingProgress != null) {\n                    InkverseReadingProgress(\n                        progress = readingProgress,\n                        modifier = Modifier.align(Alignment.BottomCenter),\n                    )\n                }\n            },\n        )\n    }\n'), ('app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt', '    titleMaxLines: Int = 2,\n    coverAlpha: Float = 1f,\n    coverBadgeStart: (@Composable RowScope.() -> Unit)? = null,\n    coverBadgeEnd: (@Composable RowScope.() -> Unit)? = null,\n    onClickContinueReading: (() -> Unit)? = null,\n) {\n    GridItemSelectable(\n        isSelected = isSelected,\n        onClick = onClick,\n        onLongClick = onLongClick,\n', '    titleMaxLines: Int = 2,\n    coverAlpha: Float = 1f,\n    coverBadgeStart: (@Composable RowScope.() -> Unit)? = null,\n    coverBadgeEnd: (@Composable RowScope.() -> Unit)? = null,\n    onClickContinueReading: (() -> Unit)? = null,\n    readingProgress: Float? = null,\n) {\n    GridItemSelectable(\n        isSelected = isSelected,\n        onClick = onClick,\n        onLongClick = onLongClick,\n'), ('app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt', '                title = title,\n                style = MaterialTheme.typography.titleSmall,\n                minLines = 2,\n                maxLines = titleMaxLines,\n            )\n        }\n    }\n}\n\n/**\n', '                title = title,\n                style = MaterialTheme.typography.titleSmall,\n                minLines = 2,\n                maxLines = titleMaxLines,\n            )\n            if (readingProgress != null) {\n                InkverseReadingProgress(\n                    progress = readingProgress,\n                    modifier = Modifier.padding(horizontal = 4.dp),\n                )\n            }\n        }\n    }\n}\n\n/**\n'), ('app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt', '    onLongClick: () -> Unit,\n    badge: @Composable (RowScope.() -> Unit),\n    isSelected: Boolean = false,\n    coverAlpha: Float = 1f,\n    onClickContinueReading: (() -> Unit)? = null,\n) {\n    Row(\n        modifier = Modifier\n            .selectedBackground(isSelected)\n            .height(56.dp)\n', '    onLongClick: () -> Unit,\n    badge: @Composable (RowScope.() -> Unit),\n    isSelected: Boolean = false,\n    coverAlpha: Float = 1f,\n    onClickContinueReading: (() -> Unit)? = null,\n    readingProgress: Float? = null,\n) {\n    Row(\n        modifier = Modifier\n            .selectedBackground(isSelected)\n            .height(56.dp)\n'), ('app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt', '            modifier = Modifier\n                .fillMaxHeight()\n                .alpha(coverAlpha),\n            data = coverData,\n        )\n        Text(\n            text = TraducaoAutomatica.textoTraduzido(title),\n            modifier = Modifier\n                .padding(horizontal = 16.dp)\n                .weight(1f),\n            maxLines = 2,\n            overflow = TextOverflow.Ellipsis,\n            style = MaterialTheme.typography.bodyMedium,\n        )\n        BadgeGroup(content = badge)\n        if (onClickContinueReading != null) {\n            ContinueReadingButton(\n                size = ContinueReadingButtonSizeSmall,\n                iconSize = ContinueReadingButtonIconSizeSmall,\n                onClick = onClickContinueReading,\n                modifier = Modifier.padding(start = ContinueReadingButtonListSpacing),\n            )\n        }\n    }\n}\n\n@Composable\nprivate fun ContinueReadingButton(\n', '            modifier = Modifier\n                .fillMaxHeight()\n                .alpha(coverAlpha),\n            data = coverData,\n        )\n        Column(\n            modifier = Modifier\n                .padding(horizontal = 16.dp)\n                .weight(1f),\n        ) {\n            Text(\n                text = TraducaoAutomatica.textoTraduzido(title),\n                maxLines = 2,\n                overflow = TextOverflow.Ellipsis,\n                style = MaterialTheme.typography.bodyMedium,\n            )\n            if (readingProgress != null) {\n                InkverseReadingProgress(progress = readingProgress)\n            }\n        }\n        BadgeGroup(content = badge)\n        if (onClickContinueReading != null) {\n            ContinueReadingButton(\n                size = ContinueReadingButtonSizeSmall,\n                iconSize = ContinueReadingButtonIconSizeSmall,\n                onClick = onClickContinueReading,\n                modifier = Modifier.padding(start = ContinueReadingButtonListSpacing),\n            )\n        }\n    }\n}\n\n@Composable\nprivate fun InkverseReadingProgress(\n    progress: Float,\n    modifier: Modifier = Modifier,\n) {\n    val fraction = progress.coerceIn(0f, 1f)\n    Box(\n        modifier = modifier\n            .fillMaxWidth()\n            .height(3.dp)\n            .background(MaterialTheme.colorScheme.surfaceVariant),\n    ) {\n        Box(\n            modifier = Modifier\n                .fillMaxWidth(fraction)\n                .height(3.dp)\n                .background(MaterialTheme.colorScheme.primary),\n        )\n    }\n}\n\n@Composable\nprivate fun ContinueReadingButton(\n'), ('app/src/main/java/eu/kanade/presentation/library/components/LibraryComfortableGrid.kt', '                        sourceLanguage = libraryItem.badges.sourceLanguage,\n                    )\n                },\n                onLongClick = { onLongClick(libraryItem.libraryManga) },\n                onClick = { onClick(libraryItem.libraryManga) },\n                onClickContinueReading = if (onClickContinueReading != null && libraryItem.unreadCount > 0) {\n                    { onClickContinueReading(libraryItem.libraryManga) }\n                } else {\n                    null\n                },\n', '                        sourceLanguage = libraryItem.badges.sourceLanguage,\n                    )\n                },\n                onLongClick = { onLongClick(libraryItem.libraryManga) },\n                onClick = { onClick(libraryItem.libraryManga) },\n                readingProgress = libraryItem.libraryManga.totalChapters\n                    .takeIf { it > 0L }\n                    ?.let { total ->\n                        (libraryItem.libraryManga.readCount.toFloat() / total.toFloat())\n                            .coerceIn(0f, 1f)\n                    },\n                onClickContinueReading = if (onClickContinueReading != null && libraryItem.unreadCount > 0) {\n                    { onClickContinueReading(libraryItem.libraryManga) }\n                } else {\n                    null\n                },\n'), ('app/src/main/java/eu/kanade/presentation/library/components/LibraryCompactGrid.kt', '                        sourceLanguage = libraryItem.badges.sourceLanguage,\n                    )\n                },\n                onLongClick = { onLongClick(libraryItem.libraryManga) },\n                onClick = { onClick(libraryItem.libraryManga) },\n                onClickContinueReading = if (onClickContinueReading != null && libraryItem.unreadCount > 0) {\n                    { onClickContinueReading(libraryItem.libraryManga) }\n                } else {\n                    null\n                },\n', '                        sourceLanguage = libraryItem.badges.sourceLanguage,\n                    )\n                },\n                onLongClick = { onLongClick(libraryItem.libraryManga) },\n                onClick = { onClick(libraryItem.libraryManga) },\n                readingProgress = libraryItem.libraryManga.totalChapters\n                    .takeIf { it > 0L }\n                    ?.let { total ->\n                        (libraryItem.libraryManga.readCount.toFloat() / total.toFloat())\n                            .coerceIn(0f, 1f)\n                    },\n                onClickContinueReading = if (onClickContinueReading != null && libraryItem.unreadCount > 0) {\n                    { onClickContinueReading(libraryItem.libraryManga) }\n                } else {\n                    null\n                },\n'), ('app/src/main/java/eu/kanade/presentation/library/components/LibraryList.kt', '                        sourceLanguage = libraryItem.badges.sourceLanguage,\n                    )\n                },\n                onLongClick = { onLongClick(libraryItem.libraryManga) },\n                onClick = { onClick(libraryItem.libraryManga) },\n                onClickContinueReading = if (onClickContinueReading != null && libraryItem.unreadCount > 0) {\n                    { onClickContinueReading(libraryItem.libraryManga) }\n                } else {\n                    null\n                },\n', '                        sourceLanguage = libraryItem.badges.sourceLanguage,\n                    )\n                },\n                onLongClick = { onLongClick(libraryItem.libraryManga) },\n                onClick = { onClick(libraryItem.libraryManga) },\n                readingProgress = libraryItem.libraryManga.totalChapters\n                    .takeIf { it > 0L }\n                    ?.let { total ->\n                        (libraryItem.libraryManga.readCount.toFloat() / total.toFloat())\n                            .coerceIn(0f, 1f)\n                    },\n                onClickContinueReading = if (onClickContinueReading != null && libraryItem.unreadCount > 0) {\n                    { onClickContinueReading(libraryItem.libraryManga) }\n                } else {\n                    null\n                },\n')]


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 11" not in changelog:
        print("ABORTA: etapa 11 nao aplicada (pacote 114); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-INTEGRATION-STEP-11.md") is None:
        print("ABORTA: doc da etapa 11 nao existe (pacote 114); nada foi escrito.")
        return 1

    doc_rel = "docs/architecture/READ-LIBRARY-UI-STEP-12.md"
    atual_doc = ler(doc_rel)
    if atual_doc is not None and atual_doc != DOC:
        print(f"ABORTA: {doc_rel} ja existe e esta diferente; nada foi escrito.")
        return 1

    # Planejar as edicoes sobre o conteudo atual de cada arquivo.
    conteudos = {}
    for rel, antigo, novo in EDITS:
        if rel not in conteudos:
            conteudos[rel] = ler(rel)
            if conteudos[rel] is None:
                print(f"ABORTA: {rel} nao existe; nada foi escrito.")
                return 1
        texto = conteudos[rel]
        if novo in texto:
            continue  # ja aplicado
        if texto.count(antigo) != 1:
            print(f"ABORTA: ancora nao unica/ausente em {rel}; nada foi escrito.")
            return 1
        conteudos[rel] = texto.replace(antigo, novo, 1)

    # 2. Escrever.
    if atual_doc == DOC:
        print(f"ja aplicado: {doc_rel}")
    else:
        p = ROOT / doc_rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {doc_rel}")

    for rel, texto in conteudos.items():
        if ler(rel) == texto:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(texto, encoding="utf-8")
            print(f"atualizado: {rel}")

    if "etapa 12" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 12)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 12)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
