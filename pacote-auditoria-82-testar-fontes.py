# Pacote 82 - testar fontes (item 44 do PDF de sugestoes
# que o Jefferson mandou em 2026-12-29). Botao "Testar
# fontes" na tela de Diagnostico (pacote 81): confere cada
# fonte de anime instalada uma a uma abrindo a listagem
# popular dela, no maximo 3 ao mesmo tempo e timeout de
# 30s por fonte, e mostra em portugues quais estao
# pegando, quais estao lentas (5s ou mais) e quais deram
# erro e por que, com progresso e cancelar. Fonte 18+
# escondida e fonte desativada ficam de fora, igual a
# busca global; nada e gravado, modo anonimo incluso.
# O resultado entra tambem no relatorio de copiar/
# compartilhar. Texto novo como recurso de idioma
# (ingles na base, portugues em pt-rBR e pt); layouts
# (74) e temas (72) continuam valendo.
# Idempotente: rodar de novo nao duplica nem quebra.

import os
import pathlib
import sys

RAIZ = os.getcwd()
CAMINHO = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDiagnostico.kt"

def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()

def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)

t = ler(CAMINHO)
_original = t

def rep(ancora, novo):
    global t
    if novo and novo in t:
        print("ja aplicado:", CAMINHO)
        return
    if t.count(ancora) != 1:
        sys.exit("ancora nao unica em " + CAMINHO + ": " + ancora[:60])
    t = t.replace(ancora, novo, 1)
    print("editado:", CAMINHO)


rep("import androidx.compose.runtime.remember\n",
"import androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\n")
rep("import kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\n",
"""import kotlinx.coroutines.Dispatchers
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
""")

rep("""private data class DiagnosticoApp(""",
"""// INKVERSE pacote 82 (item 44 do PDF de sugestoes): testar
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

private data class DiagnosticoApp(""")

rep("""    var diagnostico by remember { mutableStateOf<DiagnosticoApp?>(null) }
    var recarregar by remember { mutableIntStateOf(0) }
""",
"""    var diagnostico by remember { mutableStateOf<DiagnosticoApp?>(null) }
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
                                .substringBefore("\\n"),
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
""")

rep("    val relatorio = if (dados == null) null else montarRelatorio(dados)\n",
"    val relatorio = if (dados == null) {\n        null\n    } else {\n        montarRelatorio(dados, testes)\n    }\n")

rep("""                gruposDiagnostico(
                    dados = dados,""",
"""                gruposDiagnostico(
                    dados = dados,
                    testes = testes,
                    testando = testando,
                    onTestarFontes = {
                        if (testando) cancelarTeste() else iniciarTeste()
                    },""")

rep("""private fun gruposDiagnostico(
    dados: DiagnosticoApp,
    onCopiar: () -> Unit,""",
"""private fun gruposDiagnostico(
    dados: DiagnosticoApp,
    testes: List<TesteFonteDiagnostico>,
    testando: Boolean,
    onTestarFontes: () -> Unit,
    onCopiar: () -> Unit,""")

# insert group before ultimos erros group
rep("""        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_ultimos_erros),""",
"""        Preference.PreferenceGroup(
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
            title = stringResource(MR.strings.ink_diagnostico_ultimos_erros),""")

rep("private fun montarRelatorio(dados: DiagnosticoApp): String {",
"""private fun montarRelatorio(
    dados: DiagnosticoApp,
    testes: List<TesteFonteDiagnostico>,
): String {""")

rep("""    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_ultimos_erros)""",
"""    if (testes.isNotEmpty()) {
        linhas += ""
        linhas += stringResource(MR.strings.ink_testar_fontes)
        for (teste in testes) {
            linhas += "- " + teste.nome + ": " + textoTesteFonte(teste)
        }
    }
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_ultimos_erros)""")

# helpers before errosConhecidos
rep("""private fun errosConhecidos(""",
"""@Composable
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
            detalhe = mensagemErroFonte(e).substringBefore("\\n"),
            segundos = (System.currentTimeMillis() - inicio) / 1000,
        )
    }
}

private fun errosConhecidos(""")


if t != _original:
    gravar(CAMINHO, t)

import pathlib
base=[
 ("ink_testar_fontes","Test sources"),
 ("ink_testar_fontes_botao","Test installed anime sources"),
 ("ink_testar_fontes_cancelar","Cancel source test"),
 ("ink_testar_fontes_explicacao","Opens each installed anime source one by one. Hidden 18+ and disabled sources are skipped."),
 ("ink_testar_fontes_progresso","Tested"),
 ("ink_testar_fontes_aguardando","Waiting"),
 ("ink_testar_fontes_testando","Testing..."),
 ("ink_testar_fontes_pegando","Working"),
 ("ink_testar_fontes_lenta","Working, but slow"),
 ("ink_testar_fontes_erro","Error"),
 ("ink_testar_fontes_cancelado","Canceled"),
]
pt=[
 ("ink_testar_fontes","Testar fontes"),
 ("ink_testar_fontes_botao","Testar fontes de anime instaladas"),
 ("ink_testar_fontes_cancelar","Cancelar teste das fontes"),
 ("ink_testar_fontes_explicacao","Abre cada fonte de anime instalada uma a uma. Fontes 18+ escondidas e desativadas ficam de fora."),
 ("ink_testar_fontes_progresso","Testadas"),
 ("ink_testar_fontes_aguardando","Aguardando"),
 ("ink_testar_fontes_testando","Testando..."),
 ("ink_testar_fontes_pegando","Pegando"),
 ("ink_testar_fontes_lenta","Pegando, mas lenta"),
 ("ink_testar_fontes_erro","Deu erro"),
 ("ink_testar_fontes_cancelado","Cancelado"),
]
for loc,items in [("base",base),("pt-rBR",pt),("pt",pt)]:
    p=pathlib.Path(f"i18n/src/commonMain/moko-resources/{loc}/strings.xml")
    t=p.read_text()
    if "ink_testar_fontes" in t:
        print("ja aplicado:", loc)
        continue
    add="".join(f'    <string name="{k}">{v}</string>\n' for k,v in items)
    assert t.count("</resources>")==1
    p.write_text(t.replace("</resources>",add+"</resources>"))
    print(loc,"ok")

print("Pacote 82 aplicado: testar fontes.")
