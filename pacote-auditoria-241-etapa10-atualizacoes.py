# Pacote 241 - Etapa 10: atualizacoes proprias via GitHub Releases.
# Comparacao 0.6.x x 6.1.x, detalhes antes de baixar, SHA-256 e
# assinatura conferidos, sem download automatico, historico de versoes.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 240" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 240 ainda nao aplicado; abortando sem escrever.")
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


# 1) Modelo da release com metadados de integridade.
editar(
    "domain/src/main/java/tachiyomi/domain/release/model/Release.kt",
    """data class Release(
    val version: String,
    val info: String,
    val releaseLink: String,
    val downloadLink: String,
)""",
    """data class Release(
    val version: String,
    val info: String,
    val releaseLink: String,
    val downloadLink: String,
    // INKVERSE (Etapa 10): metadados do GitHub Releases para a tela
    // mostrar origem, data, canal, tamanho e checksum antes de baixar.
    val publishedAt: String = "",
    val channel: String = "stable",
    val downloadSize: Long = 0,
    val sha256: String = "",
)""",
)

# 2) Comparacao na sequencia do Jefferson: 6.1.4 vale 0.6.4, 5.4 vale
# 0.5.4; 0.6.5 instalada nao recebe a 6.1.4 antiga como "nova".
editar(
    "domain/src/main/java/tachiyomi/domain/release/interactor/GetApplicationRelease.kt",
    """            val oldVersion = versionName.replace("[^\\\\d.]".toRegex(), "")

            val newSemVer = newVersion.split(".").map { it.toInt() }
            val oldSemVer = oldVersion.split(".").map { it.toInt() }

            oldSemVer.forEachIndexed { index, i ->
                if (newSemVer[index] > i) {
                    return true
                }
            }

            false""",
    """            val oldVersion = versionName.replace("[^\\\\d.]".toRegex(), "")
            val nova = normalizarVersao(newVersion)
            val atual = normalizarVersao(oldVersion)
            if (nova.isEmpty() || atual.isEmpty()) return false
            val tamanho = maxOf(nova.size, atual.size)
            for (index in 0 until tamanho) {
                val n = nova.getOrElse(index) { 0 }
                val a = atual.getOrElse(index) { 0 }
                if (n != a) return n > a
            }
            false""",
)
editar(
    "domain/src/main/java/tachiyomi/domain/release/interactor/GetApplicationRelease.kt",
    """    data class Arguments(""",
    """    // INKVERSE: numeracao antiga (6.1.4, 5.4) e mapeada para a
    // sequencia atual (0.6.4, 0.5.4) antes de comparar.
    private fun normalizarVersao(versao: String): List<Int> {
        val partes = versao.split(".").mapNotNull { it.toIntOrNull() }
        if (partes.isEmpty()) return emptyList()
        return if (partes[0] == 0) {
            partes
        } else if (partes.size >= 3) {
            listOf(0, partes[0], partes[2])
        } else {
            listOf(0) + partes
        }
    }

    data class Arguments(""",
)

# 3) Metadados do GitHub: data, canal, tamanho e digest SHA-256.
editar(
    "data/src/main/java/tachiyomi/data/release/GithubRelease.kt",
    """    @SerialName("assets")
    val assets: List<GitHubAsset>,
)""",
    """    @SerialName("assets")
    val assets: List<GitHubAsset>,
    @SerialName("published_at")
    val publishedAt: String = "",
    @SerialName("prerelease")
    val prerelease: Boolean = false,
)""",
)
editar(
    "data/src/main/java/tachiyomi/data/release/GithubRelease.kt",
    """data class GitHubAsset(
    val name: String,
    @SerialName("browser_download_url")
    val downloadLink: String,
)""",
    """data class GitHubAsset(
    val name: String,
    @SerialName("browser_download_url")
    val downloadLink: String,
    val size: Long = 0,
    val digest: String? = null,
)""",
)
editar(
    "data/src/main/java/tachiyomi/data/release/ReleaseServiceImpl.kt",
    """        val downloadLink = getDownloadLink(release = release, isFoss = arguments.isFoss) ?: return null
""",
    """        val asset = getAsset(release = release, isFoss = arguments.isFoss) ?: return null
        // INKVERSE (Etapa 10): so aceita links oficiais do repositorio.
        val base = "https://github.com/${arguments.repository}/releases/"
        if (!release.releaseLink.startsWith(base) ||
            !asset.downloadLink.startsWith(base + "download/")
        ) {
            return null
        }
""",
)
editar(
    "data/src/main/java/tachiyomi/data/release/ReleaseServiceImpl.kt",
    """            releaseLink = release.releaseLink,
            downloadLink = downloadLink,
        )""",
    """            releaseLink = release.releaseLink,
            downloadLink = asset.downloadLink,
            publishedAt = release.publishedAt,
            channel = if (release.prerelease) "beta" else "stable",
            downloadSize = asset.size,
            sha256 = asset.digest?.removePrefix("sha256:")?.lowercase().orEmpty(),
        )""",
)
editar(
    "data/src/main/java/tachiyomi/data/release/ReleaseServiceImpl.kt",
    """    private fun getDownloadLink(release: GithubRelease, isFoss: Boolean): String? {
        val map = release.assets.associate { asset ->
            BUILD_TYPES.find { "-$it" in asset.name } to asset.downloadLink
        }""",
    """    private fun getAsset(release: GithubRelease, isFoss: Boolean): GitHubAsset? {
        val map = release.assets.associate { asset ->
            BUILD_TYPES.find { "-$it" in asset.name } to asset
        }""",
)

