#!/usr/bin/env python3
# INKVERSE pacote 152 - arquitetura v49,
# aprendizagem de preferencias (2026-12-30): motor
# puro em :feature:home, sem tela.
# Construido sobre o main com pacotes 11-151; nao
# desfaz nada. Nao altera persistencia, migracoes,
# telas nem navegacao.
# O QUE ENTRA: doc
# HOME-PREFERENCE-LEARNING-STEP-49.md,
# HomePreferenceLearning.kt (HomePreferenceInteraction
# com ID qualificado de catalogo, formato, generos,
# tipo e timestamp; politica pura
# HomePreferenceLearning.learn agrega sinais de
# abertura 1, progresso 1.5, conclusao 2 e dispensa
# -2, com decaimento por recencia em buckets de 30
# dias e instante atual injetado pelo chamador;
# preferencias explicitas substituem os pesos
# inferidos do mesmo genero - peso explicito zero
# apaga o genero aprendido, pois a substituicao
# acontece antes do filterValues > 0, e o doc diz
# que explicito substitui o inferido; exclusoes
# normalizadas e preservadas; DISMISS reduz a
# afinidade sem criar peso positivo nem formato
# preferido sozinho) e o teste unitario. Secao
# "etapa 49" no fim do CHANGELOG e secao v49 no fim
# do README. Exige a etapa 48 aplicada antes.
# Limite: motor em memoria; persistencia dos
# eventos e conexao automatica aos repositorios de
# historico dependem de adaptadores com IDs de
# catalogo resolvidos.
# CONFERENCIAS: HomeCatalogFormat (ALL/MANGA/
# MANHWA/MANHUA/COMIC/ANIME) e
# HomeRecommendationProfile dos pacotes 150-151
# (perfil rejeita ALL em preferredFormats - aqui a
# interacao rejeita ALL na construcao, entao formato
# preferido nunca e ALL; pesos do perfil >= 0 e
# finitos - o filterValues > 0 garante); teste ja
# em JUnit Jupiter; KDocs sem comentario aninhado;
# testes simulados mentalmente (recencia: aberto
# agora 1 + aberto ha 2 buckets 1/3 = 1.333;
# explicito fantasy 5 vence conclusao 2, genero
# vazio e NaN fora, exclusao normalizada; dismiss
# sozinho nao cria genero positivo nem formato).
# AJUSTES vs zip: (1) teste de recencia do zip
# punha a interacao antiga a 60 buckets de distancia
# (peso 1/61, total 1.016) mas esperava 1.333 -
# corrigido pra 2 buckets (60 dias), que e o
# 1 + 1/3 esperado, mesmos casos e valores;
# (2) assertEquals com delta recebia Float? do mapa,
# que nao compila no overload float - virou
# getValue; (3) linhas >120 do arquivo principal
# (121) e do teste quebradas sem quebrar a sintaxe
# (licao do pacote 113); (4) secao do README com
# linha em branco antes do titulo (zip colava no
# paragrafo da licenca) e titulo do CHANGELOG no
# padrao "etapa 49" do main. Doc verbatim.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-PREFERENCE-LEARNING-STEP-49.md': '# INKVERSE v49 — aprendizagem de preferências\n\n- Adicionado `HomePreferenceInteraction`, um evento de interação com ID qualificado de catálogo, formato, gêneros, tipo e timestamp.\n- Adicionada política pura `HomePreferenceLearning` para agregar sinais de abertura, progresso, conclusão e dispensa.\n- A influência diminui em buckets de 30 dias; o instante atual é injetado pelo chamador para manter o cálculo determinístico e testável.\n- Preferências explícitas substituem os pesos inferidos para o mesmo gênero; exclusões são normalizadas e preservadas.\n- Eventos `DISMISS` reduzem a afinidade, sem criar pesos positivos por si sós.\n- Adicionados testes unitários para recência, precedência de preferências explícitas e dispensa.\n- Limite: esta etapa fornece o motor de aprendizagem em memória; persistência dos eventos e conexão automática aos repositórios de histórico ainda dependem de adaptadores com IDs de catálogo resolvidos.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomePreferenceLearning.kt': 'package app.inkverse.feature.home.discovery\n\nimport java.util.Locale\n\n/** User activity resolved to a source-qualified catalogue item by the integration layer. */\npublic data class HomePreferenceInteraction(\n    val itemId: String,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String>,\n    val type: HomePreferenceInteractionType,\n    val occurredAtEpochMs: Long,\n) {\n    init {\n        require(itemId.isNotBlank()) { "itemId must not be blank" }\n        require(format != HomeCatalogFormat.ALL) { "ALL is not an interaction format" }\n        require(occurredAtEpochMs >= 0L) { "Interaction timestamp cannot be negative" }\n    }\n}\n\n/** Interaction strengths are intentionally explicit and explainable. */\npublic enum class HomePreferenceInteractionType(val weight: Float) {\n    OPEN(1f),\n    READ_OR_WATCH_PROGRESS(1.5f),\n    COMPLETE(2f),\n    DISMISS(-2f),\n}\n\n/**\n * Builds a recommendation profile from resolved interactions. Recency is represented by\n * deterministic 30-day buckets; the caller supplies `nowEpochMs` so tests and refreshes\n * do not depend on wall-clock access inside the domain policy.\n */\npublic object HomePreferenceLearning {\n    public fun learn(\n        interactions: Iterable<HomePreferenceInteraction>,\n        nowEpochMs: Long,\n        explicitGenreWeights: Map<String, Float> = emptyMap(),\n        excludedItemIds: Set<String> = emptySet(),\n    ): HomeRecommendationProfile {\n        require(nowEpochMs >= 0L) { "Current timestamp cannot be negative" }\n\n        val genreScores = mutableMapOf<String, Float>()\n        val formatScores = mutableMapOf<HomeCatalogFormat, Float>()\n        interactions.forEach { interaction ->\n            val age = (nowEpochMs - interaction.occurredAtEpochMs).coerceAtLeast(0L)\n            val buckets = age / RECENCY_BUCKET_MS\n            val recencyMultiplier = 1f / (1f + buckets.toFloat())\n            val signal = interaction.type.weight * recencyMultiplier\n            val genres = interaction.genreIds.map(::normalize).filter(String::isNotEmpty).toSet()\n            genres.forEach { genre -> genreScores[genre] = (genreScores[genre] ?: 0f) + signal }\n            if (signal > 0f) {\n                formatScores[interaction.format] = (formatScores[interaction.format] ?: 0f) + signal\n            }\n        }\n\n        explicitGenreWeights.forEach { (genre, weight) ->\n            val normalized = normalize(genre)\n            if (normalized.isNotEmpty() && weight.isFinite() && weight >= 0f) {\n                genreScores[normalized] = weight\n            }\n        }\n\n        return HomeRecommendationProfile(\n            genreWeights = genreScores.filterValues { it > 0f },\n            preferredFormats = formatScores.entries\n                .sortedWith(\n                    compareByDescending<Map.Entry<HomeCatalogFormat, Float>> { it.value }\n                        .thenBy { it.key.name },\n                )\n                .take(MAX_PREFERRED_FORMATS)\n                .mapTo(linkedSetOf()) { it.key },\n            excludedItemIds = excludedItemIds.map(::normalize).filter(String::isNotEmpty).toSet(),\n        )\n    }\n\n    private fun normalize(value: String): String = value.trim().lowercase(Locale.ROOT)\n\n    public const val RECENCY_BUCKET_MS: Long = 30L * 24L * 60L * 60L * 1000L\n    public const val MAX_PREFERRED_FORMATS: Int = 3\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomePreferenceLearningTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertFalse\nimport org.junit.jupiter.api.Test\n\nclass HomePreferenceLearningTest {\n    @Test\n    fun `recent interactions carry more weight than older interactions`() {\n        val now = 90L * HomePreferenceLearning.RECENCY_BUCKET_MS\n        val profile = HomePreferenceLearning.learn(\n            interactions = listOf(\n                HomePreferenceInteraction(\n                    "s:old",\n                    HomeCatalogFormat.MANGA,\n                    setOf("Action"),\n                    HomePreferenceInteractionType.OPEN,\n                    now - 2L * HomePreferenceLearning.RECENCY_BUCKET_MS,\n                ),\n                HomePreferenceInteraction(\n                    "s:new",\n                    HomeCatalogFormat.MANGA,\n                    setOf("Action"),\n                    HomePreferenceInteractionType.OPEN,\n                    now,\n                ),\n            ),\n            nowEpochMs = now,\n        )\n\n        assertEquals(1.3333334f, profile.genreWeights.getValue("action"), 0.0001f)\n    }\n\n    @Test\n    fun `explicit preferences override learned values and exclusions are normalized`() {\n        val profile = HomePreferenceLearning.learn(\n            interactions = listOf(\n                HomePreferenceInteraction(\n                    "src:1",\n                    HomeCatalogFormat.ANIME,\n                    setOf("Fantasy"),\n                    HomePreferenceInteractionType.COMPLETE,\n                    100L,\n                ),\n            ),\n            nowEpochMs = 100L,\n            explicitGenreWeights = mapOf(" FANTASY " to 5f, "" to 9f, "invalid" to Float.NaN),\n            excludedItemIds = setOf(" SRC:2 "),\n        )\n\n        assertEquals(5f, profile.genreWeights["fantasy"])\n        assertEquals(setOf("src:2"), profile.excludedItemIds)\n    }\n\n    @Test\n    fun `dismissed-only signals do not create positive preferences`() {\n        val profile = HomePreferenceLearning.learn(\n            interactions = listOf(\n                HomePreferenceInteraction(\n                    "src:1",\n                    HomeCatalogFormat.MANHWA,\n                    setOf("Romance"),\n                    HomePreferenceInteractionType.DISMISS,\n                    100L,\n                ),\n            ),\n            nowEpochMs = 100L,\n        )\n\n        assertFalse("romance" in profile.genreWeights)\n        assertEquals(emptySet<HomeCatalogFormat>(), profile.preferredFormats)\n    }\n}\n'}

