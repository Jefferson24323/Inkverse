// INKVERSE (auditoria 50 + 57 + 64) - Monitoramento do
// anime, no padrao AniZen/Aniyomi: local tracker completo
// (status, nota e progresso) guardado no aparelho, e os
// trackers de fora sincronizando de verdade: AniList,
// MyAnimeList, Kitsu, Shikimori e Bangumi com o mesmo
// login do lado manga, e o Simkl com o client_id do app
// do proprio usuario e codigo PIN (AnimeTrackers.kt).
// Trakt, TMDB, Jellyfin e Discord abrem o site oficial
// por enquanto.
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
import androidx.compose.material3.OutlinedTextField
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
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.core.net.toUri
import eu.kanade.tachiyomi.data.track.anilist.AnilistApi
import eu.kanade.tachiyomi.data.track.bangumi.BangumiApi
import eu.kanade.tachiyomi.data.track.myanimelist.MyAnimeListApi
import eu.kanade.tachiyomi.data.track.shikimori.ShikimoriApi
import eu.kanade.tachiyomi.util.system.openInBrowser
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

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

    // INKVERSE pacote 230 (Etapa 5): todo o status
    // local ja guardado, pra tela Minhas listas
    // agrupar por lista sem tabela nova. Chave
    // status:<fonteId>|<url>; url pode ter |, entao
    // separa so no primeiro.
    // INKVERSE pacote 352: todas as notas
    // locais ja guardadas, so os valores
    // 1 a 10, pra distribuicao de notas
    // das estatisticas. Nenhuma url ou
    // titulo sai daqui.
    fun todasNotas(context: Context): List<Int> {
        return prefs(context).all.entries.mapNotNull { (chave, valor) ->
            if (!chave.startsWith("nota:")) {
                return@mapNotNull null
            }
            (valor as? Int)?.takeIf { it in 1..10 }
        }
    }

    fun todosStatus(
        context: Context,
    ): List<Triple<Long, String, String>> {
        return prefs(context).all.entries.mapNotNull { (chave, valor) ->
            if (!chave.startsWith("status:")) {
                return@mapNotNull null
            }
            val status = valor as? String ?: return@mapNotNull null
            if (status.isBlank()) return@mapNotNull null
            val resto = chave.removePrefix("status:")
            val fonteId = resto.substringBefore("|")
                .toLongOrNull() ?: return@mapNotNull null
            val url = resto.substringAfter("|", "")
            if (url.isBlank()) return@mapNotNull null
            Triple(fonteId, url, status)
        }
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
    var kitsuUsuario by remember { mutableStateOf("") }
    var kitsuSenha by remember { mutableStateOf("") }
    var simklClientId by remember {
        mutableStateOf(AnimeTrackers.simklClientId(context))
    }
    var simklPin by remember { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(text = stringResource(MR.strings.ink_monitoramento)) },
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
                    text = stringResource(MR.strings.ink_status_local_no_aparelho),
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
                    text = stringResource(MR.strings.ink_trackers_de_fora),
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary,
                )
                Text(
                    text = stringResource(MR.strings.ink_trackers_sincronizam_login_manga),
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
                AnimeTrackers.TODOS.forEach { servico ->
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
                        if (servico == AnimeTrackers.KITSU) {
                            Text(
                                text = stringResource(MR.strings.ink_entre_usuario_senha_kitsu),
                                style = MaterialTheme
                                    .typography.bodySmall,
                            )
                            Spacer(Modifier.height(6.dp))
                            OutlinedTextField(
                                value = kitsuUsuario,
                                onValueChange = {
                                    kitsuUsuario = it
                                },
                                label = {
                                    Text(stringResource(MR.strings.ink_usuario_do_kitsu))
                                },
                                singleLine = true,
                                modifier = Modifier.fillMaxWidth(),
                            )
                            Spacer(Modifier.height(6.dp))
                            OutlinedTextField(
                                value = kitsuSenha,
                                onValueChange = {
                                    kitsuSenha = it
                                },
                                label = { Text(stringResource(MR.strings.ink_senha)) },
                                singleLine = true,
                                visualTransformation =
                                PasswordVisualTransformation(),
                                modifier = Modifier.fillMaxWidth(),
                            )
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        aviso = "Entrando " +
                                            "no Kitsu..."
                                        escopo.launch {
                                            runCatching {
                                                AnimeTrackers
                                                    .entrarKitsu(
                                                        context,
                                                        kitsuUsuario,
                                                        kitsuSenha,
                                                    )
                                            }.onSuccess {
                                                kitsuSenha = ""
                                                aviso = "Logado " +
                                                    "no Kitsu."
                                                vinculos++
                                            }.onFailure { erro ->
                                                aviso =
                                                    "Nao deu pra " +
                                                    "entrar no " +
                                                    "Kitsu. " +
                                                    "Confira " +
                                                    "usuario e " +
                                                    "senha."
                                            }
                                        }
                                    }
                                    .padding(vertical = 8.dp),
                            ) {
                                Text(
                                    text = stringResource(MR.strings.ink_entrar_no_kitsu),
                                    modifier = Modifier.weight(1f),
                                )
                                Text(
                                    text = stringResource(MR.strings.ink_entrar),
                                    color = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        } else if (
                            servico == AnimeTrackers.SIMKL
                        ) {
                            Text(
                                text = stringResource(MR.strings.ink_simkl_pede_app_proprio),
                                style = MaterialTheme
                                    .typography.bodySmall,
                            )
                            Spacer(Modifier.height(6.dp))
                            OutlinedTextField(
                                value = simklClientId,
                                onValueChange = {
                                    simklClientId = it
                                },
                                label = {
                                    Text(stringResource(MR.strings.ink_client_id_do_simkl))
                                },
                                singleLine = true,
                                modifier = Modifier.fillMaxWidth(),
                            )
                            if (simklPin.isNotBlank()) {
                                Spacer(Modifier.height(6.dp))
                                Text(
                                    text = "Codigo: " +
                                        simklPin,
                                    fontWeight =
                                    FontWeight.Bold,
                                    style = MaterialTheme
                                        .typography.bodyLarge,
                                )
                            }
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        AnimeTrackers
                                            .salvarSimklClientId(
                                                context,
                                                simklClientId,
                                            )
                                        aviso = "Pedindo o " +
                                            "codigo PIN pro " +
                                            "Simkl..."
                                        escopo.launch {
                                            runCatching {
                                                AnimeTrackers
                                                    .pedirPinSimkl(
                                                        context,
                                                    )
                                            }.onSuccess { pin ->
                                                simklPin =
                                                    pin.codigo
                                                aviso = "Codigo " +
                                                    pin.codigo +
                                                    ": digite em " +
                                                    pin.url +
                                                    " e confirme. " +
                                                    "Esperando " +
                                                    "voce..."
                                                context
                                                    .openInBrowser(
                                                        pin.url,
                                                        forceDefaultBrowser =
                                                        true,
                                                    )
                                                var tentativas = 0
                                                val maxTentativas =
                                                    (
                                                        pin.expiraSegundos /
                                                            pin.intervaloSegundos
                                                        )
                                                        .coerceAtMost(
                                                            180,
                                                        )
                                                var entrou = false
                                                while (
                                                    !entrou &&
                                                    tentativas <
                                                    maxTentativas
                                                ) {
                                                    delay(
                                                        pin.intervaloSegundos *
                                                            1000L,
                                                    )
                                                    tentativas++
                                                    entrou =
                                                        runCatching {
                                                            AnimeTrackers
                                                                .verificarPinSimkl(
                                                                    context,
                                                                    pin.codigo,
                                                                )
                                                        }.getOrDefault(
                                                            false,
                                                        )
                                                }
                                                if (entrou) {
                                                    simklPin = ""
                                                    aviso =
                                                        "Logado " +
                                                        "no Simkl."
                                                    vinculos++
                                                } else {
                                                    aviso = "O " +
                                                        "codigo do " +
                                                        "Simkl " +
                                                        "expirou. " +
                                                        "Toque em " +
                                                        "Entrar pra " +
                                                        "gerar outro."
                                                }
                                            }.onFailure { erro ->
                                                aviso = erro.message
                                                    ?: "Nao deu " +
                                                    "pra pedir o " +
                                                    "codigo PIN."
                                            }
                                        }
                                    }
                                    .padding(vertical = 8.dp),
                            ) {
                                Text(
                                    text = stringResource(MR.strings.ink_entrar_com_codigo_pin),
                                    modifier = Modifier.weight(1f),
                                )
                                Text(
                                    text = stringResource(MR.strings.ink_entrar),
                                    color = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        } else {
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        val url = when (servico) {
                                            AnimeTrackers.ANILIST ->
                                                AnilistApi.authUrl()
                                            AnimeTrackers.MAL ->
                                                MyAnimeListApi
                                                    .authUrl()
                                            AnimeTrackers.SHIKIMORI ->
                                                ShikimoriApi
                                                    .authUrl()
                                            else ->
                                                BangumiApi.authUrl()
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
                                    text = stringResource(MR.strings.ink_entrar_na_sua_conta),
                                    modifier = Modifier.weight(1f),
                                )
                                Text(
                                    text = stringResource(MR.strings.ink_entrar),
                                    color = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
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
                                text = stringResource(MR.strings.ink_buscar_e_vincular),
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
                                text = stringResource(MR.strings.ink_sincronizar_agora),
                                modifier = Modifier.weight(1f),
                            )
                            Text(
                                text = stringResource(MR.strings.ink_enviar),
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
                                text = stringResource(MR.strings.ink_desvincular),
                                modifier = Modifier.weight(1f),
                            )
                        }
                    }
                }
                Spacer(Modifier.height(8.dp))
                AnimeMonitoramento.TRACKERS
                    .filter { (nome, _) ->
                        nome != "MyAnimeList" &&
                            nome != "AniList" &&
                            nome != "Kitsu" &&
                            nome != "Shikimori" &&
                            nome != "Bangumi" &&
                            nome != "Simkl"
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
                                text = stringResource(MR.strings.ink_abrir_site),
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
                    AnimeTrackers.TODOS.forEach { servico ->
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
                Text(text = stringResource(MR.strings.ink_salvar))
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text(text = stringResource(MR.strings.ink_cancelar))
            }
        },
    )
}
