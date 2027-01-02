# Pacote 338 - procurar a versao nova sem
# dar HTTP error 403.
#
# Print dele de 2027-01-02 00:35: tela
# Sobre, Stable v0.7.6, aviso "HTTP error
# 403" ao procurar atualizacao. "To tentando
# instalar a nova versao".
#
# Causa: a procura usava so a API do GitHub
# (api.github.com/.../releases/latest), que
# sem conta aceita 60 consultas por hora por
# endereco de rede. Na rede movel o endereco
# e compartilhado com muita gente, o limite
# estoura e a consulta volta 403. Conferido
# fora do app: a mesma consulta respondeu
# 403 com X-RateLimit-Limit 60 e Remaining
# 0, enquanto github.com/.../releases/latest
# respondeu o redirecionamento normal pra
# versao nova. O download em si nunca foi o
# problema: ele baixa do link da release,
# que nao passa pela API.
#
# Correcao: a consulta a API vai com os
# cabecalhos que o GitHub pede (Accept,
# versao da API e identificacao do app). Se
# voltar 403 ou 429, a procura cai pra rota
# sem API: o redirecionamento de
# releases/latest diz a versao, a lista de
# arquivos da release (expanded_assets)
# traz nome, tamanho, data e o SHA-256 do
# APK, e as notas vem do NOVIDADES.md da
# propria versao. Origem, canal, data,
# tamanho e SHA-256 continuam mostrados
# antes de baixar, o download continua so
# depois que ele aceita, e integridade e
# mesma assinatura continuam conferidas no
# arquivo baixado. Sem token nem chave no
# app e sem instalacao silenciosa. Se as
# duas rotas falharem, o aviso sai em
# portugues dizendo o limite e em quantos
# minutos libera, em vez de "HTTP error
# 403".
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 337" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 337 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


SERVICO = "data/src/main/java/tachiyomi/data/release/ReleaseServiceImpl.kt"

# 1) Imports: await no lugar de awaitSuccess
#    (precisa do codigo e dos cabecalhos da
#    resposta), HttpException, CacheControl,
#    Headers e IOException.
editar(
    SERVICO,
    "import eu.kanade.tachiyomi.network.GET\n"
    "import eu.kanade.tachiyomi.network.NetworkHelper\n"
    "import eu.kanade.tachiyomi.network.awaitSuccess\n"
    "import eu.kanade.tachiyomi.network.parseAs\n"
    "import kotlinx.coroutines.Dispatchers\n"
    "import kotlinx.coroutines.withContext\n"
    "import kotlinx.serialization.json.Json\n"
    "import tachiyomi.domain.release.interactor.GetApplicationRelease\n"
    "import tachiyomi.domain.release.model.Release\n"
    "import tachiyomi.domain.release.service.ReleaseService\n",
    "import eu.kanade.tachiyomi.network.GET\n"
    "import eu.kanade.tachiyomi.network.HttpException\n"
    "import eu.kanade.tachiyomi.network.NetworkHelper\n"
    "import eu.kanade.tachiyomi.network.await\n"
    "import eu.kanade.tachiyomi.network.parseAs\n"
    "import kotlinx.coroutines.Dispatchers\n"
    "import kotlinx.coroutines.withContext\n"
    "import kotlinx.serialization.json.Json\n"
    "import okhttp3.CacheControl\n"
    "import okhttp3.Headers\n"
    "import tachiyomi.domain.release.interactor.GetApplicationRelease\n"
    "import tachiyomi.domain.release.model.Release\n"
    "import tachiyomi.domain.release.service.ReleaseService\n"
    "import java.io.IOException\n",
)

# 2) A procura passa pela funcao nova, que
#    trata o 403; o resto (escolha do APK,
#    validacao dos links oficiais e a tela
#    com origem/canal/data/tamanho/SHA-256)
#    continua igual.
editar(
    SERVICO,
    "    override suspend fun latest(arguments: GetApplicationRelease.Arguments): Release? {\n"
    "        val release = withContext(Dispatchers.IO) {\n"
    "            with(json) {\n"
    "                networkService.client\n"
    "                    .newCall(GET(\"https://api.github.com/repos/${arguments.repository}/releases/latest\"))\n"
    "                    .awaitSuccess()\n"
    "                    .parseAs<GithubRelease>()\n"
    "            }\n"
    "        }\n",
    "    override suspend fun latest(arguments: GetApplicationRelease.Arguments): Release? {\n"
    "        val release = withContext(Dispatchers.IO) {\n"
    "            buscarRelease(arguments)\n"
    "        }\n",
)

