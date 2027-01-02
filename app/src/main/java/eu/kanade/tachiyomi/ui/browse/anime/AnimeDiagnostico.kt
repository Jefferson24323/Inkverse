package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.presentation.more.settings.PreferenceScaffold
import eu.kanade.tachiyomi.BuildConfig
import eu.kanade.tachiyomi.data.library.MedicaoDesempenho
import eu.kanade.tachiyomi.data.library.MedicoesDesempenho
import eu.kanade.tachiyomi.extension.model.Extension
import eu.kanade.tachiyomi.util.system.copyToClipboard
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import mihon.app.di.appGraph
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.ContentCopy
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Share
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.util.Locale

// INKVERSE pacote 81 (item 43 do PDF de sugestoes): tela de
// diagnostico em Configuracoes -> Avancado, em linguagem
// simples, com o estado do que mais quebra: fontes instaladas
// e com erro, repositorios de anime lendo ou nao, downloads
// e espaco, contagens da biblioteca de animes e de mangas,
// versao do app e do Android e os erros conhecidos agora.
// Copiar/compartilhar manda o mesmo relatorio em texto, sem
// dado pessoal alem do que ja aparece na tela. Contagens
// diretas no banco, sem carregar a biblioteca inteira.

private data class RepositorioDiagnostico(
    val nome: String,
    val extensoes: Int?,
    val erro: String?,
)

// INKVERSE pacote 82 (item 44 do PDF de sugestoes): testar
// fontes de anime instaladas uma a uma, abrindo a listagem
// popular de cada uma com timeout proprio, e mostrar quais
// estao pegando, quais estao lentas e quais deram erro e por
// que. Poucas ao mesmo tempo pra nao sobrecarregar a rede nem
// as fontes; fonte 18+ escondida e fonte desativada ficam de
// fora, e nada e gravado (modo anonimo incluso).
private const val TESTE_AGUARDANDO = 0
private const val TESTE_RODANDO = 1
private const val TESTE_PEGANDO = 2
private const val TESTE_LENTA = 3
private const val TESTE_ERRO = 4
private const val TESTE_CANCELADO = 5
private const val TESTE_TIMEOUT_MS = 30_000L
private const val TESTE_LENTA_MS = 5_000L
private const val TESTES_AO_MESMO_TEMPO = 3

private data class TesteFonteDiagnostico(
    val fonteId: Long,
    val nome: String,
    val estado: Int = TESTE_AGUARDANDO,
    val detalhe: String = "",
    val segundos: Long = 0,
)

private data class DiagnosticoApp(
    val animesBiblioteca: Long,
    val episodiosAssistidos: Long,
    val historicoAnimes: Long,
    val mangasBiblioteca: Int,
    val extensoesAnimeInstaladas: Int,
    val fontesAnimeCarregadas: Int,
    val errosFontesAnime: List<ErroExtensaoAnime>,
    val fontesMangaCarregadas: Int,
    val fontesMangaComErro: List<Pair<String, String>>,
    val repositorios: List<RepositorioDiagnostico>?,
    val downloadsConcluidos: Int,
    val downloadsNaFila: Int,
    val downloadsComErro: List<Pair<String, String>>,
    val espacoUsadoBytes: Long,
    val espacoLivreBytes: Long,
    val medicoes: List<MedicaoDesempenho>,
)

