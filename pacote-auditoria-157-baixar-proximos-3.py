# Pacote 157 - item 36 do PDF de sugestoes: baixar
# automaticamente os proximos 3 episodios.
#
# Sobre o main com 11-156, sem desfazer nada. Nasce
# DESLIGADO (biblioteca gigante): a opcao fica na tela
# Mais -> Downloads de anime, junto das outras opcoes de
# download. Ligada, ao abrir um episodio no player os 3
# episodios seguintes entram na fila que ja existe
# (pacotes 29-30), resolvendo servidor/qualidade do
# mesmo jeito da troca de episodio e lembrando a escolha.
# Quem ja esta baixado, na fila, pausado ou com erro nao
# duplica nem e reativado sozinho (pausa dele e respeitada);
# com "baixar so no Wi-Fi" ligado e sem Wi-Fi, nem resolve
# servidor (nao gasta dados moveis); modo anonimo nao
# dispara. Torrent, servidor local e DASH continuam sem
# baixar, como no download manual. Textos novos como
# recurso de idioma (pacote 75). Nao altera
# .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

NOVO_ARQUIVO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "BaixarProximosAutomatico.kt"
)

CONTEUDO_NOVO = r'''package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import kotlinx.coroutines.CancellationException

// INKVERSE pacote 157 (item 36 do PDF de sugestoes):
// baixar automaticamente os proximos 3 episodios.
// Nasce desligado nas opcoes de Downloads de anime;
// ligado, ao abrir um episodio no player os 3 seguintes
// entram na fila que ja existe, resolvendo servidor e
// qualidade do mesmo jeito da troca de episodio. Quem
// ja esta baixado, na fila, pausado ou com erro nao
// duplica nem e reativado sozinho: a pausa dele e
// respeitada e erro nao vira tentativa em loop a cada
// abertura. Com "baixar so no Wi-Fi" ligado e sem
// Wi-Fi, nem resolve servidor, pra nao gastar dados
// moveis. Falha de um episodio nao trava os outros nem
// o episodio tocando. Devolve quantos entraram na fila.
suspend fun baixarProximosTresAutomatico(
    context: Context,
    fonteId: Long,
    animeId: Long,
    animeUrl: String,
    animeTitulo: String,
    episodios: List<EpisodioSalvo>,
    episodioAtualId: Long,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
): Int {
    val app = context.applicationContext
    if (!AnimeDownloads.baixarProximos3Automatico(app)) return 0
    if (!AnimeDownloads.podeBaixarAutomaticoAgora(app)) return 0
    if (fonteId < 0 || animeUrl.isBlank()) return 0
    val ordenados = episodios.sortedWith(
        compareBy<EpisodioSalvo> { it.numero }
            .thenBy { it.nome.lowercase() },
    )
    val indiceAtual = ordenados.indexOfFirst {
        it.id == episodioAtualId
    }
    if (indiceAtual < 0) return 0
    val proximos = ordenados.drop(indiceAtual + 1).take(3)
    var entraram = 0
    for (episodio in proximos) {
        try {
            val existente = AnimeDownloads.itemDe(
                app,
                fonteId,
                animeUrl,
                episodio.url,
            )
            if (existente != null) continue
            val escolhido = resolverEpisodioVizinho(
                context = app,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                episodio = episodio,
                servidorPreferido = servidorPreferido,
                qualidadePreferida = qualidadePreferida,
            ) ?: continue
            val erro = AnimeDownloads.enfileirar(
                context = app,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = null,
                episodioUrl = episodio.url,
                episodioNome = episodio.nome.ifBlank {
                    if (episodio.numero > 0) {
                        val numero = episodio.numero
                        "Episódio " + if (numero % 1.0 == 0.0) {
                            numero.toInt().toString()
                        } else {
                            numero.toString().replace(".", ",")
                        }
                    } else {
                        "Episódio"
                    }
                },
                episodioNumero = episodio.numero,
                animeId = animeId,
                episodioId = episodio.id,
                escolhivel = escolhido,
            )
            if (erro == null) entraram++
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Servidor que falhou fica pra proxima abertura
            // ou pro download manual; nada aparece na tela.
        }
    }
    return entraram
}
'''

STRINGS_EN = (
    '    <string name="ink_baixar_proximos_3_automatico">'
    "Automatically download the next 3 episodes</string>\n"
    '    <string name="ink_ao_assistir_um_episodio_os_3">'
    "When you watch an episode, the next 3 go into the "
    "download queue. Respects download only on Wi-Fi"
    "</string>\n"
)

