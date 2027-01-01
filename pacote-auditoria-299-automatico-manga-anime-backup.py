# INKVERSE pacote 299 - atualizacao automatica e backup
# funcionando nos dois lados (manga e anime).
# Causa: ao abrir o app, so o anime garantia o
# agendamento (KEEP). Manga e backup so agendavam na
# migracao, ao mudar a opcao ou ao restaurar; se o
# Android/OEM apagava o trabalho periodico, ficava
# ligado na tela e nunca rodava. E rodada atrasada
# (celular desligado, restricao) esperava o proximo
# ciclo inteiro. O worker de anime tambem nao subia
# pra primeiro plano, entao o Android podia matar a
# rodada no meio.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if "## INKVERSE pacote 298" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 298 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo, guarda):
    arquivo = raiz / caminho
    texto = arquivo.read_text(encoding="utf-8")
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica em {caminho}: {antigo[:60]!r}")
        sys.exit(1)
    arquivo.write_text(texto.replace(antigo, novo), encoding="utf-8")


LIB = "app/src/main/java/eu/kanade/tachiyomi/data/library/LibraryUpdateWorker.kt"
editar(
    LIB,
    """        fun setupTask(
            context: Context,
            prefInterval: Int? = null,
        ) {""",
    """        fun setupTask(
            context: Context,
            prefInterval: Int? = null,
            politica: ExistingPeriodicWorkPolicy =
                ExistingPeriodicWorkPolicy.UPDATE,
        ) {""",
    "politica: ExistingPeriodicWorkPolicy =\n                ExistingPeriodicWorkPolicy.UPDATE,\n        ) {\n            val preferences = context.appGraph.libraryPreferences",
)
editar(
    LIB,
    """                context.workManager.enqueueUniquePeriodicWork(
                    WORK_NAME_AUTO,
                    ExistingPeriodicWorkPolicy.UPDATE,
                    request,
                )""",
    """                context.workManager.enqueueUniquePeriodicWork(
                    WORK_NAME_AUTO,
                    politica,
                    request,
                )

                // INKVERSE pacote 299: rodada atrasada nao
                // espera o proximo ciclo. Se a ultima
                // atualizacao passou do intervalo (ou nunca
                // houve), entra uma rodada agora, com as
                // mesmas restricoes; KEEP evita duplicar.
                val ultima = preferences.lastUpdatedTimestamp.get()
                val atrasada = ultima == 0L ||
                    System.currentTimeMillis() - ultima >
                    interval.toLong() * 60 * 60 * 1000L
                if (atrasada) {
                    val agora = OneTimeWorkRequestBuilder<LibraryUpdateWorker>()
                        .addTag(TAG)
                        .addTag(WORK_NAME_AUTO)
                        .setConstraints(constraints)
                        .setBackoffCriteria(
                            BackoffPolicy.LINEAR,
                            10,
                            TimeUnit.MINUTES,
                        )
                        .build()
                    context.workManager.enqueueUniqueWork(
                        "$WORK_NAME_AUTO:atrasada",
                        ExistingWorkPolicy.KEEP,
                        agora,
                    )
                }""",
    "INKVERSE pacote 299: rodada atrasada nao",
)

BKP = "app/src/main/java/eu/kanade/tachiyomi/data/backup/create/BackupCreateWorker.kt"
editar(
    BKP,
    "        fun setupTask(context: Context, prefInterval: Int? = null) {",
    """        fun setupTask(
            context: Context,
            prefInterval: Int? = null,
            politica: ExistingPeriodicWorkPolicy =
                ExistingPeriodicWorkPolicy.UPDATE,
        ) {""",
    "politica: ExistingPeriodicWorkPolicy =\n                ExistingPeriodicWorkPolicy.UPDATE,\n        ) {\n            val backupPreferences",
)
editar(
    BKP,
    "                context.workManager.enqueueUniquePeriodicWork(TAG_AUTO, ExistingPeriodicWorkPolicy.UPDATE, request)",
    "                context.workManager.enqueueUniquePeriodicWork(TAG_AUTO, politica, request)",
    "enqueueUniquePeriodicWork(TAG_AUTO, politica, request)",
)
editar(
    BKP,
    """                // INKVERSE: se nunca houve backup automatico, faz o primeiro
                // agora em vez de esperar o ciclo inteiro.
                if (backupPreferences.lastAutoBackupTimestamp.get() == 0L) {""",
    """                // INKVERSE: se nunca houve backup automatico, faz o primeiro
                // agora em vez de esperar o ciclo inteiro. Pacote 299:
                // o mesmo vale pra rodada atrasada alem do intervalo.
                val ultimoBackup = backupPreferences.lastAutoBackupTimestamp.get()
                val backupAtrasado = ultimoBackup == 0L ||
                    System.currentTimeMillis() - ultimoBackup >
                    interval.toLong() * 60 * 60 * 1000L
                if (backupAtrasado) {""",
    "val backupAtrasado = ultimoBackup == 0L",
)