# 3) Consulta com cabecalhos, rota sem API
#    no 403/429 e aviso em portugues se as
#    duas rotas falharem.
editar(
    SERVICO,
    "    private fun getAsset(release: GithubRelease, isFoss: Boolean): GitHubAsset? {\n",
    "    // INKVERSE pacote 338: a API do GitHub sem conta aceita\n"
    "    // 60 consultas por hora por endereco de rede. Na rede\n"
    "    // movel o endereco e compartilhado com muita gente, o\n"
    "    // limite estoura e a consulta volta 403 (print dele de\n"
    "    // 2027-01-02, \"HTTP error 403\" ao procurar a versao\n"
    "    // nova). Nesse caso a procura cai pra rota sem API: o\n"
    "    // redirecionamento de releases/latest diz a versao, a\n"
    "    // lista de arquivos da release traz nome, tamanho,\n"
    "    // data e o SHA-256, e as notas vem do NOVIDADES.md da\n"
    "    // propria versao. Origem, canal, data, tamanho e\n"
    "    // SHA-256 continuam mostrados antes de baixar, e o\n"
    "    // download continua so depois que ele aceita.\n"
    "    private suspend fun buscarRelease(\n"
    "        arguments: GetApplicationRelease.Arguments,\n"
    "    ): GithubRelease {\n"
    "        val cabecalhos = Headers.Builder()\n"
    "            .add(\"Accept\", \"application/vnd.github+json\")\n"
    "            .add(\"X-GitHub-Api-Version\", \"2022-11-28\")\n"
    "            .add(\"User-Agent\", \"INKVERSE-Android\")\n"
    "            .build()\n"
    "        val resposta = networkService.client\n"
    "            .newCall(\n"
    "                GET(\n"
    "                    \"https://api.github.com/repos/${arguments.repository}/releases/latest\",\n"
    "                    cabecalhos,\n"
    "                ),\n"
    "            )\n"
    "            .await()\n"
    "        if (resposta.isSuccessful) {\n"
    "            return with(json) { resposta.parseAs<GithubRelease>() }\n"
    "        }\n"
    "        val codigo = resposta.code\n"
    "        val liberaEm = resposta.header(\"X-RateLimit-Reset\")?.toLongOrNull()\n"
    "        resposta.close()\n"
    "        if (codigo != 403 && codigo != 429) {\n"
    "            throw HttpException(codigo)\n"
    "        }\n"
    "        buscarSemApi(arguments)?.let { return it }\n"
    "        val minutos = liberaEm?.let {\n"
    "            ((it * 1000 - System.currentTimeMillis()) / 60_000).coerceAtLeast(1)\n"
    "        }\n"
    "        throw IOException(\n"
    "            \"O GitHub limitou as consultas sem conta nesta rede\" +\n"
    "                (minutos?.let { \"; tente de novo em cerca de $it min\" } ?: \"\") +\n"
    "                \", troque de rede ou baixe a versao nova pelo navegador em \" +\n"
    "                \"github.com/${arguments.repository}/releases/latest.\",\n"
    "        )\n"
    "    }\n"
    "\n"
    "    private suspend fun buscarSemApi(\n"
    "        arguments: GetApplicationRelease.Arguments,\n"
    "    ): GithubRelease? {\n"
    "        val repositorio = arguments.repository\n"
    "        val semRedirect = networkService.client.newBuilder()\n"
    "            .followRedirects(false)\n"
    "            .followSslRedirects(false)\n"
    "            .build()\n"
    "        val resposta = semRedirect\n"
    "            .newCall(\n"
    "                GET(\n"
    "                    \"https://github.com/$repositorio/releases/latest\",\n"
    "                    cache = CacheControl.FORCE_NETWORK,\n"
    "                ),\n"
    "            )\n"
    "            .await()\n"
    "        val destino = resposta.header(\"Location\")\n"
    "        val codigo = resposta.code\n"
    "        resposta.close()\n"
    "        val prefixo = \"https://github.com/$repositorio/releases/tag/\"\n"
    "        if (codigo !in 300..399 || destino == null || !destino.startsWith(prefixo)) {\n"
    "            return null\n"
    "        }\n"
    "        val tag = destino.removePrefix(prefixo)\n"
    "            .substringBefore('/')\n"
    "            .substringBefore('?')\n"
    "        if (tag.isBlank()) {\n"
    "            return null\n"
    "        }\n"
    "        val html = baixarTexto(\n"
    "            \"https://github.com/$repositorio/releases/expanded_assets/$tag\",\n"
    "        ) ?: return null\n"
    "        val assets = analisarAssets(html, repositorio, tag)\n"
    "        if (assets.isEmpty()) {\n"
    "            return null\n"
    "        }\n"
    "        val notas = baixarTexto(\n"
    "            \"https://raw.githubusercontent.com/$repositorio/$tag/NOVIDADES.md\",\n"
    "        )?.replace(Regex(\"<!--.*?-->\", RegexOption.DOT_MATCHES_ALL), \"\")\n"
    "            ?.trim()\n"
    "            .orEmpty()\n"
    "        val publicadoEm = Regex(\"\"\"datetime=\"([^\"]+)\"\"\")\n"
    "            .find(html)\n"
    "            ?.groupValues\n"
    "            ?.get(1)\n"
    "            .orEmpty()\n"
    "        return GithubRelease(\n"
    "            version = tag,\n"
    "            info = notas,\n"
    "            releaseLink = \"https://github.com/$repositorio/releases/tag/$tag\",\n"
    "            assets = assets,\n"
    "            publishedAt = publicadoEm,\n"
    "            prerelease = false,\n"
    "        )\n"
    "    }\n"
    "\n"
    "    private suspend fun baixarTexto(url: String): String? {\n"
    "        val resposta = networkService.client\n"
    "            .newCall(GET(url, cache = CacheControl.FORCE_NETWORK))\n"
    "            .await()\n"
    "        if (!resposta.isSuccessful) {\n"
    "            resposta.close()\n"
    "            return null\n"
    "        }\n"
    "        return resposta.body.string()\n"
    "    }\n"
    "\n"
    "    private fun analisarAssets(\n"
    "        html: String,\n"
    "        repositorio: String,\n"
    "        tag: String,\n"
    "    ): List<GitHubAsset> {\n"
    "        val padrao = Regex(\n"
    "            \"\"\"href=\"((?:https://github\\.com)?/[^\\\"]+/releases/download/[^\\\"]+\\.apk)\"\"\",\n"
    "        )\n"
    "        val links = padrao.findAll(html).toList()\n"
    "        return links.mapIndexedNotNull { indice, achado ->\n"
    "            val caminho = achado.groupValues[1].removePrefix(\"https://github.com\")\n"
    "            val download = \"https://github.com$caminho\"\n"
    "            if (!download.startsWith(\n"
    "                    \"https://github.com/$repositorio/releases/download/$tag/\",\n"
    "                )\n"
    "            ) {\n"
    "                return@mapIndexedNotNull null\n"
    "            }\n"
    "            val fim = links.getOrNull(indice + 1)?.range?.first ?: html.length\n"
    "            val trecho = html.substring(achado.range.first, fim)\n"
    "            val sha = Regex(\"sha256:([0-9a-f]{64})\").find(trecho)?.groupValues?.get(1)\n"
    "            GitHubAsset(\n"
    "                name = caminho.substringAfterLast('/'),\n"
    "                downloadLink = download,\n"
    "                size = analisarTamanho(trecho),\n"
    "                digest = sha?.let { \"sha256:$it\" },\n"
    "            )\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private fun analisarTamanho(trecho: String): Long {\n"
    "        val achado = Regex(\"\"\"([0-9]+(?:[.,][0-9]+)?)\\s*(GB|MB|KB|Bytes)\"\"\")\n"
    "            .find(trecho) ?: return 0\n"
    "        val valor = achado.groupValues[1].replace(',', '.').toDoubleOrNull() ?: return 0\n"
    "        val fator = when (achado.groupValues[2]) {\n"
    "            \"GB\" -> 1_000_000_000.0\n"
    "            \"MB\" -> 1_000_000.0\n"
    "            \"KB\" -> 1_000.0\n"
    "            else -> 1.0\n"
    "        }\n"
    "        return (valor * fator).toLong()\n"
    "    }\n"
    "\n"
    "    private fun getAsset(release: GithubRelease, isFoss: Boolean): GitHubAsset? {\n",
)

