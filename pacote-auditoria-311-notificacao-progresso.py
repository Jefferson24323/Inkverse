# Pacote 311 - notificacao de progresso igual
# a do print: porcentagem, barra, titulos
# passando e Cancelar, na atualizacao da
# biblioteca e no backup.
# Pedido dele de 2027-01-01 18:30, com print
# da tela de bloqueio: "Queria que mostrase
# isso quando eu atualizo a minha biblioteca"
# e "E Tambem quando for fazer o backup".
# O que ja existia: no manga a notificacao de
# atualizacao ja mostrava porcentagem, barra,
# titulos em andamento e Cancelar. Faltava:
# anime nao tinha notificacao de progresso
# nenhuma (manual sem aviso, automatica so
# titulo parado) e o backup era so barra
# girando, sem porcentagem, sem o que esta
# salvando e sem Cancelar, no manual e no
# automatico. Referencia e comportamento e
# visual, identidade do INKVERSE; AniZen e
# Apache 2.0, adaptar com credito, sem marca.
# So os ultimos titulos ficam na memoria (5),
# pra biblioteca enorme nao pesar, e titulo
# de categoria protegida nao aparece.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 310" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 310 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)

ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
BACKUP = "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
EDICOES = [
    # Anime: imports da notificacao de progresso.
    (
        ANIME + "AnimeAtualizacoes.kt",
        "import androidx.lifecycle.Lifecycle\n"
        "import androidx.lifecycle.compose.LifecycleEventEffect\n",
        "import androidx.core.app.NotificationCompat\n"
        "import androidx.lifecycle.Lifecycle\n"
        "import androidx.lifecycle.compose.LifecycleEventEffect\n",
        "import androidx.core.app.NotificationCompat\n",
    ),
    (
        ANIME + "AnimeAtualizacoes.kt",
        "import eu.kanade.tachiyomi.animesource.model.SEpisode\n"
        "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n"
        "import eu.kanade.tachiyomi.util.system.toast\n",
        "import eu.kanade.tachiyomi.animesource.model.SEpisode\n"
        "import eu.kanade.tachiyomi.data.notification.NotificationReceiver\n"
        "import eu.kanade.tachiyomi.data.notification.Notifications\n"
        "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n"
        "import eu.kanade.tachiyomi.util.system.cancelNotification\n"
        "import eu.kanade.tachiyomi.util.system.notificationBuilder\n"
        "import eu.kanade.tachiyomi.util.system.notify\n"
        "import eu.kanade.tachiyomi.util.system.toast\n",
        "import eu.kanade.tachiyomi.data.notification.Notifications\n",
    ),
    (
        ANIME + "AnimeAtualizacoes.kt",
        "import mihon.core.navigation.AnimeDetailsRoute\n",
        "import mihon.app.di.appGraph\n"
        "import mihon.core.navigation.AnimeDetailsRoute\n",
        "import mihon.app.di.appGraph\n",
    ),
    (
        ANIME + "AnimeAtualizacoes.kt",
        "import tachiyomi.i18n.MR\n",
        "import tachiyomi.core.common.i18n.stringResource\n"
        "import tachiyomi.i18n.MR\n",
        "import tachiyomi.core.common.i18n.stringResource\n",
    ),
    (
        ANIME + "AnimeAtualizacoes.kt",
        "import java.util.concurrent.atomic.AtomicInteger\n",
        "import java.util.concurrent.atomic.AtomicInteger\n"
        "import mihon.icons.materialsymbols.R as MaterialSymbolsR\n",
        "import mihon.icons.materialsymbols.R as MaterialSymbolsR\n",
    ),
    # Anime: id da notificacao de progresso, o
    # mesmo da rodada automatica em primeiro plano.
    (
        ANIME + "AnimeAtualizacoes.kt",
        "object AnimeAtualizador {\n",
        "object AnimeAtualizador {\n\n"
        "    // INKVERSE pacote 311: notificacao de\n"
        "    // progresso da atualizacao de animes, o\n"
        "    // mesmo id da rodada automatica.\n"
        "    const val ID_NOTIFICACAO_PROGRESSO_ANIME = -805\n",
        "const val ID_NOTIFICACAO_PROGRESSO_ANIME",
    ),
    # Anime: titulos recentes e a notificacao.
    (
        ANIME + "AnimeAtualizacoes.kt",
        "        val erros = Collections.synchronizedList(mutableListOf<String>())\n"
        "        var total = 0\n",
        "        val erros = Collections.synchronizedList(mutableListOf<String>())\n"
        "        var total = 0\n"
        "        // INKVERSE pacote 311: notificacao de\n"
        "        // progresso igual a do manga e a do\n"
        "        // print que ele mandou: porcentagem,\n"
        "        // barra, ultimos titulos passando e\n"
        "        // Cancelar, na manual e na automatica.\n"
        "        // So os ultimos 5 titulos ficam na\n"
        "        // memoria, pra biblioteca enorme nao\n"
        "        // pesar; ocultar conteudo das\n"
        "        // notificacoes tambem vale aqui.\n"
        "        val titulosRecentes = Collections.synchronizedList(\n"
        "            mutableListOf<String>(),\n"
        "        )\n"
        "        var ultimaNotificacao = 0L\n"
        "        fun notificarProgresso() {\n"
        "            if (total <= 0) return\n"
        "            val agora = System.currentTimeMillis()\n"
        "            if (feitos.get() < total &&\n"
        "                agora - ultimaNotificacao < 500L\n"
        "            ) {\n"
        "                return\n"
        "            }\n"
        "            ultimaNotificacao = agora\n"
        "            val ocultar = runCatching {\n"
        "                context.appGraph.securityPreferences\n"
        "                    .hideNotificationContent.get()\n"
        "            }.getOrDefault(false)\n"
        "            val percentual = feitos.get() * 100 / total\n"
        "            val titulos = synchronized(titulosRecentes) {\n"
        "                titulosRecentes.toList()\n"
        "            }\n"
        "            val notificacao = context.notificationBuilder(\n"
        "                Notifications.CHANNEL_LIBRARY_PROGRESS,\n"
        "            ) {\n"
        "                setSmallIcon(android.R.drawable.stat_notify_sync)\n"
        "                setContentTitle(\n"
        "                    context.stringResource(\n"
        "                        MR.strings.notification_updating_progress,\n"
        "                        \"$percentual%\",\n"
        "                    ),\n"
        "                )\n"
        "                setProgress(total, feitos.get(), false)\n"
        "                setOngoing(true)\n"
        "                setOnlyAlertOnce(true)\n"
        "                if (!ocultar && titulos.isNotEmpty()) {\n"
        "                    setContentText(titulos.last())\n"
        "                    setStyle(\n"
        "                        NotificationCompat.BigTextStyle()\n"
        "                            .bigText(titulos.joinToString(\"\\n\")),\n"
        "                    )\n"
        "                }\n"
        "                addAction(\n"
        "                    MaterialSymbolsR.drawable.rounded_close,\n"
        "                    context.stringResource(MR.strings.action_cancel),\n"
        "                    NotificationReceiver\n"
        "                        .cancelarAtualizacaoAnimePendingBroadcast(context),\n"
        "                )\n"
        "            }.build()\n"
        "            context.notify(\n"
        "                ID_NOTIFICACAO_PROGRESSO_ANIME,\n"
        "                notificacao,\n"
        "            )\n"
        "        }\n",
        "fun notificarProgresso()",
    ),
    # Anime: publicar tambem notifica e limpa no fim.
    (
        ANIME + "AnimeAtualizacoes.kt",
        "                erros = synchronized(erros) { erros.toList() },\n"
        "                mensagemFinal = mensagemFinal,\n"
        "            )\n"
        "        }\n",
        "                erros = synchronized(erros) { erros.toList() },\n"
        "                mensagemFinal = mensagemFinal,\n"
        "            )\n"
        "            if (rodando) {\n"
        "                notificarProgresso()\n"
        "            } else {\n"
        "                context.cancelNotification(\n"
        "                    ID_NOTIFICACAO_PROGRESSO_ANIME,\n"
        "                )\n"
        "            }\n"
        "        }\n",
        "context.cancelNotification(\n                    ID_NOTIFICACAO_PROGRESSO_ANIME,",
    ),
    # Anime: titulo entrando na lista recente, sem
    # vazar categoria protegida.
    (
        ANIME + "AnimeAtualizacoes.kt",
        "                                    for (anime in entrada.value) {\n"
        "                                        ensureActive()\n"
        "                                        try {\n",
        "                                    for (anime in entrada.value) {\n"
        "                                        ensureActive()\n"
        "                                        // INKVERSE pacote 311:\n"
        "                                        // titulo passando na\n"
        "                                        // notificacao, sem vazar\n"
        "                                        // categoria protegida.\n"
        "                                        if (bloqueadas.isEmpty() ||\n"
        "                                            runCatching {\n"
        "                                                AnimeBanco\n"
        "                                                    .categoriasDoAnime(\n"
        "                                                        context,\n"
        "                                                        anime.id,\n"
        "                                                    )\n"
        "                                            }.getOrDefault(emptySet())\n"
        "                                                .none { it in bloqueadas }\n"
        "                                        ) {\n"
        "                                            synchronized(titulosRecentes) {\n"
        "                                                titulosRecentes.add(\n"
        "                                                    anime.titulo.take(60),\n"
        "                                                )\n"
        "                                                while (\n"
        "                                                    titulosRecentes.size > 5\n"
        "                                                ) {\n"
        "                                                    titulosRecentes.removeAt(0)\n"
        "                                                }\n"
        "                                            }\n"
        "                                        }\n"
        "                                        try {\n",
        "titulo passando na",
    ),
    # Manga: titulo tambem no texto fechado da
    # notificacao, igual ao print expandido.
    (
        "app/src/main/java/eu/kanade/tachiyomi/data/library/LibraryUpdateNotifier.kt",
        "        if (!securityPreferences.hideNotificationContent.get()) {\n"
        "            val updatingText = manga.joinToString(\"\\n\") { it.title.chop(40) }\n"
        "            progressNotificationBuilder.setStyle(NotificationCompat.BigTextStyle().bigText(updatingText))\n"
        "        }\n",
        "        if (!securityPreferences.hideNotificationContent.get()) {\n"
        "            val updatingText = manga.joinToString(\"\\n\") { it.title.chop(40) }\n"
        "            // INKVERSE pacote 311: titulo tambem no\n"
        "            // texto fechado, nao so expandido.\n"
        "            progressNotificationBuilder.setContentText(\n"
        "                manga.lastOrNull()?.title?.chop(40) ?: \"\",\n"
        "            )\n"
        "            progressNotificationBuilder.setStyle(NotificationCompat.BigTextStyle().bigText(updatingText))\n"
        "        } else {\n"
        "            progressNotificationBuilder.setContentText(\"\")\n"
        "            progressNotificationBuilder.setStyle(null)\n"
        "        }\n",
        "titulo tambem no",
    ),
    # Backup: notificacao com porcentagem, etapa,
    # ultimas linhas e Cancelar.
    (
        BACKUP + "BackupNotifier.kt",
        "    fun showBackupProgress(): NotificationCompat.Builder {\n"
        "        val builder = with(progressNotificationBuilder) {\n"
        "            setContentTitle(context.stringResource(MR.strings.creating_backup))\n"
        "\n"
        "            setProgress(0, 0, true)\n"
        "        }\n"
        "\n"
        "        builder.show(Notifications.ID_BACKUP_PROGRESS)\n"
        "\n"
        "        return builder\n"
        "    }\n",
        "    private var ultimaNotificacaoBackup = 0L\n"
        "\n"
        "    // INKVERSE pacote 311: backup igual ao print\n"
        "    // que ele mandou, no manual e no automatico:\n"
        "    // porcentagem, barra, o que esta salvando\n"
        "    // passando (so as ultimas linhas) e\n"
        "    // Cancelar. Sem porcentagem conhecida,\n"
        "    // barra girando como antes.\n"
        "    @Synchronized\n"
        "    fun showBackupProgress(\n"
        "        percentual: Int = -1,\n"
        "        etapa: String = \"\",\n"
        "        linhas: List<String> = emptyList(),\n"
        "    ): NotificationCompat.Builder {\n"
        "        val agora = System.currentTimeMillis()\n"
        "        if (percentual in 0 until 100 &&\n"
        "            agora - ultimaNotificacaoBackup < 500L\n"
        "        ) {\n"
        "            return progressNotificationBuilder\n"
        "        }\n"
        "        ultimaNotificacaoBackup = agora\n"
        "        val builder = with(progressNotificationBuilder) {\n"
        "            if (percentual >= 0) {\n"
        "                setContentTitle(\n"
        "                    context.stringResource(\n"
        "                        MR.strings.ink_criando_backup_progresso,\n"
        "                        \"${percentual.coerceIn(0, 100)}%\",\n"
        "                    ),\n"
        "                )\n"
        "                setProgress(100, percentual.coerceIn(0, 100), false)\n"
        "            } else {\n"
        "                setContentTitle(context.stringResource(MR.strings.creating_backup))\n"
        "                setProgress(0, 0, true)\n"
        "            }\n"
        "            if (!preferences.hideNotificationContent.get()) {\n"
        "                setContentText(etapa)\n"
        "                if (linhas.isNotEmpty()) {\n"
        "                    setStyle(\n"
        "                        NotificationCompat.BigTextStyle()\n"
        "                            .bigText(linhas.takeLast(5).joinToString(\"\\n\")),\n"
        "                    )\n"
        "                }\n"
        "            } else {\n"
        "                setContentText(\"\")\n"
        "                setStyle(null)\n"
        "            }\n"
        "            clearActions()\n"
        "            addAction(\n"
        "                MaterialSymbolsR.drawable.rounded_close,\n"
        "                context.stringResource(MR.strings.action_cancel),\n"
        "                NotificationReceiver.cancelBackupCreatePendingBroadcast(context),\n"
        "            )\n"
        "        }\n"
        "\n"
        "        builder.show(Notifications.ID_BACKUP_PROGRESS)\n"
        "\n"
        "        return builder\n"
        "    }\n",
        "ink_criando_backup_progresso",
    ),
    # Backup: progresso por etapa com peso, titulo
    # de manga passando.
    (
        BACKUP + "create/BackupCreator.kt",
        "    suspend fun backup(uri: Uri, options: BackupOptions): String {\n",
        "    // INKVERSE pacote 311: aoProgresso recebe\n"
        "    // porcentagem, etapa e o titulo que esta\n"
        "    // salvando, pra notificacao igual a do\n"
        "    // print. Peso por etapa: mangas e animes\n"
        "    // contam titulo a titulo, escrever o\n"
        "    // arquivo fecha a conta.\n"
        "    suspend fun backup(\n"
        "        uri: Uri,\n"
        "        options: BackupOptions,\n"
        "        aoProgresso: (Int, String, String?) -> Unit = { _, _, _ -> },\n"
        "    ): String {\n",
        "aoProgresso: (Int, String, String?) -> Unit",
    ),
    (
        BACKUP + "create/BackupCreator.kt",
        "            val nonFavoriteManga = if (options.readEntries) mangaRepository.getReadMangaNotInLibrary() else emptyList()\n"
        "            val backupManga = backupMangas(getFavorites.await() + nonFavoriteManga, options)\n",
        "            val nonFavoriteManga = if (options.readEntries) mangaRepository.getReadMangaNotInLibrary() else emptyList()\n"
        "            val listaManga = getFavorites.await() + nonFavoriteManga\n"
        "            val backupManga = backupMangas(listaManga, options)\n"
        "            val pesoManga = if (options.libraryEntries) 40 else 0\n"
        "            val pesoAnime = if (options.anime) 45 else 0\n"
        "            val pesoResto = 15\n"
        "            val pesoTotal = pesoManga + pesoAnime + pesoResto\n"
        "            fun percentual(pesoFeito: Double): Int =\n"
        "                (pesoFeito * 100 / pesoTotal).toInt().coerceIn(0, 100)\n"
        "            aoProgresso(\n"
        "                0,\n"
        "                context.stringResource(MR.strings.ink_backup_salvando_mangas),\n"
        "                null,\n"
        "            )\n",
        "val pesoManga = if (options.libraryEntries) 40 else 0",
    ),
    (
        BACKUP + "create/BackupCreator.kt",
        "                    val sourceIds = mutableSetOf<Long>()\n"
        "                    backupManga.collect { manga ->\n"
        "                        writer.writeEntry(manga)\n"
        "                        sourceIds += manga.source\n"
        "                    }\n",
        "                    val sourceIds = mutableSetOf<Long>()\n"
        "                    var mangasFeitos = 0\n"
        "                    backupManga.collect { manga ->\n"
        "                        writer.writeEntry(manga)\n"
        "                        sourceIds += manga.source\n"
        "                        mangasFeitos++\n"
        "                        aoProgresso(\n"
        "                            percentual(\n"
        "                                pesoManga.toDouble() * mangasFeitos /\n"
        "                                    listaManga.size.coerceAtLeast(1),\n"
        "                            ),\n"
        "                            context.stringResource(\n"
        "                                MR.strings.ink_backup_salvando_mangas,\n"
        "                            ),\n"
        "                            manga.title,\n"
        "                        )\n"
        "                    }\n",
        "var mangasFeitos = 0",
    ),
    (
        BACKUP + "create/BackupCreator.kt",
                    "                            incluirPrivadas = options.privateSettings,\n"
        "                        )\n",
                    "                            incluirPrivadas = options.privateSettings,\n"
        "                            aoProgresso = { feitos, totalAnimes, titulo ->\n"
        "                                aoProgresso(\n"
        "                                    percentual(\n"
        "                                        pesoManga + pesoAnime.toDouble() *\n"
        "                                            feitos /\n"
        "                                            totalAnimes.coerceAtLeast(1),\n"
        "                                    ),\n"
        "                                    context.stringResource(\n"
        "                                        MR.strings.ink_backup_salvando_animes,\n"
        "                                    ),\n"
        "                                    titulo,\n"
        "                                )\n"
        "                            },\n"
        "                        )\n",
        "ink_backup_salvando_animes",
    ),
    (
        BACKUP + "create/BackupCreator.kt",
        "                    writer.writeMetadata(\n",
        "                    aoProgresso(\n"
        "                        percentual(\n"
        "                            pesoManga + pesoAnime + pesoResto / 2.0,\n"
        "                        ),\n"
        "                        context.stringResource(\n"
        "                            MR.strings.ink_backup_escrevendo_arquivo,\n"
        "                        ),\n"
        "                        null,\n"
        "                    )\n"
        "                    writer.writeMetadata(\n",
        "ink_backup_escrevendo_arquivo",
    ),
    (
        BACKUP + "create/BackupCreator.kt",
        "            val _ = backupFileValidator.validate(fileUri)\n",
        "            val _ = backupFileValidator.validate(fileUri)\n"
        "            aoProgresso(\n"
        "                100,\n"
        "                context.stringResource(\n"
        "                    MR.strings.ink_backup_escrevendo_arquivo,\n"
        "                ),\n"
        "                null,\n"
        "            )\n",
        "aoProgresso(\n                100,",
    ),
    # Backup de anime: titulo a titulo no progresso
    # e cancelamento conferido no meio do caminho.
    (
        BACKUP + "create/creators/AnimeBackupCreator.kt",
        "import kotlinx.coroutines.CancellationException\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.currentCoroutineContext\n"
        "import kotlinx.coroutines.ensureActive\n",
        "import kotlinx.coroutines.currentCoroutineContext\n",
    ),
    (
        BACKUP + "create/creators/AnimeBackupCreator.kt",
        "        incluirPreferencias: Boolean = true,\n"
        "        incluirPrivadas: Boolean = false,\n"
        "    ): Resultado {\n",
        "        incluirPreferencias: Boolean = true,\n"
        "        incluirPrivadas: Boolean = false,\n"
        "        aoProgresso: (Int, Int, String) -> Unit = { _, _, _ -> },\n"
        "    ): Resultado {\n",
        "aoProgresso: (Int, Int, String) -> Unit",
    ),
    (
        BACKUP + "create/creators/AnimeBackupCreator.kt",
        "        val animes = queries.getAllAnimeForBackup().awaitAsList().map { anime ->\n",
        "        val listaAnimes = queries.getAllAnimeForBackup().awaitAsList()\n"
        "        val contextoCorrotina = currentCoroutineContext()\n"
        "        val animes = listaAnimes.mapIndexed { indice, anime ->\n"
        "            // INKVERSE pacote 311: progresso titulo\n"
        "            // a titulo pra notificacao, sem chamar\n"
        "            // a cada anime da biblioteca enorme, e\n"
        "            // Cancelar vale no meio do caminho.\n"
        "            if (indice % 200 == 0) {\n"
        "                contextoCorrotina.ensureActive()\n"
        "                aoProgresso(indice, listaAnimes.size, anime.title)\n"
        "            }\n",
        "val listaAnimes = queries.getAllAnimeForBackup()",
    ),
    # Worker do backup: liga o progresso na
    # notificacao, cancelar de verdade e sem
    # aviso de erro quando ele cancela.
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "import androidx.work.OneTimeWorkRequestBuilder\n"
        "import androidx.work.PeriodicWorkRequestBuilder\n",
        "import androidx.work.OneTimeWorkRequestBuilder\n"
        "import androidx.work.PeriodicWorkRequestBuilder\n"
        "import androidx.work.WorkInfo\n"
        "import androidx.work.WorkQuery\n",
        "import androidx.work.WorkQuery\n",
    ),
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "import kotlinx.coroutines.Dispatchers\n"
        "import kotlinx.coroutines.withContext\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.Dispatchers\n"
        "import kotlinx.coroutines.flow.first\n"
        "import kotlinx.coroutines.withContext\n",
        "import kotlinx.coroutines.flow.first\n",
    ),
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "            val location =\n"
        "                withContext(Dispatchers.IO) {\n"
        "                    backupCreatorFactory.create(isAutoBackup = isAutoBackup).backup(uri, options)\n"
        "                }\n",
        "            // INKVERSE pacote 311: ultimas linhas\n"
        "            // passando na notificacao, so 5 na\n"
        "            // memoria.\n"
        "            val linhasRecentes = mutableListOf<String>()\n"
        "            val location =\n"
        "                withContext(Dispatchers.IO) {\n"
        "                    backupCreatorFactory.create(isAutoBackup = isAutoBackup)\n"
        "                        .backup(uri, options) { percentual, etapa, titulo ->\n"
        "                            if (!titulo.isNullOrBlank()) {\n"
        "                                synchronized(linhasRecentes) {\n"
        "                                    linhasRecentes.add(titulo.take(60))\n"
        "                                    while (linhasRecentes.size > 5) {\n"
        "                                        linhasRecentes.removeAt(0)\n"
        "                                    }\n"
        "                                }\n"
        "                            }\n"
        "                            notifier.showBackupProgress(\n"
        "                                percentual,\n"
        "                                etapa,\n"
        "                                synchronized(linhasRecentes) {\n"
        "                                    linhasRecentes.toList()\n"
        "                                },\n"
        "                            )\n"
        "                        }\n"
        "                }\n",
        "val linhasRecentes = mutableListOf<String>()",
    ),
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "            Result.success()\n"
        "        } catch (e: Exception) {\n",
        "            Result.success()\n"
        "        } catch (e: CancellationException) {\n"
        "            // INKVERSE pacote 311: ele tocou em\n"
        "            // Cancelar na notificacao; arquivo\n"
        "            // parcial ja apagado, sem aviso de erro.\n"
        "            throw e\n"
        "        } catch (e: Exception) {\n",
        "ele tocou em",
    ),
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "        suspend fun isManualJobRunning(context: Context): Boolean {\n",
        "        // INKVERSE pacote 311: Cancelar da\n"
        "        // notificacao para a rodada que esta\n"
        "        // rodando, manual ou automatica, sem\n"
        "        // apagar o agendamento do automatico.\n"
        "        suspend fun stop(context: Context) {\n"
        "            val workManager = context.workManager\n"
        "            val consulta = WorkQuery.Builder\n"
        "                .fromTags(listOf(TAG_MANUAL, TAG_AUTO))\n"
        "                .addStates(listOf(WorkInfo.State.RUNNING))\n"
        "                .build()\n"
        "            var automaticoParado = false\n"
        "            workManager.getWorkInfosFlow(consulta).first()\n"
        "                .forEach { trabalho ->\n"
        "                    if (trabalho.tags.contains(TAG_AUTO)) {\n"
        "                        automaticoParado = true\n"
        "                    }\n"
        "                    workManager.cancelWorkById(trabalho.id)\n"
        "                }\n"
        "            if (automaticoParado) {\n"
        "                // Reagenda o periodico sem disparar\n"
        "                // outro backup na hora: ele acabou\n"
        "                // de cancelar este.\n"
        "                setupTask(context, primeiroSeAtrasado = false)\n"
        "            }\n"
        "        }\n"
        "\n"
        "        suspend fun isManualJobRunning(context: Context): Boolean {\n",
        "suspend fun stop(context: Context)",
    ),
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "        fun setupTask(\n"
        "            context: Context,\n"
        "            prefInterval: Int? = null,\n"
        "            politica: ExistingPeriodicWorkPolicy =\n"
        "                ExistingPeriodicWorkPolicy.UPDATE,\n"
        "        ) {\n",
        "        fun setupTask(\n"
        "            context: Context,\n"
        "            prefInterval: Int? = null,\n"
        "            politica: ExistingPeriodicWorkPolicy =\n"
        "                ExistingPeriodicWorkPolicy.UPDATE,\n"
        "            primeiroSeAtrasado: Boolean = true,\n"
        "        ) {\n",
        "primeiroSeAtrasado: Boolean = true",
    ),
    (
        BACKUP + "create/BackupCreateWorker.kt",
        "                if (backupAtrasado) {\n",
        "                if (backupAtrasado && primeiroSeAtrasado) {\n",
        "if (backupAtrasado && primeiroSeAtrasado)",
    ),
    # Receiver: cancelar anime e cancelar backup.
    (
        "app/src/main/java/eu/kanade/tachiyomi/data/notification/NotificationReceiver.kt",
        "import eu.kanade.tachiyomi.data.backup.restore.BackupRestoreWorker\n",
        "import eu.kanade.tachiyomi.data.backup.create.BackupCreateWorker\n"
        "import eu.kanade.tachiyomi.data.backup.restore.BackupRestoreWorker\n",
        "import eu.kanade.tachiyomi.data.backup.create.BackupCreateWorker\n",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/data/notification/NotificationReceiver.kt",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeAtualizador\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeAtualizador\n",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/data/notification/NotificationReceiver.kt",
        "            ACTION_CANCEL_RESTORE -> cancelRestore(context)\n",
        "            ACTION_CANCEL_RESTORE -> cancelRestore(context)\n"
        "            // INKVERSE pacote 311: Cancelar da\n"
        "            // notificacao de progresso.\n"
        "            ACTION_CANCEL_ANIME_UPDATE -> {\n"
        "                AnimeAtualizador.cancelar()\n"
        "                dismissNotification(\n"
        "                    context,\n"
        "                    AnimeAtualizador.ID_NOTIFICACAO_PROGRESSO_ANIME,\n"
        "                )\n"
        "            }\n"
        "            ACTION_CANCEL_BACKUP_CREATE -> launchAsync {\n"
        "                BackupCreateWorker.stop(context)\n"
        "            }\n",
        "ACTION_CANCEL_ANIME_UPDATE ->",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/data/notification/NotificationReceiver.kt",
        "        private const val ACTION_CANCEL_RESTORE = \"$ID.$NAME.CANCEL_RESTORE\"\n",
        "        private const val ACTION_CANCEL_RESTORE = \"$ID.$NAME.CANCEL_RESTORE\"\n"
        "        private const val ACTION_CANCEL_ANIME_UPDATE =\n"
        "            \"$ID.$NAME.CANCEL_ANIME_UPDATE\"\n"
        "        private const val ACTION_CANCEL_BACKUP_CREATE =\n"
        "            \"$ID.$NAME.CANCEL_BACKUP_CREATE\"\n",
        "ACTION_CANCEL_BACKUP_CREATE =",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/data/notification/NotificationReceiver.kt",
        "        internal fun cancelRestorePendingBroadcast(context: Context, notificationId: Int): PendingIntent {\n",
        "        // INKVERSE pacote 311: Cancelar da\n"
        "        // notificacao de progresso de anime e\n"
        "        // da de backup.\n"
        "        internal fun cancelarAtualizacaoAnimePendingBroadcast(\n"
        "            context: Context,\n"
        "        ): PendingIntent {\n"
        "            val intent = Intent(context, NotificationReceiver::class.java).apply {\n"
        "                action = ACTION_CANCEL_ANIME_UPDATE\n"
        "            }\n"
        "            return PendingIntent.getBroadcast(\n"
        "                context,\n"
        "                -814,\n"
        "                intent,\n"
        "                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,\n"
        "            )\n"
        "        }\n"
        "\n"
        "        internal fun cancelBackupCreatePendingBroadcast(\n"
        "            context: Context,\n"
        "        ): PendingIntent {\n"
        "            val intent = Intent(context, NotificationReceiver::class.java).apply {\n"
        "                action = ACTION_CANCEL_BACKUP_CREATE\n"
        "            }\n"
        "            return PendingIntent.getBroadcast(\n"
        "                context,\n"
        "                -815,\n"
        "                intent,\n"
        "                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,\n"
        "            )\n"
        "        }\n"
        "\n"
        "        internal fun cancelRestorePendingBroadcast(context: Context, notificationId: Int): PendingIntent {\n",
        "fun cancelarAtualizacaoAnimePendingBroadcast",
    ),
]

