# Pacote 358 - plano 2027, item 1: estado
# da atualizacao automatica na tela e retry
# com backoff conferido.
#
# "Proxima" de 2027-01-02 09:01, continuando
# a fila registrada depois do 357 (organizacao
# das configuracoes fechou). O plano 2027 foi
# registrado no pacote 267; o item 3 (busca
# mantendo estado) fechou no 276 e cores
# dinamicas continuam fora, porque brigam com
# roxo/ciano e preto absoluto.
#
# Conferido no codigo atual: o agendamento
# existe dos dois lados (mangas no
# LibraryUpdateWorker, animes no
# AnimeAtualizacaoAutomatica, garantido ao
# abrir o app no 299) e o retry ja tinha
# backoff, mas linear de 10 minutos e, no
# manga, falha da rodada automatica virava
# Result.failure() sem nova tentativa. E a
# tela nao mostrava estado nenhum: ligada,
# ninguem sabia se estava agendada, rodando,
# esperando tentativa ou se a ultima rodada
# tinha falhado.
#
# Entrou:
# - Estado na tela, nos dois grupos de
#   Configuracoes -> Biblioteca (mangas e
#   animes): desligada, em andamento,
#   agendada com a proxima hora, aguardando
#   condicoes, nao deu e tenta de novo com
#   a hora e o numero da tentativa, e a
#   ultima rodada concluida ou falhou com
#   o horario. O estado vem do WorkManager
#   (tag do trabalho automatico de cada
#   lado) e do desfecho gravado de cada
#   rodada automatica.
# - Desfecho gravado: rodada automatica dos
#   dois lados grava concluida, falhou ou
#   tentar de novo, com o horario, num
#   SharedPreferences proprio. Rodada manual
#   nao grava nada.
# - Backoff conferido e reforcado: linear
#   de 10 minutos vira exponencial de 10
#   minutos nos dois lados (10, 20, 40...,
#   teto do proprio WorkManager), e falha
#   da rodada automatica de mangas tenta de
#   novo ate 3 vezes antes de desistir, em
#   vez de falhar de primeira.
# Nada automatico nasce ligado e nenhuma
# opcao mudou de chave, valor ou padrao.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 357\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 357 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


def trocar(texto, velho, novo, onde):
    if novo in texto:
        return texto
    if texto.count(velho) != 1:
        print(f"Ancora nao unica em {onde}: {velho[:60]}")
        sys.exit(1)
    return texto.replace(velho, novo, 1)


