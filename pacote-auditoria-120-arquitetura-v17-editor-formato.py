#!/usr/bin/env python3
# INKVERSE pacote 120 - arquitetura v17: editor de formato na
# biblioteca. Acao "Classificar N selecionada(s)" + dialogo
# Manga/Manhwa/Manhua/HQ/Automatico no LibraryContent, aplicado
# em lote pelo LibraryViewModel (setInkverseContentTypeForSelection,
# limpa a selecao), persistido pelo marcador nas anotacoes.
# Construido sobre o main com pacotes 11-119; nao desfaz nada.
# Conferido no main: selection Set<Long> no LibraryContent,
# selectedManga List<Manga> e clearSelection() no LibraryViewModel,
# LibraryContent so e chamado pelo LibraryTab (parametro novo sem
# default nao quebra outro chamador). Textos fixos em portugues
# (limite do pacote 75). remember do dialogo dentro do if e grupo
# condicional do Compose; chosenType reinicia a cada abertura.
# Ajustes vs zip: imports reordenados pro spotless (no zip vinham
# fora de ordem); secao do CHANGELOG no fim, padrao das etapas.
# Linhas Kotlin novas <=120 sem quebrar sintaxe (licao 113).
# Exige etapa 16 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = "docs/architecture/INKVERSE-CONTENT-TYPE-EDITOR-STEP-17.md"
LC_REL = "app/src/main/java/eu/kanade/presentation/library/components/LibraryContent.kt"
TAB_REL = "app/src/main/java/eu/kanade/tachiyomi/ui/library/LibraryTab.kt"
VM_REL = "app/src/main/java/eu/kanade/tachiyomi/ui/library/LibraryViewModel.kt"

