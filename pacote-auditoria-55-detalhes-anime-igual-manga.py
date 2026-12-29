#!/usr/bin/env python3
# INKVERSE - auditoria 55: detalhes do anime iguais aos
# do manga (prints dele 2026-12-29 00:58: no manga a capa
# e menor, tocar nela amplia em tela cheia e a fileira e
# Na Biblioteca / 7 dias / Monitoramento / WebView; no
# anime a capa era maior, nao ampliava e o layout era
# diferente).
# Correcao, so no lado anime: cabecalho igual ao do manga
# (fundo com a capa borrada e degrade, capa de 100dp no
# formato livro, titulo, autor, artista e status - fonte
# com os mesmos icones e tamanhos), tocar na capa amplia
# em tela cheia com fechar, compartilhar e salvar igual
# ao manga (editar capa nao existe no anime), fileira de
# acoes igual a do manga (coracao Na Biblioteca segurando
# escolhe categorias, Monitoramento e WebView; intervalo
# por obra nao existe no anime), sinopse expansivel de 3
# linhas e generos em pilulas depois da fileira, contagem
# de episodios igual a de capitulos. Temporadas,
# relacionados, baixar, check de assistido, Iniciar e o
# menu de tres pontos ficam como estavam. Lado manga
# intocado.
# Aplicar SO DEPOIS do pacote 54, na ordem da leva.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
DETALHES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt"

