#!/usr/bin/env python3
"""INKVERSE auditoria 21: servidor HTTP local das fontes (lib 17).

Print do Jefferson (2026-12-27 23:50): folha de servidores com o
aviso "Esta fonte usa um servidor local que o INKVERSE ainda nao
suporta." A API ja tinha tudo (HttpServer/NanoHTTPD,
AnimeHttpSource.createHttpServer(), placeholder http://localhost:1),
mas o app nunca subia o servidor: detalhes bloqueava o toque.

Seguindo o AniZen/Aniyomi (Apache 2.0): quem sobe o servidor e o
player. Se a URL do video (ou de uma legenda) usa o placeholder
localhost:1, o player pede createHttpServer() pra fonte (pelo id
que detalhes/historico/proximo episodio ja passam), sobe numa
porta livre, troca o placeholder pela porta real e toca no MPV.
Ao sair do player, o servidor e encerrado. Erro claro em
portugues se nao abrir. Sem site especifico: compatibilidade
generica com as extensoes dos repositorios cadastrados.

Idempotente e de estado parcialmente aplicado. Nao desfaz player
Netflix (17), proximo episodio, historico nem backup.
"""

from pathlib import Path
import sys

BASE = "app/src/main/java/eu/kanade/tachiyomi"
PLAYER = Path(BASE + "/ui/player/PlayerActivity.kt")
DETALHES = Path(BASE + "/ui/browse/anime/AnimeDetailsScreen.kt")


