# Pacote 255 - instalar extensao de manga volta a abrir
# o instalador, com o motivo na tela quando nao der.
# Prints e relatos dele de 2026-12-31 22:39-22:42:
# tentando instalar fonte de manga (lojas Keiyoushi e
# Project Nox Manga), "Baixa mas nao instala" e "Ainda
# nao ta indo", mesmo liberando "Instalar apps
# desconhecidos" pro INKVERSE.
# Causa achada no codigo: o APK de extensao de manga
# baixava pra raiz do cache
# (cacheDir/extension_<pacote>.apk) e o instalador
# recebe a URI pelo FileProvider (getUriCompat). O
# pacote 245 estreitou o FileProvider e tirou a raiz
# do cache dos caminhos, liberando so compartilhado/,
# shared_image/ e anime-extensions/. Desde entao
# getUriForFile lanca "Failed to find configured root",
# a excecao caia no catch generico e virava so
# InstallStep.Error com log: baixava, nao instalava e
# nada avisava. O lado anime nao quebrou porque o APK
# dele ja nascia em cache/anime-extensions/.
# Correcao sem enfraquecer 243-247: https continua
# (244), FileProvider continua estreito (245) e so a
# subpasta nova cache/manga-extensions/ entra nos
# caminhos, que e onde o APK de manga passa a nascer.
# E falha nao e mais calada: o motivo aparece na tela
# (https recusado, assinatura diferente da loja,
# download que falhou, instalador que recusou) e, sem
# a permissao de instalar apps desconhecidos, avisa e
# abre a tela da permissao em vez de nao abrir nada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 254" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 254 ainda nao aplicado; abortando sem escrever.")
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

# 1) FileProvider: entra so a subpasta do APK de manga,
# do mesmo jeito estreito da de anime do pacote 245.
editar(
    "app/src/main/res/xml/provider_paths.xml",
    """    <cache-path
        name="cache_anime_extensions"
        path="anime-extensions/" />
""",
    """    <cache-path
        name="cache_anime_extensions"
        path="anime-extensions/" />
    <cache-path
        name="cache_manga_extensions"
        path="manga-extensions/" />
""",
)

# 2) Imports do instalador de manga.
editar(
    INSTALADOR,
    "import android.content.pm.PackageInfo\n",
    "import android.content.pm.PackageInfo\n"
    "import android.os.Build\n"
    "import android.provider.Settings\n",
)
editar(
    INSTALADOR,
    "import eu.kanade.tachiyomi.util.system.startActivityOrToast\n",
    "import eu.kanade.tachiyomi.util.system.startActivityOrToast\n"
    "import eu.kanade.tachiyomi.util.system.toast\n",
)
editar(
    INSTALADOR,
    "import kotlinx.coroutines.CoroutineScope\n",
    "import kotlinx.coroutines.CoroutineScope\n"
    "import kotlinx.coroutines.Dispatchers\n",
)
editar(
    INSTALADOR,
    "import kotlinx.coroutines.runInterruptible\n",
    "import kotlinx.coroutines.runInterruptible\n"
    "import kotlinx.coroutines.withContext\n",
)
editar(
    INSTALADOR,
    "import tachiyomi.core.common.util.system.logcat\n",
    "import tachiyomi.core.common.i18n.stringResource\n"
    "import tachiyomi.core.common.util.system.logcat\n"
    "import tachiyomi.i18n.MR\n",
)

# 3) O APK de manga nasce na subpasta propria do cache,
# que e o caminho liberado no FileProvider.
editar(
    INSTALADOR,
    '            val tmpFile = File(context.cacheDir, "extension_${extension.pkgName}.apk")\n',
    """            // INKVERSE pacote 255: o APK nasce na subpasta
            // propria do cache. Na raiz do cache ele ficou
            // fora do FileProvider estreito do pacote 245 e
            // o instalador nem abria, sem aviso nenhum.
            val pastaExtensoes = File(context.cacheDir, "manga-extensions")
            pastaExtensoes.mkdirs()
            val tmpFile = File(pastaExtensoes, "extension_${extension.pkgName}.apk")
""",
)

