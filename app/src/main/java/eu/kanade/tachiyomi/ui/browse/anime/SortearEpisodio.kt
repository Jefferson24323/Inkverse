package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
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
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.presentation.theme.cantoCartao
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import kotlinx.coroutines.launch
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Refresh
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 92 (item 19 do PDF de sugestoes):
// cartao "Nao sabe o que assistir?" no Inicio. O
// botao Sortear escolhe um anime da biblioteca com
// episodio nao assistido, direto no banco, sem
// carregar a biblioteca inteira: primeiro os
// marcados pra assistir depois, depois os em
// andamento, depois qualquer um da biblioteca. O
// sorteado aparece num dialogo com o proximo
// episodio; Abrir vai pros detalhes e Sortear
// outro sorteia de novo.
@Composable
fun SecaoSortearEpisodio() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val layout = LocalAppLayout.current
    val escopo = rememberCoroutineScope()
    var sorteando by remember { mutableStateOf(false) }
    var sorteado by remember { mutableStateOf<AnimeSorteado?>(null) }
    var nadaPraSortear by remember { mutableStateOf(false) }

    fun sortear() {
        if (sorteando) return
        sorteando = true
        nadaPraSortear = false
        escopo.launch {
            val resultado = runCatching {
                AnimeBanco.sortearAnime(context)
            }.getOrNull()
            sorteando = false
            if (resultado == null) {
                sorteado = null
                nadaPraSortear = true
            } else {
                sorteado = resultado
            }
        }
    }

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(layout.cantoCartao),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        ),
        border = if (layout == AppLayout.INKVERSE) {
            BorderStroke(
                width = 1.dp,
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                ),
            )
        } else {
            null
        },
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                Text(
                    text = stringResource(MR.strings.ink_sortear_titulo),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                )
                Text(
                    text = if (nadaPraSortear) {
                        stringResource(MR.strings.ink_sortear_vazio)
                    } else {
                        stringResource(MR.strings.ink_sortear_descricao)
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Button(onClick = { sortear() }, enabled = !sorteando) {
                if (sorteando) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                        strokeWidth = 2.dp,
                    )
                } else {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Refresh,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                }
                Spacer(Modifier.width(8.dp))
                Text(stringResource(MR.strings.ink_sortear))
            }
        }
    }

    val atual = sorteado
    if (atual != null) {
        AlertDialog(
            onDismissRequest = { sorteado = null },
            title = {
                Text(
                    text = atual.titulo,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
            },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(180.dp)
                            .clip(RoundedCornerShape(layout.cantoCapa))
                            .background(
                                MaterialTheme.colorScheme.surfaceVariant,
                            ),
                        contentAlignment = Alignment.Center,
                    ) {
                        if (!atual.capa.isNullOrBlank()) {
                            AsyncImage(
                                // INKVERSE pacote 353: capa com a fonte
                                // junto, nao a URL crua (340).
                                model = CapaFonteAnime(
                                    fonteId = atual.fonteId,
                                    url = atual.capa.orEmpty(),
                                    naBiblioteca = true,
                                ),
                                contentDescription = atual.titulo,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                        } else {
                            Text(
                                text = atual.titulo.take(1).uppercase(),
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                    val episodio = atual.proximoEpisodioNome
                    if (!episodio.isNullOrBlank()) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_sortear_proximo,
                            ) + " " + episodio,
                            style = MaterialTheme.typography.bodyMedium,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                    Text(
                        text = atual.naoAssistidos.toString() + " " +
                            stringResource(
                                MR.strings.ink_sortear_nao_assistidos,
                            ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        sorteado = null
                        navigator.push(
                            AnimeDetailsRoute(atual.fonteId, atual.url),
                        )
                    },
                ) {
                    Text(stringResource(MR.strings.ink_sortear_abrir))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { sortear() },
                    enabled = !sorteando,
                ) {
                    Text(stringResource(MR.strings.ink_sortear_outro))
                }
            },
        )
    }
}