def aplicar(texto, antigo, novo, marcador, rotulo, remocao=False):
    if remocao:
        if antigo not in texto:
            print(f"  ja removido: {rotulo}")
            return texto
    elif marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado: {rotulo}")
        sys.exit(1)
    print(f"  aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


def corrigir_player() -> None:
    texto = PLAYER.read_text(encoding="utf-8")

    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\n",
        "import eu.kanade.tachiyomi.animesource.model.HttpServer\n"
        "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes",
        "player: imports do servidor local",
    )
    texto = aplicar(
        texto,
        "import kotlinx.coroutines.launch\n",
        "import kotlinx.coroutines.launch\n"
        "import kotlinx.coroutines.withContext\n",
        "import kotlinx.coroutines.withContext",
        "player: import withContext",
    )
    texto = aplicar(
        texto,
        "    var carregando by remember { mutableStateOf(true) }\n",
        "    var carregando by remember { mutableStateOf(true) }\n"
        "    // INKVERSE (auditoria 21): texto do que o player esta\n"
        "    // preparando antes de tocar (servidor local da fonte).\n"
        "    var preparando by remember { mutableStateOf<String?>(null) }\n"
        "    val servidorLocalHolder = remember {\n"
        "        arrayOfNulls<HttpServer>(1)\n"
        "    }\n",
        "val servidorLocalHolder",
        "player: estado de preparacao e servidor local",
    )

    antigo_load = """    LaunchedEffect(uri) {
        val caminho = resolverCaminho(context, uri)
"""
    novo_load = """    LaunchedEffect(uri) {
        // INKVERSE (auditoria 21): fonte da lib 17 pode devolver
        // URL com placeholder http://localhost:1, que so toca com
        // o servidor HTTP local dela no ar. Igual ao AniZen: o
        // player pede createHttpServer() pra fonte, sobe numa
        // porta livre, troca o placeholder e toca; ao sair, o
        // DisposableEffect abaixo encerra o servidor.
        var uriEfetiva = uri
        var legendasEfetivas = legendas
        val precisaLocal = usaPlaceholderLocal(uri.toString()) ||
            legendas.any { usaPlaceholderLocal(it.first) }
        if (precisaLocal) {
            preparando = "Abrindo o servidor local da fonte..."
            val porta = try {
                withContext(Dispatchers.IO) {
                    if (AnimeFontes.fonte(fonteId) == null) {
                        AnimeFontes.carregar(context)
                    }
                    val fonteHttp = AnimeFontes.fonte(fonteId)
                        ?.fonte as? AnimeHttpSource
                        ?: throw IllegalStateException("sem fonte")
                    val servidor = fonteHttp.createHttpServer()
                        ?: throw IllegalStateException("sem servidor")
                    servidor.start()
                    val portaReal = servidor.listeningPort
                    if (portaReal <= 0) {
                        runCatching { servidor.stop() }
                        throw IllegalStateException("sem porta")
                    }
                    servidorLocalHolder[0] = servidor
                    portaReal
                }
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                preparando = null
                erroPlayer = "Não consegui abrir o servidor local " +
                    "desta fonte. Volte e tente outro servidor."
                return@LaunchedEffect
            }
            uriEfetiva = trocarPlaceholderLocal(uri.toString(), porta)
                .toUri()
            legendasEfetivas = legendas.map { (urlLegenda, lang) ->
                trocarPlaceholderLocal(urlLegenda, porta) to lang
            }
            preparando = null
        }
        val caminho = resolverCaminho(context, uriEfetiva)
"""
    texto = aplicar(
        texto,
        antigo_load,
        novo_load,
        "Abrindo o servidor local da fonte",
        "player: sobe o servidor local e troca o placeholder",
    )
    texto = aplicar(
        texto,
        "        legendas.forEach { (urlLegenda, _) ->\n",
        "        legendasEfetivas.forEach { (urlLegenda, _) ->\n",
        "legendasEfetivas.forEach",
        "player: legendas com a porta real",
    )
    texto = aplicar(
        texto,
        """            destruido = true
            runCatching { motor.command("stop") }
""",
        """            destruido = true
            // INKVERSE (auditoria 21): encerra o servidor local
            // da fonte junto com o player.
            runCatching { servidorLocalHolder[0]?.stop() }
            servidorLocalHolder[0] = null
            runCatching { motor.command("stop") }
""",
        "servidorLocalHolder[0]?.stop()",
        "player: encerra o servidor local ao sair",
    )
    # Erro dos 30s nao dispara enquanto prepara o servidor local.
    texto = aplicar(
        texto,
        "                } else if (++ciclosSemDuracao > 60 && erroPlayer == null) {\n",
        "                } else if (preparando == null &&\n"
        "                    ++ciclosSemDuracao > 60 && erroPlayer == null\n"
        "                ) {\n",
        "preparando == null &&",
        "player: sem erro de 30s durante a preparacao",
    )
    texto = aplicar(
        texto,
        '                    text = "Carregando...",\n',
        '                    text = preparando ?: "Carregando...",\n',
        'preparando ?: "Carregando..."',
        "player: texto de preparacao no carregando",
    )
    # Helpers no fim do arquivo.
    if "fun usaPlaceholderLocal" not in texto:
        texto = texto.rstrip() + """

/** URL da lib 17 esperando o servidor local da fonte subir. */
private fun usaPlaceholderLocal(url: String): Boolean {
    return url.contains("localhost:1") || url.contains("127.0.0.1:1")
}

/** Troca o placeholder localhost:1 pela porta real do servidor. */
private fun trocarPlaceholderLocal(url: String, porta: Int): String {
    return url
        .replace("http://localhost:1", "http://localhost:$porta")
        .replace("http://127.0.0.1:1", "http://127.0.0.1:$porta")
        .replace("https://localhost:1", "http://localhost:$porta")
        .replace("https://127.0.0.1:1", "http://127.0.0.1:$porta")
}
"""
        print("  aplicando: player: helpers do placeholder local")
    else:
        print("  ja aplicado: player: helpers do placeholder local")

    PLAYER.write_text(texto, encoding="utf-8")
    print("PlayerActivity.kt: servidor local pronto.")


def corrigir_detalhes() -> None:
    texto = DETALHES.read_text(encoding="utf-8")
    bloco = """            url.contains("localhost:1") || url.contains("127.0.0.1:1") -> {
                erroVideos = "Esta fonte usa um servidor local que o INKVERSE " +
                    "ainda não suporta. Escolha outro servidor."
                return
            }
"""
    texto = aplicar(
        texto,
        bloco,
        "",
        "servidor local que o INKVERSE",
        "detalhes: libera servidor local (player sobe o servidor)",
        remocao=True,
    )
    DETALHES.write_text(texto, encoding="utf-8")
    print("AnimeDetailsScreen.kt: servidor local liberado.")


def main() -> int:
    print("INKVERSE auditoria 21: servidor local das fontes")
    corrigir_player()
    corrigir_detalhes()
    print("Pronto. Rode o Montar INKVERSE e teste a fonte do print.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
