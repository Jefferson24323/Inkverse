# INKVERSE - pacote-auditoria-33-atualizacao-automatica-anime
#
# Atualizacao automatica da biblioteca de animes em segundo
# plano (item 6 da lista de paridade do Jefferson, prioridade
# 1), reusando o AnimeAtualizador manual do pacote 26.
# Referencias AniZen/Aniyomi (Apache 2.0) e o agendamento de
# mangas do proprio app (LibraryUpdateWorker): comportamento
# adaptado com codigo proprio, credito ja esta no README.
#
# - DESLIGADO por padrao. Ligando em Configuracoes ->
#   Biblioteca -> "Animes: atualizacao automatica", agenda
#   trabalho periodico do WorkManager (6h/12h/24h, padrao
#   12h) com as mesmas protecoes do manga: bateria nao baixa,
#   rede conforme a preferencia (so Wi-Fi ligado por padrao,
#   transporte Wi-Fi no Android 9+ e rede nao tarifada como
#   reserva) e espera crescente (backoff linear de 10 min)
#   quando tenta de novo.
# - Escopo padrao "que estou assistindo" (opcao biblioteca
#   toda) e teto por rodada (padrao 100, opcoes 50/100/200/
#   500): a biblioteca dele tem ~94 mil animes, entao nenhuma
#   rodada automatica sai sem limite.
# - Se a atualizacao manual ja estiver rodando, a automatica
#   nao roda junto: devolve "tentar de novo" pro WorkManager
#   (mesmo padrao do manga). Erro de fonte nao vira
#   notificacao nem tentativa repetida.
# - Notificacao so quando encontra episodio novo, em canal
#   proprio, com a quantidade; tocar abre o app (o resultado
#   fica em Historico -> Atualizacoes, animes).
# - Cada opcao da tela reagenda de verdade na hora; abrir o
#   app garante o agendamento se estiver ligado (sem reiniciar
#   o relogio do intervalo a cada abertura).
#
# Construido sobre os pacotes 11 a 30b; aplicar um de cada vez
# (o workflow roda os pacote*.py da raiz em ordem alfabetica).
# Arquivos: cria AnimeAtualizacaoAutomatica.kt, edita a tela
# Configuracoes -> Biblioteca e o ponto de abertura do app
# (App.kt). Nao toca AnimeBrowseTab, AnimeDetailsScreen,
# AnimeBanco nem AnimeAtualizacoes. Idempotente: rodar de
# novo nao duplica nem quebra, inclusive de estado
# parcialmente aplicado. Nao compila aqui; a compilacao real
# e no Montar INKVERSE.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {
    "config_biblioteca": "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsLibraryScreen.kt",
    "app": "app/src/main/java/eu/kanade/tachiyomi/App.kt",
}

textos = {}
for chave, caminho in ARQUIVOS.items():
    alvo = RAIZ / caminho
    if not alvo.exists():
        print(caminho, "nao encontrado; rode na raiz do repositorio.")
        sys.exit(1)
    textos[chave] = alvo.read_text(encoding="utf-8")

originais = dict(textos)


def trocar(chave, antigo, novo, rotulo, vezes=1):
    if novo in textos[chave]:
        print("ja aplicado:", rotulo)
        return
    if antigo not in textos[chave]:
        print("AVISO: trecho nao encontrado:", rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo, vezes)
    print("aplicado:", rotulo)


