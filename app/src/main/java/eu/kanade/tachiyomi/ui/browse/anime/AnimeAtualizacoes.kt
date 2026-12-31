package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.CalendarMonth
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.KeyboardArrowLeft
import mihon.icons.materialsymbols.rounded.Notifications
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Schedule
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.text.SimpleDateFormat
import java.util.Collections
import java.util.Date
import java.util.Locale
import java.util.concurrent.atomic.AtomicInteger

// INKVERSE auditoria 26: atualizar a biblioteca de animes e a
// tela Atualizações, no padrão do manga/Aniyomi. So manual: nada
// roda sozinho. A biblioteca pode ter dezenas de milhares de
// animes, entao toda atualizacao tem limite escolhido pela
// pessoa, progresso visivel e botao de cancelar.

data class EstadoAtualizacaoAnimes(
    val rodando: Boolean = false,
    val feitos: Int = 0,
    val total: Int = 0,
    val novos: Int = 0,
    val puladosSemFonte: Int = 0,
    val erros: List<String> = emptyList(),
    val mensagemFinal: String? = null,
)

object AnimeAtualizador {

    private val fluxoEstado = MutableStateFlow(EstadoAtualizacaoAnimes())
    val estado: StateFlow<EstadoAtualizacaoAnimes> = fluxoEstado

    private val escopo = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private var tarefa: Job? = null

    fun iniciar(context: Context, somenteAssistindo: Boolean, limite: Int) {
        if (fluxoEstado.value.rodando) return
        val contextoApp = context.applicationContext
        tarefa = escopo.launch {
            executar(contextoApp, somenteAssistindo, limite)
        }
    }

    fun cancelar() {
        tarefa?.cancel()
    }

    fun limparMensagem() {
        if (!fluxoEstado.value.rodando) {
            fluxoEstado.value = EstadoAtualizacaoAnimes()
        }
    }

    private suspend fun executar(
        context: Context,
        somenteAssistindo: Boolean,
        limite: Int,
    ) {
        fluxoEstado.value = EstadoAtualizacaoAnimes(rodando = true)
        val feitos = AtomicInteger(0)
        val novos = AtomicInteger(0)
        val pulados = AtomicInteger(0)
        val erros = Collections.synchronizedList(mutableListOf<String>())
        var total = 0

        fun publicar(mensagemFinal: String? = null, rodando: Boolean = true) {
            fluxoEstado.value = EstadoAtualizacaoAnimes(
                rodando = rodando,
                feitos = feitos.get(),
                total = total,
                novos = novos.get(),
                puladosSemFonte = pulados.get(),
                erros = synchronized(erros) { erros.toList() },
                mensagemFinal = mensagemFinal,
            )
        }

        try {
            AnimeFontes.carregar(context)
            var biblioteca = AnimeBanco.biblioteca(context)
            biblioteca = if (somenteAssistindo) {
                biblioteca
                    .filter { it.assistidos > 0 || it.emProgresso }
                    .sortedByDescending { it.vistoPorUltimo }
            } else {
                biblioteca.sortedByDescending { it.ultimoEpisodioEm }
            }
            val selecionados = biblioteca.take(limite.coerceIn(1, 5000))
            total = selecionados.size
            publicar()
            if (selecionados.isEmpty()) {
                publicar(
                    mensagemFinal = "Nenhum anime pra verificar com " +
                        "essa escolha.",
                    rodando = false,
                )
                return
            }
            // No maximo 3 fontes ao mesmo tempo e um anime por vez
            // dentro da mesma fonte, pra não martelar o site dela.
            val permissoes = Semaphore(3)
            coroutineScope {
                selecionados.groupBy { it.fonteId }.entries.map { entrada ->
                    async {
                        permissoes.withPermit {
                            val carregada = AnimeFontes.fonte(entrada.key)
                            if (carregada == null) {
                                pulados.addAndGet(entrada.value.size)
                                feitos.addAndGet(entrada.value.size)
                                publicar()
                                return@withPermit
                            }
                            var falhas = 0
                            var primeiroErro: String? = null
                            for (anime in entrada.value) {
                                ensureActive()
                                try {
                                    val achados = atualizarUm(
                                        context,
                                        carregada,
                                        anime,
                                    )
                                    novos.addAndGet(achados)
                                } catch (e: CancellationException) {
                                    throw e
                                } catch (e: Throwable) {
                                    falhas++
                                    if (primeiroErro == null) {
                                        primeiroErro = mensagemErroFonte(e)
                                    }
                                }
                                feitos.incrementAndGet()
                                publicar()
                            }
                            if (falhas > 0) {
                                erros.add(
                                    carregada.nome + ": " + falhas +
                                        " anime(s) não atualizaram. " +
                                        (primeiroErro ?: ""),
                                )
                                publicar()
                            }
                        }
                    }
                }.awaitAll()
            }
            val resumo = buildString {
                append("Atualização terminada: ")
                append(feitos.get())
                append(" anime(s) verificados, ")
                append(novos.get())
                append(" episódio(s) novo(s).")
                if (pulados.get() > 0) {
                    append(" ")
                    append(pulados.get())
                    append(
                        " pulado(s) porque a fonte não está " +
                            "instalada/carregada.",
                    )
                }
                if (novos.get() > 0) {
                    append(" Veja em Atualizações.")
                }
            }
            publicar(mensagemFinal = resumo, rodando = false)
        } catch (e: CancellationException) {
            publicar(
                mensagemFinal = "Atualização cancelada. O que já " +
                    "tinha sido encontrado ficou salvo.",
                rodando = false,
            )
        } catch (e: Throwable) {
            publicar(
                mensagemFinal = "Não consegui atualizar a " +
                    "biblioteca agora. Tente de novo.",
                rodando = false,
            )
        }
    }

