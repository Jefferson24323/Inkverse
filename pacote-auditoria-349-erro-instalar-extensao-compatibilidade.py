# Pacote 349 - Erro ao instalar
# extensao claro, com tentar de novo,
# e compatibilidade de biblioteca
# igual a do Mihon que ele usa.
#
# Prints dele de 2027-01-02 02:07 e
# 02:10: duas copias da IHentai
# (unoriginal), de lojas diferentes,
# as duas "Pendente" e o aviso cortado
# "Nao deu pra instalar a extensao: O
# arquivo baixado nao e a extensao...";
# depois o dialogo "Extensao nao
# compativel" numa extensao que, nas
# palavras dele, "no mihon ele ler
# certinho".
#
# Causas conferidas no codigo:
# 1) A identidade da instalacao de
#    manga era so o pacote: estado da
#    tela, trabalho ativo, arquivo
#    temporario e id do instalador.
#    Duas copias do mesmo pacote vindas
#    de lojas diferentes compartilhavam
#    tudo: tocar numa marcava as duas
#    Pendente e a segunda tentativa
#    cancelava/disputava o arquivo da
#    primeira. No anime, o estado e o
#    nome do arquivo tambem nao
#    separavam a loja.
# 2) O motivo real existia, mas saia
#    num toast do Android, que corta o
#    texto e nao tem tentar de novo.
#    Arquivo ilegivel e assinatura da
#    loja errada caiam na mesma frase;
#    pacote diferente nao dizia nome,
#    loja, versao, esperado nem achado;
#    HTTP nao dizia o codigo. No anime
#    nem conferencia do APK havia antes
#    de abrir o instalador.
# 3) Biblioteca de extensoes: o
#    INKVERSE herdou do Mihon atual so
#    a lib 1.6. O Mihon que ele usa le
#    tambem a 1.4 (o suporte a 1.4 so
#    saiu do Mihon em 2026-12-07), e
#    extensao antiga de loja (versao
#    1.4.x) era recusada aqui. Volta a
#    aceitar 1.4 e 1.6, com a leitura
#    robusta do metadata que o AniZen
#    faz (numero, texto ou a versao do
#    APK) e catalogo que nao quebra a
#    loja inteira se a lib vier torta.
#    No anime a lib ja era 12 a 17,
#    igual ao AniZen; fica e passa a
#    ser conferida tambem na instalacao.
#
# AniZen conferido no repositorio
# (LICENSE Apache 2.0, credito): la o
# erro de instalacao e so o icone de
# tentar de novo na linha, sem motivo,
# e a identidade tambem e so o pacote.
# Aqui o motivo vai inteiro num
# dialogo com Tentar de novo e Fechar,
# nos dois lados, sem afrouxar https,
# assinatura, FileProvider nem a
# confirmacao do Android.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 348\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 348 ainda nao aplicado; abortando sem escrever.")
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


MODELO = (
    "domain/src/main/java/eu/kanade/tachiyomi/"
    "extension/model/Extension.kt"
)
LOJA_NOVA = (
    "data/src/main/java/mihon/data/extension/"
    "model/NetworkExtensionStore.kt"
)
LOJA_ANTIGA = (
    "data/src/main/java/mihon/data/extension/"
    "model/NetworkLegacyExtension.kt"
)
CARREGADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "extension/util/ExtensionLoader.kt"
)
INSTALADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "extension/util/ExtensionInstaller.kt"
)
ATIVIDADE_INSTALADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "extension/util/ExtensionInstallActivity.kt"
)
GERENTE = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "extension/ExtensionManager.kt"
)
MODELO_TELA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/extension/ExtensionsViewModel.kt"
)
ABA_MANGA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/extension/ExtensionsTab.kt"
)
TELA_MANGA = (
    "app/src/main/java/eu/kanade/presentation/"
    "browse/ExtensionsScreen.kt"
)
REPOS_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeRepositorios.kt"
)
ESTADO_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBrowseTab.kt"
)
ABA_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeExtensoesTab.kt"
)

# 1) Leitura da versao da biblioteca
#    num lugar so: aceita "1.6",
#    "1.6.3", 16, numero do metadata
#    e cai pra versao do APK quando o
#    metadata nao vem (extensao antiga
#    da lib 1.4 nem sempre traz).
editar(
    MODELO,
    "import tachiyomi.domain.source.model.languageOf\n",
    "import tachiyomi.domain.source.model.languageOf\n"
    "import kotlin.math.round\n",
)
editar(
    MODELO,
    """            /** Threw while its classes or sources were being instantiated. */
            data class Failed(val message: String, val stackTrace: String) : Reason
        }
    }
}
""",
    """            /** Threw while its classes or sources were being instantiated. */
            data class Failed(val message: String, val stackTrace: String) : Reason
        }
    }
}

// INKVERSE pacote 349: a lib da extensao de manga
// chega de varios jeitos ("1.6" no catalogo novo,
// 16 em loja que usa o formato inteiro, numero ou
// texto no metadata do APK, e extensao antiga da
// lib 1.4 as vezes sem metadata nenhum). Ler tudo
// do mesmo jeito, com a versao do APK de reserva,
// igual ao Mihon de antes e ao AniZen. Devolve
// null quando nao da pra saber, em vez de quebrar
// a leitura da loja inteira.
fun extensionLibVersion(raw: Any?, versionName: String? = null): Double? {
    fun parse(text: String?): Double? {
        val clean = text?.trim()?.removePrefix("v")?.removePrefix("V")
            ?.takeIf { it.isNotEmpty() } ?: return null
        val asInt = clean.toIntOrNull()
        if (asInt != null) {
            return if (asInt >= 10) asInt / 10.0 else asInt.toDouble()
        }
        val parts = clean.split('.', '-', '_', ' ')
            .mapNotNull { it.toIntOrNull() }
        if (parts.isEmpty()) return null
        val value = if (parts.size == 1) {
            parts[0].toDouble()
        } else {
            parts[0] + parts[1] / 10.0
        }
        return round(value * 10) / 10
    }
    return parse(raw?.toString())
        ?: parse(versionName?.substringBeforeLast('.', ""))
}
""",
)

# 2) Catalogo das lojas: lib torta nao
#    derruba a loja inteira; sem lib
#    legivel vale a versao, e no pior
#    caso 0.0, que a tela mostra como
#    nao compativel com o motivo.
editar(
    LOJA_NOVA,
    "import android.annotation.SuppressLint\n"
    "import kotlinx.serialization.Serializable\n",
    "import android.annotation.SuppressLint\n"
    "import eu.kanade.tachiyomi.extension.model.extensionLibVersion\n"
    "import kotlinx.serialization.Serializable\n",
)
editar(
    LOJA_NOVA,
    "            libVersion = extension.extensionLib.toDouble(),\n",
    "            // INKVERSE pacote 349: lib ilegivel nao\n"
    "            // quebra a loja inteira.\n"
    "            libVersion = extensionLibVersion(\n"
    "                extension.extensionLib,\n"
    "                extension.versionName,\n"
    "            ) ?: 0.0,\n",
)
editar(
    LOJA_ANTIGA,
    "import eu.kanade.tachiyomi.extension.model.Extension\n",
    "import eu.kanade.tachiyomi.extension.model.Extension\n"
    "import eu.kanade.tachiyomi.extension.model.extensionLibVersion\n",
)
editar(
    LOJA_ANTIGA,
    "            libVersion = version.substringBeforeLast('.').toDouble(),\n",
    "            // INKVERSE pacote 349: versao torta no\n"
    "            // catalogo antigo nao quebra a loja.\n"
    "            libVersion = extensionLibVersion(null, version) ?: 0.0,\n",
)

# 3) Carregador de manga: volta a lib
#    1.4 (a que o Mihon dele le) junto
#    da 1.6, e o metadata e lido do
#    jeito robusto.
editar(
    CARREGADOR,
    "import eu.kanade.tachiyomi.extension.model.Extension\n",
    "import eu.kanade.tachiyomi.extension.model.Extension\n"
    "import eu.kanade.tachiyomi.extension.model.extensionLibVersion\n",
)
editar(
    CARREGADOR,
    "    val SUPPORTED_LIB_VERSIONS = listOf(1.6)\n",
    "    // INKVERSE pacote 349: 1.4 de volta, igual ao\n"
    "    // Mihon que le essas extensoes. O Mihon atual\n"
    "    // tirou a 1.4 em 2026-12-07 e o INKVERSE\n"
    "    // herdou o corte, recusando extensao antiga\n"
    "    // de loja que funciona no Mihon dele.\n"
    "    val SUPPORTED_LIB_VERSIONS = listOf(1.4, 1.6)\n",
)
editar(
    CARREGADOR,
    """    fun getArchivePackageInfo(context: Context, file: File): PackageInfo? {
        return context.packageManager.getPackageArchiveInfo(file.absolutePath, PACKAGE_FLAGS)
    }
""",
    """    fun getArchivePackageInfo(context: Context, file: File): PackageInfo? {
        return context.packageManager.getPackageArchiveInfo(file.absolutePath, PACKAGE_FLAGS)
    }

    // INKVERSE pacote 349: o instalador confere o APK
    // baixado com as mesmas regras da carga, pra dizer
    // o motivo certo antes de abrir o instalador.
    fun isExtensionPackage(pkgInfo: PackageInfo): Boolean {
        return isPackageAnExtension(pkgInfo)
    }

    fun libVersion(pkgInfo: PackageInfo): Double? {
        val metaData = pkgInfo.applicationInfo?.metaData
        return extensionLibVersion(
            metaData?.get(METADATA_EXTENSION_LIB),
            pkgInfo.versionName,
        )
    }
""",
)
editar(
    CARREGADOR,
    """        // Validate lib version
        val libVersion = metaData.getFloat(METADATA_EXTENSION_LIB)
            .takeUnless { it == 0.0f }
            ?.toString()
            ?.toDouble()
""",
    """        // Validate lib version. INKVERSE pacote 349:
        // metadata pode vir numero ou texto e extensao
        // antiga da lib 1.4 as vezes nao traz metadata;
        // ai vale a versao do APK, como no Mihon de
        // antes e no AniZen.
        val libVersion = extensionLibVersion(
            metaData.get(METADATA_EXTENSION_LIB),
            versionName,
        )
""",
)

