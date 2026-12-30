package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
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
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.launch
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import mihon.icons.materialsymbols.rounded.Security
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 25: categorias de anime, no padrao do manga:
// dialogo com checkbox pra atribuir (detalhes, segurar na capa
// da biblioteca e selecao em lote da fonte) e tela de editar
// (criar, renomear, excluir e reordenar com as setas).
// Pacote 95: categoria protegida com digital/PIN
// (item 23 do PDF de sugestoes), reaproveitando o
// bloqueio por biometria que o Mihon ja tem
// (AuthenticatorUtil). Nasce desligado, por
// categoria; a lista de protegidas fica neste
// aparelho, fora do backup.

private const val PREFS_CATEGORIAS = "inkverse_anime"
private const val CHAVE_BLOQUEADAS = "categorias_bloqueadas"

fun categoriasBloqueadas(context: Context): Set<Long> {
    return context
        .getSharedPreferences(
            PREFS_CATEGORIAS,
            Context.MODE_PRIVATE,
        )
        .getStringSet(CHAVE_BLOQUEADAS, emptySet())
        .orEmpty()
        .mapNotNull { it.toLongOrNull() }
        .toSet()
}

fun definirCategoriaBloqueada(
    context: Context,
    categoriaId: Long,
    bloqueada: Boolean,
) {
    val atuais = categoriasBloqueadas(context).toMutableSet()
    if (bloqueada) {
        atuais.add(categoriaId)
    } else {
        atuais.remove(categoriaId)
    }
    context
        .getSharedPreferences(
            PREFS_CATEGORIAS,
            Context.MODE_PRIVATE,
        )
        .edit()
        .putStringSet(
            CHAVE_BLOQUEADAS,
            atuais.map { it.toString() }.toSet(),
        )
        .apply()
}

@Composable
private fun CampoNovaCategoria(onCriar: (String) -> Unit) {
    var nome by remember { mutableStateOf("") }
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth(),
    ) {
        OutlinedTextField(
            value = nome,
            onValueChange = { nome = it },
            placeholder = { Text(stringResource(MR.strings.ink_nova_categoria)) },
            singleLine = true,
            modifier = Modifier.weight(1f),
        )
        Spacer(Modifier.width(8.dp))
        IconButton(
            onClick = {
                if (nome.isNotBlank()) {
                    onCriar(nome.trim())
                    nome = ""
                }
            },
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Add,
                contentDescription = stringResource(MR.strings.ink_criar_categoria),
            )
        }
    }
}

@Composable
fun DialogoCategoriasAnime(
    iniciais: Set<Long>,
    onSalvar: (Set<Long>) -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var categorias by remember {
        mutableStateOf<List<CategoriaAnime>>(emptyList())
    }
    var selecionadas by remember(iniciais) { mutableStateOf(iniciais) }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        categorias = runCatching { AnimeBanco.categorias(context) }
            .getOrDefault(emptyList())
    }

    fun criar(nome: String) {
        escopo.launch {
            runCatching {
                if (AnimeBanco.criarCategoria(context, nome)) {
                    // Ja entra marcada: quem criou quer usar.
                    val nova = AnimeBanco.categorias(context)
                        .firstOrNull { it.nome.equals(nome, true) }
                    if (nova != null) {
                        selecionadas = selecionadas + nova.id
                    }
                    recarregar++
                } else {
                    context.toast("Já existe uma categoria com esse nome.")
                }
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_categorias)) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (categorias.isEmpty()) {
                    Text(
                        text = stringResource(MR.strings.ink_nenhuma_categoria_ainda_crie_a),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                categorias.forEach { categoria ->
                    val marcada = categoria.id in selecionadas
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                selecionadas = if (marcada) {
                                    selecionadas - categoria.id
                                } else {
                                    selecionadas + categoria.id
                                }
                            }
                            .padding(vertical = 2.dp),
                    ) {
                        Checkbox(
                            checked = marcada,
                            onCheckedChange = { marcar ->
                                selecionadas = if (marcar) {
                                    selecionadas + categoria.id
                                } else {
                                    selecionadas - categoria.id
                                }
                            },
                        )
                        Text(
                            text = categoria.nome,
                            style = MaterialTheme.typography.bodyLarge,
                        )
                    }
                }
                Spacer(Modifier.height(12.dp))
                CampoNovaCategoria(onCriar = { criar(it) })
            }
        },
        confirmButton = {
            TextButton(
                onClick = {
                    onSalvar(selecionadas)
                    onFechar()
                },
            ) {
                Text(stringResource(MR.strings.ink_salvar))
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text(stringResource(MR.strings.ink_cancelar))
            }
        },
    )
}