@Composable
fun DiagnosticoScreen() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var diagnostico by remember { mutableStateOf<DiagnosticoApp?>(null) }
    var recarregar by remember { mutableIntStateOf(0) }
    val escopo = rememberCoroutineScope()
    var testes by remember {
        mutableStateOf<List<TesteFonteDiagnostico>>(emptyList())
    }
    var testando by remember { mutableStateOf(false) }
    var tarefaTeste by remember { mutableStateOf<Job?>(null) }
    var geracaoTeste by remember { mutableIntStateOf(0) }

    fun atualizarTeste(novo: TesteFonteDiagnostico, geracao: Int) {
        if (geracao != geracaoTeste) return
        testes = testes.map { atual ->
            if (atual.fonteId == novo.fonteId) novo else atual
        }
    }

    fun cancelarTeste() {
        geracaoTeste++
        tarefaTeste?.cancel()
        tarefaTeste = null
        testando = false
        testes = testes.map { atual ->
            if (atual.estado == TESTE_AGUARDANDO ||
                atual.estado == TESTE_RODANDO
            ) {
                atual.copy(estado = TESTE_CANCELADO)
            } else {
                atual
            }
        }
    }

    fun iniciarTeste() {
        geracaoTeste++
        val minhaGeracao = geracaoTeste
        tarefaTeste?.cancel()
        testando = true
        testes = emptyList()
        tarefaTeste = escopo.launch {
            try {
                AnimeFontes.carregar(context)
                val desativadas = context.getSharedPreferences(
                    AnimeFontes.PREFS_ANIME,
                    Context.MODE_PRIVATE,
                ).getStringSet("fontes_desativadas", emptySet())
                    .orEmpty()
                // Fonte 18+ escondida e fonte desativada nao
                // entram no teste, igual a busca global.
                val fontes = AnimeFontes.fontes.filter { carregada ->
                    !carregada.adulta &&
                        "fonte:" + carregada.id !in desativadas &&
                        carregada.pacote !in desativadas
                }
                if (minhaGeracao == geracaoTeste) {
                    testes = fontes.map { carregada ->
                        TesteFonteDiagnostico(
                            fonteId = carregada.id,
                            nome = carregada.nome,
                        )
                    }
                }
                val permissoes = Semaphore(TESTES_AO_MESMO_TEMPO)
                coroutineScope {
                    fontes.map { carregada ->
                        async {
                            permissoes.withPermit {
                                atualizarTeste(
                                    TesteFonteDiagnostico(
                                        fonteId = carregada.id,
                                        nome = carregada.nome,
                                        estado = TESTE_RODANDO,
                                    ),
                                    minhaGeracao,
                                )
                                atualizarTeste(
                                    testarUmaFonte(carregada),
                                    minhaGeracao,
                                )
                            }
                        }
                    }.awaitAll()
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao == geracaoTeste) {
                    testes = listOf(
                        TesteFonteDiagnostico(
                            fonteId = -1L,
                            nome = "",
                            estado = TESTE_ERRO,
                            detalhe = mensagemErroFonte(e)
                                .substringBefore("\n"),
                        ),
                    )
                }
            } finally {
                if (minhaGeracao == geracaoTeste) {
                    testando = false
                    tarefaTeste = null
                }
            }
        }
    }

    LaunchedEffect(recarregar) {
        diagnostico = null
        val base = runCatching { coletarDiagnostico(context) }.getOrNull()
        diagnostico = base
        if (base != null) {
            // Repositorios por ultimo: conferir cada loja leva
            // rede e pode demorar, a tela ja mostra o resto.
            val repositorios = conferirRepositorios(context)
            diagnostico = base.copy(repositorios = repositorios)
        }
    }

    val dados = diagnostico
    val relatorio = if (dados == null) {
        null
    } else {
        montarRelatorio(dados, testes)
    }
    val tituloDiagnostico =
        stringResource(MR.strings.ink_diagnostico)
    // INKVERSE pacote 352: exportar o mesmo
    // relatorio em arquivo .txt no lugar
    // que ele escolher. O texto ja sai sem
    // chave, token, senha nem lista da
    // biblioteca (montarRelatorio limpa).
    var relatorioExportar by remember {
        mutableStateOf<String?>(null)
    }
    val exportarLauncher =
        rememberLauncherForActivityResult(
            contract = ActivityResultContracts
                .CreateDocument("text/plain"),
        ) { uri ->
            val textoExportar = relatorioExportar
            relatorioExportar = null
            if (uri != null && textoExportar != null) {
                val gravou = runCatching {
                    context.contentResolver
                        .openOutputStream(uri)
                        ?.use { saida ->
                            saida.write(
                                textoExportar
                                    .toByteArray(
                                        Charsets.UTF_8,
                                    ),
                            )
                        } ?: error("sem saida")
                }.isSuccess
                context.toast(
                    if (gravou) {
                        MR.strings
                            .ink_diagnostico_exportado
                    } else {
                        MR.strings
                            .ink_diagnostico_exportar_erro
                    },
                )
            }
        }

    PreferenceScaffold(
        titleRes = MR.strings.ink_diagnostico,
        onBackPressed = navigator::pop,
        actions = {
            IconButton(onClick = { recarregar++ }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Refresh,
                    contentDescription = stringResource(
                        MR.strings.ink_diagnostico_atualizar,
                    ),
                )
            }
        },
        itemsProvider = {
            if (dados == null || relatorio == null) {
                listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_conferindo,
                        ),
                    ),
                )
            } else {
                gruposDiagnostico(
                    dados = dados,
                    testes = testes,
                    testando = testando,
                    onTestarFontes = {
                        if (testando) cancelarTeste() else iniciarTeste()
                    },
                    onCopiar = {
                        context.copyToClipboard(
                            tituloDiagnostico,
                            relatorio,
                        )
                        context.toast(
                            MR.strings.ink_diagnostico_relatorio_copiado,
                        )
                    },
                    onCompartilhar = {
                        val intent = Intent(Intent.ACTION_SEND).apply {
                            type = "text/plain"
                            putExtra(Intent.EXTRA_TEXT, relatorio)
                        }
                        runCatching {
                            context.startActivity(
                                Intent.createChooser(intent, null),
                            )
                        }
                    },
                    onApagarMedicoes = {
                        MedicoesDesempenho.apagar(context)
                        recarregar++
                    },
                    onExportar = {
                        relatorioExportar = relatorio
                        runCatching {
                            exportarLauncher.launch(
                                "inkverse-diagnostico.txt",
                            )
                        }
                    },
                )
            }
        },
    )
}

