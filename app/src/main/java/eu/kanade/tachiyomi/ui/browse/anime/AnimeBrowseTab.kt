package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import eu.kanade.presentation.components.TabContent
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLDecoder

/**
 * INKVERSE - Fontes de anime na aba Navegar (fase 2a, revisão 2).
 *
 * Em Navegar -> Animes, a aba Fontes mostra as extensões de anime
 * instaladas e a aba Extensões lista o catálogo dos repositórios
 * CADASTRADOS pelo usuário, igual ao cadastro de repositórios de
 * mangá: cola o endereço do índice, o app valida lendo o índice
 * antes de salvar, e dá pra remover quando quiser. Nenhum
 * repositório vem cadastrado. A navegação dentro da fonte (buscar anime,
 * episódios, vídeos) entra na fase 2b. As extensões são de
 * terceiros; o INKVERSE não hospeda nem distribui nenhum conteúdo.
 */
data class RepositorioAnime(val nome: String, val indiceUrl: String) {
    val baseUrl: String get() = indiceUrl.removeSuffix("index.min.json")
}

private const val PREFS_ANIME = "inkverse_anime"
private const val CHAVE_REPOSITORIOS = "repositorios_anime"

private fun carregarRepositorios(context: Context): List<RepositorioAnime> {
    val prefs = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
    val texto = prefs.getString(CHAVE_REPOSITORIOS, null) ?: return emptyList()
    return try {
        val array = JSONArray(texto)
        (0 until array.length()).mapNotNull { i ->
            val item = array.optJSONObject(i) ?: return@mapNotNull null
            val url = item.optString("url")
            if (url.isBlank()) {
                null
            } else {
                RepositorioAnime(nome = item.optString("nome").ifBlank { url }, indiceUrl = url)
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

private fun salvarRepositorios(context: Context, repositorios: List<RepositorioAnime>) {
    val array = JSONArray()
    for (repositorio in repositorios) {
        array.put(
            JSONObject()
                .put("nome", repositorio.nome)
                .put("url", repositorio.indiceUrl),
        )
    }
    context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
        .edit()
        .putString(CHAVE_REPOSITORIOS, array.toString())
        .apply()
}

/**
 * Aceita o endereço completo do índice (.../index.min.json), o
 * endereço da pasta do repositório e até um link de adicionar
 * repositório colado inteiro (tachiyomi://add-repo?url=...).
 */
private fun normalizarUrlIndice(entrada: String): String {
    var url = entrada.trim()
    val marcador = "url="
    if (!url.startsWith("http") && url.contains(marcador)) {
        url = URLDecoder.decode(url.substringAfter(marcador).substringBefore("&"), "UTF-8").trim()
    }
    url = url.removeSuffix("/")
    return when {
        url.endsWith("index.min.json") -> url
        url.endsWith("index.json") -> url.removeSuffix("index.json") + "index.min.json"
        else -> url + "/index.min.json"
    }
}

private fun nomeDoRepositorio(indiceUrl: String): String {
    return try {
        val url = URL(indiceUrl)
        if (url.host == "raw.githubusercontent.com") {
            url.path.trim('/').split('/').firstOrNull()?.ifBlank { null } ?: url.host
        } else {
            url.host.removePrefix("www.")
        }
    } catch (e: Exception) {
        indiceUrl
    }
}

data class ExtensaoAnime(
    val nome: String,
    val pacote: String,
    val apk: String,
    val idioma: String,
    val codigo: Int,
    val versao: String,
    val adulta: Boolean,
    val repositorio: String,
    val apkUrl: String,
)

private fun prioridadeIdioma(idioma: String): Int = when (idioma) {
    "pt-BR" -> 0
    "all" -> 1
    "en" -> 2
    else -> 3
}

private fun baixarTexto(url: String): String {
    val conexao = URL(url).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 30000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    return conexao.inputStream.bufferedReader().use { it.readText() }
}

private fun lerIndice(repositorio: RepositorioAnime): List<ExtensaoAnime> {
    val raiz = JSONArray(baixarTexto(repositorio.indiceUrl))
    val extensoes = mutableListOf<ExtensaoAnime>()
    for (i in 0 until raiz.length()) {
        val item = raiz.optJSONObject(i) ?: continue
        val pacote = item.optString("pkg")
        val apk = item.optString("apk")
        if (pacote.isBlank() || apk.isBlank()) continue
        extensoes += ExtensaoAnime(
            nome = item.optString("name").removePrefix("Aniyomi: ").ifBlank { pacote },
            pacote = pacote,
            apk = apk,
            idioma = item.optString("lang", "all"),
            codigo = item.optInt("code", 0),
            versao = item.optString("version"),
            adulta = item.optInt("nsfw", 0) == 1,
            repositorio = repositorio.nome,
            apkUrl = repositorio.baseUrl + "apk/" + apk,
        )
    }
    return extensoes
}

private fun extensoesInstaladas(context: Context): Map<String, String> {
    val instaladas = mutableMapOf<String, String>()

    @Suppress("DEPRECATION")
    val pacotes = context.packageManager.getInstalledPackages(PackageManager.GET_CONFIGURATIONS)
    for (pacote in pacotes) {
        val ehAnime = pacote.reqFeatures.orEmpty().any { it.name == "tachiyomi.animeextension" }
        if (ehAnime) {
            instaladas[pacote.packageName] = pacote.versionName.orEmpty()
        }
    }
    return instaladas
}

private fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    val arquivo = File(pasta, File(extensao.apk).name)
    val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 60000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    conexao.inputStream.use { entrada ->
        arquivo.outputStream().use { saida -> entrada.copyTo(saida) }
    }
    val uri = FileProvider.getUriForFile(context, context.packageName + ".provider", arquivo)
    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    context.startActivity(intent)
}

/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
class AnimeCatalogoState {
    var carregando by mutableStateOf(true)
    var erro by mutableStateOf<String?>(null)
    var extensoes by mutableStateOf<List<ExtensaoAnime>>(emptyList())
    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())
    var busca by mutableStateOf("")
    var filtroIdioma by mutableStateOf("pt-BR")
    var mostrarAdultas by mutableStateOf(false)
    var baixando by mutableStateOf<Set<String>>(emptySet())
    var repositorios by mutableStateOf<List<RepositorioAnime>>(emptyList())
    var contagens by mutableStateOf<Map<String, Int>>(emptyMap())
    var mostrarRepositorios by mutableStateOf(false)
    var adicionandoRepositorio by mutableStateOf(false)
    var mensagemRepositorio by mutableStateOf<String?>(null)
    var iniciou = false

    fun atualizar(context: Context, escopo: CoroutineScope) {
        iniciou = true
        carregando = true
        erro = null
        repositorios = carregarRepositorios(context)
        if (repositorios.isEmpty()) {
            extensoes = emptyList()
            contagens = emptyMap()
            escopo.launch {
                instaladas = withContext(Dispatchers.IO) { extensoesInstaladas(context) }
                carregando = false
            }
            return
        }
        val cadastrados = repositorios
        escopo.launch {
            val falhas = mutableListOf<String>()
            val contagem = mutableMapOf<String, Int>()
            val todas = withContext(Dispatchers.IO) {
                val lista = mutableListOf<ExtensaoAnime>()
                for (repositorio in cadastrados) {
                    try {
                        val doRepositorio = lerIndice(repositorio)
                        contagem[repositorio.indiceUrl] = doRepositorio.size
                        lista += doRepositorio
                    } catch (e: Exception) {
                        falhas += repositorio.nome
                    }
                }
                lista
            }
            contagens = contagem
            // A mesma extensão pode estar em mais de um repositório:
            // fica só a versão de maior código.
            extensoes = todas
                .groupBy { it.pacote }
                .values
                .map { versoes -> versoes.maxByOrNull { it.codigo } ?: versoes.first() }
                .sortedWith(
                    compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                        .thenBy { it.nome.lowercase() },
                )
            instaladas = withContext(Dispatchers.IO) { extensoesInstaladas(context) }
            if (falhas.isNotEmpty()) {
                erro = "Não consegui ler: " + falhas.joinToString(", ") +
                    ". Confira a internet e toque em Atualizar."
            }
            carregando = false
        }
    }

    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        baixando = baixando + extensao.pacote
        escopo.launch {
            try {
                withContext(Dispatchers.IO) { baixarEInstalar(context, extensao) }
            } catch (e: Exception) {
                erro = "Falha ao baixar " + extensao.nome + ". Tente de novo."
            }
            baixando = baixando - extensao.pacote
        }
    }

    /** Valida lendo o índice antes de salvar, igual ao mangá. */
    fun adicionarRepositorio(context: Context, escopo: CoroutineScope, entrada: String) {
        val indiceUrl = normalizarUrlIndice(entrada)
        if (!indiceUrl.startsWith("http")) {
            mensagemRepositorio = "Endereço inválido. Cole o endereço do índice do " +
                "repositório, terminando em index.min.json."
            return
        }
        if (repositorios.any { it.indiceUrl == indiceUrl }) {
            mensagemRepositorio = "Esse repositório já está cadastrado."
            return
        }
        adicionandoRepositorio = true
        mensagemRepositorio = null
        escopo.launch {
            val resultado: Result<Pair<RepositorioAnime, Int>> = withContext(Dispatchers.IO) {
                try {
                    val candidato = RepositorioAnime(
                        nome = nomeDoRepositorio(indiceUrl),
                        indiceUrl = indiceUrl,
                    )
                    val lidas = lerIndice(candidato)
                    val deAnime = lidas.count { it.pacote.contains("animeextension") }
                    when {
                        lidas.isEmpty() -> Result.failure(
                            IllegalStateException(
                                "O índice está vazio ou não é um índice de extensões.",
                            ),
                        )
                        deAnime == 0 -> Result.failure(
                            IllegalStateException(
                                "Isso não parece um índice de extensões de anime. " +
                                    "Confira se copiou o endereço certo.",
                            ),
                        )
                        else -> Result.success(candidato to lidas.size)
                    }
                } catch (e: Exception) {
                    Result.failure(
                        IllegalStateException(
                            "Não consegui ler esse endereço. Confira se ele termina " +
                                "em index.min.json e se a internet está funcionando.",
                        ),
                    )
                }
            }
            adicionandoRepositorio = false
            resultado
                .onSuccess { (repositorio, quantidade) ->
                    repositorios = repositorios + repositorio
                    salvarRepositorios(context, repositorios)
                    mensagemRepositorio = "Repositório " + repositorio.nome +
                        " cadastrado, com " + quantidade.toString() + " extensões."
                    atualizar(context, escopo)
                }
                .onFailure { falha ->
                    mensagemRepositorio = falha.message
                }
        }
    }

    fun removerRepositorio(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
        repositorios = repositorios.filter { it.indiceUrl != repositorio.indiceUrl }
        salvarRepositorios(context, repositorios)
        mensagemRepositorio = "Repositório " + repositorio.nome + " removido."
        atualizar(context, escopo)
    }
}

@Composable
fun animeSourcesTab(estado: AnimeCatalogoState): TabContent {
    return TabContent(
        titleRes = MR.strings.label_sources,
        content = { contentPadding, _ ->
            AnimeFontesContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

@Composable
fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {
    return TabContent(
        titleRes = MR.strings.label_extensions,
        content = { contentPadding, _ ->
            AnimeExtensoesContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

@Composable
private fun AnimeFontesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }

    val doCatalogo = estado.extensoes.filter { it.pacote in estado.instaladas }
    val foraDoCatalogo = estado.instaladas.keys
        .filter { pacote -> estado.extensoes.none { it.pacote == pacote } }
        .sorted()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = "Fontes de anime instaladas",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface,
            )
            TextButton(onClick = { estado.atualizar(context, escopo) }) {
                Text(text = "Atualizar")
            }
        }
        Text(
            text = "Abrir a fonte para buscar e assistir entra na próxima fase.",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(12.dp))
        estado.erro?.let { erro ->
            Text(text = erro, color = MaterialTheme.colorScheme.error)
            Spacer(Modifier.height(8.dp))
        }
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            doCatalogo.isEmpty() && foraDoCatalogo.isEmpty() -> {
                Text(
                    text = "Nenhuma fonte de anime instalada ainda. " +
                        "Instale uma na aba Extensões, aqui do lado.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        bottom = contentPadding.calculateBottomPadding() + 16.dp,
                    ),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    items(doCatalogo, key = { it.pacote }) { extensao ->
                        CartaoExtensaoAnime(
                            extensao = extensao,
                            versaoInstalada = estado.instaladas[extensao.pacote],
                            baixando = extensao.pacote in estado.baixando,
                            mostrarBotao = false,
                            onInstalar = {},
                        )
                    }
                    items(foraDoCatalogo, key = { it }) { pacote ->
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .background(
                                    MaterialTheme.colorScheme.surfaceVariant,
                                    RoundedCornerShape(16.dp),
                                )
                                .padding(16.dp),
                        ) {
                            Text(
                                text = pacote,
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.onSurface,
                            )
                            Text(
                                text = "Instalada (" + estado.instaladas[pacote].orEmpty() + ")",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun AnimeExtensoesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }

    if (estado.mostrarRepositorios) {
        RepositoriosAnimeContent(estado = estado, contentPadding = contentPadding)
        return
    }

    val visiveis = estado.extensoes.filter { extensao ->
        (estado.mostrarAdultas || !extensao.adulta) &&
            (estado.filtroIdioma == "todas" || extensao.idioma == estado.filtroIdioma) &&
            (
                estado.busca.isBlank() ||
                    extensao.nome.contains(estado.busca, ignoreCase = true) ||
                    extensao.pacote.contains(estado.busca, ignoreCase = true)
                )
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = "Extensões de anime",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface,
            )
            TextButton(onClick = { estado.atualizar(context, escopo) }) {
                Text(text = "Atualizar")
            }
        }
        Text(
            text = "Extensões de terceiros dos repositórios que você cadastrar. " +
                "Instale a que quiser; buscar e assistir dentro da fonte entra na próxima fase.",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(12.dp))
        OutlinedButton(
            onClick = { estado.mostrarRepositorios = true },
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(
                text = "Repositórios cadastrados (" +
                    estado.repositorios.size.toString() + ")",
            )
        }
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            value = estado.busca,
            onValueChange = { estado.busca = it },
            label = { Text("Buscar extensão") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(8.dp))
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            for ((valor, rotulo) in listOf(
                "pt-BR" to "Português",
                "all" to "Todos os idiomas",
                "en" to "Inglês",
                "todas" to "Todas",
            )) {
                FilterChip(
                    selected = estado.filtroIdioma == valor,
                    onClick = { estado.filtroIdioma = valor },
                    label = { Text(rotulo) },
                )
            }
            FilterChip(
                selected = estado.mostrarAdultas,
                onClick = { estado.mostrarAdultas = !estado.mostrarAdultas },
                label = { Text("18+") },
            )
        }
        Spacer(Modifier.height(8.dp))
        estado.erro?.let { erro ->
            Text(text = erro, color = MaterialTheme.colorScheme.error)
            Spacer(Modifier.height(8.dp))
        }
        if (estado.carregando) {
            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
        } else if (estado.repositorios.isEmpty()) {
            Text(
                text = "Nenhum repositório de anime cadastrado ainda. Toque em " +
                    "\"Repositórios cadastrados\" aqui em cima e cole o endereço " +
                    "do índice (terminando em index.min.json), igual ao cadastro " +
                    "dos repositórios de mangá.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        } else {
            Text(
                text = visiveis.size.toString() + " extensões · " +
                    estado.instaladas.size.toString() + " instalada(s)",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(8.dp))
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                items(visiveis, key = { it.pacote }) { extensao ->
                    CartaoExtensaoAnime(
                        extensao = extensao,
                        versaoInstalada = estado.instaladas[extensao.pacote],
                        baixando = extensao.pacote in estado.baixando,
                        mostrarBotao = true,
                        onInstalar = { estado.instalar(context, escopo, extensao) },
                    )
                }
            }
        }
    }
}

@Composable
private fun RepositoriosAnimeContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var entrada by remember { mutableStateOf("") }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = "Repositórios de anime",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface,
            )
            TextButton(onClick = { estado.mostrarRepositorios = false }) {
                Text(text = "Voltar")
            }
        }
        Text(
            text = "Cole o endereço do índice do repositório (terminando em " +
                "index.min.json), igual ao cadastro dos repositórios de mangá. " +
                "O app lê o índice antes de salvar, pra confirmar que é de anime.",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            value = entrada,
            onValueChange = { entrada = it },
            label = { Text("Endereço do repositório") },
            placeholder = { Text("https://.../index.min.json") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(8.dp))
        Button(
            onClick = {
                estado.adicionarRepositorio(context, escopo, entrada)
                entrada = ""
            },
            enabled = entrada.isNotBlank() && !estado.adicionandoRepositorio,
            colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    brush = Brush.horizontalGradient(
                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                    ),
                    shape = RoundedCornerShape(50),
                ),
        ) {
            Text(
                text = if (estado.adicionandoRepositorio) {
                    "Lendo o índice..."
                } else {
                    "Adicionar repositório"
                },
                color = Color.White,
            )
        }
        estado.mensagemRepositorio?.let { mensagem ->
            Spacer(Modifier.height(8.dp))
            Text(
                text = mensagem,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface,
            )
        }
        Spacer(Modifier.height(16.dp))
        if (estado.repositorios.isEmpty()) {
            Text(
                text = "Nenhum repositório cadastrado. Adicione um aqui em cima " +
                    "pra ver as extensões dele na aba Extensões.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                items(estado.repositorios, key = { it.indiceUrl }) { repositorio ->
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(
                                MaterialTheme.colorScheme.surfaceVariant,
                                RoundedCornerShape(16.dp),
                            )
                            .padding(16.dp),
                    ) {
                        Text(
                            text = repositorio.nome,
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onSurface,
                        )
                        Text(
                            text = repositorio.indiceUrl,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        estado.contagens[repositorio.indiceUrl]?.let { quantidade ->
                            Text(
                                text = quantidade.toString() + " extensões",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        Spacer(Modifier.height(8.dp))
                        OutlinedButton(
                            onClick = {
                                estado.removerRepositorio(context, escopo, repositorio)
                            },
                        ) {
                            Text(text = "Remover")
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun CartaoExtensaoAnime(
    extensao: ExtensaoAnime,
    versaoInstalada: String?,
    baixando: Boolean,
    mostrarBotao: Boolean,
    onInstalar: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(16.dp))
            .padding(16.dp),
    ) {
        Text(
            text = extensao.nome + if (extensao.adulta) "  ·  18+" else "",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onSurface,
        )
        Text(
            text = extensao.idioma + " · versão " + extensao.versao +
                " · " + extensao.repositorio,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        if (versaoInstalada != null && !mostrarBotao) {
            Spacer(Modifier.height(4.dp))
            Text(
                text = "Instalada (" + versaoInstalada + ")",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.primary,
            )
        }
        if (mostrarBotao) {
            Spacer(Modifier.height(8.dp))
            when {
                baixando -> {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        CircularProgressIndicator()
                        Spacer(Modifier.width(8.dp))
                        Text(
                            text = "Baixando...",
                            color = MaterialTheme.colorScheme.onSurface,
                        )
                    }
                }
                versaoInstalada != null -> {
                    OutlinedButton(onClick = onInstalar) {
                        Text(text = "Instalada (" + versaoInstalada + ") · Reinstalar")
                    }
                }
                else -> {
                    Button(
                        onClick = onInstalar,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = Color.Transparent,
                        ),
                        modifier = Modifier.background(
                            brush = Brush.horizontalGradient(
                                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                            ),
                            shape = RoundedCornerShape(50),
                        ),
                    ) {
                        Text(text = "Instalar", color = Color.White)
                    }
                }
            }
        }
    }
}