# 4) Rota e chamadas carregando os metadados.
editar(
    "core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt",
    """data class NewUpdateRoute(
    val versionName: String,
    val changelogInfo: String,
    val releaseLink: String,
    val downloadLink: String,
) : NavKey""",
    """data class NewUpdateRoute(
    val versionName: String,
    val changelogInfo: String,
    val releaseLink: String,
    val downloadLink: String,
    val publishedAt: String = "",
    val channel: String = "stable",
    val downloadSize: Long = 0,
    val sha256: String = "",
) : NavKey""",
)
for caminho in [
    "app/src/main/java/eu/kanade/tachiyomi/ui/more/MoreTab.kt",
    "app/src/main/java/eu/kanade/tachiyomi/ui/main/MainActivity.kt",
    "app/src/main/java/eu/kanade/presentation/more/settings/screen/about/AboutScreen.kt",
]:
    texto = (raiz / caminho).read_text(encoding="utf-8")
    antigo = "downloadLink = result.release.downloadLink,\n"
    if "publishedAt = result.release.publishedAt," in texto:
        continue
    if texto.count(antigo) != 1:
        print(f"Ancora de rota nao unica em {caminho}")
        sys.exit(1)
    indent = texto[texto.index(antigo) - 40: texto.index(antigo)].rsplit("\n", 1)[-1]
    novo = antigo + "".join(
        f"{indent}{campo} = result.release.{campo},\n"
        for campo in ["publishedAt", "channel", "downloadSize", "sha256"]
    )
    (raiz / caminho).write_text(texto.replace(antigo, novo), encoding="utf-8")

editar(
    "app/src/main/java/mihon/core/navigation/AppNavGraph.kt",
    """            downloadLink = route.downloadLink,
        )""",
    """            downloadLink = route.downloadLink,
            publishedAt = route.publishedAt,
            channel = route.channel,
            downloadSize = route.downloadSize,
            sha256 = route.sha256,
        )""",
)

# 5) Tela de atualizacao: detalhes antes de baixar, sem download
# automatico ao abrir (so no toque de aceitar).
editar(
    "app/src/main/java/eu/kanade/tachiyomi/ui/more/NewUpdateScreen.kt",
    """fun NewUpdateScreen(
    versionName: String,
    changelogInfo: String,
    releaseLink: String,
    downloadLink: String,
) {""",
    """fun NewUpdateScreen(
    versionName: String,
    changelogInfo: String,
    releaseLink: String,
    downloadLink: String,
    publishedAt: String = "",
    channel: String = "stable",
    downloadSize: Long = 0,
    sha256: String = "",
) {""",
)
editar(
    "app/src/main/java/eu/kanade/tachiyomi/ui/more/NewUpdateScreen.kt",
    """            create(changelogInfo = changelogInfo, downloadLink = downloadLink)""",
    """            create(changelogInfo = changelogInfo, downloadLink = downloadLink, sha256 = sha256)""",
)
editar(
    "app/src/main/java/eu/kanade/tachiyomi/ui/more/NewUpdateScreen.kt",
    """        changelogInfo = state.changelogInfo,""",
    """        changelogInfo = state.changelogInfo,
        publishedAt = publishedAt,
        channel = channel,
        downloadSize = downloadSize,
        sha256 = sha256,""",
)

modelo = "app/src/main/java/eu/kanade/tachiyomi/ui/more/NewUpdateScreenModel.kt"
editar(modelo, "import android.content.Intent\n",
       "import android.content.Intent\nimport android.content.pm.PackageManager\nimport android.os.Build\n")
editar(modelo, "import java.io.File\n",
       "import java.io.File\nimport java.security.MessageDigest\n")
