# Pacote 102 - sinopse traduzida
# (item 31 do PDF de sugestoes que o Jefferson
# mandou em 2026-12-29). Nos detalhes do anime e
# do manga, a sinopse e traduzida pro idioma da
# traducao automatica (pacote 24), reaproveitando
# o mesmo tradutor e cache, em pedacos quando o
# texto e longo. Mostra o original e troca quando
# a traducao chegar, com botao pra ver o original
# de novo. Sinopse que ja esta em portugues nao
# sai do aparelho; sem sinopse ou com falha, fica
# o original. Texto novo como recurso de idioma
# (ingles na base, portugues em pt-rBR e pt);
# layouts (74) e temas (72) valem. Idempotente:
# rodar de novo nao duplica.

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
    for edicao in edicoes:
        ancora, novo = edicao[0], edicao[1]
        marcador = edicao[2] if len(edicao) > 2 else None
        if novo in t or (marcador and marcador in t):
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)

def acrescentar_strings(caminho, bloco):
    t = ler(caminho)
    if "ink_ver_sinopse_original" in t:
        print("ja aplicado:", caminho)
        return
    if not t.rstrip().endswith("</resources>"):
        sys.exit("strings sem fechamento em " + caminho)
    t = t.rstrip()[:-len("</resources>")] + bloco + "</resources>\n"
    gravar(caminho, t)
    print("editado:", caminho)


