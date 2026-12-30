#!/usr/bin/env python3
# INKVERSE pacote 145 - arquitetura v42, fronteira
# de dominio do Watch (2026-12-30): move os
# contratos Watch de feature/watch pra :domain
# (pacote app.inkverse.domain.watch), removendo a
# dependencia invertida :data -> :feature:watch.
# Construido sobre o main com pacotes 11-144; nao
# desfaz nada. Nao muda tela nem comportamento, sem
# tabela/migracao SQLDelight.
# O QUE ENTRA: doc WATCH-DOMAIN-BOUNDARY-STEP-42.md
# e os 3 arquivos em domain/ (WatchDomain,
# WatchPlaybackSession e o teste; so muda a linha
# do package); apaga os 3 antigos de feature/watch;
# data/build.gradle.kts perde projects.feature.watch;
# feature/watch/build.gradle.kts ganha
# projects.domain; imports novos no
# WatchRepositoryImpl. Secao "etapa 42" no fim do
# CHANGELOG. Exige a correcao 144 aplicada antes.
# CONFERENCIAS no main atual: nenhuma referencia a
# app.inkverse.feature.watch.domain alem dos 3
# arquivos movidos e dos imports do
# WatchRepositoryImpl; domain/build.gradle.kts ja
# tem testImplementation(libs.bundles.test) +
# junit platform launcher pro teste movido.
# AJUSTES vs zip: (1) o teste do zip revertia pra
# kotlin.test, que nao existe no catalogo do
# projeto - mantido o teste do main (JUnit Jupiter
# + kotest shouldBe, mesmos casos/valores), so com
# o package novo; (2) imports do
# WatchRepositoryImpl em ordem spotless
# (app.cash, app.inkverse.domain.watch em ordem
# alfabetica, dev.zacsweers), nao a ordem do zip;
# (3) mantido o bloco de dependencias de teste do
# feature/watch (pacote 110), que o zip nao tinha.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente (novo ou antigo a apagar) ou
# ancora nao unica aborta sem escrever (confere
# tudo antes de escrever/apagar). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/WATCH-DOMAIN-BOUNDARY-STEP-42.md': '# INKVERSE — etapa 42: fronteira de domínio do Watch\n\n## Objetivo\n\nRemover a dependência arquitetural invertida `:data -> :feature:watch`. Os contratos de anime e reprodução são modelos/regras de domínio e não devem pertencer a um módulo de apresentação.\n\n## Alterações\n\n- Movidos `WatchAnime`, `WatchEpisode`, IDs, `WatchPlaybackRequest`, `WatchPlaybackProgress` e `WatchRepository` para `:domain`, no pacote `app.inkverse.domain.watch`.\n- Movidos `WatchPlaybackSnapshot` e `WatchPlaybackPolicy` para `:domain`, mantendo as regras puras de retomada e conclusão.\n- Movido o teste `WatchPlaybackSessionTest` para os testes de `:domain`.\n- `:feature:watch` agora depende de `:domain` para consumir os contratos.\n- `:data` continua implementando `WatchRepository`, mas deixa de depender de `:feature:watch`.\n- `:app` continua compondo os módulos `:data` e `:feature:watch`.\n\n## Grafo de dependências relevante\n\n```text\n:app ───────► :feature:watch ─────► :domain\n  │                                  ▲\n  └─────────► :data ─────────────────┘\n```\n\n## Compatibilidade\n\n- Não houve alteração nas tabelas SQLDelight nem nas migrações.\n- Não houve alteração nos tipos/valores persistidos ou na política de progresso.\n- O pacote Kotlin dos contratos mudou de `app.inkverse.feature.watch.domain` para `app.inkverse.domain.watch`; referências internas do projeto foram atualizadas.\n\n## Validação\n\n- Conferir referências antigas: nenhuma importação de `app.inkverse.feature.watch.domain` deve permanecer.\n- Conferir que `data/build.gradle.kts` não depende de `projects.feature.watch`.\n- Executar `:domain:test`, `:data:compileDebugKotlin`, `:feature:watch:compileDebugKotlin` e a compilação do APK no CI.\n\nA compilação não é declarada como validada nesta etapa até a execução dos comandos no ambiente Gradle/Android.\n', 'domain/src/main/java/app/inkverse/domain/watch/WatchDomain.kt': 'package app.inkverse.domain.watch\n\n/** Stable identifiers are owned by the legacy data layer; feature APIs expose opaque IDs. */\n@JvmInline\npublic value class WatchAnimeId(public val value: Long)\n\n@JvmInline\npublic value class WatchEpisodeId(public val value: Long)\n\n@JvmInline\npublic value class WatchSourceId(public val value: Long)\n\n/** Read-only anime summary suitable for catalogue, library and continue-watching UI. */\npublic data class WatchAnime(\n    val id: WatchAnimeId,\n    val sourceId: WatchSourceId,\n    val title: String,\n    val thumbnailUrl: String?,\n    val description: String?,\n    val genres: List<String>,\n    val inLibrary: Boolean,\n)\n\n/** Episode metadata and persisted playback progress. */\npublic data class WatchEpisode(\n    val id: WatchEpisodeId,\n    val animeId: WatchAnimeId,\n    val title: String,\n    val number: Double,\n    val isWatched: Boolean,\n    val positionMs: Long,\n    val durationMs: Long,\n) {\n    public val isInProgress: Boolean\n        get() = !isWatched && positionMs > 0L && (durationMs <= 0L || positionMs < durationMs)\n}\n\n/** Request passed from Watch UI to the existing playback implementation. */\npublic data class WatchPlaybackRequest(\n    val animeId: WatchAnimeId,\n    val episodeId: WatchEpisodeId,\n    val startPositionMs: Long = 0L,\n) {\n    init {\n        require(startPositionMs >= 0L) { "Playback position cannot be negative" }\n    }\n}\n\n/** Progress updates are persisted by the data layer, never by the UI feature. */\npublic data class WatchPlaybackProgress(\n    val episodeId: WatchEpisodeId,\n    val positionMs: Long,\n    val durationMs: Long,\n    val updatedAtEpochMs: Long,\n) {\n    init {\n        require(positionMs >= 0L) { "Playback position cannot be negative" }\n        require(durationMs >= 0L) { "Duration cannot be negative" }\n        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }\n    }\n}\n\n/** Feature-facing repository boundary. Implementations belong in a data integration module. */\npublic interface WatchRepository {\n    public suspend fun getLibrary(): List<WatchAnime>\n    public suspend fun getAnime(animeId: WatchAnimeId): WatchAnime?\n    public suspend fun getEpisodes(animeId: WatchAnimeId): List<WatchEpisode>\n    public suspend fun getContinueWatching(limit: Int): List<Pair<WatchAnime, WatchEpisode>>\n    public suspend fun saveProgress(progress: WatchPlaybackProgress)\n    public suspend fun setWatched(episodeId: WatchEpisodeId, watched: Boolean)\n}\n', 'domain/src/main/java/app/inkverse/domain/watch/WatchPlaybackSession.kt': 'package app.inkverse.domain.watch\n\n/**\n * Pure playback-session rules shared by Watch UI and the player adapter.\n *\n * This type deliberately does not depend on Android, MPV, SQLDelight or Compose.\n * The app/player layer can translate MPV readings into snapshots and persist the\n * resulting progress through WatchRepository.\n */\npublic data class WatchPlaybackSnapshot(\n    val episodeId: WatchEpisodeId,\n    val positionMs: Long,\n    val durationMs: Long,\n    val updatedAtEpochMs: Long,\n) {\n    init {\n        require(positionMs >= 0L) { "Position cannot be negative" }\n        require(durationMs >= 0L) { "Duration cannot be negative" }\n        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }\n    }\n\n    public fun toProgress(): WatchPlaybackProgress =\n        WatchPlaybackProgress(\n            episodeId = episodeId,\n            positionMs = positionMs.coerceAtMost(durationMs.takeIf { it > 0L } ?: Long.MAX_VALUE),\n            durationMs = durationMs,\n            updatedAtEpochMs = updatedAtEpochMs,\n        )\n}\n\n/** Playback resume and completion rules, independent of any player engine. */\npublic object WatchPlaybackPolicy {\n    /** Consider an episode complete at 90%, matching the Watch data query. */\n    public const val COMPLETION_PERCENT: Int = 90\n\n    public fun isCompleted(positionMs: Long, durationMs: Long): Boolean {\n        if (durationMs <= 0L) return false\n        return positionMs >= (durationMs * COMPLETION_PERCENT / 100L)\n    }\n\n    /**\n     * Returns a safe resume point. Optional rewind helps avoid resuming exactly\n     * at a scene transition; it never returns a negative value.\n     */\n    public fun resumePosition(\n        savedPositionMs: Long,\n        durationMs: Long,\n        rewindMs: Long = 0L,\n    ): Long {\n        if (savedPositionMs <= 0L || durationMs <= 0L) return 0L\n        require(rewindMs >= 0L) { "Rewind cannot be negative" }\n        val bounded = savedPositionMs.coerceAtMost(durationMs)\n        return (bounded - rewindMs).coerceAtLeast(0L)\n    }\n}\n', 'domain/src/test/kotlin/app/inkverse/domain/watch/WatchPlaybackSessionTest.kt': 'package app.inkverse.domain.watch\n\nimport io.kotest.matchers.shouldBe\nimport org.junit.jupiter.api.Test\n\nclass WatchPlaybackSessionTest {\n    @Test\n    fun completionUsesNinetyPercentThreshold() {\n        WatchPlaybackPolicy.isCompleted(899, 1_000) shouldBe false\n        WatchPlaybackPolicy.isCompleted(900, 1_000) shouldBe true\n        WatchPlaybackPolicy.isCompleted(1_000, 0) shouldBe false\n    }\n\n    @Test\n    fun resumePositionIsBoundedAndNeverNegative() {\n        WatchPlaybackPolicy.resumePosition(0, 10_000, 2_000) shouldBe 0L\n        WatchPlaybackPolicy.resumePosition(5_000, 10_000, 2_000) shouldBe 3_000L\n        WatchPlaybackPolicy.resumePosition(50_000, 10_000, 2_000) shouldBe 8_000L\n        WatchPlaybackPolicy.resumePosition(1_000, 10_000, 2_000) shouldBe 0L\n    }\n\n    @Test\n    fun snapshotConvertsToBoundedRepositoryProgress() {\n        val snapshot = WatchPlaybackSnapshot(\n            episodeId = WatchEpisodeId(42),\n            positionMs = 12_000,\n            durationMs = 10_000,\n            updatedAtEpochMs = 123,\n        )\n        snapshot.toProgress().positionMs shouldBe 10_000L\n        snapshot.toProgress().episodeId.value shouldBe 42\n    }\n}\n'}
DELETE_FILES = {'feature/watch/src/main/kotlin/app/inkverse/feature/watch/domain/WatchDomain.kt': 'package app.inkverse.feature.watch.domain\n\n/** Stable identifiers are owned by the legacy data layer; feature APIs expose opaque IDs. */\n@JvmInline\npublic value class WatchAnimeId(public val value: Long)\n\n@JvmInline\npublic value class WatchEpisodeId(public val value: Long)\n\n@JvmInline\npublic value class WatchSourceId(public val value: Long)\n\n/** Read-only anime summary suitable for catalogue, library and continue-watching UI. */\npublic data class WatchAnime(\n    val id: WatchAnimeId,\n    val sourceId: WatchSourceId,\n    val title: String,\n    val thumbnailUrl: String?,\n    val description: String?,\n    val genres: List<String>,\n    val inLibrary: Boolean,\n)\n\n/** Episode metadata and persisted playback progress. */\npublic data class WatchEpisode(\n    val id: WatchEpisodeId,\n    val animeId: WatchAnimeId,\n    val title: String,\n    val number: Double,\n    val isWatched: Boolean,\n    val positionMs: Long,\n    val durationMs: Long,\n) {\n    public val isInProgress: Boolean\n        get() = !isWatched && positionMs > 0L && (durationMs <= 0L || positionMs < durationMs)\n}\n\n/** Request passed from Watch UI to the existing playback implementation. */\npublic data class WatchPlaybackRequest(\n    val animeId: WatchAnimeId,\n    val episodeId: WatchEpisodeId,\n    val startPositionMs: Long = 0L,\n) {\n    init {\n        require(startPositionMs >= 0L) { "Playback position cannot be negative" }\n    }\n}\n\n/** Progress updates are persisted by the data layer, never by the UI feature. */\npublic data class WatchPlaybackProgress(\n    val episodeId: WatchEpisodeId,\n    val positionMs: Long,\n    val durationMs: Long,\n    val updatedAtEpochMs: Long,\n) {\n    init {\n        require(positionMs >= 0L) { "Playback position cannot be negative" }\n        require(durationMs >= 0L) { "Duration cannot be negative" }\n        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }\n    }\n}\n\n/** Feature-facing repository boundary. Implementations belong in a data integration module. */\npublic interface WatchRepository {\n    public suspend fun getLibrary(): List<WatchAnime>\n    public suspend fun getAnime(animeId: WatchAnimeId): WatchAnime?\n    public suspend fun getEpisodes(animeId: WatchAnimeId): List<WatchEpisode>\n    public suspend fun getContinueWatching(limit: Int): List<Pair<WatchAnime, WatchEpisode>>\n    public suspend fun saveProgress(progress: WatchPlaybackProgress)\n    public suspend fun setWatched(episodeId: WatchEpisodeId, watched: Boolean)\n}\n', 'feature/watch/src/main/kotlin/app/inkverse/feature/watch/domain/WatchPlaybackSession.kt': 'package app.inkverse.feature.watch.domain\n\n/**\n * Pure playback-session rules shared by Watch UI and the player adapter.\n *\n * This type deliberately does not depend on Android, MPV, SQLDelight or Compose.\n * The app/player layer can translate MPV readings into snapshots and persist the\n * resulting progress through WatchRepository.\n */\npublic data class WatchPlaybackSnapshot(\n    val episodeId: WatchEpisodeId,\n    val positionMs: Long,\n    val durationMs: Long,\n    val updatedAtEpochMs: Long,\n) {\n    init {\n        require(positionMs >= 0L) { "Position cannot be negative" }\n        require(durationMs >= 0L) { "Duration cannot be negative" }\n        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }\n    }\n\n    public fun toProgress(): WatchPlaybackProgress =\n        WatchPlaybackProgress(\n            episodeId = episodeId,\n            positionMs = positionMs.coerceAtMost(durationMs.takeIf { it > 0L } ?: Long.MAX_VALUE),\n            durationMs = durationMs,\n            updatedAtEpochMs = updatedAtEpochMs,\n        )\n}\n\n/** Playback resume and completion rules, independent of any player engine. */\npublic object WatchPlaybackPolicy {\n    /** Consider an episode complete at 90%, matching the Watch data query. */\n    public const val COMPLETION_PERCENT: Int = 90\n\n    public fun isCompleted(positionMs: Long, durationMs: Long): Boolean {\n        if (durationMs <= 0L) return false\n        return positionMs >= (durationMs * COMPLETION_PERCENT / 100L)\n    }\n\n    /**\n     * Returns a safe resume point. Optional rewind helps avoid resuming exactly\n     * at a scene transition; it never returns a negative value.\n     */\n    public fun resumePosition(\n        savedPositionMs: Long,\n        durationMs: Long,\n        rewindMs: Long = 0L,\n    ): Long {\n        if (savedPositionMs <= 0L || durationMs <= 0L) return 0L\n        require(rewindMs >= 0L) { "Rewind cannot be negative" }\n        val bounded = savedPositionMs.coerceAtMost(durationMs)\n        return (bounded - rewindMs).coerceAtLeast(0L)\n    }\n}\n', 'feature/watch/src/test/kotlin/app/inkverse/feature/watch/domain/WatchPlaybackSessionTest.kt': 'package app.inkverse.feature.watch.domain\n\nimport io.kotest.matchers.shouldBe\nimport org.junit.jupiter.api.Test\n\nclass WatchPlaybackSessionTest {\n    @Test\n    fun completionUsesNinetyPercentThreshold() {\n        WatchPlaybackPolicy.isCompleted(899, 1_000) shouldBe false\n        WatchPlaybackPolicy.isCompleted(900, 1_000) shouldBe true\n        WatchPlaybackPolicy.isCompleted(1_000, 0) shouldBe false\n    }\n\n    @Test\n    fun resumePositionIsBoundedAndNeverNegative() {\n        WatchPlaybackPolicy.resumePosition(0, 10_000, 2_000) shouldBe 0L\n        WatchPlaybackPolicy.resumePosition(5_000, 10_000, 2_000) shouldBe 3_000L\n        WatchPlaybackPolicy.resumePosition(50_000, 10_000, 2_000) shouldBe 8_000L\n        WatchPlaybackPolicy.resumePosition(1_000, 10_000, 2_000) shouldBe 0L\n    }\n\n    @Test\n    fun snapshotConvertsToBoundedRepositoryProgress() {\n        val snapshot = WatchPlaybackSnapshot(\n            episodeId = WatchEpisodeId(42),\n            positionMs = 12_000,\n            durationMs = 10_000,\n            updatedAtEpochMs = 123,\n        )\n        snapshot.toProgress().positionMs shouldBe 10_000L\n        snapshot.toProgress().episodeId.value shouldBe 42\n    }\n}\n'}
EDITS = [('data/build.gradle.kts', '    implementation(projects.core.metro)\n    implementation(projects.feature.watch)\n\n    implementation(libs.metro.runtime)\n', '    implementation(projects.core.metro)\n\n    implementation(libs.metro.runtime)\n'), ('feature/watch/build.gradle.kts', 'dependencies {\n    implementation(projects.core.common)\n}\n', 'dependencies {\n    implementation(projects.core.common)\n    implementation(projects.domain)\n}\n'), ('data/src/main/java/tachiyomi/data/watch/WatchRepositoryImpl.kt', 'import app.inkverse.feature.watch.domain.WatchAnime\nimport app.inkverse.feature.watch.domain.WatchAnimeId\nimport app.inkverse.feature.watch.domain.WatchEpisode\nimport app.inkverse.feature.watch.domain.WatchEpisodeId\nimport app.inkverse.feature.watch.domain.WatchPlaybackProgress\nimport app.inkverse.feature.watch.domain.WatchRepository\nimport app.inkverse.feature.watch.domain.WatchSourceId\n', 'import app.inkverse.domain.watch.WatchAnime\nimport app.inkverse.domain.watch.WatchAnimeId\nimport app.inkverse.domain.watch.WatchEpisode\nimport app.inkverse.domain.watch.WatchEpisodeId\nimport app.inkverse.domain.watch.WatchPlaybackProgress\nimport app.inkverse.domain.watch.WatchRepository\nimport app.inkverse.domain.watch.WatchSourceId\n')]
CHANGELOG = '\n## INKVERSE etapa 42 — fronteira de dominio do Watch\n\n- Os contratos de anime/reproducao (`WatchAnime`, `WatchEpisode`, IDs, `WatchPlaybackRequest`, `WatchPlaybackProgress`, `WatchRepository`) e as regras puras de retomada/conclusao (`WatchPlaybackSnapshot`/`WatchPlaybackPolicy`), com o teste, saem de `:feature:watch` para `:domain`, no pacote `app.inkverse.domain.watch` (so a linha do pacote muda). `:data` continua implementando `WatchRepository` sem depender de `:feature:watch` — some a dependencia invertida `:data -> :feature:watch` — e `:feature:watch` passa a depender de `:domain`. Sem mudanca de tela, de comportamento, de tabela ou de migracao SQLDelight.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "correcao 144" not in changelog:
        print("ABORTA: correcao 144 nao aplicada; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    for rel, esperado in DELETE_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != esperado:
            print(f"ABORTA: {rel} esta diferente do esperado; nada foi escrito.")
            return 1
    novos = {}
    for rel, antigo, novo in EDITS:
        atual = novos.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            novos[rel] = atual
            continue
        if atual.count(antigo) != 1:
            print(f"ABORTA: ancora nao unica em {rel}: {antigo[:60]!r}; nada foi escrito.")
            return 1
        novos[rel] = atual.replace(antigo, novo)
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel in DELETE_FILES:
        p = ROOT / rel
        if p.exists():
            p.unlink()
            print(f"apagado: {rel}")
        else:
            print(f"ja aplicado: {rel} (ausente)")
    for rel, conteudo in novos.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 42" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 145")
    return 0


if __name__ == "__main__":
    sys.exit(main())