@Composable
fun EditarCategoriasAnime(
    bloqueadas: Set<Long>,
    onAlternarBloqueio: (CategoriaAnime) -> Unit,
    onMudou: () -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var categorias by remember {
        mutableStateOf<List<CategoriaAnime>>(emptyList())
    }
    var recarregar by remember { mutableIntStateOf(0) }
    var renomear by remember { mutableStateOf<CategoriaAnime?>(null) }
    var excluir by remember { mutableStateOf<CategoriaAnime?>(null) }

    LaunchedEffect(recarregar) {
        categorias = runCatching { AnimeBanco.categorias(context) }
            .getOrDefault(emptyList())
    }

    fun atualizar() {
        recarregar++
        onMudou()
    }

    fun mover(indice: Int, direcao: Int) {
        val destino = indice + direcao
        if (destino !in categorias.indices) return
        val ids = categorias.map { it.id }.toMutableList()
        val id = ids.removeAt(indice)
        ids.add(destino, id)
        escopo.launch {
            runCatching {
                AnimeBanco.reordenarCategorias(context, ids)
                atualizar()
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_editar_categorias)) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (categorias.isEmpty()) {
                    Text(
                        text = stringResource(MR.strings.ink_nenhuma_categoria_ainda_crie_a),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                categorias.forEachIndexed { indice, categoria ->
                    val protegida = categoria.id in bloqueadas
                    Column {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Text(
                                text = if (protegida) {
                                    categoria.nome
                                } else {
                                    categoria.nome +
                                        " (${categoria.total})"
                                },
                                style = MaterialTheme.typography.bodyLarge,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.weight(1f),
                            )
                            IconButton(
                                onClick = { mover(indice, -1) },
                                enabled = indice > 0,
                            ) {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded
                                        .KeyboardArrowUp,
                                    contentDescription = stringResource(MR.strings.ink_subir),
                                )
                            }
                            IconButton(
                                onClick = { mover(indice, 1) },
                                enabled = indice < categorias.lastIndex,
                            ) {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded
                                        .KeyboardArrowDown,
                                    contentDescription = stringResource(MR.strings.ink_descer),
                                )
                            }
                            IconButton(
                                onClick = { renomear = categoria },
                                enabled = !protegida,
                            ) {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Edit,
                                    contentDescription = stringResource(MR.strings.ink_renomear),
                                )
                            }
                            IconButton(
                                onClick = { excluir = categoria },
                                enabled = !protegida,
                            ) {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Delete,
                                    contentDescription = stringResource(MR.strings.ink_excluir),
                                )
                            }
                        }
                        // INKVERSE pacote 95: proteger a
                        // categoria com digital/PIN. Ligar e
                        // desligar pedem confirmacao na tela
                        // da biblioteca; protegida nao renomeia
                        // nem exclui sem tirar a protecao.
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(start = 4.dp, bottom = 8.dp),
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded
                                    .Security,
                                contentDescription = null,
                                modifier = Modifier.size(20.dp),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                            Spacer(Modifier.width(8.dp))
                            Text(
                                text = stringResource(
                                    MR.strings.ink_proteger_biometria,
                                ),
                                style = MaterialTheme.typography.bodyMedium,
                                modifier = Modifier.weight(1f),
                            )
                            Switch(
                                checked = protegida,
                                onCheckedChange = {
                                    onAlternarBloqueio(categoria)
                                },
                            )
                        }
                    }
                }
                Spacer(Modifier.height(12.dp))
                CampoNovaCategoria(
                    onCriar = { nome ->
                        escopo.launch {
                            runCatching {
                                if (AnimeBanco.criarCategoria(
                                        context,
                                        nome,
                                    )
                                ) {
                                    atualizar()
                                } else {
                                    context.toast(
                                        "Já existe uma categoria " +
                                            "com esse nome.",
                                    )
                                }
                            }
                        }
                    },
                )
            }
        },
        confirmButton = {
            TextButton(onClick = onFechar) {
                Text(stringResource(MR.strings.ink_fechar))
            }
        },
    )

    renomear?.let { categoria ->
        var nome by remember(categoria.id) {
            mutableStateOf(categoria.nome)
        }
        AlertDialog(
            onDismissRequest = { renomear = null },
            title = { Text(stringResource(MR.strings.ink_renomear_categoria)) },
            text = {
                OutlinedTextField(
                    value = nome,
                    onValueChange = { nome = it },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        escopo.launch {
                            runCatching {
                                if (AnimeBanco.renomearCategoria(
                                        context,
                                        categoria.id,
                                        nome,
                                    )
                                ) {
                                    atualizar()
                                } else {
                                    context.toast(
                                        "Já existe uma categoria " +
                                            "com esse nome.",
                                    )
                                }
                            }
                        }
                        renomear = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_salvar))
                }
            },
            dismissButton = {
                TextButton(onClick = { renomear = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    excluir?.let { categoria ->
        AlertDialog(
            onDismissRequest = { excluir = null },
            title = { Text(stringResource(MR.strings.ink_excluir_categoria)) },
            text = {
                Text(
                    "Excluir \"${categoria.nome}\"? Os animes dela " +
                        "continuam na biblioteca, so saem da categoria.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.excluirCategoria(
                                    context,
                                    categoria.id,
                                )
                                atualizar()
                            }
                        }
                        excluir = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_excluir))
                }
            },
            dismissButton = {
                TextButton(onClick = { excluir = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}