editar('app/src/main/java/eu/kanade/tachiyomi/util/TraducaoAutomatica.kt', [('    suspend fun traduzir(context: Context, texto: String): String {\n        if (!ativa(context)) return texto\n        val idioma = idioma(context)\n        if (!precisaTraduzir(texto, idioma)) return texto\n        doCache(context, texto)?.let { return it }\n', '    suspend fun traduzir(context: Context, texto: String): String {\n        if (!ativa(context)) return texto\n        val idioma = idioma(context)\n        if (!precisaTraduzir(texto, idioma)) return texto\n        return traduzirTrecho(context, texto, idioma)\n    }\n\n    // Um trecho so, ja sabendo que precisa traduzir:\n    // cache primeiro, falha recente nao tenta de novo\n    // por 5 minutos e devolve o proprio trecho.\n    private suspend fun traduzirTrecho(\n        context: Context,\n        texto: String,\n        idioma: String,\n    ): String {\n        doCache(context, texto)?.let { return it }\n', 'traduzirTrecho'), ('    // Varios textos de uma vez (rotulos e opcoes do filtro): um\n', '    // Sinopse e texto longo (pacote 102, item 31 do\n    // PDF): traduz em pedacos, porque o pedido vai no\n    // endereco e texto grande nao cabe num so. Cada\n    // pedaco usa o mesmo cache do titulo; se um pedaco\n    // falhar, devolve null e a tela fica com o\n    // original inteiro, sem sinopse metade traduzida.\n    // Texto que ja esta em portugues nao sai do\n    // aparelho, igual ao titulo.\n    suspend fun traduzirLongo(context: Context, texto: String): String? {\n        if (!ativa(context)) return null\n        val idioma = idioma(context)\n        if (!precisaTraduzirLongo(texto, idioma)) return null\n        val trechos = dividirTrechos(texto)\n        if (trechos.isEmpty() || trechos.size > 16) return null\n        val traduzidos = mutableListOf<String>()\n        for (trecho in trechos) {\n            val traduzido = traduzirTrecho(context, trecho, idioma)\n            if (traduzido == trecho) return null\n            traduzidos.add(traduzido)\n        }\n        val junto = traduzidos.joinToString("\\n\\n")\n        return junto.takeIf { it.isNotBlank() && it != texto.trim() }\n    }\n\n    // A regra do titulo marcaria sinopse longa em\n    // ingles como portugues (tem "as" e "no" de\n    // sobra), entao aqui contam palavras bem tipicas\n    // de cada idioma. Sem palavra tipica de portugues\n    // (ex.: chines), traduz.\n    private fun precisaTraduzirLongo(texto: String, idioma: String): Boolean {\n        val limpo = texto.trim()\n        if (limpo.length < 2 || limpo.none { it.isLetter() }) return false\n        if (idioma != "pt") return true\n        val palavras = limpo.lowercase()\n            .split(Regex("[^\\\\p{L}]+"))\n            .filter { it.isNotEmpty() }\n        if (palavras.size < 8) return precisaTraduzir(limpo, idioma)\n        val portugues = setOf(\n            "que", "uma", "para", "com", "seu", "sua", "foi",\n            "mais", "como", "quando", "onde", "tambem",\n            "também", "depois", "sobre", "entre", "anos",\n            "mundo", "vida", "historia", "história",\n        )\n        val estrangeiro = setOf(\n            "the", "and", "of", "to", "is", "he", "she",\n            "his", "her", "with", "for", "that", "from",\n            "who", "los", "las", "una", "con", "del",\n        )\n        val pontosPt = palavras.count { it in portugues } +\n            limpo.count { it in "ãõç" } * 2\n        val pontosFora = palavras.count { it in estrangeiro }\n        return pontosPt == 0 || pontosFora > pontosPt\n    }\n\n    // Quebra por paragrafo e, se o paragrafo for\n    // grande, por frase, juntando pedacos vizinhos\n    // ate caber no pedido.\n    private fun dividirTrechos(texto: String): List<String> {\n        val trechos = mutableListOf<String>()\n        var atual = StringBuilder()\n        fun fechar() {\n            if (atual.isNotEmpty()) {\n                trechos.add(atual.toString().trim())\n                atual = StringBuilder()\n            }\n        }\n        for (paragrafo in texto.split(Regex("\\n+"))) {\n            val limpo = paragrafo.trim()\n            if (limpo.isEmpty()) continue\n            val partes = if (limpo.length <= 1400) {\n                listOf(limpo)\n            } else {\n                limpo.split(Regex("(?<=[.!?])\\\\s+"))\n            }\n            for (parte in partes) {\n                var resto = parte.trim()\n                while (resto.length > 1400) {\n                    fechar()\n                    trechos.add(resto.take(1400))\n                    resto = resto.drop(1400).trim()\n                }\n                if (resto.isEmpty()) continue\n                if (atual.isNotEmpty() &&\n                    atual.length + 2 + resto.length > 1400\n                ) {\n                    fechar()\n                }\n                if (atual.isNotEmpty()) atual.append("\\n\\n")\n                atual.append(resto)\n            }\n        }\n        fechar()\n        return trechos\n    }\n\n    // Sinopse pronta pra tela: null enquanto nao\n    // traduziu (a tela mostra o original) e a\n    // traducao quando chegar, ou direto do cache.\n    // Interruptor desligado = sempre null, sem pedido\n    // nenhum.\n    @Composable\n    fun textoLongoTraduzido(original: String): String? {\n        val context = LocalContext.current\n        val ligada = ativa(context)\n        val destino = idioma(context)\n        var traduzido by remember(original, destino) {\n            mutableStateOf<String?>(null)\n        }\n        LaunchedEffect(original, ligada, destino) {\n            traduzido = if (ligada) {\n                traduzirLongo(context, original)\n            } else {\n                null\n            }\n        }\n        return if (ligada) traduzido else null\n    }\n\n    // Varios textos de uma vez (rotulos e opcoes do filtro): um\n', 'textoLongoTraduzido')])
editar('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt', [('    var expandida by remember(anime.url) { mutableStateOf(false) }\n    val descricao = anime.description?.takeIf { it.isNotBlank() }\n        ?: stringResource(MR.strings.ink_sem_descricao)\n', '    var expandida by remember(anime.url) { mutableStateOf(false) }\n    var mostrarOriginal by remember(anime.url) { mutableStateOf(false) }\n    val original = anime.description?.takeIf { it.isNotBlank() }\n    // INKVERSE pacote 102: sinopse traduzida pelo\n    // mesmo tradutor dos titulos (pacote 24). Mostra\n    // o original e troca quando a traducao chegar;\n    // o botao abaixo volta pro original.\n    val traduzida = if (original != null) {\n        TraducaoAutomatica.textoLongoTraduzido(original)\n    } else {\n        null\n    }\n    val descricao = if (traduzida != null && !mostrarOriginal) {\n        traduzida\n    } else {\n        original ?: stringResource(MR.strings.ink_sem_descricao)\n    }\n', 'mostrarOriginal'), ('        if (generos.isNotEmpty()) {\n', '        if (traduzida != null) {\n            TextButton(\n                onClick = { mostrarOriginal = !mostrarOriginal },\n                modifier = Modifier.padding(horizontal = 8.dp),\n            ) {\n                Text(\n                    text = stringResource(\n                        if (mostrarOriginal) {\n                            MR.strings.ink_ver_sinopse_traduzida\n                        } else {\n                            MR.strings.ink_ver_sinopse_original\n                        },\n                    ),\n                )\n            }\n        }\n        if (generos.isNotEmpty()) {\n', 'ink_ver_sinopse_original')])
editar('app/src/main/java/eu/kanade/presentation/manga/components/MangaInfoHeader.kt', [('import eu.kanade.tachiyomi.source.Source\nimport eu.kanade.tachiyomi.util.system.copyToClipboard\n', 'import eu.kanade.tachiyomi.source.Source\nimport eu.kanade.tachiyomi.util.TraducaoAutomatica\nimport eu.kanade.tachiyomi.util.system.copyToClipboard\n', 'import eu.kanade.tachiyomi.util.TraducaoAutomatica'), ('        val desc =\n            description.takeIf { !it.isNullOrBlank() } ?: stringResource(MR.strings.description_placeholder)\n', '        val original = description.takeIf { !it.isNullOrBlank() }\n        // INKVERSE pacote 102: sinopse traduzida pelo\n        // mesmo tradutor dos titulos (pacote 24), igual\n        // ao anime. Mostra o original e troca quando a\n        // traducao chegar; o botao abaixo volta pro\n        // original.\n        val traduzida = if (original != null) {\n            TraducaoAutomatica.textoLongoTraduzido(original)\n        } else {\n            null\n        }\n        var mostrarOriginal by remember(description) {\n            mutableStateOf(false)\n        }\n        val desc = if (traduzida != null && !mostrarOriginal) {\n            traduzida\n        } else {\n            original ?: stringResource(MR.strings.description_placeholder)\n        }\n', 'textoLongoTraduzido'), ('                .clickableNoIndication { onExpanded(!expanded) },\n        )\n        val tags = tagsProvider()\n', '                .clickableNoIndication { onExpanded(!expanded) },\n        )\n        if (traduzida != null) {\n            TextButton(\n                onClick = { mostrarOriginal = !mostrarOriginal },\n                modifier = Modifier.padding(horizontal = 8.dp),\n            ) {\n                Text(\n                    text = stringResource(\n                        if (mostrarOriginal) {\n                            MR.strings.ink_ver_sinopse_traduzida\n                        } else {\n                            MR.strings.ink_ver_sinopse_original\n                        },\n                    ),\n                )\n            }\n        }\n        val tags = tagsProvider()\n', 'ink_ver_sinopse_original')])
acrescentar_strings('i18n/src/commonMain/moko-resources/base/strings.xml', '    <string name="ink_ver_sinopse_original">View original synopsis</string>\n    <string name="ink_ver_sinopse_traduzida">View translated synopsis</string>\n')
acrescentar_strings('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml', '    <string name="ink_ver_sinopse_original">Ver sinopse original</string>\n    <string name="ink_ver_sinopse_traduzida">Ver sinopse traduzida</string>\n')
acrescentar_strings('i18n/src/commonMain/moko-resources/pt/strings.xml', '    <string name="ink_ver_sinopse_original">Ver sinopse original</string>\n    <string name="ink_ver_sinopse_traduzida">Ver sinopse traduzida</string>\n')

print('Pacote 102 aplicado: sinopse traduzida nos detalhes.')
