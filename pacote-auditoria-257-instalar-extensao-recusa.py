# Pacote 257 - instalar extensao de manga: motivo real
# da recusa e leitura do APK pelo instalador do Xiaomi.
# Prints dele de 2026-12-31 23:17-23:20: a permissao
# "Instalar apps desconhecidos" do INKVERSE ja esta
# ligada no Xiaomi e mesmo assim a extensao recusa, com
# o aviso do pacote 255 mandando conferir a permissao.
# Ou seja, nao e permissao.
# Conferencia do caminho: no Xiaomi o instalador padrao
# e o legado (ExtensionInstallerPreference filtra o do
# sistema quando ha com.miui.packageinstaller), que abre
# ACTION_INSTALL_PACKAGE pela ExtensionInstallActivity.
# O APK ja baixa pra cache/manga-extensions/ (255) e o
# FileProvider expoe so essa subpasta (245); o MIME e o
# de pacote Android e a intent levava
# FLAG_GRANT_READ_URI_PERMISSION, mas sem ClipData e sem
# concessao explicita ao pacote do instalador - o
# instalador da MIUI pode repassar a abertura pra outro
# componente e perder a leitura da URI.
# Outro caminho real de recusa: ele tem Keiyoushi e
# Project Nox Manga com extensoes de mesmo nome; se a
# ja instalada veio de outra loja (assinatura
# diferente) ou e mais nova que a da loja, o Android
# recusa atualizar por cima e nada distinguia isso.
# Correcao: antes de instalar, conferir pacote,
# assinatura da ja instalada e versao, com mensagem do
# motivo real; ClipData e concessao de leitura explicita
# ao instalador no caminho legado (e ClipData no anime,
# paridade); o aviso de recusa nao manda mais conferir
# permissao que ja esta ligada. Protecoes dos pacotes
# 243-247 intactas: https continua, FileProvider
# continua estreito, nada e cadastrado nem apagado.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 256" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 256 ainda nao aplicado; abortando sem escrever.")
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


def editar_com_guarda(caminho, guarda, antigo, novo):
    # Licao da correcao 253: ancora de CHANGELOG e
    # NOVIDADES nao pode depender de qual item esta no
    # topo. A guarda e o que diz se ja entrou.
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if guarda in texto:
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


INSTALADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/extension/util/"
    "ExtensionInstaller.kt"
)
ATIVIDADE = (
    "app/src/main/java/eu/kanade/tachiyomi/extension/util/"
    "ExtensionInstallActivity.kt"
)
ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeRepositorios.kt"
)

# 1) Imports novos do instalador, na ordem da casa.
editar(
    INSTALADOR,
    "import android.content.Context\n",
    "import android.content.ClipData\nimport android.content.Context\n",
)
editar(
    INSTALADOR,
    "import android.content.pm.PackageInfo\nimport android.os.Build\n",
    "import android.content.pm.PackageInfo\n"
    "import android.content.pm.PackageManager\n"
    "import android.os.Build\n",
)
editar(
    INSTALADOR,
    "import androidx.core.content.ContextCompat\nimport androidx.core.net.toUri\n",
    "import androidx.core.content.ContextCompat\n"
    "import androidx.core.content.pm.PackageInfoCompat\n"
    "import androidx.core.net.toUri\n",
)

# 2) Antes de instalar, motivo real do conflito: pacote
# diferente do escolhido, assinatura de outra loja na
# ja instalada ou versao da loja mais antiga. O
# instalador privado fica fora: ele nao passa pelo
# Android e ja confere a copia privada dele.
editar(
    INSTALADOR,
    "                ensureActive()\n                step.value = InstallStep.Installing\n",
    """                if (
                    !isUpdateForPrivatelyInstalled &&
                    extensionInstaller.get() != BasePreferences.ExtensionInstaller.PRIVATE
                ) {
                    conferirConflitoInstalado(extension, packageInfo)?.let { motivo ->
                        tmpFile.delete()
                        throw Exception(motivo)
                    }
                }

                ensureActive()
                step.value = InstallStep.Installing
""",
)

