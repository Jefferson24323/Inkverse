# INKVERSE - pacote-auditoria-24-traducao-automatica
#
# Pedido do Jefferson (2026-12-28 00:09, prints da folha de
# filtros de uma fonte em chines/ingles): "Tbm tenha esses tipo
# de filtro, mais poderia tbm colocar traducao pra outros idiomas
# tipo portugues e mesma coisa nos titulos de manga pos ser add
# na biblioteca poderia ja traduzir automaticamente".
#
# O que entra:
# 1. Traducao automatica (arquivo novo TraducaoAutomatica.kt):
#    servico gratuito do Google sem chave, cache local (nunca
#    traduz o mesmo texto duas vezes), tela nunca espera (mostra
#    o original e troca quando chega), falha em silencio com o
#    original, no maximo 4 pedidos por vez com respiro entre
#    eles. Texto que ja parece portugues nao sai do aparelho.
#    Interruptor e idioma em Configuracoes -> Navegar ->
#    "Traducao automatica (INKVERSE)"; desligado, nada sai.
#    So o titulo/rotulo e enviado, nenhum dado pessoal.
# 2. Titulos traduzidos na biblioteca de mangas (grade compacta,
#    confortavel e lista; o mesmo item cobre a grade da fonte
#    de manga), na biblioteca de animes e na grade/lista da
#    fonte de anime. So o que esta visivel traduz, sob demanda:
#    11 mil mangas e 94 mil animes nao travam a tela. Busca e
#    ordenacao continuam pelo titulo original.
# 3. Folha de filtros da fonte de anime: rotulos e opcoes
#    (Sort/Category/Tag/Hot search e as listas) traduzidos em
#    lote, um pedido so. Aplicar/redefinir/salvar conferidos:
#    ja funcionavam (pacote 13), nada quebrado encontrado.
#
# Construido sobre os pacotes 19 a 23; aplicar depois deles, um
# de cada vez. Idempotente: rodar de novo nao duplica nem quebra,
# inclusive de estado parcialmente aplicado.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {
    "item_manga": "app/src/main/java/eu/kanade/presentation/library/components/CommonMangaItem.kt",
    "biblioteca_anime": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt",
    "fonte_anime": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt",
    "config_navegar": "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsBrowseScreen.kt",
}

textos = {}
for chave, caminho in ARQUIVOS.items():
    alvo = RAIZ / caminho
    if not alvo.exists():
        print(caminho, "nao encontrado; rode na raiz do repositorio.")
        sys.exit(1)
    textos[chave] = alvo.read_text(encoding="utf-8")

originais = dict(textos)


def trocar(chave, antigo, novo, rotulo, vezes=1):
    if novo in textos[chave]:
        print("ja aplicado:", rotulo)
        return
    if antigo not in textos[chave]:
        print("AVISO: trecho nao encontrado:", rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo, vezes)
    print("aplicado:", rotulo)


def trocar_todos(chave, antigo, novo, rotulo):
    if antigo not in textos[chave]:
        if novo in textos[chave]:
            print("ja aplicado:", rotulo)
        else:
            print("AVISO: trecho nao encontrado:", rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo)
    print("aplicado:", rotulo)


