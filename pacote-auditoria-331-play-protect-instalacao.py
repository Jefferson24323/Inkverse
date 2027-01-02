# Pacote 331 - Play Protect bloqueando a
# instalacao da nova versao.
# Print dele em 2027-01-01 23:14: Google
# Play Protect, "App nocivo bloqueado -
# Este app pode instalar outros apps
# potencialmente nocivos sem a sua
# permissao", na instalacao da v0.7.6.
#
# Causa conferida no codigo: o manifesto
# declarava UPDATE_PACKAGES_WITHOUT_USER_
# ACTION e o instalador de extensoes
# (PackageInstallerInstaller) pedia
# USER_ACTION_NOT_REQUIRED, ou seja,
# atualizar extensao sem tela de
# confirmacao. E exatamente o que o texto
# do bloqueio diz. App fora da Play Store
# com essa permissao e tratado como
# nocivo pelo Play Protect.
#
# Correcao, sem instalacao silenciosa em
# lugar nenhum:
# 1) A permissao sai do manifesto.
# 2) Extensao pelo PackageInstaller passa
#    a pedir USER_ACTION_REQUIRED: a tela
#    de confirmacao do Android aparece
#    sempre, igual ao caminho legado.
# 3) Atualizacao propria: sem a permissao
#    de instalar apps desconhecidos, avisa
#    em portugues e abre a tela da
#    permissao na hora (antes abria o
#    instalador e nada acontecia); com
#    ClipData na abertura, igual a
#    extensao (pacote 257).
# 4) A tela da nova versao explica antes:
#    fora da Play Store o Android pode
#    avisar, a instalacao sempre pede
#    confirmacao e, se o Play Protect
#    avisar, e Mais detalhes > Instalar
#    mesmo assim, sem desligar a protecao.
#
# Limite honesto: REQUEST_INSTALL_PACKAGES
# continua, porque sem ela nao instala
# extensao nem atualizacao; o Play
# Protect pode continuar avisando por o
# app estar fora da Play Store, mas o
# bloqueio pelo "sem a sua permissao"
# sai junto da permissao. A v0.7.6 ja
# publicada continua declarando a
# permissao: quem libera e a versao nova
# montada depois deste pacote.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 330" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 330 ainda nao aplicado; abortando sem escrever.")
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


MANIFESTO = "app/src/main/AndroidManifest.xml"
INSTALADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/extension/"
    "installer/PackageInstallerInstaller.kt"
)
MODELO = "app/src/main/java/eu/kanade/tachiyomi/ui/more/NewUpdateScreenModel.kt"
TELA = "app/src/main/java/eu/kanade/presentation/more/NewUpdateScreen.kt"

# 1) A permissao de atualizar sem acao do
#    usuario sai do manifesto. E ela que o
#    Play Protect aponta no bloqueio.
p = raiz / MANIFESTO
texto = p.read_text(encoding="utf-8")
linha = (
    '    <uses-permission android:name="android.permission.'
    'UPDATE_PACKAGES_WITHOUT_USER_ACTION" />\n'
)
if linha in texto:
    if texto.count(linha) != 1:
        print("Linha da permissao nao unica no manifesto.")
        sys.exit(1)
    p.write_text(texto.replace(linha, ""), encoding="utf-8")

# 2) Extensao sempre com tela de
#    confirmacao do Android.
editar(
    INSTALADOR,
    "                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {\n"
    "                    installParams.setRequireUserAction("
    "PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED)\n"
    "                }\n",
    "                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {\n"
    "                    // INKVERSE pacote 331: confirmacao sempre.\n"
    "                    // Sem acao do usuario era o que o Play\n"
    "                    // Protect bloqueava como app nocivo.\n"
    "                    installParams.setRequireUserAction("
    "PackageInstaller.SessionParams.USER_ACTION_REQUIRED)\n"
    "                }\n",
)

