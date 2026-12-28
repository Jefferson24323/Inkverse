#!/usr/bin/env python3
# INKVERSE - pacote-auditoria-26-atualizar-biblioteca-anime
#
# Atualizar biblioteca de animes + tela Atualizações, igual ao
# manga/Aniyomi (Apache 2.0, ideia adaptada com codigo proprio):
#
# 1. Biblioteca -> Animes -> menu de três pontos ganha
#    "Atualizar biblioteca" e "Ver atualizações". Antes de rodar,
#    um dialogo em português deixa escolher: so os animes que ele
#    já começou a assistir (padrão) ou a biblioteca toda, e o
#    limite desta vez (50/100/200/500). A biblioteca dele tem
#    ~94 mil animes restaurados: nada roda sozinho, nada atualiza
#    tudo sem limite travando o aparelho, e o aviso diz quantos
#    vao ser verificados de quantos.
# 2. Motor (arquivo novo AnimeAtualizacoes.kt): no maximo 3 fontes
#    ao mesmo tempo, um anime por vez dentro da mesma fonte,
#    timeout de 60s por anime (padrão chamarFonte do pacote 1),
#    progresso visivel (feitos/total, novos achados) com botao
#    Cancelar, fonte não instalada pula com aviso contado, erro
#    de uma fonte não derruba as outras e aparece em português
#    agrupado por fonte no fim.
# 3. Episódio novo e gravado no banco pelo upsert que já existia
#    (assistido/posição preservados; o selo de não assistidos da
#    biblioteca atualiza sozinho). Anime que ainda não tinha
#    nenhum episódio salvo so cria a base, sem virar "novidade"
#    em massa. Os novos de verdade entram na tabela nova
#    anime_episode_update (quando foram encontrados).
# 4. Tela Atualizações: lista os episódios novos (anime,
#    episódio, quando foi encontrado), tocar abre os detalhes do
#    anime, visto marca assistido e tira da lista, lixeira so
#    tira da lista, "Limpar tudo" esvazia. Fica em Biblioteca ->
#    Animes -> menu -> Ver atualizações e tambem em Histórico ->
#    Animes -> Atualizações, com a barra Mangas | Animes igual.
# 5. Sem atualizacao automatica agendada: so manual, quando ele
#    pedir. Automatica com WorkManager fica pra depois, se ele
#    quiser (risco de rodar em 94 mil sem ele ver).
#
# Migracao: a tabela nova entra na migração mais alta que existir
# na hora de aplicar (a do pacote 25, se ele criar uma) ou numa
# 24.sqm nova se não houver nenhuma depois da 23. Não depende das
# categorias do pacote 25 nem conflita com elas.
#
# Aplicar DEPOIS do pacote 25. Idempotente e de estado
# parcialmente aplicado: rodar de novo não duplica nem quebra.
# Lado manga intocado.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime"

ARQUIVOS = {
    "biblioteca": ANIME + "/AnimeBiblioteca.kt",
    "banco": ANIME + "/AnimeBanco.kt",
    "historico": ANIME + "/AnimeHistorico.kt",
    "sq": "data/src/main/sqldelight/tachiyomi/data/anime.sq",
}

textos = {}
for chave, caminho in ARQUIVOS.items():
    alvo = RAIZ / caminho
    if not alvo.exists():
        print(caminho, "não encontrado; rode na raiz do repositorio.")
        sys.exit(1)
    textos[chave] = alvo.read_text(encoding="utf-8")

originais = dict(textos)
faltando = []


def trocar(chave, antigo, novo, rotulo):
    if novo in textos[chave]:
        print("já aplicado:", rotulo)
        return
    if antigo not in textos[chave]:
        print("FALHOU, trecho não encontrado:", rotulo)
        faltando.append(rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo, 1)
    print("aplicado:", rotulo)