editar(
    modelo,
    """    @Assisted changelogInfo: String,
    @Assisted private val downloadLink: String,""",
    """    @Assisted changelogInfo: String,
    @Assisted private val downloadLink: String,
    @Assisted private val sha256: String,""",
)
editar(
    modelo,
    """        fun create(changelogInfo: String, downloadLink: String): NewUpdateScreenModel""",
    """        fun create(
            changelogInfo: String,
            downloadLink: String,
            sha256: String,
        ): NewUpdateScreenModel""",
)
editar(
    modelo,
    """    init {
        startDownload()
    }

""",
    """    // INKVERSE (Etapa 10): nada baixa ao abrir a tela; o download
    // so comeca no toque de aceitar, depois de ver os detalhes.

""",
)
editar(
    modelo,
    """                withContext(Dispatchers.IO) { downloadApk() }""",
    """                withContext(Dispatchers.IO) {
                    downloadApk()
                    verificarApkBaixado()
                }""",
)
editar(
    modelo,
    """    fun skipUpdate(versionName: String) {""",
    """    // INKVERSE (Etapa 10): integridade antes de oferecer instalar.
    // SHA-256 do GitHub quando disponivel, mesmo pacote e mesma
    // assinatura do app instalado; qualquer divergencia descarta.
    private fun verificarApkBaixado() {
        if (sha256.isNotBlank()) {
            val digest = MessageDigest.getInstance("SHA-256")
            apkFile.inputStream().use { entrada ->
                val buffer = ByteArray(64 * 1024)
                while (true) {
                    val lidos = entrada.read(buffer)
                    if (lidos <= 0) break
                    digest.update(buffer, 0, lidos)
                }
            }
            val calculado = digest.digest().joinToString("") { "%02x".format(it) }
            require(calculado == sha256.lowercase()) { "SHA-256 divergente" }
        }
        val pm = context.packageManager
        val novo = pm.getPackageArchiveInfo(
            apkFile.absolutePath,
            PackageManager.GET_SIGNING_CERTIFICATES,
        ) ?: error("APK ilegivel")
        require(novo.packageName == context.packageName) { "Pacote divergente" }
        // Assinatura via signingInfo existe do Android 9 em diante;
        // antes disso valem pacote, SHA-256 e a tela do instalador.
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P) return
        fun assinaturas(info: android.content.pm.PackageInfo): Set<String> {
            return info.signingInfo?.apkContentsSigners.orEmpty().map { certificado ->
                MessageDigest.getInstance("SHA-256")
                    .digest(certificado.toByteArray())
                    .joinToString("") { "%02x".format(it) }
            }.toSet()
        }
        val atual = pm.getPackageInfo(
            context.packageName,
            PackageManager.GET_SIGNING_CERTIFICATES,
        )
        val assinaturasNovas = assinaturas(novo)
        require(assinaturasNovas.isNotEmpty() && assinaturasNovas == assinaturas(atual)) {
            "Assinatura divergente"
        }
    }

    fun skipUpdate(versionName: String) {""",
)

# 6) Apresentacao: origem, canal, data, tamanho e checksum.
tela = "app/src/main/java/eu/kanade/presentation/more/NewUpdateScreen.kt"
editar(
    tela,
    """    versionName: String,
    changelogInfo: String,
    stage: NewUpdateScreenModel.Stage,""",
    """    versionName: String,
    changelogInfo: String,
    publishedAt: String = "",
    channel: String = "stable",
    downloadSize: Long = 0,
    sha256: String = "",
    stage: NewUpdateScreenModel.Stage,""",
)
editar(
    tela,
    """        ) {
            MarkdownRender(""",
    """        ) {
            Text(text = stringResource(MR.strings.ink_atualizacao_origem, channel))
            if (publishedAt.length >= 10) {
                Text(
                    text = stringResource(
                        MR.strings.ink_atualizacao_data,
                        publishedAt.substring(0, 10),
                    ),
                )
            }
            if (downloadSize > 0) {
                Text(
                    text = stringResource(
                        MR.strings.ink_atualizacao_tamanho,
                        "%.1f".format(downloadSize / 1_000_000.0),
                    ),
                )
            }
            if (sha256.isNotBlank()) {
                Text(text = stringResource(MR.strings.ink_atualizacao_sha256, sha256.take(16)))
            }
            Spacer(modifier = Modifier.padding(top = MaterialTheme.padding.small))
            MarkdownRender(""",
)

# 7) Historico de versoes na tela Sobre.
editar(
    "app/src/main/java/eu/kanade/presentation/more/settings/screen/about/AboutScreen.kt",
    """            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.licenses),""",
    """            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.ink_historico_versoes),
                    subtitle = stringResource(MR.strings.ink_historico_versoes_sub),
                    onPreferenceClick = {
                        uriHandler.openUri(
                            "https://github.com/Jefferson24323/Inkverse/releases",
                        )
                    },
                )
            }

            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.licenses),""",
)

