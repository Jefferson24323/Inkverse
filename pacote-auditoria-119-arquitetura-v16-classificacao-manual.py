#!/usr/bin/env python3
# INKVERSE pacote 119 - arquitetura v16: classificacao manual
# persistida. Marcador reservado [[INKVERSE_CONTENT_TYPE:...]] no
# campo Manga.notes existente (sem migracao de banco, sem segunda
# fonte de verdade); ReadContentTypeOverride le/escreve/limpa
# preservando as anotacoes; mapper prefere o override explicito
# antes do automatico; LibraryViewModel.setInkverseContentType
# persiste via UpdateManga. Dialogo de edicao na UI ainda nao
# existe - e a proxima etapa.
# Construido sobre o main com pacotes 11-118; nao desfaz nada.
# Conferido no main: Manga.notes (String), MangaUpdate(notes=),
# updateManga.await e appScope no LibraryViewModel, Manga e
# MangaUpdate ja importados. Teste ja vinha em JUnit Jupiter.
# Limite conhecido: o marcador aparece VISIVEL na tela de
# anotacoes da obra (MangaNotesTextArea/MangaScreen exibem
# manga.notes cru) ate a etapa do dialogo esconder/tratar isso.
# Ajustes vs zip: imports reordenados pro spotless (app.inkverse
# depois de androidx e antes de dev no LibraryViewModel;
# ReadContentTypeOverride entre ReadContentClassifier e
# ReadLibraryEntry no mapper); secao do CHANGELOG no fim, padrao
# das etapas. Linhas Kotlin <=120 sem quebrar sintaxe (licao 113).
# Exige etapa 15 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = "docs/architecture/CONTENT-TYPE-OVERRIDE-STEP-16.md"
OVERRIDE_REL = (
    "feature/read/src/main/kotlin/app/inkverse/feature/read/domain/"
    "ReadContentTypeOverride.kt"
)
TEST_REL = (
    "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/"
    "ReadContentTypeOverrideTest.kt"
)
VM_REL = "app/src/main/java/eu/kanade/tachiyomi/ui/library/LibraryViewModel.kt"
MAPPER_REL = "app/src/main/java/eu/kanade/tachiyomi/ui/library/inkverse/ReadLibraryEntryMapper.kt"