# ------------------------------------------------------------------
# Arquivo novo: motor de atualizacao + dialogo + tela Atualizações
# ------------------------------------------------------------------
CONTEUDO_ATUALIZACOES = '''package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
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
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.KeyboardArrowLeft
import mihon.icons.materialsymbols.rounded.Refresh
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
                    Text("Cancelar")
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
                        contentDescription = "Fechar aviso",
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
        title = { Text("Atualizar biblioteca") },
        text = {
            Column {
                Text(
                    text = "Buscar episódios novos nas fontes dos " +
                        "animes salvos.",
                    style = MaterialTheme.typography.bodyMedium,
                )
                Spacer(Modifier.height(12.dp))
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(
                        selected = somenteAssistindo,
                        onClick = { somenteAssistindo = true },
                        label = { Text("Que estou assistindo") },
                    )
                    FilterChip(
                        selected = !somenteAssistindo,
                        onClick = { somenteAssistindo = false },
                        label = { Text("Biblioteca toda") },
                    )
                }
                Spacer(Modifier.height(12.dp))
                Text(
                    text = "Limite desta vez",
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
                            "Você ainda não começou nenhum anime da " +
                                "biblioteca. Escolha Biblioteca toda " +
                                "ou assista um episódio primeiro."
                        disponiveis == 0 ->
                            "Sua biblioteca de animes está vazia."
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
                    text = "Anime cuja fonte não está instalada e " +
                        "pulado com aviso. Da pra cancelar no meio; " +
                        "o que já foi encontrado fica salvo.",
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
                Text("Atualizar agora")
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text("Agora não")
            }
        },
    )
}

@Composable
fun HistoricoEAtualizacoesAnimes() {
    var aba by remember { mutableIntStateOf(0) }
    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
        ) {
            FilterChip(
                selected = aba == 0,
                onClick = { aba = 0 },
                label = { Text("Histórico") },
            )
            FilterChip(
                selected = aba == 1,
                onClick = { aba = 1 },
                label = { Text("Atualizações") },
            )
        }
        Box(modifier = Modifier.weight(1f)) {
            if (aba == 0) {
                HistoricoAnimesContent()
            } else {
                AtualizacoesAnimesContent()
            }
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
                        contentDescription = "Voltar pra biblioteca",
                    )
                }
            }
            Text(
                text = "Atualizações",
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
                    Text("Limpar tudo")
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
                    contentDescription = "Atualizar biblioteca",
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
                    text = "Nenhum episódio novo por aqui ainda.\\n\\n" +
                        "Toque no ícone de atualizar acima (ou em " +
                        "Biblioteca -> Animes -> menu -> Atualizar " +
                        "biblioteca) pra buscar episódios novos.",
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
                text = item.episodioNome.ifBlank { "Episódio novo" },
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
                contentDescription = "Marcar como assistido",
                tint = MaterialTheme.colorScheme.primary,
            )
        }
        IconButton(onClick = onRemover) {
            Icon(
                MaterialSymbols.Rounded.Delete,
                contentDescription = "Tirar das atualizações",
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

private fun formatarQuandoAtualizacao(millis: Long): String =
    SimpleDateFormat("dd/MM/yyyy HH:mm", Locale("pt", "BR"))
        .format(Date(millis))
'''


# ------------------------------------------------------------------
# Banco: tipo da atualizacao + funcoes novas no AnimeBanco
# ------------------------------------------------------------------
trocar(
    "banco",
    """object AnimeBanco {
""",
    """data class AtualizacaoAnimeSalva(
    val animeId: Long,
    val fonteId: Long,
    val animeUrl: String,
    val animeTitulo: String,
    val capa: String?,
    val episodioId: Long,
    val episodioUrl: String,
    val episodioNome: String,
    val episodioNumero: Double,
    val encontradoEm: Long,
)

object AnimeBanco {
""",
    "banco: tipo AtualizacaoAnimeSalva",
)

trocar(
    "banco",
    """    suspend fun removerHistorico(context: Context, animeId: Long) {
""",
    """    // Grava os episódios vindos da fonte sem tocar nos dados do
    // anime (titulo, estado, favorito): so episódio, preservando
    // assistido e posição pelo upsert que já existia.
    suspend fun sincronizarEpisodios(
        context: Context,
        animeId: Long,
        episódios: List<SEpisode>,
    ) {
        val queries = banco(context).animeQueries
        episódios.forEach { episódio ->
            queries.upsertAnimeEpisode(
                animeId = animeId,
                url = episódio.url,
                name = episódio.name,
                episodeNumber = episódio.episode_number.toDouble(),
                scanlator = episódio.scanlator,
                summary = episódio.summary,
                previewUrl = episódio.preview_url,
                dateUpload = episódio.date_upload,
            )
        }
        queries.updateAnimeLastUpdate(
            lastUpdate = System.currentTimeMillis(),
            id = animeId,
        )
    }

    // Marca episódios como novidade encontrada agora. Se já
    // estavam na lista, a data da primeira vez fica.
    suspend fun registrarAtualizacoes(
        context: Context,
        episodioIds: List<Long>,
        encontradoEm: Long,
    ) {
        val queries = banco(context).animeQueries
        episodioIds.forEach { episodioId ->
            queries.insertAnimeEpisodeUpdate(
                episodeId = episodioId,
                foundAt = encontradoEm,
            )
        }
    }

    suspend fun atualizações(
        context: Context,
    ): List<AtualizacaoAnimeSalva> {
        return banco(context).animeQueries.getAnimeEpisodeUpdates {
                animeId,
                fonteId,
                animeUrl,
                animeTitulo,
                capa,
                episodioId,
                episodioUrl,
                episodioNome,
                episodioNumero,
                encontradoEm,
            ->
            AtualizacaoAnimeSalva(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = capa,
                episodioId = episodioId,
                episodioUrl = episodioUrl,
                episodioNome = episodioNome,
                episodioNumero = episodioNumero,
                encontradoEm = encontradoEm,
            )
        }.awaitAsList()
    }

    suspend fun removerAtualizacao(context: Context, episodioId: Long) {
        banco(context).animeQueries.deleteAnimeEpisodeUpdate(episodioId)
    }

    suspend fun limparAtualizacoes(context: Context) {
        banco(context).animeQueries.deleteAllAnimeEpisodeUpdates()
    }

    suspend fun removerHistorico(context: Context, animeId: Long) {
""",
    "banco: sincronizar episódios e atualizações",
)

