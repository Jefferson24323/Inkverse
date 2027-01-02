package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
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
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.FetchType
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 32: migracao de anime entre fontes (item 9
// da lista de paridade AniZen/Aniyomi, Apache 2.0; fluxo
// espelhado da migracao de manga que o app ja tem). Escolhe
// a fonte de destino entre as instaladas, busca pelo titulo,
// escolhe o resultado certo e confirma mostrando o que e
// mantido. A gravacao em si fica no AnimeBanco.migrarAnime:
// destino inteiro primeiro, antigo sai da biblioteca so no
// fim e nao e apagado. Downloads offline continuam no anime
// antigo (o motor guarda fonte/url do download e nao tem
// como reapontar sem risco): a confirmacao avisa, e eles
// seguem acessiveis na tela Downloads de anime.

private enum class EtapaMigracao {
    FONTES,
    RESULTADOS,
    CONFIRMAR,
    CONCLUIDO,
}

@Composable
fun DialogoMigracaoAnime(
    fonteAtualId: Long,
    fonteAtualNome: String,
    animeAtual: SAnime,
    animeAtualId: Long,
    onFechar: () -> Unit,
    onConcluido: (fonteId: Long, animeUrl: String) -> Unit,
    onAbrirDestino: (fonteId: Long, animeUrl: String) -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    var etapa by remember { mutableStateOf(EtapaMigracao.FONTES) }
    var carregandoFontes by remember { mutableStateOf(true) }
    var contagemPorFonte by remember {
        mutableStateOf<Map<Long, Long>>(emptyMap())
    }
    var fontes by remember {
        mutableStateOf<List<FonteAnimeCarregada>>(emptyList())
    }
    // INKVERSE pacote 310: filtro de fonte
    // guardado, nao some ao sair e voltar.
    var filtroFonte by rememberSaveable { mutableStateOf("") }
    var origemId by remember { mutableStateOf(animeAtualId) }
    var fonteDestino by remember {
        mutableStateOf<FonteAnimeCarregada?>(null)
    }
    var consulta by remember {
        mutableStateOf(
            runCatching { animeAtual.title }.getOrDefault("").trim(),
        )
    }
    var buscando by remember { mutableStateOf(false) }
    var resultados by remember { mutableStateOf<List<SAnime>>(emptyList()) }
    var jaNaBiblioteca by remember { mutableStateOf<Set<String>>(emptySet()) }
    var temProximaPagina by remember { mutableStateOf(false) }
    var erroBusca by remember { mutableStateOf<String?>(null) }
    var preparando by remember { mutableStateOf(false) }
    var estadoPreparacao by remember { mutableStateOf("") }
    var destino by remember { mutableStateOf<SAnime?>(null) }
    var grupos by remember {
        mutableStateOf<List<GrupoEpisodiosMigracao>>(emptyList())
    }
    var temporadasCortadas by remember { mutableStateOf(0) }
    var previa by remember { mutableStateOf<PreviaMigracaoAnime?>(null) }
    var migrando by remember { mutableStateOf(false) }
    var erroMigracao by remember { mutableStateOf<String?>(null) }
    var resultado by remember {
        mutableStateOf<ResultadoMigracaoAnime?>(null)
    }
    var tarefa by remember { mutableStateOf<Job?>(null) }

    val downloads by AnimeDownloads.itens.collectAsState()
    val downloadsDoAnime = remember(downloads, fonteAtualId, animeAtual) {
        val urlAtual = runCatching { animeAtual.url }.getOrDefault("")
        downloads.filter {
            it.fonteId == fonteAtualId && it.animeUrl == urlAtual
        }
    }

    fun buscar(fonte: FonteAnimeCarregada) {
        val texto = consulta.trim()
        if (texto.isBlank()) {
            erroBusca = "Digite o título pra buscar na fonte de destino."
            return
        }
        tarefa?.cancel()
        buscando = true
        erroBusca = null
        resultados = emptyList()
        tarefa = escopo.launch {
            try {
                val pagina = chamarFonte {
                    withContext(Dispatchers.IO) {
                        val lista = runCatching {
                            fonte.fonte.getFilterList()
                        }.getOrElse { AnimeFilterList() }
                        // Igual a tela da fonte: com texto, filtro
                        // so de cabecalho/separador sai da frente.
                        val uteis = AnimeFilterList(
                            lista.filter {
                                it !is AnimeFilter.Header &&
                                    it !is AnimeFilter.Separator
                            },
                        )
                        fonte.fonte.getSearchAnime(1, texto, uteis)
                    }
                }
                val achados = sanitizarAnimes(pagina.animes).take(50)
                resultados = achados
                temProximaPagina = pagina.hasNextPage &&
                    pagina.animes.size > achados.size
                jaNaBiblioteca = achados.filter { achado ->
                    runCatching {
                        AnimeBanco.naBiblioteca(context, fonte.id, achado.url)
                    }.getOrDefault(false)
                }.map { it.url }.toSet()
                if (achados.isEmpty()) {
                    erroBusca = "Nada encontrado em ${fonte.nome} pra " +
                        "\"$texto\". Ajuste o título e busque de novo, " +
                        "ou volte e escolha outra fonte."
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                erroBusca = mensagemErroFonte(e)
            } finally {
                buscando = false
            }
        }
    }

    // Detalhes + episodios do destino, com temporadas quando
    // a fonte organiza assim (teto de 20 temporadas buscadas;
    // o que passar disso e avisado na confirmacao).
    suspend fun buscarGrupos(
        fonte: FonteAnimeCarregada,
        base: SAnime,
    ): Triple<SAnime, List<GrupoEpisodiosMigracao>, Int> {
        suspend fun temporadasDe(
            anime: SAnime,
        ): Pair<SAnime, List<SAnime>> {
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
            return sanitizarAnime(atualizacao.anime, anime.url) to
                sanitizarTemporadas(atualizacao.seasons)
        }

        suspend fun gruposDeTemporadas(
            temporadas: List<SAnime>,
        ): Pair<List<GrupoEpisodiosMigracao>, Int> {
            val buscadas = temporadas.take(20)
            val gruposTemporadas = mutableListOf<GrupoEpisodiosMigracao>()
            buscadas.forEachIndexed { indice, temporada ->
                estadoPreparacao = "Buscando episódios da temporada " +
                    "${indice + 1} de ${buscadas.size}..."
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
                gruposTemporadas += GrupoEpisodiosMigracao(
                    anime = temporada,
                    episodios = sanitizarEpisodios(episodios),
                )
            }
            return gruposTemporadas to
                (temporadas.size - buscadas.size).coerceAtLeast(0)
        }

        val tipo = runCatching { base.fetch_type }
            .getOrDefault(FetchType.Episodes)
        if (tipo == FetchType.Seasons) {
            estadoPreparacao = "Buscando as temporadas no destino..."
            val (destinoTemporadas, temporadas) = temporadasDe(base)
            if (temporadas.isEmpty()) {
                throw IllegalStateException(
                    "A fonte de destino não devolveu as temporadas " +
                        "deste anime. Nada foi alterado.",
                )
            }
            val (gruposTemporadas, cortadas) =
                gruposDeTemporadas(temporadas)
            return Triple(destinoTemporadas, gruposTemporadas, cortadas)
        }
        estadoPreparacao = "Buscando detalhes e episódios no destino..."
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
            estadoPreparacao = "Buscando as temporadas no destino..."
            val (destinoTemporadas, temporadas) =
                temporadasDe(destinoBuscado)
            if (temporadas.isEmpty()) {
                throw IllegalStateException(
                    "A fonte de destino não devolveu as temporadas " +
                        "deste anime. Nada foi alterado.",
                )
            }
            val (gruposTemporadas, cortadas) =
                gruposDeTemporadas(temporadas)
            return Triple(destinoTemporadas, gruposTemporadas, cortadas)
        }
        return Triple(
            destinoBuscado,
            listOf(
                GrupoEpisodiosMigracao(
                    anime = destinoBuscado,
                    episodios = episodios,
                ),
            ),
            0,
        )
    }

    fun preparar(escolhido: SAnime) {
        val fonte = fonteDestino ?: return
        tarefa?.cancel()
        preparando = true
        erroBusca = null
        tarefa = escopo.launch {
            try {
                val base = sanitizarAnime(escolhido, escolhido.url)
                val (destinoBuscado, gruposBuscados, cortadas) =
                    buscarGrupos(fonte, base)
                if (gruposBuscados.all { it.episodios.isEmpty() }) {
                    erroBusca = "Este anime na fonte de destino ainda " +
                        "não tem episódios, então não dá pra migrar " +
                        "pra ele. Nada foi alterado."
                    return@launch
                }
                destino = destinoBuscado
                grupos = gruposBuscados
                temporadasCortadas = cortadas
                previa = AnimeBanco.previaMigracao(
                    context = context,
                    origemId = origemId,
                    destinoFonteId = fonte.id,
                    destino = destinoBuscado,
                    grupos = gruposBuscados,
                )
                erroMigracao = null
                etapa = EtapaMigracao.CONFIRMAR
            } catch (e: CancellationException) {
                throw e
            } catch (e: IllegalStateException) {
                erroBusca = e.message
                    ?: "Não deu pra preparar a migração. Nada foi alterado."
            } catch (e: Throwable) {
                erroBusca = mensagemErroFonte(e)
            } finally {
                preparando = false
            }
        }
    }

    fun migrar() {
        val fonte = fonteDestino ?: return
        val destinoAtual = destino ?: return
        if (migrando) return
        migrando = true
        erroMigracao = null
        escopo.launch {
            try {
                resultado = AnimeBanco.migrarAnime(
                    context = context,
                    origemId = origemId,
                    destinoFonteId = fonte.id,
                    destino = destinoAtual,
                    grupos = grupos,
                )
                etapa = EtapaMigracao.CONCLUIDO
                onConcluido(fonte.id, destinoAtual.url)
            } catch (e: CancellationException) {
                throw e
            } catch (e: IllegalStateException) {
                erroMigracao = e.message
                    ?: "Não deu pra concluir a migração."
            } catch (e: Throwable) {
                val detalhe = (
                    e.javaClass.simpleName + ": " +
                        (e.message ?: "")
                    ).replace("\n", " ").trim().take(200)
                erroMigracao = "Não deu pra concluir a migração. O " +
                    "anime antigo continua na biblioteca; tente de " +
                    "novo.\nDetalhe técnico: $detalhe"
            } finally {
                migrando = false
            }
        }
    }

    LaunchedEffect(Unit) {
        runCatching { AnimeDownloads.inicializar(context) }
        if (origemId < 0) {
            origemId = runCatching {
                AnimeBanco.sincronizar(
                    context,
                    fonteAtualId,
                    animeAtual,
                    emptyList(),
                )
            }.getOrDefault(-1L)
        }
        AnimeFontes.carregar(context)
        fontes = AnimeFontes.fontes.filter { it.id != fonteAtualId }
        // INKVERSE (auditoria 50): contagem da biblioteca
        // por fonte, igual aos prints do Migrar.
        contagemPorFonte = runCatching {
            AnimeBanco.contagemBibliotecaPorFonte(context)
        }.getOrDefault(emptyMap())
        carregandoFontes = false
    }

    val tituloAtual = runCatching { animeAtual.title }
        .getOrDefault("")
        .ifBlank { "este anime" }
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
            if (!migrando) {
                tarefa?.cancel()
                onFechar()
            }
        },
        title = {
            Text(
                when (etapa) {
                    EtapaMigracao.FONTES -> stringResource(MR.strings.ink_migrar_pra_outra_fonte)
                    EtapaMigracao.RESULTADOS ->
                        "Escolher em ${fonteDestino?.nome ?: "outra fonte"}"
                    EtapaMigracao.CONFIRMAR -> stringResource(MR.strings.ink_confirmar_migracao)
                    EtapaMigracao.CONCLUIDO -> stringResource(MR.strings.ink_migracao_concluida)
                },
            )
        },
        text = {
            when (etapa) {
                EtapaMigracao.FONTES -> Column {
                    Text(
                        text = "\"$tituloAtual\" está em $fonteAtualNome. " +
                            "Escolha a fonte de destino: biblioteca, " +
                            "categorias, episódios assistidos, posições " +
                            "e histórico vão junto.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    Spacer(Modifier.height(12.dp))
                    if (carregandoFontes) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(20.dp),
                                strokeWidth = 2.dp,
                            )
                            Spacer(Modifier.width(12.dp))
                            Text(
                                text = stringResource(MR.strings.ink_carregando_as_fontes_instaladas),
                                style = MaterialTheme.typography.bodyMedium,
                            )
                        }
                    } else if (fontes.isEmpty()) {
                        Text(
                            text = stringResource(MR.strings.ink_nenhuma_outra_fonte_anime_instalada),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error,
                        )
                    } else {
                        OutlinedTextField(
                            value = filtroFonte,
                            onValueChange = { filtroFonte = it },
                            label = { Text(stringResource(MR.strings.ink_buscar_fonte)) },
                            singleLine = true,
                            modifier = Modifier.fillMaxWidth(),
                        )
                        Spacer(Modifier.height(8.dp))
                        LazyColumn(
                            modifier = Modifier.heightIn(max = 360.dp),
                        ) {
                            items(fontesFiltradas, key = { it.id }) { fonte ->
                                Row(
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clickable {
                                            fonteDestino = fonte
                                            etapa = EtapaMigracao.RESULTADOS
                                            buscar(fonte)
                                        }
                                        .padding(vertical = 10.dp),
                                ) {
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(
                                            text = fonte.nome,
                                            style = MaterialTheme
                                                .typography.bodyLarge,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        val naBiblioteca =
                                            contagemPorFonte[fonte.id]
                                                ?: 0L
                                        Text(
                                            text = "$naBiblioteca na " +
                                                "biblioteca",
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                        if (fonte.idioma.isNotBlank()) {
                                            Text(
                                                text = fonte.idioma
                                                    .uppercase(),
                                                style = MaterialTheme
                                                    .typography.bodySmall,
                                                color = MaterialTheme
                                                    .colorScheme
                                                    .onSurfaceVariant,
                                            )
                                        }
                                    }
                                }
                                HorizontalDivider()
                            }
                        }
                        if (fontesFiltradas.isEmpty()) {
                            Text(
                                text = stringResource(MR.strings.ink_nenhuma_fonte_com_esse_nome),
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                }

                EtapaMigracao.RESULTADOS -> Column {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        OutlinedTextField(
                            value = consulta,
                            onValueChange = { consulta = it },
                            label = { Text(stringResource(MR.strings.ink_titulo_pra_buscar)) },
                            singleLine = true,
                            modifier = Modifier.weight(1f),
                        )
                        Spacer(Modifier.width(8.dp))
                        TextButton(
                            onClick = {
                                fonteDestino?.let { buscar(it) }
                            },
                            enabled = !buscando && !preparando,
                        ) {
                            Text(stringResource(MR.strings.ink_buscar))
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    when {
                        buscando || preparando -> Row(
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(20.dp),
                                strokeWidth = 2.dp,
                            )
                            Spacer(Modifier.width(12.dp))
                            Text(
                                text = if (preparando) {
                                    estadoPreparacao.ifBlank {
                                        "Preparando a migração..."
                                    }
                                } else {
                                    "Buscando em " +
                                        "${fonteDestino?.nome ?: "outra fonte"}..."
                                },
                                style = MaterialTheme.typography.bodyMedium,
                            )
                        }
                        erroBusca != null -> Text(
                            text = erroBusca.orEmpty(),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error,
                        )
                        else -> {
                            Text(
                                text = stringResource(MR.strings.ink_toque_resultado_certo_conferir_migrar),
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                            if (temProximaPagina) {
                                Text(
                                    text = stringResource(MR.strings.ink_mostrando_primeiros_resultados_refine_titulo),
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
                                )
                            }
                        }
                    }
                    if (resultados.isNotEmpty()) {
                        Spacer(Modifier.height(8.dp))
                        LazyColumn(
                            modifier = Modifier.heightIn(max = 380.dp),
                        ) {
                            items(resultados, key = { it.url }) { achado ->
                                Row(
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clickable(
                                            enabled = !preparando,
                                        ) { preparar(achado) }
                                        .padding(vertical = 6.dp),
                                ) {
                                    Box(
                                        modifier = Modifier
                                            .size(width = 48.dp, height = 68.dp)
                                            .clip(RoundedCornerShape(6.dp)),
                                    ) {
                                        val capa = achado.thumbnail_url
                                        if (!capa.isNullOrBlank()) {
                                            AsyncImage(
                                                // INKVERSE pacote 353: capa com a fonte
                                                // junto, nao a URL crua (340).
                                                model = CapaFonteAnime(
                                                    fonteId = fonteDestino?.id ?: -1L,
                                                    url = capa,
                                                    naBiblioteca = false,
                                                ),
                                                contentDescription =
                                                achado.title,
                                                contentScale =
                                                ContentScale.Crop,
                                                modifier = Modifier
                                                    .fillMaxWidth()
                                                    .height(68.dp),
                                            )
                                        } else {
                                            Surface(
                                                color = MaterialTheme
                                                    .colorScheme
                                                    .surfaceVariant,
                                                modifier = Modifier
                                                    .fillMaxWidth()
                                                    .height(68.dp),
                                            ) {
                                                Box(
                                                    contentAlignment =
                                                    Alignment.Center,
                                                ) {
                                                    Text(
                                                        text = achado.title
                                                            .take(1)
                                                            .uppercase(),
                                                        style = MaterialTheme
                                                            .typography
                                                            .titleLarge,
                                                        fontWeight =
                                                        FontWeight.Bold,
                                                    )
                                                }
                                            }
                                        }
                                    }
                                    Spacer(Modifier.width(12.dp))
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(
                                            text = achado.title,
                                            style = MaterialTheme
                                                .typography.bodyLarge,
                                            maxLines = 2,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        if (achado.url in jaNaBiblioteca) {
                                            Text(
                                                text = stringResource(MR.strings.ink_ja_esta_na_biblioteca_mescla),
                                                style = MaterialTheme
                                                    .typography.bodySmall,
                                                color = MaterialTheme
                                                    .colorScheme.primary,
                                            )
                                        }
                                    }
                                }
                                HorizontalDivider()
                            }
                        }
                    }
                }

                EtapaMigracao.CONFIRMAR -> Column(
                    modifier = Modifier
                        .heightIn(max = 480.dp)
                        .verticalScroll(rememberScrollState()),
                ) {
                    val destinoAtual = destino
                    val previaAtual = previa
                    Text(
                        text = "\"$tituloAtual\" ($fonteAtualNome) vai " +
                            "pra \"${destinoAtual?.title ?: ""}\" " +
                            "(${fonteDestino?.nome ?: ""}).",
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.Bold,
                    )
                    Spacer(Modifier.height(8.dp))
                    if (previaAtual != null) {
                        Text(
                            text = "• Continua na biblioteca, agora " +
                                "pela nova fonte" +
                                if (previaAtual.destinoJaNaBiblioteca) {
                                    " (ele já estava lá: mescla sem " +
                                        "duplicar, somando categorias " +
                                        "e progresso)."
                                } else {
                                    "."
                                },
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = "• Categorias: " +
                                if (previaAtual.categorias > 0) {
                                    "${previaAtual.categorias} " +
                                        "categoria(s) vão junto."
                                } else {
                                    "nenhuma categoria pra levar."
                                },
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = "• Episódios assistidos e posições: " +
                                "${previaAtual.progressoCasado} " +
                                "casado(s) pelo número do episódio, " +
                                "de ${previaAtual.episodiosDestino} " +
                                "episódio(s) no destino.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        if (previaAtual.progressoSemPar > 0) {
                            Text(
                                text = "• Atenção: " +
                                    "${previaAtual.progressoSemPar} " +
                                    "episódio(s) assistido(s) ou com " +
                                    "posição não têm correspondente " +
                                    "no destino, então esse progresso " +
                                    "não vai junto. Nada é apagado: " +
                                    "o anime antigo sai da biblioteca " +
                                    "mas continua no banco.",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.error,
                            )
                        }
                        if (previaAtual.temHistorico) {
                            Text(
                                text = if (previaAtual.historicoCasado) {
                                    stringResource(MR.strings.ink_historico_vai_junto_data_original)
                                } else {
                                    stringResource(MR.strings.ink_historico_sem_correspondente_destino)
                                },
                                style = MaterialTheme.typography.bodyMedium,
                            )
                        }
                    }
                    if (grupos.size > 1 || temporadasCortadas > 0) {
                        Text(
                            text = "• O destino é organizado em " +
                                "temporadas: os episódios foram " +
                                "casados em ordem, contando as " +
                                "temporadas seguidas." +
                                if (temporadasCortadas > 0) {
                                    " Só as 20 primeiras temporadas " +
                                        "foram buscadas " +
                                        "($temporadasCortadas de fora)."
                                } else {
                                    ""
                                },
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                    if (downloadsDoAnime.isNotEmpty()) {
                        val concluidos = downloadsDoAnime.count {
                            it.estado == EstadoDownloadAnime.CONCLUIDO
                        }
                        Text(
                            text = "• Downloads offline: " +
                                "${downloadsDoAnime.size} download(s) " +
                                "deste anime ($concluidos concluído(s)) " +
                                "não são apagados nem movidos: " +
                                "continuam no anime antigo e dá pra " +
                                "assistir pela tela Downloads de " +
                                "anime. Pra baixar pela nova fonte, " +
                                "baixe de novo por lá.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                    Text(
                        text = stringResource(MR.strings.ink_anime_antigo_so_sai_depois_gravado),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (migrando) {
                        Spacer(Modifier.height(12.dp))
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(20.dp),
                                strokeWidth = 2.dp,
                            )
                            Spacer(Modifier.width(12.dp))
                            Text(
                                text = stringResource(MR.strings.ink_migrando),
                                style = MaterialTheme.typography.bodyMedium,
                            )
                        }
                    }
                    if (erroMigracao != null) {
                        Spacer(Modifier.height(12.dp))
                        Text(
                            text = erroMigracao.orEmpty(),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error,
                        )
                    }
                }

                EtapaMigracao.CONCLUIDO -> Column {
                    val resultadoAtual = resultado
                    Text(
                        text = "\"$tituloAtual\" agora está em " +
                            "${fonteDestino?.nome ?: "outra fonte"}, " +
                            "na biblioteca" +
                            if (resultadoAtual
                                    ?.destinoJaEstavaNaBiblioteca == true
                            ) {
                                " (mesclado com o que já estava lá, " +
                                    "sem duplicar)."
                            } else {
                                "."
                            },
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    if (resultadoAtual != null) {
                        Spacer(Modifier.height(8.dp))
                        Text(
                            text = "• ${resultadoAtual.progressoCasado} " +
                                "episódio(s) assistido(s)/com posição " +
                                "levado(s); " +
                                "${resultadoAtual.categorias} " +
                                "categoria(s) mantida(s).",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        if (resultadoAtual.progressoSemPar > 0) {
                            Text(
                                text = "• " +
                                    "${resultadoAtual.progressoSemPar} " +
                                    "episódio(s) sem correspondente " +
                                    "ficaram só no anime antigo, que " +
                                    "não foi apagado.",
                                style = MaterialTheme.typography.bodyMedium,
                            )
                        }
                    }
                    if (downloadsDoAnime.isNotEmpty()) {
                        Spacer(Modifier.height(8.dp))
                        Text(
                            text = stringResource(MR.strings.ink_downloads_offline_continuam_anime_antigo),
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }
            }
        },
        confirmButton = {
            when (etapa) {
                EtapaMigracao.FONTES -> TextButton(onClick = onFechar) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
                EtapaMigracao.RESULTADOS -> TextButton(
                    onClick = {
                        tarefa?.cancel()
                        onFechar()
                    },
                ) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
                EtapaMigracao.CONFIRMAR -> TextButton(
                    onClick = { migrar() },
                    enabled = !migrando && previa != null,
                ) {
                    Text(stringResource(MR.strings.ink_migrar))
                }
                EtapaMigracao.CONCLUIDO -> TextButton(
                    onClick = {
                        val fonte = fonteDestino
                        val destinoAtual = destino
                        if (fonte != null && destinoAtual != null) {
                            onAbrirDestino(fonte.id, destinoAtual.url)
                        } else {
                            onFechar()
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_abrir_na_nova_fonte))
                }
            }
        },
        dismissButton = {
            when (etapa) {
                EtapaMigracao.FONTES -> {}
                EtapaMigracao.RESULTADOS -> TextButton(
                    onClick = {
                        tarefa?.cancel()
                        buscando = false
                        preparando = false
                        etapa = EtapaMigracao.FONTES
                    },
                    enabled = !preparando,
                ) {
                    Text(stringResource(MR.strings.ink_voltar))
                }
                EtapaMigracao.CONFIRMAR -> TextButton(
                    onClick = { etapa = EtapaMigracao.RESULTADOS },
                    enabled = !migrando,
                ) {
                    Text(stringResource(MR.strings.ink_voltar))
                }
                EtapaMigracao.CONCLUIDO -> TextButton(onClick = onFechar) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
            }
        },
    )
}