    // Devolve quantos episódios novos entraram pra este anime.
    private suspend fun atualizarUm(
        context: Context,
        carregada: FonteAnimeCarregada,
        anime: AnimeSalvo,
    ): Int {
        val existentes = AnimeBanco.episodiosSalvos(context, anime.id)
        val base = SAnime.create().apply {
            url = anime.url
            title = anime.titulo
            thumbnail_url = anime.capa
        }
        val resultado = chamarFonte {
            withContext(Dispatchers.IO) {
                carregada.fonte.getAnimeEpisodeUpdate(
                    anime = base,
                    episodes = emptyList(),
                    fetchDetails = false,
                    fetchEpisodes = true,
                )
            }
        }
        val episódios = sanitizarEpisodios(resultado.episodes)
        if (episódios.isEmpty()) return 0
        AnimeBanco.sincronizarEpisodios(context, anime.id, episódios)
        // Primeira vez que este anime tem episódios salvos: so
        // cria a base. Sem isso, a primeira atualizacao marcaria
        // a biblioteca restaurada inteira como novidade.
        if (existentes.isEmpty()) return 0
        val novosEpisodios = episódios.filter { it.url !in existentes }
        if (novosEpisodios.isEmpty()) return 0
        val salvos = AnimeBanco.episodiosSalvos(context, anime.id)
        val ids = novosEpisodios.mapNotNull { salvos[it.url]?.id }
        AnimeBanco.registrarAtualizacoes(
            context,
            ids,
            System.currentTimeMillis(),
        )
        return ids.size
    }
}

@Composable
fun BannerAtualizacaoAnimes() {
    val estado by AnimeAtualizador.estado.collectAsState()
    if (!estado.rodando && estado.mensagemFinal == null) return
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
            .padding(12.dp),
    ) {
        if (estado.rodando) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = "Atualizando biblioteca... " + estado.feitos +
                        " de " + estado.total + " • " + estado.novos +
                        " novo(s)",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.weight(1f),
                )
                TextButton(onClick = { AnimeAtualizador.cancelar() }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            }
            Spacer(Modifier.height(8.dp))
            LinearProgressIndicator(
                progress = {
                    if (estado.total > 0) {
                        estado.feitos.toFloat() / estado.total.toFloat()
                    } else {
                        0f
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            )
        } else {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = estado.mensagemFinal ?: "",
                    style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier.weight(1f),
                )
                IconButton(
                    onClick = { AnimeAtualizador.limparMensagem() },
                ) {
                    Icon(
                        MaterialSymbols.Rounded.Close,
                        contentDescription = stringResource(MR.strings.ink_fechar_aviso),
                    )
                }
            }
            estado.erros.take(5).forEach { erro ->
                Spacer(Modifier.height(4.dp))
                Text(
                    text = erro,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
            }
        }
    }
}