STRINGS_PT = (
    '    <string name="ink_baixar_proximos_3_automatico">'
    "Baixar automaticamente os próximos 3 episódios"
    "</string>\n"
    '    <string name="ink_ao_assistir_um_episodio_os_3">'
    "Ao assistir um episódio, os 3 seguintes entram na "
    "fila de download. Respeita o baixar só no Wi-Fi"
    "</string>\n"
)

EDICOES = [
    # Preferencia nova no motor de downloads, desligada
    # por padrao, junto das outras opcoes.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
        "anime/AnimeDownloads.kt",
        """    fun definirApagarDepoisAssistir(context: Context, valor: Boolean) {
        prefs(context).edit().putBoolean("apagar_depois_assistir", valor).apply()
    }
""",
        """    fun definirApagarDepoisAssistir(context: Context, valor: Boolean) {
        prefs(context).edit().putBoolean("apagar_depois_assistir", valor).apply()
    }

    // INKVERSE pacote 157 (item 36 do PDF): baixar
    // automaticamente os proximos 3 episodios ao assistir.
    // Nasce desligado; quem liga e ele, nas opcoes de
    // Downloads de anime.
    fun baixarProximos3Automatico(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_proximos_3_automatico", false)
    }

    fun definirBaixarProximos3Automatico(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("baixar_proximos_3_automatico", valor)
            .apply()
    }

    // O automatico so resolve servidor e enfileira quando
    // pode baixar agora: com "so no Wi-Fi" ligado e sem
    // Wi-Fi, nada sai do aparelho (nem a busca de servidor
    // gasta dados moveis).
    fun podeBaixarAutomaticoAgora(context: Context): Boolean {
        return !somenteWifi(context) || emWifiOuCabo(context)
    }
""",
    ),
    # Player: import do gatilho.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
        "PlayerActivity.kt",
        "import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo\n"
        "import eu.kanade.tachiyomi.ui.browse.anime."
        "baixarProximosTresAutomatico\n",
    ),
    # Player: ao abrir o episodio (lista carregada), os 3
    # seguintes entram na fila se a opcao estiver ligada.
    # Modo anonimo nao dispara, igual ao historico.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
        "PlayerActivity.kt",
        "    val indiceAtual = episodiosLista.indexOfFirst "
        "{ it.id == episodioId }\n",
        """    // INKVERSE pacote 157 (item 36 do PDF): baixar
    // automaticamente os proximos 3 episodios. So com a
    // opcao ligada nas opcoes de Downloads de anime
    // (nasce desligada) e fora do modo anonimo; a fila,
    // o Wi-Fi e os limites sao os que ja existem, e
    // quem ja esta baixado ou na fila nao duplica. Roda
    // fora da thread da tela e falha nao aparece nem
    // trava o episodio tocando.
    LaunchedEffect(episodiosLista, episodioId, modoAnonimo) {
        val urlAnime = animeUrl
        if (modoAnonimo || episodiosLista.isEmpty() ||
            urlAnime.isNullOrBlank()
        ) {
            return@LaunchedEffect
        }
        try {
            withContext(Dispatchers.IO) {
                baixarProximosTresAutomatico(
                    context = context,
                    fonteId = fonteId,
                    animeId = animeId,
                    animeUrl = urlAnime,
                    animeTitulo = animeTitulo.orEmpty(),
                    episodios = episodiosLista,
                    episodioAtualId = episodioId,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida
                        ?: configPlayer.qualidadePreferidaPadrao
                            .takeIf { it > 0 },
                )
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Automatico silencioso: erro aqui nunca
            // aparece no player.
        }
    }
    val indiceAtual = episodiosLista.indexOfFirst { it.id == episodioId }
""",
    ),
    # Tela de Downloads: estado da opcao nova.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
        "anime/AnimeDownloadsScreen.kt",
        "    var apagarDepoisAssistir by remember "
        "{ mutableStateOf(false) }\n",
        "    var apagarDepoisAssistir by remember "
        "{ mutableStateOf(false) }\n"
        "    var baixarProximos3 by remember "
        "{ mutableStateOf(false) }\n",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
        "anime/AnimeDownloadsScreen.kt",
        """        apagarDepoisAssistir = runCatching {
            AnimeDownloads.apagarDepoisAssistir(context)
        }.getOrDefault(false)
""",
        """        apagarDepoisAssistir = runCatching {
            AnimeDownloads.apagarDepoisAssistir(context)
        }.getOrDefault(false)
        baixarProximos3 = runCatching {
            AnimeDownloads.baixarProximos3Automatico(context)
        }.getOrDefault(false)
""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
        "anime/AnimeDownloadsScreen.kt",
        "            // INKVERSE pacote 80: apagar de uma vez os\n",
        """            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_baixar_proximos_3_automatico,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_ao_assistir_um_episodio_os_3,
                ),
                marcado = baixarProximos3,
                onMudar = { valor ->
                    baixarProximos3 = valor
                    AnimeDownloads
                        .definirBaixarProximos3Automatico(
                            context,
                            valor,
                        )
                },
            )
            // INKVERSE pacote 80: apagar de uma vez os