# Estado da atualizacao automatica: arquivo
# novo, dono do desfecho gravado e da leitura
# do WorkManager pros dois lados.
criar(
    "app/src/main/java/eu/kanade/tachiyomi/data/library/"
    "EstadoAtualizacaoAutomatica.kt",
    "// INKVERSE pacote 358 (plano 2027, item 1):\n"
    "// estado da atualizacao automatica pra tela\n"
    "// de Configuracoes -> Biblioteca mostrar, nos\n"
    "// dois lados. O agendamento em si continua\n"
    "// onde estava (LibraryUpdateWorker nos\n"
    "// mangas, AnimeAtualizacaoAutomatica nos\n"
    "// animes); aqui so o desfecho de cada rodada\n"
    "// automatica fica gravado e o estado do\n"
    "// WorkManager vira uma leitura so.\n"
    "package eu.kanade.tachiyomi.data.library\n"
    "\n"
    "import android.content.Context\n"
    "import androidx.work.WorkInfo\n"
    "import androidx.work.WorkManager\n"
    "import kotlinx.coroutines.flow.Flow\n"
    "import kotlinx.coroutines.flow.map\n"
    "\n"
    "data class EstadoAutomatica(\n"
    "    val rodando: Boolean = false,\n"
    "    val agendada: Boolean = false,\n"
    "    val tentativa: Int = 0,\n"
    "    val proximaMillis: Long = 0L,\n"
    "    val ultimoResultado: String = \"\",\n"
    "    val ultimaMillis: Long = 0L,\n"
    ")\n"
    "\n"
    "object EstadoAtualizacaoAutomatica {\n"
    "\n"
    "    const val LADO_MANGA = \"manga\"\n"
    "    const val LADO_ANIME = \"anime\"\n"
    "\n"
    "    const val CONCLUIDA = \"concluida\"\n"
    "    const val FALHOU = \"falhou\"\n"
    "    const val TENTAR_DE_NOVO = \"tentar_de_novo\"\n"
    "\n"
    "    private const val PREFS =\n"
    "        \"inkverse_atualizacao_automatica\"\n"
    "\n"
    "    // Mesmas tags dos trabalhos automaticos:\n"
    "    // WORK_NAME_AUTO do LibraryUpdateWorker e\n"
    "    // NOME_TRABALHO do AnimeAtualizacaoAutomatica.\n"
    "    private fun tag(lado: String): String {\n"
    "        return if (lado == LADO_ANIME) {\n"
    "            \"inkverse_anime_atualizacao_automatica\"\n"
    "        } else {\n"
    "            \"LibraryUpdate-auto\"\n"
    "        }\n"
    "    }\n"
    "\n"
    "    // Desfecho de cada rodada automatica, com o\n"
    "    // horario. Rodada manual nao chama aqui.\n"
    "    fun registrar(\n"
    "        context: Context,\n"
    "        lado: String,\n"
    "        resultado: String,\n"
    "    ) {\n"
    "        runCatching {\n"
    "            context.applicationContext\n"
    "                .getSharedPreferences(\n"
    "                    PREFS,\n"
    "                    Context.MODE_PRIVATE,\n"
    "                )\n"
    "                .edit()\n"
    "                .putString(lado + \"_resultado\", resultado)\n"
    "                .putLong(\n"
    "                    lado + \"_quando\",\n"
    "                    System.currentTimeMillis(),\n"
    "                )\n"
    "                .apply()\n"
    "        }\n"
    "    }\n"
    "\n"
    "    // Estado vivo: rodando, agendada, proxima\n"
    "    // hora e numero da tentativa vem do\n"
    "    // WorkManager; o desfecho da ultima rodada\n"
    "    // vem do gravado acima.\n"
    "    fun fluxo(\n"
    "        context: Context,\n"
    "        lado: String,\n"
    "    ): Flow<EstadoAutomatica> {\n"
    "        val app = context.applicationContext\n"
    "        return WorkManager.getInstance(app)\n"
    "            .getWorkInfosByTagFlow(tag(lado))\n"
    "            .map { infos -> montar(app, lado, infos) }\n"
    "    }\n"
    "\n"
    "    private fun montar(\n"
    "        context: Context,\n"
    "        lado: String,\n"
    "        infos: List<WorkInfo>,\n"
    "    ): EstadoAutomatica {\n"
    "        val rodando = infos.any {\n"
    "            it.state == WorkInfo.State.RUNNING\n"
    "        }\n"
    "        val naFila = infos.filter {\n"
    "            it.state == WorkInfo.State.ENQUEUED ||\n"
    "                it.state == WorkInfo.State.BLOCKED\n"
    "        }\n"
    "        val proxima = naFila\n"
    "            .map { it.nextScheduleTimeMillis }\n"
    "            .filter { it > 0L && it != Long.MAX_VALUE }\n"
    "            .minOrNull() ?: 0L\n"
    "        val guardado = context.getSharedPreferences(\n"
    "            PREFS,\n"
    "            Context.MODE_PRIVATE,\n"
    "        )\n"
    "        return EstadoAutomatica(\n"
    "            rodando = rodando,\n"
    "            agendada = naFila.isNotEmpty(),\n"
    "            tentativa = naFila\n"
    "                .maxOfOrNull { it.runAttemptCount } ?: 0,\n"
    "            proximaMillis = proxima,\n"
    "            ultimoResultado = guardado\n"
    "                .getString(lado + \"_resultado\", \"\") ?: \"\",\n"
    "            ultimaMillis = guardado\n"
    "                .getLong(lado + \"_quando\", 0L),\n"
    "        )\n"
    "    }\n"
    "}\n",
    "object EstadoAtualizacaoAutomatica",
)

