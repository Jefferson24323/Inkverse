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
import androidx.compose.material3.Checkbox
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
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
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
    // INKVERSE pacote 310: busca segurada no
    // estado do catalogo, nao em remember local.
    var buscaAnime by estado.buscaAnimeMigrar
    var escolhido by remember { mutableStateOf<AnimeSalvo?>(null) }
    // INKVERSE pacote 190: selecao pra migrar em lote,
    // igual ao fluxo do AniZen (selecionar animes ->
    // selecionar fonte de destino -> migrar).
    var selecionados by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var lote by remember {
        mutableStateOf<List<AnimeSalvo>?>(null)
    }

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
    // INKVERSE pacote 190: fonte nao instalada resolve
    // nome/idioma/icone pelo catalogo das lojas
    // cadastradas (id da fonte no indice; sem id, o id
    // gerado do nome/idioma), em vez de mostrar so o
    // numero. Sem catalogo, rotulo legivel em portugues.
    val catalogoPorFonte = remember(estado.extensoes) {
        val mapa =
            mutableMapOf<Long, Pair<ExtensaoAnime, FonteCatalogoAnime?>>()
        fun guardar(
            id: Long,
            valor: Pair<ExtensaoAnime, FonteCatalogoAnime?>,
        ) {
            if (id > 0 && id !in mapa) {
                mapa[id] = valor
            }
        }
        estado.extensoes.forEach { extensao ->
            extensao.fontesDoCatalogo.forEach { fonte ->
                guardar(fonte.id, extensao to fonte)
            }
            extensao.fontesDoCatalogo.forEach { fonte ->
                for (versaoId in 1..3) {
                    guardar(
                        idGeradoFonteAnime(
                            fonte.nome,
                            fonte.idioma,
                            versaoId,
                        ),
                        extensao to fonte,
                    )
                }
            }
            for (versaoId in 1..3) {
                guardar(
                    idGeradoFonteAnime(
                        extensao.nome,
                        extensao.idioma,
                        versaoId,
                    ),
                    extensao to null,
                )
            }
        }
        mapa
    }
    val linhas = contagens.entries
        .filter { it.value > 0 }
        .map { (fonteId, total) ->
            LinhaMigracaoAnime(
                fonteId = fonteId,
                total = total,
                carregada = estado.fontesCarregadas
                    .firstOrNull { it.id == fonteId },
                catalogo = catalogoPorFonte[fonteId],
            )
        }
        .filter { linha ->
            busca.isBlank() ||
                linha.nomeExibido
                    .contains(busca, ignoreCase = true)
        }
        .let { lista ->
            when (ordenacao) {
                1 -> lista.sortedBy {
                    it.nomeExibido.lowercase()
                }
                else -> lista.sortedByDescending { it.total }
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
                    items(linhas, key = { it.fonteId }) { linha ->
                        val fonteId = linha.fonteId
                        val total = linha.total
                        val carregada = linha.carregada
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    fonteEscolhida = fonteId to
                                        linha.nomeExibido
                                    buscaAnime = ""
                                    selecionados = emptySet()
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
                                nome = linha.nomeExibido,
                                iconeUrl = linha.catalogo
                                    ?.first?.iconeUrl,
                                pacoteInstalado = carregada?.pacote,
                            )
                            Column(
                                modifier = Modifier
                                    .padding(horizontal = 16.dp)
                                    .weight(1f),
                            ) {
                                Text(
                                    text = linha.nome.ifBlank {
                                        stringResource(
                                            MR.strings
                                                .ink_fonte_nao_instalada,
                                        )
                                    },
                                    style = MaterialTheme.typography
                                        .bodyMedium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                Text(
                                    text = when {
                                        carregada != null ->
                                            rotuloIdioma(
                                                carregada.idioma,
                                            )
                                        linha.catalogo != null ->
                                            rotuloIdioma(
                                                linha.idioma,
                                            ) + " \u2022 " +
                                                stringResource(
                                                    MR.strings
                                                        .not_installed,
                                                )
                                        else -> stringResource(
                                            MR.strings
                                                .ink_fonte_nao_instalada_migrar,
                                        )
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
        // INKVERSE pacote 264: migrar em tela cheia,
        // pedido dele com print ("deixa tela cheia").
        Dialog(
            onDismissRequest = { fonteEscolhida = null },
            properties = DialogProperties(
                usePlatformDefaultWidth = false,
            ),
        ) {
            Surface(
                modifier = Modifier.fillMaxSize(),
                color = MaterialTheme.colorScheme.surface,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(20.dp),
                ) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_migrar_de_fonte,
                            fonte.second,
                        ),
                        style = MaterialTheme.typography
                            .headlineSmall,
                    )
                    Spacer(Modifier.height(12.dp))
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
                                text = stringResource(
                                    MR.strings
                                        .ink_animes_nesta_fonte_toque,
                                    animes.size.toString(),
                                ),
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
                            Spacer(Modifier.height(4.dp))
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                TextButton(
                                    onClick = {
                                        selecionados =
                                            visiveis
                                                .map { it.id }
                                                .toSet()
                                    },
                                ) {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .ink_selecionar_todos,
                                        ),
                                    )
                                }
                                if (selecionados.isNotEmpty()) {
                                    TextButton(
                                        onClick = {
                                            selecionados = emptySet()
                                        },
                                    ) {
                                        Text(
                                            stringResource(
                                                MR.strings
                                                    .ink_limpar_selecao,
                                            ),
                                        )
                                    }
                                }
                            }
                            // INKVERSE pacote 264: lista na
                            // altura inteira da tela.
                            LazyColumn(
                                modifier = Modifier
                                    .weight(1f)
                                    .fillMaxWidth(),
                            ) {
                                items(
                                    // INKVERSE pacote 264: sem
                                    // corte de 200.
                                    visiveis,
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
                                        Checkbox(
                                            checked = anime.id in
                                                selecionados,
                                            onCheckedChange = { marcado ->
                                                selecionados =
                                                    if (marcado) {
                                                        selecionados +
                                                            anime.id
                                                    } else {
                                                        selecionados -
                                                            anime.id
                                                    }
                                            },
                                        )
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
                                            contentAlignment =
                                            Alignment.Center,
                                        ) {
                                            // Capa salva no banco
                                            // (customizada ou da
                                            // fonte); sem capa, a
                                            // inicial do titulo em
                                            // vez de caixa vazia.
                                            if (!anime.capa
                                                    .isNullOrBlank()
                                            ) {
                                                AsyncImage(
                                                    // INKVERSE pacote 353: capa com a fonte
                                                    // junto, nao a URL crua (340).
                                                    model = CapaFonteAnime(
                                                        fonteId = anime.fonteId,
                                                        url = anime.capa.orEmpty(),
                                                        naBiblioteca = true,
                                                    ),
                                                    contentDescription =
                                                    null,
                                                    contentScale =
                                                    ContentScale.Crop,
                                                    modifier = Modifier
                                                        .fillMaxSize(),
                                                )
                                            } else {
                                                Text(
                                                    text = anime.titulo
                                                        .firstOrNull()
                                                        ?.uppercase()
                                                        ?: "?",
                                                    style = MaterialTheme
                                                        .typography
                                                        .titleMedium,
                                                    color = MaterialTheme
                                                        .colorScheme
                                                        .onSurfaceVariant,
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
                        }
                    }
                    // INKVERSE pacote 264: botoes fixos
                    // embaixo da tela cheia.
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.End,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        TextButton(
                            onClick = { fonteEscolhida = null },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_fechar,
                                ),
                            )
                        }
                        if (selecionados.isNotEmpty()) {
                            TextButton(
                                onClick = {
                                    lote = animes.filter {
                                        it.id in selecionados
                                    }
                                    fonteEscolhida = null
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_migrar_selecionados,
                                        selecionados.size
                                            .toString(),
                                    ),
                                )
                            }
                        }
                    }
                }
            }
        }
    }
    escolhido?.let { anime ->
        DialogoMigracaoAnime(
            fonteAtualId = anime.fonteId,
            fonteAtualNome = estado.fontesCarregadas
                .firstOrNull { it.id == anime.fonteId }?.nome
                ?: catalogoPorFonte[anime.fonteId]
                    ?.let { (extensao, fonte) ->
                        fonte?.nome?.takeIf { it.isNotBlank() }
                            ?: extensao.nome
                    }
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
    lote?.let { lista ->
        val origemId = lista.firstOrNull()?.fonteId ?: -1L
        DialogoMigracaoLoteAnime(
            animes = lista,
            fonteOrigemId = origemId,
            onFechar = { lote = null },
            onConcluido = { migrados ->
                contagens = contagens.mapValues { (id, total) ->
                    if (id == origemId) {
                        (total - migrados.size).coerceAtLeast(0)
                    } else {
                        total
                    }
                }
                animes = animes.filterNot { it.id in migrados }
                selecionados = selecionados - migrados
            },
        )
    }
}

// INKVERSE pacote 190: linha da lista do Migrar com o
// nome resolvido (fonte carregada, senao catalogo da
// loja, senao vazio pra tela mostrar o rotulo legivel).
private data class LinhaMigracaoAnime(
    val fonteId: Long,
    val total: Long,
    val carregada: FonteAnimeCarregada?,
    val catalogo: Pair<ExtensaoAnime, FonteCatalogoAnime?>?,
) {
    val nome: String
        get() = carregada?.nome
            ?: catalogo?.second?.nome?.takeIf { it.isNotBlank() }
            ?: catalogo?.first?.nome
            ?: ""

    val nomeExibido: String
        get() = nome.ifBlank { "Fonte não instalada" }

    val idioma: String
        get() = carregada?.idioma
            ?: catalogo?.second?.idioma?.takeIf { it.isNotBlank() }
            ?: catalogo?.first?.idioma
            ?: ""
}
