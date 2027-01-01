package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.FetchType
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.text.Normalizer

// INKVERSE pacote 190: migracao de anime em lote, no fluxo
// do AniZen (referencia Apache 2.0, comportamento adaptado
// sem copiar arte nem marca): na lista de animes da fonte
// de origem (instalada ou nao) ele seleciona varios,
// escolhe a fonte de destino instalada e migra todos de
// uma vez. Cada anime e buscado pelo titulo no destino e
// so migra com titulo igual (ou resultado unico); sem
// isso ele fica onde esta, sem apagar nada. Assistidos,
// posicao e categorias sao mantidos pelo mesmo
// AnimeBanco.migrarAnime da migracao de um em um.

private enum class EtapaLote {
    FONTES,
    RODANDO,
    FIM,
}

private enum class ResultadoLote {
    MIGRADO,
    PULADO,
    ERRO,
}

private fun normalizarTituloLote(titulo: String): String {
    val semAcento = Normalizer.normalize(
        titulo,
        Normalizer.Form.NFD,
    ).replace(Regex("\\p{Mn}+"), "")
    return semAcento.lowercase()
        .replace(Regex("[^a-z0-9]+"), " ")
        .trim()
}

@Composable
internal fun DialogoMigracaoLoteAnime(
    animes: List<AnimeSalvo>,
    fonteOrigemId: Long,
    onFechar: () -> Unit,
    onConcluido: (migrados: Set<Long>) -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    var etapa by remember { mutableStateOf(EtapaLote.FONTES) }
    var carregandoFontes by remember { mutableStateOf(true) }
    var fontes by remember {
        mutableStateOf<List<FonteAnimeCarregada>>(emptyList())
    }
    // INKVERSE pacote 310: filtro de fonte
    // guardado, nao some ao sair e voltar.
    var filtroFonte by rememberSaveable { mutableStateOf("") }
    var destino by remember {
        mutableStateOf<FonteAnimeCarregada?>(null)
    }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    var feitos by remember { mutableStateOf(0) }
    var tituloAtual by remember { mutableStateOf("") }
    var migrados by remember { mutableStateOf<Set<Long>>(emptySet()) }
    var pulados by remember { mutableStateOf<List<String>>(emptyList()) }
    var erros by remember { mutableStateOf(0) }
    var cancelado by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        AnimeFontes.carregar(context)
        fontes = AnimeFontes.fontes.filter { it.id != fonteOrigemId }
        carregandoFontes = false
    }

    suspend fun gruposDoDestino(
        fonte: FonteAnimeCarregada,
        base: SAnime,
    ): Pair<SAnime, List<GrupoEpisodiosMigracao>> {
        suspend fun temporadas(
            anime: SAnime,
        ): Pair<SAnime, List<GrupoEpisodiosMigracao>> {
            val atualizacao = chamarFonte {
                withContext(Dispatchers.IO) {
                    fonte.fonte.getAnimeSeasonUpdate(
                        anime = anime,
                        seasons = emptyList(),
                        fetchDetails = true,
                        fetchSeasons = true,
                    )
                }
            }
            val destinoTemporadas = sanitizarAnime(
                atualizacao.anime,
                anime.url,
            )
            val lista = sanitizarTemporadas(atualizacao.seasons)
                .take(20)
            val grupos = lista.map { temporada ->
                val episodios = chamarFonte {
                    withContext(Dispatchers.IO) {
                        fonte.fonte.getAnimeEpisodeUpdate(
                            anime = temporada,
                            episodes = emptyList(),
                            fetchDetails = false,
                            fetchEpisodes = true,
                        ).episodes
                    }
                }
                GrupoEpisodiosMigracao(
                    anime = temporada,
                    episodios = sanitizarEpisodios(episodios),
                )
            }
            return destinoTemporadas to grupos
        }

        val tipo = runCatching { base.fetch_type }
            .getOrDefault(FetchType.Episodes)
        if (tipo == FetchType.Seasons) {
            return temporadas(base)
        }
        val atualizacao = chamarFonte {
            withContext(Dispatchers.IO) {
                fonte.fonte.getAnimeEpisodeUpdate(
                    anime = base,
                    episodes = emptyList(),
                    fetchDetails = true,
                    fetchEpisodes = true,
                )
            }
        }
        val episodios = sanitizarEpisodios(atualizacao.episodes)
        // INKVERSE pacote 301: destino sem titulo nos
        // detalhes mantem o nome da busca.
        val destinoBuscado = mesclarDetalhesAnime(
            base,
            atualizacao.anime,
            base.url,
            episodios,
        )
        val tipoDestino = runCatching { destinoBuscado.fetch_type }
            .getOrDefault(FetchType.Episodes)
        if (tipoDestino == FetchType.Seasons && episodios.isEmpty()) {
            return temporadas(destinoBuscado)
        }
        return destinoBuscado to listOf(
            GrupoEpisodiosMigracao(
                anime = destinoBuscado,
                episodios = episodios,
            ),
        )
    }

    suspend fun migrarUm(
        fonte: FonteAnimeCarregada,
        anime: AnimeSalvo,
    ): ResultadoLote {
        val pagina = chamarFonte {
            withContext(Dispatchers.IO) {
                val lista = runCatching {
                    fonte.fonte.getFilterList()
                }.getOrElse { AnimeFilterList() }
                val uteis = AnimeFilterList(
                    lista.filter {
                        it !is AnimeFilter.Header &&
                            it !is AnimeFilter.Separator
                    },
                )
                fonte.fonte.getSearchAnime(1, anime.titulo, uteis)
            }
        }
        val achados = sanitizarAnimes(pagina.animes).take(50)
        val alvo = normalizarTituloLote(anime.titulo)
        val escolhido = achados.firstOrNull {
            normalizarTituloLote(it.title) == alvo
        } ?: achados.singleOrNull()
            ?: return ResultadoLote.PULADO
        val (destinoBuscado, grupos) = gruposDoDestino(
            fonte,
            sanitizarAnime(escolhido, escolhido.url),
        )
        if (grupos.isEmpty() || grupos.all { it.episodios.isEmpty() }) {
            return ResultadoLote.PULADO
        }
        AnimeBanco.migrarAnime(
            context = context,
            origemId = anime.id,
            destinoFonteId = fonte.id,
            destino = destinoBuscado,
            grupos = grupos,
        )
        return ResultadoLote.MIGRADO
    }

    fun comecar() {
        val fonte = destino ?: return
        if (tarefa?.isActive == true) return
        etapa = EtapaLote.RODANDO
        feitos = 0
        migrados = emptySet()
        pulados = emptyList()
        erros = 0
        cancelado = false
        tarefa = escopo.launch {
            try {
                for (anime in animes) {
                    tituloAtual = anime.titulo
                    try {
                        when (migrarUm(fonte, anime)) {
                            ResultadoLote.MIGRADO ->
                                migrados = migrados + anime.id
                            ResultadoLote.PULADO ->
                                pulados = pulados + anime.titulo
                            ResultadoLote.ERRO -> erros++
                        }
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: Throwable) {
                        erros++
                    }
                    feitos++
                    // Respiro entre buscas pra nao martelar a
                    // fonte de destino com centenas de pedidos.
                    delay(300)
                }
            } catch (e: CancellationException) {
                cancelado = true
            } finally {
                etapa = EtapaLote.FIM
                if (migrados.isNotEmpty()) {
                    onConcluido(migrados)
                }
            }
        }
    }

    val fontesFiltradas = remember(fontes, filtroFonte) {
        val filtro = filtroFonte.trim().lowercase()
        if (filtro.isBlank()) {
            fontes
        } else {
            fontes.filter {
                it.nome.lowercase().contains(filtro) ||
                    it.idioma.lowercase().contains(filtro)
            }
        }
    }

    AlertDialog(
        onDismissRequest = {
            if (etapa != EtapaLote.RODANDO) {
                onFechar()
            }
        },
        title = {
            Text(
                when (etapa) {
                    EtapaLote.FONTES -> stringResource(
                        MR.strings.ink_selecionar_fonte_destino,
                    )
                    EtapaLote.RODANDO -> stringResource(
                        MR.strings.ink_migrando,
                    )
                    EtapaLote.FIM -> stringResource(
                        MR.strings.ink_migracao_concluida,
                    )
                },
            )
        },
        text = {
            Column {
                when (etapa) {
                    EtapaLote.FONTES -> {
                        Text(
                            text = stringResource(
                                MR.strings.ink_migrar_lote_explicacao,
                                animes.size.toString(),
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                        Spacer(Modifier.height(8.dp))
                        destino?.let { escolhida ->
                            Text(
                                text = stringResource(
                                    MR.strings.ink_fonte_selecionada,
                                ),
                                style = MaterialTheme.typography
                                    .labelMedium,
                                color = MaterialTheme.colorScheme.primary,
                            )
                            Text(
                                text = escolhida.nome + " • " +
                                    rotuloIdioma(escolhida.idioma),
                                style = MaterialTheme.typography
                                    .bodyMedium,
                            )
                            Spacer(Modifier.height(8.dp))
                        }
                        Text(
                            text = stringResource(
                                MR.strings.ink_fontes_disponiveis,
                            ),
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.primary,
                        )
                        Spacer(Modifier.height(4.dp))
                        OutlinedTextField(
                            value = filtroFonte,
                            onValueChange = { filtroFonte = it },
                            label = {
                                Text(
                                    stringResource(
                                        MR.strings.ink_buscar_fonte,
                                    ),
                                )
                            },
                            singleLine = true,
                            modifier = Modifier.fillMaxWidth(),
                        )
                        Spacer(Modifier.height(8.dp))
                        when {
                            carregandoFontes -> {
                                Row(
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                ) {
                                    CircularProgressIndicator(
                                        modifier = Modifier.size(20.dp),
                                    )
                                    Spacer(Modifier.width(12.dp))
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .ink_carregando_fontes_instaladas,
                                        ),
                                    )
                                }
                            }
                            fontes.isEmpty() -> {
                                Text(
                                    stringResource(
                                        MR.strings.ink_sem_fonte_destino,
                                    ),
                                )
                            }
                            else -> {
                                LazyColumn(
                                    modifier = Modifier
                                        .heightIn(max = 320.dp),
                                ) {
                                    items(
                                        fontesFiltradas,
                                        key = { it.id },
                                    ) { fonte ->
                                        Row(
                                            verticalAlignment =
                                            Alignment.CenterVertically,
                                            modifier = Modifier
                                                .fillMaxWidth()
                                                .clickable {
                                                    destino = fonte
                                                }
                                                .padding(vertical = 8.dp),
                                        ) {
                                            IconeExtensao(
                                                nome = fonte.nome,
                                                iconeUrl = null,
                                                pacoteInstalado =
                                                fonte.pacote,
                                            )
                                            Spacer(Modifier.width(12.dp))
                                            Column(
                                                modifier = Modifier
                                                    .weight(1f),
                                            ) {
                                                Text(
                                                    text = fonte.nome,
                                                    style = MaterialTheme
                                                        .typography
                                                        .bodyMedium,
                                                    maxLines = 1,
                                                    overflow = TextOverflow
                                                        .Ellipsis,
                                                )
                                                Text(
                                                    text = rotuloIdioma(
                                                        fonte.idioma,
                                                    ),
                                                    style = MaterialTheme
                                                        .typography
                                                        .bodySmall,
                                                    color = MaterialTheme
                                                        .colorScheme
                                                        .onSurfaceVariant,
                                                )
                                            }
                                            if (destino?.id == fonte.id) {
                                                Text(
                                                    text = "✓",
                                                    style = MaterialTheme
                                                        .typography
                                                        .titleMedium,
                                                    color = MaterialTheme
                                                        .colorScheme.primary,
                                                )
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    EtapaLote.RODANDO -> {
                        Text(
                            text = stringResource(
                                MR.strings.ink_migrando_lote,
                                (feitos + 1).coerceAtMost(animes.size)
                                    .toString(),
                                animes.size.toString(),
                            ),
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = tituloAtual,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                        Spacer(Modifier.height(12.dp))
                        LinearProgressIndicator(
                            progress = {
                                if (animes.isEmpty()) {
                                    0f
                                } else {
                                    feitos.toFloat() / animes.size
                                }
                            },
                            modifier = Modifier.fillMaxWidth(),
                        )
                        Spacer(Modifier.height(8.dp))
                        Text(
                            text = stringResource(
                                MR.strings.ink_migracao_lote_resumo,
                                migrados.size.toString(),
                                pulados.size.toString(),
                                erros.toString(),
                            ),
                            style = MaterialTheme.typography.bodySmall,
                        )
                    }
                    EtapaLote.FIM -> {
                        Text(
                            text = stringResource(
                                MR.strings.ink_migracao_lote_resumo,
                                migrados.size.toString(),
                                pulados.size.toString(),
                                erros.toString(),
                            ),
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        if (pulados.isNotEmpty()) {
                            Spacer(Modifier.height(8.dp))
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_migracao_lote_pulados,
                                ),
                                style = MaterialTheme.typography
                                    .bodySmall,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                            LazyColumn(
                                modifier = Modifier
                                    .heightIn(max = 200.dp),
                            ) {
                                items(pulados.take(100)) { titulo ->
                                    Text(
                                        text = "• " + titulo,
                                        style = MaterialTheme.typography
                                            .bodySmall,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                        modifier = Modifier
                                            .padding(vertical = 2.dp),
                                    )
                                }
                            }
                        }
                    }
                }
            }
        },
        confirmButton = {
            when (etapa) {
                EtapaLote.FONTES -> {
                    TextButton(
                        onClick = { comecar() },
                        enabled = destino != null && animes.isNotEmpty(),
                    ) {
                        Text(stringResource(MR.strings.ink_migrar))
                    }
                }
                EtapaLote.RODANDO -> {
                    TextButton(
                        onClick = { tarefa?.cancel() },
                    ) {
                        Text(stringResource(MR.strings.ink_cancelar))
                    }
                }
                EtapaLote.FIM -> {
                    TextButton(onClick = onFechar) {
                        Text(stringResource(MR.strings.ink_fechar))
                    }
                }
            }
        },
        dismissButton = {
            if (etapa == EtapaLote.FONTES) {
                TextButton(onClick = onFechar) {
                    Text(stringResource(MR.strings.ink_voltar))
                }
            }
        },
    )
}
