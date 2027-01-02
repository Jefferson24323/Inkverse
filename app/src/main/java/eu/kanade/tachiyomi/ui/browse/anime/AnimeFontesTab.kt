package eu.kanade.tachiyomi.ui.browse.anime

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TextField
import androidx.compose.material3.TextFieldDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.util.system.toast
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.AnimeSourceRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Keep
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.RocketLaunch
import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.roundedfilled.Keep
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

/** Fonte instalada já resolvida pra exibição (nome, idioma, ícone). */
internal data class FonteAnime(
    val pacote: String,
    val nome: String,
    val idioma: String,
    val adulta: Boolean,
    val iconeUrl: String?,
    // Fase 2b: id da fonte carregada (null = extensao com erro).
    val fonteId: Long? = null,
    val erro: String? = null,
    // Site da fonte no catalogo, pra tela de configuracoes
    // do INKVERSE (auditoria 54).
    val siteUrl: String? = null,
    // Selo da referencia: "MIXED" (verde) ou "18+" (vermelho).
    val aviso: String? = null,
    val suportaRecentes: Boolean = true,
    // Nome da extensao, quando difere do nome da fonte
    // (subtitulo "Multiplos - Nyaa (Torrent) MIXED").
    val nomeExtensao: String? = null,
) {
    val chave: String get() = pacote + "|" + (fonteId?.toString() ?: nome)
    val chaveFixada: String get() = fonteId?.let { "fonte:" + it } ?: pacote
}

// INKVERSE (auditoria 51): observa instalacao/remocao de
// extensao e o retorno pra tela (voltar do instalador do
// Android), pra fonte nova aparecer em Instalada e em
// Fontes sem reiniciar o app.
@Composable
internal fun ObservarInstalacoesAnime(estado: AnimeCatalogoState) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        estado.recarregarInstaladas(context, escopo)
        // INKVERSE pacote 199: voltar do instalador
        // abre a proxima da fila do Atualizar tudo.
        estado.processarProximaAtualizacao(context, escopo)
    }
    DisposableEffect(context, estado) {
        val receptor = object : BroadcastReceiver() {
            override fun onReceive(ctx: Context?, intent: Intent?) {
                estado.recarregarInstaladas(
                    context,
                    escopo,
                    forcar = true,
                )
            }
        }
        val filtro = IntentFilter().apply {
            addAction(Intent.ACTION_PACKAGE_ADDED)
            addAction(Intent.ACTION_PACKAGE_REMOVED)
            addAction(Intent.ACTION_PACKAGE_REPLACED)
            addDataScheme("package")
        }
        runCatching { context.registerReceiver(receptor, filtro) }
        onDispose {
            runCatching { context.unregisterReceiver(receptor) }
        }
    }
}