for caminho_rel, antigo, novo, guarda in EDICOES:
    caminho = raiz / caminho_rel
    texto = caminho.read_text(encoding="utf-8")
    if guarda in texto:
        continue
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho_rel + ": " + guarda)
        sys.exit(1)
    caminho.write_text(texto.replace(antigo, novo), encoding="utf-8")

# Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        ("ink_criando_backup_progresso", "Creating backup… (%s)"),
        ("ink_backup_salvando_mangas", "Saving manga"),
        ("ink_backup_salvando_animes", "Saving anime"),
        ("ink_backup_escrevendo_arquivo", "Writing the backup file"),
    ],
    "pt-rBR": [
        ("ink_criando_backup_progresso", "Criando backup… (%s)"),
        ("ink_backup_salvando_mangas", "Salvando mangás"),
        ("ink_backup_salvando_animes", "Salvando animes"),
        ("ink_backup_escrevendo_arquivo", "Escrevendo o arquivo do backup"),
    ],
    "pt": [
        ("ink_criando_backup_progresso", "A criar cópia de segurança… (%s)"),
        ("ink_backup_salvando_mangas", "A guardar mangás"),
        ("ink_backup_salvando_animes", "A guardar animes"),
        ("ink_backup_escrevendo_arquivo", "A escrever o ficheiro da cópia"),
    ],
}
for idioma, textos in TEXTOS.items():
    caminho = (
        raiz
        / "i18n/src/commonMain/moko-resources"
        / idioma
        / "strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    for nome, valor in textos:
        if 'name="' + nome + '"' in texto:
            continue
        linha = '    <string name="' + nome + '">' + valor + "</string>\n"
        if texto.count("</resources>") != 1:
            print("strings.xml sem fecho unico: " + idioma)
            sys.exit(1)
        texto = texto.replace("</resources>", linha + "</resources>")
    caminho.write_text(texto, encoding="utf-8")

doc = raiz / "docs/architecture/INKVERSE-NOTIFICACAO-PROGRESSO-311.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 311 - notificacao de\n"
        "# progresso igual a do print\n\n"
        "Jefferson mandou em 2027-01-01 18:30 um\n"
        "print da tela de bloqueio com a\n"
        "notificacao atualizando a biblioteca:\n"
        "porcentagem, barra, titulos passando e\n"
        "Cancelar. Pediu igual ao atualizar a\n"
        "biblioteca e tambem ao fazer backup.\n"
        "Referencia e comportamento e visual, com\n"
        "a identidade do INKVERSE; AniZen e\n"
        "Apache 2.0, adaptar com credito, sem\n"
        "marca.\n\n"
        "Ja existia: no manga, a notificacao de\n"
        "atualizacao ja mostrava porcentagem,\n"
        "barra, titulos em andamento e Cancelar;\n"
        "entrou o titulo tambem no texto fechado.\n\n"
        "Faltava e entrou: anime nao tinha\n"
        "notificacao de progresso (manual sem\n"
        "aviso, automatica so titulo parado) e o\n"
        "backup era so barra girando, sem\n"
        "porcentagem, sem o que esta salvando e\n"
        "sem Cancelar, no manual e no automatico.\n"
        "Agora os tres mostram porcentagem, barra,\n"
        "ultimos titulos passando e Cancelar que\n"
        "para de verdade, sem apagar o\n"
        "agendamento do backup automatico.\n\n"
        "So os ultimos 5 titulos ficam na memoria,\n"
        "pra biblioteca enorme nao pesar. Titulo\n"
        "de categoria protegida nao aparece e\n"
        "ocultar conteudo das notificacoes vale\n"
        "nos tres. Backup conta titulo a titulo\n"
        "nos mangas e nos animes, com peso por\n"
        "etapa, e escrever o arquivo fecha a\n"
        "conta; cancelar apaga o arquivo parcial\n"
        "e nao mostra aviso de erro.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Atualizar a biblioteca e fazer backup agora mostram o progresso na notificação"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": porcentagem, barra, os títulos "
        "passando e botão Cancelar, igual nos mangás, nos "
        "animes e no backup manual e automático. Dá pra "
        "acompanhar pela tela de bloqueio sem abrir o app.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Updating the library and creating a backup now "
        "show progress in the notification: percentage, "
        "bar, titles going by and a Cancel button, the "
        "same for manga, anime and manual or automatic "
        "backup. You can follow it from the lock screen "
        "without opening the app.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 311" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 311\n"
        "- Notificacao de progresso igual a do\n"
        "  print que ele mandou em 2027-01-01\n"
        "  18:30 (porcentagem, barra, titulos\n"
        "  passando e Cancelar), na atualizacao\n"
        "  da biblioteca e no backup. Manga ja\n"
        "  tinha; entrou o titulo no texto\n"
        "  fechado. Anime nao tinha notificacao\n"
        "  de progresso: agora manual e\n"
        "  automatica mostram, com Cancelar de\n"
        "  verdade e sem vazar categoria\n"
        "  protegida. Backup era so barra\n"
        "  girando: agora porcentagem por etapa\n"
        "  contando titulo a titulo nos mangas e\n"
        "  nos animes, ultimas linhas passando e\n"
        "  Cancelar no manual e no automatico\n"
        "  sem apagar o agendamento; cancelar\n"
        "  apaga o parcial e nao avisa erro. So\n"
        "  os ultimos 5 titulos na memoria.\n"
        "  Textos novos nos tres idiomas.\n",
        encoding="utf-8",
    )

print("Pacote 311 aplicado.")