@Composable
fun DialogoAtualizarBibliotecaAnimes(
    totalBiblioteca: Int,
    totalAssistindo: Int,
    onFechar: () -> Unit,
    onConfirmar: (somenteAssistindo: Boolean, limite: Int) -> Unit,
) {
    var somenteAssistindo by remember { mutableStateOf(true) }
    var limite by remember { mutableIntStateOf(100) }
    val disponiveis = if (somenteAssistindo) {
        totalAssistindo
    } else {
        totalBiblioteca
    }
    val verificados = minOf(limite, disponiveis)
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_atualizar_biblioteca)) },
        text = {
            Column {
                Text(
                    text = stringResource(MR.strings.ink_buscar_episodios_novos_nas_fontes),
                    style = MaterialTheme.typography.bodyMedium,
                )
                Spacer(Modifier.height(12.dp))
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(
                        selected = somenteAssistindo,
                        onClick = { somenteAssistindo = true },
                        label = { Text(stringResource(MR.strings.ink_que_estou_assistindo)) },
                    )
                    FilterChip(
                        selected = !somenteAssistindo,
                        onClick = { somenteAssistindo = false },
                        label = { Text(stringResource(MR.strings.ink_biblioteca_toda)) },
                    )
                }
                Spacer(Modifier.height(12.dp))
                Text(
                    text = stringResource(MR.strings.ink_limite_desta_vez),
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                )
                Spacer(Modifier.height(8.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf(50, 100, 200, 500).forEach { opcao ->
                        FilterChip(
                            selected = limite == opcao,
                            onClick = { limite = opcao },
                            label = { Text(opcao.toString()) },
                        )
                    }
                }
                Spacer(Modifier.height(12.dp))
                Text(
                    text = when {
                        disponiveis == 0 && somenteAssistindo ->
                            stringResource(MR.strings.ink_voce_ainda_nao_comecou_nenhum)
                        disponiveis == 0 ->
                            stringResource(MR.strings.ink_sua_biblioteca_de_animes_esta)
                        somenteAssistindo ->
                            "Vão ser verificados " + verificados +
                                " de " + disponiveis + " animes que " +
                                "você já começou, os vistos mais " +
                                "recentemente primeiro."
                        else ->
                            "Sua biblioteca tem " + totalBiblioteca +
                                " animes. Vão ser verificados so " +
                                verificados + " desta vez (episódio " +
                                "mais recente primeiro), pra não " +
                                "travar o aparelho nem demorar horas."
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = stringResource(MR.strings.ink_anime_cuja_fonte_nao_esta),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        },
        confirmButton = {
            TextButton(
                onClick = { onConfirmar(somenteAssistindo, limite) },
                enabled = verificados > 0,
            ) {
                Text(stringResource(MR.strings.ink_atualizar_agora))
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text(stringResource(MR.strings.ink_agora_nao))
            }
        },
    )
}

@Composable
fun HistoricoEAtualizacoesAnimes() {
    var aba by remember { mutableIntStateOf(0) }
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp, vertical = 8.dp),
        ) {
            if (principal) {
                // INKVERSE pacote 183: chips com icone,
                // selecionado em gradiente, igual ao print.
                ChipHistoricoAnime(
                    texto = stringResource(MR.strings.ink_historico),
                    icone = MaterialSymbols.Rounded.Schedule,
                    ativo = aba == 0,
                    onClick = { aba = 0 },
                )
                ChipHistoricoAnime(
                    texto = stringResource(
                        MR.strings.ink_atualizacoes,
                    ),
                    icone = MaterialSymbols.Rounded.Notifications,
                    ativo = aba == 1,
                    onClick = { aba = 1 },
                )
                ChipHistoricoAnime(
                    texto = stringResource(
                        MR.strings.ink_calendario_de_lancamentos,
                    ),
                    icone = MaterialSymbols.Rounded.CalendarMonth,
                    ativo = aba == 2,
                    onClick = { aba = 2 },
                )
            } else {
                FilterChip(
                    selected = aba == 0,
                    onClick = { aba = 0 },
                    label = {
                        Text(stringResource(MR.strings.ink_historico))
                    },
                )
                FilterChip(
                    selected = aba == 1,
                    onClick = { aba = 1 },
                    label = {
                        Text(
                            stringResource(MR.strings.ink_atualizacoes),
                        )
                    },
                )
                FilterChip(
                    selected = aba == 2,
                    onClick = { aba = 2 },
                    label = {
                        Text(
                            stringResource(
                                MR.strings
                                    .ink_calendario_de_lancamentos,
                            ),
                        )
                    },
                )
            }
        }
        Box(modifier = Modifier.weight(1f)) {
            when (aba) {
                0 -> HistoricoAnimesContent()
                1 -> AtualizacoesAnimesContent()
                else -> CalendarioLancamentosContent()
            }
        }
    }
}