# 3) Atualizacao propria: imports novos.
editar(
    MODELO,
    "import android.content.Context\nimport android.content.Intent\n",
    "import android.content.ClipData\n"
    "import android.content.Context\n"
    "import android.content.Intent\n",
)
editar(
    MODELO,
    "import android.os.Build\n",
    "import android.os.Build\nimport android.provider.Settings\n",
)
editar(
    MODELO,
    "import androidx.compose.runtime.Immutable\n",
    "import androidx.compose.runtime.Immutable\nimport androidx.core.net.toUri\n",
)
editar(
    MODELO,
    "import eu.kanade.tachiyomi.util.system.startActivityOrToast\n",
    "import eu.kanade.tachiyomi.util.system.startActivityOrToast\n"
    "import eu.kanade.tachiyomi.util.system.toast\n",
)
editar(
    MODELO,
    "import tachiyomi.core.common.util.system.logcat\n",
    "import tachiyomi.core.common.i18n.stringResource\n"
    "import tachiyomi.core.common.util.system.logcat\n"
    "import tachiyomi.i18n.MR\n",
)

# 4) Instalar a atualizacao pedindo a
#    permissao so na hora, com aviso em
#    portugues, e ClipData na abertura.
editar(
    MODELO,
    """    fun installUpdate() {
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(apkFile.getUriCompat(context), ExtensionInstaller.APK_MIME)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION
        }
        context.startActivityOrToast(intent)
    }
""",
    """    fun installUpdate() {
        // INKVERSE pacote 331: sem a permissao de instalar
        // apps desconhecidos o instalador nem abre. Avisar
        // em portugues e abrir a tela da permissao na hora,
        // igual a extensao (pacote 255). A instalacao em si
        // continua sempre com a confirmacao do Android.
        if (
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.O &&
            !context.packageManager.canRequestPackageInstalls()
        ) {
            context.toast(
                context.stringResource(MR.strings.ink_atualizacao_permitir_instalar),
            )
            val permissao = Intent(
                Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                "package:${context.packageName}".toUri(),
            ).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivityOrToast(permissao)
            return
        }
        val uri = apkFile.getUriCompat(context)
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(uri, ExtensionInstaller.APK_MIME)
            clipData = ClipData.newUri(context.contentResolver, "update", uri)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION
        }
        context.startActivityOrToast(intent)
    }
""",
)

# 5) Explicacao na tela da nova versao,
#    antes de baixar e instalar.
editar(
    TELA,
    "            Spacer(modifier = Modifier.padding(top = MaterialTheme.padding.small))\n"
    "            MarkdownRender(\n",
    "            Spacer(modifier = Modifier.padding(top = MaterialTheme.padding.small))\n"
    "            Text(text = stringResource(MR.strings.ink_atualizacao_play_protect))\n"
    "            Spacer(modifier = Modifier.padding(top = MaterialTheme.padding.small))\n"
    "            MarkdownRender(\n",
)

# 6) Textos novos nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": (
        '    <string name="ink_atualizacao_sha256">SHA-256 verified before installing: %1$s…</string>\n',
        '    <string name="ink_atualizacao_sha256">SHA-256 verified before installing: %1$s…</string>\n'
        '    <string name="ink_atualizacao_play_protect">INKVERSE is outside the Play Store, '
        "so Android may warn when installing. Installing always asks for your confirmation. "
        "If Play Protect warns, tap More details and then Install anyway; you do not need "
        "to turn the protection off.</string>\n"
        '    <string name="ink_atualizacao_permitir_instalar">Allow INKVERSE to install '
        "apps on the next screen, then come back and tap Install again.</string>\n",
    ),
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": (
        '    <string name="ink_atualizacao_sha256">SHA-256 conferido antes de instalar: %1$s…</string>\n',
        '    <string name="ink_atualizacao_sha256">SHA-256 conferido antes de instalar: %1$s…</string>\n'
        '    <string name="ink_atualizacao_play_protect">O INKVERSE fica fora da Play Store, '
        "então o Android pode avisar na instalação. Instalar sempre pede a sua confirmação. "
        "Se o Play Protect avisar, toque em Mais detalhes e depois em Instalar mesmo assim; "
        "não precisa desligar a proteção.</string>\n"
        '    <string name="ink_atualizacao_permitir_instalar">Permita o INKVERSE instalar '
        "apps na próxima tela, depois volte e toque em Instalar de novo.</string>\n",
    ),
    "i18n/src/commonMain/moko-resources/pt/strings.xml": (
        '    <string name="ink_atualizacao_sha256">SHA-256 conferido antes de instalar: %1$s…</string>\n',
        '    <string name="ink_atualizacao_sha256">SHA-256 conferido antes de instalar: %1$s…</string>\n'
        '    <string name="ink_atualizacao_play_protect">O INKVERSE fica fora da Play Store, '
        "então o Android pode avisar na instalação. Instalar sempre pede a sua confirmação. "
        "Se o Play Protect avisar, toque em Mais detalhes e depois em Instalar mesmo assim; "
        "não precisa desligar a proteção.</string>\n"
        '    <string name="ink_atualizacao_permitir_instalar">Permita o INKVERSE instalar '
        "apps no próximo ecrã, depois volte e toque em Instalar de novo.</string>\n",
    ),
}
for caminho, (ancora, novo) in TEXTOS.items():
    editar(caminho, ancora, novo)