# 4) Instalador de manga: identidade
#    por loja + pacote, motivo inteiro
#    guardado pra tela mostrar em
#    dialogo com tentar de novo, e
#    conferencia do APK separando
#    arquivo invalido, pacote
#    diferente, nao ser extensao, lib
#    incompativel e assinatura da loja.
editar(
    INSTALADOR,
    "import eu.kanade.tachiyomi.util.system.startActivityOrToast\n"
    "import eu.kanade.tachiyomi.util.system.toast\n"
    "import kotlinx.coroutines.CancellationException\n",
    "import eu.kanade.tachiyomi.util.system.startActivityOrToast\n"
    "import kotlinx.coroutines.CancellationException\n",
)
editar(
    INSTALADOR,
    "import kotlinx.coroutines.flow.MutableStateFlow\n"
    "import kotlinx.coroutines.flow.asStateFlow\n"
    "import kotlinx.coroutines.flow.onCompletion\n",
    "import kotlinx.coroutines.flow.MutableStateFlow\n"
    "import kotlinx.coroutines.flow.StateFlow\n"
    "import kotlinx.coroutines.flow.asStateFlow\n"
    "import kotlinx.coroutines.flow.onCompletion\n"
    "import kotlinx.coroutines.flow.update\n",
)
editar(
    INSTALADOR,
    "import kotlinx.coroutines.runInterruptible\n"
    "import kotlinx.coroutines.withContext\n"
    "import logcat.LogPriority\n",
    "import kotlinx.coroutines.runInterruptible\n"
    "import logcat.LogPriority\n",
)
editar(
    INSTALADOR,
    "import java.io.File\n",
    "import java.io.File\n"
    "import java.io.IOException\n",
)
editar(
    INSTALADOR,
    """/**
 * The installer which installs, updates and uninstalls the extensions.
""",
    """// INKVERSE pacote 349: falha de instalacao com a
// extensao e o motivo inteiro, pra tela mostrar em
// dialogo com tentar de novo em vez do toast que
// cortava a frase. Guarda a listagem pra repetir a
// mesma tentativa, da mesma loja.
data class ExtensionInstallFailure(
    val downloadId: Long,
    val extension: Extension.Available,
    val isUpdateForPrivatelyInstalled: Boolean,
    val message: String,
)

private class FalhaInstalacaoExtensao(message: String) : Exception(message)

/**
 * The installer which installs, updates and uninstalls the extensions.
""",
)
editar(
    INSTALADOR,
    """    private val activeJobs = ConcurrentHashMap<String, Job>()
    private val activeSteps = ConcurrentHashMap<Long, MutableStateFlow<InstallStep>>()
""",
    """    private val activeJobs = ConcurrentHashMap<String, Job>()
    private val activeSteps = ConcurrentHashMap<Long, MutableStateFlow<InstallStep>>()

    // INKVERSE pacote 349: tentativa em andamento por
    // id do instalador, pra recusa que volta do
    // Android tambem virar dialogo com motivo e
    // tentar de novo, e a ultima falha pra tela.
    private val activeAttempts =
        ConcurrentHashMap<Long, ExtensionInstallFailure>()
    private val falhaInstalacao =
        MutableStateFlow<ExtensionInstallFailure?>(null)
    val installFailure: StateFlow<ExtensionInstallFailure?>
        get() = falhaInstalacao

""",
)
editar(
    INSTALADOR,
    """    ): Flow<InstallStep> {
        val downloadId = extension.pkgName.hashCode().toLong()
        cancelInstall(extension.pkgName)

        val step = MutableStateFlow<InstallStep>(InstallStep.Pending)
        activeSteps[downloadId] = step
""",
    """    ): Flow<InstallStep> {
        // INKVERSE pacote 349: a identidade e loja +
        // pacote. So o pacote fazia duas copias da
        // mesma extensao, de lojas diferentes,
        // dividirem estado, arquivo e id: tocar numa
        // marcava as duas Pendente e uma cancelava a
        // outra.
        val identidade = chaveInstalacao(extension)
        val downloadId = identidade.hashCode().toLong()
        cancelarChave(identidade)

        val step = MutableStateFlow<InstallStep>(InstallStep.Pending)
        activeSteps[downloadId] = step
        activeAttempts[downloadId] = ExtensionInstallFailure(
            downloadId = downloadId,
            extension = extension,
            isUpdateForPrivatelyInstalled = isUpdateForPrivatelyInstalled,
            message = "",
        )
        if (extension.libVersion !in ExtensionLoader.SUPPORTED_LIB_VERSIONS) {
            registrarFalha(
                downloadId,
                extension,
                isUpdateForPrivatelyInstalled,
                context.stringResource(
                    MR.strings.ink_extensao_lib_incompativel,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                    formatarLib(extension.libVersion),
                    "1.4 / 1.6",
                ),
            )
            step.value = InstallStep.Error
            return step.asStateFlow()
                .onCompletion {
                    activeSteps.remove(downloadId)
                }
        }
""",
)
editar(
    INSTALADOR,
    '            val tmpFile = File(pastaExtensoes, "extension_${extension.pkgName}.apk")\n',
    "            // INKVERSE pacote 349: arquivo proprio de\n"
    "            // cada loja, sem disputa entre copias.\n"
    "            val tmpFile = File(\n"
    "                pastaExtensoes,\n"
    '                "extension_${extension.pkgName}_" +\n'
    '                    "${identidade.hashCode().toUInt()}.apk",\n'
    "            )\n",
)
editar(
    INSTALADOR,
    """                require(extension.apkUrl.trim().startsWith("https://", ignoreCase = true)) {
                    "Endereço do APK sem https recusado por segurança. " +
                        "Use uma loja de extensões https."
                }
""",
    """                if (!extension.apkUrl.trim().startsWith("https://", ignoreCase = true)) {
                    throw FalhaInstalacaoExtensao(
                        context.stringResource(
                            MR.strings.ink_extensao_https_recusado,
                            extension.name,
                            extension.store.name,
                        ),
                    )
                }
""",
)
editar(
    INSTALADOR,
    """                    require(response.request.url.isHttps) {
                        "O download do APK saiu do https e foi cancelado por segurança."
                    }
                    if (!response.isSuccessful) {
                        throw Exception(
                            context.stringResource(MR.strings.ink_extensao_baixar_erro),
                        )
                    }
""",
    """                    if (!response.request.url.isHttps) {
                        throw FalhaInstalacaoExtensao(
                            context.stringResource(
                                MR.strings.ink_extensao_https_saiu,
                                extension.name,
                                extension.store.name,
                            ),
                        )
                    }
                    if (!response.isSuccessful) {
                        throw FalhaInstalacaoExtensao(
                            context.stringResource(
                                MR.strings.ink_extensao_http_erro,
                                extension.name,
                                extension.store.name,
                                extension.versionName,
                                response.code.toString(),
                            ),
                        )
                    }
""",
)
editar(
    INSTALADOR,
    """                // The store's index names the apk, but nothing ties what's served there to the store's key
                val packageInfo = ExtensionLoader.getArchivePackageInfo(context, tmpFile)
                    ?.takeIf { extension.store.signingKey in ExtensionLoader.getSignatures(it).orEmpty() }
                if (packageInfo == null) {
                    tmpFile.delete()
                    throw Exception(
                        context.stringResource(
                            MR.strings.ink_extensao_assinatura_diferente,
                            extension.store.name,
                        ),
                    )
                }

                if (
                    !isUpdateForPrivatelyInstalled &&
                    extensionInstaller.get() != BasePreferences.ExtensionInstaller.PRIVATE
                ) {
                    conferirConflitoInstalado(extension, packageInfo)?.let { motivo ->
                        tmpFile.delete()
                        throw Exception(motivo)
                    }
                }
""",
    """                // INKVERSE pacote 349: conferir o arquivo
                // baixado separando cada motivo, em vez de
                // arquivo ilegivel e assinatura errada
                // cairem na mesma frase. O indice da loja
                // nomeia o APK, mas nada garante que o
                // servido ali e ele.
                val packageInfo = conferirApkBaixado(extension, tmpFile)

                if (
                    !isUpdateForPrivatelyInstalled &&
                    extensionInstaller.get() != BasePreferences.ExtensionInstaller.PRIVATE
                ) {
                    conferirConflitoInstalado(extension, packageInfo)?.let { motivo ->
                        tmpFile.delete()
                        throw FalhaInstalacaoExtensao(motivo)
                    }
                }
""",
)
editar(
    INSTALADOR,
    """            } catch (e: Exception) {
                if (e is CancellationException) throw e
                logcat(LogPriority.INFO, e)
                step.value = InstallStep.Error
                // INKVERSE pacote 255: falha nao e mais calada;
                // o motivo aparece na tela (https recusado,
                // assinatura diferente, download ou instalador).
                val motivo = e.message?.takeIf { it.isNotBlank() }
                    ?: context.stringResource(MR.strings.ink_extensao_erro_desconhecido)
                withContext(Dispatchers.Main) {
                    context.toast(
                        context.stringResource(MR.strings.ink_extensao_instalar_erro, motivo),
                    )
                }
            }
""",
    """            } catch (e: Exception) {
                if (e is CancellationException) throw e
                logcat(LogPriority.INFO, e)
                // INKVERSE pacote 349: o motivo inteiro
                // fica guardado pra tela mostrar em
                // dialogo com tentar de novo. O toast de
                // antes cortava a frase no meio.
                val motivo = when {
                    e is FalhaInstalacaoExtensao ->
                        e.message?.takeIf { it.isNotBlank() }
                    e is IOException -> context.stringResource(
                        MR.strings.ink_extensao_rede_erro,
                        extension.name,
                        extension.store.name,
                    )
                    else -> e.message?.takeIf { it.isNotBlank() }
                } ?: context.stringResource(
                    MR.strings.ink_extensao_erro_desconhecido,
                )
                registrarFalha(
                    downloadId,
                    extension,
                    isUpdateForPrivatelyInstalled,
                    motivo,
                )
                step.value = InstallStep.Error
            }
""",
)
editar(
    INSTALADOR,
    """        activeJobs[extension.pkgName] = job

        return step.asStateFlow()
            .onCompletion {
                activeJobs.remove(extension.pkgName)
                activeSteps.remove(downloadId)
                job.cancel()
            }
""",
    """        activeJobs[identidade] = job

        return step.asStateFlow()
            .onCompletion {
                activeJobs.remove(identidade)
                activeSteps.remove(downloadId)
                job.cancel()
            }
""",
)