# 3) A conferencia em si, antes do installApk.
editar(
    INSTALADOR,
    "    /**\n     * Starts an intent to install the extension at the given uri.\n",
    """    // INKVERSE pacote 257: o Android recusa atualizar por
    // cima quando a ja instalada tem assinatura de outra
    // loja ou e mais nova que a da loja, e a recusa vinha
    // sem motivo (o aviso mandava conferir a permissao de
    // instalar apps desconhecidos, que ja estava ligada).
    // Conferir antes e dizer o motivo real.
    private fun conferirConflitoInstalado(
        extension: Extension.Available,
        packageInfo: PackageInfo,
    ): String? {
        if (packageInfo.packageName != extension.pkgName) {
            return context.stringResource(MR.strings.ink_extensao_pacote_diferente)
        }
        @Suppress("DEPRECATION")
        val flags = PackageManager.GET_SIGNATURES or
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                PackageManager.GET_SIGNING_CERTIFICATES
            } else {
                0
            }
        val instalado = runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                context.packageManager.getPackageInfo(
                    packageInfo.packageName,
                    PackageManager.PackageInfoFlags.of(flags.toLong()),
                )
            } else {
                @Suppress("DEPRECATION")
                context.packageManager.getPackageInfo(packageInfo.packageName, flags)
            }
        }.getOrNull() ?: return null
        val assinaturasNovas = ExtensionLoader.getSignatures(packageInfo).orEmpty()
        val assinaturasAtuais = ExtensionLoader.getSignatures(instalado).orEmpty()
        if (assinaturasAtuais.isNotEmpty() && !assinaturasNovas.containsAll(assinaturasAtuais)) {
            return context.stringResource(
                MR.strings.ink_extensao_outra_loja,
                extension.store.name,
            )
        }
        if (
            PackageInfoCompat.getLongVersionCode(packageInfo) <
            PackageInfoCompat.getLongVersionCode(instalado)
        ) {
            return context.stringResource(MR.strings.ink_extensao_versao_antiga)
        }
        return null
    }

    /**
     * Starts an intent to install the extension at the given uri.
""",
)

# 4) Caminho legado com ClipData: a concessao de leitura
# acompanha a URI quando o instalador repassa a abertura.
editar(
    INSTALADOR,
    """            BasePreferences.ExtensionInstaller.LEGACY -> {
                val intent = Intent(context, ExtensionInstallActivity::class.java)
                    .setDataAndType(tempFile.getUriCompat(context), APK_MIME)
                    .putExtra(EXTRA_DOWNLOAD_ID, downloadId)
                    .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION)

                context.startActivity(intent)
            }
""",
    """            BasePreferences.ExtensionInstaller.LEGACY -> {
                val uri = tempFile.getUriCompat(context)
                val intent = Intent(context, ExtensionInstallActivity::class.java)
                    .setDataAndType(uri, APK_MIME)
                    .putExtra(EXTRA_DOWNLOAD_ID, downloadId)
                    .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION)
                intent.clipData = ClipData.newUri(context.contentResolver, "extension", uri)

                context.startActivity(intent)
            }
""",
)

# 5) Na atividade, ClipData e concessao explicita de
# leitura a cada pacote que pode abrir o instalador.
editar(
    ATIVIDADE,
    "import android.app.Activity\nimport android.content.Intent\nimport android.os.Bundle\n",
    "import android.app.Activity\n"
    "import android.content.ClipData\n"
    "import android.content.Intent\n"
    "import android.content.pm.PackageManager\n"
    "import android.os.Build\n"
    "import android.os.Bundle\n",
)
editar(
    ATIVIDADE,
    """        if (hasMiuiPackageInstaller) {
""",
    """        // INKVERSE pacote 257: no Xiaomi o instalador e o
        // legado e a permissao ja estava ligada; a recusa
        // podia ser a leitura da URI se perdendo no repasse
        // do instalador da MIUI. ClipData na intent e
        // concessao explicita a quem pode abrir o
        // instalador, sem abrir o FileProvider.
        intent.data?.let { uri ->
            installIntent.clipData = ClipData.newUri(contentResolver, "extension", uri)
            val resolvedores = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                packageManager.queryIntentActivities(
                    installIntent,
                    PackageManager.ResolveInfoFlags.of(PackageManager.MATCH_DEFAULT_ONLY.toLong()),
                )
            } else {
                @Suppress("DEPRECATION")
                packageManager.queryIntentActivities(
                    installIntent,
                    PackageManager.MATCH_DEFAULT_ONLY,
                )
            }
            resolvedores.forEach { info ->
                grantUriPermission(
                    info.activityInfo.packageName,
                    uri,
                    Intent.FLAG_GRANT_READ_URI_PERMISSION,
                )
            }
        }

        if (hasMiuiPackageInstaller) {
""",
)