@Composable
private fun gruposDiagnostico(
    dados: DiagnosticoApp,
    testes: List<TesteFonteDiagnostico>,
    testando: Boolean,
    onTestarFontes: () -> Unit,
    onCopiar: () -> Unit,
    onCompartilhar: () -> Unit,
    onApagarMedicoes: () -> Unit,
    onExportar: () -> Unit,
): List<Preference> {
    val erros = errosConhecidos(dados)
    val itensMedicoes =
        if (dados.medicoes.isEmpty()) {
            listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_medicoes_sem_medicao,
                    ),
                ),
            )
        } else {
            dados.medicoes.map { medicao ->
                Preference.PreferenceItem.TextPreference(
                    title = rotuloMedicao366(medicao.chave),
                    subtitle = textoMedicao366(medicao),
                )
            }
        }
    return listOf(
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_relatorio),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_copiar,
                    ),
                    subtitle = stringResource(
                        MR.strings.ink_diagnostico_relatorio_explicacao,
                    ),
                    widget = {
                        IconButton(onClick = onCopiar) {
                            Icon(
                                imageVector =
                                MaterialSymbols.Rounded.ContentCopy,
                                tint = MaterialTheme.colorScheme.primary,
                                contentDescription = stringResource(
                                    MR.strings.ink_diagnostico_copiar,
                                ),
                            )
                        }
                    },
                    onClick = onCopiar,
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_compartilhar,
                    ),
                    widget = {
                        IconButton(onClick = onCompartilhar) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Share,
                                tint = MaterialTheme.colorScheme.primary,
                                contentDescription = stringResource(
                                    MR.strings.ink_diagnostico_compartilhar,
                                ),
                            )
                        }
                    },
                    onClick = onCompartilhar,
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_exportar,
                    ),
                    widget = {
                        IconButton(onClick = onExportar) {
                            Icon(
                                imageVector =
                                MaterialSymbols.Rounded.Download,
                                tint = MaterialTheme.colorScheme.primary,
                                contentDescription = stringResource(
                                    MR.strings
                                        .ink_diagnostico_exportar,
                                ),
                            )
                        }
                    },
                    onClick = onExportar,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_medicoes),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_medicoes_explicacao,
                    ),
                ),
            ) + itensMedicoes + listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_medicoes_apagar,
                    ),
                    subtitle = stringResource(
                        MR.strings
                            .ink_medicoes_apagar_explicacao,
                    ),
                    onClick = onApagarMedicoes,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_app_aparelho),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_versao_app,
                    ),
                    subtitle = BuildConfig.VERSION_NAME,
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_versao_android,
                    ),
                    subtitle = Build.VERSION.RELEASE +
                        " (SDK " + Build.VERSION.SDK_INT + ")",
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_modelo,
                    ),
                    subtitle = Build.MANUFACTURER + " " + Build.MODEL,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_biblioteca),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_animes_biblioteca,
                    ),
                    subtitle = formatarNumero(dados.animesBiblioteca),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_mangas_biblioteca,
                    ),
                    subtitle = formatarNumero(
                        dados.mangasBiblioteca.toLong(),
                    ),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_episodios_assistidos,
                    ),
                    subtitle = formatarNumero(dados.episodiosAssistidos),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_historico_animes,
                    ),
                    subtitle = formatarNumero(dados.historicoAnimes),
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_fontes_anime),
            preferenceItems = buildList {
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings
                                .ink_diagnostico_extensoes_instaladas,
                        ),
                        subtitle = dados.extensoesAnimeInstaladas.toString(),
                    ),
                )
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_carregadas,
                        ),
                        subtitle = dados.fontesAnimeCarregadas.toString(),
                    ),
                )
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_com_erro,
                        ),
                        subtitle = dados.errosFontesAnime.size.toString(),
                    ),
                )
                for (erro in dados.errosFontesAnime) {
                    add(
                        Preference.PreferenceItem.TextPreference(
                            title = erro.nome,
                            subtitle = erro.motivo,
                        ),
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_fontes_manga),
            preferenceItems = buildList {
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_carregadas,
                        ),
                        subtitle = dados.fontesMangaCarregadas.toString(),
                    ),
                )
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_com_erro,
                        ),
                        subtitle = dados.fontesMangaComErro.size.toString(),
                    ),
                )
                for ((nome, motivo) in dados.fontesMangaComErro) {
                    add(
                        Preference.PreferenceItem.TextPreference(
                            title = nome,
                            subtitle = motivo,
                        ),
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(
                MR.strings.ink_diagnostico_repositorios_anime,
            ),
            preferenceItems = when {
                dados.repositorios == null -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_conferindo_lojas,
                        ),
                    ),
                )
                dados.repositorios.isEmpty() -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_nenhum_repositorio,
                        ),
                    ),
                )
                else -> dados.repositorios.map { repositorio ->
                    Preference.PreferenceItem.TextPreference(
                        title = repositorio.nome,
                        subtitle = if (repositorio.extensoes != null) {
                            stringResource(
                                MR.strings.ink_diagnostico_lendo,
                            ) + " - " + repositorio.extensoes + " " +
                                stringResource(
                                    MR.strings.ink_diagnostico_extensoes,
                                )
                        } else {
                            stringResource(
                                MR.strings.ink_diagnostico_nao_lendo,
                            ) + ": " + (repositorio.erro ?: "")
                        },
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_downloads),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_downloads_concluidos,
                    ),
                    subtitle = dados.downloadsConcluidos.toString(),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_downloads_na_fila,
                    ),
                    subtitle = dados.downloadsNaFila.toString(),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_downloads_com_erro,
                    ),
                    subtitle = dados.downloadsComErro.size.toString(),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_espaco_usado,
                    ),
                    subtitle = formatarBytesDiagnostico(
                        dados.espacoUsadoBytes,
                    ),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_espaco_livre,
                    ),
                    subtitle = if (dados.espacoLivreBytes >= 0) {
                        formatarBytesDiagnostico(dados.espacoLivreBytes)
                    } else {
                        stringResource(
                            MR.strings.ink_diagnostico_nao_medido,
                        )
                    },
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_testar_fontes),
            preferenceItems = buildList {
                val prontos = testes.count { teste ->
                    teste.estado != TESTE_AGUARDANDO &&
                        teste.estado != TESTE_RODANDO
                }
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            if (testando) {
                                MR.strings.ink_testar_fontes_cancelar
                            } else {
                                MR.strings.ink_testar_fontes_botao
                            },
                        ),
                        subtitle = if (testes.isEmpty()) {
                            stringResource(
                                MR.strings.ink_testar_fontes_explicacao,
                            )
                        } else {
                            stringResource(
                                MR.strings.ink_testar_fontes_progresso,
                            ) + " " + prontos + " / " + testes.size
                        },
                        onClick = onTestarFontes,
                    ),
                )
                for (teste in testes) {
                    add(
                        Preference.PreferenceItem.TextPreference(
                            title = teste.nome.ifBlank {
                                stringResource(MR.strings.ink_testar_fontes)
                            },
                            subtitle = textoTesteFonte(teste),
                        ),
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_ultimos_erros),
            preferenceItems = if (erros.isEmpty()) {
                listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_sem_erros,
                        ),
                    ),
                )
            } else {
                erros.map { (titulo, motivo) ->
                    Preference.PreferenceItem.TextPreference(
                        title = titulo,
                        subtitle = motivo,
                    )
                }
            },
        ),
    )
}