# 8) Textos nos tres idiomas.
textos = {
    "base": [
        ("ink_atualizacao_origem", "Source: GitHub Releases · channel %1$s"),
        ("ink_atualizacao_data", "Published: %1$s"),
        ("ink_atualizacao_tamanho", "Download size: %1$s MB"),
        ("ink_atualizacao_sha256", "SHA-256 verified before installing: %1$s…"),
        ("ink_historico_versoes", "Version history"),
        ("ink_historico_versoes_sub", "All INKVERSE releases on GitHub"),
    ],
    "pt": [
        ("ink_atualizacao_origem", "Origem: GitHub Releases · canal %1$s"),
        ("ink_atualizacao_data", "Publicada em: %1$s"),
        ("ink_atualizacao_tamanho", "Tamanho do download: %1$s MB"),
        ("ink_atualizacao_sha256", "SHA-256 conferido antes de instalar: %1$s…"),
        ("ink_historico_versoes", "Histórico de versões"),
        ("ink_historico_versoes_sub", "Todas as versões do INKVERSE no GitHub"),
    ],
    "pt-rBR": [
        ("ink_atualizacao_origem", "Origem: GitHub Releases · canal %1$s"),
        ("ink_atualizacao_data", "Publicada em: %1$s"),
        ("ink_atualizacao_tamanho", "Tamanho do download: %1$s MB"),
        ("ink_atualizacao_sha256", "SHA-256 conferido antes de instalar: %1$s…"),
        ("ink_historico_versoes", "Histórico de versões"),
        ("ink_historico_versoes_sub", "Todas as versões do INKVERSE no GitHub"),
    ],
}
for idioma, itens in textos.items():
    caminho = f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml"
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    faltam = [i for i in itens if f'name="{i[0]}"' not in texto]
    if faltam:
        bloco = "".join(
            f'    <string name="{nome}">{valor}</string>\n' for nome, valor in faltam
        )
        if texto.count("</resources>") != 1:
            print(f"strings.xml inesperado: {caminho}")
            sys.exit(1)
        p.write_text(texto.replace("</resources>", bloco + "</resources>"), encoding="utf-8")

# 9) Documento da etapa, changelog e novidades.
novo_arquivo(
    "docs/architecture/ETAPA-10-ATUALIZACOES-241.md",
    """# Etapa 10 — Atualizações próprias (pacote 241)

Distribuição independente, sem Google Play Store. Canal: GitHub
Releases do repositório do proprietário. Nenhuma chave privada ou
token no aplicativo; assinatura e applicationId preservados.

Já existia: consulta periódica e manual à release mais recente,
tela de atualização com notas, download do APK, ignorar versão e
instalação pelo fluxo do Android, com confirmação do usuário.

Entrou no 241: comparação de versão na sequência atual (0.6.x),
mapeando a numeração antiga (6.1.4 vale 0.6.4) para nunca oferecer
versão antiga como nova; detalhes antes de baixar (origem, canal,
data, tamanho e SHA-256); download somente após o toque de aceitar
(antes começava ao abrir a tela); verificação de integridade após o
download (SHA-256 do GitHub quando disponível, mesmo pacote e mesma
assinatura do app instalado) antes de oferecer instalar; links
aceitos somente do repositório oficial; histórico de versões na
tela Sobre. Instalação continua pelo Android, sem silêncio e sem
contornar proteções; dados locais preservados pela instalação por
cima com a mesma assinatura.

Fila da Etapa 10: histórico de versões dentro do app (lista das
releases com notas, sem sair para o navegador); última verificação
e intervalo configurável na área de atualizações; checksum publicado
ao lado do APK no pipeline de release (edição manual do workflow
pelo proprietário); validação no aparelho do fluxo completo.
""",
)
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 240\n",
    """## INKVERSE pacote 241

Etapa 10, primeira fatia: atualizacoes proprias via GitHub
Releases, sem Play Store. Comparacao na sequencia 0.6.x mapeando
a numeracao antiga (6.1.4 vale 0.6.4); detalhes antes de baixar
(origem, canal, data, tamanho, SHA-256); download so apos aceitar;
integridade conferida (SHA-256, pacote e assinatura) antes de
instalar pelo Android; links so do repositorio oficial; historico
de versoes na tela Sobre. Sem token/chave no app, assinatura e
applicationId intactos. Fila no documento da etapa.

## INKVERSE pacote 240
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- A tela de atualização ficou mais segura e clara: mostra origem, data, tamanho e a conferência de integridade, só baixa quando você aceita e confere o arquivo antes de instalar. Em Configurações → Sobre entrou o Histórico de versões.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- The update screen is safer and clearer: it shows source, date, size and the integrity check, downloads only when you accept, and verifies the file before installing. Settings → About now has the Version history.
""",
)

print("Pacote 241 aplicado: Etapa 10 atualizacoes proprias.")
