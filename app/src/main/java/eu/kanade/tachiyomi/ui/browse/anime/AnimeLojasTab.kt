package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.background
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
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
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
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.navigation3.runtime.result.ResultEffect
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.ContentCopy
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.roundedfilled.Visibility
import mihon.icons.materialsymbols.roundedfilled.VisibilityOff
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

@Composable
internal fun RepositoriosAnimeContent(
    estado: AnimeCatalogoState,
    contentPadding: PaddingValues,
    aoVoltar: (() -> Unit)? = null,
    // INKVERSE pacote 205: endereco vindo de link de
    // adicionar repositorio, ja preenchido pra pessoa
    // confirmar tocando em Adicionar, igual ao manga.
    enderecoInicial: String? = null,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var entrada by remember(enderecoInicial) {
        mutableStateOf(enderecoInicial.orEmpty())
    }
    var mostrarFormulario by remember(enderecoInicial) {
        mutableStateOf(
            estado.repositorios.isEmpty() ||
                !enderecoInicial.isNullOrBlank(),
        )
    }

    Box(modifier = Modifier.fillMaxSize()) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 16.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                IconButton(
                    onClick = {
                        if (aoVoltar != null) {
                            aoVoltar()
                        } else {
                            estado.mostrarRepositorios = false
                        }
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                        contentDescription = stringResource(MR.strings.ink_voltar),
                    )
                }
                Text(
                    text = stringResource(MR.strings.ink_lojas_de_extensoes),
                    style = MaterialTheme.typography.titleLarge,
                    color = MaterialTheme.colorScheme.onSurface,
                    modifier = Modifier.weight(1f),
                )
                IconButton(onClick = { estado.atualizar(context, escopo) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Refresh,
                        contentDescription = stringResource(MR.strings.ink_atualizar),
                    )
                }
            }
            Spacer(Modifier.height(8.dp))
            if (mostrarFormulario) {
                Text(
                    text = stringResource(MR.strings.ink_cole_endereco_indice_repositorio),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(12.dp))
                OutlinedTextField(
                    value = entrada,
                    onValueChange = { entrada = it },
                    label = { Text(stringResource(MR.strings.ink_endereco_do_repositorio)) },
                    placeholder = { Text("https://.../index.pb") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(8.dp))
                Button(
                    onClick = {
                        // Só limpa o campo se cadastrar de verdade: se a
                        // validação falhar, o endereço fica pra corrigir.
                        estado.adicionarRepositorio(context, escopo, entrada) {
                            entrada = ""
                        }
                    },
                    enabled = entrada.isNotBlank() && !estado.adicionandoRepositorio,
                    colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            brush = Brush.horizontalGradient(
                                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                            ),
                            shape = RoundedCornerShape(50),
                        ),
                ) {
                    Text(
                        text = if (estado.adicionandoRepositorio) {
                            stringResource(MR.strings.ink_lendo_o_indice)
                        } else {
                            stringResource(MR.strings.ink_adicionar_repositorio)
                        },
                        color = Color.White,
                    )
                }
                Spacer(Modifier.height(8.dp))
            }
            estado.mensagemRepositorio?.let { mensagem ->
                Text(
                    text = mensagem,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Spacer(Modifier.height(8.dp))
            }
            if (estado.repositorios.isEmpty()) {
                Text(
                    text = stringResource(MR.strings.ink_nenhum_repositorio_cadastrado),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        bottom = contentPadding.calculateBottomPadding() + 88.dp,
                    ),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    items(estado.repositorios, key = { it.indiceUrl }) { repositorio ->
                        CartaoRepositorioAnime(estado = estado, repositorio = repositorio)
                    }
                }
            }
        }
        Button(
            onClick = { mostrarFormulario = !mostrarFormulario },
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .padding(
                    end = 16.dp,
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
            shape = RoundedCornerShape(16.dp),
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Add,
                contentDescription = null,
            )
            Spacer(Modifier.width(8.dp))
            Text(text = stringResource(MR.strings.ink_adicionar))
        }
    }
}