# 4) Motivos legiveis pra download que falhou e pra
# assinatura diferente da chave da loja.
editar(
    INSTALADOR,
    '                        throw Exception("Failed to download extension")\n',
    "                        throw Exception(\n"
    "                            stringResource(MR.strings.ink_extensao_baixar_erro),\n"
    "                        )\n",
)
editar(
    INSTALADOR,
    '                    throw Exception("Extension isn\'t signed with the key of ${extension.store.name}")\n',
    """                    throw Exception(
                        stringResource(
                            MR.strings.ink_extensao_assinatura_diferente,
                            extension.store.name,
                        ),
                    )
""",
)

# 5) Falha nao e mais calada: o motivo aparece na tela.
editar(
    INSTALADOR,
    """            } catch (e: Exception) {
                if (e is CancellationException) throw e
                logcat(LogPriority.INFO, e)
                step.value = InstallStep.Error
            }
""",
    """            } catch (e: Exception) {
                if (e is CancellationException) throw e
                logcat(LogPriority.INFO, e)
                step.value = InstallStep.Error
                // INKVERSE pacote 255: falha nao e mais calada;
                // o motivo aparece na tela (https recusado,
                // assinatura diferente, download ou instalador).
                val motivo = e.message?.takeIf { it.isNotBlank() }
                    ?: stringResource(MR.strings.ink_extensao_erro_desconhecido)
                withContext(Dispatchers.Main) {
                    context.toast(
                        stringResource(MR.strings.ink_extensao_instalar_erro, motivo),
                    )
                }
            }
""",
)

# 6) Sem a permissao de instalar apps desconhecidos,
# avisa e abre a tela da permissao. Instalador privado
# e Shizuku nao precisam dela e seguem como estavam.
editar(
    INSTALADOR,
    "        when (val installer = extensionInstaller.get()) {\n",
    """        val installer = extensionInstaller.get()
        // INKVERSE pacote 255: sem a permissao de instalar
        // apps desconhecidos o instalador nem abre e nada
        // avisava. Agora avisa e abre a tela da permissao.
        if ((installer == BasePreferences.ExtensionInstaller.LEGACY ||
                installer == BasePreferences.ExtensionInstaller.PACKAGEINSTALLER) &&
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.O &&
            !context.packageManager.canRequestPackageInstalls()
        ) {
            scope.launch(Dispatchers.Main) {
                context.toast(MR.strings.ink_extensao_permitir_instalar)
                val permissao = Intent(
                    Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    "package:${context.packageName}".toUri(),
                ).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivityOrToast(permissao)
            }
            updateInstallStep(downloadId, InstallStep.Error)
            return
        }

        when (installer) {
""",
)

# 7) Instalador do Android recusou: avisa na tela em
# vez de so marcar erro no log.
editar(
    ATIVIDADE,
    "import tachiyomi.core.common.util.system.logcat\n",
    "import tachiyomi.core.common.util.system.logcat\n"
    "import tachiyomi.i18n.MR\n",
)
editar(
    ATIVIDADE,
    """            else -> {
                logcat(LogPriority.INFO) { "The installer reported a failure ($resultCode)" }
                InstallStep.Error
            }
""",
    """            else -> {
                logcat(LogPriority.INFO) { "The installer reported a failure ($resultCode)" }
                // INKVERSE pacote 255: recusa do instalador
                // aparece na tela, nao so no log.
                toast(MR.strings.ink_extensao_instalador_recusou)
                InstallStep.Error
            }
""",
)

# 8) Textos novos nos tres idiomas.
editar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_cadastrar_loja">Register store</string>\n',
    '    <string name="ink_cadastrar_loja">Register store</string>\n'
    '    <string name="ink_extensao_permitir_instalar">Allow INKVERSE to install unknown apps, then tap the extension again.</string>\n'
    '    <string name="ink_extensao_assinatura_diferente">The extension is not signed with the %1$s store key, so it was not installed.</string>\n'
    '    <string name="ink_extensao_baixar_erro">Could not download the extension. Check your connection and try again.</string>\n'
    '    <string name="ink_extensao_instalar_erro">Could not install the extension: %1$s</string>\n'
    '    <string name="ink_extensao_erro_desconhecido">unknown error</string>\n'
    '    <string name="ink_extensao_instalador_recusou">The Android installer refused the extension. Check the install unknown apps permission and try again.</string>\n',
)
for idioma in ("pt", "pt-rBR"):
    editar(
        f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml",
        '    <string name="ink_cadastrar_loja">Cadastrar loja</string>\n',
        '    <string name="ink_cadastrar_loja">Cadastrar loja</string>\n'
        '    <string name="ink_extensao_permitir_instalar">Permita o INKVERSE instalar apps desconhecidos e toque de novo na extensão.</string>\n'
        '    <string name="ink_extensao_assinatura_diferente">A extensão não é assinada com a chave da loja %1$s, então não foi instalada.</string>\n'
        '    <string name="ink_extensao_baixar_erro">Não deu pra baixar a extensão. Confira a internet e tente de novo.</string>\n'
        '    <string name="ink_extensao_instalar_erro">Não deu pra instalar a extensão: %1$s</string>\n'
        '    <string name="ink_extensao_erro_desconhecido">erro desconhecido</string>\n'
        '    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou a extensão. Confira a permissão de instalar apps desconhecidos e tente de novo.</string>\n',
    )

