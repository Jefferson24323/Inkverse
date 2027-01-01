# Pacote 260 - servico em primeiro plano recusado
# pelo Android nao derruba a tarefa em segundo plano.
# Log dele via Copilot (2027-01-01, Xiaomi Android
# 16): ForegroundServiceStartNotAllowedException no
# EHentaiUpdateWorker (mAllowStartForeground false),
# via WorkManager/SystemForegroundService, sem falha
# fatal; aviso separado de extensao nao confiavel.
# Conferencia no main: nao existe EHentaiUpdateWorker
# no codigo do INKVERSE - o nome vem de fora do app
# (extensao), e codigo de extensao nao se corrige
# daqui. Os workers do app (biblioteca, download de
# manga e de anime, backup criar/restaurar) ja passam
# por setForegroundSafely, que capturava
# IllegalStateException (a excecao do Android 12+ e
# subclasse dela) e seguia sem foreground. O que
# faltava: rodada periodica com o app fechado ainda
# tentava subir o servico, o Android recusava e o
# erro ia pro log como ERROR; e o instalador de
# extensao (startForegroundService direto) recusado
# virava mensagem crua da excecao na tela.
# Agora: processo em segundo plano de verdade
# (importancia de servico/cache) nem tenta o
# foreground no Android 12+ - a tarefa continua sem
# a notificacao de progresso, com aviso WARN no log;
# processo visivel/perceptivel continua tentando, e
# recusa continua capturada do mesmo jeito. Instalador
# recusado mostra motivo claro em portugues. Aviso
# "isn't trusted" e protecao esperada do loader de
# manga (assinatura fora das lojas cadastradas nao
# carrega ate a pessoa confiar na tela de Extensoes);
# loader de anime nao tem essa trava. Registrado no
# doc, nenhuma protecao afrouxada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 259" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 259 ainda nao aplicado; abortando sem escrever.")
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


WORK = (
    "app/src/main/java/eu/kanade/tachiyomi/util/"
    "system/WorkManagerExtensions.kt"
)
INSTALADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/extension/"
    "util/ExtensionInstaller.kt"
)
STRINGS_BASE = "i18n/src/commonMain/moko-resources/base/strings.xml"
STRINGS_PTBR = "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml"
STRINGS_PT = "i18n/src/commonMain/moko-resources/pt/strings.xml"

# 1) Imports do WorkManagerExtensions.
editar(
    WORK,
    """import android.content.Context
import androidx.work.CoroutineWorker
""",
    """import android.app.ActivityManager
import android.content.Context
import android.os.Build
import androidx.work.CoroutineWorker
""",
)
editar(
    WORK,
    """import kotlinx.coroutines.delay
""",
    """import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
""",
)

# 2) setForegroundSafely: em segundo plano de verdade
# nem tenta (Android 12+ recusa e suja o log); recusa
# continua capturada e a tarefa segue sem a
# notificacao de progresso. Cancelamento relanca.
editar(
    WORK,
    """suspend fun CoroutineWorker.setForegroundSafely() {
    try {
        setForeground(getForegroundInfo())
        delay(0.5.seconds)
    } catch (e: IllegalStateException) {
        logcat(LogPriority.ERROR, e) { "Not allowed to set foreground job" }
    }
}
""",
    """suspend fun CoroutineWorker.setForegroundSafely() {
    // INKVERSE pacote 260: rodada periodica com o app
    // fechado (atualizacao automatica, backup) roda em
    // processo de segundo plano, e o Android 12+ recusa
    // subir servico em primeiro plano dai
    // (ForegroundServiceStartNotAllowedException, log
    // dele de 2027-01-01 no Xiaomi). Nesse caso nem
    // tenta: a tarefa continua igual, so sem a
    // notificacao de progresso. Processo visivel ou
    // perceptivel (app aberto, download comecado na
    // tela) continua tentando como antes.
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
        processoEmSegundoPlano()
    ) {
        logcat(LogPriority.WARN) {
            "Foreground nao permitido em segundo plano; " +
                "seguindo sem notificacao de progresso"
        }
        return
    }
    try {
        setForeground(getForegroundInfo())
        delay(0.5.seconds)
    } catch (e: CancellationException) {
        throw e
    } catch (e: IllegalStateException) {
        // Inclui ForegroundServiceStartNotAllowedException
        // do Android 12+, que e subclasse desta: recusa
        // nao falha a tarefa, so fica sem foreground.
        logcat(LogPriority.WARN) {
            "Foreground recusado pelo Android; " +
                "seguindo sem notificacao de progresso"
        }
    }
}

// Importancia de servico/cache = processo so existe
// pelo trabalho em segundo plano, sem tela nem
// servico perceptivel segurando o app.
private fun processoEmSegundoPlano(): Boolean {
    val estado = ActivityManager.RunningAppProcessInfo()
    ActivityManager.getMyMemoryState(estado)
    return estado.importance >=
        ActivityManager.RunningAppProcessInfo.IMPORTANCE_SERVICE
}
""",
)

