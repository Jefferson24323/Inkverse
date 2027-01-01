package eu.kanade.tachiyomi.util

import android.content.Context
import android.content.SharedPreferences
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import org.json.JSONArray
import tachiyomi.core.common.preference.Preference
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.concurrent.ConcurrentHashMap

// INKVERSE - traducao automatica de titulos e textos de fonte.
//
// Pedido do Jefferson (2026-12-28): os filtros da fonte vem em
// chines/ingles e os titulos da biblioteca tambem; ele quer tudo
// traduzido pra portugues automaticamente.
//
// Como funciona: o texto (so o titulo ou o rotulo do filtro, nada
// pessoal) vai pro servico gratuito de traducao do Google
// (endpoint publico, sem chave) e a traducao fica guardada num
// cache local, pra nunca traduzir o mesmo texto duas vezes.
// A tela nunca espera: mostra o original e troca quando a
// traducao chega. Se o servico falhar ou limitar, fica o
// original, sem erro na tela. Desligando o interruptor em
// Configuracoes -> Navegar, nada sai do aparelho.
object TraducaoAutomatica {

    private const val PREFS = "inkverse_traducao"
    private const val PREFS_CACHE = "inkverse_traducao_cache"
    private const val CHAVE_ATIVA = "traducao_ativa"
    private const val CHAVE_IDIOMA = "traducao_idioma"

    // No maximo 4 pedidos ao mesmo tempo e um respiro entre eles,
    // pra nao tomar limite do servico gratuito rolando a grade.
    private val permissoes = Semaphore(4)
    private val travaRitmo = Mutex()
    private var ultimoPedido = 0L

    // Falha recente nao tenta de novo por 5 minutos (sem cache
    // permanente: servico fora do ar hoje pode voltar amanha).
    private val falhas = ConcurrentHashMap<String, Long>()

    fun ativa(context: Context): Boolean {
        return prefs(context).getBoolean(CHAVE_ATIVA, true)
    }

    fun idioma(context: Context): String {
        return prefs(context).getString(CHAVE_IDIOMA, "pt") ?: "pt"
    }

