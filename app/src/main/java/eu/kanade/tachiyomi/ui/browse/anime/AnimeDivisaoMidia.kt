package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.MutableState
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Book
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import mihon.icons.materialsymbols.roundedfilled.ViewModule
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE auditoria 18: barra unica Mangas | Animes, no padrao
// AniZen. A mesma barra aparece na Biblioteca, no Historico e no
// Navegar; a opcao selecionada fica no gradiente roxo/ciano.
// INKVERSE (auditoria 51): a divisao Mangas | Animes lembra
// a ultima escolhida em cada tela. Antes era so remember:
// abrir uma fonte de anime e voltar recriava a tela com
// Mangas selecionado, mesmo a pessoa estando em Animes.
@Composable
fun lembrarMidiaDivisao(chave: String, maximo: Int = 1): MutableState<Int> {
    val context = LocalContext.current
    val estado = remember(chave) {
        mutableIntStateOf(
            context.getSharedPreferences(
                AnimeFontes.PREFS_ANIME,
                Context.MODE_PRIVATE,
            ).getInt("midia_divisao_" + chave, 0).coerceIn(0, maximo),
        )
    }
    LaunchedEffect(estado.intValue) {
        context.getSharedPreferences(
            AnimeFontes.PREFS_ANIME,
            Context.MODE_PRIVATE,
        ).edit()
            .putInt("midia_divisao_" + chave, estado.intValue)
            .apply()
    }
    return estado
}

@Composable
fun DivisaoMangasAnimes(
    midia: Int,
    onMudar: (Int) -> Unit,
    modifier: Modifier = Modifier,
    // INKVERSE pacote 170 (item 58 do PDF): o Historico
    // ganha a terceira opcao Tudo, misturando os dois.
    mostrarTudo: Boolean = false,
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .clip(RoundedCornerShape(50))
            .background(MaterialTheme.colorScheme.surfaceContainerHigh)
            .padding(4.dp),
    ) {
        OpcaoDivisao(
            icone = MaterialSymbols.Rounded.Book,
            texto = stringResource(MR.strings.ink_mangas),
            selecionada = midia == 0,
            onClick = { onMudar(0) },
            modifier = Modifier.weight(1f),
        )
        OpcaoDivisao(
            icone = MaterialSymbols.RoundedFilled.PlayArrow,
            texto = stringResource(MR.strings.ink_animes),
            selecionada = midia == 1,
            onClick = { onMudar(1) },
            modifier = Modifier.weight(1f),
        )
        if (mostrarTudo) {
            OpcaoDivisao(
                icone = MaterialSymbols.RoundedFilled.ViewModule,
                texto = stringResource(MR.strings.ink_tudo),
                selecionada = midia == 2,
                onClick = { onMudar(2) },
                modifier = Modifier.weight(1f),
            )
        }
    }
}

@Composable
private fun OpcaoDivisao(
    icone: androidx.compose.ui.graphics.vector.ImageVector,
    texto: String,
    selecionada: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val fundo = if (selecionada) {
        Modifier.background(
            brush = Brush.horizontalGradient(
                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
            ),
            shape = RoundedCornerShape(50),
        )
    } else {
        Modifier
    }
    Box(
        modifier = modifier
            .clip(RoundedCornerShape(50))
            .then(fundo)
            .clickable(onClick = onClick)
            .padding(vertical = 8.dp),
        contentAlignment = Alignment.Center,
    ) {
        // INKVERSE pacote 185 (v53): icone ao lado do
        // rotulo no layout principal, igual ao conceito.
        val principal = LocalAppLayout.current == AppLayout.INKVERSE
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (principal) {
                Icon(
                    imageVector = icone,
                    contentDescription = null,
                    tint = if (selecionada) {
                        Color.White
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                    modifier = Modifier.size(18.dp),
                )
                Spacer(Modifier.width(6.dp))
            }
            Text(
                text = texto,
                style = MaterialTheme.typography.titleSmall,
                fontWeight = if (selecionada) {
                    FontWeight.Bold
                } else {
                    FontWeight.Normal
                },
                color = if (selecionada) {
                    Color.White
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
            )
        }
    }
}

// INKVERSE pacote 97: atalhos ao segurar o icone
// (item 25 do PDF de sugestoes). A HomeScreen manda
// estes eventos e a tela certa abre ja em Animes,
// mesmo com o app aberto em Mangas.
data object MostrarAnimesBibliotecaEvent
