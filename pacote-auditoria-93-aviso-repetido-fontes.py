# Pacote 93 - aviso de repetido entre fontes
# (item 21 do PDF de sugestoes que o Jefferson
# mandou em 2026-12-29). Ao abrir os detalhes de
# um anime que ainda nao esta na biblioteca nesta
# fonte, se o mesmo anime ja estiver na biblioteca
# vindo de outra fonte, aparece um aviso com o
# nome da fonte, sem bloquear salvar. O casamento
# e pelo titulo normalizado (sem acento, caixa,
# pontuacao nem selo de dublado/legendado/ano);
# temporada e parte continuam no titulo, entao
# "Season 2" nao casa com a primeira. A busca no
# banco vai por palavra do titulo, com limite,
# fora da thread da tela, sem carregar a
# biblioteca inteira. Texto novo como recurso de
# idioma (ingles na base, portugues em pt-rBR e
# pt); layouts (74) e temas (72) valem.
# Idempotente: rodar de novo nao duplica.

import os
import sys

RAIZ = os.getcwd()

def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()

def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)

def editar(caminho, edicoes):
    t = ler(caminho)
    for ancora, novo in edicoes:
        if novo in t:
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)

def acrescentar_strings(caminho, bloco):
    t = ler(caminho)
    if "ink_repetido_outra_fonte" in t:
        print("ja aplicado:", caminho)
        return
    if not t.rstrip().endswith("</resources>"):
        sys.exit("strings sem fechamento em " + caminho)
    t = t.rstrip()[:-len("</resources>")] + bloco + "</resources>\n"
    gravar(caminho, t)
    print("editado:", caminho)


editar('data/src/main/sqldelight/tachiyomi/data/anime.sq', [('        RANDOM()\n    LIMIT 1\n);\n', "        RANDOM()\n    LIMIT 1\n);\n\n-- INKVERSE pacote 93: aviso de repetido entre fontes\n-- (item 21 do PDF de sugestoes). Candidatos da\n-- biblioteca em outras fontes com uma palavra do\n-- titulo, pra conferir o titulo normalizado no app\n-- sem carregar a biblioteca inteira.\ngetAnimeLibraryTitleCandidates:\nSELECT id, source_id, title\nFROM anime\nWHERE favorite = 1\n    AND source_id != :sourceId\n    AND (\n        title LIKE :like1 ESCAPE '\\'\n        OR title LIKE :like2 ESCAPE '\\'\n    )\nLIMIT 100;\n")])

