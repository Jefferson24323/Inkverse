package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Intent
import android.net.Uri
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
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Settings
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

@Composable
internal fun AnimeExtensoesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    ObservarInstalacoesAnime(estado)

    if (estado.mostrarRepositorios) {
        RepositoriosAnimeContent(estado = estado, contentPadding = contentPadding)
        return
    }

    fun combinaBusca(extensao: ExtensaoAnime): Boolean {
        return estado.busca.isNullOrBlank() ||
            extensao.nome.contains(estado.busca.orEmpty(), ignoreCase = true) ||
            extensao.pacote.contains(estado.busca.orEmpty(), ignoreCase = true)
    }
    // Instalada cuja loja nao leu (ou que saiu do catalogo) nao
    // some da secao Instalada: entra com nome, idioma e versao do
    // proprio aparelho.
    val instaladasForaDoCatalogo = estado.instaladas
        .filterKeys { pacote -> estado.extensoes.none { it.pacote == pacote } }
        .map { (pacote, versao) ->
            ExtensaoAnime(
                nome = nomeInstalado(context, pacote),
                pacote = pacote,
                apk = "",
                idioma = idiomaDoPacote(pacote),
                codigo = 0,
                versao = versao,
                adulta = avisoDoPacote(context, pacote) == 2,
                repositorio = "Instalada neste aparelho",
                seloRepositorio = "Instalada",
                apkUrl = "",
                iconeUrl = "",
                siteUrl = null,
            )
        }
    val instaladasVisiveis = (
        estado.extensoes.filter { extensao ->
            extensao.pacote in estado.instaladas
        } + instaladasForaDoCatalogo
        ).filter { extensao ->
        (estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }.sortedBy { it.nome.lowercase() }
    val demais = estado.extensoes.filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            (estado.filtroIdioma == "todas" || extensao.idioma == estado.filtroIdioma) &&
            combinaBusca(extensao)
    }.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
    // INKVERSE (auditoria 61): extensao escondida pelo
    // filtro (18+ desligado ou idioma escolhido) nao
    // some em silencio: a lista avisa quantas sao e
    // oferece mostrar tudo, igual ao aviso de Fontes.
    val ocultasAdultas = if (estado.mostrarAdultas) {
        0
    } else {
        estado.extensoes.count { extensao ->
            extensao.adulta && combinaBusca(extensao)
        }
    }
    val ocultasIdioma = if (estado.filtroIdioma == "todas") {
        0
    } else {
        estado.extensoes.count { extensao ->
            extensao.pacote !in estado.instaladas &&
                extensao.idioma != estado.filtroIdioma &&
                (estado.mostrarAdultas || !extensao.adulta) &&
                combinaBusca(extensao)
        }
    }

    Column(modifier = Modifier.fillMaxSize()) {
        if (estado.mostrarFiltroExtensoes) {
            AlertDialog(
                onDismissRequest = { estado.mostrarFiltroExtensoes = false },
                title = { Text(stringResource(MR.strings.ink_filtrar)) },
                text = {
                    Column {
                        Text(
                            text = stringResource(MR.strings.ink_idioma),
                            style = MaterialTheme.typography.titleSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Spacer(Modifier.height(8.dp))
                        Row(
                            modifier = Modifier.horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            for ((valor, rotulo) in listOf(
                                "todas" to "Todas",
                                "pt-BR" to "Português",
                                "all" to "Múltiplos",
                                "en" to "Inglês",
                            )) {
                                FilterChip(
                                    selected = estado.filtroIdioma == valor,
                                    onClick = { estado.filtroIdioma = valor },
                                    label = { Text(rotulo) },
                                )
                            }
                        }
                        Spacer(Modifier.height(12.dp))
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(
                                text = stringResource(MR.strings.ink_mostrar_extensoes_18),
                                modifier = Modifier.weight(1f),
                            )
                            Switch(
                                checked = estado.mostrarAdultas,
                                onCheckedChange = { estado.mostrarAdultas = it },
                            )
                        }
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = { estado.mostrarFiltroExtensoes = false },
                    ) {
                        Text(stringResource(MR.strings.ink_pronto))
                    }
                },
            )
        }
        estado.erro?.let { erro ->
            Text(
                text = erro,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            estado.repositorios.isEmpty() -> {
                Text(
                    text = stringResource(MR.strings.ink_nenhuma_loja_extensoes_cadastrada),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        top = 8.dp,
                        bottom = contentPadding.calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    // Lista simples igual as extensoes de manga:
                    // cabecalho de secao e linhas planas, sem
                    // cartao agrupado em volta.
                    if (ocultasAdultas > 0 || ocultasIdioma > 0) {
                        item(key = "aviso-ocultas") {
                            Column(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                    vertical = 8.dp,
                                ),
                            ) {
                                if (ocultasAdultas > 0) {
                                    Text(
                                        text = ocultasAdultas.toString() +
                                            " extensão(ões) 18+ oculta(s) " +
                                            "pelo filtro.",
                                        style = MaterialTheme.typography
                                            .bodyMedium,
                                        color = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
                                    )
                                }
                                if (ocultasIdioma > 0) {
                                    Text(
                                        text = ocultasIdioma.toString() +
                                            " extensão(ões) de outro " +
                                            "idioma oculta(s) pelo filtro.",
                                        style = MaterialTheme.typography
                                            .bodyMedium,
                                        color = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
                                    )
                                }
                                TextButton(
                                    onClick = {
                                        estado.mostrarAdultas = true
                                        estado.filtroIdioma = "todas"
                                    },
                                ) {
                                    Text(stringResource(MR.strings.ink_mostrar_todas_as_extensoes))
                                }
                            }
                        }
                    }
                    if (instaladasVisiveis.isNotEmpty()) {
                        item(key = "secao-instalada") { TituloSecao("Instalada") }
                        items(
                            instaladasVisiveis,
                            key = { extensao -> extensao.pacote },
                        ) { extensao ->
                            ItemExtensaoAnime(
                                estado = estado,
                                extensao = extensao,
                                secaoInstalada = true,
                            )
                        }
                    }
                    for ((idioma, doIdioma) in demais) {
                        item(key = "secao-" + idioma) {
                            TituloSecao(rotuloIdioma(idioma))
                        }
                        items(
                            doIdioma,
                            key = { extensao -> extensao.pacote },
                        ) { extensao ->
                            ItemExtensaoAnime(
                                estado = estado,
                                extensao = extensao,
                                secaoInstalada = false,
                            )
                        }
                    }
                    if (instaladasVisiveis.isEmpty() && demais.isEmpty()) {
                        item(key = "vazio") {
                            Text(
                                text = stringResource(MR.strings.ink_nenhuma_extensao_encontrada_filtro),
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                    vertical = 8.dp,
                                ),
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
internal fun ItemExtensaoAnime(
    estado: AnimeCatalogoState,
    extensao: ExtensaoAnime,
    secaoInstalada: Boolean = false,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val navigator = LocalNavigator.current
    val versaoInstalada = estado.instaladas[extensao.pacote]
    val temAtualizacao = versaoInstalada != null &&
        compararVersoes(extensao.versao, versaoInstalada) > 0
    var mostrarConflito by remember { mutableStateOf(false) }
    if (mostrarConflito) {
        AlertDialog(
            onDismissRequest = { mostrarConflito = false },
            title = { Text(stringResource(MR.strings.ink_atualizacao_de_outra_loja)) },
            text = {
                Text(
                    text = "A versão " + extensao.versao + " de " +
                        extensao.nome + " está na loja " +
                        extensao.repositorio + ", com assinatura " +
                        "diferente da instalada (" + versaoInstalada +
                        "). O Android não aceita atualizar por cima " +
                        "nesse caso. Para usar essa versão, desinstale " +
                        "a extensão antes e instale de novo pela loja. " +
                        "Sua biblioteca e seu histórico no INKVERSE não " +
                        "são apagados.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        mostrarConflito = false
                        try {
                            context.startActivity(
                                Intent(
                                    Intent.ACTION_DELETE,
                                    Uri.parse("package:" + extensao.pacote),
                                ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
                            )
                        } catch (e: Exception) {
                            // Sem tela de desinstalar: a pessoa faz
                            // pelas configuracoes do Android.
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_desinstalar))
                }
            },
            dismissButton = {
                TextButton(onClick = { mostrarConflito = false }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    // Linha plana igual as extensoes de manga: sem cartao em
    // volta, icone quadrado arredondado, nome, loja e
    // idioma/versao nas mesmas proporcoes.
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconeExtensao(
            nome = extensao.nome,
            iconeUrl = extensao.iconeUrl,
            pacoteInstalado = if (versaoInstalada != null) extensao.pacote else null,
        )
        Column(
            modifier = Modifier
                .padding(start = 16.dp)
                .weight(1f),
        ) {
            Text(
                text = extensao.nome,
                style = MaterialTheme.typography.bodyMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = extensao.seloRepositorio,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = when {
                        temAtualizacao && extensao.conflitoAssinatura ->
                            "instalada " + versaoInstalada +
                                " \u2022 nova " + extensao.versao +
                                " em outra loja"
                        temAtualizacao ->
                            "instalada " + versaoInstalada +
                                " \u2022 nova " + extensao.versao
                        secaoInstalada && versaoInstalada != null ->
                            rotuloIdioma(extensao.idioma) +
                                " \u2022 " + versaoInstalada
                        else -> rotuloIdioma(extensao.idioma) +
                            " \u2022 " + extensao.versao
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = if (temAtualizacao) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f, fill = false),
                )
                if (extensao.adulta) {
                    Spacer(Modifier.width(6.dp))
                    SeloAdultoAnime()
                }
            }
        }
        if (!secaoInstalada) {
            extensao.siteUrl?.let { site ->
                IconButton(onClick = { abrirSite(context, site) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Public,
                        contentDescription = stringResource(MR.strings.ink_abrir_site_da_fonte),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
        when {
            extensao.pacote in estado.baixando -> {
                Box(
                    modifier = Modifier.size(48.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator(modifier = Modifier.size(24.dp))
                }
            }
            versaoInstalada != null && !temAtualizacao -> {
                // INKVERSE (auditoria 54): instalada sempre com
                // engrenagem, igual as outras; fonte sem
                // configuracoes proprias abre a tela do
                // INKVERSE em vez da bolinha de check.
                val carregada = estado.fontesCarregadas.firstOrNull {
                    it.pacote == extensao.pacote
                }
                IconButton(
                    onClick = {
                        navigator.push(
                            AnimeSourcePreferencesRoute(
                                sourceId = carregada?.id ?: 0L,
                                pacote = extensao.pacote,
                                nome = extensao.nome,
                                siteUrl = extensao.siteUrl,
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
            }
            else -> {
                // INKVERSE (auditoria 54): instalada com
                // atualizacao esperando mantem a engrenagem
                // do lado do botao de atualizar.
                if (versaoInstalada != null) {
                    val carregada = estado.fontesCarregadas.firstOrNull {
                        it.pacote == extensao.pacote
                    }
                    IconButton(
                        onClick = {
                            navigator.push(
                                AnimeSourcePreferencesRoute(
                                    sourceId = carregada?.id ?: 0L,
                                    pacote = extensao.pacote,
                                    nome = extensao.nome,
                                    siteUrl = extensao.siteUrl,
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
                }
                IconButton(
                    onClick = {
                        if (temAtualizacao && extensao.conflitoAssinatura) {
                            mostrarConflito = true
                        } else {
                            estado.instalar(context, escopo, extensao)
                        }
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Download,
                        contentDescription = if (temAtualizacao) {
                            stringResource(MR.strings.ink_atualizar_extensao)
                        } else {
                            stringResource(MR.strings.ink_instalar_extensao)
                        },
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
    }
}