// INKVERSE pacote 183: chip do historico de animes no
// layout principal, selecionado em gradiente roxo/ciano.
@Composable
internal fun ChipHistoricoAnime(
    texto: String,
    icone: ImageVector,
    ativo: Boolean,
    onClick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .clip(CircleShape)
            .then(
                if (ativo) {
                    Modifier.background(
                        brush = Brush.horizontalGradient(
                            listOf(
                                Color(0xFF7C3AED),
                                Color(0xFF06B6D4),
                            ),
                        ),
                    )
                } else {
                    Modifier.background(
                        MaterialTheme.colorScheme
                            .surfaceContainerHigh,
                    )
                },
            )
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 9.dp),
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = icone,
                contentDescription = null,
                modifier = Modifier.size(17.dp),
                tint = if (ativo) {
                    Color.White
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
            )
            Text(
                text = texto,
                style = MaterialTheme.typography.labelLarge,
                fontWeight = if (ativo) {
                    FontWeight.Bold
                } else {
                    FontWeight.Normal
                },
                color = if (ativo) {
                    Color.White
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
                maxLines = 1,
            )
        }
    }
}

@Composable
fun AtualizacoesAnimesContent(onVoltar: (() -> Unit)? = null) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    val estado by AnimeAtualizador.estado.collectAsState()
    var atualizações by remember {
        mutableStateOf<List<AtualizacaoAnimeSalva>>(emptyList())
    }
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }
    var mostrarDialogo by remember { mutableStateOf(false) }
    var totalBiblioteca by remember { mutableIntStateOf(0) }
    var totalAssistindo by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar, estado.rodando) {
        atualizações = runCatching { AnimeBanco.atualizações(context) }
            .getOrDefault(emptyList())
        carregou = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (mostrarDialogo) {
        DialogoAtualizarBibliotecaAnimes(
            totalBiblioteca = totalBiblioteca,
            totalAssistindo = totalAssistindo,
            onFechar = { mostrarDialogo = false },
            onConfirmar = { somenteAssistindo, limite ->
                mostrarDialogo = false
                AnimeAtualizador.iniciar(
                    context,
                    somenteAssistindo,
                    limite,
                )
            },
        )
    }

    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 8.dp, end = 4.dp, top = 8.dp),
        ) {
            if (onVoltar != null) {
                IconButton(onClick = onVoltar) {
                    Icon(
                        MaterialSymbols.Rounded.KeyboardArrowLeft,
                        contentDescription = stringResource(MR.strings.ink_voltar_pra_biblioteca),
                    )
                }
            }
            Text(
                text = stringResource(MR.strings.ink_atualizacoes),
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(start = 8.dp),
            )
            Spacer(Modifier.weight(1f))
            if (atualizações.isNotEmpty()) {
                TextButton(
                    onClick = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.limparAtualizacoes(context)
                            }
                            recarregar++
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_limpar_tudo))
                }
            }
            IconButton(
                onClick = {
                    escopo.launch {
                        val biblioteca = runCatching {
                            AnimeBanco.biblioteca(context)
                        }.getOrDefault(emptyList())
                        totalBiblioteca = biblioteca.size
                        totalAssistindo = biblioteca.count {
                            it.assistidos > 0 || it.emProgresso
                        }
                        mostrarDialogo = true
                    }
                },
            ) {
                Icon(
                    MaterialSymbols.Rounded.Refresh,
                    contentDescription = stringResource(MR.strings.ink_atualizar_biblioteca),
                )
            }
        }
        BannerAtualizacaoAnimes()
        if (carregou && atualizações.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = stringResource(MR.strings.ink_nenhum_episodio_novo_por_aqui),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else {
            LazyColumn(
                contentPadding = PaddingValues(12.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.fillMaxSize(),
            ) {
                items(atualizações, key = { it.episodioId }) { item ->
                    LinhaAtualizacaoAnime(
                        item = item,
                        onAbrir = {
                            AnimeFontes.lembrarAnime(
                                item.fonteId,
                                SAnime.create().apply {
                                    url = item.animeUrl
                                    title = item.animeTitulo
                                    thumbnail_url = item.capa
                                },
                            )
                            navigator.push(
                                AnimeDetailsRoute(
                                    item.fonteId,
                                    item.animeUrl,
                                ),
                            )
                        },
                        onMarcarVisto = {
                            escopo.launch {
                                runCatching {
                                    AnimeBanco.marcarAssistido(
                                        context,
                                        item.episodioId,
                                        true,
                                    )
                                    AnimeBanco.removerAtualizacao(
                                        context,
                                        item.episodioId,
                                    )
                                }
                                recarregar++
                            }
                        },
                        onRemover = {
                            escopo.launch {
                                runCatching {
                                    AnimeBanco.removerAtualizacao(
                                        context,
                                        item.episodioId,
                                    )
                                }
                                recarregar++
                            }
                        },
                    )
                }
            }
        }
    }
}

