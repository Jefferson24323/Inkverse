# Pacote 104 - aviso de continuacao
# (item 33 do PDF de sugestoes que o Jefferson
# mandou em 2026-12-29). Nos detalhes de anime
# salvo na biblioteca, faixa "Tem continuacao: X"
# (ou "Continuacao anunciada: X") quando a
# franquia do AniList (pacote 100, mesmo cache)
# tem continuacao ainda nao salva em nenhuma
# fonte; tocar busca ela nas fontes instaladas.
# Episodio novo do mesmo anime ja avisa pela tela
# de Atualizacoes (pacotes 26 e 33). Consulta so
# ao abrir os detalhes, nada automatico sobre os
# ~94 mil da biblioteca. Texto novo como recurso
# de idioma (ingles na base, portugues em pt-rBR
# e pt); layouts (74) e temas (72) valem.
# Idempotente: rodar de novo nao duplica.

import os
import sys

RAIZ = os.getcwd()

def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()

def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)

def editar(caminho, edicoes):
    t = ler(caminho)
    for edicao in edicoes:
        ancora, novo = edicao[0], edicao[1]
        marcador = edicao[2] if len(edicao) > 2 else None
        if novo in t or (marcador and marcador in t):
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)

def gravar_arquivo(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    if os.path.exists(destino) and ler(caminho) == conteudo:
        print("ja aplicado:", caminho)
        return
    gravar(caminho, conteudo)
    print("editado:", caminho)

def acrescentar_strings(caminho, bloco):
    t = ler(caminho)
    if "ink_continuacao_tem" in t:
        print("ja aplicado:", caminho)
        return
    if not t.rstrip().endswith("</resources>"):
        sys.exit("strings sem fechamento em " + caminho)
    t = t.rstrip()[:-len("</resources>")] + bloco + "</resources>\n"
    gravar(caminho, t)
    print("editado:", caminho)

editar('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt', [('                            anime?.let { DescricaoAnime(it) }\n', '                            // INKVERSE pacote 104: aviso de\n                            // continuacao ainda nao salva,\n                            // so pra anime da biblioteca;\n                            // tocar busca nas fontes.\n                            FaixaContinuacaoAnime(\n                                fonteId = fonteId,\n                                animeUrl = animeUrl,\n                                titulo = anime?.title.orEmpty(),\n                                mostrar = naBiblioteca,\n                                onBuscar = { tituloBusca ->\n                                    navigator.popToRoot()\n                                    resultEventBus\n                                        .sendResult<TabEvent>(\n                                            TabEvent\n                                                .AnimeSearchQuery(\n                                                    tituloBusca,\n                                                ),\n                                        )\n                                },\n                            )\n                            anime?.let { DescricaoAnime(it) }\n', 'FaixaContinuacaoAnime')])

gravar_arquivo('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/ContinuacaoAnime.kt', 'package eu.kanade.tachiyomi.ui.browse.anime\n\nimport android.content.Context\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.foundation.layout.width\nimport androidx.compose.material3.Icon\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Surface\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.unit.dp\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport mihon.icons.materialsymbols.MaterialSymbols\nimport mihon.icons.materialsymbols.rounded.Info\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.i18n.stringResource\nimport java.util.Calendar\n\n// INKVERSE pacote 104 (item 33 do PDF de sugestoes):\n// aviso de continuacao nos detalhes do anime salvo.\n// Reaproveita a franquia do pacote 100 (relacoes da\n// busca publica do AniList, com o mesmo cache por\n// anime): se existe continuacao (SEQUEL) que ainda\n// nao esta salva na biblioteca em nenhuma fonte,\n// mostra a faixa "Tem continuacao: X" e tocar busca\n// ela nas fontes instaladas. Episodio novo do mesmo\n// anime ja avisa pela tela de Atualizacoes (pacotes\n// 26 e 33). Consulta so ao abrir os detalhes de\n// anime salvo, nada automatico sobre a biblioteca.\n\nobject ContinuacaoAnime {\n\n    // Continuacoes ainda nao salvas, na ordem de\n    // lancamento da franquia. Ja salva em qualquer\n    // fonte (mesma regra de titulo do aviso de\n    // repetido, pacote 93) nao avisa de novo.\n    suspend fun faltando(\n        context: Context,\n        fonteId: Long,\n        animeUrl: String,\n        titulo: String,\n    ): List<ItemOrdemAnime> {\n        val franquia = withContext(Dispatchers.IO) {\n            runCatching {\n                OrdemAnime.buscar(context, fonteId, animeUrl, titulo)\n            }.getOrNull()\n        } ?: return emptyList()\n        val continuacoes = franquia\n            .filter { !it.atual && it.relacao == "SEQUEL" }\n            .take(5)\n        val faltando = mutableListOf<ItemOrdemAnime>()\n        for (item in continuacoes) {\n            val salva = runCatching {\n                AnimeBanco.repetidosEmOutraFonte(\n                    context,\n                    Long.MIN_VALUE,\n                    item.tituloBusca,\n                ).isNotEmpty() ||\n                    AnimeBanco.repetidosEmOutraFonte(\n                        context,\n                        Long.MIN_VALUE,\n                        item.titulo,\n                    ).isNotEmpty()\n            }.getOrDefault(false)\n            if (!salva) faltando.add(item)\n        }\n        return faltando\n    }\n}\n\n@Composable\nfun FaixaContinuacaoAnime(\n    fonteId: Long,\n    animeUrl: String,\n    titulo: String,\n    mostrar: Boolean,\n    onBuscar: (String) -> Unit,\n) {\n    val context = LocalContext.current\n    var faltando by remember {\n        mutableStateOf<List<ItemOrdemAnime>>(emptyList())\n    }\n\n    LaunchedEffect(fonteId, animeUrl, titulo, mostrar) {\n        faltando = if (!mostrar || titulo.isBlank()) {\n            emptyList()\n        } else {\n            runCatching {\n                ContinuacaoAnime.faltando(\n                    context,\n                    fonteId,\n                    animeUrl,\n                    titulo,\n                )\n            }.getOrDefault(emptyList())\n        }\n    }\n\n    val primeira = faltando.firstOrNull() ?: return\n    val anoAtual = Calendar.getInstance().get(Calendar.YEAR)\n    val anunciada = primeira.ano == 0 || primeira.ano > anoAtual\n    val rotulo = stringResource(\n        if (anunciada) {\n            MR.strings.ink_continuacao_anunciada\n        } else {\n            MR.strings.ink_continuacao_tem\n        },\n    )\n    val resto = faltando.size - 1\n    val texto = rotulo + " " + primeira.titulo +\n        if (primeira.ano > 0) {\n            " (" + primeira.ano + ")"\n        } else {\n            ""\n        } +\n        if (resto > 0) {\n            " +" + resto\n        } else {\n            ""\n        }\n\n    Surface(\n        modifier = Modifier\n            .padding(start = 16.dp, top = 12.dp, end = 16.dp)\n            .clickable { onBuscar(primeira.tituloBusca) },\n        shape = MaterialTheme.shapes.medium,\n        color = MaterialTheme.colorScheme.primaryContainer,\n    ) {\n        Row(\n            modifier = Modifier.padding(12.dp),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            Icon(\n                imageVector = MaterialSymbols.Rounded.Info,\n                contentDescription = null,\n                modifier = Modifier.size(20.dp),\n                tint = MaterialTheme.colorScheme.onPrimaryContainer,\n            )\n            Spacer(Modifier.width(8.dp))\n            Column {\n                Text(\n                    text = texto,\n                    style = MaterialTheme.typography.bodyMedium,\n                    fontWeight = FontWeight.Bold,\n                    color = MaterialTheme.colorScheme\n                        .onPrimaryContainer,\n                )\n                Text(\n                    text = stringResource(\n                        MR.strings.ink_continuacao_dica,\n                    ),\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme\n                        .onPrimaryContainer,\n                )\n            }\n        }\n    }\n}\n')

acrescentar_strings('i18n/src/commonMain/moko-resources/base/strings.xml', '    <string name="ink_continuacao_tem">It has a sequel:</string>\n    <string name="ink_continuacao_anunciada">Sequel announced:</string>\n    <string name="ink_continuacao_dica">Tap to search your sources</string>\n')
acrescentar_strings('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml', '    <string name="ink_continuacao_tem">Tem continuação:</string>\n    <string name="ink_continuacao_anunciada">Continuação anunciada:</string>\n    <string name="ink_continuacao_dica">Toque pra buscar nas suas fontes</string>\n')
acrescentar_strings('i18n/src/commonMain/moko-resources/pt/strings.xml', '    <string name="ink_continuacao_tem">Tem continuação:</string>\n    <string name="ink_continuacao_anunciada">Continuação anunciada:</string>\n    <string name="ink_continuacao_dica">Toque para procurar nas suas fontes</string>\n')

print('Pacote 104 aplicado: aviso de continuacao nos detalhes.')
