#!/usr/bin/env python3
# INKVERSE pacote 147 - arquitetura v44, integracao
# do progresso unificado (2026-12-30): o feed de
# retomada passa a ler o historico real de leitura
# e a fila real de continuar assistindo, sem tela.
# Construido sobre o main com pacotes 11-146; nao
# desfaz nada. Sem tela, persistencia nova,
# migracao ou navegacao.
# O QUE ENTRA: doc
# UNIFIED-PROGRESS-INTEGRATION-STEP-44.md; contrato
# UnifiedProgressRepository em :domain; adaptador
# UnifiedProgressRepositoryImpl em :data com
# binding Metro em AppScope (padrao do
# HistoryRepositoryImpl), combinando
# HistoryRepository.getHistory("") com
# WatchRepository.getContinueWatching(limit) via
# UnifiedProgressFeed.merge; WatchEpisode ganha
# updatedAtEpochMs com default 0 (construtores
# existentes intactos) e o WatchRepositoryImpl
# propaga o watched_at de getAnimeContinueWatching.
# Secao "etapa 44" no fim do CHANGELOG. Exige a
# etapa 43 aplicada antes.
# CONFERENCIAS no main: getHistory(query) devolve
# Flow<List<HistoryWithRelations>>; campos mangaId,
# chapterId, title, chapterNumber Double,
# lastPageRead Int base 0, readAt kotlin.time
# Instant? (toEpochMilliseconds) e coverData.url
# String?; getContinueWatching(limit) devolve pares
# WatchAnime/WatchEpisode; watched_at e INTEGER
# NOT NULL na anime.sq (Long nao-nulo no mapper);
# imports em ordem spotless; linhas <=120 nos
# arquivos Kotlin.
# POSICAO DO MANGA: lastPageRead + 1 (pagina
# visivel base 1, igual ao historico dos pacotes
# 124-126). Como o merge descarta posicao zero,
# capitulo aberto na primeira pagina entra no feed
# com posicao 1 - e o pretendido no zip: ele foi
# acessado e e retomavel. Total do manga e 0
# (desconhecido, sem percentual inventado).
# AJUSTES vs zip: (1) watchedAt ?: 0L sobre Long
# nao-nulo virou watchedAt.coerceAtLeast(0L) -
# timestamp negativo de backup importado
# derrubaria o require da UnifiedProgressEntry;
# posicao, total e timestamp do anime tambem
# limitados a >= 0 pelo mesmo motivo. (2) Titulo
# em branco (manga ou anime) e filtrado antes de
# montar a entrada, senao o require de titulo
# derrubaria o feed inteiro. (3) Numero de
# capitulo/episodio sem o ".0" ("Capitulo 12", nao
# "Capitulo 12.0"). Doc e contrato verbatim.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente ou ancora nao unica aborta
# sem escrever (confere tudo antes de escrever).
# Nao compilado localmente; Montar verde e a
# validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/UNIFIED-PROGRESS-INTEGRATION-STEP-44.md': '# INKVERSE v44 — Integração do progresso unificado\n\n## Escopo\n\nA v43 introduziu o modelo e a política de agregação. Nesta etapa, a integração passa a ler os repositórios já existentes:\n\n- `HistoryRepository` fornece o histórico de capítulos lidos.\n- `WatchRepository` fornece os episódios em andamento.\n- `UnifiedProgressRepository` adapta ambos para `UnifiedProgressEntry` e aplica `UnifiedProgressFeed`.\n\n## Decisões\n\n- O domínio expõe apenas o contrato `UnifiedProgressRepository`.\n- A implementação concreta fica em `:data`, com binding Metro em `AppScope`.\n- Os IDs são convertidos para strings e permanecem separados pelo `ProgressMediaType`.\n- O timestamp de reprodução é propagado a partir de `anime_history.watched_at`.\n- O timestamp de leitura vem de `HistoryWithRelations.readAt`.\n- Mangá não tem total de páginas disponível nesse histórico; portanto `total = 0` representa total desconhecido, sem inventar um percentual.\n\n## Limite conhecido\n\nEsta etapa disponibiliza o feed integrado no domínio/dados. A tela unificada de continuar lendo/assistindo e a navegação para o leitor/player ainda precisam ser conectadas na UI.\n\n## Validação\n\nO ZIP deve ser validado no CI com compilação dos módulos `:domain` e `:data`, além dos testes do módulo `:domain`.\n', 'domain/src/main/java/app/inkverse/domain/progress/UnifiedProgressRepository.kt': 'package app.inkverse.domain.progress\n\n/** Reads the existing manga and anime progress sources into one resumable feed. */\npublic interface UnifiedProgressRepository {\n    public suspend fun getContinueFeed(limit: Int = UnifiedProgressFeed.DEFAULT_LIMIT): List<UnifiedProgressEntry>\n}\n', 'data/src/main/java/tachiyomi/data/progress/UnifiedProgressRepositoryImpl.kt': 'package tachiyomi.data.progress\n\nimport app.inkverse.domain.progress.ProgressMediaType\nimport app.inkverse.domain.progress.UnifiedProgressEntry\nimport app.inkverse.domain.progress.UnifiedProgressFeed\nimport app.inkverse.domain.progress.UnifiedProgressRepository\nimport app.inkverse.domain.watch.WatchRepository\nimport dev.zacsweers.metro.AppScope\nimport dev.zacsweers.metro.ContributesBinding\nimport dev.zacsweers.metro.Inject\nimport dev.zacsweers.metro.SingleIn\nimport kotlinx.coroutines.flow.first\nimport tachiyomi.domain.history.repository.HistoryRepository\n\n/** Adapts the established manga history and anime playback repositories to the unified feed. */\n@Inject\n@SingleIn(AppScope::class)\n@ContributesBinding(AppScope::class)\nclass UnifiedProgressRepositoryImpl(\n    private val historyRepository: HistoryRepository,\n    private val watchRepository: WatchRepository,\n) : UnifiedProgressRepository {\n\n    override suspend fun getContinueFeed(limit: Int): List<UnifiedProgressEntry> {\n        if (limit <= 0) return emptyList()\n\n        val mangaEntries = historyRepository.getHistory("").first()\n            .filter { it.title.isNotBlank() }\n            .map { history ->\n                UnifiedProgressEntry(\n                    mediaType = ProgressMediaType.MANGA,\n                    mediaId = history.mangaId.toString(),\n                    itemId = history.chapterId.toString(),\n                    title = history.title,\n                    itemTitle = if (history.chapterNumber > 0.0) {\n                        "Capítulo ${history.chapterNumber.toString().removeSuffix(".0")}"\n                    } else {\n                        "Capítulo"\n                    },\n                    thumbnailUrl = history.coverData.url,\n                    position = (history.lastPageRead.coerceAtLeast(0) + 1).toLong(),\n                    total = 0L,\n                    updatedAtEpochMs = history.readAt?.toEpochMilliseconds()?.coerceAtLeast(0L) ?: 0L,\n                )\n            }\n\n        val animeEntries = watchRepository.getContinueWatching(limit)\n            .filter { (anime, _) -> anime.title.isNotBlank() }\n            .map { (anime, episode) ->\n                UnifiedProgressEntry(\n                    mediaType = ProgressMediaType.ANIME,\n                    mediaId = anime.id.value.toString(),\n                    itemId = episode.id.value.toString(),\n                    title = anime.title,\n                    itemTitle = episode.title.ifBlank {\n                        "Episódio ${episode.number.toString().removeSuffix(".0")}"\n                    },\n                    thumbnailUrl = anime.thumbnailUrl,\n                    position = episode.positionMs.coerceAtLeast(0L),\n                    total = episode.durationMs.coerceAtLeast(0L),\n                    updatedAtEpochMs = episode.updatedAtEpochMs.coerceAtLeast(0L),\n                )\n            }\n\n        return UnifiedProgressFeed.merge(mangaEntries, animeEntries, limit)\n    }\n}\n'}
EDITS = [('domain/src/main/java/app/inkverse/domain/watch/WatchDomain.kt', '    val positionMs: Long,\n    val durationMs: Long,\n) {\n    public val isInProgress', '    val positionMs: Long,\n    val durationMs: Long,\n    val updatedAtEpochMs: Long = 0L,\n) {\n    public val isInProgress'), ('data/src/main/java/tachiyomi/data/watch/WatchRepositoryImpl.kt', '                isWatched = false,\n                positionMs = position,\n                durationMs = duration,\n            )', '                isWatched = false,\n                positionMs = position,\n                durationMs = duration,\n                updatedAtEpochMs = watchedAt.coerceAtLeast(0L),\n            )')]
CHANGELOG = '\n## INKVERSE etapa 44 — integracao do progresso unificado\n\n- Feed unificado de retomada ligado aos dados reais, ainda sem tela: contrato `UnifiedProgressRepository` em `:domain` e adaptador `UnifiedProgressRepositoryImpl` em `:data` com binding Metro em `AppScope`, combinando o historico de leitura (`HistoryRepository`) com a fila de continuar assistindo (`WatchRepository`) pela politica `UnifiedProgressFeed.merge` da etapa 43. IDs tipados pelo `ProgressMediaType`, titulos, miniaturas, posicao e timestamps mapeados para `UnifiedProgressEntry`; manga entra com a pagina visivel (`lastPageRead + 1`, capitulo na primeira pagina entra com posicao 1) e total desconhecido (`0`, sem percentual inventado), e o timestamp de reproducao vem de `anime_history.watched_at`, propagado pelo novo campo `updatedAtEpochMs` de `WatchEpisode` (default `0`, construtores existentes intactos). A tela unica de continuar lendo/assistindo e a navegacao pro leitor/player ficam pra etapa de UI.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 43" not in changelog:
        print("ABORTA: etapa 43 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/UNIFIED-PROGRESS-STEP-43.md") is None:
        print("ABORTA: doc da etapa 43 ausente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    pendentes = []
    for rel, antigo, novo in EDITS:
        atual = ler(rel)
        if atual is None:
            print(f"ABORTA: {rel} ausente; nada foi escrito.")
            return 1
        if novo in atual:
            print(f"ja aplicado: {rel}")
        elif atual.count(antigo) == 1:
            pendentes.append((rel, atual.replace(antigo, novo)))
        else:
            print(f"ABORTA: ancora nao unica em {rel}; nada foi escrito.")
            return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in pendentes:
        (ROOT / rel).write_text(conteudo, encoding="utf-8")
        print(f"atualizado: {rel}")
    if "etapa 44" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(
            changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8"
        )
        print("atualizado: CHANGELOG.md")
    print("OK pacote 147")
    return 0


if __name__ == "__main__":
    sys.exit(main())