APP = "app/src/main/java/eu/kanade/tachiyomi/App.kt"
editar(
    APP,
    "import eu.kanade.tachiyomi.data.cache.CoverCache\n",
    "import eu.kanade.tachiyomi.data.backup.create.BackupCreateWorker\n"
    "import eu.kanade.tachiyomi.data.cache.CoverCache\n",
    "import eu.kanade.tachiyomi.data.backup.create.BackupCreateWorker",
)
editar(
    APP,
    "import eu.kanade.tachiyomi.data.notification.Notifications\n",
    "import eu.kanade.tachiyomi.data.library.LibraryUpdateWorker\n"
    "import eu.kanade.tachiyomi.data.notification.Notifications\n",
    "import eu.kanade.tachiyomi.data.library.LibraryUpdateWorker",
)
editar(
    APP,
    "import androidx.preference.PreferenceManager\n",
    "import androidx.preference.PreferenceManager\n"
    "import androidx.work.ExistingPeriodicWorkPolicy\n",
    "import androidx.work.ExistingPeriodicWorkPolicy",
)
editar(
    APP,
    """        // INKVERSE (auditoria 33): se a atualizacao automatica
        // de animes estiver ligada, garante o agendamento ao
        // abrir o app, sem reiniciar o intervalo.
        AnimeAtualizacaoAutomatica.garantirAgendamento(this)""",
    """        // INKVERSE (auditoria 33): se a atualizacao automatica
        // de animes estiver ligada, garante o agendamento ao
        // abrir o app, sem reiniciar o intervalo.
        AnimeAtualizacaoAutomatica.garantirAgendamento(this)

        // INKVERSE pacote 299: o mesmo pros mangas e pro
        // backup automatico. Antes so agendavam na migracao,
        // ao mudar a opcao ou ao restaurar; se o Android
        // apagava o trabalho, ficava ligado e nunca rodava.
        // KEEP mantem o relogio de quem ja existe e a rodada
        // atrasada entra na hora. Nada liga sozinho: intervalo
        // desligado continua cancelando o trabalho.
        runCatching {
            LibraryUpdateWorker.setupTask(
                this,
                politica = ExistingPeriodicWorkPolicy.KEEP,
            )
        }
        runCatching {
            BackupCreateWorker.setupTask(
                this,
                politica = ExistingPeriodicWorkPolicy.KEEP,
            )
        }""",
    "INKVERSE pacote 299: o mesmo pros mangas",
)

