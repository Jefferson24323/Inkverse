#!/usr/bin/env python3
# INKVERSE pacote 153 - arquitetura v50,
# persistencia das interacoes de recomendacao
# (2026-12-30): adaptador local em :feature:home,
# sem tela.
# Construido sobre o main com pacotes 11-152; nao
# desfaz nada. Nao altera tabelas, migracoes, telas
# nem navegacao.
# O QUE ENTRA: doc
# HOME-PREFERENCE-PERSISTENCE-STEP-50.md,
# HomePreferenceInteractionStore.kt (interface
# listar/acrescentar/remover por item/limpar e
# PersistentHomePreferenceInteractionStore sobre uma
# chave do PreferenceStore ja usado pelo app; IDs e
# generos codificados em hexadecimal pra
# separadores nao corromperem o formato; janela
# limitada, 500 eventos mais recentes por padrao,
# configuravel no construtor; eventos ordenados
# pelo timestamp ao gravar; duplicata exata de
# item/tipo/instante substituida em vez de
# duplicada; linhas invalidas ou incompativeis
# ignoradas na leitura, sem invalidar o historico;
# remove apaga todas as interacoes do ID) e o
# teste unitario. Secao "etapa 50" no fim do
# CHANGELOG. Exige a etapa 49 aplicada antes.
# Limite: adaptador de persistencia local; nao
# inventa IDs de catalogo nem intercepta
# automaticamente eventos do leitor/player - ligar
# os eventos reais a este armazenamento, com o
# mapeamento de IDs explicito, e a proxima etapa.
# CONFERENCIAS: :feature:home ja depende de
# projects.core.common (build.gradle.kts conferido
# no main); PreferenceStore/InMemoryPreferenceStore
# existem em tachiyomi.core.common.preference, com
# getString(chave, padrao) devolvendo Preference
# com get()/set() conferidos; o store guarda a
# Preference obtida uma vez, entao gravar/ler na
# mesma instancia funciona inclusive com o
# InMemoryPreferenceStore do teste;
# HomePreferenceInteraction/HomeCatalogFormat/
# HomePreferenceInteractionType do pacote 152 (a
# construcao rejeita formato ALL e timestamp
# negativo, entao linha gravada com isso cai no
# runCatching da leitura e e ignorada); nome do
# arquivo de teste igual ao da classe; KDocs sem
# comentario aninhado; testes simulados
# mentalmente (hex protege "source|item:1" e
# genero "Sci-Fi|Space" com separadores; remove
# apaga so o item e clear esvazia; janela de 2
# mantem os dois mais recentes - padrao 500).
# AJUSTES vs zip: (1) teste usava kotlin.test, que
# nao existe no catalogo do projeto - adaptado pra
# JUnit Jupiter, mesmos casos e valores, e
# assertEquals de lista vazia tipado
# (emptyList<HomePreferenceInteraction>()); (2)
# linha de 124 colunas no decode quebrada sem
# quebrar a sintaxe (licao do pacote 113); (3)
# titulo do CHANGELOG no padrao "etapa 50" do main
# e linha em branco depois do titulo. Doc
# verbatim.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-PREFERENCE-PERSISTENCE-STEP-50.md': '# INKVERSE v50 — persistência das interações de recomendação\n\n## Entrega\n\n- `HomePreferenceInteractionStore` define operações para listar, acrescentar, remover por item e limpar eventos.\n- `PersistentHomePreferenceInteractionStore` persiste os eventos em uma chave do `PreferenceStore` já utilizado pelo aplicativo.\n- IDs e gêneros são codificados em hexadecimal para que caracteres separadores não corrompam o formato.\n- O armazenamento mantém uma janela limitada de eventos, com padrão de 500 entradas.\n\n## Regras\n\n- Eventos são ordenados pelo timestamp ao gravar.\n- Um evento com mesmo item, tipo e timestamp é substituído em vez de duplicado.\n- Linhas inválidas ou incompatíveis são ignoradas durante a leitura, evitando que um registro corrompido invalide todo o histórico.\n- `remove` apaga todas as interações associadas ao ID de catálogo informado.\n\n## Limites\n\nA implementação é um adaptador de persistência local. Ela não inventa IDs de catálogo nem intercepta automaticamente eventos do leitor/player. A próxima etapa deve ligar os eventos reais a este armazenamento, mantendo o mapeamento de IDs explícito.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomePreferenceInteractionStore.kt': 'package app.inkverse.feature.home.discovery\n\nimport java.nio.charset.StandardCharsets\nimport tachiyomi.core.common.preference.PreferenceStore\n\n/** Persistent, bounded storage for resolved recommendation interactions. */\npublic interface HomePreferenceInteractionStore {\n    public fun getAll(): List<HomePreferenceInteraction>\n    public fun append(interaction: HomePreferenceInteraction)\n    public fun remove(itemId: String)\n    public fun clear()\n}\n\n/**\n * PreferenceStore-backed implementation. IDs and genre names are hexadecimal encoded so\n * delimiters in source-qualified IDs cannot corrupt the compact on-device format.\n * The newest [maxEntries] are retained to keep preference storage bounded.\n */\npublic class PersistentHomePreferenceInteractionStore(\n    preferenceStore: PreferenceStore,\n    private val maxEntries: Int = DEFAULT_MAX_ENTRIES,\n) : HomePreferenceInteractionStore {\n    private val storage = preferenceStore.getString(STORAGE_KEY, "")\n\n    init {\n        require(maxEntries > 0) { "maxEntries must be positive" }\n    }\n\n    override fun getAll(): List<HomePreferenceInteraction> = storage.get()\n        .lineSequence()\n        .filter(String::isNotBlank)\n        .mapNotNull(::decode)\n        .toList()\n\n    override fun append(interaction: HomePreferenceInteraction) {\n        val updated = (getAll().filterNot {\n            it.itemId == interaction.itemId && it.type == interaction.type &&\n                it.occurredAtEpochMs == interaction.occurredAtEpochMs\n        } + interaction)\n            .sortedBy(HomePreferenceInteraction::occurredAtEpochMs)\n            .takeLast(maxEntries)\n        storage.set(updated.joinToString("\\n", transform = ::encode))\n    }\n\n    override fun remove(itemId: String) {\n        storage.set(getAll().filterNot { it.itemId == itemId }.joinToString("\\n", transform = ::encode))\n    }\n\n    override fun clear() {\n        storage.set("")\n    }\n\n    private fun encode(value: HomePreferenceInteraction): String = listOf(\n        value.itemId.encode(),\n        value.format.name,\n        value.genreIds.sorted().joinToString(",") { it.encode() },\n        value.type.name,\n        value.occurredAtEpochMs.toString(),\n    ).joinToString("|")\n\n    private fun decode(line: String): HomePreferenceInteraction? = runCatching {\n        val fields = line.split(\'|\')\n        require(fields.size == 5)\n        HomePreferenceInteraction(\n            itemId = fields[0].decode(),\n            format = HomeCatalogFormat.valueOf(fields[1]),\n            genreIds = fields[2].takeIf(String::isNotEmpty)\n                ?.split(\',\')\n                ?.mapTo(linkedSetOf()) { it.decode() }\n                ?: emptySet(),\n            type = HomePreferenceInteractionType.valueOf(fields[3]),\n            occurredAtEpochMs = fields[4].toLong(),\n        )\n    }.getOrNull()\n\n    private fun String.encode(): String = toByteArray(StandardCharsets.UTF_8)\n        .joinToString("") { byte -> "%02x".format(byte.toInt() and 0xff) }\n\n    private fun String.decode(): String = String(\n        chunked(2).map { it.toInt(16).toByte() }.toByteArray(),\n        StandardCharsets.UTF_8,\n    )\n\n    public companion object {\n        public const val STORAGE_KEY: String = "inkverse_home_preference_interactions_v1"\n        public const val DEFAULT_MAX_ENTRIES: Int = 500\n    }\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/PersistentHomePreferenceInteractionStoreTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Test\nimport tachiyomi.core.common.preference.InMemoryPreferenceStore\n\nclass PersistentHomePreferenceInteractionStoreTest {\n    private fun interaction(id: String, timestamp: Long) = HomePreferenceInteraction(\n        itemId = id,\n        format = HomeCatalogFormat.MANGA,\n        genreIds = setOf("Action", "Sci-Fi|Space"),\n        type = HomePreferenceInteractionType.READ_OR_WATCH_PROGRESS,\n        occurredAtEpochMs = timestamp,\n    )\n\n    @Test\n    fun persistsAndRestoresInteractions() {\n        val store = PersistentHomePreferenceInteractionStore(InMemoryPreferenceStore())\n        store.append(interaction("source|item:1", 10))\n\n        val restored = store.getAll()\n\n        assertEquals(listOf(interaction("source|item:1", 10)), restored)\n    }\n\n    @Test\n    fun removesAllEventsForItemAndCanClearStore() {\n        val preferences = InMemoryPreferenceStore()\n        val store = PersistentHomePreferenceInteractionStore(preferences)\n        store.append(interaction("one", 1))\n        store.append(interaction("two", 2))\n        store.remove("one")\n        assertEquals(listOf(interaction("two", 2)), store.getAll())\n\n        store.clear()\n        assertEquals(emptyList<HomePreferenceInteraction>(), store.getAll())\n    }\n\n    @Test\n    fun retainsOnlyNewestEntries() {\n        val store = PersistentHomePreferenceInteractionStore(InMemoryPreferenceStore(), maxEntries = 2)\n        store.append(interaction("one", 1))\n        store.append(interaction("two", 2))\n        store.append(interaction("three", 3))\n\n        assertEquals(listOf(interaction("two", 2), interaction("three", 3)), store.getAll())\n    }\n}\n'}