DOC = '# INKVERSE — Content type override (Step 16)\n\n## What changed\n\nManual format selections are persisted through the existing `Manga.notes` field using a reserved marker:\n\n- `[[INKVERSE_CONTENT_TYPE:MANGA]]`\n- `[[INKVERSE_CONTENT_TYPE:MANHWA]]`\n- `[[INKVERSE_CONTENT_TYPE:MANHUA]]`\n- `[[INKVERSE_CONTENT_TYPE:COMIC]]`\n\n`ReadContentTypeOverride` reads, writes, replaces, and clears this marker while preserving ordinary notes. `LibraryManga.toInkverseReadLibraryEntry()` now checks an explicit override before applying automatic classification. `LibraryViewModel.setInkverseContentType()` persists changes through the existing `UpdateManga` interactor.\n\n## Scope and limitations\n\nThis avoids a database schema migration and avoids a second source of truth. The actual Compose edit dialog/control is not yet exposed, so the method is currently an integration entry point for the next UI step. Ordinary note text and its leading/trailing spaces are preserved; only line-break separators left by a removed marker are trimmed at the end. Backup behavior relies on the existing notes field being backed up by the project.\n\n## Validation\n\nUnit tests cover round-trip persistence, replacing an override, and clearing an override. Gradle compilation and tests have not been run in this environment.\n'
OVERRIDE = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\n\n/**\n * Stores the user\'s explicit INKVERSE format selection in the existing manga notes field.\n * Only the reserved marker is managed here; all other user notes are preserved verbatim.\n */\npublic object ReadContentTypeOverride {\n    private const val PREFIX = "[[INKVERSE_CONTENT_TYPE:"\n    private const val SUFFIX = "]]"\n    private val markerRegex = Regex("\\\\[\\\\[INKVERSE_CONTENT_TYPE:(MANGA|MANHWA|MANHUA|COMIC)\\\\]\\\\]")\n\n    public fun read(notes: String): ReadContentType? = markerRegex.find(notes)\n        ?.groupValues\n        ?.getOrNull(1)\n        ?.let { value -> ReadContentType.values().firstOrNull { it.name == value } }\n\n    public fun write(notes: String, type: ReadContentType?): String {\n        val cleanNotes = markerRegex.replace(notes, "").trimEnd(\'\\n\', \'\\r\')\n        if (type == null) return cleanNotes\n        val marker = "$PREFIX${type.name}$SUFFIX"\n        return if (cleanNotes.isBlank()) marker else "$cleanNotes\\n$marker"\n    }\n}\n'
TEST = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Test\n\nclass ReadContentTypeOverrideTest {\n    @Test\n    fun `writes and reads explicit type while preserving notes`() {\n        val stored = ReadContentTypeOverride.write("Nota pessoal", ReadContentType.MANHWA)\n        assertEquals(ReadContentType.MANHWA, ReadContentTypeOverride.read(stored))\n        assertEquals("Nota pessoal", stored.substringBefore("\\n[[INKVERSE_CONTENT_TYPE:"))\n    }\n\n    @Test\n    fun `replaces previous type instead of duplicating markers`() {\n        val first = ReadContentTypeOverride.write("Minha nota", ReadContentType.MANHWA)\n        val second = ReadContentTypeOverride.write(first, ReadContentType.COMIC)\n        assertEquals(ReadContentType.COMIC, ReadContentTypeOverride.read(second))\n        assertEquals(1, Regex("\\\\[\\\\[INKVERSE_CONTENT_TYPE:").findAll(second).count())\n    }\n\n    @Test\n    fun `null removes override and leaves ordinary notes`() {\n        val stored = ReadContentTypeOverride.write("Minha nota", ReadContentType.MANHUA)\n        assertEquals("Minha nota", ReadContentTypeOverride.write(stored, null))\n    }\n}\n'
CHANGELOG = '\n## INKVERSE etapa 16 — classificação manual persistida\n\n- Escolha manual de formato persistida com marcador reservado no campo de anotações existente, sem migração de banco.\n- Anotações do usuário preservadas ao definir, trocar ou limpar a classificação.\n- Adaptador da biblioteca prefere a classificação manual explícita antes da automática por metadados.\n- `LibraryViewModel.setInkverseContentType` como ponto de persistência; diálogo de edição na UI ainda pendente.\n- Testes unitários de gravar/ler, trocar e limpar a classificação.\n'
VM_EDITS = [('import androidx.lifecycle.viewModelScope\nimport dev.zacsweers.metro.AppScope\n', 'import androidx.lifecycle.viewModelScope\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadContentTypeOverride\nimport dev.zacsweers.metro.AppScope\n'), ('    fun getDisplayMode(): PreferenceMutableState<LibraryDisplayMode> {\n', "    /** Persist an explicit INKVERSE format choice while preserving the user's existing notes. */\n    fun setInkverseContentType(manga: Manga, contentType: ReadContentType?) {\n        appScope.launch {\n            val updatedNotes = ReadContentTypeOverride.write(manga.notes, contentType)\n            updateManga.await(MangaUpdate(manga.id) { notes = updatedNotes })\n        }\n    }\n\n    fun getDisplayMode(): PreferenceMutableState<LibraryDisplayMode> {\n")]
MAPPER_EDITS = [('import app.inkverse.feature.read.domain.ReadContentClassifier\nimport app.inkverse.feature.read.domain.ReadLibraryEntry\n', 'import app.inkverse.feature.read.domain.ReadContentClassifier\nimport app.inkverse.feature.read.domain.ReadContentTypeOverride\nimport app.inkverse.feature.read.domain.ReadLibraryEntry\n'), ('        manualOverride = manualContentType,\n', '        manualOverride = manualContentType ?: ReadContentTypeOverride.read(manga.notes),\n')]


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
    if changelog is None or "etapa 15" not in changelog:
        print("ABORTA: etapa 15 nao aplicada (pacote 118); nada foi escrito.")
        return 1
    if ler("docs/architecture/CONTENT-CLASSIFICATION-STEP-15.md") is None:
        print("ABORTA: doc da etapa 15 nao existe (pacote 118); nada foi escrito.")
        return 1

    novos = ((DOC_REL, DOC), (OVERRIDE_REL, OVERRIDE), (TEST_REL, TEST))
    for rel, conteudo in novos:
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    vm = ler(VM_REL)
    if vm is None:
        print("ABORTA: LibraryViewModel ausente; nada foi escrito.")
        return 1
    vm_novo = aplicar(vm, VM_EDITS, VM_REL)
    if vm_novo is None:
        return 1
    mapper = ler(MAPPER_REL)
    if mapper is None:
        print("ABORTA: ReadLibraryEntryMapper ausente; nada foi escrito.")
        return 1
    mapper_novo = aplicar(mapper, MAPPER_EDITS, MAPPER_REL)
    if mapper_novo is None:
        return 1

    for rel, conteudo in novos:
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in ((VM_REL, vm_novo), (MAPPER_REL, mapper_novo)):
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 16" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 16)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 16)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