# ------------------------------------------------------------------
# SQL: tabela anime_episode_update + consultas
# ------------------------------------------------------------------
SQL_ATUALIZACOES = """
-- INKVERSE auditoria 26: episódios novos encontrados ao
-- atualizar a biblioteca de animes.
CREATE TABLE anime_episode_update(
    episode_id INTEGER NOT NULL PRIMARY KEY,
    found_at INTEGER NOT NULL,
    FOREIGN KEY(episode_id) REFERENCES anime_episode (id)
    ON DELETE CASCADE
);

CREATE INDEX anime_episode_update_found_at_index
ON anime_episode_update(found_at);

insertAnimeEpisodeUpdate:
INSERT OR IGNORE INTO anime_episode_update(episode_id, found_at)
VALUES (:episodeId, :foundAt);

getAnimeEpisodeUpdates:
SELECT
    a.id, a.source_id, a.url, a.title, a.thumbnail_url,
    e.id, e.url, e.name, e.episode_number, u.found_at
FROM anime_episode_update u
JOIN anime_episode e ON e.id = u.episode_id
JOIN anime a ON a.id = e.anime_id
ORDER BY u.found_at DESC, e.episode_number DESC
LIMIT 500;

deleteAnimeEpisodeUpdate:
DELETE FROM anime_episode_update
WHERE episode_id = :episodeId;

deleteAllAnimeEpisodeUpdates:
DELETE FROM anime_episode_update;

updateAnimeLastUpdate:
UPDATE anime
SET last_update = :lastUpdate
WHERE id = :id;
"""

if "anime_episode_update" in textos["sq"]:
    print("já aplicado: sql das atualizações")
else:
    textos["sq"] = textos["sq"].rstrip("\n") + "\n" + SQL_ATUALIZACOES
    print("aplicado: sql das atualizações")

# ------------------------------------------------------------------
# Biblioteca de animes: menu, dialogo, progresso, tela
# ------------------------------------------------------------------
trocar(
    "biblioteca",
    "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.runtime.LaunchedEffect\n"
    "import androidx.compose.runtime.collectAsState\n",
    "biblioteca: import collectAsState",
)

trocar(
    "biblioteca",
    """    var nomesFontes by remember { mutableStateOf<Map<Long, String>>(emptyMap()) }
""",
    """    var nomesFontes by remember { mutableStateOf<Map<Long, String>>(emptyMap()) }
    var mostrarAtualizacoes by remember { mutableStateOf(false) }
    var mostrarDialogoAtualizar by remember { mutableStateOf(false) }
    val estadoAtualizacao by AnimeAtualizador.estado.collectAsState()
""",
    "biblioteca: estados da atualizacao",
)

# Ao terminar de atualizar com a biblioteca aberta, recarrega a
# grade pra o selo de não assistidos já vir certo.
trocar(
    "biblioteca",
    """    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }
    // Nome das fontes so quando agrupar/filtrar por fonte.
""",
    """    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }
    LaunchedEffect(estadoAtualizacao.rodando) {
        if (!estadoAtualizacao.rodando &&
            estadoAtualizacao.mensagemFinal != null
        ) {
            recarregar++
        }
    }
    // Nome das fontes so quando agrupar/filtrar por fonte.
""",
    "biblioteca: recarrega ao terminar de atualizar",
)

trocar(
    "biblioteca",
    """                    DropdownMenuItem(
                        text = { Text("Abrir um item aleatório") },
""",
    """                    DropdownMenuItem(
                        text = { Text("Atualizar biblioteca") },
                        onClick = {
                            menuAberto = false
                            mostrarDialogoAtualizar = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text("Ver atualizações") },
                        onClick = {
                            menuAberto = false
                            mostrarAtualizacoes = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text("Abrir um item aleatório") },
""",
    "biblioteca: itens do menu de três pontos",
)

