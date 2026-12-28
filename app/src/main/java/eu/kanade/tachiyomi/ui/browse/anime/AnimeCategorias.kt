package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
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

// INKVERSE pacote 25: categorias de anime, no padrao do manga:
// dialogo com checkbox pra atribuir (detalhes, segurar na capa
// da biblioteca e selecao em lote da fonte) e tela de editar
// (criar, renomear, excluir e reordenar com as setas).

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
            placeholder = { Text("Nova categoria") },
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
                contentDescription = "Criar categoria",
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
        title = { Text("Categorias") },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (categorias.isEmpty()) {
                    Text(
                        text = "Nenhuma categoria ainda. " +
                            "Crie a primeira aqui embaixo.",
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
                Text("Salvar")
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text("Cancelar")
            }
        },
    )
}

@Composable
fun EditarCategoriasAnime(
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
        title = { Text("Editar categorias") },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (categorias.isEmpty()) {
                    Text(
                        text = "Nenhuma categoria ainda. " +
                            "Crie a primeira aqui embaixo.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                categorias.forEachIndexed { indice, categoria ->
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(
                            text = categoria.nome +
                                " (${categoria.total})",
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
                                contentDescription = "Subir",
                            )
                        }
                        IconButton(
                            onClick = { mover(indice, 1) },
                            enabled = indice < categorias.lastIndex,
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded
                                    .KeyboardArrowDown,
                                contentDescription = "Descer",
                            )
                        }
                        IconButton(onClick = { renomear = categoria }) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Edit,
                                contentDescription = "Renomear",
                            )
                        }
                        IconButton(onClick = { excluir = categoria }) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = "Excluir",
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
                Text("Fechar")
            }
        },
    )

    renomear?.let { categoria ->
        var nome by remember(categoria.id) {
            mutableStateOf(categoria.nome)
        }
        AlertDialog(
            onDismissRequest = { renomear = null },
            title = { Text("Renomear categoria") },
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
                    Text("Salvar")
                }
            },
            dismissButton = {
                TextButton(onClick = { renomear = null }) {
                    Text("Cancelar")
                }
            },
        )
    }

    excluir?.let { categoria ->
        AlertDialog(
            onDismissRequest = { excluir = null },
            title = { Text("Excluir categoria") },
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
                    Text("Excluir")
                }
            },
            dismissButton = {
                TextButton(onClick = { excluir = null }) {
                    Text("Cancelar")
                }
            },
        )
    }
}
