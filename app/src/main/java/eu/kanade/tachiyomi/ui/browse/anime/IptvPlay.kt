// INKVERSE pacote 368 (referencias/Hikari):
// IPTV por lista cadastrada pela pessoa na
// Play. Comportamento inspirado no Hikari
// (GPLv3, so comportamento, codigo proprio;
// o player Media3 dele nao entra, MPV fica).
// Nenhuma lista vem embutida e nada e
// raspado de site especifico: a pessoa cola
// o endereco da lista dela (M3U), os canais
// sao lidos dela e o toque abre o canal no
// player de sempre. Lista e canais ficam so
// no aparelho.
package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Refresh
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.net.URI
import java.util.concurrent.TimeUnit

internal data class ListaIptv(
    val nome: String,
    val url: String,
)

internal data class CanalIptv(
    val nome: String,
    val logo: String?,
    val grupo: String?,
    val url: String,
)

private const val PREFS_IPTV = "inkverse_iptv"
private const val CHAVE_LISTAS_IPTV = "listas"
private const val MAX_BYTES_LISTA_IPTV = 5 * 1024 * 1024
private const val MAX_CANAIS_IPTV = 5000

private val clienteIptv: OkHttpClient by lazy {
    OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .build()
}

// So endereco http ou https com servidor de
// verdade entra, igual ao cadastro de loja:
// nada de arquivo local nem esquema estranho
// vindo da lista colada.
internal fun urlIptvValida(url: String): Boolean {
    val uri = runCatching { URI(url.trim()) }.getOrNull()
        ?: return false
    return (uri.scheme == "http" || uri.scheme == "https") &&
        !uri.host.isNullOrBlank()
}

internal fun listasIptvSalvas(context: Context): List<ListaIptv> {
    val bruto = context
        .getSharedPreferences(PREFS_IPTV, Context.MODE_PRIVATE)
        .getString(CHAVE_LISTAS_IPTV, null)
        ?: return emptyList()
    return runCatching {
        val arr = JSONArray(bruto)
        buildList {
            for (i in 0 until arr.length()) {
                val item = arr.optJSONObject(i) ?: continue
                val nome = item.optString("nome").trim()
                val url = item.optString("url").trim()
                if (nome.isNotBlank() && urlIptvValida(url)) {
                    add(ListaIptv(nome, url))
                }
            }
        }
    }.getOrDefault(emptyList())
}

internal fun salvarListasIptv(
    context: Context,
    listas: List<ListaIptv>,
) {
    val arr = JSONArray()
    listas.forEach { lista ->
        arr.put(
            JSONObject()
                .put("nome", lista.nome)
                .put("url", lista.url),
        )
    }
    context
        .getSharedPreferences(PREFS_IPTV, Context.MODE_PRIVATE)
        .edit()
        .putString(CHAVE_LISTAS_IPTV, arr.toString())
        .apply()
}

private fun atributoExtinf(linha: String, nome: String): String? {
    val marcador = nome + "=\""
    val inicio = linha.indexOf(marcador)
    if (inicio < 0) return null
    val resto = linha.substring(inicio + marcador.length)
    val fim = resto.indexOf('"')
    if (fim < 0) return null
    return resto.substring(0, fim).trim().ifBlank { null }
}

// Le a lista M3U que a pessoa cadastrou: nome,
// logo e grupo do #EXTINF e o endereco do
// canal na linha seguinte. Canal com endereco
// que nao e http/https fica de fora, e a
// leitura para no teto de canais.
internal fun lerCanaisIptv(texto: String): List<CanalIptv> {
    val canais = mutableListOf<CanalIptv>()
    var nome: String? = null
    var logo: String? = null
    var grupo: String? = null
    texto.lineSequence().forEach { linhaBruta ->
        if (canais.size >= MAX_CANAIS_IPTV) return@forEach
        val linha = linhaBruta.trim()
        when {
            linha.startsWith("#EXTINF") -> {
                nome = linha.substringAfterLast(',')
                    .trim()
                    .ifBlank { null }
                logo = atributoExtinf(linha, "tvg-logo")
                grupo = atributoExtinf(linha, "group-title")
            }
            linha.isBlank() || linha.startsWith("#") -> Unit
            else -> {
                if (urlIptvValida(linha)) {
                    canais += CanalIptv(
                        nome = nome ?: linha,
                        logo = logo?.takeIf { urlIptvValida(it) },
                        grupo = grupo,
                        url = linha,
                    )
                }
                nome = null
                logo = null
                grupo = null
            }
        }
    }
    return canais
}

