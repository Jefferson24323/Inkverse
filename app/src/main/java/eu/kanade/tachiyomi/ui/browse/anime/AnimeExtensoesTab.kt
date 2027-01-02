package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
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
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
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
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeExtensionDetailsRoute
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Settings
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.PullRefresh
import tachiyomi.presentation.core.i18n.stringResource
import java.text.Normalizer

@Composable
internal fun AnimeExtensoesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        // INKVERSE pacote 176: extensoes 18+ seguem a
        // escolha de Configuracoes -> Navegar (ligada por
        // padrao, pacote 163), sem aviso nem botao na tela.
        estado.mostrarAdultas =
            BuscaAnimePreferencias.incluirFontes18(context)
        // INKVERSE pacote 363: abrir a aba relê o
        // catalogo se a ultima leitura boa tem mais
        // de 30 minutos ou falhou. Antes lia uma
        // vez por abertura do app e versao nova da
        // loja nao aparecia pra atualizar.
        val leituraVelha = System.currentTimeMillis() -
            estado.ultimaLeituraCatalogo > 30 * 60 * 1000L
        if (!estado.iniciou ||
            (leituraVelha && !estado.atualizandoCatalogo)
        ) {
            estado.atualizar(context, escopo)
        }
    }
    ObservarInstalacoesAnime(estado)

    if (estado.mostrarRepositorios) {
        RepositoriosAnimeContent(estado = estado, contentPadding = contentPadding)
        return
    }

    // INKVERSE pacote 263: sem acento, caixa nem
    // espaco, igual ao lado manga.
    fun combinaBusca(extensao: ExtensaoAnime): Boolean {
        val consultas = estado.busca.orEmpty()
            .split(",")
            .map { normalizarBuscaAnime(it.trim()) }
            .filter { it.isNotBlank() }
        if (consultas.isEmpty()) return true
        val carregadas = estado.fontesCarregadas.filter {
            it.pacote == extensao.pacote
        }
        return consultas.any { consulta ->
            combinaCampoBuscaAnime(extensao.nome, consulta) ||
                combinaCampoBuscaAnime(extensao.pacote, consulta) ||
                combinaCampoBuscaAnime(extensao.repositorio, consulta) ||
                combinaCampoBuscaAnime(
                    extensao.seloRepositorio,
                    consulta,
                ) ||
                combinaCampoBuscaAnime(
                    rotuloIdioma(extensao.idioma),
                    consulta,
                ) ||
                extensao.siteUrl?.let {
                    combinaCampoBuscaAnime(it, consulta)
                } == true ||
                extensao.fontesDoCatalogo.any { fonte ->
                    combinaCampoBuscaAnime(fonte.nome, consulta) ||
                        fonte.id == consulta.toLongOrNull()
                } ||
                carregadas.any { fonte ->
                    combinaCampoBuscaAnime(fonte.nome, consulta) ||
                        fonte.id == consulta.toLongOrNull()
                }
        }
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
    // INKVERSE pacote 263: buscando, idioma, 18+ e
    // loja oculta nao escondem o resultado.
    val buscando = !estado.busca.isNullOrBlank()
    val instaladasVisiveis = (
        estado.extensoes.filter { extensao ->
            extensao.pacote in estado.instaladas
        } + instaladasForaDoCatalogo
        ).filter { extensao ->
        (buscando || estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }.sortedBy { it.nome.lowercase() }
    // INKVERSE pacote 199: atualizacoes pendentes em
    // secao propria no topo, igual ao manga; conflito
    // de assinatura fica na Instalada com o aviso.
    // INKVERSE pacote 363: pendente sai do catalogo
    // inteiro, sem o filtro 18+ esconder, e com a
    // comparacao por nome ou codigo da versao.
    val pendentesVisiveis = (
        estado.extensoes.filter { extensao ->
            extensao.pacote in estado.instaladas
        } + instaladasForaDoCatalogo
        ).filter { extensao ->
        !extensao.conflitoAssinatura &&
            combinaBusca(extensao) &&
            temAtualizacaoAnime(
                extensao,
                estado.instaladas[extensao.pacote],
                estado.instaladasCodigos[extensao.pacote],
            )
    }.sortedBy { it.nome.lowercase() }
    val instaladasSemPendentes = instaladasVisiveis.filter {
        it !in pendentesVisiveis
    }
    val demais = (
        if (buscando) {
            // INKVERSE pacote 296: buscando, vale o
            // catalogo inteiro por pacote, nao so o
            // deduplicado da lista.
            (
                estado.extensoesBusca.ifEmpty {
                    estado.extensoes
                } + estado.extensoesLojaOculta
                )
                .distinctBy { it.repositorio + "|" + it.pacote }
        } else {
            estado.extensoes
        }
        ).filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (buscando || estado.mostrarAdultas || !extensao.adulta) &&
            (
                buscando ||
                    extensao.idioma in estado.idiomasAtivos ||
                    extensao.fontesDoCatalogo.any {
                        it.idioma in estado.idiomasAtivos
                    }
                ) &&
            combinaBusca(extensao)
    }.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
    // INKVERSE pacote 250: quantas extensoes estao
    // escondidas por escolha dele, por motivo. Nada
    // esconde por padrao (pacote 176); o aviso so
    // aparece quando ele mesmo escondeu algo.
    val escondidasIdioma = if (buscando) {
        0
    } else {
        estado.extensoes.count { extensao ->
            extensao.pacote !in estado.instaladas &&
                (estado.mostrarAdultas || !extensao.adulta) &&
                extensao.idioma !in estado.idiomasAtivos &&
                combinaBusca(extensao)
        }
    }
    val escondidas18 = if (buscando || estado.mostrarAdultas) {
        0
    } else {
        (estado.extensoes + instaladasForaDoCatalogo)
            .count { extensao ->
                extensao.adulta &&
                    combinaBusca(extensao) &&
                    (
                        extensao.pacote in estado.instaladas ||
                            extensao.idioma in estado.idiomasAtivos
                        )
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
                        // INKVERSE pacote 190: filtro de
                        // idiomas igual ao AniZen, so com os
                        // idiomas que existem nas extensoes
                        // das lojas dele (com contagem),
                        // busca e ligar/desligar em massa.
                        // Nada de lista gigante de idioma
                        // sem extensao nenhuma.
                        var buscaIdioma by remember {
                            mutableStateOf("")
                        }
                        // INKVERSE pacote 296: todo idioma
                        // das lojas cadastradas, nao so o
                        // do catalogo visivel deduplicado:
                        // entra loja oculta, instalada fora
                        // do catalogo e idioma de dentro de
                        // extensao multi-idioma, com as
                        // fontes de cada idioma pra expandir.
                        val catalogoIdiomas = (
                            estado.extensoesBusca.ifEmpty {
                                estado.extensoes
                            } + estado.extensoesLojaOculta +
                                instaladasForaDoCatalogo
                            ).distinctBy {
                            it.repositorio + "|" + it.pacote
                        }
                        val fontesPorIdioma = remember(
                            catalogoIdiomas,
                            estado.instaladas,
                        ) {
                            val mapa = mutableMapOf<
                                String,
                                MutableSet<String>,
                                >()
                            for (extensao in catalogoIdiomas) {
                                val instalada =
                                    extensao.pacote in
                                        estado.instaladas
                                val idiomas = buildSet {
                                    add(extensao.idioma)
                                    extensao.fontesDoCatalogo
                                        .forEach { add(it.idioma) }
                                }
                                for (idioma in idiomas) {
                                    val nomes = mapa.getOrPut(
                                        idioma,
                                    ) { mutableSetOf() }
                                    if (extensao.idioma == idioma) {
                                        nomes += extensao.nome +
                                            if (instalada) {
                                                " (" +
                                                    "instalada)"
                                            } else {
                                                ""
                                            }
                                    }
                                    extensao.fontesDoCatalogo
                                        .filter {
                                            it.idioma == idioma
                                        }
                                        .forEach { fonte ->
                                            nomes += fonte.nome +
                                                if (instalada) {
                                                    " (" +
                                                        "instalada)"
                                                } else {
                                                    ""
                                                }
                                        }
                                }
                            }
                            mapa.mapValues { (_, nomes) ->
                                nomes.sortedBy {
                                    it.lowercase()
                                }
                            }
                        }
                        val idiomasExistentes = remember(
                            catalogoIdiomas,
                        ) {
                            val pacotesPorIdioma = mutableMapOf<
                                String,
                                MutableSet<String>,
                                >()
                            for (extensao in catalogoIdiomas) {
                                val idiomas = buildSet {
                                    add(extensao.idioma)
                                    extensao.fontesDoCatalogo
                                        .forEach { add(it.idioma) }
                                }
                                for (idioma in idiomas) {
                                    pacotesPorIdioma.getOrPut(
                                        idioma,
                                    ) { mutableSetOf() } +=
                                        extensao.pacote
                                }
                            }
                            pacotesPorIdioma.mapValues {
                                it.value.size
                            }
                        }
                        var idiomasExpandidos by remember {
                            mutableStateOf<Set<String>>(emptySet())
                        }
                        val idiomasVisiveis = idiomasExistentes
                            .entries
                            .filter { (idioma, _) ->
                                buscaIdioma.isBlank() ||
                                    rotuloIdioma(idioma).contains(
                                        buscaIdioma,
                                        ignoreCase = true,
                                    ) ||
                                    idioma.contains(
                                        buscaIdioma,
                                        ignoreCase = true,
                                    )
                            }
                            .sortedWith(
                                compareByDescending<
                                    Map.Entry<String, Int>,
                                    > {
                                    it.key in estado.idiomasAtivos
                                }.thenBy {
                                    rotuloIdioma(it.key).lowercase()
                                },
                            )
                        OutlinedTextField(
                            value = buscaIdioma,
                            onValueChange = { buscaIdioma = it },
                            label = {
                                Text(
                                    stringResource(
                                        MR.strings.ink_buscar_idioma,
                                    ),
                                )
                            },
                            singleLine = true,
                            modifier = Modifier.fillMaxWidth(),
                        )
                        Row(
                            horizontalArrangement =
                            Arrangement.spacedBy(8.dp),
                        ) {
                            TextButton(
                                onClick = {
                                    estado.definirIdiomasAtivos(
                                        context,
                                        idiomasExistentes.keys,
                                    )
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_ligar_todos,
                                    ),
                                )
                            }
                            TextButton(
                                onClick = {
                                    estado.definirIdiomasAtivos(
                                        context,
                                        emptySet(),
                                    )
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_desligar_todos,
                                    ),
                                )
                            }
                        }
                        LazyColumn(
                            modifier = Modifier.height(320.dp),
                        ) {
                            items(
                                idiomasVisiveis,
                                key = { it.key },
                            ) { (idioma, total) ->
                                Column {
                                    Row(
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .padding(vertical = 4.dp),
                                    ) {
                                        Column(
                                            modifier = Modifier
                                                .weight(1f),
                                        ) {
                                            Text(
                                                text = rotuloIdioma(
                                                    idioma,
                                                ),
                                                style = MaterialTheme
                                                    .typography.bodyMedium,
                                            )
                                            Text(
                                                text = stringResource(
                                                    MR.strings
                                                        .ink_extensoes_qtd,
                                                    total.toString(),
                                                ),
                                                style = MaterialTheme
                                                    .typography.bodySmall,
                                                color = MaterialTheme
                                                    .colorScheme
                                                    .onSurfaceVariant,
                                            )
                                        }
                                        Switch(
                                            checked = idioma in
                                                estado.idiomasAtivos,
                                            onCheckedChange = { ligado ->
                                                estado
                                                    .definirIdiomasAtivos(
                                                        context,
                                                        if (ligado) {
                                                            estado
                                                                .idiomasAtivos +
                                                                idioma
                                                        } else {
                                                            estado
                                                                .idiomasAtivos -
                                                                idioma
                                                        },
                                                    )
                                            },
                                        )
                                        TextButton(
                                            onClick = {
                                                idiomasExpandidos =
                                                    if (
                                                        idioma in
                                                        idiomasExpandidos
                                                    ) {
                                                        idiomasExpandidos -
                                                            idioma
                                                    } else {
                                                        idiomasExpandidos +
                                                            idioma
                                                    }
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings.ink_fontes,
                                                ),
                                            )
                                        }
                                    }
                                    if (idioma in idiomasExpandidos) {
                                        fontesPorIdioma[idioma]
                                            .orEmpty()
                                            .forEach { fonte ->
                                                Text(
                                                    text = fonte,
                                                    style = MaterialTheme
                                                        .typography
                                                        .bodySmall,
                                                    color = MaterialTheme
                                                        .colorScheme
                                                        .onSurfaceVariant,
                                                    modifier = Modifier
                                                        .padding(
                                                            start = 16.dp,
                                                            top = 2.dp,
                                                            bottom = 2.dp,
                                                        ),
                                                )
                                            }
                                    }
                                }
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
                                onCheckedChange = {
                                    estado.mostrarAdultas = it
                                    BuscaAnimePreferencias
                                        .definirIncluirFontes18(context, it)
                                },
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
            // INKVERSE pacote 296: loja que nao leu
            // nao some em silencio atras das
            // instaladas; aviso com tentar de novo.
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(horizontal = 16.dp),
            ) {
                Text(
                    text = erro,
                    color = MaterialTheme.colorScheme.error,
                    modifier = Modifier
                        .weight(1f)
                        .padding(vertical = 8.dp),
                )
                TextButton(
                    onClick = { estado.atualizar(context, escopo) },
                ) {
                    Text(
                        stringResource(MR.strings.ink_tentar_de_novo),
                    )
                }
            }
        }
        // INKVERSE pacote 349: erro ao instalar
        // inteiro, com tentar de novo da mesma loja,
        // igual ao manga.
        estado.erroInstalacao?.let { falha ->
            AlertDialog(
                title = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_extensao_instalar_erro_titulo,
                        ),
                    )
                },
                text = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_extensao_instalar_erro_corpo,
                            falha.extensao.nome,
                            falha.extensao.repositorio,
                            falha.extensao.versao,
                            falha.mensagem,
                        ),
                    )
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            estado.erroInstalacao = null
                            estado.instalar(context, escopo, falha.extensao)
                        },
                    ) {
                        Text(
                            text = stringResource(MR.strings.action_retry),
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = { estado.erroInstalacao = null },
                    ) {
                        Text(
                            text = stringResource(MR.strings.action_close),
                        )
                    }
                },
                onDismissRequest = { estado.erroInstalacao = null },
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
                PullRefresh(
                    refreshing = estado.atualizandoCatalogo &&
                        estado.extensoes.isNotEmpty(),
                    enabled = !estado.atualizandoCatalogo,
                    onRefresh = { estado.atualizar(context, escopo) },
                ) {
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
                        // INKVERSE pacote 250: aviso discreto
                        // do que esta escondido por escolha
                        // dele, com Mostrar pra cada motivo.
                        if ((
                                !buscando &&
                                    estado.escondidasLojaOculta > 0
                                ) ||
                            escondidasIdioma > 0 ||
                            escondidas18 > 0
                        ) {
                            item(key = "escondidas") {
                                Column {
                                    if (!buscando &&
                                        estado.escondidasLojaOculta > 0
                                    ) {
                                        LinhaEscondidaAnime(
                                            texto = stringResource(
                                                MR.strings
                                                    .ink_escondidas_loja_oculta,
                                                estado.escondidasLojaOculta,
                                            ),
                                            onMostrar = {
                                                estado.mostrarLojasOcultas(
                                                    context,
                                                    escopo,
                                                )
                                            },
                                        )
                                    }
                                    if (escondidasIdioma > 0) {
                                        LinhaEscondidaAnime(
                                            texto = stringResource(
                                                MR.strings
                                                    .ink_escondidas_idioma,
                                                escondidasIdioma,
                                            ),
                                            onMostrar = {
                                                estado.definirIdiomasAtivos(
                                                    context,
                                                    estado.idiomasAtivos +
                                                        estado.extensoes
                                                            .map { it.idioma }
                                                            .toSet(),
                                                )
                                            },
                                        )
                                    }
                                    if (escondidas18 > 0) {
                                        LinhaEscondidaAnime(
                                            texto = stringResource(
                                                MR.strings
                                                    .ink_escondidas_18,
                                                escondidas18,
                                            ),
                                            onMostrar = {
                                                estado.mostrarAdultas = true
                                                BuscaAnimePreferencias
                                                    .definirIncluirFontes18(
                                                        context,
                                                        true,
                                                    )
                                            },
                                        )
                                    }
                                }
                            }
                        }
                        if (pendentesVisiveis.isNotEmpty()) {
                            item(key = "secao-pendentes") {
                                Row(
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                    modifier = Modifier.padding(end = 16.dp),
                                ) {
                                    Box(modifier = Modifier.weight(1f)) {
                                        TituloSecao(
                                            stringResource(
                                                MR.strings.ext_updates_pending,
                                            ),
                                        )
                                    }
                                    Button(
                                        onClick = {
                                            estado.atualizarTodasExtensoes(
                                                context,
                                                escopo,
                                            )
                                        },
                                    ) {
                                        Text(
                                            text = stringResource(
                                                MR.strings.ext_update_all,
                                            ),
                                        )
                                    }
                                }
                            }
                            items(
                                pendentesVisiveis,
                                key = { extensao ->
                                    "pendente-" + extensao.pacote
                                },
                            ) { extensao ->
                                ItemExtensaoAnime(
                                    estado = estado,
                                    extensao = extensao,
                                    secaoInstalada = true,
                                )
                            }
                        }
                        if (instaladasSemPendentes.isNotEmpty()) {
                            item(key = "secao-instalada") {
                                TituloSecao(
                                    stringResource(MR.strings.ext_installed),
                                )
                            }
                            items(
                                instaladasSemPendentes,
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
                        if (pendentesVisiveis.isEmpty() &&
                            instaladasSemPendentes.isEmpty() &&
                            demais.isEmpty()
                        ) {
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
}

// INKVERSE pacote 250: linha discreta do aviso de
// extensao escondida, com o botao Mostrar do motivo.
@Composable
internal fun LinhaEscondidaAnime(
    texto: String,
    onMostrar: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.padding(horizontal = 16.dp),
    ) {
        Text(
            text = texto,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.weight(1f),
        )
        TextButton(onClick = onMostrar) {
            Text(stringResource(MR.strings.ink_mostrar))
        }
    }
}

// INKVERSE pacote 263: comparacao de busca sem
// acento, caixa nem espaco, reusada nas telas de
// extensoes e fontes de anime.
internal fun normalizarBuscaAnime(texto: String): String {
    val semAcento = Normalizer.normalize(texto, Normalizer.Form.NFD)
        .replace(Regex("\\p{Mn}+"), "")
    return semAcento.lowercase()
}

internal fun combinaCampoBuscaAnime(
    campo: String,
    consultaNormalizada: String,
): Boolean {
    val campoNormal = normalizarBuscaAnime(campo)
    if (campoNormal.contains(consultaNormalizada)) return true
    val campoJunto = campoNormal.replace(Regex("[^a-z0-9]"), "")
    val consultaJunta =
        consultaNormalizada.replace(Regex("[^a-z0-9]"), "")
    return consultaJunta.isNotEmpty() &&
        campoJunto.contains(consultaJunta)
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
    val mensagemSemEndereco = stringResource(
        MR.strings.ink_fonte_sem_endereco_webview,
    )
    val versaoInstalada = estado.instaladas[extensao.pacote]
    val temAtualizacao = temAtualizacaoAnime(
        extensao,
        versaoInstalada,
        estado.instaladasCodigos[extensao.pacote],
    )
    var mostrarConflito by remember { mutableStateOf(false) }
    var mostrarSemRepositorio by remember { mutableStateOf(false) }
    // INKVERSE pacote 254: loja conhecida achada pro
    // selo, e a procura em andamento.
    var lojaConhecida by remember {
        mutableStateOf<RepositorioAnime?>(null)
    }
    var verificandoLojaConhecida by remember {
        mutableStateOf(false)
    }
    var mostrarDesinstalar by remember { mutableStateOf(false) }
    LaunchedEffect(mostrarSemRepositorio) {
        if (mostrarSemRepositorio) {
            // INKVERSE pacote 254: procura a extensao
            // nas lojas conhecidas nao cadastradas, fora
            // da thread principal, pra oferecer o
            // cadastro com um toque. Nada e cadastrado
            // sem ele tocar.
            verificandoLojaConhecida = true
            lojaConhecida = null
            lojaConhecida = withContext(Dispatchers.IO) {
                procurarLojaConhecidaAnime(
                    extensao.pacote,
                    estado.repositorios,
                )
            }
            verificandoLojaConhecida = false
        }
    }
    if (mostrarSemRepositorio) {
        // INKVERSE pacote 249: selo com caminho pra
        // resolver, em vez de so marcar a extensao.
        // Pacote 254: achando a loja conhecida, o
        // botao cadastra ela (validando o indice antes
        // de salvar, igual ao cadastro manual) e o
        // catalogo recarrega com a instalada casando.
        val lojaEncontrada = lojaConhecida
        AlertDialog(
            onDismissRequest = { mostrarSemRepositorio = false },
            title = {
                Text(stringResource(MR.strings.ink_sem_repositorio))
            },
            text = {
                Text(
                    text = stringResource(
                        MR.strings.ink_sem_repositorio_texto,
                        extensao.nome,
                    ) + when {
                        verificandoLojaConhecida ->
                            "\n\n" + stringResource(
                                MR.strings.ink_sem_repositorio_procurando,
                            )
                        lojaEncontrada != null ->
                            "\n\n" + stringResource(
                                MR.strings.ink_sem_repositorio_encontrada,
                                lojaEncontrada.nome,
                            )
                        else -> ""
                    },
                )
            },
            confirmButton = {
                if (lojaEncontrada != null) {
                    TextButton(
                        onClick = {
                            mostrarSemRepositorio = false
                            estado.adicionarRepositorio(
                                context,
                                escopo,
                                lojaEncontrada.indiceUrl,
                            )
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_cadastrar_loja,
                            ),
                        )
                    }
                } else {
                    TextButton(
                        onClick = {
                            mostrarSemRepositorio = false
                            estado.mostrarRepositorios = true
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_lojas_de_extensoes,
                            ),
                        )
                    }
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { mostrarSemRepositorio = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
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
    if (mostrarDesinstalar) {
        AlertDialog(
            onDismissRequest = { mostrarDesinstalar = false },
            title = {
                Text(stringResource(MR.strings.ext_confirm_uninstall))
            },
            text = {
                Text(
                    text = stringResource(
                        MR.strings.ink_desinstalar_extensao_texto,
                        extensao.nome,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        mostrarDesinstalar = false
                        try {
                            context.startActivity(
                                Intent(
                                    Intent.ACTION_DELETE,
                                    Uri.parse("package:" + extensao.pacote),
                                ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
                            )
                        } catch (e: Exception) {
                            // Sem tela de desinstalar: a pessoa
                            // faz pelas configuracoes do Android.
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ext_uninstall))
                }
            },
            dismissButton = {
                TextButton(onClick = { mostrarDesinstalar = false }) {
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
            .combinedClickable(
                onClick = {
                    // INKVERSE pacote 200: tocar na extensao
                    // instalada abre os detalhes dela, igual
                    // ao manga (anonimo, fontes, cookies,
                    // desinstalar e debug). Disponivel segue
                    // no botao de baixar/segurar.
                    if (versaoInstalada != null) {
                        navigator.push(
                            AnimeExtensionDetailsRoute(
                                pacote = extensao.pacote,
                                nome = extensao.nome,
                                siteUrl = extensao.siteUrl,
                                repositorio = extensao.repositorio,
                                idioma = extensao.idioma,
                                versaoCatalogo = extensao.versao,
                                iconeUrl = extensao.iconeUrl,
                                adulta = extensao.adulta,
                            ),
                        )
                    }
                },
                onLongClick = {
                    // INKVERSE pacote 199: segurar igual
                    // ao manga - instalada desinstala
                    // (com confirmacao), disponivel
                    // instala, conflito avisa.
                    when {
                        versaoInstalada != null ->
                            mostrarDesinstalar = true
                        extensao.conflitoAssinatura ->
                            mostrarConflito = true
                        else -> estado.instalar(
                            context,
                            escopo,
                            extensao,
                        )
                    }
                },
            )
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
                if (secaoInstalada &&
                    versaoInstalada != null &&
                    extensao.apkUrl.isBlank() &&
                    estado.lojasComFalha == 0 &&
                    !estado.carregando &&
                    !estado.atualizandoCatalogo
                ) {
                    Spacer(Modifier.width(6.dp))
                    Box(
                        modifier = Modifier.clickable {
                            mostrarSemRepositorio = true
                        },
                    ) {
                        SeloSemRepositorioAnime()
                    }
                }
                if (extensao.adulta) {
                    Spacer(Modifier.width(6.dp))
                    SeloAdultoAnime()
                }
            }
            // INKVERSE pacote 227: tipo e
            // capacidades que a extensao suporta
            // (contrato do Play, pacote 226).
            Spacer(Modifier.height(4.dp))
            SelosCapacidadesPlay()
        }
        // INKVERSE pacote 177: globo em toda extensao,
        // instalada ou nao, abrindo a WebView de dentro
        // do app igual ao lado manga. Antes so a nao
        // instalada tinha globo, e ele abria o navegador
        // de fora; a instalada so tinha a engrenagem.
        val carregadaWeb = estado.fontesCarregadas.firstOrNull {
            it.pacote == extensao.pacote
        }
        IconButton(
            onClick = {
                abrirWebViewFonteAnime(
                    context = context,
                    navigator = navigator,
                    nome = carregadaWeb?.nome ?: extensao.nome,
                    fonteHttp = carregadaWeb?.fonte as? AnimeHttpSource,
                    siteUrl = extensao.siteUrl,
                    sourceId = carregadaWeb?.id,
                    mensagemSemEndereco = mensagemSemEndereco,
                )
            },
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Public,
                contentDescription = stringResource(
                    MR.strings.action_open_in_web_view,
                ),
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        when {
            chaveInstalacaoAnime(extensao) in estado.baixando -> {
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