editar('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt', [('    val naoAssistidos: Long,\n)\n\n// INKVERSE auditoria 36: numeros da tela de estatisticas.\n', '    val naoAssistidos: Long,\n)\n\n// INKVERSE pacote 93: mesmo anime ja na biblioteca\n// vindo de outra fonte (aviso de repetido).\ndata class AnimeRepetido(\n    val fonteId: Long,\n    val titulo: String,\n)\n\n// INKVERSE auditoria 36: numeros da tela de estatisticas.\n'), ('        }.awaitAsOneOrNull()\n    }\n\n    // INKVERSE pacote 25: categorias de anime.\n', '        }.awaitAsOneOrNull()\n    }\n\n    // INKVERSE pacote 93: aviso de repetido entre\n    // fontes. Procura na biblioteca, em outras\n    // fontes, anime com o mesmo titulo normalizado\n    // (sem acento, caixa nem pontuacao, e sem selo\n    // de dublado/legendado/ano). Temporada e parte\n    // continuam no titulo: "Season 2" nao casa com\n    // a primeira. A busca no banco vai por palavra\n    // do titulo, com limite, fora da thread da\n    // tela, sem carregar a biblioteca inteira.\n    suspend fun repetidosEmOutraFonte(\n        context: Context,\n        fonteId: Long,\n        titulo: String,\n    ): List<AnimeRepetido> {\n        val normalizado = normalizarTituloAnime(titulo)\n        if (normalizado.length < 3) return emptyList()\n        val palavras = titulo.split(Regex("[^\\\\p{L}\\\\p{N}]+"))\n            .filter { it.length >= 3 }\n            .distinctBy { it.lowercase() }\n            .sortedWith(\n                compareByDescending<String> { palavra ->\n                    palavra.all { it.code < 128 }\n                }.thenByDescending { it.length },\n            )\n        val busca1 = palavras.getOrNull(0) ?: titulo.trim()\n        val busca2 = palavras.getOrNull(1) ?: busca1\n        if (busca1.isBlank()) return emptyList()\n        return withContext(Dispatchers.IO) {\n            banco(context).animeQueries\n                .getAnimeLibraryTitleCandidates(\n                    fonteId,\n                    "%" + escaparLike(busca1) + "%",\n                    "%" + escaparLike(busca2) + "%",\n                ) { _, fonte, tituloCandidato ->\n                    AnimeRepetido(\n                        fonteId = fonte,\n                        titulo = tituloCandidato,\n                    )\n                }\n                .awaitAsList()\n                .filter {\n                    normalizarTituloAnime(it.titulo) == normalizado\n                }\n                .distinctBy { it.fonteId }\n                .take(3)\n        }\n    }\n\n    // Titulo comparavel entre fontes: sem acento,\n    // caixa nem pontuacao, e sem selo entre\n    // parenteses/colchetes (dublado, legendado,\n    // ano) nem selo solto no fim. Numero,\n    // temporada e parte ficam, pra temporada\n    // diferente nao casar com a outra.\n    private fun normalizarTituloAnime(titulo: String): String {\n        val selos = setOf(\n            "dublado", "legendado", "dub", "sub", "raw",\n            "pt", "br", "ptbr", "hd", "completo",\n            "completa", "dual", "audio",\n        )\n        val semSelo = titulo.replace(\n            Regex("[\\\\(\\\\[]([^\\)\\\\]]*)[\\\\)\\\\]]"),\n        ) { achado ->\n            val dentro = Normalizer.normalize(\n                achado.groupValues[1],\n                Normalizer.Form.NFD,\n            ).replace(Regex("\\\\p{Mn}+"), "")\n                .lowercase()\n                .replace(Regex("[^a-z0-9]+"), " ")\n                .trim()\n            val palavras = dentro.split(" ")\n                .filter { it.isNotBlank() }\n            val soSelo = palavras.isNotEmpty() &&\n                palavras.all { it in selos }\n            val soAno = dentro.matches(Regex("\\\\d{4}"))\n            if (soSelo || soAno) " " else achado.value\n        }\n        val limpo = Normalizer.normalize(semSelo, Normalizer.Form.NFD)\n            .replace(Regex("\\\\p{Mn}+"), "")\n            .lowercase()\n            .replace(Regex("[^\\\\p{L}\\\\p{N}]+"), " ")\n            .trim()\n        val palavras = limpo.split(" ")\n            .filter { it.isNotBlank() }\n            .toMutableList()\n        while (palavras.size > 1 && palavras.last() in selos) {\n            palavras.removeAt(palavras.lastIndex)\n        }\n        return palavras.joinToString(" ")\n    }\n\n    private fun escaparLike(texto: String): String =\n        texto.replace("\\\\", "\\\\\\\\")\n            .replace("%", "\\\\%")\n            .replace("_", "\\\\_")\n\n    // INKVERSE pacote 25: categorias de anime.\n')])