internal suspend fun baixarCanaisIptv(
    lista: ListaIptv,
): List<CanalIptv> = withContext(Dispatchers.IO) {
    val pedido = Request.Builder()
        .url(lista.url)
        .header("Accept", "audio/x-mpegurl, text/plain, */*")
        .build()
    clienteIptv.newCall(pedido).execute().use { resposta ->
        if (!resposta.isSuccessful) {
            throw IllegalStateException(
                "HTTP " + resposta.code,
            )
        }
        val corpo = resposta.body
            ?: throw IllegalStateException("sem corpo")
        val bytes = corpo.byteStream().use { entrada ->
            val buffer = ByteArray(MAX_BYTES_LISTA_IPTV + 1)
            var lidos = 0
            while (lidos < buffer.size) {
                val n = entrada.read(
                    buffer,
                    lidos,
                    buffer.size - lidos,
                )
                if (n < 0) break
                lidos += n
            }
            if (lidos > MAX_BYTES_LISTA_IPTV) {
                throw IllegalStateException("lista grande demais")
            }
            buffer.copyOf(lidos)
        }
        lerCanaisIptv(String(bytes, Charsets.UTF_8))
    }
}

@Composable
internal fun SecaoIptvPlay() {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var listas by remember {
        mutableStateOf(listasIptvSalvas(context))
    }
    var aberta by remember { mutableStateOf<ListaIptv?>(null) }
    var canais by remember {
        mutableStateOf<List<CanalIptv>>(emptyList())
    }
    var carregando by remember { mutableStateOf(false) }
    var erro by remember { mutableStateOf<String?>(null) }
    var busca by remember { mutableStateOf("") }
    var adicionando by remember { mutableStateOf(false) }
    val textoErro = stringResource(MR.strings.ink_iptv_erro)
    val textoVazia = stringResource(MR.strings.ink_iptv_vazia)

    fun abrir(lista: ListaIptv) {
        aberta = lista
        canais = emptyList()
        erro = null
        carregando = true
        escopo.launch {
            runCatching { baixarCanaisIptv(lista) }
                .onSuccess { lidos ->
                    canais = lidos
                    if (lidos.isEmpty()) erro = textoVazia
                }
                .onFailure { falha ->
                    erro = textoErro + " (" +
                        (falha.message ?: "?") + ")"
                }
            carregando = false
        }
    }

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                text = stringResource(MR.strings.ink_iptv),
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.weight(1f),
            )
            IconButton(onClick = { adicionando = true }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Add,
                    contentDescription = stringResource(
                        MR.strings.ink_iptv_adicionar,
                    ),
                )
            }
            if (aberta != null) {
                IconButton(
                    onClick = { aberta?.let { abrir(it) } },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Refresh,
                        contentDescription = stringResource(
                            MR.strings.ink_iptv_atualizar,
                        ),
                    )
                }
            }
        }
        if (listas.isEmpty()) {
            Text(
                text = stringResource(MR.strings.ink_iptv_sem_lista),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        } else {
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.padding(vertical = 4.dp),
            ) {
                listas.forEach { lista ->
                    FilterChip(
                        selected = aberta == lista,
                        onClick = { abrir(lista) },
                        label = { Text(lista.nome) },
                    )
                }
            }
            aberta?.let { lista ->
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = lista.nome,
                        style = MaterialTheme.typography.bodyMedium,
                        color =
                        MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.weight(1f),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    IconButton(
                        onClick = {
                            listas = listas - lista
                            salvarListasIptv(context, listas)
                            aberta = null
                            canais = emptyList()
                            erro = null
                        },
                    ) {
                        Icon(
                            imageVector =
                            MaterialSymbols.Rounded.Delete,
                            contentDescription = stringResource(
                                MR.strings.ink_iptv_remover,
                            ),
                        )
                    }
                }
            }
        }
        if (carregando) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(vertical = 8.dp),
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(20.dp),
                )
                Spacer(Modifier.width(12.dp))
                Text(
                    text = stringResource(
                        MR.strings.ink_iptv_carregando,
                    ),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
        erro?.let { mensagem ->
            Text(
                text = mensagem,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(vertical = 4.dp),
            )
        }
        if (canais.isNotEmpty()) {
            OutlinedTextField(
                value = busca,
                onValueChange = { busca = it },
                label = {
                    Text(
                        stringResource(
                            MR.strings.ink_iptv_buscar_canal,
                        ),
                    )
                },
                singleLine = true,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp),
            )
            val visiveis = canais.filter { canal ->
                busca.isBlank() ||
                    canal.nome.contains(busca, ignoreCase = true) ||
                    (canal.grupo ?: "").contains(
                        busca,
                        ignoreCase = true,
                    )
            }
            Text(
                text = stringResource(
                    MR.strings.ink_iptv_canais,
                    visiveis.size,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            LazyColumn(
                modifier = Modifier
                    .fillMaxWidth()
                    .heightIn(max = 360.dp),
            ) {
                items(visiveis, key = { it.url + "|" + it.nome }) { canal ->
                    LinhaCanalIptv(canal) {
                        val intent = Intent(
                            context,
                            PlayerActivity::class.java,
                        ).apply {
                            putExtra(
                                PlayerActivity.EXTRA_URI,
                                canal.url,
                            )
                            putExtra(
                                PlayerActivity.EXTRA_TITULO,
                                canal.nome,
                            )
                        }
                        context.startActivity(intent)
                    }
                }
            }
        }
        Spacer(Modifier.height(8.dp))
    }

    if (adicionando) {
        var nome by remember { mutableStateOf("") }
        var url by remember { mutableStateOf("") }
        val urlOk = urlIptvValida(url)
        AlertDialog(
            onDismissRequest = { adicionando = false },
            title = {
                Text(
                    stringResource(MR.strings.ink_iptv_adicionar),
                )
            },
            text = {
                Column {
                    Text(
                        text = stringResource(
                            MR.strings.ink_iptv_adicionar_ajuda,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    Spacer(Modifier.height(12.dp))
                    OutlinedTextField(
                        value = nome,
                        onValueChange = { nome = it },
                        label = {
                            Text(
                                stringResource(
                                    MR.strings.ink_iptv_nome,
                                ),
                            )
                        },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Spacer(Modifier.height(8.dp))
                    OutlinedTextField(
                        value = url,
                        onValueChange = { url = it },
                        label = {
                            Text(
                                stringResource(
                                    MR.strings.ink_iptv_endereco,
                                ),
                            )
                        },
                        singleLine = true,
                        isError = url.isNotBlank() && !urlOk,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            },
            confirmButton = {
                TextButton(
                    enabled = nome.isNotBlank() && urlOk,
                    onClick = {
                        val nova = ListaIptv(
                            nome = nome.trim(),
                            url = url.trim(),
                        )
                        listas = listas
                            .filter { it.url != nova.url } + nova
                        salvarListasIptv(context, listas)
                        adicionando = false
                        abrir(nova)
                    },
                ) {
                    Text(
                        stringResource(MR.strings.ink_salvar),
                    )
                }
            },
            dismissButton = {
                TextButton(onClick = { adicionando = false }) {
                    Text(
                        stringResource(MR.strings.ink_cancelar),
                    )
                }
            },
        )
    }
}

@Composable
private fun LinhaCanalIptv(
    canal: CanalIptv,
    onAbrir: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onAbrir)
            .padding(vertical = 6.dp),
    ) {
        Box(
            modifier = Modifier
                .width(56.dp)
                .height(40.dp)
                .clip(
                    RoundedCornerShape(
                        LocalAppLayout.current.cantoCapa,
                    ),
                )
                .background(MaterialTheme.colorScheme.surfaceVariant),
            contentAlignment = Alignment.Center,
        ) {
            if (!canal.logo.isNullOrBlank()) {
                AsyncImage(
                    model = canal.logo,
                    contentDescription = canal.nome,
                    contentScale = ContentScale.Fit,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = canal.nome.take(1).uppercase(),
                    color =
                    MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = canal.nome,
                style = MaterialTheme.typography.bodyLarge,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            if (!canal.grupo.isNullOrBlank()) {
                Text(
                    text = canal.grupo,
                    style = MaterialTheme.typography.bodySmall,
                    color =
                    MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}