@Composable
private fun textoTesteFonte(teste: TesteFonteDiagnostico): String {
    val rotulo = stringResource(
        when (teste.estado) {
            TESTE_RODANDO -> MR.strings.ink_testar_fontes_testando
            TESTE_PEGANDO -> MR.strings.ink_testar_fontes_pegando
            TESTE_LENTA -> MR.strings.ink_testar_fontes_lenta
            TESTE_ERRO -> MR.strings.ink_testar_fontes_erro
            TESTE_CANCELADO -> MR.strings.ink_testar_fontes_cancelado
            else -> MR.strings.ink_testar_fontes_aguardando
        },
    )
    return when {
        teste.detalhe.isNotBlank() -> rotulo + " - " + teste.detalhe
        teste.segundos > 0 -> rotulo + " (" + teste.segundos + "s)"
        else -> rotulo
    }
}

// Abre a primeira pagina popular da fonte com timeout proprio
// de 30s: fonte travada vira erro em portugues em vez de
// segurar o teste inteiro. Nada e gravado aqui.
private suspend fun testarUmaFonte(
    carregada: FonteAnimeCarregada,
): TesteFonteDiagnostico {
    val inicio = System.currentTimeMillis()
    return try {
        val pagina = withTimeout(TESTE_TIMEOUT_MS) {
            withContext(Dispatchers.IO) {
                carregada.fonte.getPopularAnime(1)
            }
        }
        val duracao = System.currentTimeMillis() - inicio
        val total = runCatching { pagina.animes.size }.getOrDefault(0)
        when {
            total == 0 -> TesteFonteDiagnostico(
                fonteId = carregada.id,
                nome = carregada.nome,
                estado = TESTE_ERRO,
                detalhe = "abriu, mas não devolveu nenhum anime",
                segundos = duracao / 1000,
            )
            duracao >= TESTE_LENTA_MS -> TesteFonteDiagnostico(
                fonteId = carregada.id,
                nome = carregada.nome,
                estado = TESTE_LENTA,
                segundos = duracao / 1000,
            )
            else -> TesteFonteDiagnostico(
                fonteId = carregada.id,
                nome = carregada.nome,
                estado = TESTE_PEGANDO,
                segundos = duracao / 1000,
            )
        }
    } catch (e: TimeoutCancellationException) {
        TesteFonteDiagnostico(
            fonteId = carregada.id,
            nome = carregada.nome,
            estado = TESTE_ERRO,
            detalhe = "não respondeu em 30 segundos",
            segundos = TESTE_TIMEOUT_MS / 1000,
        )
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        TesteFonteDiagnostico(
            fonteId = carregada.id,
            nome = carregada.nome,
            estado = TESTE_ERRO,
            detalhe = mensagemErroFonte(e).substringBefore("\n"),
            segundos = (System.currentTimeMillis() - inicio) / 1000,
        )
    }
}

