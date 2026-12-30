#!/usr/bin/env python3
# INKVERSE pacote 110 - arquitetura v7: fronteira do player.
# WatchPlaybackSnapshot + WatchPlaybackPolicy (retomar/concluir 90%),
# puros, sem Android/MPV, com testes unitarios. Nao injeta nada no
# PlayerActivity nem troca o caminho de salvar atual.
# Construido sobre o main com pacotes 11-109; nao desfaz nada.
# Ajustes minimos vs zip v7: teste adaptado de kotlin.test (nao
# existe no catalogo) pro padrao da v4 (JUnit Jupiter + Kotest),
# feature/watch ganha a dependencia de teste igual ao feature/home,
# e a secao do CHANGELOG entra limpa (o zip trazia um \\n literal).
# Rodar de novo nao duplica. Arquivo existente e diferente aborta
# sem sobrescrever (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

DOC = '# Watch / Player boundary — Step 7\n\n## What this step adds\n\n- `WatchPlaybackSnapshot`: validated, engine-neutral playback readings.\n- `WatchPlaybackPolicy`: common resume and 90% completion rules.\n- Conversion from a snapshot to `WatchPlaybackProgress`.\n- Unit tests for completion, resume bounds and progress conversion.\n\n## Important integration status\n\nThis step establishes the contract and policy only. It does **not** yet inject\n`WatchRepository` into `PlayerActivity` or replace the existing `AnimeBanco`\npersistence path. The existing MPV player continues to own playback and its\ncurrent save path remains unchanged, avoiding a risky duplicate-write migration.\n\n## Next integration task\n\nAdd an app-layer adapter that receives MPV position/duration snapshots and calls\n`WatchRepository.saveProgress` off the main thread. Preserve anonymous-mode\nbehavior, Chromecast readings, download cleanup and current episode-advance logic.\nOnly after parity tests should the legacy `AnimeBanco.salvarProgresso` call be\nremoved or redirected.\n\n## Validation\n\nTests are added but have not been executed in this environment. A full Android\nGradle build is still required before treating this change as compile-verified.\n'

SESSAO = 'package app.inkverse.feature.watch.domain\n\n/**\n * Pure playback-session rules shared by Watch UI and the player adapter.\n *\n * This type deliberately does not depend on Android, MPV, SQLDelight or Compose.\n * The app/player layer can translate MPV readings into snapshots and persist the\n * resulting progress through WatchRepository.\n */\npublic data class WatchPlaybackSnapshot(\n    val episodeId: WatchEpisodeId,\n    val positionMs: Long,\n    val durationMs: Long,\n    val updatedAtEpochMs: Long,\n) {\n    init {\n        require(positionMs >= 0L) { "Position cannot be negative" }\n        require(durationMs >= 0L) { "Duration cannot be negative" }\n        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }\n    }\n\n    public fun toProgress(): WatchPlaybackProgress =\n        WatchPlaybackProgress(\n            episodeId = episodeId,\n            positionMs = positionMs.coerceAtMost(durationMs.takeIf { it > 0L } ?: Long.MAX_VALUE),\n            durationMs = durationMs,\n            updatedAtEpochMs = updatedAtEpochMs,\n        )\n}\n\n/** Playback resume and completion rules, independent of any player engine. */\npublic object WatchPlaybackPolicy {\n    /** Consider an episode complete at 90%, matching the Watch data query. */\n    public const val COMPLETION_PERCENT: Int = 90\n\n    public fun isCompleted(positionMs: Long, durationMs: Long): Boolean {\n        if (durationMs <= 0L) return false\n        return positionMs >= (durationMs * COMPLETION_PERCENT / 100L)\n    }\n\n    /**\n     * Returns a safe resume point. Optional rewind helps avoid resuming exactly\n     * at a scene transition; it never returns a negative value.\n     */\n    public fun resumePosition(\n        savedPositionMs: Long,\n        durationMs: Long,\n        rewindMs: Long = 0L,\n    ): Long {\n        if (savedPositionMs <= 0L || durationMs <= 0L) return 0L\n        require(rewindMs >= 0L) { "Rewind cannot be negative" }\n        val bounded = savedPositionMs.coerceAtMost(durationMs)\n        return (bounded - rewindMs).coerceAtLeast(0L)\n    }\n}\n'