@Composable
internal fun AnimeFontesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val navigator = LocalNavigator.current

    // Fase 2b: tocar numa fonte abre a fonte; extensao com erro tenta
    // carregar de novo.
    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            if (!modoAnonimoAtivo(context)) estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id))
        } else {
            estado.atualizar(context, escopo)
        }
    }

    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            if (!modoAnonimoAtivo(context)) estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id, recentes = true))
        } else {
            estado.atualizar(context, escopo)
        }
    }

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    ObservarInstalacoesAnime(estado)

    // INKVERSE pacote 275: toque longo na fonte abre
    // as opcoes, igual ao lado manga.
    var fonteOpcoes by remember { mutableStateOf<FonteAnime?>(null) }
    fonteOpcoes?.let { fonte ->
        val textoSalvoFeed = stringResource(
            MR.strings.ink_adicionado_ao_feed,
        )
        val textoJaFeed = stringResource(
            MR.strings.ink_ja_esta_no_feed,
        )
        val textoFeedCheio = stringResource(
            MR.strings.ink_feed_cheio,
        )
        val fixadaOpcao = fonte.chaveFixada in estado.fixadas ||
            fonte.pacote in estado.fixadas
        val desativadaOpcao = fonte.chaveFixada in
            estado.fontesDesativadas
        AlertDialog(
            onDismissRequest = { fonteOpcoes = null },
            title = { Text(fonte.nome) },
            text = {
                Column {
                    Text(
                        text = stringResource(
                            if (fixadaOpcao) {
                                MR.strings.action_unpin
                            } else {
                                MR.strings.action_pin
                            },
                        ),
                        modifier = Modifier
                            .clickable {
                                estado.alternarFixada(
                                    context,
                                    fonte.chaveFixada,
                                )
                                fonteOpcoes = null
                            }
                            .fillMaxWidth()
                            .padding(vertical = 16.dp),
                    )
                    Text(
                        text = stringResource(
                            if (desativadaOpcao) {
                                MR.strings.ink_ativar
                            } else {
                                MR.strings.action_disable
                            },
                        ),
                        modifier = Modifier
                            .clickable {
                                estado.alternarFonteDesativada(
                                    context,
                                    fonte.chaveFixada,
                                )
                                fonteOpcoes = null
                            }
                            .fillMaxWidth()
                            .padding(vertical = 16.dp),
                    )
                    // INKVERSE pacote 339: salvar a
                    // fonte no Feed segurando nela,
                    // igual ao AniZen. Entra o
                    // Popular da fonte, sem duplicar
                    // se ja estiver salvo.
                    if (fonte.fonteId != null) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_salvar_no_feed,
                            ),
                            modifier = Modifier
                                .clickable {
                                    val jaExiste = AnimeFeed
                                        .carregar(context)
                                        .any {
                                            it.fonteId ==
                                                fonte.fonteId &&
                                                it.modo ==
                                                "popular"
                                        }
                                    if (jaExiste) {
                                        context.toast(textoJaFeed)
                                    } else {
                                        val salva = AnimeFeed
                                            .adicionar(
                                                context = context,
                                                fonteId = fonte.fonteId,
                                                fonteNome = fonte.nome,
                                                pacote = fonte.pacote,
                                                nome = "",
                                                termo = "",
                                                modo = "popular",
                                                filtrosJson = "",
                                            )
                                        context.toast(
                                            if (salva != null) {
                                                textoSalvoFeed
                                            } else {
                                                textoFeedCheio
                                            },
                                        )
                                    }
                                    fonteOpcoes = null
                                }
                                .fillMaxWidth()
                                .padding(vertical = 16.dp),
                        )
                    }
                }
            },
            confirmButton = {},
            dismissButton = {
                TextButton(onClick = { fonteOpcoes = null }) {
                    Text(stringResource(MR.strings.action_cancel))
                }
            },
        )
    }

    // Fase 2b: fontes carregadas de verdade (nome/idioma da propria
    // fonte) + extensoes que falharam, com o motivo.
    val fontes = remember(
        estado.fontesCarregadas,
        estado.errosFontes,
        estado.extensoes,
        estado.instaladas,
        estado.carregandoFontes,
    ) {
        val carregadas = estado.fontesCarregadas.map { carregada ->
            val doCatalogo = estado.extensoes.firstOrNull { it.pacote == carregada.pacote }
            FonteAnime(
                pacote = carregada.pacote,
                nome = carregada.nome,
                idioma = carregada.idioma,
                adulta = carregada.adulta || (doCatalogo?.adulta ?: false),
                iconeUrl = doCatalogo?.iconeUrl,
                fonteId = carregada.id,
                siteUrl = doCatalogo?.siteUrl,
                aviso = when {
                    carregada.adulta || (doCatalogo?.adulta ?: false) -> "18+"
                    avisoDoPacote(context, carregada.pacote) == 1 -> "MIXED"
                    else -> null
                },
                suportaRecentes = carregada.suportaRecentes,
                nomeExtensao = doCatalogo?.nome?.takeIf { it != carregada.nome },
            )
        }
        val comErro = estado.errosFontes.map { falha ->
            val doCatalogo = estado.extensoes.firstOrNull { it.pacote == falha.pacote }
            FonteAnime(
                pacote = falha.pacote,
                nome = doCatalogo?.nome ?: falha.nome,
                idioma = doCatalogo?.idioma ?: idiomaDoPacote(falha.pacote),
                adulta = doCatalogo?.adulta ?: false,
                iconeUrl = doCatalogo?.iconeUrl,
                siteUrl = doCatalogo?.siteUrl,
                erro = falha.motivo,
                aviso = when {
                    doCatalogo?.adulta ?: false -> "18+"
                    avisoDoPacote(context, falha.pacote) == 1 -> "MIXED"
                    else -> null
                },
                suportaRecentes = false,
            )
        }
        // Nenhuma instalada some: se ela nao esta entre as
        // carregadas nem entre as com erro (loja que nao leu,
        // carregamento que falhou no meio), ela aparece com o
        // aviso em vez de sumir da lista, que era o erro do AniZen.
        val representados = (
            carregadas.map { it.pacote } +
                comErro.map { it.pacote }
            ).toSet()
        val naoCarregadas = if (estado.carregandoFontes) {
            emptyList()
        } else {
            estado.instaladas.keys
                .filter { it !in representados }
                .map { pacote ->
                    val aviso = avisoDoPacote(context, pacote)
                    FonteAnime(
                        pacote = pacote,
                        nome = nomeInstalado(context, pacote),
                        idioma = idiomaDoPacote(pacote),
                        adulta = aviso == 2,
                        iconeUrl = null,
                        erro = "Instalada, mas não carregou.",
                        aviso = when (aviso) {
                            2 -> "18+"
                            1 -> "MIXED"
                            else -> null
                        },
                        suportaRecentes = false,
                    )
                }
        }
        (carregadas + comErro + naoCarregadas).sortedBy { it.nome.lowercase() }
    }
    // INKVERSE pacote 263: buscando pelo nome, fonte
    // desativada e so-18+ nao escondem o resultado;
    // comparacao sem acento, caixa nem espaco.
    val consultaFontes =
        normalizarBuscaAnime(estado.buscaFontes.orEmpty().trim())
    val visiveis = fontes.filter { fonte ->
        (
            consultaFontes.isNotEmpty() ||
                fonte.chaveFixada !in estado.fontesDesativadas
            ) &&
            (
                consultaFontes.isNotEmpty() ||
                    !estado.soAdultasFontes || fonte.adulta
                ) &&
            (
                consultaFontes.isEmpty() ||
                    combinaCampoBuscaAnime(fonte.nome, consultaFontes) ||
                    combinaCampoBuscaAnime(fonte.pacote, consultaFontes)
                )
    }
    // Ultima utilizada (igual ao manga): secao no topo com a
    // fonte aberta por ultimo, sem tirar ela do lugar dela na
    // lista (fixadas/idioma continuam mostrando a mesma fonte).
    val ultimaUtilizada = visiveis.firstOrNull {
        it.fonteId != null && it.fonteId == estado.ultimaFonteId
    }
    // Pin por id da fonte; pin antigo por pacote continua valendo.
    val fixadas = visiveis.filter {
        it.chaveFixada in estado.fixadas || it.pacote in estado.fixadas
    }
    val demais = visiveis.filter {
        it.chaveFixada !in estado.fixadas && it.pacote !in estado.fixadas
    }
        .groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }

    if (estado.mostrarFiltroFontes) {
        FiltroFontesAnimeContent(
            estado = estado,
            fontes = fontes,
            contentPadding = contentPadding,
        )
        return
    }

    if (estado.mostrarFeed) {
        AnimeFeedContent(
            estado = estado,
            contentPadding = contentPadding,
        )
        return
    }

    Column(modifier = Modifier.fillMaxSize()) {
        // INKVERSE pacote 203 (print dele): campo de
        // pesquisar fontes com o botao 18+ ao lado, na
        // faixa logo abaixo das abas Fontes/Extensoes/
        // Migrar, igual a referencia.
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 8.dp),
        ) {
            // INKVERSE pacote 275: campo preenchido em
            // pilula e botao 18+ da mesma altura, igual
            // ao print dele.
            TextField(
                value = estado.buscaFontes.orEmpty(),
                onValueChange = { estado.buscaFontes = it },
                singleLine = true,
                placeholder = {
                    Text(
                        stringResource(
                            MR.strings.ink_pesquisar_reticencias,
                        ),
                    )
                },
                leadingIcon = {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Search,
                        contentDescription = null,
                    )
                },
                shape = RoundedCornerShape(50),
                colors = TextFieldDefaults.colors(
                    focusedContainerColor = MaterialTheme
                        .colorScheme.surfaceContainerHigh,
                    unfocusedContainerColor = MaterialTheme
                        .colorScheme.surfaceContainerHigh,
                    focusedIndicatorColor = Color.Transparent,
                    unfocusedIndicatorColor = Color.Transparent,
                    disabledIndicatorColor = Color.Transparent,
                ),
                modifier = Modifier.weight(1f),
            )
            Spacer(Modifier.width(8.dp))
            Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier
                    .height(56.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .then(
                        if (estado.soAdultasFontes) {
                            Modifier.background(
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                            )
                        } else {
                            Modifier.border(
                                width = 1.dp,
                                color = MaterialTheme.colorScheme
                                    .outlineVariant,
                                shape = RoundedCornerShape(16.dp),
                            )
                        },
                    )
                    .clickable {
                        estado.soAdultasFontes =
                            !estado.soAdultasFontes
                    }
                    .padding(horizontal = 16.dp),
            ) {
                Text(
                    text = "18+",
                    style = MaterialTheme.typography.labelLarge,
                    fontWeight = FontWeight.Bold,
                    color = if (estado.soAdultasFontes) {
                        Color.White
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }
        }
        if (estado.carregandoFontes) {
            Text(
                text = stringResource(MR.strings.ink_carregando_fontes_instaladas),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        estado.erro?.let { erro ->
            Text(
                text = erro,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        val ocultasPeloFiltro = fontes.count {
            it.chaveFixada in estado.fontesDesativadas
        }
        if (ocultasPeloFiltro > 0) {
            // INKVERSE pacote 250: aviso com botao
            // Mostrar, reativando as fontes desativadas
            // na hora (o funil continua valendo).
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(horizontal = 16.dp),
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_fontes_desativadas_escondidas,
                        ocultasPeloFiltro,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.weight(1f),
                )
                TextButton(
                    onClick = {
                        estado.definirGrupoFontes(
                            context,
                            fontes.filter {
                                it.chaveFixada in
                                    estado.fontesDesativadas
                            }.map { it.chaveFixada },
                            ativar = true,
                        )
                    },
                ) {
                    Text(stringResource(MR.strings.ink_mostrar))
                }
            }
        }
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            fontes.isEmpty() -> {
                Text(
                    text = stringResource(MR.strings.ink_nenhuma_fonte_anime_instalada_extensoes),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            visiveis.isEmpty() -> {
                Text(
                    text = stringResource(MR.strings.ink_nenhuma_fonte_encontrada_filtro),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            else -> {
                // INKVERSE pacote 303: leitura do layout
                // fora do escopo da LazyColumn, que nao
                // e contexto @Composable.
                val layoutPrincipalFontes =
                    LocalAppLayout.current == AppLayout.INKVERSE
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        top = 8.dp,
                        bottom = contentPadding.calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    if (layoutPrincipalFontes) {
                        item(key = "fontes-disponiveis-anime") {
                            Surface(
                                shape = RoundedCornerShape(18.dp),
                                color = MaterialTheme.colorScheme
                                    .surfaceContainerLow,
                                border = BorderStroke(
                                    width = 1.dp,
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                ),
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                    vertical = 4.dp,
                                ),
                            ) {
                                Row(
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                    modifier = Modifier.padding(14.dp),
                                ) {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .Rounded.RocketLaunch,
                                        contentDescription = null,
                                        tint = Color(0xFF06B6D4),
                                        modifier = Modifier.size(28.dp),
                                    )
                                    Spacer(Modifier.width(12.dp))
                                    Column(
                                        modifier = Modifier.weight(1f),
                                    ) {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fontes_disponiveis,
                                            ),
                                            style = MaterialTheme
                                                .typography.titleMedium,
                                            fontWeight = FontWeight.Bold,
                                        )
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fontes_disponiveis_sub_anime,
                                            ),
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                    }
                                    Box(
                                        modifier = Modifier
                                            .clip(RoundedCornerShape(50))
                                            .background(
                                                brush = Brush
                                                    .horizontalGradient(
                                                        listOf(
                                                            Color(0xFF7C3AED),
                                                            Color(0xFF06B6D4),
                                                        ),
                                                    ),
                                            )
                                            .padding(
                                                horizontal = 12.dp,
                                                vertical = 4.dp,
                                            ),
                                    ) {
                                        Text(
                                            text = fontes.size.toString(),
                                            color = Color.White,
                                            fontWeight = FontWeight.Bold,
                                            style = MaterialTheme
                                                .typography.labelLarge,
                                        )
                                    }
                                }
                            }
                        }
                    }
                    if (ultimaUtilizada != null) {
                        item(key = "secao-ultima-utilizada") {
                            TituloSecao(stringResource(MR.strings.last_used_source))
                        }
                        item(key = "ultima|" + ultimaUtilizada.chave) {
                            ItemFonteAnime(
                                fonte = ultimaUtilizada,
                                fixada = ultimaUtilizada.chaveFixada in
                                    estado.fixadas ||
                                    ultimaUtilizada.pacote in estado.fixadas,
                                onFixar = {
                                    estado.alternarFixada(
                                        context,
                                        ultimaUtilizada.chaveFixada,
                                    )
                                },
                                onClick = { abrirFonte(ultimaUtilizada) },
                                onRecentes = {
                                    abrirFonteRecentes(ultimaUtilizada)
                                },
                                onLongClick = {
                                    fonteOpcoes = ultimaUtilizada
                                },
                            )
                        }
                    }
                    if (fixadas.isNotEmpty()) {
                        item(key = "secao-fixadas") {
                            TituloSecao(
                                stringResource(
                                    MR.strings.pinned_sources,
                                ),
                            )
                        }
                        items(fixadas, key = { it.chave }) { fonte ->
                            ItemFonteAnime(
                                fonte = fonte,
                                fixada = true,
                                onFixar = {
                                    estado.alternarFixada(context, fonte.chaveFixada)
                                },
                                onClick = { abrirFonte(fonte) },
                                onRecentes = { abrirFonteRecentes(fonte) },
                                onLongClick = { fonteOpcoes = fonte },
                            )
                        }
                    }
                    for ((idioma, doIdioma) in demais) {
                        item(key = "secao-" + idioma) {
                            TituloSecao(rotuloIdioma(idioma))
                        }
                        items(doIdioma, key = { it.chave }) { fonte ->
                            ItemFonteAnime(
                                fonte = fonte,
                                fixada = false,
                                onFixar = {
                                    estado.alternarFixada(context, fonte.chaveFixada)
                                },
                                onClick = { abrirFonte(fonte) },
                                onRecentes = { abrirFonteRecentes(fonte) },
                                onLongClick = { fonteOpcoes = fonte },
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
internal fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
    onLongClick: () -> Unit = {},
) {
    val navigator = LocalNavigator.current
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    // INKVERSE pacote 203 (print dele): fonte em
    // cartao arredondado, igual a referencia, com
    // Recentes, engrenagem e pin dentro do cartao.
    Surface(
        shape = RoundedCornerShape(if (principal) 18.dp else 16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = if (principal) {
            BorderStroke(
                width = 1.dp,
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                ),
            )
        } else {
            null
        },
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .combinedClickable(
                    onClick = onClick,
                    onLongClick = onLongClick,
                )
                .padding(horizontal = 12.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconeExtensao(
                nome = fonte.nome,
                iconeUrl = fonte.iconeUrl,
                pacoteInstalado = fonte.pacote,
            )
            Column(
                modifier = Modifier
                    .padding(horizontal = 16.dp)
                    .weight(1f),
            ) {
                Text(
                    text = fonte.nome,
                    style = MaterialTheme.typography.bodyMedium,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                // Subtitulo numa linha so: o texto encolhe com
                // reticencias e o selo nunca quebra na vertical
                // (era o cartao "Nyaa Sukebein" quebrado).
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = rotuloIdioma(fonte.idioma) +
                            (fonte.nomeExtensao?.let { " \u2022 " + it } ?: ""),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f, fill = false),
                    )
                    fonte.aviso?.let { aviso ->
                        Spacer(Modifier.width(6.dp))
                        Text(
                            text = aviso,
                            style = MaterialTheme.typography.bodySmall,
                            fontWeight = FontWeight.Bold,
                            color = if (aviso == "MIXED") {
                                Color(0xFF8FE388)
                            } else {
                                MaterialTheme.colorScheme.error
                            },
                            maxLines = 1,
                            softWrap = false,
                        )
                    }
                }
                if (fonte.erro != null) {
                    Text(
                        text = fonte.erro + " Toque para tentar de novo.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            }
            if (fonte.erro == null && fonte.suportaRecentes) {
                if (principal) {
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50))
                            .border(
                                width = 1.dp,
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                                shape = RoundedCornerShape(50),
                            )
                            .clickable(onClick = onRecentes)
                            .padding(
                                horizontal = 12.dp,
                                vertical = 6.dp,
                            ),
                    ) {
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_recentes,
                                ),
                                style = MaterialTheme
                                    .typography.labelLarge,
                                color = MaterialTheme
                                    .colorScheme.onSurface,
                            )
                            Icon(
                                imageVector = MaterialSymbols
                                    .Rounded.KeyboardArrowDown,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                } else {
                    TextButton(onClick = onRecentes) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_recentes,
                            ),
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
            }
            // INKVERSE (auditoria 54): engrenagem em toda fonte
            // instalada, tenha ela configuracoes proprias ou nao.
            IconButton(
                onClick = {
                    navigator.push(
                        AnimeSourcePreferencesRoute(
                            sourceId = fonte.fonteId ?: 0L,
                            pacote = fonte.pacote,
                            nome = fonte.nome,
                            siteUrl = fonte.siteUrl,
                        ),
                    )
                },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Settings,
                    contentDescription = stringResource(MR.strings.ink_configuracoes_da_fonte),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            if (principal) {
                Box(
                    modifier = Modifier
                        .padding(start = 8.dp)
                        .size(40.dp)
                        .clip(CircleShape)
                        .border(
                            width = 1.dp,
                            color = Color(0xFF7C3AED),
                            shape = CircleShape,
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    IconButton(onClick = onFixar) {
                        Icon(
                            imageVector = if (fixada) {
                                MaterialSymbols.RoundedFilled.Keep
                            } else {
                                MaterialSymbols.Rounded.Keep
                            },
                            contentDescription = if (fixada) {
                                stringResource(MR.strings.ink_desafixar)
                            } else {
                                stringResource(MR.strings.ink_fixar)
                            },
                            tint = if (fixada) {
                                MaterialTheme.colorScheme.primary
                            } else {
                                MaterialTheme.colorScheme
                                    .onSurfaceVariant
                            },
                        )
                    }
                }
            } else {
                IconButton(onClick = onFixar) {
                    Icon(
                        imageVector = if (fixada) {
                            MaterialSymbols.RoundedFilled.Keep
                        } else {
                            MaterialSymbols.Rounded.Keep
                        },
                        contentDescription = if (fixada) {
                            stringResource(MR.strings.ink_desafixar)
                        } else {
                            stringResource(MR.strings.ink_fixar)
                        },
                        tint = if (fixada) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                    )
                }
            }
        }
    }
}