ANI = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacaoAutomatica.kt"
editar(
    ANI,
    "import android.content.SharedPreferences\n",
    "import android.content.SharedPreferences\n"
    "import android.content.pm.ServiceInfo\n",
    "import android.content.pm.ServiceInfo",
)
editar(
    ANI,
    "import android.net.NetworkRequest\n",
    "import android.net.NetworkRequest\n"
    "import android.os.Build\n",
    "import android.os.Build",
)
editar(
    ANI,
    "import androidx.work.ExistingPeriodicWorkPolicy\n",
    "import androidx.work.ExistingPeriodicWorkPolicy\n"
    "import androidx.work.ForegroundInfo\n",
    "import androidx.work.ForegroundInfo",
)
editar(
    ANI,
    "import eu.kanade.tachiyomi.data.notification.NotificationReceiver\n",
    "import eu.kanade.tachiyomi.data.notification.NotificationReceiver\n"
    "import eu.kanade.tachiyomi.data.notification.Notifications\n",
    "import eu.kanade.tachiyomi.data.notification.Notifications",
)
editar(
    ANI,
    "import eu.kanade.tachiyomi.util.system.notify\n",
    "import eu.kanade.tachiyomi.util.system.notify\n"
    "import eu.kanade.tachiyomi.util.system.setForegroundSafely\n",
    "import eu.kanade.tachiyomi.util.system.setForegroundSafely",
)
editar(
    ANI,
    """        val antes = AnimeAtualizador.estado.value
        AnimeAtualizador.iniciar(""",
    """        // INKVERSE pacote 299: igual ao manga, a rodada
        // sobe pra primeiro plano (quando o Android
        // permite) pra nao ser morta no meio.
        setForegroundSafely()

        val antes = AnimeAtualizador.estado.value
        AnimeAtualizador.iniciar(""",
    "INKVERSE pacote 299: igual ao manga, a rodada",
)
editar(
    ANI,
    """        var comecou = false
        repeat(30) {
            val estado = AnimeAtualizador.estado.value
            if (estado.rodando || estado != antes) {
                comecou = true
                return@repeat
            }
            delay(500)
        }""",
    """        var comecou = false
        var tentativas = 0
        while (!comecou && tentativas < 30) {
            val estado = AnimeAtualizador.estado.value
            if (estado.rodando || estado != antes) {
                comecou = true
            } else {
                tentativas++
                delay(500)
            }
        }""",
    "var tentativas = 0",
)
editar(
    ANI,
    """        // Erro de fonte nao vira nova tentativa: a proxima
        // rodada do intervalo tenta de novo sozinha.
        return Result.success()
    }
}""",
    """        // Erro de fonte nao vira nova tentativa: a proxima
        // rodada do intervalo tenta de novo sozinha.
        return Result.success()
    }

    override suspend fun getForegroundInfo(): ForegroundInfo {
        val notificacao = applicationContext
            .notificationBuilder(Notifications.CHANNEL_LIBRARY_PROGRESS) {
                setSmallIcon(android.R.drawable.stat_notify_sync)
                setContentTitle(
                    applicationContext.stringResource(
                        MR.strings.ink_atualizando_animes,
                    ),
                )
                setOngoing(true)
            }.build()
        return ForegroundInfo(
            ID_PROGRESSO_ANIME,
            notificacao,
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
            } else {
                0
            },
        )
    }

    private companion object {
        const val ID_PROGRESSO_ANIME = -805
    }
}""",
    "ID_PROGRESSO_ANIME = -805",
)

# Textos novos nos tres idiomas.
TEXTOS = {
    "base": (
        "Updating anime library",
        "When on, manga and anime updates and the automatic backup run on their own. "
        "If the phone blocks background work, allow notifications and remove the app "
        "from battery saving so the schedule is not stopped.",
        "The automatic backup includes manga and anime. If it stops running, check "
        "notifications and battery saving for the app.",
    ),
    "pt-rBR": (
        "Atualizando a biblioteca de animes",
        "Ligado, a atualização de mangás e animes e o backup automático rodam "
        "sozinhos. Se o celular bloquear trabalho em segundo plano, permita as "
        "notificações e tire o app da economia de bateria pra não parar o agendamento.",
        "O backup automático inclui mangás e animes. Se ele parar de rodar, confira "
        "as notificações e a economia de bateria do app.",
    ),
    "pt": (
        "Atualizando a biblioteca de animes",
        "Ligado, a atualização de mangás e animes e o backup automático rodam "
        "sozinhos. Se o celular bloquear trabalho em segundo plano, permita as "
        "notificações e tire o app da economia de bateria pra não parar o agendamento.",
        "O backup automático inclui mangás e animes. Se ele parar de rodar, confira "
        "as notificações e a economia de bateria do app.",
    ),
}
for idioma, (titulo, info, backup) in TEXTOS.items():
    caminho = f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml"
    editar(
        caminho,
        '    <string name="ink_notif_episodios_novos">',
        f'    <string name="ink_atualizando_animes">{titulo}</string>\n'
        f'    <string name="ink_automatico_info">{info}</string>\n'
        f'    <string name="ink_backup_auto_info">{backup}</string>\n'
        '    <string name="ink_notif_episodios_novos">',
        'name="ink_atualizando_animes"',
    )

