#!/usr/bin/env python3
# INKVERSE pacote 112 - arquitetura v9: integracao do progresso
# de leitura. ReaderViewModel usa ReadProgressPolicy do
# feature:read pra normalizar o indice da pagina; currentPage
# continua 1-based (capitulo sem paginas retorna 0), conclusao
# continua na ultima pagina, modo anonimo intacto e a gravacao
# segue pelo fluxo existente. Construido sobre o main com
# pacotes 11-111; nao desfaz nada. Ajustes vs zip v9: import
# novo na ordem alfabetica do spotless (o zip trazia antes de
# android.*) e secao do CHANGELOG no fim, igual as etapas
# anteriores (o zip punha em Unreleased com "### Added"
# duplicado). Rodar de novo nao duplica. Arquivo existente e
# diferente aborta sem sobrescrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

DOC = '# INKVERSE — Etapa 9: integração do progresso de leitura\n\n## Implementado\n\n- O `ReaderViewModel` agora utiliza `ReadProgressPolicy` do módulo `feature:read` para normalizar o índice da página recebida.\n- O estado visual `currentPage` continua usando numeração iniciada em 1; capítulos sem páginas retornam 0.\n- O índice normalizado é usado ao atualizar a página solicitada e o progresso pendente, evitando valores fora dos limites do capítulo.\n- Foi adicionada a conversão explícita entre índice zero-based e número de página armazenado (one-based), com teste unitário.\n- A gravação no banco continua sendo feita pelo fluxo existente `ChapterUpdate`, e o histórico continua usando `upsertHistory`. O modo anônimo permanece respeitado.\n\n## Limites desta etapa\n\n- Não foi criado um segundo banco de progresso: a persistência existente foi preservada.\n- A conclusão continua ocorrendo na última página, conforme o comportamento legado; o limiar de 90% permanece uma regra de domínio disponível, mas não substitui a regra do leitor nesta etapa.\n- Não foi possível confirmar compilação ou execução dos testes neste ambiente.\n\n## Próximo passo\n\nConectar a apresentação do progresso de leitura à biblioteca/detalhes do conteúdo, consumindo os dados persistidos sem duplicar o histórico.\n'

