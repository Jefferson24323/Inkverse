# INKVERSE - Backup automatico que funciona de verdade
#
# O app ja tinha o agendamento (a cada 12h por padrao, em
# Configuracoes -> Dados e armazenamento -> Backup), mas ele so
# salvava se uma pasta de armazenamento tivesse sido escolhida
# manualmente; sem isso, falhava em silencio. Este pacote:
#   1. Se nao houver pasta configurada (ou ela nao for gravavel),
#      salva numa pasta do proprio app (autobackup), sem precisar
#      de permissao nem de escolha manual.
#   2. Se nunca houve um backup automatico, faz o primeiro logo
#      ao abrir o app, em vez de esperar o ciclo de 12h.
#   3. Mostra em Mais -> Estatisticas quando foi o ultimo backup
#      automatico, pra dar pra conferir que esta funcionando.
# Os 4 backups mais recentes sao mantidos (comportamento que ja
# existia). Idempotente: rodar de novo nao duplica nada.

import pathlib
import sys

raiz = pathlib.Path(__file__).resolve().parent


def editar(caminho_relativo, trocas):
    caminho = raiz / caminho_relativo
    if not caminho.exists():
        print(f"ERRO: nao encontrei {caminho_relativo}")
        sys.exit(1)
    texto = caminho.read_text(encoding="utf-8")
    original = texto
    for marcador, antigo, novo in trocas:
        if marcador in texto:
            print(f"  ja aplicado: {marcador}")
            continue
        if antigo not in texto:
            print(f"ERRO: trecho nao encontrado em {caminho_relativo}: {antigo[:80]!r}")
            sys.exit(1)
        texto = texto.replace(antigo, novo, 1)
        print(f"  aplicado: {marcador}")
    if texto != original:
        caminho.write_text(texto, encoding="utf-8")


print("1/2 BackupCreateWorker: pasta reserva + primeiro backup imediato")
editar(
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/create/BackupCreateWorker.kt",
    [
        (
            "pasta do proprio app em vez de",
            """    private fun getAutomaticBackupLocation(): Uri? {
        return storageManager.getAutomaticBackupsDirectory()?.uri
    }""",
            """    private fun getAutomaticBackupLocation(): Uri? {
        val diretorioConfigurado = storageManager.getAutomaticBackupsDirectory()
        if (diretorioConfigurado != null && diretorioConfigurado.canWrite()) {
            return diretorioConfigurado.uri
        }
        // INKVERSE: sem pasta de armazenamento escolhida (ou sem permissao
        // de escrita nela), salva numa pasta do proprio app em vez de
        // falhar em silencio. Fica em Android/data/app.inkverse/files/autobackup.
        val base = context.getExternalFilesDir(null) ?: context.filesDir
        val pasta = java.io.File(base, "autobackup")
        if (!pasta.exists()) pasta.mkdirs()
        return if (pasta.exists()) Uri.fromFile(pasta) else null
    }""",
        ),
        (
            "se nunca houve backup automatico",
            """                context.workManager.enqueueUniquePeriodicWork(TAG_AUTO, ExistingPeriodicWorkPolicy.UPDATE, request)
            } else {""",
            """                context.workManager.enqueueUniquePeriodicWork(TAG_AUTO, ExistingPeriodicWorkPolicy.UPDATE, request)

                // INKVERSE: se nunca houve backup automatico, faz o primeiro
                // agora em vez de esperar o ciclo inteiro.
                if (backupPreferences.lastAutoBackupTimestamp.get() == 0L) {
                    val primeiro = OneTimeWorkRequestBuilder<BackupCreateWorker>()
                        .addTag(TAG_AUTO)
                        .setInputData(workDataOf(IS_AUTO_BACKUP_KEY to true))
                        .build()
                    context.workManager.enqueueUniqueWork(
                        "$TAG_AUTO:primeiro",
                        ExistingWorkPolicy.KEEP,
                        primeiro,
                    )
                }
            } else {""",
        ),
    ],
)

print("2/2 Estatisticas: mostrar o ultimo backup automatico")
editar(
    "app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt",
    [
        (
            "import mihon.app.di.appGraph",
            "import eu.kanade.tachiyomi.R\n",
            "import eu.kanade.tachiyomi.R\nimport mihon.app.di.appGraph\n",
        ),
        (
            "import androidx.compose.ui.text.style.TextAlign",
            "import androidx.compose.ui.text.font.FontWeight\n",
            "import androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.text.style.TextAlign\n",
        ),
        (
            "Backup automatico: ultimo em",
            """            Text(text = "Compartilhar progresso", color = Color.White)
        }
    }
}""",
            """            Text(text = "Compartilhar progresso", color = Color.White)
        }
        Spacer(Modifier.height(10.dp))
        val ultimoBackup = remember {
            context.appGraph.backupPreferences.lastAutoBackupTimestamp.get()
        }
        Text(
            text = if (ultimoBackup > 0L) {
                val formato = java.text.SimpleDateFormat(
                    "dd/MM/yyyy 'às' HH:mm",
                    Locale("pt", "BR"),
                )
                "Backup automatico: ultimo em " +
                    formato.format(java.util.Date(ultimoBackup))
            } else {
                "Backup automatico: o primeiro sera feito ao abrir o app"
            },
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
            modifier = Modifier.fillMaxWidth(),
        )
    }
}""",
        ),
    ],
)

print("Pronto: backup automatico aplicado.")
