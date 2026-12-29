#!/usr/bin/env python3
# INKVERSE - auditoria 56: WebView do anime abrindo o
# Google em vez da pagina do anime (relato dele
# 2026-12-29 01:21: "A webview do anime nao ta pegando
# ele vai pra direito pro google").
# Causa: diferente do manga, que pede a URL pra fonte
# (getMangaUrl) e abre a tela WebView de dentro do app
# (WebViewRoute), o anime montava a URL na mao juntando
# baseUrl + caminho e abria um ACTION_VIEW externo. URL
# sem esquema http/https valido (base sem esquema, caminho
# solto) cai no navegador como texto de busca, e o
# navegador abre a busca do Google.
# Correcao igual ao manga: pede a URL pra fonte
# (getAnimeUrl, que ja resolve caminho relativo e
# sobrescritas da extensao), confere esquema e host, e
# abre a WebView interna com titulo e fonte (headers e
# cookies do mesmo caminho do manga). Fonte sem URL
# utilizavel mostra aviso em portugues em vez de abrir
# busca. Segurar copia o endereco, igual ao manga.
# Aplicar SO DEPOIS do pacote 55, na ordem da leva.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)

EDICOES = [
    (
        DETALHES,
        "import da rota webview",
        """import mihon.core.navigation.LocalNavigator
""",
        """import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.WebViewRoute
""",
    ),
    (
        DETALHES,
        "webview interna igual ao manga",
        """                                val urlWeb = anime?.url?.let { url ->
                                    when {
                                        url.startsWith("http") -> url
                                        carregada?.fonte is AnimeHttpSource ->
                                            (carregada?.fonte as AnimeHttpSource)
                                                .baseUrl.trimEnd('/') + "/" +
                                                url.trimStart('/')
                                        else -> null
                                    }
                                }
                                if (urlWeb != null) {
                                    AcaoDetalhesAnime(
                                        rotulo = "WebView",
                                        icone = MaterialSymbols.Rounded.Public,
                                        ativo = false,
                                        onClick = {
                                            runCatching {
                                                context.startActivity(
                                                    Intent(
                                                        Intent.ACTION_VIEW,
                                                        Uri.parse(urlWeb),
                                                    ),
                                                )
                                            }
                                        },
                                    )
                                }
""",
        """                                // INKVERSE (auditoria 56): igual ao
                                // manga - a URL vem da fonte
                                // (getAnimeUrl) e abre na WebView
                                // de dentro do app. Antes montava
                                // baseUrl + caminho e abria
                                // ACTION_VIEW externo; URL sem
                                // esquema valido virava busca no
                                // navegador e caia no Google.
                                val fonteHttp =
                                    carregada?.fonte as? AnimeHttpSource
                                if (fonteHttp != null) {
                                    AcaoDetalhesAnime(
                                        rotulo = "WebView",
                                        icone = MaterialSymbols.Rounded.Public,
                                        ativo = false,
                                        onClick = {
                                            val atual = anime
                                                ?: return@AcaoDetalhesAnime
                                            val urlWeb = urlWebDoAnime(
                                                fonteHttp,
                                                atual,
                                            )
                                            if (urlWeb == null) {
                                                context.toast(
                                                    "Esta fonte não deu o " +
                                                        "endereço da página " +
                                                        "deste anime.",
                                                )
                                            } else {
                                                navigator.push(
                                                    WebViewRoute(
                                                        url = urlWeb,
                                                        initialTitle =
                                                            atual.title,
                                                        sourceId = fonteId,
                                                    ),
                                                )
                                            }
                                        },
                                        onLongClick = {
                                            val atual = anime
                                                ?: return@AcaoDetalhesAnime
                                            val urlWeb = urlWebDoAnime(
                                                fonteHttp,
                                                atual,
                                            )
                                            if (urlWeb == null) {
                                                context.toast(
                                                    "Esta fonte não deu o " +
                                                        "endereço da página " +
                                                        "deste anime.",
                                                )
                                            } else {
                                                context.copyToClipboard(
                                                    urlWeb,
                                                    urlWeb,
                                                )
                                            }
                                        },
                                    )
                                }
""",
    ),
    (
        DETALHES,
        "ajudante da url web do anime",
        """// INKVERSE (auditoria 39): grupo de relacionados com
""",
        """// INKVERSE (auditoria 56): endereco da pagina do anime
// na fonte, do mesmo jeito que o manga pede o dele
// (getMangaUrl). Devolve null quando a fonte nao da uma
// URL http/https com host, pra tela avisar em portugues
// em vez de abrir busca no navegador.
private fun urlWebDoAnime(
    fonte: AnimeHttpSource,
    anime: SAnime,
): String? {
    val url = runCatching { fonte.getAnimeUrl(anime) }
        .getOrNull()
        ?.trim()
        .orEmpty()
    val uri = runCatching { Uri.parse(url) }.getOrNull()
        ?: return null
    val esquemaOk = uri.scheme == "http" || uri.scheme == "https"
    return if (esquemaOk && !uri.host.isNullOrBlank()) url else null
}

// INKVERSE (auditoria 39): grupo de relacionados com
""",
    ),
]


def main() -> int:
    for arquivo, nome, antes, depois in EDICOES:
        destino = RAIZ / arquivo
        if not destino.exists():
            print("ERRO: arquivo nao encontrado:", arquivo)
            return 1
        texto = destino.read_text(encoding="utf-8")
        if depois in texto:
            print("ja aplicado, pulando:", nome)
            continue
        if antes not in texto:
            print("ERRO: ancora nao encontrada em", arquivo, ":", nome)
            return 1
        destino.write_text(texto.replace(antes, depois, 1), encoding="utf-8")
        print("aplicado:", nome)
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
