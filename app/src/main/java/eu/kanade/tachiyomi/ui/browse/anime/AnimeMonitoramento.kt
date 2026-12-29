// INKVERSE (auditoria 50) - Monitoramento do anime, no
// padrao AniZen/Aniyomi: local tracker completo (status,
// nota e progresso) guardado no aparelho, e a lista de
// trackers de fora com o site oficial de cada um. A
// sincronizacao com AniList/MyAnimeList de verdade desde
// o pacote 57 (AnimeTrackers.kt, mesmo login do manga);
// os outros trackers abrem o site oficial por enquanto.
package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.net.toUri
import eu.kanade.tachiyomi.data.track.anilist.AnilistApi
import eu.kanade.tachiyomi.data.track.myanimelist.MyAnimeListApi
import eu.kanade.tachiyomi.util.system.openInBrowser
import kotlinx.coroutines.launch

object AnimeMonitoramento {

    val STATUS = listOf(
        "assistindo" to "Assistindo",
        "completado" to "Completado",
        "pausado" to "Pausado",
        "planejado" to "Planejado",
        "abandonado" to "Abandonado",
    )

    // Nome e site oficial de cada tracker dos prints.
    val TRACKERS = listOf(
        "MyAnimeList" to "https://myanimelist.net",
        "AniList" to "https://anilist.co",
        "Kitsu" to "https://kitsu.app",
        "Shikimori" to "https://shikimori.one",
        "Simkl" to "https://simkl.com",
        "Trakt" to "https://trakt.tv",
        "TMDB" to "https://www.themoviedb.org",
        "Bangumi" to "https://bangumi.tv",
        "Jellyfin" to "https://jellyfin.org",
        "Discord" to "https://discord.com",
    )

    private fun prefs(context: Context) =
        context.getSharedPreferences(
            "inkverse_monitoramento",
            Context.MODE_PRIVATE,
        )

    private fun chave(fonteId: Long, animeUrl: String): String {
        return fonteId.toString() + "|" + animeUrl
    }

    fun status(
        context: Context,
        fonteId: Long,
        animeUrl: String,
    ): String {
        return prefs(context)
            .getString("status:" + chave(fonteId, animeUrl), "")
            ?: ""
    }

    fun nota(
        context: Context,
        fonteId: Long,
        animeUrl: String,
    ): Int {
        return prefs(context)
            .getInt("nota:" + chave(fonteId, animeUrl), 0)
    }

    fun salvar(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        status: String,
        nota: Int,
    ) {
        prefs(context).edit()
            .putString("status:" + chave(fonteId, animeUrl), status)
            .putInt(
                "nota:" + chave(fonteId, animeUrl),
                nota.coerceIn(0, 10),
            )
            .apply()
    }
}