CONTEUDO_TRADUCAO = 'package eu.kanade.tachiyomi.util\n\nimport android.content.Context\nimport android.content.SharedPreferences\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.platform.LocalContext\nimport kotlinx.coroutines.CoroutineScope\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.delay\nimport kotlinx.coroutines.flow.Flow\nimport kotlinx.coroutines.flow.MutableStateFlow\nimport kotlinx.coroutines.flow.StateFlow\nimport kotlinx.coroutines.sync.Mutex\nimport kotlinx.coroutines.sync.Semaphore\nimport kotlinx.coroutines.sync.withLock\nimport kotlinx.coroutines.sync.withPermit\nimport kotlinx.coroutines.withContext\nimport org.json.JSONArray\nimport tachiyomi.core.common.preference.Preference\nimport java.net.HttpURLConnection\nimport java.net.URL\nimport java.net.URLEncoder\nimport java.util.concurrent.ConcurrentHashMap\n\n// INKVERSE - traducao automatica de titulos e textos de fonte.\n//\n// Pedido do Jefferson (2026-12-28): os filtros da fonte vem em\n// chines/ingles e os titulos da biblioteca tambem; ele quer tudo\n// traduzido pra portugues automaticamente.\n//\n// Como funciona: o texto (so o titulo ou o rotulo do filtro, nada\n// pessoal) vai pro servico gratuito de traducao do Google\n// (endpoint publico, sem chave) e a traducao fica guardada num\n// cache local, pra nunca traduzir o mesmo texto duas vezes.\n// A tela nunca espera: mostra o original e troca quando a\n// traducao chega. Se o servico falhar ou limitar, fica o\n// original, sem erro na tela. Desligando o interruptor em\n// Configuracoes -> Navegar, nada sai do aparelho.\nobject TraducaoAutomatica {\n\n    private const val PREFS = "inkverse_traducao"\n    private const val PREFS_CACHE = "inkverse_traducao_cache"\n    private const val CHAVE_ATIVA = "traducao_ativa"\n    private const val CHAVE_IDIOMA = "traducao_idioma"\n\n    // No maximo 4 pedidos ao mesmo tempo e um respiro entre eles,\n    // pra nao tomar limite do servico gratuito rolando a grade.\n    private val permissoes = Semaphore(4)\n    private val travaRitmo = Mutex()\n    private var ultimoPedido = 0L\n\n    // Falha recente nao tenta de novo por 5 minutos (sem cache\n    // permanente: servico fora do ar hoje pode voltar amanha).\n    private val falhas = ConcurrentHashMap<String, Long>()\n\n    fun ativa(context: Context): Boolean {\n        return prefs(context).getBoolean(CHAVE_ATIVA, true)\n    }\n\n    fun idioma(context: Context): String {\n        return prefs(context).getString(CHAVE_IDIOMA, "pt") ?: "pt"\n    }\n\n    fun preferenciaAtiva(context: Context): Preference<Boolean> {\n        return PreferenciaLocal(\n            prefs = prefs(context),\n            chave = CHAVE_ATIVA,\n            padrao = true,\n            ler = { p, chave, padrao -> p.getBoolean(chave, padrao) },\n            gravar = { editor, chave, valor -> editor.putBoolean(chave, valor) },\n        )\n    }\n\n    fun preferenciaIdioma(context: Context): Preference<String> {\n        return PreferenciaLocal(\n            prefs = prefs(context),\n            chave = CHAVE_IDIOMA,\n            padrao = "pt",\n            ler = { p, chave, padrao -> p.getString(chave, padrao) ?: padrao },\n            gravar = { editor, chave, valor -> editor.putString(chave, valor) },\n        )\n    }\n\n    private fun prefs(context: Context): SharedPreferences {\n        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)\n    }\n\n    private fun cache(context: Context): SharedPreferences {\n        return context.getSharedPreferences(PREFS_CACHE, Context.MODE_PRIVATE)\n    }\n\n    private fun chaveCache(idioma: String, texto: String): String {\n        return idioma + "|" + texto\n    }\n\n    fun doCache(context: Context, texto: String): String? {\n        return cache(context).getString(chaveCache(idioma(context), texto), null)\n    }\n\n    // Texto que ja esta no idioma de destino (ou sem letra nenhuma)\n    // nao sai do aparelho. Pra portugues, acento tipico ou palavra\n    // comum ja basta pra considerar que esta em portugues.\n    fun precisaTraduzir(texto: String, idioma: String): Boolean {\n        val limpo = texto.trim()\n        if (limpo.length < 2) return false\n        if (limpo.none { it.isLetter() }) return false\n        if (idioma == "pt" && parecePortugues(limpo)) return false\n        return true\n    }\n\n    private fun parecePortugues(texto: String): Boolean {\n        val minusculo = texto.lowercase()\n        if (minusculo.any { it in "ãõçâêôà" }) return true\n        val palavras = minusculo.split(Regex("[^\\\\p{L}]+")).filter { it.isNotEmpty() }\n        val comuns = setOf(\n            "de", "da", "do", "das", "dos", "em", "para", "com", "uma",\n            "um", "os", "as", "ao", "na", "no", "que", "por", "capitulo",\n            "capítulo", "episodio", "episódio", "temporada",\n        )\n        return palavras.count { it in comuns } >= 2 ||\n            (palavras.size >= 3 && palavras.any { it in comuns })\n    }\n\n    suspend fun traduzir(context: Context, texto: String): String {\n        if (!ativa(context)) return texto\n        val idioma = idioma(context)\n        if (!precisaTraduzir(texto, idioma)) return texto\n        doCache(context, texto)?.let { return it }\n        val chave = chaveCache(idioma, texto)\n        val falha = falhas[chave]\n        if (falha != null && System.currentTimeMillis() - falha < 5 * 60 * 1000L) {\n            return texto\n        }\n        val traduzido = pedirTraducao(texto, idioma)\n        if (traduzido == null) {\n            falhas[chave] = System.currentTimeMillis()\n            return texto\n        }\n        cache(context).edit().putString(chave, traduzido).apply()\n        return traduzido\n    }\n\n    // Varios textos de uma vez (rotulos e opcoes do filtro): um\n    // pedido so com uma linha por texto. Se a resposta nao voltar\n    // com o mesmo numero de linhas, cai pro um a um.\n    suspend fun traduzirVarios(\n        context: Context,\n        textos: List<String>,\n    ): Map<String, String> {\n        if (!ativa(context)) return emptyMap()\n        val idioma = idioma(context)\n        val resultado = mutableMapOf<String, String>()\n        val faltando = mutableListOf<String>()\n        for (texto in textos.distinct()) {\n            if (!precisaTraduzir(texto, idioma)) continue\n            val guardado = doCache(context, texto)\n            if (guardado != null) {\n                resultado[texto] = guardado\n            } else {\n                faltando += texto\n            }\n        }\n        for (lote in faltando.chunked(40)) {\n            val junto = lote.joinToString("\\n") { it.replace("\\n", " ") }\n            val resposta = if (junto.length <= 1800) {\n                pedirTraducao(junto, idioma)\n            } else {\n                null\n            }\n            val linhas = resposta?.split("\\n")\n            if (linhas != null && linhas.size == lote.size) {\n                val editor = cache(context).edit()\n                lote.forEachIndexed { indice, texto ->\n                    val traduzido = linhas[indice].trim()\n                    if (traduzido.isNotEmpty()) {\n                        resultado[texto] = traduzido\n                        editor.putString(chaveCache(idioma, texto), traduzido)\n                    }\n                }\n                editor.apply()\n            } else {\n                for (texto in lote) {\n                    val traduzido = traduzir(context, texto)\n                    if (traduzido != texto) resultado[texto] = traduzido\n                }\n            }\n        }\n        return resultado\n    }\n\n    private suspend fun pedirTraducao(texto: String, idioma: String): String? {\n        return permissoes.withPermit {\n            travaRitmo.withLock {\n                val espera = ultimoPedido + 120L - System.currentTimeMillis()\n                if (espera > 0) delay(espera)\n                ultimoPedido = System.currentTimeMillis()\n            }\n            withContext(Dispatchers.IO) {\n                runCatching {\n                    val consulta = URLEncoder.encode(texto, "UTF-8")\n                    val endereco = "https://translate.googleapis.com" +\n                        "/translate_a/single?client=gtx&sl=auto" +\n                        "&tl=" + idioma + "&dt=t&q=" + consulta\n                    val conexao = URL(endereco).openConnection() as HttpURLConnection\n                    conexao.connectTimeout = 8000\n                    conexao.readTimeout = 8000\n                    conexao.setRequestProperty(\n                        "User-Agent",\n                        "Mozilla/5.0 (Linux; Android) INKVERSE",\n                    )\n                    val corpo = conexao.inputStream.bufferedReader().use {\n                        it.readText()\n                    }\n                    val segmentos = JSONArray(corpo).optJSONArray(0)\n                        ?: return@runCatching null\n                    val junto = StringBuilder()\n                    for (i in 0 until segmentos.length()) {\n                        val trecho = segmentos.optJSONArray(i)?.optString(0)\n                        if (!trecho.isNullOrEmpty()) junto.append(trecho)\n                    }\n                    junto.toString().trim().takeIf { it.isNotEmpty() }\n                }.getOrNull()\n            }\n        }\n    }\n\n    // Texto pronto pra tela: original na hora, traducao quando\n    // chegar (ou direto do cache, sem piscar). Interruptor\n    // desligado = sempre o original, sem pedido nenhum.\n    @Composable\n    fun textoTraduzido(original: String): String {\n        val context = LocalContext.current\n        val ligada = ativa(context)\n        val destino = idioma(context)\n        var exibido by remember(original, destino) {\n            mutableStateOf(doCache(context, original) ?: original)\n        }\n        LaunchedEffect(original, ligada, destino) {\n            if (ligada) {\n                exibido = traduzir(context, original)\n            }\n        }\n        return if (ligada) exibido else original\n    }\n\n    // Preferencia simples sobre o SharedPreferences proprio, no\n    // formato que a tela de configuracoes do app espera.\n    private class PreferenciaLocal<T>(\n        private val prefs: SharedPreferences,\n        private val chave: String,\n        private val padrao: T,\n        private val ler: (SharedPreferences, String, T) -> T,\n        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,\n    ) : Preference<T> {\n        private val fluxo = MutableStateFlow(get())\n\n        override fun key(): String = chave\n\n        override fun get(): T = ler(prefs, chave, padrao)\n\n        override fun set(value: T) {\n            val editor = prefs.edit()\n            gravar(editor, chave, value)\n            editor.apply()\n            fluxo.value = value\n        }\n\n        override fun isSet(): Boolean = prefs.contains(chave)\n\n        override fun delete() {\n            prefs.edit().remove(chave).apply()\n            fluxo.value = padrao\n        }\n\n        override fun defaultValue(): T = padrao\n\n        override fun changes(): Flow<T> = fluxo\n\n        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo\n    }\n}\n'