# Mangas: backoff exponencial, falha da
# rodada automatica tentando de novo ate 3
# vezes e desfecho gravado.
caminho = raiz / (
    "app/src/main/java/eu/kanade/tachiyomi/data/library/"
    "LibraryUpdateWorker.kt"
)
texto = caminho.read_text(encoding="utf-8")
texto = trocar(
    texto,
    "                    .setBackoffCriteria(BackoffPolicy.LINEAR, 10, TimeUnit.MINUTES)\n",
    "                    .setBackoffCriteria(\n"
    "                        BackoffPolicy.EXPONENTIAL,\n"
    "                        10,\n"
    "                        TimeUnit.MINUTES,\n"
    "                    )\n",
    "Mangas backoff periodico",
)
texto = trocar(
    texto,
    "                        .setBackoffCriteria(\n"
    "                            BackoffPolicy.LINEAR,\n",
    "                        .setBackoffCriteria(\n"
    "                            BackoffPolicy.EXPONENTIAL,\n",
    "Mangas backoff atrasada",
)
texto = trocar(
    texto,
    "        if (tags.contains(WORK_NAME_AUTO)) {\n",
    "        val automatica = tags.contains(WORK_NAME_AUTO)\n"
    "        if (automatica) {\n",
    "Mangas automatica",
)
texto = trocar(
    texto,
    "                if ((DEVICE_ONLY_ON_WIFI in restrictions) && !context.isConnectedToWifi()) {\n"
    "                    return Result.retry()\n",
    "                if ((DEVICE_ONLY_ON_WIFI in restrictions) && !context.isConnectedToWifi()) {\n"
    "                    EstadoAtualizacaoAutomatica.registrar(\n"
    "                        context,\n"
    "                        EstadoAtualizacaoAutomatica.LADO_MANGA,\n"
    "                        EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,\n"
    "                    )\n"
    "                    return Result.retry()\n",
    "Mangas retry wifi",
)
texto = trocar(
    texto,
    "            if (context.workManager.isRunning(WORK_NAME_MANUAL)) {\n"
    "                return Result.retry()\n",
    "            if (context.workManager.isRunning(WORK_NAME_MANUAL)) {\n"
    "                EstadoAtualizacaoAutomatica.registrar(\n"
    "                    context,\n"
    "                    EstadoAtualizacaoAutomatica.LADO_MANGA,\n"
    "                    EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,\n"
    "                )\n"
    "                return Result.retry()\n",
    "Mangas retry manual rodando",
)
texto = trocar(
    texto,
    "                updateChapterList()\n"
    "                Result.success()\n",
    "                updateChapterList()\n"
    "                if (automatica) {\n"
    "                    EstadoAtualizacaoAutomatica.registrar(\n"
    "                        context,\n"
    "                        EstadoAtualizacaoAutomatica.LADO_MANGA,\n"
    "                        EstadoAtualizacaoAutomatica.CONCLUIDA,\n"
    "                    )\n"
    "                }\n"
    "                Result.success()\n",
    "Mangas concluida",
)
texto = trocar(
    texto,
    "                } else {\n"
    "                    logcat(LogPriority.ERROR, e)\n"
    "                    Result.failure()\n"
    "                }\n",
    "                } else {\n"
    "                    logcat(LogPriority.ERROR, e)\n"
    "                    // INKVERSE pacote 358: falha da rodada\n"
    "                    // automatica tenta de novo com backoff\n"
    "                    // exponencial ate 3 vezes, em vez de\n"
    "                    // desistir de primeira.\n"
    "                    if (automatica && runAttemptCount < 3) {\n"
    "                        EstadoAtualizacaoAutomatica.registrar(\n"
    "                            context,\n"
    "                            EstadoAtualizacaoAutomatica.LADO_MANGA,\n"
    "                            EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,\n"
    "                        )\n"
    "                        Result.retry()\n"
    "                    } else {\n"
    "                        if (automatica) {\n"
    "                            EstadoAtualizacaoAutomatica.registrar(\n"
    "                                context,\n"
    "                                EstadoAtualizacaoAutomatica.LADO_MANGA,\n"
    "                                EstadoAtualizacaoAutomatica.FALHOU,\n"
    "                            )\n"
    "                        }\n"
    "                        Result.failure()\n"
    "                    }\n"
    "                }\n",
    "Mangas falha",
)
caminho.write_text(texto, encoding="utf-8")