# 3) Instalador de extensao: startForegroundService
# recusado vira motivo claro na tela (o catch de quem
# chama ja mostra a mensagem e marca o erro), em vez
# da mensagem crua da excecao do Android.
editar(
    INSTALADOR,
    """                val intent = ExtensionInstallService.getIntent(
                    context,
                    downloadId,
                    tempFile.getUriCompat(context),
                    installer,
                )
                ContextCompat.startForegroundService(context, intent)
""",
    """                val intent = ExtensionInstallService.getIntent(
                    context,
                    downloadId,
                    tempFile.getUriCompat(context),
                    installer,
                )
                try {
                    ContextCompat.startForegroundService(context, intent)
                } catch (e: IllegalStateException) {
                    // INKVERSE pacote 260: Android 12+ recusa
                    // servico em primeiro plano com o app em
                    // segundo plano. Motivo claro na tela em
                    // vez da mensagem crua da excecao.
                    logcat(LogPriority.WARN, e) {
                        "Foreground recusado ao instalar extensao"
                    }
                    throw Exception(
                        context.stringResource(
                            MR.strings.ink_extensao_segundo_plano,
                        ),
                    )
                }
""",
)

# 4) Texto novo nos tres idiomas.
editar(
    STRINGS_BASE,
    """    <string name="ink_extensao_instalador_recusou">The Android installer refused the extension. If it is already installed from another store, uninstall it first or update it from the same store.</string>
""",
    """    <string name="ink_extensao_instalador_recusou">The Android installer refused the extension. If it is already installed from another store, uninstall it first or update it from the same store.</string>
    <string name="ink_extensao_segundo_plano">Android did not allow starting the installation in the background. Open INKVERSE and tap the extension again.</string>
""",
)
editar(
    STRINGS_PTBR,
    """    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou a extensão. Se ela já estiver instalada de outra loja, desinstale antes ou atualize pela mesma loja.</string>
""",
    """    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou a extensão. Se ela já estiver instalada de outra loja, desinstale antes ou atualize pela mesma loja.</string>
    <string name="ink_extensao_segundo_plano">O Android não deixou começar a instalação em segundo plano. Abra o INKVERSE e toque na extensão de novo.</string>
""",
)
editar(
    STRINGS_PT,
    """    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou a extensão. Se ela já estiver instalada de outra loja, desinstale antes ou atualize pela mesma loja.</string>
""",
    """    <string name="ink_extensao_instalador_recusou">O instalador do Android recusou a extensão. Se ela já estiver instalada de outra loja, desinstale antes ou atualize pela mesma loja.</string>
    <string name="ink_extensao_segundo_plano">O Android não deixou começar a instalação em segundo plano. Abra o INKVERSE e toque na extensão de novo.</string>
""",
)

