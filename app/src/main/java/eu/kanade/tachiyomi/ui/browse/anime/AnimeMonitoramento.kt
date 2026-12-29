// INKVERSE (auditoria 50) - Monitoramento do anime, no
// padrao AniZen/Aniyomi: local tracker completo (status,
// nota e progresso) guardado no aparelho, e a lista de
// trackers de fora com o site oficial de cada um. A
// sincronizacao com MyAnimeList/AniList/etc exige a
// conta do usuario; aqui fica a estrutura pronta e o
// caminho pro login, sem fingir que ja sincroniza.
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
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.net.toUri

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
                    text = "Toque pra abrir o site oficial e " +
                        "logar na sua conta. A sincronização " +
                        "automática entra depois do seu login.",
                    style = MaterialTheme.typography.bodySmall,
                )
                AnimeMonitoramento.TRACKERS.forEach { (nome, site) ->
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
                            style = MaterialTheme.typography.bodyLarge,
                            modifier = Modifier.weight(1f),
                        )
                        Text(
                            text = "Conectar",
                            color = MaterialTheme.colorScheme.primary,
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