# 6) Paridade no anime: ClipData tambem na abertura do
# instalador da extensao de anime.
editar(
    ANIME,
    """    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
""",
    """    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        clipData = ClipData.newUri(context.contentResolver, "extension", uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
""",
)

# 7) Textos novos e aviso de recusa sem culpar a
# permissao, nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": (
        '    <string name="ink_extensao_erro_desconhecido">unknown error</string>\n',
        '    <string name="ink_extensao_erro_desconhecido">unknown error</string>\n'
        '    <string name="ink_extensao_outra_loja">This extension is already installed with '
        "another store's signature. Uninstall the current one first or install it from the "
        "same store as before (this one is %1$s).</string>\n"
        '    <string name="ink_extensao_versao_antiga">The store version is older than the '
        "installed one, and Android does not allow downgrading.</string>\n"
        '    <string name="ink_extensao_pacote_diferente">The downloaded file is not the '
        "chosen extension, so it was not installed.</string>\n",
        '    <string name="ink_extensao_instalador_recusou">The Android installer refused '
        "the extension. Check the install unknown apps permission and try again.</string>\n",
        '    <string name="ink_extensao_instalador_recusou">The Android installer refused '
        "the extension. If it is already installed from another store, uninstall it first "
        "or update it from the same store.</string>\n",
    ),
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": (
        '    <string name="ink_extensao_erro_desconhecido">erro desconhecido</string>\n',
        '    <string name="ink_extensao_erro_desconhecido">erro desconhecido</string>\n'
        '    <string name="ink_extensao_outra_loja">Esta extensão já está instalada com a '
        "assinatura de outra loja. Desinstale a atual antes ou instale pela mesma loja de "
        "antes (esta é a %1$s).</string>\n"
        '    <string name="ink_extensao_versao_antiga">A versão da loja é mais antiga que '
        "a já instalada, e o Android não deixa voltar versão.</string>\n"
        '    <string name="ink_extensao_pacote_diferente">O arquivo baixado não é a '
        "extensão escolhida, então não foi instalado.</string>\n",
        '    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou '
        "a extensão. Confira a permissão de instalar apps desconhecidos e tente de "
        "novo.</string>\n",
        '    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou '
        "a extensão. Se ela já estiver instalada de outra loja, desinstale antes ou "
        "atualize pela mesma loja.</string>\n",
    ),
    "i18n/src/commonMain/moko-resources/pt/strings.xml": (
        '    <string name="ink_extensao_erro_desconhecido">erro desconhecido</string>\n',
        '    <string name="ink_extensao_erro_desconhecido">erro desconhecido</string>\n'
        '    <string name="ink_extensao_outra_loja">Esta extensão já está instalada com a '
        "assinatura de outra loja. Desinstale a atual antes ou instale pela mesma loja de "
        "antes (esta é a %1$s).</string>\n"
        '    <string name="ink_extensao_versao_antiga">A versão da loja é mais antiga que '
        "a já instalada, e o Android não deixa voltar versão.</string>\n"
        '    <string name="ink_extensao_pacote_diferente">O arquivo baixado não é a '
        "extensão escolhida, então não foi instalado.</string>\n",
        '    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou '
        "a extensão. Confira a permissão de instalar apps desconhecidos e tente de "
        "novo.</string>\n",
        '    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou '
        "a extensão. Se ela já estiver instalada de outra loja, desinstale antes ou "
        "atualize pela mesma loja.</string>\n",
    ),
}
for caminho, (ancora, insercao, recusou_antigo, recusou_novo) in TEXTOS.items():
    editar(caminho, ancora, insercao)
    editar(caminho, recusou_antigo, recusou_novo)