CHANGELOG = "\n## INKVERSE etapa 9 \u2014 integra\u00e7\u00e3o do progresso de leitura\n\n- `ReaderViewModel` usa `ReadProgressPolicy` do m\u00f3dulo `feature:read` pra normalizar o \u00edndice da p\u00e1gina.\n- Numera\u00e7\u00e3o visual continua iniciada em 1; conclus\u00e3o continua na \u00faltima p\u00e1gina e o modo an\u00f4nimo permanece respeitado.\n- Persist\u00eancia e hist\u00f3rico existentes preservados, sem segundo banco de progresso.\n"


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    doc_rel = "docs/architecture/READ-PROGRESS-STEP-9.md"
    atual = ler(doc_rel)
    if atual is not None and atual != DOC:
        print(f"ABORTA: {doc_rel} ja existe e esta diferente; nada foi escrito.")
        return 1

    progresso_rel = "feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadProgress.kt"
    progresso = ler(progresso_rel)
    if progresso is None:
        print("ABORTA: ReadProgress.kt nao existe (pacote 111 ainda nao aplicou); nada foi escrito.")
        return 1
    ancora_progresso = (
        "        return pageIndex.coerceIn(0, totalPages - 1)\n"
        "    }\n"
        "\n"
        "    /** Progress is based on the number of pages reached"
    )
    if "toStoredPageNumber" not in progresso and progresso.count(ancora_progresso) != 1:
        print("ABORTA: ancora do ReadProgress.kt nao e unica; nada foi escrito.")
        return 1

    teste_rel = "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadProgressTest.kt"
    teste = ler(teste_rel)
    if teste is None:
        print("ABORTA: ReadProgressTest.kt nao existe (pacote 111 ainda nao aplicou); nada foi escrito.")
        return 1
    ancora_teste = (
        "        assertEquals(0, ReadProgressPolicy.normalizePageIndex(3, 0))\n"
        "    }\n"
    )
    if "toStoredPageNumber" not in teste and teste.count(ancora_teste) != 1:
        print("ABORTA: ancora do ReadProgressTest.kt nao e unica; nada foi escrito.")
        return 1

    vm_rel = "app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt"
    vm = ler(vm_rel)
    if vm is None:
        print(f"ABORTA: {vm_rel} nao encontrado; nada foi escrito.")
        return 1
    ancora_import = (
        "import androidx.lifecycle.viewmodel.CreationExtras\n"
        "import dev.zacsweers.metro.AppScope\n"
    )
    if "ReadProgressPolicy" not in vm and vm.count(ancora_import) != 1:
        print("ABORTA: ancora de import do ReaderViewModel nao e unica; nada foi escrito.")
        return 1
    ancora_vm = (
        "    private fun updateChapterProgress(readerChapter: ReaderChapter, page: ReaderPage) {\n"
        "        val pageIndex = page.index\n"
        "\n"
        "        mutableState.update {\n"
        "            it.copy(currentPage = pageIndex + 1)\n"
        "        }\n"
    )
    ancora_read = "        val read = readerChapter.chapter.read || readerChapter.pages?.lastIndex == pageIndex\n"
    if "ReadProgressPolicy.normalizePageIndex" not in vm:
        if vm.count(ancora_vm) != 1 or vm.count(ancora_read) != 1:
            print("ABORTA: ancora de updateChapterProgress nao e unica; nada foi escrito.")
            return 1

    changelog = ler("CHANGELOG.md")
    if changelog is None:
        print("ABORTA: CHANGELOG.md nao encontrado; nada foi escrito.")
        return 1
    if "## INKVERSE etapa 9" not in changelog and "## Etapa 8" not in changelog:
        print("ABORTA: secao da etapa 8 nao esta no CHANGELOG (pacote 111 ainda nao aplicou); nada foi escrito.")
        return 1

    # 2. Escrever.
    p = ROOT / doc_rel
    if p.exists():
        print(f"ja aplicado: {doc_rel}")
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {doc_rel}")

    if "toStoredPageNumber" in progresso:
        print(f"ja aplicado: {progresso_rel}")
    else:
        novo = progresso.replace(
            ancora_progresso,
            "        return pageIndex.coerceIn(0, totalPages - 1)\n"
            "    }\n"
            "\n"
            "    /** Converts a zero-based page index to the one-based value stored by the legacy reader. */\n"
            "    public fun toStoredPageNumber(pageIndex: Int, totalPages: Int): Int =\n"
            "        if (totalPages <= 0) 0 else normalizePageIndex(pageIndex, totalPages) + 1\n"
            "\n"
            "    /** Progress is based on the number of pages reached",
        )
        (ROOT / progresso_rel).write_text(novo, encoding="utf-8")
        print(f"editado: {progresso_rel}")

    if "toStoredPageNumber" in teste:
        print(f"ja aplicado: {teste_rel}")
    else:
        novo = teste.replace(
            ancora_teste,
            ancora_teste
            + "\n"
            + "    @Test\n"
            + "    fun `converts normalized page index to stored one based page number`() {\n"
            + "        assertEquals(1, ReadProgressPolicy.toStoredPageNumber(0, 12))\n"
            + "        assertEquals(12, ReadProgressPolicy.toStoredPageNumber(99, 12))\n"
            + "        assertEquals(0, ReadProgressPolicy.toStoredPageNumber(4, 0))\n"
            + "    }\n",
        )
        (ROOT / teste_rel).write_text(novo, encoding="utf-8")
        print(f"editado: {teste_rel}")

    if "ReadProgressPolicy.normalizePageIndex" in vm:
        print(f"ja aplicado: {vm_rel}")
    else:
        novo = vm.replace(
            ancora_import,
            "import androidx.lifecycle.viewmodel.CreationExtras\n"
            "import app.inkverse.feature.read.domain.ReadProgressPolicy\n"
            "import dev.zacsweers.metro.AppScope\n",
        )
        novo = novo.replace(
            ancora_vm,
            "    private fun updateChapterProgress(readerChapter: ReaderChapter, page: ReaderPage) {\n"
            "        val totalPages = readerChapter.pages?.size ?: 0\n"
            "        val pageIndex = ReadProgressPolicy.normalizePageIndex(page.index, totalPages)\n"
            "\n"
            "        mutableState.update {\n"
            "            it.copy(currentPage = ReadProgressPolicy.toStoredPageNumber(pageIndex, totalPages))\n"
            "        }\n",
        )
        novo = novo.replace(
            ancora_read,
            "        // Keep the existing completion semantics (the final page completes the chapter),\n"
            "        // while sharing the feature's bounds-safe page index with the reader.\n"
            "        val read = readerChapter.chapter.read || (totalPages > 0 && pageIndex == totalPages - 1)\n",
        )
        (ROOT / vm_rel).write_text(novo, encoding="utf-8")
        print(f"editado: {vm_rel}")

    if "## INKVERSE etapa 9" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("editado: CHANGELOG.md")

    print("Pacote 112 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