TESTE = 'package app.inkverse.feature.watch.domain\n\nimport io.kotest.matchers.shouldBe\nimport org.junit.jupiter.api.Test\n\nclass WatchPlaybackSessionTest {\n    @Test\n    fun completionUsesNinetyPercentThreshold() {\n        WatchPlaybackPolicy.isCompleted(899, 1_000) shouldBe false\n        WatchPlaybackPolicy.isCompleted(900, 1_000) shouldBe true\n        WatchPlaybackPolicy.isCompleted(1_000, 0) shouldBe false\n    }\n\n    @Test\n    fun resumePositionIsBoundedAndNeverNegative() {\n        WatchPlaybackPolicy.resumePosition(0, 10_000, 2_000) shouldBe 0L\n        WatchPlaybackPolicy.resumePosition(5_000, 10_000, 2_000) shouldBe 3_000L\n        WatchPlaybackPolicy.resumePosition(50_000, 10_000, 2_000) shouldBe 8_000L\n        WatchPlaybackPolicy.resumePosition(1_000, 10_000, 2_000) shouldBe 0L\n    }\n\n    @Test\n    fun snapshotConvertsToBoundedRepositoryProgress() {\n        val snapshot = WatchPlaybackSnapshot(\n            episodeId = WatchEpisodeId(42),\n            positionMs = 12_000,\n            durationMs = 10_000,\n            updatedAtEpochMs = 123,\n        )\n        snapshot.toProgress().positionMs shouldBe 10_000L\n        snapshot.toProgress().episodeId.value shouldBe 42\n    }\n}\n'

CHANGELOG = '\n## INKVERSE architecture v7\n\n- Added engine-neutral Watch playback snapshot and resume/completion policy.\n- Added unit tests for playback policy and progress conversion.\n- Documented the remaining app-layer adapter work; existing MPV persistence is unchanged.\n'

NOVOS = {
    "docs/architecture/WATCH-PLAYER-BOUNDARY-STEP-7.md": DOC,
    "feature/watch/src/main/kotlin/app/inkverse/feature/watch/domain/WatchPlaybackSession.kt": SESSAO,
    "feature/watch/src/test/kotlin/app/inkverse/feature/watch/domain/WatchPlaybackSessionTest.kt": TESTE,
}

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None

def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    for rel, conteudo in NOVOS.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    gradle_rel = "feature/watch/build.gradle.kts"
    gradle = ler(gradle_rel)
    if gradle is None:
        print(f"ABORTA: {gradle_rel} nao encontrado; nada foi escrito.")
        return 1
    ancora_gradle = "dependencies {\n    implementation(projects.core.common)\n}\n"
    if "testImplementation(libs.bundles.test)" not in gradle:
        if gradle.count(ancora_gradle) != 1:
            print("ABORTA: ancora do feature/watch/build.gradle.kts nao e unica; nada foi escrito.")
            return 1

    changelog = ler("CHANGELOG.md")
    if changelog is None:
        print("ABORTA: CHANGELOG.md nao encontrado; nada foi escrito.")
        return 1
    if "## INKVERSE architecture v7" not in changelog:
        if "## INKVERSE etapa 6" not in changelog:
            print("ABORTA: secao da etapa 6 nao esta no CHANGELOG (pacote 109 ainda nao aplicou); nada foi escrito.")
            return 1

    # 2. Escrever.
    for rel, conteudo in NOVOS.items():
        p = ROOT / rel
        if p.exists():
            print(f"ja aplicado: {rel}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")

    if "testImplementation(libs.bundles.test)" in gradle:
        print(f"ja aplicado: {gradle_rel}")
    else:
        novo = gradle.replace(
            ancora_gradle,
            ancora_gradle
            + "\ndependencies {\n"
            + "    testImplementation(libs.bundles.test)\n"
            + "    testRuntimeOnly(libs.junit.platform.launcher)\n"
            + "}\n",
            1,
        )
        (ROOT / gradle_rel).write_text(novo, encoding="utf-8")
        print(f"editado: {gradle_rel}")

    if "## INKVERSE architecture v7" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(
            changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8"
        )
        print("editado: CHANGELOG.md")

    print("Pacote 110 aplicado.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