# 8) Documento da correcao.
novo_arquivo(
    "docs/architecture/INKVERSE-INSTALAR-EXTENSAO-RECUSA-257.md",
    """# Instalar extensao: motivo real da recusa (pacote 257)

Prints do proprietario de 2026-12-31 23:17-23:20: a
permissao "Instalar apps desconhecidos" do INKVERSE ja
esta ligada no Xiaomi dele e mesmo assim instalar
extensao de manga recusa, com o aviso do pacote 255
mandando conferir a permissao. Nao e permissao.

## Conferencia do caminho

- No Xiaomi, `ExtensionInstallerPreference` filtra o
  instalador do sistema quando ha
  `com.miui.packageinstaller` e o padrao e o legado:
  `ACTION_INSTALL_PACKAGE` pela
  `ExtensionInstallActivity`, com o workaround de
  resultado da MIUI ja existente.
- O APK baixa pra `cache/manga-extensions/` (pacote
  255) e o FileProvider expoe so essa subpasta (pacote
  245); o MIME e `application/vnd.android.package-archive`
  e a intent levava `FLAG_GRANT_READ_URI_PERMISSION`,
  mas sem `ClipData` e sem concessao explicita ao
  pacote do instalador. O instalador da MIUI pode
  repassar a abertura pra outro componente e perder a
  leitura da URI.
- Ele tem Keiyoushi e Project Nox Manga com extensoes
  de mesmo nome. Se a ja instalada veio de outra loja
  (assinatura diferente) ou e mais nova que a da loja,
  o Android recusa atualizar por cima - e nada
  distinguia isso da permissao.

## Correcao

- Antes de instalar (fora do instalador privado),
  conferir se o arquivo e o pacote escolhido, se a ja
  instalada tem assinatura que a nova nao cobre
  (outra loja) e se a versao da loja e mais antiga;
  cada caso mostra o motivo real na tela, com a loja
  nomeada no conflito de assinatura.
- Caminho legado com `ClipData` na intent e concessao
  explicita de leitura a cada pacote que pode abrir o
  instalador; `ClipData` tambem no anime (paridade).
- O aviso de recusa do instalador nao manda mais
  conferir a permissao: aponta a outra loja.
- Protecoes dos pacotes 243-247 intactas: APK so por
  https, FileProvider estreito, nenhuma loja
  cadastrada sozinha, nada apagado.
""",
)

# 9) Changelog e novidades com guarda, sem depender do
# topo (licao da correcao 253).
editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 257",
    "## INKVERSE pacote 256\n",
    """## INKVERSE pacote 257

Instalar extensao de manga: motivo real da recusa
(prints dele de 2026-12-31 23:17-23:20, permissao de
instalar apps desconhecidos ja ligada no Xiaomi e a
extensao recusando mesmo assim). No Xiaomi o instalador
e o legado (ACTION_INSTALL_PACKAGE); a intent nao
levava ClipData nem concessao explicita de leitura ao
instalador da MIUI, e conflito de assinatura de outra
loja (Keiyoushi x Project Nox Manga) ou versao mais
antiga recusava sem motivo. Agora a conferencia antes
de instalar diz o motivo real, o caminho legado leva
ClipData e concessao explicita (anime tambem, paridade)
e o aviso de recusa nao culpa mais a permissao.
Protecoes dos pacotes 243-247 intactas.

## INKVERSE pacote 256
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "instalada de outra loja ou a versão da loja",
    "## Português\n",
    """## Português

- Instalar extensão ficou mais claro: se ela já estiver
  instalada de outra loja ou a versão da loja for mais
  antiga, o app diz o motivo em vez de só recusar.
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "installed from another store or the store version",
    "## English\n",
    """## English

- Installing an extension got clearer: if it is already
  installed from another store or the store version is
  older, the app says why instead of just refusing.
""",
)

print("Pacote 257 aplicado.")