@Composable
internal fun CartaoRepositorioAnime(
    estado: AnimeCatalogoState,
    repositorio: RepositorioAnime,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val meta = estado.metas[repositorio.indiceUrl]
    val nome = meta?.nome ?: repositorio.nome
    val selo = meta?.selo ?: seloDoRepositorio(nome, null)
    val oculto = repositorio.indiceUrl in estado.ocultos
    var confirmarRemocao by remember { mutableStateOf(false) }
    if (confirmarRemocao) {
        AlertDialog(
            onDismissRequest = { confirmarRemocao = false },
            title = {
                Text(stringResource(MR.strings.ink_remover_repositorio))
            },
            text = {
                Text(
                    text = stringResource(
                        MR.strings.ink_remover_loja_anime_confirmar,
                        nome,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        confirmarRemocao = false
                        estado.removerRepositorio(
                            context,
                            escopo,
                            repositorio,
                        )
                    },
                ) {
                    Text(stringResource(MR.strings.action_delete))
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmarRemocao = false }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(16.dp))
            .padding(16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                modifier = Modifier
                    .size(48.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(
                        brush = Brush.horizontalGradient(
                            listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                        ),
                    ),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = selo,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = Color.White,
                )
            }
            Spacer(Modifier.width(16.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = nome,
                    style = MaterialTheme.typography.titleMedium,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = selo,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary,
                )
            }
        }
        Spacer(Modifier.height(8.dp))
        Text(
            text = repositorio.indiceUrl,
            style = MaterialTheme.typography.bodySmall,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        estado.contagens[repositorio.indiceUrl]?.let { quantidade ->
            Text(
                text = stringResource(
                    MR.strings.ink_extensoes_qtd,
                    quantidade.toString(),
                ) + if (oculto) {
                    " \u2022 " + stringResource(
                        MR.strings.ink_loja_oculta_catalogo,
                    )
                } else {
                    ""
                },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.End,
        ) {
            meta?.site?.let { site ->
                IconButton(onClick = { abrirSite(context, site) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Public,
                        contentDescription = stringResource(MR.strings.ink_abrir_site_do_repositorio),
                    )
                }
            }
            IconButton(onClick = { copiarTexto(context, repositorio.indiceUrl) }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.ContentCopy,
                    contentDescription = stringResource(MR.strings.ink_copiar_endereco),
                )
            }
            IconButton(
                onClick = { estado.alternarOculto(context, escopo, repositorio) },
            ) {
                Icon(
                    imageVector = if (oculto) {
                        MaterialSymbols.RoundedFilled.VisibilityOff
                    } else {
                        MaterialSymbols.RoundedFilled.Visibility
                    },
                    contentDescription = if (oculto) {
                        stringResource(MR.strings.ink_mostrar_no_catalogo)
                    } else {
                        stringResource(MR.strings.ink_ocultar_do_catalogo)
                    },
                )
            }
            IconButton(
                onClick = { confirmarRemocao = true },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Delete,
                    contentDescription = stringResource(MR.strings.ink_remover_repositorio),
                )
            }
        }
    }
}

// INKVERSE pacote 199: lojas de anime nas
// Configuracoes -> Navegar, igual as do manga,
// reusando a lista da aba Extensoes (adicionar,
// ocultar, copiar, contagem e excluir com
// confirmacao).
@Composable
fun AnimeLojasConfiguracoesScreen() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    val estado = remember { AnimeCatalogoState() }
    var enderecoDoLink by remember { mutableStateOf<String?>(null) }
    // INKVERSE pacote 205: link de adicionar repositorio
    // de anime, igual ao evento do manga.
    ResultEffect<AnimeRepoDeepLinkEvent> {
        enderecoDoLink = it.url
    }
    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    Scaffold { contentPadding ->
        RepositoriosAnimeContent(
            estado = estado,
            contentPadding = contentPadding,
            aoVoltar = { navigator.pop() },
            enderecoInicial = enderecoDoLink,
        )
    }
}

// INKVERSE pacote 205: evento do link de adicionar
// repositorio de anime (MainActivity manda, lojas
// recebem), igual ao ExtensionStoreDeepLinkEvent.
data class AnimeRepoDeepLinkEvent(val url: String)