# --- arquivo novo: motor de traducao ---------------------------------
CAMINHO_TRADUCAO = "app/src/main/java/eu/kanade/tachiyomi/util/TraducaoAutomatica.kt"
alvo_traducao = RAIZ / CAMINHO_TRADUCAO
if alvo_traducao.exists() and alvo_traducao.read_text(encoding="utf-8") == CONTEUDO_TRADUCAO:
    print("ja aplicado: TraducaoAutomatica.kt")
else:
    alvo_traducao.parent.mkdir(parents=True, exist_ok=True)
    alvo_traducao.write_text(CONTEUDO_TRADUCAO, encoding="utf-8")
    print("gravado:", CAMINHO_TRADUCAO)

# --- titulos de manga: grade e lista da biblioteca -------------------
trocar(
    "item_manga",
    "import eu.kanade.presentation.manga.components.MangaCover\n",
    "import eu.kanade.presentation.manga.components.MangaCover\n"
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
    "manga: import da traducao",
)
trocar(
    "item_manga",
    """    Text(
        modifier = modifier,
        text = title,
""",
    """    Text(
        modifier = modifier,
        text = TraducaoAutomatica.textoTraduzido(title),
""",
    "manga: titulo da grade traduzido",
)
trocar(
    "item_manga",
    """        Text(
            text = title,
            modifier = Modifier
                .padding(horizontal = 16.dp)
""",
    """        Text(
            text = TraducaoAutomatica.textoTraduzido(title),
            modifier = Modifier
                .padding(horizontal = 16.dp)
""",
    "manga: titulo da lista traduzido",
)