# 9) Documento da fatia.
novo_arquivo(
    "docs/architecture/INKVERSE-INSTALAR-EXTENSAO-MANGA-255.md",
    """# Instalar extensao de manga (pacote 255)

Relatos do proprietario de 2026-12-31 22:39-22:42:
tentando instalar fonte de manga, "Baixa mas nao
instala" e "Ainda nao ta indo", mesmo liberando
"Instalar apps desconhecidos" pro INKVERSE.

## Causa

O APK de extensao de manga baixava pra raiz do cache
(`cacheDir/extension_<pacote>.apk`) e o instalador
recebe a URI pelo FileProvider (`getUriCompat`). O
pacote 245 estreitou o FileProvider e tirou a raiz
do cache dos caminhos, liberando so `compartilhado/`,
`shared_image/` e `anime-extensions/`. Desde entao
`getUriForFile` lancava "Failed to find configured
root", a excecao caia no catch generico e virava so
`InstallStep.Error` com log: baixava, nao instalava
e nada avisava. Vale pros instaladores legado, do
sistema e Shizuku; so o privado nao passa pela URI.
O lado anime nao quebrou porque o APK dele ja nascia
em `cache/anime-extensions/`.

## Correcao

- O APK de manga nasce em `cache/manga-extensions/` e
  so essa subpasta entra no FileProvider, do mesmo
  jeito estreito da de anime. https continua (244) e
  nenhuma protecao dos pacotes 243-247 afrouxa.
- Falha nao e mais calada: o motivo aparece na tela
  (https recusado, assinatura diferente da chave da
  loja, download que falhou, instalador que recusou).
- Sem a permissao de instalar apps desconhecidos,
  avisa e abre a tela da permissao. Instalador
  privado e Shizuku nao precisam dela.
- Textos novos nos tres idiomas. Nada e apagado:
  APK antigo na raiz do cache so fica orfao e o
  proximo download recria na subpasta.
""",
)

# 10) Changelog e novidades (mudanca visivel pra quem
# instala), com guarda em vez de depender do topo.
editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 255",
    "## INKVERSE pacote 254\n",
    """## INKVERSE pacote 255

Instalar extensao de manga volta a abrir o instalador
(relatos dele de 2026-12-31 22:39-22:42: "Baixa mas
nao instala"). Causa: o APK de manga baixava pra raiz
do cache e o FileProvider estreito do pacote 245
tirou a raiz dos caminhos, entao getUriForFile falhava
e a excecao virava so erro no log. Agora o APK nasce
em cache/manga-extensions/, so essa subpasta entra no
FileProvider, https continua, e falha mostra o motivo
na tela; sem a permissao de instalar apps
desconhecidos, avisa e abre a tela da permissao.
Textos novos nos tres idiomas. NOVIDADES pt+en.

## INKVERSE pacote 254
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "Instalar fonte de mangá voltou a funcionar",
    "## Português\n",
    """## Português

- Instalar fonte de mangá voltou a funcionar: ela baixava mas o instalador não abria. Agora abre normal e, se algo der errado, o motivo aparece na tela.
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "Installing a manga source works again",
    "## English\n",
    """## English

- Installing a manga source works again: it downloaded but the installer never opened. Now it opens as it should and, if something goes wrong, the reason shows on screen.
""",
)

print("Pacote 255 aplicado.")
