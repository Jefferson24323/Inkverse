#!/usr/bin/env python3
# INKVERSE pacote 118 - arquitetura v15: classificacao de conteudo.
# Classificador conservador por marcadores explicitos em titulo/generos
# (manhwa/webtoon, manhua, graphic novel/comic book), manual tem
# prioridade, ambiguo continua MANGA; mapper usa titulo+generos e
# aceita manualContentType. Sem persistencia/tela de edicao ainda.
# Construido sobre o main com pacotes 11-117; nao desfaz nada.
# Conferido no main: manga.genre e List<String>? (orEmpty ok).
# Ajustes vs zip: imports do mapper reordenados pro spotless
# (ReadContentClassifier antes de ReadLibraryEntry); teste adaptado
# de kotlin.test (nao existe no catalogo) pra JUnit Jupiter, mesmos
# casos; performance do classificador - regex compiladas uma vez e
# marcadores ja normalizados, sem renormalizar a cada item dos
# ~11 mil da biblioteca; secao do CHANGELOG no fim, padrao das
# etapas. Linhas <=120 sem quebrar sintaxe (licao do 113).
# Exige etapa 14 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = "docs/architecture/CONTENT-CLASSIFICATION-STEP-15.md"
CLASSIFIER_REL = (
    "feature/read/src/main/kotlin/app/inkverse/feature/read/domain/"
    "ReadContentClassifier.kt"
)
TEST_REL = (
    "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/"
    "ReadContentClassifierTest.kt"
)
MAPPER_REL = "app/src/main/java/eu/kanade/tachiyomi/ui/library/inkverse/ReadLibraryEntryMapper.kt"