CHANGELOG_SECTION = '\n## INKVERSE etapa 49 — aprendizagem de preferências\n\n- Adicionado `HomePreferenceInteraction`, um evento de interação com ID qualificado de catálogo, formato, gêneros, tipo e timestamp.\n- Adicionada política pura `HomePreferenceLearning` para agregar sinais de abertura, progresso, conclusão e dispensa.\n- A influência diminui em buckets de 30 dias; o instante atual é injetado pelo chamador para manter o cálculo determinístico e testável.\n- Preferências explícitas substituem os pesos inferidos para o mesmo gênero; exclusões são normalizadas e preservadas.\n- Eventos `DISMISS` reduzem a afinidade, sem criar pesos positivos por si sós.\n- Adicionados testes unitários para recência, precedência de preferências explícitas e dispensa.\n- Limite: esta etapa fornece o motor de aprendizagem em memória; persistência dos eventos e conexão automática aos repositórios de histórico ainda dependem de adaptadores com IDs de catálogo resolvidos.\n'
README_SECTION = '\n## INKVERSE v49 — aprendizagem de preferências\n\nMotor determinístico de preferências com sinais de interação, decaimento por recência e precedência de escolhas explícitas. Consulte `docs/architecture/HOME-PREFERENCE-LEARNING-STEP-49.md` para escopo e limitações.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def secao_estado(texto, secao, marcador):
    # "aplicado" se a secao exata ja esta la; "diferente" se o
    # marcador existe sem a secao exata; "ausente" se nao ha nada.
    if secao.strip() in texto:
        return "aplicado"
    if marcador in texto:
        return "diferente"
    return "ausente"