# 7) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-PLAY-PROTECT-331.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Play Protect e instalacao (331)\n"
        "\n"
        "Print de Jefferson em 2027-01-01\n"
        "23:14: Play Protect bloqueando a\n"
        "v0.7.6, \"Este app pode instalar\n"
        "outros apps potencialmente nocivos\n"
        "sem a sua permissao\".\n"
        "\n"
        "Causa: o manifesto declarava\n"
        "UPDATE_PACKAGES_WITHOUT_USER_ACTION\n"
        "e o PackageInstallerInstaller pedia\n"
        "USER_ACTION_NOT_REQUIRED pra\n"
        "atualizar extensao sem confirmacao.\n"
        "\n"
        "- Permissao fora do manifesto.\n"
        "- Extensao sempre com confirmacao\n"
        "  do Android (USER_ACTION_REQUIRED),\n"
        "  igual ao caminho legado.\n"
        "- Atualizacao propria pede a\n"
        "  permissao de instalar apps\n"
        "  desconhecidos so na hora, com\n"
        "  aviso em portugues, e abre com\n"
        "  ClipData (pacote 257).\n"
        "- Tela da nova versao explica o\n"
        "  aviso do Play Protect e o caminho\n"
        "  Mais detalhes > Instalar mesmo\n"
        "  assim, sem desligar a protecao.\n"
        "\n"
        "Limite honesto: REQUEST_INSTALL_\n"
        "PACKAGES continua, senao nao\n"
        "instala extensao nem atualizacao;\n"
        "fora da Play Store o aviso pode\n"
        "continuar, mas o bloqueio pelo\n"
        "\"sem a sua permissao\" sai com a\n"
        "permissao. Versao ja publicada\n"
        "continua declarando a permissao:\n"
        "vale a montada depois deste pacote.\n",
        encoding="utf-8",
    )

# 8) Novidades pra quem instala, pt+en,
#    com guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Instalação sempre com a sua confirmação"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": saiu a permissão que fazia o Play Protect bloquear a nova versão como app nocivo. Extensão e atualização agora sempre mostram a tela de confirmação do Android, e a tela da nova versão explica o aviso do Play Protect.\n",
        1,
    )
if "Installing always asks for your confirmation" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Installing always asks for your confirmation: the permission that made Play Protect block the new version as a harmful app is gone. Extensions and updates now always show the Android confirmation screen, and the new version screen explains the Play Protect warning.\n",
        1,
    )
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 331" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 331\n"
        "- Play Protect bloqueando a v0.7.6\n"
        "  (print de 2027-01-01 23:14): o\n"
        "  manifesto declarava UPDATE_PACKAGES_\n"
        "  WITHOUT_USER_ACTION e o instalador\n"
        "  de extensoes pedia USER_ACTION_NOT_\n"
        "  REQUIRED. Permissao fora do\n"
        "  manifesto, extensao sempre com\n"
        "  confirmacao do Android, atualizacao\n"
        "  propria pedindo a permissao de\n"
        "  instalar so na hora com aviso em\n"
        "  portugues e ClipData, e a tela da\n"
        "  nova versao explicando o aviso do\n"
        "  Play Protect (Mais detalhes >\n"
        "  Instalar mesmo assim, sem desligar\n"
        "  a protecao). REQUEST_INSTALL_\n"
        "  PACKAGES continua: sem ela nao\n"
        "  instala extensao nem atualizacao.\n",
        encoding="utf-8",
    )

print("Pacote 331 aplicado.")