DOC = '# INKVERSE — classificação de conteúdo (etapa 15)\n\n## Implementado\n\n- Criada política de classificação conservadora e independente da UI.\n- Marcadores explícitos de `manhwa`/`webtoon`, `manhua` e `graphic novel`/`comic book` são reconhecidos em título e gêneros.\n- A classificação manual passada ao adaptador tem prioridade sobre qualquer sugestão automática.\n- O adaptador `LibraryManga.toInkverseReadLibraryEntry` agora usa título e gêneros existentes, em vez de fixar sempre `MANGA`.\n- Adicionados testes para prioridade manual, marcadores explícitos e fallback ambíguo.\n\n## Limites e próximo trabalho\n\n- O projeto ainda não possui armazenamento de classificação manual por obra. O parâmetro `manualContentType` permite a integração, mas a seleção ainda não é persistida nem apresentada numa tela de edição.\n- Não se infere a origem pelo idioma da fonte ou país: isso produziria falsos positivos.\n- Metadados sem marcadores inequívocos continuam em `MANGA` como fallback compatível. Revisão manual será necessária para obras ambíguas.\n'
CLASSIFIER = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\nimport java.text.Normalizer\nimport java.util.Locale\n\n/**\n * Conservative content-type classifier. Explicit user selection always wins;\n * automatic classification only uses unambiguous metadata markers.\n */\npublic object ReadContentClassifier {\n\n    // Compiladas uma vez: classificar a biblioteca inteira (~11 mil itens)\n    // nao pode recompilar regex nem renormalizar marcadores a cada item.\n    private val DIACRITICS: Regex = Regex("\\\\p{Mn}+")\n    private val NON_ALNUM: Regex = Regex("[^a-z0-9]+")\n\n    public fun classify(\n        title: String,\n        genres: List<String> = emptyList(),\n        manualOverride: ReadContentType? = null,\n    ): ReadContentType {\n        manualOverride?.let { return it }\n\n        val metadata = normalize((listOf(title) + genres).joinToString(" "))\n        return when {\n            metadata.hasAny("manhwa", "webtoon", "web comic coreano", "korean webcomic") ->\n                ReadContentType.MANHWA\n            metadata.hasAny("manhua", "webcomic chines", "chinese webcomic") ->\n                ReadContentType.MANHUA\n            metadata.hasAny("graphic novel", "comic book", "western comics", "banda desenhada") ->\n                ReadContentType.COMIC\n            else -> ReadContentType.MANGA\n        }\n    }\n\n    private fun normalize(value: String): String = Normalizer\n        .normalize(value.lowercase(Locale.ROOT), Normalizer.Form.NFD)\n        .replace(DIACRITICS, "")\n        .replace(NON_ALNUM, " ")\n        .trim()\n\n    // Marcadores ja estao na forma normalizada (minusculas, sem acento).\n    private fun String.hasAny(vararg markers: String): Boolean =\n        markers.any { marker -> " $this ".contains(" $marker ") }\n}\n'
TEST = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Test\n\nclass ReadContentClassifierTest {\n    @Test\n    fun `explicit manual type takes priority over metadata`() {\n        assertEquals(\n            ReadContentType.COMIC,\n            ReadContentClassifier.classify("Solo Leveling", listOf("Manhwa"), ReadContentType.COMIC),\n        )\n    }\n\n    @Test\n    fun `recognizes explicit manhwa and manhua markers`() {\n        assertEquals(ReadContentType.MANHWA, ReadContentClassifier.classify("Example", listOf("Webtoon")))\n        assertEquals(ReadContentType.MANHUA, ReadContentClassifier.classify("Example Manhua"))\n    }\n\n    @Test\n    fun `recognizes explicit graphic novel markers`() {\n        assertEquals(ReadContentType.COMIC, ReadContentClassifier.classify("Example", listOf("Graphic Novel")))\n    }\n\n    @Test\n    fun `ambiguous metadata falls back to manga`() {\n        assertEquals(ReadContentType.MANGA, ReadContentClassifier.classify("One Piece", listOf("Action", "Adventure")))\n    }\n}\n'
CHANGELOG = '\n## INKVERSE etapa 15 — classificação de conteúdo\n\n- Adicionada política conservadora de classificação por marcadores explícitos nos metadados.\n- O adaptador da biblioteca passou a usar título e gêneros para sugerir o formato, aceitando também uma substituição manual explícita.\n- Adicionados testes unitários para marcadores, prioridade manual e fallback.\n- A persistência e a tela de edição da classificação manual continuam pendentes.\n'
EDITS = [('import app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadLibraryEntry\n', 'import app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadContentClassifier\nimport app.inkverse.feature.read.domain.ReadLibraryEntry\n'), ('fun LibraryManga.toInkverseReadLibraryEntry(): ReadLibraryEntry = ReadLibraryEntry(\n    contentId = id.coerceAtLeast(0L),\n    title = manga.title.ifBlank { "Sem título" },\n    contentType = ReadContentType.MANGA,\n', 'fun LibraryManga.toInkverseReadLibraryEntry(\n    manualContentType: ReadContentType? = null,\n): ReadLibraryEntry = ReadLibraryEntry(\n    contentId = id.coerceAtLeast(0L),\n    title = manga.title.ifBlank { "Sem título" },\n    contentType = ReadContentClassifier.classify(\n        title = manga.title,\n        genres = manga.genre.orEmpty(),\n        manualOverride = manualContentType,\n    ),\n')]


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def aplicar(texto, edits, rel):
    for velho, novo in edits:
        if novo in texto:
            continue
        if texto.count(velho) != 1:
            print(f"ABORTA: ancora nao unica/ausente em {rel}; nada foi escrito.")
            return None
        texto = texto.replace(velho, novo, 1)
    return texto


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 14" not in changelog:
        print("ABORTA: etapa 14 nao aplicada (pacote 117); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-UI-INTEGRATION-STEP-14.md") is None:
        print("ABORTA: doc da etapa 14 nao existe (pacote 117); nada foi escrito.")
        return 1

    novos = ((DOC_REL, DOC), (CLASSIFIER_REL, CLASSIFIER), (TEST_REL, TEST))
    for rel, conteudo in novos:
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    mapper = ler(MAPPER_REL)
    if mapper is None:
        print("ABORTA: ReadLibraryEntryMapper ausente; nada foi escrito.")
        return 1
    mapper_novo = aplicar(mapper, EDITS, MAPPER_REL)
    if mapper_novo is None:
        return 1

    for rel, conteudo in novos:
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if ler(MAPPER_REL) == mapper_novo:
        print(f"ja aplicado: {MAPPER_REL}")
    else:
        (ROOT / MAPPER_REL).write_text(mapper_novo, encoding="utf-8")
        print(f"atualizado: {MAPPER_REL}")
    if "etapa 15" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 15)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 15)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
