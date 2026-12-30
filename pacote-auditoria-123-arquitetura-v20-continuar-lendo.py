#!/usr/bin/env python3
# INKVERSE pacote 123 - arquitetura v20: Continuar lendo retoma
# capitulo parcialmente lido (lastPageRead > 0) antes do proximo
# nao lido legado, sem armazenamento duplicado. Construido sobre o
# main com pacotes 11-122; nao desfaz nada. Conferido no main:
# getChaptersByMangaId.await(id, applyScanlatorFilter = true),
# List<Chapter>.getNextUnread(manga, downloadedOnly, downloadManager),
# preferences.downloadedOnly.get(), downloadManager e imports
# Dispatchers/withContext ja usados no LibraryViewModel (o metodo
# novo espelha getNextUnreadChapter); Chapter.sourceOrder Long e
# lastPageRead Int. Sem import novo. Linhas Kotlin <=120 sem
# quebrar sintaxe (licao 113). Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 19 aplicada antes. Rodar de novo nao
# duplica; arquivo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-HISTORY-INTEGRATION-STEP-20.md'
VM_REL = 'app/src/main/java/eu/kanade/tachiyomi/ui/library/LibraryViewModel.kt'
TAB_REL = 'app/src/main/java/eu/kanade/tachiyomi/ui/library/LibraryTab.kt'
ANCORA_VM = '    suspend fun getNextUnreadChapter(manga: Manga): Chapter? {\n'
VELHO_TAB = 'viewModel.getNextUnreadChapter(it.manga)'
NOVO_TAB = 'viewModel.getContinueReadingChapter(it.manga)'
DOC = '# INKVERSE — Integração do histórico à biblioteca (Etapa 20)\n\n## Implementado\n\n- A ação existente **Continuar lendo** agora consulta os capítulos da obra antes de abrir o leitor.\n- Um capítulo não concluído com `lastPageRead > 0` tem prioridade, para que o `ReaderActivity` existente retome a página persistida.\n- Se não existir capítulo parcialmente lido, a ação mantém o comportamento legado e abre o próximo capítulo não lido.\n- Não foi criado armazenamento duplicado: a posição continua vindo do campo `Chapter.lastPageRead` já persistido pelo repositório existente.\n\n## Limite conhecido\n\nO modelo `Chapter` não possui um timestamp de última abertura por capítulo. Quando há mais de um capítulo parcialmente lido, o adaptador escolhe deterministicamente pelo maior `sourceOrder`; isso não prova qual foi aberto por último. O campo `LibraryManga.lastRead` oferece data no nível da obra, não identifica o capítulo correspondente.\n\n## Validação\n\nO ZIP foi verificado com `unzip -t`. A compilação e os testes automatizados não foram executados neste ambiente.\n'
METODO = "    /**\n     * Returns the best available resume target for the library's Continue Reading action.\n     * A partially read, unread chapter is preferred so its persisted lastPageRead is restored\n     * by the existing ReaderActivity. If there is no partial chapter, retain the legacy\n     * next-unread behavior.\n     *\n     * The current Chapter model has no per-chapter last-opened timestamp. Therefore sourceOrder\n     * is used only to choose deterministically among multiple partially read chapters; this\n     * cannot guarantee which one was opened most recently.\n     */\n    suspend fun getContinueReadingChapter(manga: Manga): Chapter? {\n        val chapters = getChaptersByMangaId.await(manga.id, applyScanlatorFilter = true)\n        return withContext(Dispatchers.Default) {\n            chapters\n                .asSequence()\n                .filter { !it.read && it.lastPageRead > 0 }\n                .maxByOrNull { it.sourceOrder }\n                ?: chapters.getNextUnread(manga, preferences.downloadedOnly.get(), downloadManager)\n        }\n    }\n\n"
CHANGELOG = '\n## INKVERSE etapa 20 — retomada de leitura na biblioteca\n\n- A ação Continuar lendo prioriza capítulo parcialmente lido (`lastPageRead > 0`), retomando a página salva pelo leitor existente.\n- Sem capítulo parcial, mantém o comportamento legado de abrir o próximo capítulo não lido.\n- Sem armazenamento duplicado; entre vários capítulos parciais a escolha é determinística pelo maior `sourceOrder`, pois não há timestamp de última abertura por capítulo.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 19" not in changelog:
        print("ABORTA: etapa 19 nao aplicada (pacote 122); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-HISTORY-INTEGRATION-STEP-19.md") is None:
        print("ABORTA: doc da etapa 19 nao existe (pacote 122); nada foi escrito.")
        return 1

    doc_atual = ler(DOC_REL)
    if doc_atual is not None and doc_atual != DOC:
        print(f"ABORTA: {DOC_REL} ja existe e esta diferente; nada foi escrito.")
        return 1

    vm = ler(VM_REL)
    if vm is None:
        print(f"ABORTA: {VM_REL} nao existe; nada foi escrito.")
        return 1
    vm_novo = None
    if "getContinueReadingChapter" in vm:
        if METODO not in vm or vm.count("getContinueReadingChapter") != 1:
            print(f"ABORTA: {VM_REL} ja tem getContinueReadingChapter diferente; nada foi escrito.")
            return 1
    else:
        if vm.count(ANCORA_VM) != 1:
            print(f"ABORTA: ancora do LibraryViewModel nao e unica; nada foi escrito.")
            return 1
        vm_novo = vm.replace(ANCORA_VM, METODO + ANCORA_VM, 1)

    tab = ler(TAB_REL)
    if tab is None:
        print(f"ABORTA: {TAB_REL} nao existe; nada foi escrito.")
        return 1
    tab_novo = None
    if NOVO_TAB in tab:
        if tab.count(NOVO_TAB) != 1 or VELHO_TAB in tab:
            print(f"ABORTA: {TAB_REL} em estado inesperado; nada foi escrito.")
            return 1
    else:
        if tab.count(VELHO_TAB) != 1:
            print(f"ABORTA: ancora do LibraryTab nao e unica; nada foi escrito.")
            return 1
        tab_novo = tab.replace(VELHO_TAB, NOVO_TAB, 1)

    if doc_atual == DOC:
        print(f"ja aplicado: {DOC_REL}")
    else:
        p = ROOT / DOC_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {DOC_REL}")
    if vm_novo is None:
        print(f"ja aplicado: {VM_REL}")
    else:
        (ROOT / VM_REL).write_text(vm_novo, encoding="utf-8")
        print(f"atualizado: {VM_REL} (getContinueReadingChapter)")
    if tab_novo is None:
        print(f"ja aplicado: {TAB_REL}")
    else:
        (ROOT / TAB_REL).write_text(tab_novo, encoding="utf-8")
        print(f"atualizado: {TAB_REL} (Continuar lendo)")
    if "etapa 20" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 20)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 20)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