@Composable
fun DialogoMonitoramentoAnime(
    fonteId: Long,
    animeUrl: String,
    titulo: String,
    episodiosVistos: Int,
    episodiosTotal: Int,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    var status by remember {
        mutableStateOf(
            AnimeMonitoramento.status(context, fonteId, animeUrl),
        )
    }
    var nota by remember {
        mutableIntStateOf(
            AnimeMonitoramento.nota(context, fonteId, animeUrl),
        )
    }
    val escopo = rememberCoroutineScope()
    var aviso by remember { mutableStateOf("") }
    var buscando by remember { mutableStateOf("") }
    var resultados by remember {
        mutableStateOf<List<ResultadoTrackerAnime>>(emptyList())
    }
    var vinculos by remember { mutableStateOf(0) }
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(text = "Monitoramento") },
        text = {
            Column(
                modifier = Modifier
                    .heightIn(max = 520.dp)
                    .verticalScroll(rememberScrollState()),
            ) {
                Text(
                    text = titulo,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    text = "Progresso: $episodiosVistos de " +
                        "$episodiosTotal episódios vistos",
                    style = MaterialTheme.typography.bodyMedium,
                )
                Spacer(Modifier.height(12.dp))
                Text(
                    text = "Status (local, no aparelho)",
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary,
                )
                AnimeMonitoramento.STATUS.forEach { (valor, rotulo) ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { status = valor }
                            .padding(vertical = 8.dp),
                    ) {
                        Text(
                            text = if (status == valor) {
                                "● $rotulo"
                            } else {
                                "○ $rotulo"
                            },
                            style = MaterialTheme.typography.bodyLarge,
                        )
                    }
                }
                Spacer(Modifier.height(8.dp))
                Text(
                    text = "Sua nota: " +
                        if (nota == 0) "sem nota" else "$nota/10",
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary,
                )
                Row(modifier = Modifier.fillMaxWidth()) {
                    (0..10).forEach { valor ->
                        Text(
                            text = valor.toString(),
                            fontWeight = if (nota == valor) {
                                FontWeight.Bold
                            } else {
                                FontWeight.Normal
                            },
                            color = if (nota == valor) {
                                MaterialTheme.colorScheme.primary
                            } else {
                                MaterialTheme.colorScheme.onSurface
                            },
                            modifier = Modifier
                                .clickable { nota = valor }
                                .padding(horizontal = 6.dp, vertical = 8.dp),
                        )
                    }
                }
                Spacer(Modifier.height(12.dp))
                Text(
                    text = "Trackers de fora",
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary,
                )
                Text(
                    text = "AniList e MyAnimeList sincronizam " +
                        "de verdade: o login e o mesmo do " +
                        "lado manga. Os outros abrem o site " +
                        "oficial por enquanto.",
                    style = MaterialTheme.typography.bodySmall,
                )
                if (aviso.isNotBlank()) {
                    Spacer(Modifier.height(6.dp))
                    Text(
                        text = aviso,
                        style =
                        MaterialTheme.typography.bodySmall,
                        color =
                        MaterialTheme.colorScheme.primary,
                    )
                }
                // Forca reler os vinculos depois de vincular
                // ou desvincular.
                val releitura = vinculos
                listOf(
                    AnimeTrackers.ANILIST,
                    AnimeTrackers.MAL,
                ).forEach { servico ->
                    val nome = AnimeTrackers
                        .nomeServico(servico)
                    val logado = AnimeTrackers
                        .logado(context, servico)
                    val remoteId = if (releitura >= 0) {
                        AnimeTrackers.vinculo(
                            context,
                            servico,
                            fonteId,
                            animeUrl,
                        )
                    } else {
                        0L
                    }
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = nome,
                        fontWeight = FontWeight.Bold,
                        style =
                        MaterialTheme.typography.bodyLarge,
                    )
                    if (!logado) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    val url =
                                        if (
                                            servico ==
                                            AnimeTrackers.ANILIST
                                        ) {
                                            AnilistApi.authUrl()
                                        } else {
                                            MyAnimeListApi
                                                .authUrl()
                                        }
                                    context.openInBrowser(
                                        url,
                                        forceDefaultBrowser =
                                        true,
                                    )
                                    aviso = "Depois de logar " +
                                        "no navegador, volte " +
                                        "aqui e abra o " +
                                        "Monitoramento de novo."
                                }
                                .padding(vertical = 8.dp),
                        ) {
                            Text(
                                text = "Entrar na sua conta",
                                modifier = Modifier.weight(1f),
                            )
                            Text(
                                text = "Entrar",
                                color = MaterialTheme
                                    .colorScheme.primary,
                            )
                        }
                    } else if (remoteId <= 0L) {
                        val usuario = AnimeTrackers
                            .usuario(context, servico)
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    buscando = servico
                                    resultados = emptyList()
                                    aviso = "Buscando no " +
                                        nome + "..."
                                    escopo.launch {
                                        runCatching {
                                            AnimeTrackers.buscar(
                                                context,
                                                servico,
                                                titulo,
                                            )
                                        }.onSuccess { lista ->
                                            resultados = lista
                                            aviso = if (
                                                lista.isEmpty()
                                            ) {
                                                "Nada encontrado " +
                                                    "no " + nome +
                                                    " com esse " +
                                                    "titulo."
                                            } else {
                                                "Toque no " +
                                                    "resultado " +
                                                    "certo pra " +
                                                    "vincular:"
                                            }
                                        }.onFailure { erro ->
                                            aviso = erro.message
                                                ?: "Nao deu pra " +
                                                "buscar agora."
                                        }
                                    }
                                }
                                .padding(vertical = 8.dp),
                        ) {
                            Text(
                                text = "Logado" +
                                    if (usuario.isBlank()) {
                                        ""
                                    } else {
                                        " como " + usuario
                                    },
                                modifier = Modifier.weight(1f),
                            )
                            Text(
                                text = "Buscar e vincular",
                                color = MaterialTheme
                                    .colorScheme.primary,
                            )
                        }
                        if (buscando == servico) {
                            resultados.forEach { resultado ->
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clickable {
                                            escopo.launch {
                                                runCatching {
                                                    val remoto =
                                                        AnimeTrackers
                                                            .puxar(
                                                                context,
                                                                servico,
                                                                resultado
                                                                    .remoteId,
                                                            )
                                                    AnimeTrackers
                                                        .salvarVinculo(
                                                            context,
                                                            servico,
                                                            fonteId,
                                                            animeUrl,
                                                            resultado
                                                                .remoteId,
                                                            resultado
                                                                .titulo,
                                                        )
                                                    if (
                                                        remoto !=
                                                        null
                                                    ) {
                                                        status =
                                                            remoto
                                                                .status
                                                        nota =
                                                            remoto
                                                                .nota
                                                        AnimeMonitoramento
                                                            .salvar(
                                                                context,
                                                                fonteId,
                                                                animeUrl,
                                                                status,
                                                                nota,
                                                            )
                                                        aviso =
                                                            "Vinculado " +
                                                            "ao " +
                                                            nome +
                                                            ": puxei " +
                                                            "status, " +
                                                            "nota e " +
                                                            "progresso " +
                                                            "da sua " +
                                                            "conta (" +
                                                            remoto
                                                                .progresso +
                                                            " episodios)."
                                                    } else {
                                                        AnimeTrackers
                                                            .enviar(
                                                                context,
                                                                servico,
                                                                resultado
                                                                    .remoteId,
                                                                status
                                                                    .ifBlank {
                                                                        "assistindo"
                                                                    },
                                                                nota,
                                                                episodiosVistos,
                                                            )
                                                        aviso =
                                                            "Vinculado " +
                                                            "ao " +
                                                            nome +
                                                            " e ja " +
                                                            "mandei " +
                                                            "status, " +
                                                            "nota e " +
                                                            "progresso."
                                                    }
                                                    resultados =
                                                        emptyList()
                                                    buscando = ""
                                                    vinculos++
                                                }.onFailure { erro ->
                                                    aviso =
                                                        erro.message
                                                            ?: "Nao " +
                                                            "deu pra " +
                                                            "vincular " +
                                                            "agora."
                                                }
                                            }
                                        }
                                        .padding(
                                            start = 12.dp,
                                            top = 6.dp,
                                            bottom = 6.dp,
                                        ),
                                ) {
                                    Text(
                                        text = resultado.titulo +
                                            if (
                                                resultado
                                                    .totalEpisodios >
                                                0
                                            ) {
                                                " (" +
                                                    resultado
                                                        .totalEpisodios +
                                                    " episodios)"
                                            } else {
                                                ""
                                            },
                                        style = MaterialTheme
                                            .typography
                                            .bodyMedium,
                                    )
                                }
                            }
                        }
                    } else {
                        val tituloVinculo = AnimeTrackers
                            .vinculoTitulo(
                                context,
                                servico,
                                fonteId,
                                animeUrl,
                            )
                        Text(
                            text = "Vinculado: " +
                                tituloVinculo.ifBlank {
                                    "id " + remoteId
                                },
                            style =
                            MaterialTheme.typography
                                .bodyMedium,
                        )
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    escopo.launch {
                                        runCatching {
                                            AnimeMonitoramento
                                                .salvar(
                                                    context,
                                                    fonteId,
                                                    animeUrl,
                                                    status,
                                                    nota,
                                                )
                                            AnimeTrackers.enviar(
                                                context,
                                                servico,
                                                remoteId,
                                                status.ifBlank {
                                                    "assistindo"
                                                },
                                                nota,
                                                episodiosVistos,
                                            )
                                        }.onSuccess {
                                            aviso = "Sincronizado " +
                                                "com o " + nome +
                                                "."
                                        }.onFailure { erro ->
                                            aviso = erro.message
                                                ?: "Nao deu pra " +
                                                "sincronizar agora."
                                        }
                                    }
                                }
                                .padding(vertical = 8.dp),
                        ) {
                            Text(
                                text = "Sincronizar agora",
                                modifier = Modifier.weight(1f),
                            )
                            Text(
                                text = "Enviar",
                                color = MaterialTheme
                                    .colorScheme.primary,
                            )
                        }
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    AnimeTrackers
                                        .removerVinculo(
                                            context,
                                            servico,
                                            fonteId,
                                            animeUrl,
                                        )
                                    vinculos++
                                    aviso = "Desvinculado do " +
                                        nome + ". Nada foi " +
                                        "apagado na sua conta."
                                }
                                .padding(vertical = 8.dp),
                        ) {
                            Text(
                                text = "Desvincular",
                                modifier = Modifier.weight(1f),
                            )
                        }
                    }
                }
                Spacer(Modifier.height(8.dp))
                AnimeMonitoramento.TRACKERS
                    .filter { (nome, _) ->
                        nome != "MyAnimeList" &&
                            nome != "AniList"
                    }
                    .forEach { (nome, site) ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    runCatching {
                                        context.startActivity(
                                            Intent(
                                                Intent.ACTION_VIEW,
                                                site.toUri(),
                                            ),
                                        )
                                    }
                                }
                                .padding(vertical = 8.dp),
                        ) {
                            Text(
                                text = nome,
                                style = MaterialTheme
                                    .typography.bodyLarge,
                                modifier = Modifier.weight(1f),
                            )
                            Text(
                                text = "Abrir site",
                                color = MaterialTheme
                                    .colorScheme.primary,
                            )
                        }
                    }
            }
        },
        confirmButton = {
            TextButton(
                onClick = {
                    AnimeMonitoramento.salvar(
                        context,
                        fonteId,
                        animeUrl,
                        status,
                        nota,
                    )
                    // INKVERSE (auditoria 57): salvar aqui
                    // tambem manda pros trackers vinculados.
                    listOf(
                        AnimeTrackers.ANILIST,
                        AnimeTrackers.MAL,
                    ).forEach { servico ->
                        val remoteId = AnimeTrackers.vinculo(
                            context,
                            servico,
                            fonteId,
                            animeUrl,
                        )
                        if (
                            remoteId > 0L &&
                            AnimeTrackers.logado(
                                context,
                                servico,
                            )
                        ) {
                            escopo.launch {
                                runCatching {
                                    AnimeTrackers.enviar(
                                        context,
                                        servico,
                                        remoteId,
                                        status.ifBlank {
                                            "assistindo"
                                        },
                                        nota,
                                        episodiosVistos,
                                    )
                                }
                            }
                        }
                    }
                    onFechar()
                },
            ) {
                Text(text = "Salvar")
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text(text = "Cancelar")
            }
        },
    )
}
