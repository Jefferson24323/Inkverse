package eu.kanade.tachiyomi.ui.browse.anime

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
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Info
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

@Composable
internal fun AnimeMigrarContent(
    estado: AnimeCatalogoState,
    contentPadding: PaddingValues,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val navigator = LocalNavigator.current
    var carregando by remember { mutableStateOf(true) }
    var contagens by remember {
        mutableStateOf<Map<Long, Long>>(emptyMap())
    }
    var ordenacao by remember { mutableStateOf(0) }
    // INKVERSE (auditoria 69): fonte escolhida pelo
    // id + nome, pra fonte nao instalada tambem abrir
    // a lista dos animes salvos dela.
    var fonteEscolhida by remember {
        mutableStateOf<Pair<Long, String>?>(null)
    }
    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }
    var carregandoAnimes by remember { mutableStateOf(false) }
    var erroAnimes by remember { mutableStateOf(false) }
    var buscaAnime by remember { mutableStateOf("") }
    var escolhido by remember { mutableStateOf<AnimeSalvo?>(null) }

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
        try {
            contagens = withContext(Dispatchers.IO) {
                AnimeBanco.contagemBibliotecaPorFonte(context)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            contagens = emptyMap()
        }
        carregando = false
    }
    ObservarInstalacoesAnime(estado)

    val busca = estado.buscaMigrar.orEmpty()
    val linhas = contagens.entries
        .filter { it.value > 0 }
        .map { (fonteId, total) ->
            val carregada = estado.fontesCarregadas
                .firstOrNull { it.id == fonteId }
            Triple(fonteId, total, carregada)
        }
        .filter { (_, _, carregada) ->
            busca.isBlank() ||
                (carregada?.nome ?: "Fonte não instalada")
                    .contains(busca, ignoreCase = true)
        }
        .let { lista ->
            when (ordenacao) {
                1 -> lista.sortedBy {
                    (it.third?.nome ?: "Fonte não instalada")
                        .lowercase()
                }
                else -> lista.sortedByDescending { it.second }
            }
        }

    Column(modifier = Modifier.fillMaxSize()) {
        Text(
            text = stringResource(MR.strings.ink_selecione_fonte_da_qual_migrar),
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier.padding(
                horizontal = 16.dp,
                vertical = 12.dp,
            ),
        )
        Row(
            modifier = Modifier.padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            FilterChip(
                selected = ordenacao == 0,
                onClick = { ordenacao = 0 },
                label = { Text(stringResource(MR.strings.ink_mais_animes)) },
            )
            FilterChip(
                selected = ordenacao == 1,
                onClick = { ordenacao = 1 },
                label = { Text(stringResource(MR.strings.ink_nome_a_z)) },
            )
        }
        Spacer(Modifier.height(8.dp))
        when {
            carregando || estado.carregandoFontes -> {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator()
                }
            }
            linhas.isEmpty() -> {
                Text(
                    text = stringResource(MR.strings.ink_nenhuma_fonte_animes_biblioteca_migrar),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp),
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        bottom = contentPadding
                            .calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    items(linhas, key = { it.first }) { linha ->
                        val fonteId = linha.first
                        val total = linha.second
                        val carregada = linha.third
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    fonteEscolhida = fonteId to
                                        (
                                            carregada?.nome
                                                ?: "Fonte não instalada"
                                            )
                                    buscaAnime = ""
                                    animes = emptyList()
                                    erroAnimes = false
                                    carregandoAnimes = true
                                    escopo.launch {
                                        try {
                                            animes = withContext(
                                                Dispatchers.IO,
                                            ) {
                                                AnimeBanco
                                                    .bibliotecaDaFonte(
                                                        context,
                                                        fonteId,
                                                    )
                                            }
                                        } catch (
                                            e: CancellationException,
                                        ) {
                                            throw e
                                        } catch (e: Exception) {
                                            animes = emptyList()
                                            erroAnimes = true
                                        }
                                        carregandoAnimes = false
                                    }
                                }
                                .padding(
                                    horizontal = 16.dp,
                                    vertical = 8.dp,
                                ),
                        ) {
                            IconeExtensao(
                                nome = carregada?.nome ?: "?",
                                iconeUrl = null,
                                pacoteInstalado = carregada?.pacote,
                            )
                            Column(
                                modifier = Modifier
                                    .padding(horizontal = 16.dp)
                                    .weight(1f),
                            ) {
                                Text(
                                    text = carregada?.nome
                                        ?: stringResource(MR.strings.ink_fonte_nao_instalada),
                                    style = MaterialTheme.typography
                                        .bodyMedium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                Text(
                                    text = if (carregada != null) {
                                        rotuloIdioma(carregada.idioma)
                                    } else {
                                        "Toque pra ver e migrar " +
                                            "estes animes"
                                    },
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                            }
                            Surface(
                                shape = RoundedCornerShape(50),
                                color = MaterialTheme.colorScheme
                                    .primaryContainer,
                            ) {
                                Text(
                                    text = total.toString(),
                                    style = MaterialTheme.typography
                                        .labelMedium,
                                    fontWeight = FontWeight.Bold,
                                    color = MaterialTheme.colorScheme
                                        .onPrimaryContainer,
                                    modifier = Modifier.padding(
                                        horizontal = 10.dp,
                                        vertical = 4.dp,
                                    ),
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    fonteEscolhida?.let { fonte ->
        val visiveis = if (buscaAnime.isBlank()) {
            animes
        } else {
            animes.filter {
                it.titulo.contains(buscaAnime, ignoreCase = true)
            }
        }
        AlertDialog(
            onDismissRequest = { fonteEscolhida = null },
            title = { Text("Migrar de " + fonte.second) },
            text = {
                Column {
                    when {
                        carregandoAnimes -> {
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(20.dp),
                                )
                                Spacer(Modifier.width(12.dp))
                                Text(stringResource(MR.strings.ink_lendo_sua_biblioteca))
                            }
                        }
                        erroAnimes -> {
                            Text(
                                text = stringResource(MR.strings.ink_nao_consegui_ler_animes_desta_fonte),
                            )
                        }
                        animes.isEmpty() -> {
                            Text(
                                text = stringResource(MR.strings.ink_nenhum_anime_biblioteca_nesta_fonte),
                            )
                        }
                        else -> {
                            Text(
                                text = animes.size.toString() +
                                    " anime(s) na biblioteca " +
                                    "nesta fonte. Toque no anime " +
                                    "pra migrar pra outra fonte, " +
                                    "ou no i pra ver os detalhes " +
                                    "salvos.",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                            Spacer(Modifier.height(8.dp))
                            OutlinedTextField(
                                value = buscaAnime,
                                onValueChange = { buscaAnime = it },
                                label = { Text(stringResource(MR.strings.ink_buscar_pelo_titulo)) },
                                singleLine = true,
                                modifier = Modifier.fillMaxWidth(),
                            )
                            Spacer(Modifier.height(8.dp))
                            LazyColumn(
                                modifier = Modifier.height(320.dp),
                            ) {
                                items(
                                    visiveis.take(200),
                                    key = { it.id },
                                ) { anime ->
                                    Row(
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable {
                                                escolhido = anime
                                                fonteEscolhida = null
                                            }
                                            .padding(vertical = 6.dp),
                                    ) {
                                        Box(
                                            modifier = Modifier
                                                .width(42.dp)
                                                .height(60.dp)
                                                .clip(
                                                    RoundedCornerShape(
                                                        6.dp,
                                                    ),
                                                )
                                                .background(
                                                    MaterialTheme
                                                        .colorScheme
                                                        .surfaceVariant,
                                                ),
                                        ) {
                                            if (!anime.capa
                                                    .isNullOrBlank()
                                            ) {
                                                AsyncImage(
                                                    model = anime.capa,
                                                    contentDescription =
                                                    null,
                                                    contentScale =
                                                    ContentScale.Crop,
                                                    modifier = Modifier
                                                        .fillMaxSize(),
                                                )
                                            }
                                        }
                                        Spacer(Modifier.width(12.dp))
                                        Text(
                                            text = anime.titulo,
                                            style = MaterialTheme
                                                .typography.bodyMedium,
                                            maxLines = 2,
                                            overflow = TextOverflow.Ellipsis,
                                            modifier = Modifier.weight(1f),
                                        )
                                        IconButton(
                                            onClick = {
                                                fonteEscolhida = null
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        anime.fonteId,
                                                        anime.url,
                                                    ),
                                                )
                                            },
                                        ) {
                                            Icon(
                                                imageVector =
                                                MaterialSymbols.Rounded
                                                    .Info,
                                                contentDescription =
                                                stringResource(MR.strings.ink_ver_detalhes_salvos),
                                            )
                                        }
                                    }
                                }
                            }
                            if (visiveis.size > 200) {
                                Text(
                                    text = stringResource(MR.strings.ink_mostrando_primeiros_200_busca),
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
                                )
                            }
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { fonteEscolhida = null }) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
            },
        )
    }
    escolhido?.let { anime ->
        DialogoMigracaoAnime(
            fonteAtualId = anime.fonteId,
            fonteAtualNome = estado.fontesCarregadas
                .firstOrNull { it.id == anime.fonteId }?.nome
                ?: "Fonte não instalada",
            animeAtual = SAnime.create().apply {
                url = anime.url
                title = anime.titulo
                thumbnail_url = anime.capa
            },
            animeAtualId = anime.id,
            onFechar = { escolhido = null },
            onConcluido = { _, _ ->
                contagens = contagens.mapValues { (id, total) ->
                    if (id == anime.fonteId && total > 0) {
                        total - 1
                    } else {
                        total
                    }
                }
            },
            onAbrirDestino = { fonteDestinoId, urlDestino ->
                escolhido = null
                navigator.push(
                    AnimeDetailsRoute(fonteDestinoId, urlDestino),
                )
            },
        )
    }
}