def main():
    changelog = ler("CHANGELOG.md")
    readme = ler("README.md")
    if changelog is None or "etapa 48" not in changelog:
        print("ABORTA: etapa 48 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-RECOMMENDATION-PROFILE-STEP-48.md") is None:
        print("ABORTA: doc da etapa 48 ausente; nada foi escrito.")
        return 1
    if readme is None:
        print("ABORTA: README.md ausente; nada foi escrito.")
        return 1
    # Confere tudo antes de escrever qualquer coisa.
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    estado_changelog = secao_estado(changelog, CHANGELOG_SECTION, "etapa 49")
    if estado_changelog == "diferente":
        print("ABORTA: CHANGELOG.md ja tem etapa 49 diferente; nada foi escrito.")
        return 1
    estado_readme = secao_estado(readme, README_SECTION, "INKVERSE v49")
    if estado_readme == "diferente":
        print("ABORTA: README.md ja tem secao v49 diferente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if estado_changelog == "aplicado":
        print("ja aplicado: CHANGELOG.md")
    else:
        texto = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(texto + CHANGELOG_SECTION, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    if estado_readme == "aplicado":
        print("ja aplicado: README.md")
    else:
        texto = readme if readme.endswith("\n") else readme + "\n"
        (ROOT / "README.md").write_text(texto + README_SECTION, encoding="utf-8")
        print("atualizado: README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