CONTEUDO_AUTOMATICA = r"""
package eu.kanade.tachiyomi.ui.browse.anime

import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import eu.kanade.tachiyomi.util.system.buildNotificationChannel
import eu.kanade.tachiyomi.util.system.notificationBuilder
import eu.kanade.tachiyomi.util.system.notify
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import tachiyomi.core.common.preference.Preference
import java.util.concurrent.TimeUnit

// INKVERSE (auditoria 33) - atualizacao automatica da
// biblioteca de animes, no padrao AniZen/Aniyomi e espelhando
// o agendamento de mangas do app (LibraryUpdateWorker):
// trabalho periodico do WorkManager, bateria nao baixa, rede
// conforme a preferencia e espera crescente ao tentar de
// novo. Desligado por padrao e sempre com teto por rodada,
// porque a biblioteca pode ter dezenas de milhares de
// animes. A busca em si e a mesma da atualizacao manual
// (AnimeAtualizador, pacote 26); aqui so agenda, espera e
// avisa quando acha episodio novo.
data class ConfigAtualizacaoAutomaticaAnimes(
    val ligada: Boolean,
    val intervaloHoras: Int,
    val somenteAssistindo: Boolean,
    val limite: Int,
    val somenteWifi: Boolean,
)

object AnimeAtualizacaoAutomatica {

    private const val PREFS = "inkverse_anime"
    private const val NOME_TRABALHO = "inkverse_anime_atualizacao_automatica"
    private const val CANAL_ID = "anime_atualizacoes_channel"
    private const val ID_NOTIFICACAO = -804

    private val INTERVALOS = setOf(6, 12, 24)
    private val LIMITES = setOf(50, 100, 200, 500)

    private fun prefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    // Le tudo ja validando: valor fora das opcoes da tela de
    // configuracoes volta pro padrao seguro.
    fun ler(context: Context): ConfigAtualizacaoAutomaticaAnimes {
        val guardado = prefs(context)
        return ConfigAtualizacaoAutomaticaAnimes(
            ligada = guardado.getBoolean("atualizacao_automatica_ligada", false),
            intervaloHoras = guardado
                .getInt("atualizacao_automatica_intervalo_horas", 12)
                .takeIf { it in INTERVALOS } ?: 12,
            somenteAssistindo = guardado
                .getBoolean("atualizacao_automatica_somente_assistindo", true),
            limite = guardado
                .getInt("atualizacao_automatica_limite", 100)
                .takeIf { it in LIMITES } ?: 100,
            somenteWifi = guardado
                .getBoolean("atualizacao_automatica_somente_wifi", true),
        )
    }

    fun prefLigada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "atualizacao_automatica_ligada", false)
    }

    fun prefIntervaloHoras(context: Context): Preference<Int> {
        return prefInteiro(context, "atualizacao_automatica_intervalo_horas", 12)
    }

    fun prefSomenteAssistindo(context: Context): Preference<Boolean> {
        return prefInterruptor(
            context,
            "atualizacao_automatica_somente_assistindo",
            true,
        )
    }

    fun prefLimite(context: Context): Preference<Int> {
        return prefInteiro(context, "atualizacao_automatica_limite", 100)
    }

    fun prefSomenteWifi(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "atualizacao_automatica_somente_wifi", true)
    }

    // Mudou alguma opcao na tela: o agendamento novo vale ja
    // (UPDATE substitui o trabalho periodico existente) e
    // desligar cancela o trabalho.
    fun reagendar(context: Context) {
        agendar(context, ExistingPeriodicWorkPolicy.UPDATE)
    }

    // Abrir o app garante o agendamento se estiver ligado,
    // sem reiniciar o relogio do intervalo a cada abertura
    // (KEEP mantem o trabalho que ja existe).
    fun garantirAgendamento(context: Context) {
        agendar(context, ExistingPeriodicWorkPolicy.KEEP)
    }

    private fun agendar(
        context: Context,
        politica: ExistingPeriodicWorkPolicy,
    ) {
        try {
            val app = context.applicationContext
            val config = ler(app)
            val workManager = WorkManager.getInstance(app)
            if (!config.ligada) {
                workManager.cancelUniqueWork(NOME_TRABALHO)
                return
            }
            // Mesmas protecoes do manga: bateria nao baixa e,
            // so no Wi-Fi, transporte Wi-Fi no Android 9+ com
            // rede nao tarifada como reserva nos antigos.
            val pedidoRede = NetworkRequest.Builder().apply {
                removeCapability(NetworkCapabilities.NET_CAPABILITY_NOT_VPN)
                if (config.somenteWifi) {
                    addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                }
            }.build()
            val restricoes = Constraints.Builder()
                .setRequiredNetworkRequest(
                    pedidoRede,
                    if (config.somenteWifi) {
                        NetworkType.UNMETERED
                    } else {
                        NetworkType.CONNECTED
                    },
                )
                .setRequiresBatteryNotLow(true)
                .build()
            val pedido = PeriodicWorkRequestBuilder<AnimeAtualizacaoAutomaticaWorker>(
                config.intervaloHoras.toLong(),
                TimeUnit.HOURS,
                10,
                TimeUnit.MINUTES,
            )
                .addTag(NOME_TRABALHO)
                .setConstraints(restricoes)
                .setBackoffCriteria(BackoffPolicy.LINEAR, 10, TimeUnit.MINUTES)
                .build()
            workManager.enqueueUniquePeriodicWork(
                NOME_TRABALHO,
                politica,
                pedido,
            )
        } catch (e: Exception) {
            // WorkManager indisponivel agora: a proxima abertura
            // do app garante o agendamento de novo.
        }
    }

    // Aviso so quando a rodada automatica acha episodio novo.
    // Erro de fonte nao avisa (fica na tela de Atualizacoes).
    internal fun avisarEpisodiosNovos(context: Context, novos: Int) {
        if (novos <= 0) return
        try {
            NotificationManagerCompat.from(context)
                .createNotificationChannelsCompat(
                    listOf(
                        buildNotificationChannel(
                            CANAL_ID,
                            NotificationManagerCompat.IMPORTANCE_DEFAULT,
                        ) {
                            setName("Episódios novos de anime")
                            setShowBadge(true)
                        },
                    ),
                )
            val texto = if (novos == 1) {
                "Encontrei 1 episódio novo. Toque pra abrir o " +
                    "INKVERSE e ver em Atualizações."
            } else {
                "Encontrei " + novos + " episódios novos. Toque " +
                    "pra abrir o INKVERSE e ver em Atualizações."
            }
            val notificacao = context.notificationBuilder(CANAL_ID) {
                setSmallIcon(android.R.drawable.stat_notify_sync)
                setContentTitle("Episódio novo de anime")
                setContentText(texto)
                setStyle(NotificationCompat.BigTextStyle().bigText(texto))
                setAutoCancel(true)
                intencaoAbrirApp(context)?.let { setContentIntent(it) }
            }.build()
            context.notify(ID_NOTIFICACAO, notificacao)
        } catch (e: Exception) {
            // Sem canal ou sem permissao, o aviso so nao
            // aparece; o episodio novo fica em Atualizacoes.
        }
    }

    private fun intencaoAbrirApp(context: Context): PendingIntent? {
        val intent = context.packageManager
            .getLaunchIntentForPackage(context.packageName)
            ?.apply {
                addFlags(
                    Intent.FLAG_ACTIVITY_NEW_TASK or
                        Intent.FLAG_ACTIVITY_CLEAR_TOP,
                )
            } ?: return null
        return PendingIntent.getActivity(
            context,
            ID_NOTIFICACAO,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or
                PendingIntent.FLAG_IMMUTABLE,
        )
    }

    private fun prefInteiro(
        context: Context,
        chave: String,
        padrao: Int,
    ): Preference<Int> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getInt(k, d) },
            gravar = { editor, k, valor -> editor.putInt(k, valor) },
        )
    }

    private fun prefInterruptor(
        context: Context,
        chave: String,
        padrao: Boolean,
    ): Preference<Boolean> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getBoolean(k, d) },
            gravar = { editor, k, valor -> editor.putBoolean(k, valor) },
        )
    }

    // Preferencia simples sobre o SharedPreferences do lado
    // anime, no formato que a tela de configuracoes espera
    // (mesmo padrao do player, pacote 27).
    private class PreferenciaLocal<T>(
        private val prefs: SharedPreferences,
        private val chave: String,
        private val padrao: T,
        private val ler: (SharedPreferences, String, T) -> T,
        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,
    ) : Preference<T> {
        private val fluxo = MutableStateFlow(get())

        override fun key(): String = chave

        override fun get(): T = ler(prefs, chave, padrao)

        override fun set(value: T) {
            val editor = prefs.edit()
            gravar(editor, chave, value)
            editor.apply()
            fluxo.value = value
        }

        override fun isSet(): Boolean = prefs.contains(chave)

        override fun delete() {
            prefs.edit().remove(chave).apply()
            fluxo.value = padrao
        }

        override fun defaultValue(): T = padrao

        override fun changes(): Flow<T> = fluxo

        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo
    }
}

// Trabalho periodico da atualizacao automatica: reusa o
// AnimeAtualizador manual e espera ele terminar, com teto de
// tempo. Se a manual ja estiver rodando, nao roda junto e
// pede pra tentar de novo depois (padrao do manga).
class AnimeAtualizacaoAutomaticaWorker(
    context: Context,
    params: WorkerParameters,
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val config = AnimeAtualizacaoAutomatica.ler(applicationContext)
        if (!config.ligada) return Result.success()
        if (AnimeAtualizador.estado.value.rodando) return Result.retry()

        val antes = AnimeAtualizador.estado.value
        AnimeAtualizador.iniciar(
            applicationContext,
            config.somenteAssistindo,
            config.limite,
        )

        // Espera a rodada comecar (ou terminar tao rapido que
        // nem deu pra ver rodando, ex.: nada pra verificar).
        var comecou = false
        repeat(30) {
            val estado = AnimeAtualizador.estado.value
            if (estado.rodando || estado != antes) {
                comecou = true
                return@repeat
            }
            delay(500)
        }
        if (!comecou) return Result.retry()

        // Teto de espera: o Android pode parar o trabalho em
        // segundo plano antes disso; o que ja foi encontrado
        // fica salvo e o aviso usa a contagem ate aqui.
        val teto = System.currentTimeMillis() + 20 * 60 * 1000L
        while (AnimeAtualizador.estado.value.rodando &&
            System.currentTimeMillis() < teto
        ) {
            delay(1000)
        }

        val novos = AnimeAtualizador.estado.value.novos
        if (novos > 0) {
            AnimeAtualizacaoAutomatica.avisarEpisodiosNovos(
                applicationContext,
                novos,
            )
        }
        // Erro de fonte nao vira nova tentativa: a proxima
        // rodada do intervalo tenta de novo sozinha.
        return Result.success()
    }
}
"""