LIBSCREEN = "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsLibraryScreen.kt"
editar(
    LIBSCREEN,
    """            preferenceItems = listOf(
                Preference.PreferenceItem.ListPreference(
                    preference = autoUpdateIntervalPref,""",
    """            preferenceItems = listOf(
                Preference.PreferenceItem.InfoPreference(
                    stringResource(MR.strings.ink_automatico_info),
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = autoUpdateIntervalPref,""",
    "MR.strings.ink_automatico_info",
)

DATA = "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsDataScreen.kt"
editar(
    DATA,
    """                    stringResource(MR.strings.backup_info) + "\\n\\n" +
                        stringResource(MR.strings.last_auto_backup_info, relativeTimeSpanString(lastAutoBackup)),""",
    """                    stringResource(MR.strings.backup_info) + "\\n\\n" +
                        stringResource(MR.strings.ink_backup_auto_info) + "\\n\\n" +
                        stringResource(MR.strings.last_auto_backup_info, relativeTimeSpanString(lastAutoBackup)),""",
    "MR.strings.ink_backup_auto_info",
)

# Doc, CHANGELOG e NOVIDADES.
doc = raiz / "docs/architecture/INKVERSE-AUTOMATICO-MANGA-ANIME-BACKUP-299.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Automatico nos dois lados (pacote 299)\n\n"
        "Pedido do Jefferson: atualizacao automatica da biblioteca\n"
        "funcionando pra manga e anime, e backup tambem.\n\n"
        "Ja existia: manga agendado (LibraryUpdateWorker), anime\n"
        "agendado proprio desligado por padrao com limite, backup\n"
        "automatico incluindo anime (opcoes padrao ligadas).\n\n"
        "Buraco: ao abrir o app so o anime garantia o agendamento\n"
        "(KEEP). Manga e backup so agendavam na migracao, ao mudar\n"
        "a opcao ou ao restaurar; trabalho apagado pelo Android/OEM\n"
        "deixava a opcao ligada sem nunca rodar. Rodada atrasada\n"
        "esperava o proximo ciclo. Worker de anime sem primeiro\n"
        "plano podia ser morto no meio.\n\n"
        "Entrou: abrir o app garante os tres com KEEP (sem\n"
        "reiniciar o relogio, nada liga sozinho); rodada atrasada\n"
        "de manga e de backup entra na hora com as mesmas\n"
        "restricoes; worker de anime sobe pra primeiro plano\n"
        "quando o Android permite; tela explica notificacao e\n"
        "economia de bateria em portugues.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 299" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 299\n"
        "- Pedido do Jefferson: atualizacao automatica\n"
        "  funcionando pra manga e anime, e backup\n"
        "  tambem. Ao abrir o app, os tres agendamentos\n"
        "  sao garantidos sem reiniciar o relogio;\n"
        "  rodada atrasada entra na hora; worker de\n"
        "  anime em primeiro plano igual ao manga;\n"
        "  tela explica notificacao e bateria. Nada\n"
        "  liga sozinho.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "- Atualização automática e backup automático agora funcionam de verdade nos dois lados."
if guarda not in texto:
    novidades.write_text(
        texto.rstrip() + "\n\n" + guarda + "\n"
        "  Ligando nas configurações, mangás, animes e o backup\n"
        "  rodam sozinhos no intervalo escolhido, e rodada\n"
        "  atrasada entra assim que der.\n"
        "- Automatic library updates and automatic backup now\n"
        "  really run on both sides. Turn them on in settings\n"
        "  and manga, anime and backup run on schedule, with\n"
        "  overdue runs catching up as soon as possible.\n",
        encoding="utf-8",
    )

print("Pacote 299 aplicado.")