    fun preferenciaAtiva(context: Context): Preference<Boolean> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = CHAVE_ATIVA,
            padrao = true,
            ler = { p, chave, padrao -> p.getBoolean(chave, padrao) },
            gravar = { editor, chave, valor -> editor.putBoolean(chave, valor) },
        )
    }

    fun preferenciaIdioma(context: Context): Preference<String> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = CHAVE_IDIOMA,
            padrao = "pt",
            ler = { p, chave, padrao -> p.getString(chave, padrao) ?: padrao },
            gravar = { editor, chave, valor -> editor.putString(chave, valor) },
        )
    }

    private fun prefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    private fun cache(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS_CACHE, Context.MODE_PRIVATE)
    }

    private fun chaveCache(idioma: String, texto: String): String {
        return idioma + "|" + texto
    }

    fun doCache(context: Context, texto: String): String? {
        return cache(context).getString(chaveCache(idioma(context), texto), null)
    }

    // Texto que ja esta no idioma de destino (ou sem letra nenhuma)
    // nao sai do aparelho. Pra portugues, acento tipico ou palavra
    // comum ja basta pra considerar que esta em portugues.
    fun precisaTraduzir(texto: String, idioma: String): Boolean {
        val limpo = texto.trim()
        if (limpo.length < 2) return false
        if (limpo.none { it.isLetter() }) return false
        if (idioma == "pt" && parecePortugues(limpo)) return false
        return true
    }

    private fun parecePortugues(texto: String): Boolean {
        val minusculo = texto.lowercase()
        if (minusculo.any { it in "ãõçâêôà" }) return true
        val palavras = minusculo.split(Regex("[^\\p{L}]+")).filter { it.isNotEmpty() }
        val comuns = setOf(
            "de", "da", "do", "das", "dos", "em", "para", "com", "uma",
            "um", "os", "as", "ao", "na", "no", "que", "por", "capitulo",
            "capítulo", "episodio", "episódio", "temporada",
        )
        return palavras.count { it in comuns } >= 2 ||
            (palavras.size >= 3 && palavras.any { it in comuns })
    }

    suspend fun traduzir(context: Context, texto: String): String {
        if (!ativa(context)) return texto
        val idioma = idioma(context)
        if (!precisaTraduzir(texto, idioma)) return texto
        return traduzirTrecho(context, texto, idioma)
    }

    // Um trecho so, ja sabendo que precisa traduzir:
    // cache primeiro, falha recente nao tenta de novo
    // por 5 minutos e devolve o proprio trecho.
    private suspend fun traduzirTrecho(
        context: Context,
        texto: String,
        idioma: String,
    ): String {
        doCache(context, texto)?.let { return it }
        val chave = chaveCache(idioma, texto)
        val falha = falhas[chave]
        if (falha != null && System.currentTimeMillis() - falha < 5 * 60 * 1000L) {
            return texto
        }
        val traduzido = pedirTraducao(texto, idioma)
        if (traduzido == null) {
            falhas[chave] = System.currentTimeMillis()
            return texto
        }
        cache(context).edit().putString(chave, traduzido).apply()
        return traduzido
    }

    // Sinopse e texto longo (pacote 102, item 31 do
    // PDF): traduz em pedacos, porque o pedido vai no
    // endereco e texto grande nao cabe num so. Cada
    // pedaco usa o mesmo cache do titulo; se um pedaco
    // falhar, devolve null e a tela fica com o
    // original inteiro, sem sinopse metade traduzida.
    // Texto que ja esta em portugues nao sai do
    // aparelho, igual ao titulo.
    suspend fun traduzirLongo(context: Context, texto: String): String? {
        if (!ativa(context)) return null
        val idioma = idioma(context)
        if (!precisaTraduzirLongo(texto, idioma)) return null
        val trechos = dividirTrechos(texto)
        if (trechos.isEmpty() || trechos.size > 16) return null
        val traduzidos = mutableListOf<String>()
        for (trecho in trechos) {
            val traduzido = traduzirTrecho(context, trecho, idioma)
            if (traduzido == trecho) return null
            traduzidos.add(traduzido)
        }
        val junto = traduzidos.joinToString("\n\n")
        return junto.takeIf { it.isNotBlank() && it != texto.trim() }
    }

    // A regra do titulo marcaria sinopse longa em
    // ingles como portugues (tem "as" e "no" de
    // sobra), entao aqui contam palavras bem tipicas
    // de cada idioma. Sem palavra tipica de portugues
    // (ex.: chines), traduz.
    private fun precisaTraduzirLongo(texto: String, idioma: String): Boolean {
        val limpo = texto.trim()
        if (limpo.length < 2 || limpo.none { it.isLetter() }) return false
        if (idioma != "pt") return true
        val palavras = limpo.lowercase()
            .split(Regex("[^\\p{L}]+"))
            .filter { it.isNotEmpty() }
        if (palavras.size < 8) return precisaTraduzir(limpo, idioma)
        val portugues = setOf(
            "que", "uma", "para", "com", "seu", "sua", "foi",
            "mais", "como", "quando", "onde", "tambem",
            "também", "depois", "sobre", "entre", "anos",
            "mundo", "vida", "historia", "história",
        )
        val estrangeiro = setOf(
            "the", "and", "of", "to", "is", "he", "she",
            "his", "her", "with", "for", "that", "from",
            "who", "los", "las", "una", "con", "del",
        )
        val pontosPt = palavras.count { it in portugues } +
            limpo.count { it in "ãõç" } * 2
        val pontosFora = palavras.count { it in estrangeiro }
        return pontosPt == 0 || pontosFora > pontosPt
    }

    // Quebra por paragrafo e, se o paragrafo for
    // grande, por frase, juntando pedacos vizinhos
    // ate caber no pedido.
    private fun dividirTrechos(texto: String): List<String> {
        val trechos = mutableListOf<String>()
        var atual = StringBuilder()
        fun fechar() {
            if (atual.isNotEmpty()) {
                trechos.add(atual.toString().trim())
                atual = StringBuilder()
            }
        }
        for (paragrafo in texto.split(Regex("\n+"))) {
            val limpo = paragrafo.trim()
            if (limpo.isEmpty()) continue
            val partes = if (limpo.length <= 1400) {
                listOf(limpo)
            } else {
                limpo.split(Regex("(?<=[.!?])\\s+"))
            }
            for (parte in partes) {
                var resto = parte.trim()
                while (resto.length > 1400) {
                    fechar()
                    trechos.add(resto.take(1400))
                    resto = resto.drop(1400).trim()
                }
                if (resto.isEmpty()) continue
                if (atual.isNotEmpty() &&
                    atual.length + 2 + resto.length > 1400
                ) {
                    fechar()
                }
                if (atual.isNotEmpty()) atual.append("\n\n")
                atual.append(resto)
            }
        }
        fechar()
        return trechos
    }

    // Sinopse pronta pra tela: null enquanto nao
    // traduziu (a tela mostra o original) e a
    // traducao quando chegar, ou direto do cache.
    // Interruptor desligado = sempre null, sem pedido
    // nenhum.
    @Composable
    fun textoLongoTraduzido(original: String): String? {
        val context = LocalContext.current
        val ligada = ativa(context)
        val destino = idioma(context)
        var traduzido by remember(original, destino) {
            mutableStateOf<String?>(null)
        }
        LaunchedEffect(original, ligada, destino) {
            traduzido = if (ligada) {
                traduzirLongo(context, original)
            } else {
                null
            }
        }
        return if (ligada) traduzido else null
    }

    // Varios textos de uma vez (rotulos e opcoes do filtro): um
    // pedido so com uma linha por texto. Se a resposta nao voltar
    // com o mesmo numero de linhas, cai pro um a um.
    suspend fun traduzirVarios(
        context: Context,
        textos: List<String>,
    ): Map<String, String> {
        if (!ativa(context)) return emptyMap()
        val idioma = idioma(context)
        val resultado = mutableMapOf<String, String>()
        val faltando = mutableListOf<String>()
        for (texto in textos.distinct()) {
            if (!precisaTraduzir(texto, idioma)) continue
            val guardado = doCache(context, texto)
            if (guardado != null) {
                resultado[texto] = guardado
            } else {
                faltando += texto
            }
        }
        for (lote in faltando.chunked(40)) {
            val junto = lote.joinToString("\n") { it.replace("\n", " ") }
            val resposta = if (junto.length <= 1800) {
                pedirTraducao(junto, idioma)
            } else {
                null
            }
            val linhas = resposta?.split("\n")
            if (linhas != null && linhas.size == lote.size) {
                val editor = cache(context).edit()
                lote.forEachIndexed { indice, texto ->
                    val traduzido = linhas[indice].trim()
                    if (traduzido.isNotEmpty()) {
                        resultado[texto] = traduzido
                        editor.putString(chaveCache(idioma, texto), traduzido)
                    }
                }
                editor.apply()
            } else {
                for (texto in lote) {
                    val traduzido = traduzir(context, texto)
                    if (traduzido != texto) resultado[texto] = traduzido
                }
            }
        }
        return resultado
    }

    private suspend fun pedirTraducao(texto: String, idioma: String): String? {
        return permissoes.withPermit {
            travaRitmo.withLock {
                val espera = ultimoPedido + 120L - System.currentTimeMillis()
                if (espera > 0) delay(espera)
                ultimoPedido = System.currentTimeMillis()
            }
            withContext(Dispatchers.IO) {
                runCatching {
                    val consulta = URLEncoder.encode(texto, "UTF-8")
                    val endereco = "https://translate.googleapis.com" +
                        "/translate_a/single?client=gtx&sl=auto" +
                        "&tl=" + idioma + "&dt=t&q=" + consulta
                    val conexao = URL(endereco).openConnection() as HttpURLConnection
                    conexao.connectTimeout = 8000
                    conexao.readTimeout = 8000
                    conexao.setRequestProperty(
                        "User-Agent",
                        "Mozilla/5.0 (Linux; Android) INKVERSE",
                    )
                    val corpo = conexao.inputStream.bufferedReader().use {
                        it.readText()
                    }
                    val segmentos = JSONArray(corpo).optJSONArray(0)
                        ?: return@runCatching null
                    val junto = StringBuilder()
                    for (i in 0 until segmentos.length()) {
                        val trecho = segmentos.optJSONArray(i)?.optString(0)
                        if (!trecho.isNullOrEmpty()) junto.append(trecho)
                    }
                    junto.toString().trim().takeIf { it.isNotEmpty() }
                }.getOrNull()
            }
        }
    }

    // Texto pronto pra tela: original na hora, traducao quando
    // chegar (ou direto do cache, sem piscar). Interruptor
    // desligado = sempre o original, sem pedido nenhum.
    @Composable
    fun textoTraduzido(original: String): String {
        val context = LocalContext.current
        val ligada = ativa(context)
        val destino = idioma(context)
        var exibido by remember(original, destino) {
            mutableStateOf(doCache(context, original) ?: original)
        }
        LaunchedEffect(original, ligada, destino) {
            if (ligada) {
                exibido = traduzir(context, original)
            }
        }
        return if (ligada) exibido else original
    }

    // INKVERSE pacote 305: titulos da Biblioteca
    // traduzem em lote em segundo plano, pelo
    // mesmo caminho das outras telas. Antes cada
    // item pedia sozinho ao aparecer e rolando a
    // biblioteca o pedido era cancelado ao sair
    // da tela. Teto de 160 por abertura/categoria:
    // biblioteca enorme nao traduz tudo de uma
    // vez nem trava a tela, e o cache guarda pra
    // nao traduzir de novo a cada abertura.
    // Interruptor desligado = nenhum pedido.
    @Composable
    fun TraduzirTitulosDaBiblioteca(titulos: List<String>) {
        val context = LocalContext.current
        val ligada = ativa(context)
        val destino = idioma(context)
        val lote = remember(titulos, destino) {
            titulos.distinct().take(160)
        }
        LaunchedEffect(lote, ligada, destino) {
            if (ligada && lote.isNotEmpty()) {
                traduzirVarios(context, lote)
            }
        }
    }

    // Preferencia simples sobre o SharedPreferences proprio, no
    // formato que a tela de configuracoes do app espera.
    private class PreferenciaLocal<T>(
        private val prefs: SharedPreferences,
        private val chave: String,
        private val padrao: T,
        private val ler: (SharedPreferences, String, T) -> T,
        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,
    ) : Preference<T> {
        private val fluxo = MutableStateFlow(get())

        override fun key(): String = chave

        override fun get(): T = ler(prefs, chave, padrao)

        override fun set(value: T) {
            val editor = prefs.edit()
            gravar(editor, chave, value)
            editor.apply()
            fluxo.value = value
        }

        override fun isSet(): Boolean = prefs.contains(chave)

        override fun delete() {
            prefs.edit().remove(chave).apply()
            fluxo.value = padrao
        }

        override fun defaultValue(): T = padrao

        override fun changes(): Flow<T> = fluxo

        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo
    }
}