# Animes: backoff exponencial e desfecho
# gravado no worker automatico.
caminho = raiz / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeAtualizacaoAutomatica.kt"
)
texto = caminho.read_text(encoding="utf-8")
texto = trocar(
    texto,
    "import eu.kanade.tachiyomi.data.notification.NotificationReceiver\n",
    "import eu.kanade.tachiyomi.data.library.EstadoAtualizacaoAutomatica\n"
    "import eu.kanade.tachiyomi.data.notification.NotificationReceiver\n",
    "Animes import",
)
texto = trocar(
    texto,
    "                .setBackoffCriteria(BackoffPolicy.LINEAR, 10, TimeUnit.MINUTES)\n",
    "                .setBackoffCriteria(\n"
    "                    BackoffPolicy.EXPONENTIAL,\n"
    "                    10,\n"
    "                    TimeUnit.MINUTES,\n"
    "                )\n",
    "Animes backoff",
)
texto = trocar(
    texto,
    "        if (AnimeAtualizador.estado.value.rodando) return Result.retry()\n",
    "        if (AnimeAtualizador.estado.value.rodando) {\n"
    "            EstadoAtualizacaoAutomatica.registrar(\n"
    "                applicationContext,\n"
    "                EstadoAtualizacaoAutomatica.LADO_ANIME,\n"
    "                EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,\n"
    "            )\n"
    "            return Result.retry()\n"
    "        }\n",
    "Animes retry manual rodando",
)
texto = trocar(
    texto,
    "        if (!comecou) return Result.retry()\n",
    "        if (!comecou) {\n"
    "            EstadoAtualizacaoAutomatica.registrar(\n"
    "                applicationContext,\n"
    "                EstadoAtualizacaoAutomatica.LADO_ANIME,\n"
    "                EstadoAtualizacaoAutomatica.TENTAR_DE_NOVO,\n"
    "            )\n"
    "            return Result.retry()\n"
    "        }\n",
    "Animes retry nao comecou",
)
texto = trocar(
    texto,
    "        // Erro de fonte nao vira nova tentativa: a proxima\n"
    "        // rodada do intervalo tenta de novo sozinha.\n"
    "        return Result.success()\n",
    "        // Erro de fonte nao vira nova tentativa: a proxima\n"
    "        // rodada do intervalo tenta de novo sozinha.\n"
    "        if (!AnimeAtualizador.estado.value.rodando) {\n"
    "            EstadoAtualizacaoAutomatica.registrar(\n"
    "                applicationContext,\n"
    "                EstadoAtualizacaoAutomatica.LADO_ANIME,\n"
    "                EstadoAtualizacaoAutomatica.CONCLUIDA,\n"
    "            )\n"
    "        }\n"
    "        return Result.success()\n",
    "Animes concluida",
)
caminho.write_text(texto, encoding="utf-8")