@Composable
private fun LinhaAtualizacaoAnime(
    item: AtualizacaoAnimeSalva,
    onAbrir: () -> Unit,
    onMarcarVisto: () -> Unit,
    onRemover: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
            .clickable(onClick = onAbrir)
            .padding(10.dp),
    ) {
        Box(
            modifier = Modifier
                .size(width = 52.dp, height = 76.dp)
                .clip(RoundedCornerShape(10.dp))
                .background(MaterialTheme.colorScheme.surfaceVariant),
            contentAlignment = Alignment.Center,
        ) {
            if (!item.capa.isNullOrBlank()) {
                AsyncImage(
                    model = item.capa,
                    contentDescription = item.animeTitulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = item.animeTitulo.take(1).uppercase(),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = TraducaoAutomatica.textoTraduzido(item.animeTitulo),
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = item.episodioNome.ifBlank { stringResource(MR.strings.ink_episodio_novo) },
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.primary,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = "Encontrado em " +
                    formatarQuandoAtualizacao(item.encontradoEm),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        IconButton(onClick = onMarcarVisto) {
            Icon(
                MaterialSymbols.Rounded.Check,
                contentDescription = stringResource(MR.strings.ink_marcar_como_assistido),
                tint = MaterialTheme.colorScheme.primary,
            )
        }
        IconButton(onClick = onRemover) {
            Icon(
                MaterialSymbols.Rounded.Delete,
                contentDescription = stringResource(MR.strings.ink_tirar_das_atualizacoes),
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

private fun formatarQuandoAtualizacao(millis: Long): String =
    SimpleDateFormat("dd/MM/yyyy HH:mm", Locale("pt", "BR"))
        .format(Date(millis))