CHANGELOG_SECTION = '\n## INKVERSE etapa 50 — persistência das interações de recomendação\n\n- Adicionada a interface `HomePreferenceInteractionStore` para registrar, listar, remover e limpar interações de recomendação.\n- Adicionado `PersistentHomePreferenceInteractionStore`, usando `PreferenceStore` do aplicativo para persistência local.\n- Formato compacto com campos codificados em hexadecimal para proteger IDs e gêneros que contenham delimitadores.\n- Retenção limitada aos 500 eventos mais recentes por padrão, configurável pelo construtor.\n- Duplicatas exatas de item/tipo/instante são substituídas ao registrar novamente.\n- Adicionados testes para gravação/leitura, remoção, limpeza e limite de retenção.\n- Limite: o adaptador fornece persistência local, mas a captura automática dos eventos pelos fluxos de leitura e reprodução ainda precisa ser conectada.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 49" not in changelog:
        print("ABORTA: etapa 49 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-PREFERENCE-LEARNING-STEP-49.md") is None:
        print("ABORTA: doc da etapa 49 ausente; nada foi escrito.")
        return 1
    # Confere tudo antes de escrever qualquer coisa.
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    if CHANGELOG_SECTION.strip() in changelog:
        estado_changelog = "aplicado"
    elif "etapa 50" in changelog:
        print("ABORTA: CHANGELOG.md ja tem etapa 50 diferente; nada foi escrito.")
        return 1
    else:
        estado_changelog = "ausente"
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