# --- titulos de anime: biblioteca ------------------------------------
trocar(
    "biblioteca_anime",
    "import eu.kanade.tachiyomi.ui.library.LibraryTab\n",
    "import eu.kanade.tachiyomi.ui.library.LibraryTab\n"
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
    "biblioteca anime: import da traducao",
)
trocar_todos(
    "biblioteca_anime",
    "text = anime.titulo,",
    "text = TraducaoAutomatica.textoTraduzido(anime.titulo),",
    "biblioteca anime: titulos traduzidos",
)

# --- fonte de anime: grade, lista e folha de filtros -----------------
trocar(
    "fonte_anime",
    "import eu.kanade.tachiyomi.animesource.model.AnimeFilterList\n",
    "import eu.kanade.tachiyomi.animesource.model.AnimeFilterList\n"
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
    "fonte anime: import da traducao",
)
trocar_todos(
    "fonte_anime",
    "text = anime.title,",
    "text = TraducaoAutomatica.textoTraduzido(anime.title),",
    "fonte anime: titulos da grade/lista traduzidos",
)

# Folha de filtros: traduz rotulos e opcoes em lote ao abrir.
trocar(
    "fonte_anime",
    """                val lista = filtros
                var versaoFiltros by remember { mutableStateOf(0) }
""",
    """                val lista = filtros
                var versaoFiltros by remember { mutableStateOf(0) }
                // Rotulos e opcoes da fonte traduzidos em lote
                // (Sort/Category/Tag em chines/ingles viram
                // portugues); enquanto nao chega, fica o original.
                val contextoFiltro = LocalContext.current
                var traducoesFiltro by remember {
                    mutableStateOf<Map<String, String>>(emptyMap())
                }
                LaunchedEffect(lista) {
                    if (!lista.isNullOrEmpty()) {
                        traducoesFiltro = TraducaoAutomatica.traduzirVarios(
                            contextoFiltro,
                            textosDosFiltros(lista),
                        )
                    }
                }
""",
    "filtros: traducao em lote ao abrir a folha",
)
trocar(
    "fonte_anime",
    "lista.forEach { filtro -> LinhaFiltro(filtro) }",
    "lista.forEach { filtro -> LinhaFiltro(filtro, traducoesFiltro) }",
    "filtros: passa as traducoes pras linhas",
)
trocar(
    "fonte_anime",
    """/** Um filtro da fonte, nos 8 tipos que a API define. */
@Composable
private fun LinhaFiltro(filtro: AnimeFilter<*>) {
""",
    """/** Um filtro da fonte, nos 8 tipos que a API define. */
@Composable
private fun LinhaFiltro(
    filtro: AnimeFilter<*>,
    traducoes: Map<String, String> = emptyMap(),
) {
    // Rotulo/opcao traduzido quando houver; senao o original.
    fun t(texto: String): String = traducoes[texto] ?: texto
""",
    "filtros: linha recebe as traducoes",
)
trocar_todos(
    "fonte_anime",
    "text = filtro.name,",
    "text = t(filtro.name),",
    "filtros: cabecalho/grupo traduzidos",
)
trocar_todos(
    "fonte_anime",
    "label = { Text(filtro.name) },",
    "label = { Text(t(filtro.name)) },",
    "filtros: rotulos dos campos traduzidos",
)
trocar(
    "fonte_anime",
    "Text(filtro.name, style = MaterialTheme.typography.bodyMedium)",
    "Text(t(filtro.name), style = MaterialTheme.typography.bodyMedium)",
    "filtros: caixa de marcar traduzida",
)
trocar(
    "fonte_anime",
    "text = filtro.name + when (estado) {",
    "text = t(filtro.name) + when (estado) {",
    "filtros: genero incluir/excluir traduzido",
)
trocar(
    "fonte_anime",
    """                    value = filtro.values.getOrNull(selecionado)?.toString()
                        ?: "",
""",
    """                    value = t(
                        filtro.values.getOrNull(selecionado)?.toString() ?: "",
                    ),
""",
    "filtros: valor selecionado traduzido",
)
trocar(
    "fonte_anime",
    "text = { Text(valor.toString()) },",
    "text = { Text(t(valor.toString())) },",
    "filtros: opcoes da lista traduzidas",
)
trocar(
    "fonte_anime",
    """                        filtro.values.getOrNull(atual.index)
                            ?.let { it + if (atual.ascending) " \\u2191" else " \\u2193" }
""",
    """                        filtro.values.getOrNull(atual.index)
                            ?.let {
                                t(it) + if (atual.ascending) " \\u2191" else " \\u2193"
                            }
""",
    "filtros: ordenacao selecionada traduzida",
)
trocar(
    "fonte_anime",
    """                                Text(
                                    valor + when {
""",
    """                                Text(
                                    t(valor) + when {
""",
    "filtros: opcoes de ordenacao traduzidas",
)
trocar(
    "fonte_anime",
    """                    contentDescription = if (expandido) {
                        "Recolher " + filtro.name
                    } else {
                        "Expandir " + filtro.name
                    },
""",
    """                    contentDescription = if (expandido) {
                        "Recolher " + t(filtro.name)
                    } else {
                        "Expandir " + t(filtro.name)
                    },
""",
    "filtros: grupo recolher/expandir traduzido",
)
trocar(
    "fonte_anime",
    "(filtro.state as? List<AnimeFilter<*>>)?.forEach { filho ->\n                    LinhaFiltro(filho)\n                }",
    "(filtro.state as? List<AnimeFilter<*>>)?.forEach { filho ->\n                    LinhaFiltro(filho, traducoes)\n                }",
    "filtros: filhos do grupo traduzidos",
)

