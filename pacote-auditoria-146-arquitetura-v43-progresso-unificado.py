#!/usr/bin/env python3
# INKVERSE pacote 146 - arquitetura v43, progresso
# unificado (2026-12-30): contrato puro de dominio
# pra itens retomaveis de manga e anime, sem tela.
# Construido sobre o main com pacotes 11-145; nao
# desfaz nada. Nao altera persistencia, migracoes,
# telas nem navegacao.
# O QUE ENTRA: doc UNIFIED-PROGRESS-STEP-43.md,
# UnifiedProgress.kt em :domain (ProgressMediaType,
# UnifiedProgressEntry com IDs opacos, fracao de
# progresso limitada a 0..1 e chave estavel tipada,
# e UnifiedProgressFeed.merge: descarta posicao
# zero, deduplica mantendo o mais recente, ordena
# por timestamp decrescente com desempate pela
# chave e aplica o limite, 20 por padrao) e o
# teste unitario. Secao "etapa 43" no fim do
# CHANGELOG. Exige a etapa 42 aplicada antes.
# CONFERENCIAS: KDocs sem comentario aninhado,
# linhas <=120 nos arquivos Kotlin, testes
# simulados mentalmente (combinacao manga+anime
# mais recente primeiro, duplicata mantem a mais
# nova e posicao zero sai, fracao limitada e
# total desconhecido zero, limite invalido lanca
# IllegalArgumentException).
# AJUSTE vs zip: o teste usava kotlin.test, que
# nao existe no catalogo do projeto - adaptado
# pra JUnit Jupiter (Assertions.assertEquals,
# assertThrows no lugar de assertFailsWith e
# org.junit.jupiter.api.Test), mesmos casos e
# valores. Doc e contrato verbatim do zip.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/UNIFIED-PROGRESS-STEP-43.md': '# INKVERSE v43 — progresso unificado\n\n## Objetivo\n\nDefinir no domínio um formato comum para itens que podem ser retomados, sem fazer o módulo `:domain` depender dos modelos SQLDelight, Android, Compose ou de um player específico.\n\n## Contrato\n\n`UnifiedProgressEntry` representa uma unidade retomável de leitura ou reprodução. `ProgressMediaType` separa `MANGA` e `ANIME`. Os identificadores são strings opacas para impedir colisões entre IDs numéricos pertencentes a subsistemas diferentes.\n\n## Política de agregação\n\n`UnifiedProgressFeed.merge`:\n\n1. recebe entradas de mangá e anime;\n2. descarta entradas com posição zero;\n3. deduplica pela chave composta de tipo, mídia e item, mantendo a atualização mais recente;\n4. ordena por timestamp decrescente e usa a chave como desempate determinístico;\n5. aplica o limite solicitado (20 por padrão).\n\nA fração de progresso é limitada a `0..1`; quando o total é desconhecido ou zero, retorna `0`.\n\n## Limite desta etapa\n\nA v43 fornece os contratos e as regras puras de domínio, além de testes unitários. Não altera persistência, migrações, telas nem navegação. A adaptação dos repositórios de histórico de leitura e Watch e a apresentação de uma lista combinada devem ser feitas em etapas posteriores, após validar a integração com os modelos reais.\n', 'domain/src/main/java/app/inkverse/domain/progress/UnifiedProgress.kt': 'package app.inkverse.domain.progress\n\n/** Common, UI-independent representation of an item that can be resumed. */\npublic enum class ProgressMediaType { MANGA, ANIME }\n\n/**\n * IDs are opaque strings because manga/chapter and anime/episode IDs are owned\n * by different data sources and must not collide when their numeric values match.\n */\npublic data class UnifiedProgressEntry(\n    val mediaType: ProgressMediaType,\n    val mediaId: String,\n    val itemId: String,\n    val title: String,\n    val itemTitle: String,\n    val thumbnailUrl: String?,\n    val position: Long,\n    val total: Long,\n    val updatedAtEpochMs: Long,\n) {\n    init {\n        require(mediaId.isNotBlank()) { "Media ID cannot be blank" }\n        require(itemId.isNotBlank()) { "Item ID cannot be blank" }\n        require(title.isNotBlank()) { "Title cannot be blank" }\n        require(itemTitle.isNotBlank()) { "Item title cannot be blank" }\n        require(position >= 0L) { "Progress position cannot be negative" }\n        require(total >= 0L) { "Progress total cannot be negative" }\n        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }\n    }\n\n    /** A bounded 0..1 ratio; unknown totals produce zero. */\n    public val progressFraction: Float\n        get() = if (total <= 0L) 0f else (position.toDouble() / total).coerceIn(0.0, 1.0).toFloat()\n\n    /** Stable key includes media type so unrelated IDs cannot collide. */\n    public val stableKey: String\n        get() = "${mediaType.name}:$mediaId:$itemId"\n}\n\n/** Deterministic merge policy for the unified Continue Reading/Watching feed. */\npublic object UnifiedProgressFeed {\n    public fun merge(\n        mangaEntries: Iterable<UnifiedProgressEntry>,\n        animeEntries: Iterable<UnifiedProgressEntry>,\n        limit: Int = DEFAULT_LIMIT,\n    ): List<UnifiedProgressEntry> {\n        require(limit >= 0) { "Limit cannot be negative" }\n        val newestByKey = LinkedHashMap<String, UnifiedProgressEntry>()\n        (mangaEntries.asSequence() + animeEntries.asSequence())\n            .filter { it.position > 0L }\n            .forEach { candidate ->\n                val current = newestByKey[candidate.stableKey]\n                if (current == null || candidate.updatedAtEpochMs > current.updatedAtEpochMs) {\n                    newestByKey[candidate.stableKey] = candidate\n                }\n            }\n        return newestByKey.values\n            .sortedWith(\n                compareByDescending<UnifiedProgressEntry> { it.updatedAtEpochMs }\n                    .thenBy { it.stableKey },\n            )\n            .take(limit)\n    }\n\n    public const val DEFAULT_LIMIT: Int = 20\n}\n', 'domain/src/test/kotlin/app/inkverse/domain/progress/UnifiedProgressTest.kt': 'package app.inkverse.domain.progress\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertThrows\nimport org.junit.jupiter.api.Test\n\nclass UnifiedProgressTest {\n    private fun entry(\n        type: ProgressMediaType,\n        mediaId: String,\n        itemId: String,\n        position: Long,\n        updatedAt: Long,\n    ) = UnifiedProgressEntry(\n        mediaType = type,\n        mediaId = mediaId,\n        itemId = itemId,\n        title = "Title",\n        itemTitle = "Part",\n        thumbnailUrl = null,\n        position = position,\n        total = 100,\n        updatedAtEpochMs = updatedAt,\n    )\n\n    @Test\n    fun mergeCombinesMangaAndAnimeNewestFirst() {\n        val manga = entry(ProgressMediaType.MANGA, "1", "10", 20, 100)\n        val anime = entry(ProgressMediaType.ANIME, "1", "10", 40, 200)\n        assertEquals(listOf(anime, manga), UnifiedProgressFeed.merge(listOf(manga), listOf(anime)))\n    }\n\n    @Test\n    fun mergeKeepsNewestDuplicateAndDropsZeroProgress() {\n        val old = entry(ProgressMediaType.MANGA, "1", "10", 10, 100)\n        val newest = entry(ProgressMediaType.MANGA, "1", "10", 50, 300)\n        val empty = entry(ProgressMediaType.ANIME, "2", "20", 0, 500)\n        assertEquals(listOf(newest), UnifiedProgressFeed.merge(listOf(old), listOf(newest, empty)))\n    }\n\n    @Test\n    fun progressFractionIsBoundedAndUnknownTotalIsZero() {\n        assertEquals(1f, entry(ProgressMediaType.MANGA, "1", "1", 150, 1).progressFraction)\n        assertEquals(0f, entry(ProgressMediaType.ANIME, "1", "1", 50, 1).copy(total = 0).progressFraction)\n    }\n\n    @Test\n    fun invalidLimitIsRejected() {\n        assertThrows(IllegalArgumentException::class.java) {\n            UnifiedProgressFeed.merge(emptyList(), emptyList(), -1)\n        }\n    }\n}\n'}
CHANGELOG = '\n## INKVERSE etapa 43 — progresso unificado\n\n- Contrato puro de progresso unificado no modulo `:domain` (`app.inkverse.domain.progress`), independente de Android, Compose, banco de dados e player: `UnifiedProgressEntry` representa uma unidade retomavel de leitura ou reproducao, com `ProgressMediaType` separando `MANGA` e `ANIME`, IDs opacos em texto (sem colisao entre subsistemas), posicao, total, miniatura e timestamp. A fracao de progresso e limitada a `0..1` e total desconhecido ou zero retorna `0`. `UnifiedProgressFeed.merge` combina mangas e animes, descarta posicao zero, deduplica pela chave tipada mantendo a atualizacao mais recente, ordena por timestamp decrescente com desempate deterministico pela chave e aplica o limite (20 por padrao), com testes unitarios. Sem mudanca de tela, persistencia, migracao ou navegacao; a ligacao com os repositorios de historico/Watch e a lista combinada ficam pra etapas posteriores.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 42" not in changelog:
        print("ABORTA: etapa 42 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/WATCH-DOMAIN-BOUNDARY-STEP-42.md") is None:
        print("ABORTA: doc da etapa 42 ausente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if "etapa 43" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 146")
    return 0


if __name__ == "__main__":
    sys.exit(main())