EDICOES = [
    (
        DETALHES,
        'imports android da capa',
        r"""import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
""",
        r"""import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.widget.Toast
""",
    ),
    (
        DETALHES,
        'imports foundation do cabecalho',
        r"""import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
""",
        r"""import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.horizontalScroll
""",
    ),
    (
        DETALHES,
        'imports layout do cabecalho',
        r"""import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
""",
        r"""import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
""",
    ),
    (
        DETALHES,
        'imports material3 do cabecalho',
        r"""import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Surface
""",
        r"""import androidx.compose.material3.IconButton
import androidx.compose.material3.LocalMinimumInteractiveComponentSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SuggestionChip
import androidx.compose.material3.Surface
""",
    ),
    (
        DETALHES,
        'imports runtime do cabecalho',
        r"""import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
""",
        r"""import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
""",
    ),
    (
        DETALHES,
        'imports ui do cabecalho',
        r"""import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
""",
        r"""import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
""",
    ),
    (
        DETALHES,
        'imports texto janela e fileprovider',
        r"""import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
""",
        r"""import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.core.content.FileProvider
import androidx.lifecycle.Lifecycle
""",
    ),
    (
        DETALHES,
        'imports coil da capa',
        r"""import coil3.compose.AsyncImage
""",
        r"""import coil3.asDrawable
import coil3.compose.AsyncImage
import coil3.imageLoader
import coil3.request.ImageRequest
import coil3.size.Size
""",
    ),
    (
        DETALHES,
        'imports componentes do manga',
        r"""import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.toast
""",
        r"""import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.copyToClipboard
import eu.kanade.tachiyomi.util.system.getBitmapOrNull
import eu.kanade.tachiyomi.util.system.toast
""",
    ),
    (
        DETALHES,
        'imports icones do cabecalho',
        r"""import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.BookmarkAdd
import mihon.icons.materialsymbols.rounded.BookmarkRemove
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.Error
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Palette
import mihon.icons.materialsymbols.rounded.Person
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.rounded.Share
import mihon.icons.materialsymbols.rounded.SwapCalls
import mihon.icons.materialsymbols.roundedfilled.CheckCircle
import mihon.icons.materialsymbols.roundedfilled.Pause
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
""",
        r"""import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.AttachMoney
import mihon.icons.materialsymbols.rounded.Block
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.DoneAll
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.Error
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.HourglassEmpty
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Person
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Save
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.rounded.Share
import mihon.icons.materialsymbols.rounded.SwapCalls
import mihon.icons.materialsymbols.rounded.Sync
import mihon.icons.materialsymbols.roundedfilled.Brush
import mihon.icons.materialsymbols.roundedfilled.CheckCircle
import mihon.icons.materialsymbols.roundedfilled.Favorite
import mihon.icons.materialsymbols.roundedfilled.Pause
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
""",
    ),
    (
        DETALHES,
        'import alpha secundario',
        r"""import org.json.JSONArray
import org.json.JSONObject
""",
        r"""import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.presentation.core.util.secondaryItemAlpha
""",
    ),
    (
        DETALHES,
        'estado da capa ampliada',
        r"""    var mostrarMonitoramento by remember {
        mutableStateOf(false)
    }
""",
        r"""    var mostrarMonitoramento by remember {
        mutableStateOf(false)
    }
    // INKVERSE (auditoria 55): capa ampliada igual ao manga.
    var mostrarCapa by remember { mutableStateOf(false) }
""",
    ),
    (
        DETALHES,
        'dialogo da capa ampliada',
        r"""        if (mostrarMonitoramento) {
            DialogoMonitoramentoAnime(
                fonteId = fonteId,
                animeUrl = animeUrl,
                titulo = anime?.title.orEmpty()
                    .ifBlank { "Anime" },
                episodiosVistos = episodiosSalvos.values
                    .count { it.assistido },
                episodiosTotal = episodios.size,
                onFechar = { mostrarMonitoramento = false },
            )
        }

""",
        r"""        if (mostrarMonitoramento) {
            DialogoMonitoramentoAnime(
                fonteId = fonteId,
                animeUrl = animeUrl,
                titulo = anime?.title.orEmpty()
                    .ifBlank { "Anime" },
                episodiosVistos = episodiosSalvos.values
                    .count { it.assistido },
                episodiosTotal = episodios.size,
                onFechar = { mostrarMonitoramento = false },
            )
        }

        if (mostrarCapa) {
            anime?.let { atual ->
                DialogoCapaAnime(
                    anime = atual,
                    onFechar = { mostrarCapa = false },
                )
            }
        }

""",
    ),
    (
        DETALHES,
        'lista de detalhes sem margem lateral',
        r"""                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
""",
        r"""                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    // INKVERSE (auditoria 55): sem margem
                    // lateral, igual ao manga - o fundo do
                    // cabecalho sangra ate a borda e cada
                    // secao poe o proprio respiro de 16dp.
                    contentPadding = androidx.compose.foundation
                        .layout.PaddingValues(bottom = 16.dp),
                ) {
""",
    ),
    (
        DETALHES,
        'cabecalho fileira e descricao igual ao manga',
        r"""                    item(key = "cabecalho") {
                        CabecalhoAnime(
                            anime = anime,
                            nomeFonte = carregada?.nome.orEmpty(),
                            idiomaFonte = carregada?.idioma.orEmpty(),
                        )
                        if (anime != null) {
                            // Fileira de acoes do print: biblioteca e
                            // WebView (intervalo/monitoramento nao
                            // existem no INKVERSE, ficam de fora).
                            Spacer(Modifier.height(16.dp))
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceEvenly,
                            ) {
                                AcaoDetalhesAnime(
                                    rotulo = if (naBiblioteca) {
                                        "Na biblioteca"
                                    } else {
                                        "Adicionar à biblioteca"
                                    },
                                    icone = if (naBiblioteca) {
                                        MaterialSymbols.Rounded.BookmarkRemove
                                    } else {
                                        MaterialSymbols.Rounded.BookmarkAdd
                                    },
                                    ativo = naBiblioteca,
                                    onClick = {
                                        val atual = anime ?: return@AcaoDetalhesAnime
                                        escopo.launch {
                                            runCatching {
                                                val entrou = AnimeBanco
                                                    .alternarBiblioteca(
                                                        context,
                                                        fonteId,
                                                        atual,
                                                    )
                                                naBiblioteca = entrou
                                                // Igual ao manga: ao
                                                // salvar, escolhe as
                                                // categorias (se ja
                                                // existir alguma).
                                                if (entrou &&
                                                    AnimeBanco
                                                        .categorias(context)
                                                        .isNotEmpty()
                                                ) {
                                                    abrirCategorias()
                                                }
                                            }
                                        }
                                    },
                                )
                                val urlWeb = anime?.url?.let { url ->
                                    when {
                                        url.startsWith("http") -> url
                                        carregada?.fonte is AnimeHttpSource ->
                                            (carregada?.fonte as AnimeHttpSource)
                                                .baseUrl.trimEnd('/') + "/" +
                                                url.trimStart('/')
                                        else -> null
                                    }
                                }
                                if (urlWeb != null) {
                                    AcaoDetalhesAnime(
                                        rotulo = "WebView",
                                        icone = MaterialSymbols.Rounded.Public,
                                        ativo = false,
                                        onClick = {
                                            runCatching {
                                                context.startActivity(
                                                    Intent(
                                                        Intent.ACTION_VIEW,
                                                        Uri.parse(urlWeb),
                                                    ),
                                                )
                                            }
                                        },
                                    )
                                }
                            }
                        }
                        if (carregando) {
                            Spacer(Modifier.height(12.dp))
                            CircularProgressIndicator()
                        }
                        erro?.let {
                            Spacer(Modifier.height(8.dp))
                            Text(
                                text = it,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.error,
                            )
                        }
                        Spacer(Modifier.height(16.dp))
                    }
""",
        r"""                    item(key = "cabecalho") {
                        CabecalhoAnime(
                            anime = anime,
                            nomeFonte = carregada?.nome.orEmpty(),
                            idiomaFonte = carregada?.idioma.orEmpty(),
                            onCapaClick = {
                                if (!anime?.thumbnail_url
                                        .isNullOrBlank()
                                ) {
                                    mostrarCapa = true
                                }
                            },
                        )
                        if (anime != null) {
                            // INKVERSE (auditoria 55): fileira
                            // de acoes igual a do manga (coracao
                            // da biblioteca, monitoramento e
                            // WebView; intervalo por obra nao
                            // existe no anime, fica de fora).
                            // Segurar na biblioteca escolhe as
                            // categorias, igual ao manga.
                            Row(
                                modifier = Modifier.padding(
                                    start = 16.dp,
                                    top = 8.dp,
                                    end = 16.dp,
                                ),
                            ) {
                                AcaoDetalhesAnime(
                                    rotulo = if (naBiblioteca) {
                                        "Na Biblioteca"
                                    } else {
                                        "Adicionar à biblioteca"
                                    },
                                    icone = if (naBiblioteca) {
                                        MaterialSymbols
                                            .RoundedFilled.Favorite
                                    } else {
                                        MaterialSymbols.Rounded.Favorite
                                    },
                                    ativo = naBiblioteca,
                                    onClick = {
                                        val atual = anime
                                            ?: return@AcaoDetalhesAnime
                                        escopo.launch {
                                            runCatching {
                                                val entrou = AnimeBanco
                                                    .alternarBiblioteca(
                                                        context,
                                                        fonteId,
                                                        atual,
                                                    )
                                                naBiblioteca = entrou
                                                if (entrou &&
                                                    AnimeBanco
                                                        .categorias(context)
                                                        .isNotEmpty()
                                                ) {
                                                    abrirCategorias()
                                                }
                                            }
                                        }
                                    },
                                    onLongClick = if (naBiblioteca) {
                                        { abrirCategorias() }
                                    } else {
                                        null
                                    },
                                )
                                AcaoDetalhesAnime(
                                    rotulo = "Monitoramento",
                                    icone = MaterialSymbols.Rounded.Sync,
                                    ativo = false,
                                    onClick = {
                                        mostrarMonitoramento = true
                                    },
                                )
                                val urlWeb = anime?.url?.let { url ->
                                    when {
                                        url.startsWith("http") -> url
                                        carregada?.fonte is AnimeHttpSource ->
                                            (carregada?.fonte as AnimeHttpSource)
                                                .baseUrl.trimEnd('/') + "/" +
                                                url.trimStart('/')
                                        else -> null
                                    }
                                }
                                if (urlWeb != null) {
                                    AcaoDetalhesAnime(
                                        rotulo = "WebView",
                                        icone = MaterialSymbols.Rounded.Public,
                                        ativo = false,
                                        onClick = {
                                            runCatching {
                                                context.startActivity(
                                                    Intent(
                                                        Intent.ACTION_VIEW,
                                                        Uri.parse(urlWeb),
                                                    ),
                                                )
                                            }
                                        },
                                    )
                                }
                            }
                            anime?.let { DescricaoAnime(it) }
                        }
                        if (carregando) {
                            Spacer(Modifier.height(12.dp))
                            CircularProgressIndicator(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                        }
                        erro?.let {
                            Spacer(Modifier.height(8.dp))
                            Text(
                                text = it,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.error,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                        }
                        Spacer(Modifier.height(16.dp))
                    }
""",
    ),
    (
        DETALHES,
        'temporadas com respiro lateral',
        r"""                            Text(
                                text = "Temporadas (" + temporadas.size + ")",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
                            Spacer(Modifier.height(8.dp))
                            Row(
                                modifier = Modifier.horizontalScroll(
                                    rememberScrollState(),
                                ),
""",
        r"""                            Text(
                                text = "Temporadas (" + temporadas.size + ")",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                            Spacer(Modifier.height(8.dp))
                            Row(
                                modifier = Modifier
                                    .horizontalScroll(
                                        rememberScrollState(),
                                    )
                                    .padding(horizontal = 16.dp),
""",
    ),
    (
        DETALHES,
        'contagem de episodios igual a de capitulos',
        r"""                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier.fillMaxWidth(),
                            ) {
                                Text(
                                    text = episodios.size.toString() +
                                        if (episodios.size == 1) {
                                            " episódio"
                                        } else {
                                            " episódios"
                                        },
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.Bold,
                                    modifier = Modifier.weight(1f),
                                )
""",
        r"""                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(
                                        horizontal = 16.dp,
                                        vertical = 4.dp,
                                    ),
                            ) {
                                Text(
                                    text = episodios.size.toString() +
                                        if (episodios.size == 1) {
                                        " episódio"
                                    } else {
                                        " episódios"
                                    },
                                    style = MaterialTheme.typography.titleMedium,
                                    color = MaterialTheme.colorScheme
                                        .onBackground,
                                    modifier = Modifier.weight(1f),
                                )
""",
    ),
    (
        DETALHES,
        'aviso sem episodios com respiro',
        r"""                                Text(
                                    text = "A fonte não listou nenhum episódio.",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
""",
        r"""                                Text(
                                    text = "A fonte não listou nenhum episódio.",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.padding(
                                        horizontal = 16.dp,
                                    ),
                                )
""",
    ),
    (
        DETALHES,
        'episodios com respiro lateral',
        r"""                        items(
                            episodiosOrdenados,
                            key = { it.url },
                        ) { episodio ->
                            ItemEpisodio(
                                episodio = episodio,
                                simples = listaSimples,
                                salvo = episodiosSalvos[episodio.url],
                                download = downloadsPorEpisodio[episodio.url],
                                onDownload = {
                                    val item = downloadsPorEpisodio[
                                        episodio.url,
                                    ]
                                    when {
                                        item == null ->
                                            buscarVideos(
                                                episodio,
                                                baixar = true,
                                            )
                                        item.estado ==
                                            EstadoDownloadAnime.CONCLUIDO ->
                                            dialogoBaixado =
                                                episodio to item
                                        else -> navigator.push(
                                            AnimeDownloadsRoute,
                                        )
                                    }
                                },
                                onAlternarAssistido = {
                                    val salvo = episodiosSalvos[episodio.url]
                                    if (salvo != null) {
                                        escopo.launch {
                                            runCatching {
                                                AnimeBanco.marcarAssistido(
                                                    context,
                                                    salvo.id,
                                                    !salvo.assistido,
                                                )
                                                episodiosSalvos =
                                                    AnimeBanco.episodiosSalvos(
                                                        context,
                                                        animeIdSalvo ?: -1L,
                                                    )
                                            }
                                        }
                                    }
                                },
                                onClick = { abrirEpisodio(episodio) },
                            )
                            HorizontalDivider()
                        }
                    }
""",
        r"""                        items(
                            episodiosOrdenados,
                            key = { it.url },
                        ) { episodio ->
                            Box(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            ) {
                                ItemEpisodio(
                                episodio = episodio,
                                simples = listaSimples,
                                salvo = episodiosSalvos[episodio.url],
                                download = downloadsPorEpisodio[episodio.url],
                                onDownload = {
                                    val item = downloadsPorEpisodio[
                                        episodio.url,
                                    ]
                                    when {
                                        item == null ->
                                            buscarVideos(
                                                episodio,
                                                baixar = true,
                                            )
                                        item.estado ==
                                            EstadoDownloadAnime.CONCLUIDO ->
                                            dialogoBaixado =
                                                episodio to item
                                        else -> navigator.push(
                                            AnimeDownloadsRoute,
                                        )
                                    }
                                },
                                onAlternarAssistido = {
                                    val salvo = episodiosSalvos[episodio.url]
                                    if (salvo != null) {
                                        escopo.launch {
                                            runCatching {
                                                AnimeBanco.marcarAssistido(
                                                    context,
                                                    salvo.id,
                                                    !salvo.assistido,
                                                )
                                                episodiosSalvos =
                                                    AnimeBanco.episodiosSalvos(
                                                        context,
                                                        animeIdSalvo ?: -1L,
                                                    )
                                            }
                                        }
                                    }
                                },
                                    onClick = { abrirEpisodio(episodio) },
                                )
                            }
                            HorizontalDivider(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                        }
                    }
""",
    ),
    (
        DETALHES,
        'relacionados com respiro lateral',
        r"""                            Text(
                                text = "Relacionados",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
""",
        r"""                            Text(
                                text = "Relacionados",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
""",
    ),
    (
        DETALHES,
        'grupo de relacionados com respiro',
        r"""    Column(modifier = Modifier.fillMaxWidth()) {
        if (nome.isNotBlank()) {
""",
        r"""    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp),
    ) {
        if (nome.isNotBlank()) {
""",
    ),
    (
        DETALHES,
        'cabecalho descricao acoes e capa ampliada',
        r"""@Composable
private fun CabecalhoAnime(anime: SAnime?, nomeFonte: String, idiomaFonte: String = "") {
    if (anime == null) return
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(modifier = Modifier.fillMaxWidth()) {
            Box(
                modifier = Modifier
                    .width(124.dp)
                    .aspectRatio(0.68f)
                    .clip(RoundedCornerShape(16.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                val capa = anime.thumbnail_url
                if (!capa.isNullOrBlank()) {
                    AsyncImage(
                        model = capa,
                        contentDescription = anime.title,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = anime.title.take(1).uppercase(),
                        style = MaterialTheme.typography.headlineLarge,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(16.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = anime.title,
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                )
                anime.author?.takeIf { it.isNotBlank() }?.let { autor ->
                    Spacer(Modifier.height(6.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Person,
                            contentDescription = "Autor",
                            modifier = Modifier.size(18.dp),
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            text = autor,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
                anime.artist?.takeIf {
                    it.isNotBlank() && it != anime.author
                }?.let { artista ->
                    Spacer(Modifier.height(4.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Palette,
                            contentDescription = "Artista",
                            modifier = Modifier.size(18.dp),
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            text = artista,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
                val selos = listOf(
                    rotuloStatus(anime.status),
                    nomeFonte + idiomaFonte.takeIf { it.isNotBlank() }
                        ?.let { " (" + it.uppercase() + ")" }.orEmpty(),
                ).filter { it.isNotBlank() }
                if (selos.isNotEmpty()) {
                    Spacer(Modifier.height(10.dp))
                    FlowRow(
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                        verticalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        selos.forEach { selo ->
                            Text(
                                text = selo,
                                style = MaterialTheme.typography.labelMedium,
                                fontWeight = FontWeight.SemiBold,
                                color = MaterialTheme.colorScheme
                                    .onPrimaryContainer,
                                modifier = Modifier
                                    .background(
                                        color = MaterialTheme.colorScheme
                                            .primaryContainer,
                                        shape = RoundedCornerShape(50),
                                    )
                                    .padding(horizontal = 10.dp, vertical = 4.dp),
                            )
                        }
                    }
                }
            }
        }
        val descricao = anime.description?.takeIf { it.isNotBlank() }
        if (descricao != null) {
            var expandida by remember(anime.url) { mutableStateOf(false) }
            Spacer(Modifier.height(14.dp))
            Text(
                text = descricao,
                style = MaterialTheme.typography.bodyMedium,
                maxLines = if (expandida) Int.MAX_VALUE else 4,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.clickable { expandida = !expandida },
            )
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { expandida = !expandida },
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    imageVector = if (expandida) {
                        MaterialSymbols.Rounded.KeyboardArrowUp
                    } else {
                        MaterialSymbols.Rounded.KeyboardArrowDown
                    },
                    contentDescription = if (expandida) {
                        "Recolher sinopse"
                    } else {
                        "Expandir sinopse"
                    },
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        val generos = runCatching { anime.getGenres() }.getOrNull().orEmpty()
        if (generos.isNotEmpty()) {
            Spacer(Modifier.height(10.dp))
            Row(
                modifier = Modifier.horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                generos.forEach { genero ->
                    Text(
                        text = genero,
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        softWrap = false,
                        modifier = Modifier
                            .background(
                                color = MaterialTheme.colorScheme
                                    .surfaceContainerHighest,
                                shape = RoundedCornerShape(50),
                            )
                            .padding(horizontal = 10.dp, vertical = 4.dp),
                    )
                }
            }
        }
    }
}

@Composable
private fun AcaoDetalhesAnime(
    rotulo: String,
    icone: androidx.compose.ui.graphics.vector.ImageVector,
    ativo: Boolean,
    onClick: () -> Unit,
) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 4.dp),
    ) {
        Icon(
            imageVector = icone,
            contentDescription = rotulo,
            tint = if (ativo) {
                MaterialTheme.colorScheme.primary
            } else {
                MaterialTheme.colorScheme.onSurfaceVariant
            },
        )
        Spacer(Modifier.height(4.dp))
        Text(
            text = rotulo,
            style = MaterialTheme.typography.labelMedium,
            color = if (ativo) {
                MaterialTheme.colorScheme.primary
            } else {
                MaterialTheme.colorScheme.onSurfaceVariant
            },
            maxLines = 1,
            softWrap = false,
        )
    }
}

""",
        r"""// INKVERSE (auditoria 55): cabecalho igual ao do manga
// (MangaInfoBox): fundo com a capa borrada e degrade, capa
// de 100dp no formato livro clicavel pra ampliar, titulo,
// autor, artista e status - fonte com os mesmos icones e
// tamanhos. A descricao e os generos sairam daqui pra
// depois da fileira de acoes, igual ao manga.
@Composable
private fun CabecalhoAnime(
    anime: SAnime?,
    nomeFonte: String,
    idiomaFonte: String = "",
    onCapaClick: () -> Unit,
) {
    if (anime == null) return
    Box(modifier = Modifier.fillMaxWidth()) {
        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            val coresDegrade = listOf(
                Color.Transparent,
                MaterialTheme.colorScheme.background,
            )
            AsyncImage(
                model = capa,
                contentDescription = null,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .matchParentSize()
                    .drawWithContent {
                        drawContent()
                        drawRect(
                            brush = Brush.verticalGradient(
                                colors = coresDegrade,
                            ),
                        )
                    }
                    .blur(4.dp)
                    .alpha(0.2f),
            )
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 16.dp, top = 16.dp, end = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            MangaCover.Book(
                modifier = Modifier
                    .sizeIn(maxWidth = 100.dp)
                    .align(Alignment.Top),
                data = capa,
                contentDescription = "Capa do anime",
                onClick = onCapaClick,
            )
            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(2.dp),
            ) {
                Text(
                    text = anime.title.ifBlank { "Anime" },
                    style = MaterialTheme.typography.titleLarge,
                )
                Spacer(Modifier.height(2.dp))
                Row(
                    modifier = Modifier.secondaryItemAlpha(),
                    horizontalArrangement = Arrangement.spacedBy(4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Person,
                        contentDescription = null,
                        modifier = Modifier.size(16.dp),
                    )
                    Text(
                        text = anime.author?.takeIf { it.isNotBlank() }
                            ?: "Autor desconhecido",
                        style = MaterialTheme.typography.titleSmall,
                    )
                }
                anime.artist?.takeIf {
                    it.isNotBlank() && it != anime.author
                }?.let { artista ->
                    Row(
                        modifier = Modifier.secondaryItemAlpha(),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.RoundedFilled.Brush,
                            contentDescription = null,
                            modifier = Modifier.size(16.dp),
                        )
                        Text(
                            text = artista,
                            style = MaterialTheme.typography.titleSmall,
                        )
                    }
                }
                Spacer(Modifier.height(2.dp))
                Row(
                    modifier = Modifier.secondaryItemAlpha(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = iconeStatusAnime(anime.status),
                        contentDescription = null,
                        modifier = Modifier
                            .padding(end = 4.dp)
                            .size(16.dp),
                    )
                    Text(
                        text = rotuloStatus(anime.status),
                        style = MaterialTheme.typography.bodyMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    val fonteRotulo = nomeFonte +
                        idiomaFonte.takeIf { it.isNotBlank() }
                            ?.let { " (" + it.uppercase() + ")" }
                            .orEmpty()
                    if (fonteRotulo.isNotBlank()) {
                        Text(
                            text = " \u2022 ",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = fonteRotulo,
                            style = MaterialTheme.typography.bodyMedium,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        }
    }
}

private fun iconeStatusAnime(
    status: Int,
): androidx.compose.ui.graphics.vector.ImageVector = when (status) {
    SAnime.ONGOING -> MaterialSymbols.Rounded.Schedule
    SAnime.COMPLETED -> MaterialSymbols.Rounded.DoneAll
    SAnime.LICENSED -> MaterialSymbols.Rounded.AttachMoney
    SAnime.PUBLISHING_FINISHED -> MaterialSymbols.Rounded.Check
    SAnime.CANCELLED -> MaterialSymbols.Rounded.Close
    SAnime.ON_HIATUS -> MaterialSymbols.RoundedFilled.Pause
    SAnime.UPCOMING -> MaterialSymbols.Rounded.HourglassEmpty
    else -> MaterialSymbols.Rounded.Block
}

// INKVERSE (auditoria 55): sinopse expansivel e generos
// igual ao manga (ExpandableMangaDescription): 3 linhas
// recolhida com setinha sobre degrade, generos em pilulas
// rolaveis recolhida e quebrando linha expandida. Tocar
// num genero copia o genero, igual ao menu do manga.
@Composable
private fun DescricaoAnime(anime: SAnime) {
    val context = LocalContext.current
    var expandida by remember(anime.url) { mutableStateOf(false) }
    val descricao = anime.description?.takeIf { it.isNotBlank() }
        ?: "Sem descrição."
    val generos = runCatching { anime.getGenres() }.getOrNull().orEmpty()
    Column(modifier = Modifier.fillMaxWidth()) {
        Text(
            text = descricao,
            style = MaterialTheme.typography.bodyMedium,
            maxLines = if (expandida) Int.MAX_VALUE else 3,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .padding(top = 8.dp)
                .padding(horizontal = 16.dp)
                .secondaryItemAlpha()
                .clickable { expandida = !expandida },
        )
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(24.dp)
                .background(
                    Brush.verticalGradient(
                        colors = listOf(
                            Color.Transparent,
                            MaterialTheme.colorScheme.background,
                        ),
                    ),
                )
                .clickable { expandida = !expandida },
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = if (expandida) {
                    MaterialSymbols.Rounded.KeyboardArrowUp
                } else {
                    MaterialSymbols.Rounded.KeyboardArrowDown
                },
                contentDescription = if (expandida) {
                    "Recolher sinopse"
                } else {
                    "Expandir sinopse"
                },
                tint = MaterialTheme.colorScheme.onBackground,
            )
        }
        if (generos.isNotEmpty()) {
            Box(
                modifier = Modifier
                    .padding(top = 8.dp)
                    .padding(vertical = 12.dp)
                    .fillMaxWidth(),
            ) {
                if (expandida) {
                    FlowRow(
                        modifier = Modifier.padding(horizontal = 16.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        generos.forEach { genero ->
                            PilulaGeneroAnime(genero) {
                                context.copyToClipboard(genero, genero)
                            }
                        }
                    }
                } else {
                    LazyRow(
                        contentPadding = androidx.compose.foundation
                            .layout.PaddingValues(horizontal = 16.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        items(items = generos) { genero ->
                            PilulaGeneroAnime(genero) {
                                context.copyToClipboard(genero, genero)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun PilulaGeneroAnime(genero: String, onClick: () -> Unit) {
    CompositionLocalProvider(
        LocalMinimumInteractiveComponentSize provides 0.dp,
    ) {
        SuggestionChip(
            modifier = Modifier.padding(vertical = 4.dp),
            onClick = onClick,
            label = {
                Text(
                    text = TraducaoAutomatica.textoTraduzido(genero),
                    style = MaterialTheme.typography.bodySmall,
                )
            },
        )
    }
}

// INKVERSE (auditoria 55): botao da fileira igual ao do
// manga (MangaActionButton): largura igual pra todos,
// icone de 20dp, rotulo de 12sp centralizado e cor apagada
// quando inativo.
@Composable
private fun androidx.compose.foundation.layout.RowScope.AcaoDetalhesAnime(
    rotulo: String,
    icone: androidx.compose.ui.graphics.vector.ImageVector,
    ativo: Boolean,
    onClick: () -> Unit,
    onLongClick: (() -> Unit)? = null,
) {
    val cor = if (ativo) {
        MaterialTheme.colorScheme.primary
    } else {
        MaterialTheme.colorScheme.onSurface.copy(alpha = 0.38f)
    }
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .weight(1f)
            .combinedClickable(
                onClick = onClick,
                onLongClick = onLongClick,
            )
            .padding(vertical = 8.dp),
    ) {
        Icon(
            imageVector = icone,
            contentDescription = rotulo,
            tint = cor,
            modifier = Modifier.size(20.dp),
        )
        Spacer(Modifier.height(4.dp))
        Text(
            text = rotulo,
            color = cor,
            fontSize = 12.sp,
            textAlign = TextAlign.Center,
        )
    }
}

// INKVERSE (auditoria 55): capa ampliada igual a do manga
// (MangaCoverDialog): tela cheia, tocar fecha, pilulas
// embaixo com fechar de um lado e compartilhar/salvar do
// outro. Editar capa nao existe no anime, fica de fora.
@Composable
private fun DialogoCapaAnime(anime: SAnime, onFechar: () -> Unit) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var ocupado by remember { mutableStateOf(false) }
    Dialog(
        onDismissRequest = onFechar,
        properties = DialogProperties(
            usePlatformDefaultWidth = false,
            decorFitsSystemWindows = false,
        ),
    ) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Color.Black.copy(alpha = 0.92f)),
        ) {
            AsyncImage(
                model = anime.thumbnail_url,
                contentDescription = anime.title,
                contentScale = ContentScale.Fit,
                modifier = Modifier
                    .fillMaxSize()
                    .clickable(onClick = onFechar),
            )
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .align(Alignment.BottomCenter)
                    .padding(4.dp)
                    .navigationBarsPadding(),
            ) {
                PilulaAcoesCapa {
                    IconButton(onClick = onFechar) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Close,
                            contentDescription = "Fechar",
                        )
                    }
                }
                Spacer(Modifier.weight(1f))
                PilulaAcoesCapa {
                    IconButton(
                        enabled = !ocupado,
                        onClick = {
                            ocupado = true
                            escopo.launch {
                                val ok = compartilharCapaAnime(
                                    context,
                                    anime,
                                )
                                ocupado = false
                                if (!ok) {
                                    context.toast(
                                        "Não consegui compartilhar a capa.",
                                    )
                                }
                            }
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Share,
                            contentDescription = "Compartilhar capa",
                        )
                    }
                    IconButton(
                        enabled = !ocupado,
                        onClick = {
                            ocupado = true
                            escopo.launch {
                                val ok = salvarCapaAnime(context, anime)
                                ocupado = false
                                context.toast(
                                    if (ok) {
                                        "Capa salva na galeria."
                                    } else {
                                        "Não consegui salvar a capa."
                                    },
                                )
                            }
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Save,
                            contentDescription = "Salvar capa",
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun PilulaAcoesCapa(
    conteudo: @Composable () -> Unit,
) {
    Row(
        modifier = Modifier
            .clip(MaterialTheme.shapes.extraLarge)
            .background(
                MaterialTheme.colorScheme.background.copy(alpha = 0.95f),
            ),
    ) {
        conteudo()
    }
}

private suspend fun bitmapDaCapa(
    context: Context,
    capa: String?,
): Bitmap? {
    if (capa.isNullOrBlank()) return null
    return withContext(Dispatchers.IO) {
        runCatching {
            val pedido = ImageRequest.Builder(context)
                .data(capa)
                .size(Size.ORIGINAL)
                .build()
            context.imageLoader.execute(pedido).image
                ?.asDrawable(context.resources)
                ?.getBitmapOrNull()
        }.getOrNull()
    }
}

private fun nomeArquivoCapa(anime: SAnime): String {
    val limpo = anime.title
        .replace(Regex("[^A-Za-z0-9._-]"), "_")
        .trim('_', '.')
        .take(80)
    return limpo.ifBlank { "capa-anime" } + ".png"
}

private suspend fun salvarCapaAnime(
    context: Context,
    anime: SAnime,
): Boolean {
    val bitmap = bitmapDaCapa(context, anime.thumbnail_url)
        ?: return false
    return withContext(Dispatchers.IO) {
        runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val valores = ContentValues().apply {
                    put(
                        MediaStore.MediaColumns.DISPLAY_NAME,
                        nomeArquivoCapa(anime),
                    )
                    put(MediaStore.MediaColumns.MIME_TYPE, "image/png")
                    put(
                        MediaStore.MediaColumns.RELATIVE_PATH,
                        Environment.DIRECTORY_PICTURES + "/INKVERSE",
                    )
                }
                val destino = context.contentResolver.insert(
                    MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                    valores,
                ) ?: return@runCatching false
                context.contentResolver.openOutputStream(destino)
                    ?.use { saida ->
                        bitmap.compress(
                            Bitmap.CompressFormat.PNG,
                            100,
                            saida,
                        )
                    } ?: return@runCatching false
                true
            } else {
                val pasta = File(
                    context.getExternalFilesDir(
                        Environment.DIRECTORY_PICTURES,
                    ),
                    "INKVERSE",
                )
                pasta.mkdirs()
                File(pasta, nomeArquivoCapa(anime))
                    .outputStream()
                    .use { saida ->
                        bitmap.compress(
                            Bitmap.CompressFormat.PNG,
                            100,
                            saida,
                        )
                    }
                true
            }
        }.getOrDefault(false)
    }
}

private suspend fun compartilharCapaAnime(
    context: Context,
    anime: SAnime,
): Boolean {
    val bitmap = bitmapDaCapa(context, anime.thumbnail_url)
        ?: return false
    val arquivo = withContext(Dispatchers.IO) {
        runCatching {
            val pasta = File(context.cacheDir, "capas-anime")
            pasta.mkdirs()
            val destino = File(pasta, nomeArquivoCapa(anime))
            destino.outputStream().use { saida ->
                bitmap.compress(Bitmap.CompressFormat.PNG, 100, saida)
            }
            destino
        }.getOrNull()
    } ?: return false
    return runCatching {
        val uri = FileProvider.getUriForFile(
            context,
            context.packageName + ".provider",
            arquivo,
        )
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "image/png"
            putExtra(Intent.EXTRA_STREAM, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        context.startActivity(
            Intent.createChooser(intent, "Compartilhar capa"),
        )
        true
    }.getOrDefault(false)
}

""",
    ),
    (
        DETALHES,
        'rotulos de status iguais aos do manga',
        r"""private fun rotuloStatus(status: Int): String = when (status) {
    SAnime.ONGOING -> "Em lançamento"
    SAnime.COMPLETED -> "Completo"
    SAnime.LICENSED -> "Licenciado"
    SAnime.PUBLISHING_FINISHED -> "Publicação encerrada"
    SAnime.CANCELLED -> "Cancelado"
    SAnime.ON_HIATUS -> "Em hiato"
    SAnime.UPCOMING -> "Em breve"
    else -> ""
}
""",
        r"""private fun rotuloStatus(status: Int): String = when (status) {
    SAnime.ONGOING -> "Em andamento"
    SAnime.COMPLETED -> "Concluído"
    SAnime.LICENSED -> "Licenciado"
    SAnime.PUBLISHING_FINISHED -> "Publicação finalizada"
    SAnime.CANCELLED -> "Cancelado"
    SAnime.ON_HIATUS -> "Em hiato"
    SAnime.UPCOMING -> "Em breve"
    else -> "Desconhecido"
}
""",
    ),
]


def main() -> int:
    for arquivo, nome, antes, depois in EDICOES:
        destino = RAIZ / arquivo
        if not destino.exists():
            print("ERRO: arquivo nao encontrado:", arquivo)
            return 1
        texto = destino.read_text(encoding="utf-8")
        if depois in texto:
            print("ja aplicado, pulando:", nome)
            continue
        if antes not in texto:
            print("ERRO: ancora nao encontrada em", arquivo, ":", nome)
            return 1
        destino.write_text(texto.replace(antes, depois, 1), encoding="utf-8")
        print("aplicado:", nome)
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