# Coleta rotulos e opcoes de todos os filtros (inclusive grupos).
trocar(
    "fonte_anime",
    """/** Um filtro da fonte, nos 8 tipos que a API define. */""",
    """// Todos os textos visiveis dos filtros, pra traduzir em lote.
private fun textosDosFiltros(filtros: List<AnimeFilter<*>>): List<String> {
    val textos = mutableListOf<String>()
    for (filtro in filtros) {
        textos += filtro.name
        when (filtro) {
            is AnimeFilter.Select<*> ->
                textos += filtro.values.map { it.toString() }
            is AnimeFilter.Sort -> textos += filtro.values.toList()
            is AnimeFilter.Group<*> -> {
                @Suppress("UNCHECKED_CAST")
                (filtro.state as? List<AnimeFilter<*>>)?.let {
                    textos += textosDosFiltros(it)
                }
            }
            else -> Unit
        }
    }
    return textos
}

/** Um filtro da fonte, nos 8 tipos que a API define. */""",
    "filtros: coleta de textos pra traduzir",
)

# --- configuracoes: interruptor e idioma ------------------------------
trocar(
    "config_navegar",
    "import eu.kanade.presentation.more.settings.Preference\n",
    "import eu.kanade.presentation.more.settings.Preference\n"
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
    "configuracoes: import da traducao",
)
trocar(
    "config_navegar",
    """                    Preference.PreferenceItem.InfoPreference(stringResource(MR.strings.content_warnings_info)),
                ),
            ),
        )
""",
    """                    Preference.PreferenceItem.InfoPreference(stringResource(MR.strings.content_warnings_info)),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Tradução automática (INKVERSE)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = TraducaoAutomatica.preferenciaAtiva(context),
                        title = "Traduzir títulos e filtros",
                        subtitle = "Títulos da biblioteca e textos das fontes " +
                            "traduzidos automaticamente. Só o título/rótulo " +
                            "é enviado ao serviço de tradução; desligado, " +
                            "nada sai do aparelho.",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = TraducaoAutomatica.preferenciaIdioma(context),
                        entries = mapOf(
                            "pt" to "Português",
                            "en" to "English",
                            "es" to "Español",
                        ),
                        title = "Idioma da tradução",
                    ),
                ),
            ),
        )
""",
    "configuracoes: grupo de traducao automatica",
)

for chave, caminho in ARQUIVOS.items():
    if textos[chave] != originais[chave]:
        (RAIZ / caminho).write_text(textos[chave], encoding="utf-8")
        print("gravado:", caminho)

print("Pronto. Rode o Montar INKVERSE e teste titulos e filtros traduzidos.")