private fun errosConhecidos(
    dados: DiagnosticoApp,
): List<Pair<String, String>> {
    val erros = mutableListOf<Pair<String, String>>()
    for (erro in dados.errosFontesAnime) {
        erros += erro.nome to erro.motivo
    }
    erros += dados.fontesMangaComErro
    for (repositorio in dados.repositorios.orEmpty()) {
        if (repositorio.extensoes == null) {
            erros += repositorio.nome to (repositorio.erro ?: "")
        }
    }
    erros += dados.downloadsComErro
    return erros
}

private suspend fun coletarDiagnostico(
    context: Context,
): DiagnosticoApp = withContext(Dispatchers.IO) {
    val app = context.applicationContext
    AnimeFontes.carregar(app)
    val estatisticas = AnimeBanco.estatisticas(app)
    val mangas = runCatching {
        app.appGraph.getFavorites.await().size
    }.getOrDefault(0)
    val extensionManager = app.appGraph.extensionManager
    val mangaCarregadas = runCatching {
        extensionManager.getLoadedExtensions().size
    }.getOrDefault(0)
    val mangaComErro = runCatching {
        extensionManager.getNotLoadedExtensions().map { extensao ->
            extensao.name to motivoExtensaoManga(extensao.reason)
        }
    }.getOrDefault(emptyList())
    AnimeDownloads.inicializar(app)
    val downloads = AnimeDownloads.itens.value
    DiagnosticoApp(
        animesBiblioteca = estatisticas.biblioteca,
        episodiosAssistidos = estatisticas.episodiosAssistidos,
        historicoAnimes = estatisticas.historico,
        mangasBiblioteca = mangas,
        extensoesAnimeInstaladas = extensoesInstaladas(app).size,
        fontesAnimeCarregadas = AnimeFontes.fontes.size,
        errosFontesAnime = AnimeFontes.erros,
        fontesMangaCarregadas = mangaCarregadas,
        fontesMangaComErro = mangaComErro,
        repositorios = null,
        downloadsConcluidos = downloads.count {
            it.estado == EstadoDownloadAnime.CONCLUIDO
        },
        downloadsNaFila = downloads.count {
            it.estado != EstadoDownloadAnime.CONCLUIDO &&
                it.estado != EstadoDownloadAnime.ERRO
        },
        downloadsComErro = downloads
            .filter { it.estado == EstadoDownloadAnime.ERRO }
            .map { item ->
                (item.animeTitulo + " - " + item.episodioNome) to
                    (item.erro ?: "")
            },
        espacoUsadoBytes = AnimeDownloads.espacoUsadoBytes(app),
        espacoLivreBytes = AnimeDownloads.espacoLivreBytes(app),
        medicoes = MedicoesDesempenho.ler(app),
    )
}

