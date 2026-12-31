package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.theme.header

@Composable
internal fun TituloSecao(texto: String) {
    // Cabecalho igual ao das fontes/extensoes de manga.
    Text(
        text = texto,
        style = MaterialTheme.typography.header,
        modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
    )
}

// Tela de filtrar fontes, igual a da referencia: grupos por idioma
// com interruptor, e caixa de selecao por fonte. Fonte desmarcada
// some da aba Fontes (continua instalada).
@Composable
internal fun FiltroFontesAnimeContent(
    estado: AnimeCatalogoState,
    fontes: List<FonteAnime>,
    contentPadding: PaddingValues,
) {
    val context = LocalContext.current
    val grupos = fontes.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(onClick = { estado.mostrarFiltroFontes = false }) {
                Icon(
                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                    contentDescription = "Voltar",
                )
            }
            Text(
                text = "Fontes",
                style = MaterialTheme.typography.titleLarge,
                color = MaterialTheme.colorScheme.onSurface,
            )
        }
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(
                bottom = contentPadding.calculateBottomPadding() + 16.dp,
            ),
        ) {
            for ((idioma, doIdioma) in grupos) {
                val chaves = doIdioma.map { it.chaveFixada }
                val grupoAtivo = chaves.any { it !in estado.fontesDesativadas }
                item(key = "filtro-grupo-" + idioma) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(top = 16.dp, bottom = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(
                            text = rotuloIdioma(idioma),
                            style = MaterialTheme.typography.titleMedium,
                            color = MaterialTheme.colorScheme.onSurface,
                            modifier = Modifier.weight(1f),
                        )
                        Switch(
                            checked = grupoAtivo,
                            onCheckedChange = { ativar ->
                                estado.definirGrupoFontes(context, chaves, ativar)
                            },
                        )
                    }
                }
                if (grupoAtivo) {
                    items(doIdioma, key = { "filtro-" + it.chave }) { fonte ->
                        val ativa = fonte.chaveFixada !in estado.fontesDesativadas
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    estado.alternarFonteDesativada(
                                        context,
                                        fonte.chaveFixada,
                                    )
                                }
                                .padding(vertical = 8.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            IconeExtensao(
                                nome = fonte.nome,
                                iconeUrl = fonte.iconeUrl,
                                pacoteInstalado = fonte.pacote,
                            )
                            Spacer(Modifier.width(16.dp))
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = fonte.nome,
                                    style = MaterialTheme.typography.bodyMedium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                    color = MaterialTheme.colorScheme.onSurface,
                                )
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Text(
                                        text = rotuloIdioma(fonte.idioma) +
                                            (
                                                fonte.nomeExtensao?.let {
                                                    " \u2022 " + it
                                                } ?: ""
                                                ),
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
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
                            }
                            Checkbox(
                                checked = ativa,
                                onCheckedChange = {
                                    estado.alternarFonteDesativada(
                                        context,
                                        fonte.chaveFixada,
                                    )
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
// INKVERSE pacote 190: selo da instalada que nao esta
// em nenhuma loja cadastrada (o "Orphaned" do AniZen),
// em portugues.
@Composable
internal fun SeloSemRepositorioAnime() {
    Text(
        text = stringResource(MR.strings.ink_sem_repositorio),
        style = MaterialTheme.typography.labelSmall,
        color = MaterialTheme.colorScheme.error,
        maxLines = 1,
        softWrap = false,
        modifier = Modifier
            .background(
                color = MaterialTheme.colorScheme.error
                    .copy(alpha = 0.12f),
                shape = MaterialTheme.shapes.small,
            )
            .padding(horizontal = 8.dp, vertical = 2.dp),
    )
}

@Composable
internal fun SeloAdultoAnime() {
    // Pill enxuta no padrao dos selos das extensoes de manga.
    Text(
        text = "18+",
        style = MaterialTheme.typography.labelSmall,
        color = MaterialTheme.colorScheme.error,
        maxLines = 1,
        softWrap = false,
        modifier = Modifier
            .background(
                color = MaterialTheme.colorScheme.error.copy(alpha = 0.12f),
                shape = MaterialTheme.shapes.small,
            )
            .padding(horizontal = 8.dp, vertical = 2.dp),
    )
}

/**
 * Ícone da extensão: o do app instalado quando existe, senão o
 * ícone do repositório (icon/<pacote>.png) via Coil, senão a inicial.
 */
@Composable
internal fun IconeExtensao(
    nome: String,
    iconeUrl: String?,
    pacoteInstalado: String?,
) {
    val context = LocalContext.current
    // Quadrado arredondado igual ao icone das fontes de manga.
    val forma = RoundedCornerShape(8.dp)
    val bitmap = remember(pacoteInstalado) {
        pacoteInstalado?.let { iconeInstalado(context, it) }
    }
    Box(
        modifier = Modifier
            .size(48.dp)
            .clip(forma)
            .background(MaterialTheme.colorScheme.surfaceVariant),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = nome.firstOrNull()?.uppercase() ?: "?",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        when {
            bitmap != null -> {
                Image(
                    bitmap = bitmap.asImageBitmap(),
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxSize()
                        .clip(forma),
                )
            }
            !iconeUrl.isNullOrBlank() -> {
                AsyncImage(
                    model = iconeUrl,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxSize()
                        .clip(forma),
                )
            }
        }
    }
}
