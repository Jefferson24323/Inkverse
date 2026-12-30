#!/usr/bin/env python3
# INKVERSE pacote 114 - arquitetura v11: ponte da biblioteca.
# ReadLibraryEntryMapper converte LibraryManga (agregado atual)
# em ReadLibraryEntry, sem inventar capitulo/pagina de retomada
# (lastChapterId nulo, lastPageNumber 0) e sem mudar tela nem
# LibraryViewModel. Construido sobre o main com pacotes 11-113;
# nao desfaz nada. Campos conferidos no main atual: id,
# manga.title, totalChapters/readCount/unreadCount (Long) e
# lastRead (kotlin.time.Instant?, toEpochMilliseconds).
# Exige a etapa 10 aplicada antes. Rodar de novo nao duplica.
# Arquivo existente e diferente aborta sem sobrescrever
# (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

DOC = '# INKVERSE — Etapa 11: ponte entre a biblioteca existente e o domínio de leitura\n\n## Implementado\n\n- Adicionado `ReadLibraryEntryMapper` no módulo `app`.\n- O adaptador converte `LibraryManga` para `ReadLibraryEntry`, usando contagem total/lida/não lida e data da última leitura já presentes no agregado atual.\n- Valores numéricos são limitados ao intervalo `Int` para respeitar o contrato do domínio.\n- Títulos vazios recebem um rótulo neutro.\n- O tipo atual é `MANGA`, pois o modelo `LibraryManga` existente não diferencia de forma confiável mangá, manhwa, manhua e HQ.\n\n## Limites deliberados\n\n- O agregado `LibraryManga` não fornece o ID do último capítulo nem a última página. Por isso o adaptador não inventa esses dados e deixa `lastChapterId` nulo e `lastPageNumber` em zero.\n- O mapper é uma ponte de dados; não altera a tela Compose, não injeta um novo fluxo no `LibraryViewModel` e não cria uma segunda fonte de verdade.\n- A próxima integração deve obter o capítulo/página a partir do histórico real e então expor um fluxo agregado no `LibraryViewModel`.\n\n## Validação\n\n- Revisão estática do tipo de origem e do contrato de destino.\n- Build Gradle e testes automatizados não executados neste ambiente.\n'

MAPPER = 'package eu.kanade.tachiyomi.ui.library.inkverse\n\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadLibraryEntry\nimport tachiyomi.domain.library.model.LibraryManga\n\n/**\n * Adapts the existing Mihon library aggregate to the INKVERSE read-library domain.\n * Page/chapter resume identifiers are intentionally left empty: LibraryManga does not\n * contain that information and it must come from the reader-history repository.\n */\ninternal fun LibraryManga.toInkverseReadLibraryEntry(): ReadLibraryEntry = ReadLibraryEntry(\n    contentId = id.coerceAtLeast(0L),\n    title = manga.title.ifBlank { "Sem título" },\n    contentType = ReadContentType.MANGA,\n    totalChapters = totalChapters.coerceAtLeast(0L).coerceAtMost(Int.MAX_VALUE.toLong()).toInt(),\n    readChapters = readCount.coerceAtLeast(0L).coerceAtMost(Int.MAX_VALUE.toLong()).toInt(),\n    unreadChapters = unreadCount.coerceAtLeast(0L).coerceAtMost(Int.MAX_VALUE.toLong()).toInt(),\n    lastReadAtMillis = lastRead?.toEpochMilliseconds(),\n    lastChapterId = null,\n    lastPageNumber = 0,\n)\n'

CHANGELOG = '\n## INKVERSE etapa 11 — ponte da biblioteca de leitura\n\n- Adicionado adaptador entre `LibraryManga` e o domínio de biblioteca de leitura do INKVERSE (`ReadLibraryEntryMapper`, no módulo `app`).\n- Capítulo/página de retomada não são inventados: ficam nulos até virem do histórico real do leitor; nenhuma tela muda nesta etapa.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 10" not in changelog:
        print("ABORTA: etapa 10 nao aplicada (pacote 113); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-STEP-10.md") is None:
        print("ABORTA: doc da etapa 10 nao existe (pacote 113); nada foi escrito.")
        return 1

    novos = [
        ("docs/architecture/READ-LIBRARY-INTEGRATION-STEP-11.md", DOC),
        (
            "app/src/main/java/eu/kanade/tachiyomi/ui/library/inkverse/ReadLibraryEntryMapper.kt",
            MAPPER,
        ),
    ]
    for rel, conteudo in novos:
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    # 2. Escrever.
    for rel, conteudo in novos:
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")

    if "etapa 11" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 11)")
    else:
        p = ROOT / "CHANGELOG.md"
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        p.write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 11)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
