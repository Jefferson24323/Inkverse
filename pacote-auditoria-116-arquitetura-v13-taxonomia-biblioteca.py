#!/usr/bin/env python3
# INKVERSE pacote 116 - arquitetura v13: taxonomia da biblioteca.
# Secoes Todos/Mangas/Manhwas/Manhuas/HQs com filtro e contagens
# puros no feature:read + teste; nenhuma aba visivel muda e nada
# classifica obra existente (adaptador atual segue MANGA).
# Construido sobre o main com pacotes 11-115; nao desfaz nada.
# ReadContentType conferido no main (MANGA/MANHWA/MANHUA/COMIC);
# teste ja em JUnit Jupiter, sem kotlin.test; linhas <= 120.
# Exige a etapa 12 aplicada antes. Rodar de novo nao duplica.
# Arquivo existente e diferente aborta sem sobrescrever
# (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()


NOVOS = {
    "docs/architecture/READ-LIBRARY-SECTIONS-STEP-13.md": '# INKVERSE — Etapa 13: taxonomia de biblioteca\n\n## Entrega\n\n- Definidas seções explícitas para Todos, Mangás, Manhwas, Manhuas e HQs.\n- Criada política de filtragem por tipo de conteúdo, sem dependência de Compose, banco ou fontes.\n- Criado resumo de contagens para alimentar abas e filtros na camada de apresentação.\n- Adicionado teste cobrindo filtragem e contagens.\n\n## Limites conhecidos\n\nA classificação depende de `ReadContentType` informado pela origem/adaptador. O adaptador atual de `LibraryManga` ainda classifica os itens como `MANGA`, pois o agregado legado não oferece um campo confiável que diferencie os quatro formatos. Portanto, esta etapa prepara a taxonomia e as regras, mas não classifica automaticamente obras já existentes nem altera as abas visíveis da biblioteca.\n\n## Próxima integração\n\nA camada de dados deverá persistir ou fornecer o tipo de conteúdo por obra. Depois disso, a UI poderá renderizar as seções e contagens sem heurísticas frágeis baseadas no título ou nome da fonte.\n',
    "feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadLibrarySections.kt": 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\n\n/** Explicit content-type sections used by the INKVERSE library. */\npublic enum class ReadLibrarySection(public val contentType: ReadContentType?) {\n    ALL(null),\n    MANGA(ReadContentType.MANGA),\n    MANHWA(ReadContentType.MANHWA),\n    MANHUA(ReadContentType.MANHUA),\n    COMICS(ReadContentType.COMIC),\n}\n\n/** Stable section metadata for rendering tabs without coupling the domain to Compose. */\npublic data class ReadLibrarySectionSummary(\n    val section: ReadLibrarySection,\n    val itemCount: Int,\n)\n\npublic object ReadLibrarySections {\n    public fun filter(\n        entries: List<ReadLibraryEntry>,\n        section: ReadLibrarySection,\n    ): List<ReadLibraryEntry> = section.contentType?.let { type ->\n        entries.filter { it.contentType == type }\n    } ?: entries.toList()\n\n    public fun summarize(entries: List<ReadLibraryEntry>): List<ReadLibrarySectionSummary> =\n        ReadLibrarySection.values().map { section ->\n            ReadLibrarySectionSummary(section, filter(entries, section).size)\n        }\n}\n',
}

CHANGELOG = '\n## INKVERSE etapa 13 — categorias por formato\n\n- Criadas seções de biblioteca para Todos, Mangás, Manhwas, Manhuas e HQs.\n- Adicionadas regras puras de filtragem por tipo e resumo de contagens para a UI.\n- Adicionado teste de filtragem e contagens.\n- Classificação automática e abas visuais ainda dependem de uma fonte confiável do tipo de conteúdo por obra.\n'

TESTE_REL = "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadLibraryTest.kt"
ANCORA = '    @Test fun `clamps counters and identifies continuation`() {\n'
TESTE_NOVO = '    @Test fun `sections filter by explicit content type and summarize counts`() {\n        val summaries = ReadLibrarySections.summarize(entries)\n        assertEquals(listOf(3, 1, 1, 0, 1), summaries.map { it.itemCount })\n        assertEquals(listOf(2L), ReadLibrarySections.filter(entries, ReadLibrarySection.MANHWA).map { it.contentId })\n        assertEquals(listOf(3L), ReadLibrarySections.filter(entries, ReadLibrarySection.COMICS).map { it.contentId })\n        assertEquals(entries, ReadLibrarySections.filter(entries, ReadLibrarySection.ALL))\n    }\n\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 12" not in changelog:
        print("ABORTA: etapa 12 nao aplicada (pacote 115); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-UI-STEP-12.md") is None:
        print("ABORTA: doc da etapa 12 nao existe (pacote 115); nada foi escrito.")
        return 1

    for rel, conteudo in NOVOS.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    teste = ler(TESTE_REL)
    if teste is None:
        print(f"ABORTA: {TESTE_REL} nao existe; nada foi escrito.")
        return 1
    if TESTE_NOVO in teste:
        teste_novo = teste
    elif teste.count(ANCORA) != 1:
        print(f"ABORTA: ancora nao unica/ausente em {TESTE_REL}; nada foi escrito.")
        return 1
    else:
        teste_novo = teste.replace(ANCORA, TESTE_NOVO + ANCORA, 1)

    # 2. Escrever.
    for rel, conteudo in NOVOS.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")

    if ler(TESTE_REL) == teste_novo:
        print(f"ja aplicado: {TESTE_REL}")
    else:
        (ROOT / TESTE_REL).write_text(teste_novo, encoding="utf-8")
        print(f"atualizado: {TESTE_REL}")

    if "etapa 13" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 13)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 13)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
