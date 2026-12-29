package eu.kanade.tachiyomi.ui.browse.anime

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.compose.material3.Button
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
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.Image
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.io.File

// INKVERSE pacote 71: pastas de anime e troca de capa,
// no mesmo padrao visual das categorias (AnimeCategorias):
// dialogo com checkbox pra atribuir, tela de editar
// (criar, renomear, excluir e reordenar com as setas) e
// dialogo de trocar capa (galeria ou link).

@Composable
private fun CampoNovaPasta(onCriar: (String) -> Unit) {
    var nome by remember { mutableStateOf("") }
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth(),
    ) {
        OutlinedTextField(
            value = nome,
            onValueChange = { nome = it },
            placeholder = { Text(stringResource(MR.strings.ink_nova_pasta)) },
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
                contentDescription = stringResource(MR.strings.ink_criar_pasta),
            )
        }
    }
}

@Composable
fun DialogoPastasAnime(
    iniciais: Set<Long>,
    onSalvar: (Set<Long>) -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var pastas by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var selecionadas by remember(iniciais) { mutableStateOf(iniciais) }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        pastas = runCatching { AnimeBanco.pastas(context) }
            .getOrDefault(emptyList())
    }

    fun criar(nome: String) {
        escopo.launch {
            runCatching {
                if (AnimeBanco.criarPasta(context, nome)) {
                    // Ja entra marcada: quem criou quer usar.
                    val nova = AnimeBanco.pastas(context)
                        .firstOrNull { it.nome.equals(nome, true) }
                    if (nova != null) {
                        selecionadas = selecionadas + nova.id
                    }
                    recarregar++
                } else {
                    context.toast("Já existe uma pasta com esse nome.")
                }
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_pastas)) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (pastas.isEmpty()) {
                    Text(
                        text = stringResource(MR.strings.ink_nenhuma_pasta_ainda_crie_a),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                pastas.forEach { pasta ->
                    val marcada = pasta.id in selecionadas
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                selecionadas = if (marcada) {
                                    selecionadas - pasta.id
                                } else {
                                    selecionadas + pasta.id
                                }
                            }
                            .padding(vertical = 2.dp),
                    ) {
                        Checkbox(
                            checked = marcada,
                            onCheckedChange = { marcar ->
                                selecionadas = if (marcar) {
                                    selecionadas + pasta.id
                                } else {
                                    selecionadas - pasta.id
                                }
                            },
                        )
                        Text(
                            text = pasta.nome,
                            style = MaterialTheme.typography.bodyLarge,
                        )
                    }
                }
                Spacer(Modifier.height(12.dp))
                CampoNovaPasta(onCriar = { criar(it) })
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
fun EditarPastasAnime(
    onMudou: () -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var pastas by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var recarregar by remember { mutableIntStateOf(0) }
    var renomear by remember { mutableStateOf<PastaAnime?>(null) }
    var excluir by remember { mutableStateOf<PastaAnime?>(null) }

    LaunchedEffect(recarregar) {
        pastas = runCatching { AnimeBanco.pastas(context) }
            .getOrDefault(emptyList())
    }

    fun atualizar() {
        recarregar++
        onMudou()
    }

    fun mover(indice: Int, direcao: Int) {
        val destino = indice + direcao
        if (destino !in pastas.indices) return
        val ids = pastas.map { it.id }.toMutableList()
        val id = ids.removeAt(indice)
        ids.add(destino, id)
        escopo.launch {
            runCatching {
                AnimeBanco.reordenarPastas(context, ids)
                atualizar()
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_editar_pastas)) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (pastas.isEmpty()) {
                    Text(
                        text = stringResource(MR.strings.ink_nenhuma_pasta_ainda_crie_a),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                pastas.forEachIndexed { indice, pasta ->
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(
                            text = pasta.nome +
                                " (${pasta.total})",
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
                            enabled = indice < pastas.lastIndex,
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded
                                    .KeyboardArrowDown,
                                contentDescription = stringResource(MR.strings.ink_descer),
                            )
                        }
                        IconButton(onClick = { renomear = pasta }) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Edit,
                                contentDescription = stringResource(MR.strings.ink_renomear),
                            )
                        }
                        IconButton(onClick = { excluir = pasta }) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = stringResource(MR.strings.ink_excluir),
                            )
                        }
                    }
                }
                Spacer(Modifier.height(12.dp))
                CampoNovaPasta(
                    onCriar = { nome ->
                        escopo.launch {
                            runCatching {
                                if (AnimeBanco.criarPasta(
                                        context,
                                        nome,
                                    )
                                ) {
                                    atualizar()
                                } else {
                                    context.toast(
                                        "Já existe uma pasta " +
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

    renomear?.let { pasta ->
        var nome by remember(pasta.id) {
            mutableStateOf(pasta.nome)
        }
        AlertDialog(
            onDismissRequest = { renomear = null },
            title = { Text(stringResource(MR.strings.ink_renomear_pasta)) },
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
                                if (AnimeBanco.renomearPasta(
                                        context,
                                        pasta.id,
                                        nome,
                                    )
                                ) {
                                    atualizar()
                                } else {
                                    context.toast(
                                        "Já existe uma pasta " +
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

    excluir?.let { pasta ->
        AlertDialog(
            onDismissRequest = { excluir = null },
            title = { Text(stringResource(MR.strings.ink_excluir_pasta)) },
            text = {
                Text(
                    "Excluir \"${pasta.nome}\"? Os animes dela " +
                        "continuam na biblioteca, só saem da pasta.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.excluirPasta(
                                    context,
                                    pasta.id,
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

@Composable
fun DialogoTrocarCapaAnime(
    capaAtualPersonalizada: String?,
    onEscolher: (String?) -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var link by remember { mutableStateOf("") }
    var erroLink by remember { mutableStateOf<String?>(null) }
    var copiando by remember { mutableStateOf(false) }

    // A foto escolhida e copiada pra dentro do app, pra
    // capa nao sumir se a foto original for apagada.
    val escolherDaGaleria = rememberLauncherForActivityResult(
        ActivityResultContracts.GetContent(),
    ) { uri ->
        if (uri == null) return@rememberLauncherForActivityResult
        copiando = true
        escopo.launch {
            val copiada = withContext(Dispatchers.IO) {
                runCatching {
                    context.contentResolver.openInputStream(uri)
                        ?.use { entrada ->
                            val pasta = File(
                                context.filesDir,
                                "capas-anime-personalizadas",
                            )
                            pasta.mkdirs()
                            val destino = File(
                                pasta,
                                System.currentTimeMillis()
                                    .toString() + ".jpg",
                            )
                            destino.outputStream().use { saida ->
                                entrada.copyTo(saida)
                            }
                            "file://" + destino.absolutePath
                        }
                }.getOrNull()
            }
            copiando = false
            if (copiada != null) {
                onEscolher(copiada)
                onFechar()
            } else {
                context.toast("Não consegui usar essa imagem.")
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(stringResource(MR.strings.ink_trocar_capa)) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                Text(
                    text = stringResource(MR.strings.ink_escolha_uma_foto_da_galeria),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(16.dp))
                Button(
                    onClick = { escolherDaGaleria.launch("image/*") },
                    enabled = !copiando,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Image,
                        contentDescription = null,
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        if (copiando) {
                            stringResource(MR.strings.ink_copiando_a_imagem)
                        } else {
                            stringResource(MR.strings.ink_escolher_da_galeria)
                        },
                    )
                }
                Spacer(Modifier.height(16.dp))
                OutlinedTextField(
                    value = link,
                    onValueChange = {
                        link = it
                        erroLink = null
                    },
                    label = { Text(stringResource(MR.strings.ink_link_da_imagem)) },
                    placeholder = { Text("https://...") },
                    singleLine = true,
                    isError = erroLink != null,
                    modifier = Modifier.fillMaxWidth(),
                )
                erroLink?.let { erro ->
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = erro,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
                TextButton(
                    onClick = {
                        val limpo = link.trim()
                        if (limpo.startsWith("http://") ||
                            limpo.startsWith("https://")
                        ) {
                            onEscolher(limpo)
                            onFechar()
                        } else {
                            erroLink = "Cole um link que comece " +
                                "com http:// ou https://."
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text(stringResource(MR.strings.ink_usar_este_link))
                }
                if (capaAtualPersonalizada != null) {
                    TextButton(
                        onClick = {
                            onEscolher(null)
                            onFechar()
                        },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(stringResource(MR.strings.ink_voltar_a_capa_original))
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onFechar) {
                Text(stringResource(MR.strings.ink_fechar))
            }
        },
    )
}