private suspend fun conferirRepositorios(
    context: Context,
): List<RepositorioDiagnostico> = withContext(Dispatchers.IO) {
    val app = context.applicationContext
    carregarRepositorios(app).map { repositorio ->
        try {
            val resultado = lerIndiceRepositorio(repositorio)
            RepositorioDiagnostico(
                nome = repositorio.nome,
                extensoes = resultado.extensoes.size,
                erro = null,
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            RepositorioDiagnostico(
                nome = repositorio.nome,
                extensoes = null,
                erro = motivoErroLeitura(e),
            )
        }
    }
}

private fun motivoExtensaoManga(
    motivo: Extension.NotLoaded.Reason,
): String = when (motivo) {
    is Extension.NotLoaded.Reason.Untrusted ->
        "assinatura ainda não confiável"
    Extension.NotLoaded.Reason.Filtered ->
        "oculta pelo filtro de conteúdo"
    Extension.NotLoaded.Reason.Unsigned -> "sem assinatura"
    Extension.NotLoaded.Reason.UnsupportedLibVersion ->
        "versão da extensão não suportada"
    Extension.NotLoaded.Reason.Malformed ->
        "extensão incompleta ou quebrada"
    is Extension.NotLoaded.Reason.Failed ->
        motivo.message.ifBlank { "falhou ao carregar" }
}

private fun formatarNumero(numero: Long): String =
    String.format(Locale.getDefault(), "%,d", numero)

private fun formatarBytesDiagnostico(bytes: Long): String {
    if (bytes < 1024) return "$bytes B"
    val unidades = listOf("KB", "MB", "GB", "TB")
    var valor = bytes.toDouble()
    var unidade = "B"
    for (proxima in unidades) {
        if (valor < 1024) break
        valor /= 1024
        unidade = proxima
    }
    return String.format(Locale.getDefault(), "%.1f %s", valor, unidade)
}

// INKVERSE pacote 352: motivo que sai no
// relatorio sem link e sem segredo. Link
// de loja/fonte pode carregar chave na
// query, e motivo de erro pode repetir
// token ou senha; nada disso sai daqui.
private fun limparMotivoDiagnostico(
    motivo: String,
): String {
    return motivo
        .replace(Regex("https?://\\S+"), "[link]")
        .replace(
            Regex(
                "(?i)(token|senha|password|chave|key)" +
                    "\\s*[:=]\\s*\\S+",
            ),
            "$1: [oculto]",
        )
}

// INKVERSE pacote 366: rotulo e resumo de
// cada medicao, na tela e no relatorio.
@Composable
private fun rotuloMedicao366(chave: String): String {
    return stringResource(
        when (chave) {
            MedicoesDesempenho.PLAY ->
                MR.strings.ink_medicoes_play
            MedicoesDesempenho.TELA_INICIO ->
                MR.strings.ink_medicoes_tela_inicio
            MedicoesDesempenho.TELA_BIBLIOTECA ->
                MR.strings.ink_medicoes_tela_biblioteca
            MedicoesDesempenho.TELA_ATUALIZACOES ->
                MR.strings.ink_medicoes_tela_atualizacoes
            MedicoesDesempenho.TELA_HISTORICO ->
                MR.strings.ink_medicoes_tela_historico
            MedicoesDesempenho.TELA_NAVEGAR ->
                MR.strings.ink_medicoes_tela_navegar
            MedicoesDesempenho.TELA_MAIS ->
                MR.strings.ink_medicoes_tela_mais
            MedicoesDesempenho.ATUALIZACAO_MANGA ->
                MR.strings.ink_medicoes_atualizacao_manga
            else ->
                MR.strings.ink_medicoes_atualizacao_anime
        },
    )
}

private fun formatarDuracao366(ms: Long): String {
    return if (ms < 1000) {
        ms.toString() + " ms"
    } else {
        String.format(
            Locale.getDefault(),
            "%.1f s",
            ms / 1000.0,
        )
    }
}

@Composable
private fun textoMedicao366(
    medicao: MedicaoDesempenho,
): String {
    return stringResource(MR.strings.ink_medicoes_antes) +
        " " + formatarDuracao366(medicao.antesMs) +
        " - " +
        stringResource(MR.strings.ink_medicoes_agora) +
        " " + formatarDuracao366(medicao.agoraMs) +
        " - " +
        stringResource(MR.strings.ink_medicoes_ultima) +
        " " + formatarDuracao366(medicao.ultimaMs) +
        " - " + medicao.amostras + " " +
        stringResource(MR.strings.ink_medicoes_amostras)
}

// Mesmo relatorio da tela, em texto simples pra copiar,
// compartilhar ou exportar em arquivo quando der problema.
// Nunca leva chave, token, senha nem lista da biblioteca:
// titulo de download com erro vira generico e motivo passa
// por limparMotivoDiagnostico.
@Composable
private fun montarRelatorio(
    dados: DiagnosticoApp,
    testes: List<TesteFonteDiagnostico>,
): String {
    val linhas = mutableListOf<String>()
    linhas += stringResource(MR.strings.ink_diagnostico)
    linhas += stringResource(MR.strings.ink_diagnostico_versao_app) +
        ": " + BuildConfig.VERSION_NAME
    linhas += stringResource(MR.strings.ink_diagnostico_versao_android) +
        ": " + Build.VERSION.RELEASE +
        " (SDK " + Build.VERSION.SDK_INT + ")"
    linhas += stringResource(MR.strings.ink_diagnostico_modelo) +
        ": " + Build.MANUFACTURER + " " + Build.MODEL
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_biblioteca)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_animes_biblioteca) +
        ": " + formatarNumero(dados.animesBiblioteca)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_mangas_biblioteca) +
        ": " + formatarNumero(dados.mangasBiblioteca.toLong())
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_episodios_assistidos) +
        ": " + formatarNumero(dados.episodiosAssistidos)
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_fontes_anime)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_extensoes_instaladas) +
        ": " + dados.extensoesAnimeInstaladas
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_carregadas) +
        ": " + dados.fontesAnimeCarregadas
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_com_erro) +
        ": " + dados.errosFontesAnime.size
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_fontes_manga)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_carregadas) +
        ": " + dados.fontesMangaCarregadas
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_com_erro) +
        ": " + dados.fontesMangaComErro.size
    linhas += ""
    linhas += stringResource(
        MR.strings.ink_diagnostico_repositorios_anime,
    )
    val repositorios = dados.repositorios
    if (repositorios == null) {
        linhas += "- " +
            stringResource(MR.strings.ink_diagnostico_conferindo_lojas)
    } else if (repositorios.isEmpty()) {
        linhas += "- " +
            stringResource(MR.strings.ink_diagnostico_nenhum_repositorio)
    } else {
        for (repositorio in repositorios) {
            linhas += if (repositorio.extensoes != null) {
                "- " + repositorio.nome + ": " +
                    stringResource(MR.strings.ink_diagnostico_lendo) +
                    " - " + repositorio.extensoes + " " +
                    stringResource(MR.strings.ink_diagnostico_extensoes)
            } else {
                "- " + repositorio.nome + ": " +
                    stringResource(MR.strings.ink_diagnostico_nao_lendo) +
                    ": " + limparMotivoDiagnostico(
                        repositorio.erro ?: "",
                    )
            }
        }
    }
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_downloads)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_downloads_concluidos) +
        ": " + dados.downloadsConcluidos
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_downloads_na_fila) +
        ": " + dados.downloadsNaFila
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_downloads_com_erro) +
        ": " + dados.downloadsComErro.size
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_espaco_usado) +
        ": " + formatarBytesDiagnostico(dados.espacoUsadoBytes)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_espaco_livre) +
        ": " + if (dados.espacoLivreBytes >= 0) {
            formatarBytesDiagnostico(dados.espacoLivreBytes)
        } else {
            stringResource(MR.strings.ink_diagnostico_nao_medido)
        }
    if (testes.isNotEmpty()) {
        linhas += ""
        linhas += stringResource(MR.strings.ink_testar_fontes)
        for (teste in testes) {
            linhas += "- " + teste.nome + ": " +
                limparMotivoDiagnostico(
                    textoTesteFonte(teste),
                )
        }
    }
    linhas += ""
    linhas += stringResource(MR.strings.ink_medicoes)
    if (dados.medicoes.isEmpty()) {
        linhas += "- " +
            stringResource(
                MR.strings.ink_medicoes_sem_medicao,
            )
    } else {
        for (medicao in dados.medicoes) {
            linhas += "- " +
                rotuloMedicao366(medicao.chave) +
                ": " + textoMedicao366(medicao)
        }
    }
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_ultimos_erros)
    val erros = errosConhecidos(dados)
    if (erros.isEmpty()) {
        linhas += "- " +
            stringResource(MR.strings.ink_diagnostico_sem_erros)
    } else {
        val titulosDownload = dados.downloadsComErro
            .map { it.first }.toSet()
        for ((titulo, motivo) in erros) {
            // Titulo da biblioteca nao sai no
            // relatorio: download com erro vira
            // generico, so o motivo limpo fica.
            val tituloRelatorio = if (
                titulo in titulosDownload
            ) {
                stringResource(
                    MR.strings
                        .ink_diagnostico_download_com_erro,
                )
            } else {
                titulo
            }
            linhas += "- " + tituloRelatorio + ": " +
                limparMotivoDiagnostico(motivo)
        }
    }
    return linhas.joinToString("\n")
}