# 5) Doc, CHANGELOG e NOVIDADES com guarda.
novo_arquivo(
    "docs/architecture/INKVERSE-FOREGROUND-SEGUNDO-PLANO-260.md",
    """# INKVERSE pacote 260 - foreground recusado em segundo plano

Log do Jefferson via Copilot (2027-01-01, Xiaomi
Android 16): ForegroundServiceStartNotAllowedException
no EHentaiUpdateWorker, via WorkManager e
SystemForegroundService, sem falha fatal do app.
Aviso separado de extensao nao confiavel.

## O que foi conferido

- Nao existe EHentaiUpdateWorker no codigo do
  INKVERSE: o nome vem de fora do app (extensao).
  Codigo de extensao nao se corrige daqui; atualizar
  a extensao e o caminho dela. O que o app controla
  foi endurecido abaixo.
- Workers do app com foreground: atualizacao da
  biblioteca, download de manga, download de anime,
  backup criar e restaurar. Todos ja passavam por
  setForegroundSafely, que capturava
  IllegalStateException (a excecao do Android 12+ e
  subclasse) e seguia sem foreground. Nenhum usa
  expedited. O worker automatico de anime nao pede
  foreground.
- O que faltava: rodada periodica com o app fechado
  ainda tentava subir o servico, o Android recusava
  e o erro ia pro log como ERROR; e o instalador de
  extensao chamava startForegroundService direto,
  com a recusa virando mensagem crua na tela.
- Aviso "isn't trusted": protecao esperada do
  ExtensionLoader de manga. Assinatura fora das
  lojas cadastradas nao carrega ate a pessoa confiar
  na tela de Extensoes (dialogo de confianca) ou a
  loja dona ser cadastrada. Nao e bloqueio indevido
  e nao tem relacao com o erro do servico. O loader
  de anime nao tem essa trava. Nenhuma protecao foi
  afrouxada.

## O que mudou

- setForegroundSafely: no Android 12+, processo em
  segundo plano de verdade (importancia de servico
  ou cache) nem tenta o foreground; a tarefa
  continua igual, so sem a notificacao de
  progresso, com aviso WARN no log. Processo
  visivel/perceptivel continua tentando, recusa
  continua capturada e cancelamento relanca.
- Instalador de extensao: recusa do
  startForegroundService vira motivo claro na tela
  (abrir o INKVERSE e tocar de novo), texto novo
  nos tres idiomas.

Sem migracao, nada apagado. Validacao: Aplicar
pacote verde + Montar + aparelho (atualizacao
automatica com o app fechado rodando sem erro no
log, download com o app aberto com notificacao de
progresso igual).
""",
)

editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 260",
    "## INKVERSE pacote 259\n",
    """## INKVERSE pacote 260

Servico em primeiro plano recusado pelo Android nao
derruba tarefa em segundo plano (log dele via
Copilot de 2027-01-01, Xiaomi Android 16:
ForegroundServiceStartNotAllowedException no
EHentaiUpdateWorker, sem falha fatal). Conferencia:
esse worker nao existe no codigo do INKVERSE (vem
de extensao, nao se corrige daqui); os workers do
app ja passavam por setForegroundSafely capturando
IllegalStateException. Agora processo em segundo
plano de verdade nem tenta o foreground no Android
12+ e a tarefa continua sem notificacao de
progresso; instalador de extensao recusado mostra
motivo claro. Aviso de extensao nao confiavel e
protecao esperada do loader de manga, registrado
no doc sem afrouxar nada. Texto novo nos tres
idiomas, doc novo
INKVERSE-FOREGROUND-SEGUNDO-PLANO-260.md,
NOVIDADES anotado pt+en. Sem migracao.

## INKVERSE pacote 259
""",
)

editar_com_guarda(
    "NOVIDADES.md",
    "Atualizações e backups em segundo plano",
    "## Português\n",
    """## Português

- Atualizações e backups em segundo plano continuam
  rodando mesmo quando o Android não deixa mostrar a
  notificação de progresso com o app fechado, sem
  erro no caminho.

""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "Background updates and backups keep running",
    "## English\n",
    """## English

- Background updates and backups keep running even
  when Android does not allow the progress
  notification with the app closed, without errors
  along the way.

""",
)

print("Pacote 260 aplicado.")
