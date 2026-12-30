package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Info
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.util.Calendar

// INKVERSE pacote 104 (item 33 do PDF de sugestoes):
// aviso de continuacao nos detalhes do anime salvo.
// Reaproveita a franquia do pacote 100 (relacoes da
// busca publica do AniList, com o mesmo cache por
// anime): se existe continuacao (SEQUEL) que ainda
// nao esta salva na biblioteca em nenhuma fonte,
// mostra a faixa "Tem continuacao: X" e tocar busca
// ela nas fontes instaladas. Episodio novo do mesmo
// anime ja avisa pela tela de Atualizacoes (pacotes
// 26 e 33). Consulta so ao abrir os detalhes de
// anime salvo, nada automatico sobre a biblioteca.

object ContinuacaoAnime {

    // Continuacoes ainda nao salvas, na ordem de
    // lancamento da franquia. Ja salva em qualquer
    // fonte (mesma regra de titulo do aviso de
    // repetido, pacote 93) nao avisa de novo.
    suspend fun faltando(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        titulo: String,
    ): List<ItemOrdemAnime> {
        val franquia = withContext(Dispatchers.IO) {
            runCatching {
                OrdemAnime.buscar(context, fonteId, animeUrl, titulo)
            }.getOrNull()
        } ?: return emptyList()
        val continuacoes = franquia
            .filter { !it.atual && it.relacao == "SEQUEL" }
            .take(5)
        val faltando = mutableListOf<ItemOrdemAnime>()
        for (item in continuacoes) {
            val salva = runCatching {
                AnimeBanco.repetidosEmOutraFonte(
                    context,
                    Long.MIN_VALUE,
                    item.tituloBusca,
                ).isNotEmpty() ||
                    AnimeBanco.repetidosEmOutraFonte(
                        context,
                        Long.MIN_VALUE,
                        item.titulo,
                    ).isNotEmpty()
            }.getOrDefault(false)
            if (!salva) faltando.add(item)
        }
        return faltando
    }
}

@Composable
fun FaixaContinuacaoAnime(
    fonteId: Long,
    animeUrl: String,
    titulo: String,
    mostrar: Boolean,
    onBuscar: (String) -> Unit,
) {
    val context = LocalContext.current
    var faltando by remember {
        mutableStateOf<List<ItemOrdemAnime>>(emptyList())
    }

    LaunchedEffect(fonteId, animeUrl, titulo, mostrar) {
        faltando = if (!mostrar || titulo.isBlank()) {
            emptyList()
        } else {
            runCatching {
                ContinuacaoAnime.faltando(
                    context,
                    fonteId,
                    animeUrl,
                    titulo,
                )
            }.getOrDefault(emptyList())
        }
    }

    val primeira = faltando.firstOrNull() ?: return
    val anoAtual = Calendar.getInstance().get(Calendar.YEAR)
    val anunciada = primeira.ano == 0 || primeira.ano > anoAtual
    val rotulo = stringResource(
        if (anunciada) {
            MR.strings.ink_continuacao_anunciada
        } else {
            MR.strings.ink_continuacao_tem
        },
    )
    val resto = faltando.size - 1
    val texto = rotulo + " " + primeira.titulo +
        if (primeira.ano > 0) {
            " (" + primeira.ano + ")"
        } else {
            ""
        } +
        if (resto > 0) {
            " +" + resto
        } else {
            ""
        }

    Surface(
        modifier = Modifier
            .padding(start = 16.dp, top = 12.dp, end = 16.dp)
            .clickable { onBuscar(primeira.tituloBusca) },
        shape = MaterialTheme.shapes.medium,
        color = MaterialTheme.colorScheme.primaryContainer,
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Info,
                contentDescription = null,
                modifier = Modifier.size(20.dp),
                tint = MaterialTheme.colorScheme.onPrimaryContainer,
            )
            Spacer(Modifier.width(8.dp))
            Column {
                Text(
                    text = texto,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme
                        .onPrimaryContainer,
                )
                Text(
                    text = stringResource(
                        MR.strings.ink_continuacao_dica,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme
                        .onPrimaryContainer,
                )
            }
        }
    }
}