NOVOS = {
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacaoAutomatica.kt": CONTEUDO_AUTOMATICA,
}

# --- arquivo novo -----------------------------------------------------
for caminho, conteudo in NOVOS.items():
    alvo = RAIZ / caminho
    if alvo.exists() and alvo.read_text(encoding="utf-8") == conteudo:
        print("ja aplicado:", caminho)
    else:
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8")
        print("gravado:", caminho)

# --- Configuracoes -> Biblioteca: secao de animes ---------------------
trocar(
    "config_biblioteca",
    "import androidx.compose.runtime.Composable\n",
    "import android.content.Context\n"
    "import androidx.compose.runtime.Composable\n",
    "configuracoes biblioteca: import do Context",
)
trocar(
    "config_biblioteca",
    "import eu.kanade.tachiyomi.data.library.LibraryUpdateWorker\n",
    "import eu.kanade.tachiyomi.data.library.LibraryUpdateWorker\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeAtualizacaoAutomatica\n",
    "configuracoes biblioteca: import da atualizacao automatica",
)
trocar(
    "config_biblioteca",
    "            getGlobalUpdateGroup(allCategories, libraryPreferences),\n"
    "            getBehaviorGroup(libraryPreferences),\n",
    "            getGlobalUpdateGroup(allCategories, libraryPreferences),\n"
    "            getGrupoAtualizacaoAutomaticaAnimes(context),\n"
    "            getBehaviorGroup(libraryPreferences),\n",
    "configuracoes biblioteca: secao de animes na lista",
)