# Tela: estado nos dois grupos da Biblioteca.
caminho = raiz / (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsLibraryScreen.kt"
)
texto = caminho.read_text(encoding="utf-8")
# Cada import entra separado, ancorado no
# vizinho seguinte, pra estado parcial com um
# import removido convergir sem duplicar.
for linha, antes in [
    (
        "import eu.kanade.tachiyomi.data.library."
        "EstadoAtualizacaoAutomatica\n",
        "import eu.kanade.tachiyomi.data.library.LibraryUpdateWorker\n",
    ),
    (
        "import eu.kanade.tachiyomi.data.library.EstadoAutomatica\n",
        "import eu.kanade.tachiyomi.data.library."
        "EstadoAtualizacaoAutomatica\n",
    ),
    (
        "import eu.kanade.presentation.util.relativeTimeSpanString\n",
        "import eu.kanade.tachiyomi.data.library.EstadoAutomatica\n",
    ),
]:
    if linha not in texto:
        texto = trocar(texto, antes, linha + antes, "Biblioteca imports")
# Mangas: coleta o estado e mostra no grupo.
texto = trocar(
    texto,
    "        val included by autoUpdateCategoriesPref.collectAsState()\n",
    "        val estadoAutomatica by remember(context) {\n"
    "            EstadoAtualizacaoAutomatica.fluxo(\n"
    "                context,\n"
    "                EstadoAtualizacaoAutomatica.LADO_MANGA,\n"
    "            )\n"
    "        }.collectAsState(initial = EstadoAutomatica())\n"
    "        val included by autoUpdateCategoriesPref.collectAsState()\n",
    "Biblioteca estado mangas",
)
texto = trocar(
    texto,
    "                Preference.PreferenceItem.InfoPreference(\n"
    "                    stringResource(MR.strings.ink_automatico_info),\n"
    "                ),\n",
    "                Preference.PreferenceItem.InfoPreference(\n"
    "                    stringResource(MR.strings.ink_automatico_info),\n"
    "                ),\n"
    "                Preference.PreferenceItem.TextPreference(\n"
    "                    title = stringResource(\n"
    "                        MR.strings.ink_automatica_estado_titulo,\n"
    "                    ),\n"
    "                    subtitle = textoEstadoAutomatica(\n"
    "                        estadoAutomatica,\n"
    "                        autoUpdateInterval > 0,\n"
    "                    ),\n"
    "                ),\n",
    "Biblioteca linha estado mangas",
)
# Animes: mesma linha no grupo deles, com a
# preferencia lembrada pra tela reagir ao
# interruptor.
texto = trocar(
    texto,
    "    ): Preference.PreferenceGroup {\n"
    "        return Preference.PreferenceGroup(\n"
    "            title = stringResource(MR.strings.ink_anime_atualizacao_automatica_grupo),\n",
    "    ): Preference.PreferenceGroup {\n"
    "        val prefLigadaAnime = remember(context) {\n"
    "            AnimeAtualizacaoAutomatica.prefLigada(context)\n"
    "        }\n"
    "        val ligadaAnime by prefLigadaAnime.collectAsState()\n"
    "        val estadoAutomatica by remember(context) {\n"
    "            EstadoAtualizacaoAutomatica.fluxo(\n"
    "                context,\n"
    "                EstadoAtualizacaoAutomatica.LADO_ANIME,\n"
    "            )\n"
    "        }.collectAsState(initial = EstadoAutomatica())\n"
    "        return Preference.PreferenceGroup(\n"
    "            title = stringResource(MR.strings.ink_anime_atualizacao_automatica_grupo),\n",
    "Biblioteca estado animes",
)
texto = trocar(
    texto,
    "                Preference.PreferenceItem.InfoPreference(\n"
    "                    stringResource(MR.strings.ink_anime_atualizacao_automatica_info),\n"
    "                ),\n",
    "                Preference.PreferenceItem.InfoPreference(\n"
    "                    stringResource(MR.strings.ink_anime_atualizacao_automatica_info),\n"
    "                ),\n"
    "                Preference.PreferenceItem.TextPreference(\n"
    "                    title = stringResource(\n"
    "                        MR.strings.ink_automatica_estado_titulo,\n"
    "                    ),\n"
    "                    subtitle = textoEstadoAutomatica(\n"
    "                        estadoAutomatica,\n"
    "                        ligadaAnime,\n"
    "                    ),\n"
    "                ),\n",
    "Biblioteca linha estado animes",
)
texto = trocar(
    texto,
    "                    preference = AnimeAtualizacaoAutomatica.prefLigada(context),\n",
    "                    preference = prefLigadaAnime,\n",
    "Biblioteca interruptor animes",
)
# Texto do estado, um so pros dois lados.
if "private fun textoEstadoAutomatica" not in texto:
    funcao = (
        "\n"
        "    // INKVERSE pacote 358 (plano 2027, item 1):\n"
        "    // estado da atualizacao automatica em\n"
        "    // linguagem simples, igual nos dois lados.\n"
        "    @Composable\n"
        "    private fun textoEstadoAutomatica(\n"
        "        estado: EstadoAutomatica,\n"
        "        ligada: Boolean,\n"
        "    ): String {\n"
        "        val agora = System.currentTimeMillis()\n"
        "        val atual = when {\n"
        "            estado.rodando -> stringResource(\n"
        "                MR.strings.ink_automatica_rodando,\n"
        "            )\n"
        "            !ligada -> stringResource(MR.strings.disabled)\n"
        "            estado.tentativa > 0 &&\n"
        "                estado.proximaMillis > agora ->\n"
        "                stringResource(\n"
        "                    MR.strings.ink_automatica_tentativa,\n"
        "                    relativeTimeSpanString(\n"
        "                        estado.proximaMillis,\n"
        "                    ),\n"
        "                    estado.tentativa + 1,\n"
        "                )\n"
        "            estado.agendada &&\n"
        "                estado.proximaMillis > agora ->\n"
        "                stringResource(\n"
        "                    MR.strings.ink_automatica_agendada,\n"
        "                    relativeTimeSpanString(\n"
        "                        estado.proximaMillis,\n"
        "                    ),\n"
        "                )\n"
        "            else -> stringResource(\n"
        "                MR.strings.ink_automatica_aguardando,\n"
        "            )\n"
        "        }\n"
        "        val ultima = when {\n"
        "            estado.ultimaMillis <= 0L -> stringResource(\n"
        "                MR.strings.ink_automatica_nunca,\n"
        "            )\n"
        "            estado.ultimoResultado ==\n"
        "                EstadoAtualizacaoAutomatica.CONCLUIDA ->\n"
        "                stringResource(\n"
        "                    MR.strings.ink_automatica_ultima_concluida,\n"
        "                    relativeTimeSpanString(\n"
        "                        estado.ultimaMillis,\n"
        "                    ),\n"
        "                )\n"
        "            estado.ultimoResultado ==\n"
        "                EstadoAtualizacaoAutomatica.FALHOU ->\n"
        "                stringResource(\n"
        "                    MR.strings.ink_automatica_ultima_falhou,\n"
        "                    relativeTimeSpanString(\n"
        "                        estado.ultimaMillis,\n"
        "                    ),\n"
        "                )\n"
        "            else -> \"\"\n"
        "        }\n"
        "        return if (ultima.isEmpty()) {\n"
        "            atual\n"
        "        } else {\n"
        "            atual + \" · \" + ultima\n"
        "        }\n"
        "    }\n"
    )
    base = texto.rstrip()
    if not base.endswith("}"):
        print("Fim inesperado na Biblioteca; abortando.")
        sys.exit(1)
    texto = base[:-1].rstrip() + "\n" + funcao + "}\n"