# 4) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-ATUALIZACAO-SEM-403-338.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Procurar a versao nova sem 403 (338)\n"
        "\n"
        "Print dele de 2027-01-02 00:35: tela Sobre,\n"
        "Stable v0.7.6, aviso \"HTTP error 403\" ao\n"
        "procurar atualizacao. \"To tentando instalar\n"
        "a nova versao\".\n"
        "\n"
        "Causa: a procura usava so a API do GitHub\n"
        "(api.github.com/.../releases/latest), que\n"
        "sem conta aceita 60 consultas por hora por\n"
        "endereco de rede. Na rede movel o endereco\n"
        "e compartilhado com muita gente, o limite\n"
        "estoura e a consulta volta 403. Conferido\n"
        "fora do app: a mesma consulta respondeu\n"
        "403 com X-RateLimit-Limit 60 e Remaining 0,\n"
        "enquanto github.com/.../releases/latest\n"
        "respondeu o redirecionamento normal pra\n"
        "versao nova, e a lista de arquivos da\n"
        "release (expanded_assets) traz nome,\n"
        "tamanho, data e o SHA-256 do APK. O\n"
        "download em si nunca foi o problema: ele\n"
        "baixa do link da release, que nao passa\n"
        "pela API.\n"
        "\n"
        "Correcao: a consulta a API vai com os\n"
        "cabecalhos que o GitHub pede (Accept,\n"
        "versao da API e identificacao do app). Se\n"
        "voltar 403 ou 429, a procura cai pra rota\n"
        "sem API: o redirecionamento de\n"
        "releases/latest diz a versao, a lista de\n"
        "arquivos traz nome, tamanho, data e o\n"
        "SHA-256, e as notas vem do NOVIDADES.md da\n"
        "propria versao. A escolha do APK e a\n"
        "validacao dos links oficiais continuam as\n"
        "mesmas, origem/canal/data/tamanho/SHA-256\n"
        "continuam mostrados antes de baixar, o\n"
        "download continua so depois que ele\n"
        "aceita, e integridade e mesma assinatura\n"
        "continuam conferidas no arquivo baixado.\n"
        "Sem token nem chave no app e sem\n"
        "instalacao silenciosa. Se as duas rotas\n"
        "falharem, o aviso sai em portugues dizendo\n"
        "o limite e em quantos minutos libera.\n"
        "\n"
        "Limite honesto: o limite de 60 por hora da\n"
        "API sem conta continua existindo; a rota\n"
        "sem API e que evita bater nele. O\n"
        "Historico de versoes continua consultando\n"
        "a API e, com o limite estourado, mostra o\n"
        "erro em portugues com Tentar de novo. E a\n"
        "versao ja instalada sem esta correcao\n"
        "continua dando 403 ate instalar uma versao\n"
        "com ela: nesse meio-tempo, esperar o\n"
        "limite liberar, trocar de rede ou baixar o\n"
        "APK pelo navegador em\n"
        "github.com/Jefferson24323/Inkverse/releases/latest\n"
        "e instalar por cima.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 338" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 338\n"
        "- Procurar a versao nova sem dar HTTP\n"
        "  error 403, print dele de 2027-01-02 na\n"
        "  tela Sobre. A procura usava so a API do\n"
        "  GitHub, que sem conta aceita 60\n"
        "  consultas por hora por endereco de\n"
        "  rede; na rede movel o endereco e\n"
        "  compartilhado, o limite estoura e volta\n"
        "  403. Consulta com os cabecalhos que o\n"
        "  GitHub pede e, no 403/429, rota sem\n"
        "  API: redirecionamento de\n"
        "  releases/latest diz a versao, a lista\n"
        "  de arquivos da release traz nome,\n"
        "  tamanho, data e SHA-256, e as notas\n"
        "  vem do NOVIDADES.md da propria versao.\n"
        "  Origem/canal/data/tamanho/SHA-256\n"
        "  mostrados antes de baixar, download so\n"
        "  depois de aceitar, integridade e mesma\n"
        "  assinatura conferidas, sem token no\n"
        "  app. Se as duas rotas falharem, aviso\n"
        "  em portugues com o limite e os minutos\n"
        "  pra liberar.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Procurar a versão nova não dá mais erro 403"
if guarda not in texto:
    item = (
        "- " + guarda + ": quando o GitHub limita as consultas "
        "sem conta na sua rede, o app procura a atualização por "
        "outro caminho e mostra a versão nova do mesmo jeito, "
        "com tamanho e código de conferência antes de baixar.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Checking for the new version no longer fails with error 403" not in texto:
    item = (
        "- Checking for the new version no longer fails with error 403: "
        "when GitHub limits unauthenticated checks on your network, "
        "the app looks for the update another way and shows the new "
        "version the same way, with size and checksum before "
        "downloading.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 338 aplicado.")