editar('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt', [('import mihon.icons.materialsymbols.rounded.Image\nimport mihon.icons.materialsymbols.rounded.KeyboardArrowDown\n', 'import mihon.icons.materialsymbols.rounded.Image\nimport mihon.icons.materialsymbols.rounded.Info\nimport mihon.icons.materialsymbols.rounded.KeyboardArrowDown\n'), ('    // INKVERSE pacote 91: marcado pra assistir depois.\n    var assistirDepois by remember { mutableStateOf(false) }\n', '    // INKVERSE pacote 91: marcado pra assistir depois.\n    var assistirDepois by remember { mutableStateOf(false) }\n    // INKVERSE pacote 93: fontes onde o mesmo anime\n    // ja esta na biblioteca (aviso de repetido).\n    var repetidoFonteIds by remember {\n        mutableStateOf<List<Long>>(emptyList())\n    }\n'), ('    LaunchedEffect(fonteId, animeUrl) {\n        assistirDepois = runCatching {\n            AnimeBanco.estaAssistirDepois(context, fonteId, animeUrl)\n        }.getOrDefault(false)\n    }\n', '    LaunchedEffect(fonteId, animeUrl) {\n        assistirDepois = runCatching {\n            AnimeBanco.estaAssistirDepois(context, fonteId, animeUrl)\n        }.getOrDefault(false)\n    }\n\n    // INKVERSE pacote 93: se o mesmo anime ja esta\n    // na biblioteca por outra fonte, avisa nos\n    // detalhes sem bloquear salvar nesta. Ja salvo\n    // nesta fonte: sem aviso.\n    val tituloAtual = anime?.title\n    LaunchedEffect(tituloAtual, naBiblioteca) {\n        repetidoFonteIds = if (tituloAtual.isNullOrBlank() ||\n            naBiblioteca\n        ) {\n            emptyList()\n        } else {\n            runCatching {\n                AnimeBanco.repetidosEmOutraFonte(\n                    context,\n                    fonteId,\n                    tituloAtual,\n                ).map { it.fonteId }\n            }.getOrDefault(emptyList())\n        }\n    }\n'), ('                            anime?.let { DescricaoAnime(it) }\n', '                            // INKVERSE pacote 93: aviso de\n                            // repetido entre fontes, sem\n                            // bloquear salvar nesta fonte.\n                            if (repetidoFonteIds.isNotEmpty()) {\n                                val nomeDesconhecida = stringResource(\n                                    MR.strings.ink_fonte_nao_instalada,\n                                )\n                                val nomes = repetidoFonteIds.map { id ->\n                                    AnimeFontes.fonte(id)?.nome\n                                        ?: nomeDesconhecida\n                                }.distinct()\n                                Surface(\n                                    modifier = Modifier.padding(\n                                        start = 16.dp,\n                                        top = 12.dp,\n                                        end = 16.dp,\n                                    ),\n                                    shape = MaterialTheme.shapes.medium,\n                                    color = MaterialTheme.colorScheme\n                                        .secondaryContainer,\n                                ) {\n                                    Row(\n                                        modifier = Modifier.padding(12.dp),\n                                        verticalAlignment =\n                                            Alignment.CenterVertically,\n                                    ) {\n                                        Icon(\n                                            imageVector = MaterialSymbols\n                                                .Rounded.Info,\n                                            contentDescription = null,\n                                            modifier = Modifier.size(20.dp),\n                                            tint = MaterialTheme.colorScheme\n                                                .onSecondaryContainer,\n                                        )\n                                        Spacer(Modifier.width(8.dp))\n                                        Text(\n                                            text = stringResource(\n                                                MR.strings\n                                                    .ink_repetido_outra_fonte,\n                                            ) + " " +\n                                                nomes.joinToString(", "),\n                                            style = MaterialTheme.typography\n                                                .bodyMedium,\n                                            color = MaterialTheme.colorScheme\n                                                .onSecondaryContainer,\n                                        )\n                                    }\n                                }\n                            }\n                            anime?.let { DescricaoAnime(it) }\n')])

acrescentar_strings('i18n/src/commonMain/moko-resources/base/strings.xml', '    <string name="ink_repetido_outra_fonte">You may already have this anime in your library from:</string>\n')

acrescentar_strings('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml', '    <string name="ink_repetido_outra_fonte">Parece que você já tem este anime na biblioteca pela fonte:</string>\n')

acrescentar_strings('i18n/src/commonMain/moko-resources/pt/strings.xml', '    <string name="ink_repetido_outra_fonte">Parece que você já tem este anime na biblioteca pela fonte:</string>\n')

print("Pacote 93 aplicado: aviso de repetido entre fontes.")
