package eu.kanade.presentation.more.onboarding

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import eu.kanade.tachiyomi.R
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.padding
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 166 (item 51 do PDF): tela de boas-vindas.
// Primeira etapa do fluxo que ja existia, compacta: logo dele,
// manga e anime, fontes/repositorios, layouts e o basico pra
// comecar, com pular. So aparece na primeira abertura de
// instalacao nova; quem ja usa nunca ve (ver MainActivity).
internal class WelcomeStep(
    private val onSkip: () -> Unit,
) : OnboardingStep {

    override val isComplete: Boolean = true

    @Composable
    override fun Content() {
        // Sem verticalScroll proprio: o InfoScreen que
        // envolve o fluxo ja rola a tela; rolagem dentro
        // de rolagem derrubava o app ao abrir as
        // boas-vindas (crash da 6.1.1, 2026-12-30).
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(
                MaterialTheme.padding.small,
            ),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Image(
                painter = painterResource(R.drawable.ink_icon),
                contentDescription = null,
                modifier = Modifier
                    .size(88.dp)
                    .clip(RoundedCornerShape(22.dp)),
            )
            Text(
                text = stringResource(
                    MR.strings.ink_boas_vindas_titulo,
                ),
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                textAlign = TextAlign.Center,
            )
            Text(
                text = stringResource(
                    MR.strings.ink_boas_vindas_subtitulo,
                ),
                style = MaterialTheme.typography.bodyMedium,
                textAlign = TextAlign.Center,
            )
            Spacer(modifier = Modifier.height(4.dp))
            Linha(
                MR.strings.ink_boas_vindas_manga_titulo,
                MR.strings.ink_boas_vindas_manga_descricao,
            )
            Linha(
                MR.strings.ink_boas_vindas_anime_titulo,
                MR.strings.ink_boas_vindas_anime_descricao,
            )
            Linha(
                MR.strings.ink_boas_vindas_fontes_titulo,
                MR.strings.ink_boas_vindas_fontes_descricao,
            )
            Linha(
                MR.strings.ink_boas_vindas_visual_titulo,
                MR.strings.ink_boas_vindas_visual_descricao,
            )
            TextButton(
                onClick = onSkip,
                modifier = Modifier.align(Alignment.End),
            ) {
                Text(
                    stringResource(MR.strings.ink_boas_vindas_pular),
                )
            }
        }
    }

    @Composable
    private fun Linha(
        titulo: dev.icerock.moko.resources.StringResource,
        descricao: dev.icerock.moko.resources.StringResource,
    ) {
        Column(modifier = Modifier.fillMaxWidth()) {
            Text(
                text = stringResource(titulo),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            Text(
                text = stringResource(descricao),
                style = MaterialTheme.typography.bodySmall,
            )
        }
    }
}
