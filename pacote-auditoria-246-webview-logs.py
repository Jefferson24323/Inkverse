# Pacote 246 - Etapa 11: revisar WebView e logs com URL.
# Ja existia: cabecalhos da fonte so pro host da pagina
# aberta (shouldOverrideUrlLoading confere o host) e cookie
# de terceiro liberado pro login/Cloudflare funcionar.
# Faltava: acesso a arquivo/conteudo local desligado de
# forma explicita, bloqueio de esquema que nao e web
# (file://, content://, intent:// e afins caiam na propria
# WebView) e logs sem URL completa com parametro sensivel.
# Sem chave/token no app, nada destrutivo, conta por
# ultimo, Etapa 6 dispensada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 245" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 245 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


# 1) WebView sem acesso a arquivo/conteudo local. JavaScript,
# armazenamento DOM e cookie de terceiro continuam ligados,
# que e o que login de fonte e Cloudflare precisam. O que
# sai e a pagina conseguir abrir arquivo do aparelho ou
# conteudo de outro app pela WebView da fonte.
editar(
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/util/system/WebViewUtil.kt",
    """        cacheMode = WebSettings.LOAD_DEFAULT
""",
    """        cacheMode = WebSettings.LOAD_DEFAULT

        // INKVERSE pacote 246: pagina de fonte nao abre
        // arquivo local nem conteudo de outro app.
        // JavaScript, DOM e cookie de terceiro seguem
        // ligados pro login e pro Cloudflare da fonte.
        allowFileAccess = false
        allowContentAccess = false
        allowFileAccessFromFileURLs = false
        allowUniversalAccessFromFileURLs = false
""",
)
editar(
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/util/system/WebViewUtil.kt",
    """@SuppressLint("SetJavaScriptEnabled")
fun WebView.setDefaultSettings() {
""",
    """@SuppressLint("SetJavaScriptEnabled")
@Suppress("DEPRECATION")
fun WebView.setDefaultSettings() {
""",
)

# 2) Navegacao da WebView so http/https (e about:blank).
# Antes so intent:// era barrado e o resto voltava pra
# propria WebView tentar abrir, inclusive file:// e
# content://. Cabecalho da fonte continua indo so pro
# host da pagina aberta, como ja era; outro host navega
# sem cabecalho nenhum da fonte.
editar(
    "app/src/main/java/eu/kanade/presentation/webview/WebViewScreenContent.kt",
    """                // Ignore intents urls
                if (url.startsWith("intent://")) return true

                // Only send source headers to the source itself
                if (!request.url.host.equals(headersHost, ignoreCase = true)) return false

                // Only open valid web urls
                if (url.startsWith("http") || url.startsWith("https")) {
                    if (url != view?.url) {
                        view?.loadUrl(url, headers)
                        return true
                    }
                }

                return false
""",
    """                // INKVERSE pacote 246: so esquema web navega
                // aqui dentro. file://, content://,
                // intent:// e afins sao barrados em vez de
                // a WebView tentar abrir arquivo local ou
                // outro app a partir da pagina da fonte.
                val scheme = request.url.scheme?.lowercase()
                if (scheme == "about") return false
                if (scheme != "http" && scheme != "https") return true

                // Only send source headers to the source itself
                if (!request.url.host.equals(headersHost, ignoreCase = true)) return false

                if (url != view?.url) {
                    view?.loadUrl(url, headers)
                    return true
                }

                return false
""",
)

# 3) Log da WebView sem URL completa: so o host, sem
# caminho nem parametro (token de login costuma ir no
# parametro). O log de limpar cookies idem.
editar(
    "app/src/main/java/eu/kanade/presentation/webview/WebViewScreenContent.kt",
    """                        "priority=${detail.rendererPriorityAtExit()}, url=$currentUrl"
""",
    """                        "priority=${detail.rendererPriorityAtExit()}, " +
                        "host=${currentUrl.toUri().host}"
""",
)
editar(
    "app/src/main/java/eu/kanade/tachiyomi/ui/webview/WebViewViewModel.kt",
    """            logcat { "Cleared $cleared cookies for: $url" }
""",
    """            // INKVERSE pacote 246: log so com o host, sem
            // caminho nem parametro da URL.
            logcat { "Cleared $cleared cookies for host: ${it.host}" }
""",
)

# 4) Documento da fatia.
novo_arquivo(
    "docs/architecture/ETAPA-11-WEBVIEW-LOGS-246.md",
    """# Etapa 11 — WebView e logs com URL (pacote 246)

## O que ja existia

- Cabecalhos da fonte (mangá e anime, pacote 200) so sao
  enviados pro host da pagina aberta: navegacao pra outro
  host vai sem cabecalho da fonte.
- Cookie de terceiro liberado e JavaScript/armazenamento
  DOM ligados, que e o que login de fonte e Cloudflare
  precisam. Isso nao muda.

## O que faltava e entrou

- Acesso a arquivo e conteudo local desligado de forma
  explicita nas configuracoes padrao da WebView
  (`allowFileAccess`, `allowContentAccess` e as variantes
  de URL de arquivo), em vez de depender do padrao do
  Android.
- Navegacao dentro da WebView so aceita http/https (e
  about:blank). Antes so `intent://` era barrado e o
  resto, inclusive `file://` e `content://`, voltava pra
  propria WebView tentar abrir.
- Logs da WebView sem URL completa: queda do processo de
  renderizacao e limpar cookies registram so o host, sem
  caminho nem parametro, onde token de login costuma ir.

## Limites honestos

- Cookie da fonte continua no CookieManager do aparelho,
  como qualquer navegador: e o que mantem o login. Limpar
  cookies da fonte continua no menu da WebView.
- A URL completa continua visivel na barra da tela pra
  quem esta usando o aparelho; o que saiu foi do log.
- Conteudo misto segue o padrao do Android pra versao do
  app; fonte http antiga continua abrindo como antes.

## Fila da Etapa 11

- Auditoria de dependencias e analise estatica no
  pipeline (workflow e edicao manual do proprietario),
  com relatorio sem segredo.
- Procedimento de incidente: triagem, correcao,
  comunicacao e release emergencial pelo fluxo de
  pacotes atual.
- Validacao no aparelho: WebView de fonte com login e
  Cloudflare abrindo normal, link pra outro site sem
  cabecalho da fonte, e os fluxos do pacote 245
  (compartilhar, instalar, player externo, captura/GIF).
""",
)

# 5) Changelog e novidades (mudanca visivel pra quem instala).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 245\n",
    """## INKVERSE pacote 246

Etapa 11, quarta fatia: WebView e logs com URL. Os
cabecalhos da fonte ja so iam pro host da pagina aberta;
agora a WebView tambem nao abre arquivo local nem conteudo
de outro app, navegacao interna so aceita http/https e os
logs da WebView registram so o host, sem caminho nem
parametro. Login de fonte e Cloudflare continuam iguais.
Sem chave/token no app, conta por ultimo, Etapa 6
dispensada. NOVIDADES anotado pt+en.

## INKVERSE pacote 245
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Segurança: o site da fonte aberto dentro do app não alcança arquivos do aparelho nem outros aplicativos, e os registros internos não guardam mais o endereço completo das páginas visitadas. Login nas fontes continua igual.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- Security: a source website opened inside the app can no longer reach files on the device or other apps, and internal logs no longer keep the full address of visited pages. Signing in to sources works the same.
""",
)

print("Pacote 246 aplicado: Etapa 11, WebView e logs com URL.")