editar(
    INSTALADOR,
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
""",
    """    // INKVERSE pacote 349: cada motivo do arquivo
    // baixado com nome, loja e versao escolhidos, e
    // no pacote diferente tambem o esperado e o
    // achado, pra dar pra saber se a loja serviu
    // outro arquivo ou se a copia era de outra loja.
    private fun conferirApkBaixado(
        extension: Extension.Available,
        tmpFile: File,
    ): PackageInfo {
        fun falhar(motivo: String): Nothing {
            tmpFile.delete()
            throw FalhaInstalacaoExtensao(motivo)
        }
        if (!tmpFile.isFile || tmpFile.length() == 0L) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_arquivo_invalido,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        }
        val packageInfo = ExtensionLoader.getArchivePackageInfo(context, tmpFile)
            ?: falhar(
                context.stringResource(
                    MR.strings.ink_extensao_arquivo_invalido,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        if (packageInfo.packageName != extension.pkgName) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_pacote_diferente,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                    extension.pkgName,
                    packageInfo.packageName,
                ),
            )
        }
        if (!ExtensionLoader.isExtensionPackage(packageInfo)) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_nao_e_extensao,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        }
        val libVersion = ExtensionLoader.libVersion(packageInfo)
        if (libVersion == null ||
            libVersion !in ExtensionLoader.SUPPORTED_LIB_VERSIONS
        ) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_lib_incompativel,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                    libVersion?.let { formatarLib(it) } ?: "?",
                    "1.4 / 1.6",
                ),
            )
        }
        if (extension.store.signingKey !in
            ExtensionLoader.getSignatures(packageInfo).orEmpty()
        ) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_assinatura_diferente,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        }
        return packageInfo
    }

    private fun formatarLib(libVersion: Double): String {
        return if (libVersion % 1.0 == 0.0) {
            libVersion.toInt().toString()
        } else {
            libVersion.toString()
        }
    }

    private fun chaveInstalacao(extension: Extension.Available): String {
        return extension.store.indexUrl + "|" + extension.pkgName
    }

    private fun registrarFalha(
        downloadId: Long,
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean,
        message: String,
    ) {
        falhaInstalacao.value = ExtensionInstallFailure(
            downloadId = downloadId,
            extension = extension,
            isUpdateForPrivatelyInstalled = isUpdateForPrivatelyInstalled,
            message = message,
        )
    }

    fun clearInstallFailure() {
        falhaInstalacao.value = null
    }

    // INKVERSE pacote 257: o Android recusa atualizar por
    // cima quando a ja instalada tem assinatura de outra
    // loja ou e mais nova que a da loja, e a recusa vinha
    // sem motivo (o aviso mandava conferir a permissao de
    // instalar apps desconhecidos, que ja estava ligada).
    // Conferir antes e dizer o motivo real.
    private fun conferirConflitoInstalado(
        extension: Extension.Available,
        packageInfo: PackageInfo,
    ): String? {
""",
)
editar(
    INSTALADOR,
    """        if (assinaturasAtuais.isNotEmpty() && !assinaturasNovas.containsAll(assinaturasAtuais)) {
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
""",
    """        if (assinaturasAtuais.isNotEmpty() && !assinaturasNovas.containsAll(assinaturasAtuais)) {
            return context.stringResource(
                MR.strings.ink_extensao_outra_loja,
                extension.name,
                extension.store.name,
                extension.versionName,
            )
        }
        if (
            PackageInfoCompat.getLongVersionCode(packageInfo) <
            PackageInfoCompat.getLongVersionCode(instalado)
        ) {
            return context.stringResource(
                MR.strings.ink_extensao_versao_antiga,
                extension.name,
                extension.store.name,
                extension.versionName,
                instalado.versionName.orEmpty(),
            )
        }
""",
)
editar(
    INSTALADOR,
    "                step.value = InstallStep.Installing\n"
    "                installApk(downloadId, tmpFile, packageInfo, isUpdateForPrivatelyInstalled)\n",
    "                step.value = InstallStep.Installing\n"
    "                installApk(\n"
    "                    downloadId,\n"
    "                    tmpFile,\n"
    "                    packageInfo,\n"
    "                    extension,\n"
    "                    isUpdateForPrivatelyInstalled,\n"
    "                )\n",
)
editar(
    INSTALADOR,
    """    private fun installApk(
        downloadId: Long,
        tempFile: File,
        packageInfo: PackageInfo,
        isUpdateForPrivatelyInstalled: Boolean = false,
    ) {
        if (isUpdateForPrivatelyInstalled) {
            installApkPrivately(downloadId, tempFile, packageInfo)
            return
        }
""",
    """    private fun installApk(
        downloadId: Long,
        tempFile: File,
        packageInfo: PackageInfo,
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean = false,
    ) {
        if (isUpdateForPrivatelyInstalled) {
            installApkPrivately(
                downloadId,
                tempFile,
                packageInfo,
                extension,
                isUpdateForPrivatelyInstalled,
            )
            return
        }
""",
)
editar(
    INSTALADOR,
    """            scope.launch(Dispatchers.Main) {
                context.toast(MR.strings.ink_extensao_permitir_instalar)
                val permissao = Intent(
""",
    """            registrarFalha(
                downloadId,
                extension,
                isUpdateForPrivatelyInstalled,
                context.stringResource(
                    MR.strings.ink_extensao_permitir_instalar,
                ),
            )
            scope.launch(Dispatchers.Main) {
                val permissao = Intent(
""",
)
editar(
    INSTALADOR,
    """            BasePreferences.ExtensionInstaller.PRIVATE -> {
                installApkPrivately(downloadId, tempFile, packageInfo)
            }
""",
    """            BasePreferences.ExtensionInstaller.PRIVATE -> {
                installApkPrivately(
                    downloadId,
                    tempFile,
                    packageInfo,
                    extension,
                    isUpdateForPrivatelyInstalled,
                )
            }
""",
)
editar(
    INSTALADOR,
    """                    throw Exception(
                        context.stringResource(
                            MR.strings.ink_extensao_segundo_plano,
                        ),
                    )
""",
    """                    throw FalhaInstalacaoExtensao(
                        context.stringResource(
                            MR.strings.ink_extensao_segundo_plano,
                        ),
                    )
""",
)
editar(
    INSTALADOR,
    """    private fun installApkPrivately(downloadId: Long, tempFile: File, packageInfo: PackageInfo) {
        try {
            ExtensionLoader.installPrivateExtensionFile(context, tempFile, packageInfo)
            updateInstallStep(downloadId, InstallStep.Installed)
        } catch (e: Exception) {
            logcat(LogPriority.INFO, e) { "Failed to install extension privately" }
            updateInstallStep(downloadId, InstallStep.Error)
        }

        tempFile.delete()
    }
""",
    """    private fun installApkPrivately(
        downloadId: Long,
        tempFile: File,
        packageInfo: PackageInfo,
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean,
    ) {
        try {
            ExtensionLoader.installPrivateExtensionFile(context, tempFile, packageInfo)
            updateInstallStep(downloadId, InstallStep.Installed)
        } catch (e: Exception) {
            logcat(LogPriority.INFO, e) { "Failed to install extension privately" }
            // INKVERSE pacote 349: instalacao privada que
            // falha tambem diz o motivo e deixa tentar
            // de novo, em vez de so marcar erro.
            registrarFalha(
                downloadId,
                extension,
                isUpdateForPrivatelyInstalled,
                context.stringResource(
                    MR.strings.ink_extensao_privada_erro,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
            updateInstallStep(downloadId, InstallStep.Error)
        }

        tempFile.delete()
    }
""",
)
editar(
    INSTALADOR,
    """    fun cancelInstall(pkgName: String) {
        activeJobs.remove(pkgName)?.cancel()
        Installer.cancelInstallQueue(pkgName.hashCode().toLong())
    }
""",
    """    fun cancelInstall(extension: Extension.Available) {
        cancelarChave(chaveInstalacao(extension))
    }

    fun cancelInstall(pkgName: String) {
        activeJobs.keys
            .filter { it.endsWith("|" + pkgName) }
            .forEach { cancelarChave(it) }
    }

    private fun cancelarChave(identidade: String) {
        val downloadId = identidade.hashCode().toLong()
        activeAttempts.remove(downloadId)
        falhaInstalacao.update { falha ->
            falha?.takeUnless { it.downloadId == downloadId }
        }
        activeSteps[downloadId]?.value = InstallStep.Idle
        activeJobs.remove(identidade)?.cancel()
        Installer.cancelInstallQueue(downloadId)
    }
""",
)
editar(
    INSTALADOR,
    """    fun updateInstallStep(downloadId: Long, step: InstallStep) {
        activeSteps[downloadId]?.let { it.value = step }
    }
""",
    """    fun updateInstallStep(downloadId: Long, step: InstallStep) {
        activeSteps[downloadId]?.let { it.value = step }
        when (step) {
            InstallStep.Error -> {
                // INKVERSE pacote 349: recusa que volta do
                // instalador do Android vira o mesmo
                // dialogo com motivo e tentar de novo,
                // sem apagar o motivo especifico que ja
                // foi registrado antes.
                val tentativa = activeAttempts[downloadId]
                if (tentativa != null &&
                    falhaInstalacao.value?.downloadId != downloadId
                ) {
                    registrarFalha(
                        downloadId,
                        tentativa.extension,
                        tentativa.isUpdateForPrivatelyInstalled,
                        context.stringResource(
                            MR.strings.ink_extensao_instalador_recusou,
                        ),
                    )
                }
            }
            InstallStep.Installed, InstallStep.Idle -> {
                activeAttempts.remove(downloadId)
                falhaInstalacao.update { falha ->
                    falha?.takeUnless { it.downloadId == downloadId }
                }
            }
            else -> Unit
        }
    }
""",
)

# 5) Gerente e tela de manga: a falha
#    chega na tela, tentar de novo
#    repete a mesma listagem da mesma
#    loja e o estado separa as copias.
editar(
    GERENTE,
    "import eu.kanade.tachiyomi.extension.util.ExtensionInstallReceiver\n"
    "import eu.kanade.tachiyomi.extension.util.ExtensionInstaller\n",
    "import eu.kanade.tachiyomi.extension.util.ExtensionInstallFailure\n"
    "import eu.kanade.tachiyomi.extension.util.ExtensionInstallReceiver\n"
    "import eu.kanade.tachiyomi.extension.util.ExtensionInstaller\n",
)
editar(
    GERENTE,
    """    fun cancelInstallUpdateExtension(extension: Extension) {
        installer.cancelInstall(extension.pkgName)
    }
""",
    """    fun cancelInstallUpdateExtension(extension: Extension) {
        when (extension) {
            is Extension.Available -> installer.cancelInstall(extension)
            is Extension.Installed -> installer.cancelInstall(extension.pkgName)
        }
    }

    // INKVERSE pacote 349: falha com motivo inteiro
    // pra tela mostrar em dialogo com tentar de novo.
    val installFailure: StateFlow<ExtensionInstallFailure?>
        get() = installer.installFailure

    fun clearInstallFailure() {
        installer.clearInstallFailure()
    }

    fun retryInstall(failure: ExtensionInstallFailure): Flow<InstallStep> {
        return installer.downloadAndInstall(
            failure.extension,
            failure.isUpdateForPrivatelyInstalled,
        )
    }
""",
)
editar(
    MODELO_TELA,
    "import eu.kanade.tachiyomi.extension.model.InstallStep\n",
    "import eu.kanade.tachiyomi.extension.model.InstallStep\n"
    "import eu.kanade.tachiyomi.extension.util.ExtensionInstallFailure\n",
)
editar(
    MODELO_TELA,
    """    private fun extensionMapper(map: Map<String, InstallStep>): (Extension) -> ExtensionUiModel.Item = {
        ExtensionUiModel.Item(it, map[it.pkgName] ?: InstallStep.Idle)
    }
""",
    """    // INKVERSE pacote 349: estado por loja + pacote,
    // pra copia de outra loja nao mostrar Pendente
    // junto. A instalada acha a atualizacao dela pelo
    // pacote, qualquer que seja a loja escolhida.
    private fun chaveDownload(extension: Extension): String {
        return when (extension) {
            is Extension.Available ->
                extension.store.indexUrl + "|" + extension.pkgName
            is Extension.Installed ->
                (extension.store?.indexUrl ?: "") + "|" + extension.pkgName
        }
    }

    private fun extensionMapper(map: Map<String, InstallStep>): (Extension) -> ExtensionUiModel.Item = {
        val passo = map[chaveDownload(it)] ?: if (it is Extension.Installed) {
            map.entries.firstOrNull { entrada ->
                entrada.key.endsWith("|" + it.pkgName)
            }?.value
        } else {
            null
        }
        ExtensionUiModel.Item(it, passo ?: InstallStep.Idle)
    }
""",
)
editar(
    MODELO_TELA,
    """        basePreferences.extensionInstaller.changes(),
    ) { items, searchQuery, isRefreshing, updates, installer ->
""",
    """        basePreferences.extensionInstaller.changes(),
        extensionManager.installFailure,
    ) { items, searchQuery, isRefreshing, updates, installer, erroInstalacao ->
""",
)
editar(
    MODELO_TELA,
    "            semCatalogo = items?.second ?: false,\n",
    "            semCatalogo = items?.second ?: false,\n"
    "            erroInstalacao = erroInstalacao,\n",
)
editar(
    MODELO_TELA,
    """    private fun addDownloadState(extension: Extension, installStep: InstallStep) {
        currentDownloads.update { it + Pair(extension.pkgName, installStep) }
    }

    private fun removeDownloadState(extension: Extension) {
        currentDownloads.update { it - extension.pkgName }
    }
""",
    """    private fun addDownloadState(extension: Extension, installStep: InstallStep) {
        currentDownloads.update { it + Pair(chaveDownload(extension), installStep) }
    }

    private fun removeDownloadState(extension: Extension) {
        currentDownloads.update { it - chaveDownload(extension) }
    }

    // INKVERSE pacote 349: tentar de novo do dialogo
    // de erro repete a mesma listagem, da mesma loja.
    fun retryInstallError() {
        val falha = state.value.erroInstalacao ?: return
        extensionManager.clearInstallFailure()
        viewModelScope.launch(Dispatchers.IO) {
            extensionManager.retryInstall(falha)
                .collectToInstallUpdate(falha.extension)
        }
    }

    fun dismissInstallError() {
        extensionManager.clearInstallFailure()
    }
""",
)
editar(
    MODELO_TELA,
    """        // INKVERSE pacote 296: catalogo das lojas
        // nao carregou; a tela avisa com tentar
        // de novo em vez de so mostrar instalada.
        val semCatalogo: Boolean = false,
""",
    """        // INKVERSE pacote 296: catalogo das lojas
        // nao carregou; a tela avisa com tentar
        // de novo em vez de so mostrar instalada.
        val semCatalogo: Boolean = false,
        // INKVERSE pacote 349: falha ao instalar com
        // motivo inteiro, pro dialogo com tentar de
        // novo em vez do toast cortado.
        val erroInstalacao: ExtensionInstallFailure? = null,
""",
)

editar(
    ABA_MANGA,
    "import androidx.compose.runtime.Composable\n",
    "import androidx.compose.material3.AlertDialog\n"
    "import androidx.compose.material3.Text\n"
    "import androidx.compose.material3.TextButton\n"
    "import androidx.compose.runtime.Composable\n",
)
editar(
    ABA_MANGA,
    """    var privateExtensionToUninstall by remember { mutableStateOf<Extension.Installed?>(null) }
    var showUnsupportedDialog by remember { mutableStateOf(false) }
    val installExtension = { extension: Extension.Available ->
        if (extension.libVersion in ExtensionLoader.SUPPORTED_LIB_VERSIONS) {
            extensionsViewModel.installExtension(extension)
        } else {
            showUnsupportedDialog = true
        }
    }
""",
    """    var privateExtensionToUninstall by remember { mutableStateOf<Extension.Installed?>(null) }
    var extensaoIncompativel by remember {
        mutableStateOf<Extension.Available?>(null)
    }
    val installExtension = { extension: Extension.Available ->
        if (extension.libVersion in ExtensionLoader.SUPPORTED_LIB_VERSIONS) {
            extensionsViewModel.installExtension(extension)
        } else {
            extensaoIncompativel = extension
        }
    }
""",
)
editar(
    ABA_MANGA,
    """            if (showUnsupportedDialog) {
                UnsupportedExtensionDialog(
                    onDismissRequest = { showUnsupportedDialog = false },
                )
            }
""",
    """            extensaoIncompativel?.let { extension ->
                UnsupportedExtensionDialog(
                    extension = extension,
                    onDismissRequest = { extensaoIncompativel = null },
                )
            }

            // INKVERSE pacote 349: erro ao instalar
            // inteiro, com tentar de novo da mesma
            // loja, em vez do aviso cortado.
            state.erroInstalacao?.let { falha ->
                AlertDialog(
                    title = {
                        Text(
                            text = stringResource(
                                MR.strings.ink_extensao_instalar_erro_titulo,
                            ),
                        )
                    },
                    text = {
                        Text(
                            text = stringResource(
                                MR.strings.ink_extensao_instalar_erro_corpo,
                                falha.extension.name,
                                falha.extension.store.name,
                                falha.extension.versionName,
                                falha.message,
                            ),
                        )
                    },
                    confirmButton = {
                        TextButton(
                            onClick = extensionsViewModel::retryInstallError,
                        ) {
                            Text(
                                text = stringResource(MR.strings.action_retry),
                            )
                        }
                    },
                    dismissButton = {
                        TextButton(
                            onClick = extensionsViewModel::dismissInstallError,
                        ) {
                            Text(
                                text = stringResource(MR.strings.action_close),
                            )
                        }
                    },
                    onDismissRequest = extensionsViewModel::dismissInstallError,
                )
            }
""",
)
editar(
    TELA_MANGA,
    """@Composable
fun UnsupportedExtensionDialog(
    onDismissRequest: () -> Unit,
) {
    AlertDialog(
        title = {
            Text(text = stringResource(MR.strings.ext_unsupported))
        },
        text = {
            Text(text = stringResource(MR.strings.ext_unsupported_install_message))
        },
""",
    """@Composable
fun UnsupportedExtensionDialog(
    extension: Extension.Available? = null,
    onDismissRequest: () -> Unit,
) {
    AlertDialog(
        title = {
            Text(text = stringResource(MR.strings.ext_unsupported))
        },
        text = {
            // INKVERSE pacote 349: dizer qual extensao,
            // de qual loja, qual lib ela pede e quais o
            // app aceita, em vez da frase generica.
            Text(
                text = if (extension != null) {
                    stringResource(
                        MR.strings.ink_extensao_lib_incompativel_catalogo,
                        extension.name,
                        extension.store.name,
                        extension.versionName,
                        extension.libVersion.toString(),
                    )
                } else {
                    stringResource(MR.strings.ext_unsupported_install_message)
                },
            )
        },
""",
)
editar(
    ATIVIDADE_INSTALADOR,
    "import eu.kanade.tachiyomi.util.system.hasMiuiPackageInstaller\n"
    "import eu.kanade.tachiyomi.util.system.toast\n"
    "import logcat.LogPriority\n",
    "import eu.kanade.tachiyomi.util.system.hasMiuiPackageInstaller\n"
    "import logcat.LogPriority\n",
)
editar(
    ATIVIDADE_INSTALADOR,
    "import tachiyomi.core.common.util.system.logcat\n"
    "import tachiyomi.i18n.MR\n"
    "import kotlin.time.Duration.Companion.seconds\n",
    "import tachiyomi.core.common.util.system.logcat\n"
    "import kotlin.time.Duration.Companion.seconds\n",
)
editar(
    ATIVIDADE_INSTALADOR,
    """        try {
            startActivityForResult(installIntent, INSTALL_REQUEST_CODE)
        } catch (error: Exception) {
            // Either install package can't be found (probably bots) or there's a security exception
            // with the download manager. Nothing we can workaround.
            toast(error.message)
        }
""",
    """        try {
            startActivityForResult(installIntent, INSTALL_REQUEST_CODE)
        } catch (error: Exception) {
            // INKVERSE pacote 349: sem toast cortado; o
            // passo de erro vira dialogo com motivo e
            // tentar de novo na tela de extensoes.
            logcat(LogPriority.INFO, error) {
                "The installer could not be opened"
            }
            val downloadId = intent.extras
                ?.getLong(ExtensionInstaller.EXTRA_DOWNLOAD_ID)
            if (downloadId != null) {
                extensionManager.updateInstallStep(
                    downloadId,
                    InstallStep.Error,
                )
            }
            finish()
        }
""",
)
editar(
    ATIVIDADE_INSTALADOR,
    """            else -> {
                logcat(LogPriority.INFO) { "The installer reported a failure ($resultCode)" }
                // INKVERSE pacote 255: recusa do instalador
                // aparece na tela, nao so no log.
                toast(MR.strings.ink_extensao_instalador_recusou)
                InstallStep.Error
            }
""",
    """            else -> {
                logcat(LogPriority.INFO) { "The installer reported a failure ($resultCode)" }
                // INKVERSE pacote 349: recusa do instalador
                // vira dialogo com motivo e tentar de
                // novo, nao toast cortado.
                InstallStep.Error
            }
""",
)

# 6) Anime: mesma conferencia do APK
#    antes de abrir o instalador,
#    arquivo e estado por loja, e o
#    erro em dialogo com tentar de
#    novo. A lib aceita continua 12 a
#    17, igual ao AniZen.
editar(
    REPOS_ANIME,
    "import android.content.pm.PackageManager\n",
    "import android.content.pm.PackageInfo\n"
    "import android.content.pm.PackageManager\n",
)
editar(
    REPOS_ANIME,
    "import androidx.core.content.FileProvider\n",
    "import androidx.core.content.FileProvider\n"
    "import androidx.core.content.pm.PackageInfoCompat\n",
)
editar(
    REPOS_ANIME,
    "import org.json.JSONArray\n"
    "import org.json.JSONObject\n",
    "import org.json.JSONArray\n"
    "import org.json.JSONObject\n"
    "import tachiyomi.core.common.i18n.stringResource\n"
    "import tachiyomi.i18n.MR\n",
)
editar(
    REPOS_ANIME,
    """internal fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    require(extensao.apkUrl.startsWith("https://")) {
        "Este repositório não usa https, então não vou baixar a extensão dele."
    }
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    val arquivo = File(pasta, File(extensao.apk).name)
    val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 60000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    val codigo = conexao.responseCode
    if (codigo !in 200..299) {
        throw java.io.IOException(
            "O repositório respondeu HTTP " + codigo + " ao baixar " +
                extensao.nome + ". Tente de novo mais tarde.",
        )
    }
    if (conexao.url.protocol != "https") {
        throw java.io.IOException("O download saiu do https e foi cancelado por segurança.")
    }
    conexao.inputStream.use { entrada ->
        arquivo.outputStream().use { saida -> entrada.copyTo(saida) }
    }
    val uri = FileProvider.getUriForFile(context, context.packageName + ".provider", arquivo)
    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        clipData = ClipData.newUri(context.contentResolver, "extension", uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    context.startActivity(intent)
}
""",
    """// INKVERSE pacote 349: identidade da instalacao
// de anime por loja + pacote + endereco, pra copia
// de outra loja nao dividir estado nem arquivo.
internal fun chaveInstalacaoAnime(extensao: ExtensaoAnime): String {
    return extensao.repositorio + "|" + extensao.pacote +
        "|" + extensao.apkUrl
}

private class ErroInstalacaoAnime(message: String) :
    java.io.IOException(message)

private fun assinaturasDoPacoteAnime(info: PackageInfo): List<String> {
    val certificados = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
        val signingInfo = info.signingInfo
        when {
            signingInfo == null -> null
            signingInfo.hasMultipleSigners() ->
                signingInfo.apkContentsSigners
            else -> signingInfo.signingCertificateHistory
        }
    } else {
        @Suppress("DEPRECATION")
        info.signatures
    }
    return certificados.orEmpty().map { assinatura ->
        MessageDigest.getInstance("SHA-256")
            .digest(assinatura.toByteArray())
            .joinToString("") { byte -> "%02x".format(byte) }
    }
}

private fun libDoPacoteAnime(info: PackageInfo): Double? {
    val meta = info.applicationInfo?.metaData
    val doMeta = listOf("aniyomix.extensionLib", "tachiyomix.extensionLib")
        .firstNotNullOfOrNull { chave ->
            when (val valor = meta?.get(chave)) {
                is Number -> valor.toString().toDoubleOrNull()
                is String -> valor.toDoubleOrNull()
                else -> null
            }
        }
    return doMeta ?: info.versionName
        ?.substringBefore('.')
        ?.toDoubleOrNull()
}

// INKVERSE pacote 349: conferir o APK de anime
// antes de abrir o instalador, igual ao manga:
// arquivo legivel, pacote escolhido, ser extensao
// de anime, lib 12 a 17, assinatura da loja quando
// a loja informa, e conflito com a instalada.
private fun conferirApkAnime(
    context: Context,
    extensao: ExtensaoAnime,
    arquivo: File,
) {
    fun falhar(motivo: String): Nothing {
        arquivo.delete()
        throw ErroInstalacaoAnime(motivo)
    }
    if (!arquivo.isFile || arquivo.length() == 0L) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_arquivo_invalido,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    @Suppress("DEPRECATION")
    val bandeiras = PackageManager.GET_CONFIGURATIONS or
        PackageManager.GET_META_DATA or
        PackageManager.GET_SIGNATURES or
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            PackageManager.GET_SIGNING_CERTIFICATES
        } else {
            0
        }
    val info = context.packageManager
        .getPackageArchiveInfo(arquivo.absolutePath, bandeiras)
        ?: falhar(
            context.stringResource(
                MR.strings.ink_extensao_arquivo_invalido,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    if (info.packageName != extensao.pacote) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_pacote_diferente,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
                extensao.pacote,
                info.packageName,
            ),
        )
    }
    val ehAnime = info.reqFeatures.orEmpty()
        .any { it.name == "tachiyomi.animeextension" }
    if (!ehAnime) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_nao_e_extensao,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    val lib = libDoPacoteAnime(info)
    if (lib == null || lib < 12.0 || lib >= 18.0) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_lib_incompativel,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
                lib?.let {
                    if (it % 1.0 == 0.0) it.toInt().toString() else it.toString()
                } ?: "?",
                "12 a 17",
            ),
        )
    }
    val assinaturas = assinaturasDoPacoteAnime(info)
    val assinaturaLoja = extensao.assinaturaRepositorio
        ?.replace(":", "")
        ?.replace(" ", "")
        ?.lowercase()
        ?.takeIf { it.isNotEmpty() }
    if (assinaturaLoja != null && assinaturaLoja !in assinaturas) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_assinatura_diferente,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    val instalada = runCatching {
        context.packageManager.getPackageInfo(extensao.pacote, bandeiras)
    }.getOrNull() ?: return
    val assinaturasInstalada = assinaturasDoPacoteAnime(instalada)
    if (assinaturasInstalada.isNotEmpty() &&
        !assinaturas.containsAll(assinaturasInstalada)
    ) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_outra_loja,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    if (PackageInfoCompat.getLongVersionCode(info) <
        PackageInfoCompat.getLongVersionCode(instalada)
    ) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_versao_antiga,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
                instalada.versionName.orEmpty(),
            ),
        )
    }
}

internal fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    if (!extensao.apkUrl.startsWith("https://")) {
        throw ErroInstalacaoAnime(
            context.stringResource(
                MR.strings.ink_extensao_https_recusado,
                extensao.nome,
                extensao.repositorio,
            ),
        )
    }
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    // INKVERSE pacote 349: arquivo proprio de cada
    // loja; so o nome do APK fazia copias de lojas
    // diferentes disputarem o mesmo arquivo.
    val arquivo = File(
        pasta,
        "extension_" + extensao.pacote + "_" +
            chaveInstalacaoAnime(extensao).hashCode().toUInt() + ".apk",
    )
    try {
        val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
        conexao.connectTimeout = 15000
        conexao.readTimeout = 60000
        conexao.instanceFollowRedirects = true
        conexao.setRequestProperty("User-Agent", "INKVERSE")
        val codigo = conexao.responseCode
        if (codigo !in 200..299) {
            throw ErroInstalacaoAnime(
                context.stringResource(
                    MR.strings.ink_extensao_http_erro,
                    extensao.nome,
                    extensao.repositorio,
                    extensao.versao,
                    codigo.toString(),
                ),
            )
        }
        if (conexao.url.protocol != "https") {
            throw ErroInstalacaoAnime(
                context.stringResource(
                    MR.strings.ink_extensao_https_saiu,
                    extensao.nome,
                    extensao.repositorio,
                ),
            )
        }
        conexao.inputStream.use { entrada ->
            arquivo.outputStream().use { saida -> entrada.copyTo(saida) }
        }
    } catch (e: ErroInstalacaoAnime) {
        arquivo.delete()
        throw e
    } catch (e: java.io.IOException) {
        arquivo.delete()
        throw ErroInstalacaoAnime(
            context.stringResource(
                MR.strings.ink_extensao_rede_erro,
                extensao.nome,
                extensao.repositorio,
            ),
        )
    }
    conferirApkAnime(context, extensao, arquivo)
    val uri = FileProvider.getUriForFile(context, context.packageName + ".provider", arquivo)
    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        clipData = ClipData.newUri(context.contentResolver, "extension", uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    try {
        context.startActivity(intent)
    } catch (e: Exception) {
        throw ErroInstalacaoAnime(
            context.stringResource(
                MR.strings.ink_extensao_instalador_recusou,
            ),
        )
    }
}
""",
)

editar(
    ESTADO_ANIME,
    """private data class LeituraLoja(
    val repositorio: RepositorioAnime,
    val oculta: Boolean,
    val meta: MetaRepositorio,
    val extensoes: List<ExtensaoAnime>,
    val falha: String?,
)
""",
    """private data class LeituraLoja(
    val repositorio: RepositorioAnime,
    val oculta: Boolean,
    val meta: MetaRepositorio,
    val extensoes: List<ExtensaoAnime>,
    val falha: String?,
)

// INKVERSE pacote 349: falha ao instalar extensao
// de anime com a extensao guardada, pro dialogo
// com motivo inteiro e tentar de novo da mesma
// loja, igual ao manga.
data class ErroInstalacaoExtensaoAnime(
    val extensao: ExtensaoAnime,
    val mensagem: String,
)
""",
)
editar(
    ESTADO_ANIME,
    "    var carregando by mutableStateOf(true)\n"
    "    var erro by mutableStateOf<String?>(null)\n",
    "    var carregando by mutableStateOf(true)\n"
    "    var erro by mutableStateOf<String?>(null)\n"
    "    var erroInstalacao by\n"
    "        mutableStateOf<ErroInstalacaoExtensaoAnime?>(null)\n",
)
editar(
    ESTADO_ANIME,
    """    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        if (extensao.conflitoAssinatura) {
            erro = extensao.nome + ": a versão nova está em outra loja, com " +
                "assinatura diferente da instalada. O Android não aceita " +
                "atualizar por cima; desinstale a extensão antes e instale " +
                "de novo pela loja."
            return
        }
        baixando = baixando + extensao.pacote
        escopo.launch {
            try {
                withContext(Dispatchers.IO) { baixarEInstalar(context, extensao) }
            } catch (e: Exception) {
                erro = e.message?.takeIf { it.isNotBlank() }
                    ?: "Falha ao baixar " + extensao.nome + ". Tente de novo."
            }
            baixando = baixando - extensao.pacote
        }
    }
""",
    """    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        if (extensao.conflitoAssinatura) {
            erroInstalacao = ErroInstalacaoExtensaoAnime(
                extensao = extensao,
                mensagem = extensao.nome + " (" + extensao.repositorio +
                    ", versão " + extensao.versao + ") já está instalada " +
                    "com a assinatura de outra loja. O Android não " +
                    "aceita atualizar por cima; desinstale a atual " +
                    "antes ou atualize pela mesma loja de antes.",
            )
            return
        }
        // INKVERSE pacote 349: lib fora de 12 a 17 nem
        // baixa; o dialogo diz qual e e quais aceita.
        val partesVersao = extensao.versao.split('.')
            .mapNotNull { it.toIntOrNull() }
        val libCatalogo = when {
            partesVersao.size >= 2 && partesVersao[0] == 1 &&
                partesVersao[1] in 12..17 -> partesVersao[1].toDouble()
            partesVersao.isNotEmpty() -> partesVersao[0].toDouble()
            else -> null
        }
        if (libCatalogo != null && (libCatalogo < 12.0 || libCatalogo >= 18.0)) {
            erroInstalacao = ErroInstalacaoExtensaoAnime(
                extensao = extensao,
                mensagem = extensao.nome + " (" + extensao.repositorio +
                    ", versão " + extensao.versao + ") foi feita pra " +
                    "biblioteca de extensões " +
                    libCatalogo.toInt() + ", e o INKVERSE aceita da " +
                    "12 à 17. Atualizar o app ou esperar uma versão " +
                    "mais nova da extensão pode ajudar.",
            )
            return
        }
        erroInstalacao = null
        val chave = chaveInstalacaoAnime(extensao)
        baixando = baixando + chave
        escopo.launch {
            try {
                withContext(Dispatchers.IO) { baixarEInstalar(context, extensao) }
            } catch (e: Exception) {
                erroInstalacao = ErroInstalacaoExtensaoAnime(
                    extensao = extensao,
                    mensagem = e.message?.takeIf { it.isNotBlank() }
                        ?: "Falha ao baixar " + extensao.nome +
                        " (" + extensao.repositorio + "). Tente de novo.",
                )
            }
            baixando = baixando - chave
        }
    }
""",
)
editar(
    ABA_ANIME,
    """        when {
            estado.carregando -> {
""",
    """        // INKVERSE pacote 349: erro ao instalar
        // inteiro, com tentar de novo da mesma loja,
        // igual ao manga.
        estado.erroInstalacao?.let { falha ->
            AlertDialog(
                title = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_extensao_instalar_erro_titulo,
                        ),
                    )
                },
                text = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_extensao_instalar_erro_corpo,
                            falha.extensao.nome,
                            falha.extensao.repositorio,
                            falha.extensao.versao,
                            falha.mensagem,
                        ),
                    )
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            estado.erroInstalacao = null
                            estado.instalar(context, escopo, falha.extensao)
                        },
                    ) {
                        Text(
                            text = stringResource(MR.strings.action_retry),
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = { estado.erroInstalacao = null },
                    ) {
                        Text(
                            text = stringResource(MR.strings.action_close),
                        )
                    }
                },
                onDismissRequest = { estado.erroInstalacao = null },
            )
        }
        when {
            estado.carregando -> {
""",
)
editar(
    ABA_ANIME,
    "            extensao.pacote in estado.baixando -> {\n",
    "            chaveInstalacaoAnime(extensao) in estado.baixando -> {\n",
)

# 7) Textos nos tres idiomas: os
#    motivos antigos ganham nome, loja
#    e versao, e os novos separam cada
#    causa com a saida pra pessoa.
ATUALIZAR_TEXTOS = {
    "base": [
        (
            "ink_extensao_assinatura_diferente",
            "The extension is not signed with the %1$s store key, so it was not installed.",
            "%1$s (%2$s store, version %3$s) is not signed with that "
            "store\\'s key, so it was not installed. Try again or "
            "install it from another store.",
        ),
        (
            "ink_extensao_outra_loja",
            "This extension is already installed with another store's signature. Uninstall the current one first or install it from the same store as before (this one is %1$s).",
            "%1$s is already installed with another store\\'s "
            "signature, so the %2$s version %3$s cannot update it. "
            "Uninstall the current one first or update it from the "
            "same store as before.",
        ),
        (
            "ink_extensao_versao_antiga",
            "The store version is older than the installed one, and Android does not allow downgrading.",
            "The %2$s version of %1$s is %3$s, older than the "
            "installed %4$s, and Android does not allow "
            "downgrading. Install a newer version or uninstall "
            "the current one first.",
        ),
        (
            "ink_extensao_pacote_diferente",
            "The downloaded file is not the chosen extension, so it was not installed.",
            "The file served by %2$s for %1$s version %3$s is a "
            "different extension: expected package %4$s, but the "
            "file is %5$s. It was not installed. Try again, "
            "refresh the store catalog, or install it from "
            "another store.",
        ),
    ],
    "pt-rBR": [
        (
            "ink_extensao_assinatura_diferente",
            "A extensão não é assinada com a chave da loja %1$s, então não foi instalada.",
            "%1$s (loja %2$s, versão %3$s) não é assinada com a "
            "chave dessa loja, então não foi instalada. Tente de "
            "novo ou instale por outra loja.",
        ),
        (
            "ink_extensao_outra_loja",
            "Esta extensão já está instalada com a assinatura de outra loja. Desinstale a atual antes ou instale pela mesma loja de antes (esta é a %1$s).",
            "%1$s já está instalada com a assinatura de outra "
            "loja, então a versão %3$s da %2$s não atualiza por "
            "cima. Desinstale a atual antes ou atualize pela "
            "mesma loja de antes.",
        ),
        (
            "ink_extensao_versao_antiga",
            "A versão da loja é mais antiga que a já instalada, e o Android não deixa voltar versão.",
            "A versão da %2$s de %1$s é a %3$s, mais antiga que "
            "a instalada %4$s, e o Android não deixa voltar "
            "versão. Instale uma versão mais nova ou desinstale "
            "a atual antes.",
        ),
        (
            "ink_extensao_pacote_diferente",
            "O arquivo baixado não é a extensão escolhida, então não foi instalado.",
            "O arquivo que a %2$s serviu pra %1$s versão %3$s é "
            "outra extensão: o esperado era o pacote %4$s, mas o "
            "arquivo é %5$s. Ele não foi instalado. Tente de "
            "novo, atualize o catálogo da loja ou instale por "
            "outra loja.",
        ),
    ],
    "pt": [
        (
            "ink_extensao_assinatura_diferente",
            "A extensão não é assinada com a chave da loja %1$s, então não foi instalada.",
            "%1$s (loja %2$s, versão %3$s) não é assinada com a "
            "chave dessa loja, então não foi instalada. Tente "
            "novamente ou instale por outra loja.",
        ),
        (
            "ink_extensao_outra_loja",
            "Esta extensão já está instalada com a assinatura de outra loja. Desinstale a atual antes ou instale pela mesma loja de antes (esta é a %1$s).",
            "%1$s já está instalada com a assinatura de outra "
            "loja, então a versão %3$s da %2$s não atualiza por "
            "cima. Desinstale a atual antes ou atualize pela "
            "mesma loja de antes.",
        ),
        (
            "ink_extensao_versao_antiga",
            "A versão da loja é mais antiga que a já instalada, e o Android não deixa voltar versão.",
            "A versão da %2$s de %1$s é a %3$s, mais antiga que "
            "a instalada %4$s, e o Android não deixa voltar "
            "versão. Instale uma versão mais nova ou desinstale "
            "a atual antes.",
        ),
        (
            "ink_extensao_pacote_diferente",
            "O arquivo baixado não é a extensão escolhida, então não foi instalado.",
            "O arquivo que a %2$s serviu para %1$s versão %3$s é "
            "outra extensão: o esperado era o pacote %4$s, mas o "
            "arquivo é %5$s. Ele não foi instalado. Tente "
            "novamente, atualize o catálogo da loja ou instale "
            "por outra loja.",
        ),
    ],
}
for idioma, textos in ATUALIZAR_TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    for nome, antigo, novo in textos:
        editar(
            caminho,
            '    <string name="' + nome + '">' + antigo + "</string>\n",
            '    <string name="' + nome + '">' + novo + "</string>\n",
        )

TEXTOS_NOVOS = {
    "base": [
        ("ink_extensao_instalar_erro_titulo", "Could not install the extension"),
        (
            "ink_extensao_instalar_erro_corpo",
            "%1$s\\nStore: %2$s\\nVersion: %3$s\\n\\n%4$s",
        ),
        (
            "ink_extensao_arquivo_invalido",
            "The file served by %2$s for %1$s version %3$s could "
            "not be read as an extension package. It may have "
            "come incomplete or changed in the store. It was not "
            "installed; try again or install it from another store.",
        ),
        (
            "ink_extensao_nao_e_extensao",
            "The file served by %2$s for %1$s version %3$s is not "
            "an extension for this app, so it was not installed. "
            "Try again or install it from another store.",
        ),
        (
            "ink_extensao_lib_incompativel",
            "%1$s (%2$s store, version %3$s) was built for "
            "extension library %4$s, and INKVERSE accepts %5$s. "
            "Updating the app or waiting for a newer version of "
            "the extension may help.",
        ),
        (
            "ink_extensao_lib_incompativel_catalogo",
            "%1$s (%2$s store, version %3$s) was built for "
            "extension library %4$s, and INKVERSE accepts 1.4 "
            "and 1.6. Updating the app or waiting for a newer "
            "version of the extension may help.",
        ),
        (
            "ink_extensao_http_erro",
            "The %2$s store answered HTTP %4$s while downloading "
            "%1$s version %3$s, so nothing was installed. Try "
            "again later or install it from another store.",
        ),
        (
            "ink_extensao_rede_erro",
            "The download of %1$s from %2$s did not finish. Check "
            "your connection and try again.",
        ),
        (
            "ink_extensao_https_recusado",
            "The download address for %1$s in %2$s is not https, "
            "so it was refused for safety. Use an https "
            "extension store.",
        ),
        (
            "ink_extensao_https_saiu",
            "The download of %1$s from %2$s left https and was "
            "cancelled for safety. Nothing was installed.",
        ),
        (
            "ink_extensao_privada_erro",
            "%1$s (%2$s store, version %3$s) could not be "
            "installed privately. It may be older than the "
            "installed one or signed with another key. Try "
            "again or uninstall the current one first.",
        ),
    ],
    "pt-rBR": [
        ("ink_extensao_instalar_erro_titulo", "Não deu pra instalar a extensão"),
        (
            "ink_extensao_instalar_erro_corpo",
            "%1$s\\nLoja: %2$s\\nVersão: %3$s\\n\\n%4$s",
        ),
        (
            "ink_extensao_arquivo_invalido",
            "O arquivo que a %2$s serviu pra %1$s versão %3$s não "
            "pôde ser lido como pacote de extensão. Ele pode ter "
            "vindo incompleto ou mudado na loja. Não foi "
            "instalado; tente de novo ou instale por outra loja.",
        ),
        (
            "ink_extensao_nao_e_extensao",
            "O arquivo que a %2$s serviu pra %1$s versão %3$s não "
            "é uma extensão deste app, então não foi instalado. "
            "Tente de novo ou instale por outra loja.",
        ),
        (
            "ink_extensao_lib_incompativel",
            "%1$s (loja %2$s, versão %3$s) foi feita pra "
            "biblioteca de extensões %4$s, e o INKVERSE aceita "
            "%5$s. Atualizar o app ou esperar uma versão mais "
            "nova da extensão pode ajudar.",
        ),
        (
            "ink_extensao_lib_incompativel_catalogo",
            "%1$s (loja %2$s, versão %3$s) foi feita pra "
            "biblioteca de extensões %4$s, e o INKVERSE aceita "
            "1.4 e 1.6. Atualizar o app ou esperar uma versão "
            "mais nova da extensão pode ajudar.",
        ),
        (
            "ink_extensao_http_erro",
            "A loja %2$s respondeu HTTP %4$s ao baixar %1$s "
            "versão %3$s, então nada foi instalado. Tente de "
            "novo mais tarde ou instale por outra loja.",
        ),
        (
            "ink_extensao_rede_erro",
            "O download de %1$s da %2$s não terminou. Confira a "
            "internet e tente de novo.",
        ),
        (
            "ink_extensao_https_recusado",
            "O endereço de download de %1$s na %2$s não é https, "
            "então foi recusado por segurança. Use uma loja de "
            "extensões https.",
        ),
        (
            "ink_extensao_https_saiu",
            "O download de %1$s da %2$s saiu do https e foi "
            "cancelado por segurança. Nada foi instalado.",
        ),
        (
            "ink_extensao_privada_erro",
            "%1$s (loja %2$s, versão %3$s) não pôde ser "
            "instalada de forma privada. Ela pode ser mais "
            "antiga que a instalada ou assinada com outra "
            "chave. Tente de novo ou desinstale a atual antes.",
        ),
    ],
    "pt": [
        ("ink_extensao_instalar_erro_titulo", "Não foi possível instalar a extensão"),
        (
            "ink_extensao_instalar_erro_corpo",
            "%1$s\\nLoja: %2$s\\nVersão: %3$s\\n\\n%4$s",
        ),
        (
            "ink_extensao_arquivo_invalido",
            "O arquivo que a %2$s serviu para %1$s versão %3$s "
            "não pôde ser lido como pacote de extensão. Ele pode "
            "ter vindo incompleto ou mudado na loja. Não foi "
            "instalado; tente novamente ou instale por outra loja.",
        ),
        (
            "ink_extensao_nao_e_extensao",
            "O arquivo que a %2$s serviu para %1$s versão %3$s "
            "não é uma extensão deste app, então não foi "
            "instalado. Tente novamente ou instale por outra loja.",
        ),
        (
            "ink_extensao_lib_incompativel",
            "%1$s (loja %2$s, versão %3$s) foi feita para a "
            "biblioteca de extensões %4$s, e o INKVERSE aceita "
            "%5$s. Atualizar o app ou esperar uma versão mais "
            "nova da extensão pode ajudar.",
        ),
        (
            "ink_extensao_lib_incompativel_catalogo",
            "%1$s (loja %2$s, versão %3$s) foi feita para a "
            "biblioteca de extensões %4$s, e o INKVERSE aceita "
            "1.4 e 1.6. Atualizar o app ou esperar uma versão "
            "mais nova da extensão pode ajudar.",
        ),
        (
            "ink_extensao_http_erro",
            "A loja %2$s respondeu HTTP %4$s ao baixar %1$s "
            "versão %3$s, então nada foi instalado. Tente "
            "novamente mais tarde ou instale por outra loja.",
        ),
        (
            "ink_extensao_rede_erro",
            "O download de %1$s da %2$s não terminou. Verifique "
            "a internet e tente novamente.",
        ),
        (
            "ink_extensao_https_recusado",
            "O endereço de download de %1$s na %2$s não é https, "
            "então foi recusado por segurança. Use uma loja de "
            "extensões https.",
        ),
        (
            "ink_extensao_https_saiu",
            "O download de %1$s da %2$s saiu do https e foi "
            "cancelado por segurança. Nada foi instalado.",
        ),
        (
            "ink_extensao_privada_erro",
            "%1$s (loja %2$s, versão %3$s) não pôde ser "
            "instalada de forma privada. Ela pode ser mais "
            "antiga que a instalada ou assinada com outra "
            "chave. Tente novamente ou desinstale a atual antes.",
        ),
    ],
}
ANCORAS_TEXTO = {
    "base": '    <string name="ink_extensao_segundo_plano">Android did not allow starting the installation in the background. Open INKVERSE and tap the extension again.</string>\n',
    "pt-rBR": '    <string name="ink_extensao_segundo_plano">O Android não deixou começar a instalação em segundo plano. Abra o INKVERSE e toque na extensão de novo.</string>\n',
    "pt": '    <string name="ink_extensao_segundo_plano">O Android não deixou começar a instalação em segundo plano. Abra o INKVERSE e toque na extensão de novo.</string>\n',
}
for idioma, textos in TEXTOS_NOVOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    ancora = ANCORAS_TEXTO[idioma]
    for nome, valor in textos:
        linha = (
            '    <string name="' + nome + '">' + valor + "</string>\n"
        )
        editar(caminho, ancora, ancora + linha)
        ancora = linha

# 8) Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-EXTENSOES-ERRO-COMPATIBILIDADE-349.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 349 - Erro ao instalar extensao\n"
        "\n"
        "Prints dele de 2027-01-02: duas copias da mesma\n"
        "extensao, de lojas diferentes, as duas Pendente\n"
        "e o aviso cortado de que o arquivo baixado nao\n"
        "era a extensao escolhida; depois o dialogo de\n"
        "extensao nao compativel numa extensao que no\n"
        "Mihon dele le certinho.\n"
        "\n"
        "Causas: a identidade da instalacao era so o\n"
        "pacote nos dois lados, entao copias de lojas\n"
        "diferentes dividiam estado, arquivo temporario\n"
        "e id do instalador; o motivo saia num toast que\n"
        "corta o texto e nao tem tentar de novo, com\n"
        "arquivo ilegivel e assinatura errada na mesma\n"
        "frase e pacote diferente sem dizer esperado nem\n"
        "achado; no anime nao havia conferencia do APK\n"
        "antes do instalador. E a biblioteca de\n"
        "extensoes de manga tinha herdado o corte do\n"
        "Mihon atual, so lib 1.6, recusando a lib 1.4\n"
        "que o Mihon dele ainda le.\n"
        "\n"
        "Entrou: identidade por loja + pacote no manga\n"
        "e loja + pacote + endereco no anime, com\n"
        "arquivo temporario proprio de cada copia;\n"
        "conferencia do APK baixado nos dois lados\n"
        "separando arquivo invalido, pacote diferente\n"
        "com esperado e achado, nao ser extensao, lib\n"
        "incompativel, assinatura da loja, outra loja\n"
        "ja instalada e versao antiga, alem de HTTP com\n"
        "codigo, rede e https recusado; erro inteiro em\n"
        "dialogo com nome, loja, versao, motivo, Tentar\n"
        "de novo da mesma loja e Fechar, inclusive na\n"
        "recusa que volta do instalador do Android e na\n"
        "instalacao privada; lib de manga 1.4 e 1.6 de\n"
        "volta, com leitura robusta do metadata e do\n"
        "catalogo, e lib de anime 12 a 17 conferida\n"
        "tambem na instalacao. AniZen conferido\n"
        "(Apache 2.0, credito): la o erro e so o icone\n"
        "de tentar de novo, sem motivo. Https,\n"
        "assinatura, FileProvider e confirmacao do\n"
        "Android continuam como estavam.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 349" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 349\n"
        "- Erro ao instalar extensao claro, com tentar\n"
        "  de novo, e compatibilidade igual a do Mihon\n"
        "  dele, dos prints de 2027-01-02. A identidade\n"
        "  da instalacao era so o pacote: duas copias\n"
        "  da mesma extensao, de lojas diferentes,\n"
        "  dividiam estado, arquivo e id, as duas\n"
        "  Pendente e uma cancelando a outra. Agora e\n"
        "  loja + pacote no manga e loja + pacote +\n"
        "  endereco no anime. O motivo saia num toast\n"
        "  cortado, com arquivo ilegivel e assinatura\n"
        "  errada na mesma frase; agora o APK baixado\n"
        "  e conferido nos dois lados separando cada\n"
        "  causa, com nome, loja, versao, esperado e\n"
        "  achado, HTTP com codigo e rede, e o erro\n"
        "  aparece inteiro em dialogo com Tentar de\n"
        "  novo da mesma loja e Fechar, tambem na\n"
        "  recusa do instalador do Android. A lib de\n"
        "  manga 1.4 voltou junto da 1.6, igual ao\n"
        "  Mihon que le essas extensoes, com leitura\n"
        "  robusta do metadata e do catalogo; a de\n"
        "  anime segue 12 a 17, conferida tambem na\n"
        "  instalacao. AniZen conferido (Apache 2.0,\n"
        "  credito). Https, assinatura e confirmacao\n"
        "  do Android sem afrouxar.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Extensão antiga que o Mihon lê voltou a instalar"
if guarda not in texto:
    item = (
        "- " + guarda + " no INKVERSE, e erro ao instalar "
        "extensão agora aparece inteiro, com o motivo de "
        "verdade e botão de tentar de novo, nos mangás e "
        "nos animes. Cópia da mesma extensão em outra loja "
        "não fica mais Pendente junto nem cancela a outra.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Older extensions that Mihon reads install again" not in texto:
    item = (
        "- Older extensions that Mihon reads install again "
        "in INKVERSE, and an extension install error now "
        "shows in full, with the real reason and a retry "
        "button, for manga and anime. A copy of the same "
        "extension in another store no longer stays Pending "
        "alongside it or cancels it.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 349 aplicado.")