DOC = '# INKVERSE — Etapa 17: editor de formato na biblioteca\n\n## Entrega\n\n- A biblioteca exibe a ação **Classificar N selecionada(s)** quando há obras selecionadas.\n- O diálogo permite escolher Mangá, Manhwa, Manhua, HQ ou Automático.\n- A ação aplica a classificação a todas as obras selecionadas pelo `LibraryViewModel`.\n- A classificação é persistida pelo mecanismo `ReadContentTypeOverride` no campo de notas existente, preservando o conteúdo não relacionado.\n- Após salvar, a seleção é limpa; a biblioteca volta a refletir os dados emitidos pelo repositório.\n\n## Como usar\n\n1. Na biblioteca, mantenha pressionada uma obra para entrar no modo de seleção.\n2. Selecione uma ou mais obras.\n3. Toque em **Classificar N selecionada(s)**.\n4. Escolha o formato e toque em **Salvar**.\n5. Escolha **Automático** para remover a substituição manual e voltar à classificação por metadados.\n\n## Limites\n\n- O editor é em lote para as obras selecionadas; não foi adicionado um menu individual em cada capa.\n- A atualização visual depende da emissão de dados atualizados pelo repositório de mangás.\n- A compilação e os testes devem ser executados em ambiente Android/Gradle configurado.\n'
CHANGELOG = '\n## INKVERSE etapa 17 — editor de formato na biblioteca\n\n- Ação "Classificar N selecionada(s)" na biblioteca quando há obras selecionadas.\n- Diálogo para escolher Mangá, Manhwa, Manhua, HQ ou Automático, aplicado em lote às selecionadas.\n- Classificação persistida pelo marcador nas anotações existentes, preservando o restante; seleção limpa após salvar.\n- Editor em lote; menu individual por capa e esconder o marcador das anotações continuam pendentes.\n'
LC_EDITS = [('import androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.calculateEndPadding\n', 'import androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.calculateEndPadding\n'), ('import androidx.compose.foundation.pager.rememberPagerState\nimport androidx.compose.material3.MaterialTheme\n', 'import androidx.compose.foundation.pager.rememberPagerState\nimport androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.MaterialTheme\n'), ('import androidx.compose.material3.PrimaryScrollableTabRow\nimport androidx.compose.material3.Tab\n', 'import androidx.compose.material3.PrimaryScrollableTabRow\nimport androidx.compose.material3.RadioButton\nimport androidx.compose.material3.Tab\n'), ('import androidx.compose.material3.Tab\nimport androidx.compose.runtime.Composable\n', 'import androidx.compose.material3.Tab\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\n'), ('import androidx.compose.runtime.setValue\nimport androidx.compose.ui.Modifier\n', 'import androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\n'), ('import androidx.compose.ui.unit.dp\nimport app.inkverse.feature.read.domain.ReadLibrarySection\n', 'import androidx.compose.ui.unit.dp\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadLibrarySection\n'), ('    getItemsForCategory: (Category) -> List<LibraryItem>,\n) {\n', '    getItemsForCategory: (Category) -> List<LibraryItem>,\n    onSetSelectedContentType: (ReadContentType?) -> Unit,\n) {\n'), ('        var selectedReadSection by remember { mutableStateOf(ReadLibrarySection.ALL) }\n', '        var selectedReadSection by remember { mutableStateOf(ReadLibrarySection.ALL) }\n        var showContentTypeDialog by remember { mutableStateOf(false) }\n\n        // INKVERSE: textos fixos em portugues (limite do pacote 75).\n        if (selection.isNotEmpty()) {\n            Row(\n                modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),\n                verticalAlignment = Alignment.CenterVertically,\n            ) {\n                TextButton(onClick = { showContentTypeDialog = true }) {\n                    Text("Classificar ${selection.size} selecionada(s)")\n                }\n            }\n        }\n\n        if (showContentTypeDialog) {\n            var chosenType by remember { mutableStateOf<ReadContentType?>(ReadContentType.MANGA) }\n            AlertDialog(\n                onDismissRequest = { showContentTypeDialog = false },\n                title = { Text("Formato das obras selecionadas") },\n                text = {\n                    Column {\n                        listOf(\n                            ReadContentType.MANGA to "Mangá",\n                            ReadContentType.MANHWA to "Manhwa",\n                            ReadContentType.MANHUA to "Manhua",\n                            ReadContentType.COMIC to "HQ",\n                            null to "Automático",\n                        ).forEach { (type, label) ->\n                            Row(verticalAlignment = Alignment.CenterVertically) {\n                                RadioButton(selected = chosenType == type, onClick = { chosenType = type })\n                                Text(label)\n                            }\n                        }\n                    }\n                },\n                confirmButton = {\n                    TextButton(\n                        onClick = {\n                            onSetSelectedContentType(chosenType)\n                            showContentTypeDialog = false\n                        },\n                    ) { Text("Salvar") }\n                },\n                dismissButton = {\n                    TextButton(onClick = { showContentTypeDialog = false }) { Text("Cancelar") }\n                },\n            )\n        }\n')]
TAB_EDITS = [('                    getItemsForCategory = { state.getItemsForCategory(it) },\n', '                    getItemsForCategory = { state.getItemsForCategory(it) },\n                    onSetSelectedContentType = viewModel::setInkverseContentTypeForSelection,\n')]
VM_EDITS = [('    fun getDisplayMode(): PreferenceMutableState<LibraryDisplayMode> {\n', '    /** Apply one explicit INKVERSE format to the current library selection. */\n    fun setInkverseContentTypeForSelection(contentType: ReadContentType?) {\n        val mangas = selectedManga\n        appScope.launch {\n            mangas.forEach { manga ->\n                val updatedNotes = ReadContentTypeOverride.write(manga.notes, contentType)\n                updateManga.await(MangaUpdate(manga.id) { notes = updatedNotes })\n            }\n            clearSelection()\n        }\n    }\n\n    fun getDisplayMode(): PreferenceMutableState<LibraryDisplayMode> {\n')]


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
    if changelog is None or "etapa 16" not in changelog:
        print("ABORTA: etapa 16 nao aplicada (pacote 119); nada foi escrito.")
        return 1
    if ler("docs/architecture/CONTENT-TYPE-OVERRIDE-STEP-16.md") is None:
        print("ABORTA: doc da etapa 16 nao existe (pacote 119); nada foi escrito.")
        return 1

    atual_doc = ler(DOC_REL)
    if atual_doc is not None and atual_doc != DOC:
        print(f"ABORTA: {DOC_REL} ja existe e esta diferente; nada foi escrito.")
        return 1

    resultados = []
    for rel, edits in ((LC_REL, LC_EDITS), (TAB_REL, TAB_EDITS), (VM_REL, VM_EDITS)):
        texto = ler(rel)
        if texto is None:
            print(f"ABORTA: {rel} ausente; nada foi escrito.")
            return 1
        novo = aplicar(texto, edits, rel)
        if novo is None:
            return 1
        resultados.append((rel, novo))

    if atual_doc == DOC:
        print(f"ja aplicado: {DOC_REL}")
    else:
        p = ROOT / DOC_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {DOC_REL}")
    for rel, conteudo in resultados:
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 17" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 17)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 17)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