GRUPO_ANIMES = '''    // INKVERSE (auditoria 33): atualizacao automatica da
    // biblioteca de animes, ao lado da de mangas. Desligada
    // por padrao e com teto por rodada; cada opcao reagenda
    // o trabalho periodico na hora (postado pra preferencia
    // nova ja estar gravada, igual as restricoes do manga).
    private fun getGrupoAtualizacaoAutomaticaAnimes(
        context: Context,
    ): Preference.PreferenceGroup {
        return Preference.PreferenceGroup(
            title = "Animes: atualização automática",
            preferenceItems = listOf(
                Preference.PreferenceItem.InfoPreference(
                    "Desligada por padrão. Ligando, o INKVERSE " +
                        "procura episódios novos sozinho no " +
                        "intervalo escolhido e só avisa se " +
                        "encontrar algum. O resultado fica em " +
                        "Histórico, na aba Atualizações dos animes.",
                ),
                Preference.PreferenceItem.SwitchPreference(
                    preference = AnimeAtualizacaoAutomatica.prefLigada(context),
                    title = "Atualizar animes automaticamente",
                    subtitle = "Procura episódios novos em segundo " +
                        "plano e avisa se achar",
                    onValueChanged = {
                        ContextCompat.getMainExecutor(context).execute {
                            AnimeAtualizacaoAutomatica.reagendar(context)
                        }
                        true
                    },
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = AnimeAtualizacaoAutomatica
                        .prefIntervaloHoras(context),
                    entries = mapOf(
                        6 to "A cada 6 horas",
                        12 to "A cada 12 horas (padrão)",
                        24 to "A cada 24 horas",
                    ),
                    title = "Intervalo",
                    subtitle = "De quanto em quanto tempo procurar: %s",
                    onValueChanged = {
                        ContextCompat.getMainExecutor(context).execute {
                            AnimeAtualizacaoAutomatica.reagendar(context)
                        }
                        true
                    },
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = AnimeAtualizacaoAutomatica
                        .prefSomenteAssistindo(context),
                    entries = mapOf(
                        true to "Que estou assistindo (padrão)",
                        false to "Biblioteca toda",
                    ),
                    title = "Quais animes verificar",
                    subtitle = "Escopo de cada rodada: %s",
                    onValueChanged = {
                        ContextCompat.getMainExecutor(context).execute {
                            AnimeAtualizacaoAutomatica.reagendar(context)
                        }
                        true
                    },
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = AnimeAtualizacaoAutomatica.prefLimite(context),
                    entries = mapOf(
                        50 to "50 animes",
                        100 to "100 animes (padrão)",
                        200 to "200 animes",
                        500 to "500 animes",
                    ),
                    title = "Limite por vez",
                    subtitle = "Máximo verificado em cada rodada: %s",
                    onValueChanged = {
                        ContextCompat.getMainExecutor(context).execute {
                            AnimeAtualizacaoAutomatica.reagendar(context)
                        }
                        true
                    },
                ),
                Preference.PreferenceItem.SwitchPreference(
                    preference = AnimeAtualizacaoAutomatica
                        .prefSomenteWifi(context),
                    title = "Só no Wi-Fi",
                    subtitle = "Ligado por padrão, pra não gastar " +
                        "dados móveis",
                    onValueChanged = {
                        ContextCompat.getMainExecutor(context).execute {
                            AnimeAtualizacaoAutomatica.reagendar(context)
                        }
                        true
                    },
                ),
            ),
        )
    }

'''
trocar(
    "config_biblioteca",
    "    @Composable\n"
    "    private fun getBehaviorGroup(\n",
    GRUPO_ANIMES
    + "    @Composable\n"
    "    private fun getBehaviorGroup(\n",
    "configuracoes biblioteca: grupo de atualizacao automatica",
)

# --- abertura do app: garantir o agendamento --------------------------
trocar(
    "app",
    "import eu.kanade.tachiyomi.ui.base.delegate.SecureActivityDelegate\n",
    "import eu.kanade.tachiyomi.ui.base.delegate.SecureActivityDelegate\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.AnimeAtualizacaoAutomatica\n",
    "app: import da atualizacao automatica",
)
trocar(
    "app",
    "        setupNotificationChannels()\n",
    "        setupNotificationChannels()\n\n"
    "        // INKVERSE (auditoria 33): se a atualizacao automatica\n"
    "        // de animes estiver ligada, garante o agendamento ao\n"
    "        // abrir o app, sem reiniciar o intervalo.\n"
    "        AnimeAtualizacaoAutomatica.garantirAgendamento(this)\n",
    "app: garantir agendamento ao abrir",
)

# --- gravar o que mudou -----------------------------------------------
for chave, caminho in ARQUIVOS.items():
    if textos[chave] != originais[chave]:
        (RAIZ / caminho).write_text(textos[chave], encoding="utf-8")
        print("gravado:", caminho)

print("Pacote 33 pronto. Agora rode o Montar INKVERSE.")