trocar(
    "biblioteca",
    """    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 16.dp, end = 4.dp, top = 8.dp),
        ) {
""",
    """    if (mostrarAtualizacoes) {
        AtualizacoesAnimesContent(
            onVoltar = {
                mostrarAtualizacoes = false
                recarregar++
            },
        )
        return
    }
    if (mostrarDialogoAtualizar) {
        DialogoAtualizarBibliotecaAnimes(
            totalBiblioteca = animes.size,
            totalAssistindo = animes.count {
                it.assistidos > 0 || it.emProgresso
            },
            onFechar = { mostrarDialogoAtualizar = false },
            onConfirmar = { somenteAssistindo, limite ->
                mostrarDialogoAtualizar = false
                AnimeAtualizador.iniciar(
                    context,
                    somenteAssistindo,
                    limite,
                )
            },
        )
    }
    Column(modifier = Modifier.fillMaxSize()) {
        BannerAtualizacaoAnimes()
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 16.dp, end = 4.dp, top = 8.dp),
        ) {
""",
    "biblioteca: dialogo, progresso e tela de atualizações",
)

# ------------------------------------------------------------------
# Histórico de animes: aba Atualizações ao lado do Histórico
# ------------------------------------------------------------------
trocar(
    "historico",
    """            if (midia == 0) {
                HistoryTab()
            } else {
                HistoricoAnimesContent()
            }
""",
    """            if (midia == 0) {
                HistoryTab()
            } else {
                HistoricoEAtualizacoesAnimes()
            }
""",
    "historico: entra a aba de atualizações",
)

trocar(
    "historico",
    """@Composable
private fun HistoricoAnimesContent() {
""",
    """@Composable
fun HistoricoAnimesContent() {
""",
    "historico: conteudo visivel pro arquivo de atualizações",
)

if faltando:
    print()
    print("Nada foi gravado. Trechos não encontrados:")
    for rotulo in faltando:
        print(" -", rotulo)
    print("Confira se os pacotes anteriores (ate o 25) entraram.")
    sys.exit(1)

# ------------------------------------------------------------------
# Migracao da tabela nova: entra na migração mais alta que ainda
# não foi lançada neste lote (a do pacote 25, se houver) ou numa
# 24.sqm nova. Se alguma migração já cria a tabela, não mexe.
# ------------------------------------------------------------------
MIGRACAO_TABELA = """
-- INKVERSE auditoria 26: episódios novos da biblioteca de animes.
CREATE TABLE anime_episode_update(
    episode_id INTEGER NOT NULL PRIMARY KEY,
    found_at INTEGER NOT NULL,
    FOREIGN KEY(episode_id) REFERENCES anime_episode (id)
    ON DELETE CASCADE
);

CREATE INDEX anime_episode_update_found_at_index
ON anime_episode_update(found_at);
"""

pasta_migracoes = (
    RAIZ / "data/src/main/sqldelight/tachiyomi/migrations"
)
migracoes = sorted(
    (
        arquivo
        for arquivo in pasta_migracoes.glob("*.sqm")
        if arquivo.stem.isdigit()
    ),
    key=lambda arquivo: int(arquivo.stem),
)
ja_tem_tabela = any(
    "anime_episode_update" in arquivo.read_text(encoding="utf-8")
    for arquivo in migracoes
)
if ja_tem_tabela:
    print("já aplicado: migração da tabela de atualizações")
else:
    # Sempre a proxima numerada: se o pacote 25 criou a 24 (com
    # ou sem build no meio), esta vira a 25; sem o 25, vira a 24.
    proxima = int(migracoes[-1].stem) + 1 if migracoes else 24
    alvo = pasta_migracoes / (str(proxima) + ".sqm")
    alvo.write_text(MIGRACAO_TABELA.lstrip("\n"), encoding="utf-8")
    print("aplicado: migração nova", alvo.name)

# ------------------------------------------------------------------
# Arquivo novo + gravar o que mudou
# ------------------------------------------------------------------
arquivo_novo = RAIZ / ANIME / "AnimeAtualizacoes.kt"
if arquivo_novo.exists() and (
    arquivo_novo.read_text(encoding="utf-8") == CONTEUDO_ATUALIZACOES
):
    print("já aplicado: AnimeAtualizacoes.kt")
else:
    arquivo_novo.write_text(CONTEUDO_ATUALIZACOES, encoding="utf-8")
    print("gravado:", ANIME + "/AnimeAtualizacoes.kt")

for chave, caminho in ARQUIVOS.items():
    if textos[chave] != originais[chave]:
        (RAIZ / caminho).write_text(textos[chave], encoding="utf-8")
        print("gravado:", caminho)

print()
print("Pronto. Biblioteca -> Animes -> menu -> Atualizar biblioteca.")
print("Os episódios novos aparecem em Ver atualizações e em")
print("Histórico -> Animes -> Atualizações.")
