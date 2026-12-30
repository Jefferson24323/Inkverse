package eu.kanade.presentation.more.settings.widget

import android.content.ComponentName
import android.content.Context
import android.content.pm.PackageManager
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DividerDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.util.system.toast
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.padding
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 165 (item 50 do PDF): opcoes de icone do app.
// A logo dele e a mesma em todas; o que muda e a moldura/fundo
// (padrao, roxo, ciano, preto, branco e gradiente roxo/ciano).
// A troca usa os activity-alias do manifesto: liga o escolhido
// e desliga os outros, sem fechar o app e sem perder os atalhos
// do icone, que estao declarados em todos os alias.
private enum class IconeApp(
    val alias: String,
    val corFundo: Color?,
) {
    PADRAO("IconePadrao", Color(0xFF090B12)),
    ROXO("IconeRoxo", Color(0xFF7C3AED)),
    CIANO("IconeCiano", Color(0xFF06B6D4)),
    PRETO("IconePreto", Color.Black),
    BRANCO("IconeBranco", Color.White),
    GRADIENTE("IconeGradiente", null),
}

private fun componente(context: Context, icone: IconeApp): ComponentName {
    return ComponentName(
        context.packageName,
        "eu.kanade.tachiyomi.ui.main." + icone.alias,
    )
}

private fun iconeAtual(context: Context): IconeApp {
    val gerenciador = context.packageManager
    return IconeApp.entries.firstOrNull { icone ->
        val estado = gerenciador.getComponentEnabledSetting(
            componente(context, icone),
        )
        estado == PackageManager.COMPONENT_ENABLED_STATE_ENABLED ||
            (
                estado ==
                    PackageManager.COMPONENT_ENABLED_STATE_DEFAULT &&
                    icone == IconeApp.PADRAO
                )
    } ?: IconeApp.PADRAO
}

private fun trocarIcone(context: Context, icone: IconeApp) {
    val gerenciador = context.packageManager
    // Liga o escolhido primeiro, pra nunca ficar sem icone.
    gerenciador.setComponentEnabledSetting(
        componente(context, icone),
        PackageManager.COMPONENT_ENABLED_STATE_ENABLED,
        PackageManager.DONT_KILL_APP,
    )
    IconeApp.entries.filter { it != icone }.forEach { outro ->
        gerenciador.setComponentEnabledSetting(
            componente(context, outro),
            PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
            PackageManager.DONT_KILL_APP,
        )
    }
}

@Composable
private fun nomeIcone(icone: IconeApp): String = stringResource(
    when (icone) {
        IconeApp.PADRAO -> MR.strings.ink_icone_padrao
        IconeApp.ROXO -> MR.strings.ink_icone_roxo
        IconeApp.CIANO -> MR.strings.ink_icone_ciano
        IconeApp.PRETO -> MR.strings.ink_icone_preto
        IconeApp.BRANCO -> MR.strings.ink_icone_branco
        IconeApp.GRADIENTE -> MR.strings.ink_icone_gradiente
    },
)

@Composable
internal fun AppIconPreferenceWidget() {
    val context = LocalContext.current
    var atual by remember { mutableStateOf(iconeAtual(context)) }
    BasePreferenceWidget(
        subcomponent = {
            Column {
                LazyRow(
                    contentPadding = PaddingValues(
                        horizontal = PrefsHorizontalPadding,
                    ),
                    horizontalArrangement = Arrangement.spacedBy(
                        MaterialTheme.padding.small,
                    ),
                ) {
                    items(
                        items = IconeApp.entries,
                        key = { it.name },
                    ) { icone ->
                        Column(
                            modifier = Modifier
                                .width(84.dp)
                                .padding(top = 8.dp),
                            horizontalAlignment =
                            Alignment.CenterHorizontally,
                        ) {
                            PreviaIcone(
                                icone = icone,
                                selected = atual == icone,
                                onClick = {
                                    if (atual != icone) {
                                        trocarIcone(context, icone)
                                        atual = icone
                                        context.toast(
                                            MR.strings.ink_icone_aviso,
                                        )
                                    }
                                },
                            )
                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = nomeIcone(icone),
                                modifier = Modifier.fillMaxWidth(),
                                textAlign = TextAlign.Center,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                style =
                                MaterialTheme.typography.bodyMedium,
                            )
                        }
                    }
                }
                Text(
                    text = stringResource(MR.strings.ink_icone_aviso),
                    modifier = Modifier.padding(
                        horizontal = PrefsHorizontalPadding,
                        vertical = 8.dp,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        },
    )
}

@Composable
private fun PreviaIcone(
    icone: IconeApp,
    selected: Boolean,
    onClick: () -> Unit,
) {
    val forma = RoundedCornerShape(18.dp)
    val fundo = if (icone.corFundo != null) {
        Modifier.background(icone.corFundo)
    } else {
        Modifier.background(
            brush = Brush.linearGradient(
                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
            ),
        )
    }
    Box(
        modifier = Modifier
            .size(72.dp)
            .border(
                width = 3.dp,
                color = if (selected) {
                    MaterialTheme.colorScheme.primary
                } else {
                    DividerDefaults.color
                },
                shape = forma,
            )
            .padding(3.dp)
            .clip(forma)
            .then(fundo)
            .clickable(onClick = onClick),
    ) {
        Image(
            painter = painterResource(R.drawable.ink_icon),
            contentDescription = null,
            modifier = Modifier
                .fillMaxSize()
                .padding(
                    if (icone == IconeApp.PADRAO) 11.dp else 15.dp,
                )
                .clip(RoundedCornerShape(8.dp)),
        )
    }
}
