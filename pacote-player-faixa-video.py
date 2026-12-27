#!/usr/bin/env python3
# INKVERSE - Correcao do player: episodio toca sem faixa de video.
#
# Sobe este arquivo sozinho na raiz do repositorio (nenhum outro
# pacote*.py junto): o workflow "Aplicar pacote" roda, aplica, formata
# e commita, sem compilar. Depois rode o "Montar INKVERSE".
#
# Causa: o player forcava o mimeType que a fonte informa
# (video.mimeType) no MediaItem. O AniZen (referencia, Apache 2.0)
# toca via MPV, que fareja o conteudo do link e ignora esse mime;
# no ExoPlayer, mime errado ou generico faz ele montar a fonte de
# midia errada (ex.: progressiva num HLS) e ficar so com audio --
# tempo avancando, tela preta, "sem faixa de video".
#
# O que entra, so no player (PlayerActivity.kt), sem desfazer a 2b
# nem a correcao da imagem (TextureView continua):
# - mime confiavel: quem manda e o link (.m3u8 vira HLS, .mpd vira
#   DASH, .mp4/.mkv/.webm deixa o ExoPlayer farejar); o mime da
#   fonte so e usado se for de streaming e o link nao disser nada.
# - track selector explicito, sem teto de resolucao/bitrate, pra
#   faixa de video nunca ser descartada por restricao herdada.
# - se o primeiro frame nao chegar, retenta sozinho com outras
#   estrategias de mime (farejar / forcar streaming) mantendo a
#   posicao, antes de mostrar o aviso.
# - aviso final com diagnostico: mime recebido e faixas encontradas.
# Idempotente: rodar de novo nao duplica.
import pathlib
import sys

ARQUIVO = pathlib.Path(
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
)