caminho.write_text(texto, encoding="utf-8")

# Textos novos nos tres idiomas, um a um pra
# convergir de estado parcial sem duplicar.
TEXTOS = {
    "base": [
        ("ink_automatica_estado_titulo", "Automatic update status"),
        ("ink_automatica_rodando", "Running now"),
        ("ink_automatica_agendada", "Scheduled · next %s"),
        (
            "ink_automatica_aguardando",
            "Scheduled · waiting for conditions (network/battery)",
        ),
        (
            "ink_automatica_tentativa",
            "Last try did not work · trying again %1$s (try %2$d)",
        ),
        (
            "ink_automatica_ultima_concluida",
            "Last round finished %s",
        ),
        ("ink_automatica_ultima_falhou", "Last round failed %s"),
        ("ink_automatica_nunca", "Has not run on its own yet"),
    ],
    "pt-rBR": [
        (
            "ink_automatica_estado_titulo",
            "Estado da atualização automática",
        ),
        ("ink_automatica_rodando", "Em andamento agora"),
        ("ink_automatica_agendada", "Agendada · próxima %s"),
        (
            "ink_automatica_aguardando",
            "Agendada · aguardando condições (rede/bateria)",
        ),
        (
            "ink_automatica_tentativa",
            "Não deu na última tentativa · tenta de novo %1$s (tentativa %2$d)",
        ),
        (
            "ink_automatica_ultima_concluida",
            "Última rodada concluída %s",
        ),
        ("ink_automatica_ultima_falhou", "Última rodada falhou %s"),
        ("ink_automatica_nunca", "Ainda não rodou sozinha"),
    ],
    "pt": [
        (
            "ink_automatica_estado_titulo",
            "Estado da atualização automática",
        ),
        ("ink_automatica_rodando", "Em andamento agora"),
        ("ink_automatica_agendada", "Agendada · próxima %s"),
        (
            "ink_automatica_aguardando",
            "Agendada · aguardando condições (rede/bateria)",
        ),
        (
            "ink_automatica_tentativa",
            "Não deu na última tentativa · tenta de novo %1$s (tentativa %2$d)",
        ),
        (
            "ink_automatica_ultima_concluida",
            "Última rodada concluída %s",
        ),
        ("ink_automatica_ultima_falhou", "Última rodada falhou %s"),
        ("ink_automatica_nunca", "Ainda não rodou sozinha"),
    ],
}
for idioma, lista in TEXTOS.items():
    caminho = raiz / (
        "i18n/src/commonMain/moko-resources/"
        + idioma + "/strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    for indice, (chave, valor) in enumerate(lista):
        if 'name="' + chave + '"' in texto:
            continue
        linha = (
            '    <string name="' + chave + '">'
            + valor + "</string>\n"
        )
        # Depois do texto anterior da lista, pra
        # estado parcial convergir na mesma ordem.
        anterior = None
        if indice > 0:
            chave_ant, valor_ant = lista[indice - 1]
            anterior = (
                '    <string name="' + chave_ant + '">'
                + valor_ant + "</string>\n"
            )
        if anterior is not None and anterior in texto:
            texto = texto.replace(
                anterior, anterior + linha, 1
            )
        elif texto.count("</resources>") == 1:
            texto = texto.replace(
                "</resources>", linha + "</resources>", 1
            )
        else:
            print(f"strings.xml inesperado: {idioma}")
            sys.exit(1)
    caminho.write_text(texto, encoding="utf-8")

criar(
    "docs/architecture/INKVERSE-PLANO-2027-ESTADO-AUTOMATICA-358.md",
    "# Plano 2027 - estado da atualizacao automatica (358)\n"
    "\n"
    "\"Proxima\" de 2027-01-02 09:01, continuando a\n"
    "fila registrada depois do 357. O plano 2027\n"
    "foi registrado no pacote 267; o item 3 (busca\n"
    "mantendo estado) fechou no 276 e cores\n"
    "dinamicas continuam fora, porque brigam com\n"
    "roxo/ciano e preto absoluto.\n"
    "\n"
    "Conferido no codigo atual: o agendamento\n"
    "existe dos dois lados (LibraryUpdateWorker\n"
    "nos mangas, AnimeAtualizacaoAutomatica nos\n"
    "animes, garantido ao abrir o app no 299) e o\n"
    "retry ja tinha backoff, mas linear de 10\n"
    "minutos e, no manga, falha da rodada\n"
    "automatica virava Result.failure() sem nova\n"
    "tentativa. A tela nao mostrava estado nenhum.\n"
    "\n"
    "Entrou (item 1 do plano):\n"
    "\n"
    "- Estado na tela, nos dois grupos de\n"
    "  Configuracoes -> Biblioteca: desligada, em\n"
    "  andamento, agendada com a proxima hora,\n"
    "  aguardando condicoes, nao deu e tenta de\n"
    "  novo com hora e numero da tentativa, e a\n"
    "  ultima rodada concluida ou falhou com o\n"
    "  horario. Estado do WorkManager pela tag do\n"
    "  trabalho automatico de cada lado, mais o\n"
    "  desfecho gravado de cada rodada automatica\n"
    "  (EstadoAtualizacaoAutomatica, arquivo novo).\n"
    "- Backoff conferido e reforcado: linear de 10\n"
    "  minutos vira exponencial de 10 minutos nos\n"
    "  dois lados (10, 20, 40..., teto do proprio\n"
    "  WorkManager), e falha da rodada automatica\n"
    "  de mangas tenta de novo ate 3 vezes antes\n"
    "  de desistir.\n"
    "- Rodada manual nao grava desfecho e nada\n"
    "  automatico nasce ligado; nenhuma opcao\n"
    "  mudou de chave, valor ou padrao.\n"
    "- Limite honesto: agendamento periodico que\n"
    "  ja existe mantem o backoff linear ate ser\n"
    "  refeito (mudar uma opcao reagenda com o\n"
    "  exponencial); nao trocamos a politica pra\n"
    "  nao reiniciar o relogio do intervalo a\n"
    "  cada abertura (pacote 299).\n"
    "\n"
    "Fila registrada que ainda falta: itens do\n"
    "plano 2027 (origem/assinatura no dialogo de\n"
    "extensao nao confiavel; auditoria de\n"
    "acessibilidade das telas principais;\n"
    "medicoes antes/depois; validacao no aparelho\n"
    "pelo checklist com matriz de estados) e\n"
    "filas das referencias/Hikari.\n",
    "estado da atualizacao automatica (358)",
)

# CHANGELOG: secao propria, com guarda.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 358\n" not in texto:
    texto = texto.rstrip() + (
        "\n\n## INKVERSE pacote 358\n"
        "- Plano 2027, item 1: estado da atualizacao\n"
        "  automatica na tela (Configuracoes ->\n"
        "  Biblioteca, mangas e animes: desligada, em\n"
        "  andamento, agendada com proxima hora,\n"
        "  aguardando condicoes, tentativa com hora e\n"
        "  numero, ultima rodada concluida/falhou) e\n"
        "  retry com backoff conferido: exponencial de\n"
        "  10 minutos nos dois lados e falha automatica\n"
        "  de mangas tentando ate 3 vezes.\n"
    )
    changelog.write_text(texto, encoding="utf-8")

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Agora dá pra ver o estado da atualização automática"
if guarda not in texto:
    item = (
        "- " + guarda + " em Configurações, "
        "Biblioteca, nos mangás e nos animes: se está "
        "desligada, rodando, agendada e pra quando, "
        "esperando rede ou bateria, tentando de novo "
        "depois de não dar, e quando foi a última "
        "rodada e se ela terminou ou falhou. E quando "
        "a rodada automática não dá, ela espera cada "
        "vez mais antes de tentar de novo, em vez de "
        "desistir de primeira.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "You can now see the automatic update status" not in texto:
    item = (
        "- You can now see the automatic update status "
        "in Settings, Library, for manga and anime: "
        "whether it is off, running, scheduled and for "
        "when, waiting for network or battery, trying "
        "again after a failed try, and when the last "
        "round was and whether it finished or failed. "
        "And when an automatic round does not work, it "
        "waits longer each time before trying again, "
        "instead of giving up on the first try.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 358 aplicado.")