""",
    ),
    # Textos como recurso de idioma (pacote 75).
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_baixar_so_no_wi_fi">'
        "Download only on Wi-Fi</string>\n",
        STRINGS_EN
        + '    <string name="ink_baixar_so_no_wi_fi">'
        "Download only on Wi-Fi</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_baixar_so_no_wi_fi">'
        "Baixar só no Wi-Fi</string>\n",
        STRINGS_PT
        + '    <string name="ink_baixar_so_no_wi_fi">'
        "Baixar só no Wi-Fi</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_baixar_so_no_wi_fi">'
        "Baixar só no Wi-Fi</string>\n",
        STRINGS_PT
        + '    <string name="ink_baixar_so_no_wi_fi">'
        "Baixar só no Wi-Fi</string>\n",
    ),
]

CHANGELOG = """
## INKVERSE pacote 157 — baixar os próximos 3 automaticamente (item 36 do PDF)

- Nova opção "Baixar automaticamente os próximos 3 episódios" em Mais -> Downloads de anime, desligada por padrão. Ligada, ao assistir um episódio os 3 seguintes entram na fila de download que já existe, com o servidor e a qualidade lembrados; quem já está baixado, na fila, pausado ou com erro não duplica nem é reativado sozinho. Respeita o "baixar só no Wi-Fi" (sem Wi-Fi, nem busca servidor) e o modo anônimo não dispara. Torrent, servidor local e DASH continuam sem baixar, como no download manual.
"""


def main() -> int:
    # Confere tudo antes de escrever: ancora faltando ou
    # repetida, arquivo novo diferente e pacote anterior
    # faltando abortam sem tocar em nada.
    changelog = RAIZ / "CHANGELOG.md"
    if not changelog.exists():
        print("ERRO: CHANGELOG.md nao encontrado")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 157" not in texto_changelog and (
        "pacote 156" not in texto_changelog
    ):
        print(
            "ERRO: pacote 156 ainda nao aplicado; "
            "suba o 157 depois dele"
        )
        return 1

    finais = {}

    novo = RAIZ / NOVO_ARQUIVO
    if novo.exists():
        if novo.read_text(encoding="utf-8") == CONTEUDO_NOVO:
            print(f"ja aplicado: {NOVO_ARQUIVO}")
        else:
            print(
                f"ERRO: {NOVO_ARQUIVO} ja existe diferente; "
                "nao sobrescrevo"
            )
            return 1
    else:
        finais[novo] = CONTEUDO_NOVO

    # Edicoes agrupadas por arquivo, aplicadas em ordem
    # sobre o texto atual: estado parcial converge.
    por_arquivo = {}
    for caminho, antigo, novo_texto in EDICOES:
        por_arquivo.setdefault(caminho, []).append(
            (antigo, novo_texto),
        )
    for caminho, lista in por_arquivo.items():
        arquivo = RAIZ / caminho
        if not arquivo.exists():
            print(f"ERRO: arquivo nao encontrado: {caminho}")
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        mudou = False
        for antigo, novo_texto in lista:
            if novo_texto in texto:
                print(f"ja aplicado: {caminho}")
                continue
            if texto.count(antigo) != 1:
                print(
                    f"ERRO: ancora aparece "
                    f"{texto.count(antigo)}x em {caminho}: "
                    f"{antigo[:60]!r}"
                )
                return 1
            texto = texto.replace(antigo, novo_texto, 1)
            mudou = True
        if mudou:
            finais[arquivo] = texto

    if "pacote 157" in texto_changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        finais[changelog] = (
            texto_changelog.rstrip("\n") + "\n" + CHANGELOG
        )

    for arquivo, conteudo in finais.items():
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8")
        print(f"aplicado: {arquivo.relative_to(RAIZ)}")

    print(
        "Pacote 157 pronto: baixar os proximos 3 "
        "automaticamente (item 36 do PDF)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