def trocar(texto, antigo, novo, rotulo):
    if novo in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado ({rotulo})", file=sys.stderr)
        sys.exit(1)
    print(f"aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


def main():
    if not ARQUIVO.exists():
        print(f"ERRO: {ARQUIVO} nao existe", file=sys.stderr)
        sys.exit(1)
    texto = ARQUIVO.read_text(encoding="utf-8")

    texto = trocar(
        texto,
        "import androidx.compose.runtime.mutableFloatStateOf\n",
        "import androidx.compose.runtime.mutableFloatStateOf\n"
        "import androidx.compose.runtime.mutableIntStateOf\n",
        "import do estado de tentativa",
    )
    texto = trocar(
        texto,
        "import androidx.media3.exoplayer.ExoPlayer\n",
        "import androidx.media3.exoplayer.ExoPlayer\n"
        "import androidx.media3.exoplayer.trackselection.DefaultTrackSelector\n",
        "import do track selector",
    )

    texto = trocar(
        texto,
        "    var proporcaoVideo by remember { mutableFloatStateOf(16f / 9f) }\n",
        "    var proporcaoVideo by remember { mutableFloatStateOf(16f / 9f) }\n"
        "    // Estrategia de mime: 0 = confiavel pelo link, 1 = farejar,\n"
        "    // 2 = forcar streaming. Retenta sozinho se a imagem nao vier.\n"
        "    var tentativa by remember(uri) { mutableIntStateOf(0) }\n",
        "estado da tentativa",
    )

    texto = trocar(
        texto,
        "    val player = remember(uri) {\n",
        "    val player = remember(uri, tentativa) {\n",
        "player recriado por tentativa",
    )

    texto = trocar(
        texto,
        """                val tipo = mime?.takeIf { it.isNotBlank() } ?: when {
                    uri.toString().contains(".m3u8", ignoreCase = true) ->
                        MimeTypes.APPLICATION_M3U8
                    uri.toString().contains(".mpd", ignoreCase = true) ->
                        MimeTypes.APPLICATION_MPD
                    else -> null
                }
                if (tipo != null) setMimeType(tipo)
""",
        """                // Nao forca o mime da fonte: o AniZen toca via MPV,
                // que fareja o conteudo; no ExoPlayer, mime errado
                // monta a fonte de midia errada e sobra so o audio.
                val tipo = tipoConfiavel(uri.toString(), mime, tentativa)
                if (tipo != null) setMimeType(tipo)
""",
        "mime confiavel no MediaItem",
    )

    texto = trocar(
        texto,
        """            .setMediaSourceFactory(
""",
        """            .setTrackSelector(
                DefaultTrackSelector(context).apply {
                    setParameters(
                        buildUponParameters()
                            .setMaxVideoSize(Int.MAX_VALUE, Int.MAX_VALUE)
                            .setMaxVideoBitrate(Int.MAX_VALUE)
                            .setPreferredAudioLanguage("pt")
                            .build(),
                    )
                },
            )
            .setMediaSourceFactory(
""",
        "track selector sem restricoes",
    )

    texto = trocar(
        texto,
        """    LaunchedEffect(player) {
        delay(10000)
        if (!primeiroFrame && erroPlayer == null) {
            val formato = player.videoFormat
            semImagem = "O vídeo está tocando, mas a imagem não chegou. " +
                "Volte e tente outro servidor ou qualidade." +
                if (formato != null) {
                    " (${formato.codecs ?: formato.sampleMimeType ?: "codec?"}" +
                        " ${formato.width}x${formato.height})"
                } else {
                    " (sem faixa de vídeo)"
                }
        }
    }
""",
        """    LaunchedEffect(player) {
        // So conta o prazo depois que o video comeca de fato, pra
        // internet lenta nao disparar a retentativa.
        while (player.playbackState != Player.STATE_READY) delay(500)
        delay(8000)
        if (!primeiroFrame && erroPlayer == null) {
            if (tentativa < 2) {
                // Sem imagem: tenta outra estrategia de mime antes
                // de desistir, mantendo a posicao salva.
                salvarPosicao(context, uri, player)
                tentativa++
            } else {
                val formato = player.videoFormat
                semImagem = "O vídeo está tocando, mas a imagem não chegou. " +
                    "Volte e tente outro servidor ou qualidade." +
                    if (formato != null) {
                        " (${formato.codecs ?: formato.sampleMimeType ?: "codec?"}" +
                            " ${formato.width}x${formato.height})"
                    } else {
                        " (sem faixa de vídeo; mime da fonte: " +
                            "${mime ?: "nenhum"}; faixas: ${descricaoFaixas(player)})"
                    }
            }
        }
    }
""",
        "retentativa e diagnostico no aviso",
    )

    if "private fun tipoConfiavel" not in texto:
        texto = texto.rstrip() + '''

private fun tipoConfiavel(url: String, mimeFonte: String?, tentativa: Int): String? {
    val link = url.lowercase()
    val mime = mimeFonte?.trim()?.lowercase()?.takeIf { it.isNotBlank() }
    val ehHls = ".m3u8" in link || "playlist" in link
    val ehDash = ".mpd" in link
    val ehArquivo = listOf(".mp4", ".mkv", ".webm", ".mov", ".avi")
        .any { it in link }
    return when (tentativa) {
        // Farejar: nenhum mime forcado, o ExoPlayer decide pelo conteudo.
        1 -> null
        // Forcar streaming quando o link ou a fonte sugerem HLS/DASH.
        2 -> when {
            ehDash || mime == MimeTypes.APPLICATION_MPD -> MimeTypes.APPLICATION_MPD
            ehHls || mime == MimeTypes.APPLICATION_M3U8 -> MimeTypes.APPLICATION_M3U8
            else -> null
        }
        // Quem manda e o link; mime da fonte so vale se for de
        // streaming e o link nao disser nada. Mime generico ou de
        // arquivo forcado num streaming derruba a faixa de video.
        else -> when {
            ehHls -> MimeTypes.APPLICATION_M3U8
            ehDash -> MimeTypes.APPLICATION_MPD
            ehArquivo -> null
            mime == MimeTypes.APPLICATION_M3U8 -> MimeTypes.APPLICATION_M3U8
            mime == MimeTypes.APPLICATION_MPD -> MimeTypes.APPLICATION_MPD
            else -> null
        }
    }
}

private fun descricaoFaixas(player: ExoPlayer): String {
    val faixas = player.currentTracks.groups.flatMap { grupo ->
        (0 until grupo.length).map { indice ->
            val formato = grupo.getTrackFormat(indice)
            val tipo = when (grupo.type) {
                C.TRACK_TYPE_VIDEO -> "video"
                C.TRACK_TYPE_AUDIO -> "audio"
                C.TRACK_TYPE_TEXT -> "legenda"
                else -> "outra"
            }
            "$tipo:${formato.codecs ?: formato.sampleMimeType ?: "?"}"
        }
    }
    return if (faixas.isEmpty()) "nenhuma" else faixas.distinct().joinToString(", ")
}
'''
        print("aplicando: funcoes tipoConfiavel/descricaoFaixas")
    else:
        print("ja aplicado: funcoes tipoConfiavel/descricaoFaixas")

    ARQUIVO.write_text(texto, encoding="utf-8")
    print("Pacote player-faixa-video aplicado.")


if __name__ == "__main__":
    main()
