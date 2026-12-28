#!/usr/bin/env python3
# INKVERSE pacote 39 - temporadas e relacionados nos
# detalhes do anime: temporadas ja apareciam como abas
# rolaveis quando a fonte usa FetchType.Seasons; agora
# ganham titulo com contagem e a temporada atual vem
# destacada (tocar nela nao empilha a mesma tela).
# Relacionados: secao nova no fim dos detalhes, so
# quando a fonte expoe de verdade. Busca separada e
# assincrona depois que os detalhes carregam, com
# guarda de geracao e o timeout do chamarFonte; sem
# dados, erro ou timeout a secao simplesmente nao
# aparece (nada de erro na tela nem spinner eterno).
# Duas vias da API, nesta ordem: primeiro a lib 17
# (getRelatedAnimeList(anime) devolvendo AnimeRelation
# com nome do grupo; o padrao e lista vazia sem rede,
# entao chamar sempre e seguro) e, se vier vazia, a
# via KMK pushResults, so quando supportsRelatedAnime
# e verdadeiro. Fonte Http comum declara suporte mas
# o parse padrao lanca UnsupportedOperationException:
# isso vira "sem relacionados", nunca erro visivel.
# Sanitizacao igual ao resto da tela: url/titulo
# vazios fora, duplicados fora, o proprio anime fora,
# teto de 6 grupos, 30 por grupo e 60 no total, e
# getter de extensao que lanca nao crasha. Capas com
# titulo traduzido pelo pacote 24; tocar abre os
# detalhes na mesma fonte. Comportamento de
# referencia: AniZen/Aniyomi (Apache 2.0, credito ja
# no README e reforcado aqui). Idempotente e de estado
# parcialmente aplicado: edicao ja aplicada e
# reconhecida e pulada; ancora faltando sem a edicao
# aplicada aborta sem escrever nada. Construido sobre
# o pacote 38, sem desfazer nada dele.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)
LOADER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeExtensionLoader.kt"
)
README = "README.md"

EDICOES = []


def edicao(arquivo, marcador, antigo, novo):
    EDICOES.append((arquivo, marcador, antigo, novo))


# --- Loader: sanitizar e buscar relacionados ---
edicao(
    LOADER,
    "fun sanitizarRelacionados(",
    """/**\n * Descarta episodio sem url""",
    """// INKVERSE (auditoria 39): relacionados sao opcionais de
// verdade. Url/titulo vazios fora, duplicados fora (tambem
// entre grupos), o proprio anime fora, teto de 6 grupos,
// 30 por grupo e 60 no total. Getter de extensao que lanca
// descarta so o item, igual ao resto da sanitizacao.
fun sanitizarRelacionados(
    grupos: List<Pair<String, List<SAnime>>>,
    urlAtual: String,
): List<Pair<String, List<SAnime>>> {
    val vistos = mutableSetOf(urlAtual.trim().trimEnd('/'))
    var total = 0
    val resultado = mutableListOf<Pair<String, List<SAnime>>>()
    for ((nomeBruto, itens) in grupos) {
        if (resultado.size >= 6 || total >= 60) break
        val nome = nomeBruto.trim().take(80)
        val limpos = mutableListOf<SAnime>()
        for (item in itens) {
            if (limpos.size >= 30 || total >= 60) break
            val url = runCatching { item.url }
                .getOrNull()?.trim().orEmpty()
            val titulo = runCatching { item.title }
                .getOrNull()?.trim().orEmpty()
            if (url.isBlank() || titulo.isBlank()) continue
            if (!vistos.add(url.trimEnd('/'))) continue
            runCatching { item.title = titulo }
            limpos.add(item)
            total++
        }
        if (limpos.isEmpty()) continue
        val existente = resultado.indexOfFirst { it.first == nome }
        if (existente >= 0) {
            resultado[existente] = nome to
                (resultado[existente].second + limpos).take(30)
        } else {
            resultado.add(nome to limpos)
        }
    }
    return resultado
}

// INKVERSE (auditoria 39): busca os relacionados pelas
// duas vias da API, sem nunca derrubar os detalhes.
// Primeiro a lib 17 (getRelatedAnimeList(anime), grupos
// com nome; padrao lista vazia, sem rede). Vindo vazio,
// tenta a via KMK pushResults, so se a fonte declara
// supportsRelatedAnime. Fonte Http comum declara suporte
// mas o parse padrao lanca UnsupportedOperationException
// (a propria via KMK ja engole, e aqui tambem): vira
// lista vazia. Timeout unico do chamarFonte pras duas vias.
suspend fun buscarRelacionadosDaFonte(
    fonte: AnimeSource,
    base: SAnime,
    urlAtual: String,
): List<Pair<String, List<SAnime>>> {
    val copia = runCatching { base.copy() }.getOrElse { base }
    return try {
        chamarFonte {
            withContext(Dispatchers.IO) {
                val daLib17 = try {
                    fonte.getRelatedAnimeList(copia).map { relacao ->
                        val nome = runCatching { relacao.name }
                            .getOrDefault("")
                        val itens = runCatching { relacao.animes }
                            .getOrDefault(emptyList())
                        nome to itens
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    emptyList()
                }
                val limposLib17 = sanitizarRelacionados(
                    daLib17,
                    urlAtual,
                )
                if (limposLib17.isNotEmpty()) {
                    limposLib17
                } else {
                    val suporta = runCatching {
                        fonte.supportsRelatedAnime
                    }.getOrDefault(false)
                    if (!suporta) {
                        emptyList()
                    } else {
                        val recebidos =
                            mutableListOf<Pair<String, List<SAnime>>>()
                        try {
                            fonte.getRelatedAnimeList(
                                copia,
                                { },
                                { par, _ -> recebidos.add(par) },
                            )
                        } catch (e: CancellationException) {
                            throw e
                        } catch (e: Throwable) {
                            // Opcional: sem relacionados.
                        }
                        sanitizarRelacionados(recebidos, urlAtual)
                    }
                }
            }
        }
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        emptyList()
    }
}

/**
 * Descarta episodio sem url""",
)

# --- Detalhes: imports da capa e da traducao ---
edicao(
    DETALHES,
    "import androidx.compose.ui.graphics.Brush",
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.draw.clip\n"
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n",
)
edicao(
    DETALHES,
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica",
    "import eu.kanade.tachiyomi.util.system.toast\n",
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n"
    "import eu.kanade.tachiyomi.util.system.toast\n",
)

# --- Detalhes: estado dos relacionados ---
edicao(
    DETALHES,
    "var relacionados by remember",
    "    var temporadas by remember { mutableStateOf<List<SAnime>>(emptyList()) }\n",
    "    var temporadas by remember { mutableStateOf<List<SAnime>>(emptyList()) }\n"
    "    // INKVERSE (auditoria 39): relacionados opcionais,\n"
    "    // buscados a parte; vazio = secao nao aparece.\n"
    "    var relacionados by remember {\n"
    "        mutableStateOf<List<Pair<String, List<SAnime>>>>(emptyList())\n"
    "    }\n"
    "    var relacionadosBuscados by remember { mutableStateOf(false) }\n"
    "    var geracaoRelacionados by remember { mutableStateOf(0) }\n"
    "    var tarefaRelacionados by remember { mutableStateOf<Job?>(null) }\n",
)

# --- Detalhes: busca separada, com guarda de geracao ---
edicao(
    DETALHES,
    "fun carregarRelacionados()",
    "    fun tocarOffline(",
    """    // INKVERSE (auditoria 39): relacionados em tarefa
    // separada, depois dos detalhes, sem travar a tela.
    // Erro/timeout/sem dados = secao some, sem aviso.
    fun carregarRelacionados() {
        val atual = carregada ?: return
        val base = anime ?: return
        relacionadosBuscados = true
        geracaoRelacionados++
        tarefaRelacionados?.cancel()
        val minhaGeracao = geracaoRelacionados
        tarefaRelacionados = escopo.launch {
            val achados = try {
                buscarRelacionadosDaFonte(atual.fonte, base, animeUrl)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                emptyList()
            }
            if (minhaGeracao == geracaoRelacionados) {
                relacionados = achados
            }
        }
    }

    fun tocarOffline(""",
)

# --- Detalhes: dispara uma vez, com detalhes prontos ---
edicao(
    DETALHES,
    "LaunchedEffect(carregando, anime?.url)",
    "    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {",
    """    // INKVERSE (auditoria 39): uma busca por abertura,
    // so com os detalhes carregados (titulo/memo prontos
    // pra fonte que busca relacionados pelo nome).
    LaunchedEffect(carregando, anime?.url) {
        if (!carregando && erro == null && anime != null &&
            !relacionadosBuscados
        ) {
            carregarRelacionados()
        }
    }

    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {""",
)

# --- Detalhes: tentar de novo tambem refaz relacionados ---
edicao(
    DETALHES,
    "relacionadosBuscados = false",
    "                    Button(onClick = { carregar() }) {",
    """                    Button(
                        onClick = {
                            carregar()
                            relacionadosBuscados = false
                        },
                    ) {""",
)

# --- Detalhes: temporadas com titulo e atual destacada ---
edicao(
    DETALHES,
    "Temporadas (\" + temporadas.size",
    """                        item(key = "titulo-temporadas") {
                            // Temporadas como abas rolaveis, igual ao
                            // print (Specials/Extras).
                            Row(
                                modifier = Modifier.horizontalScroll(
                                    rememberScrollState(),
                                ),
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                temporadas.forEach { temporada ->
                                    FilterChip(
                                        selected = false,
                                        onClick = {
                                            AnimeFontes.lembrarAnime(
                                                fonteId,
                                                temporada,
                                            )
                                            navigator.push(
                                                AnimeDetailsRoute(
                                                    fonteId,
                                                    temporada.url,
                                                ),
                                            )
                                        },
                                        label = { Text(temporada.title) },
                                    )
                                }
                            }
                            Spacer(Modifier.height(8.dp))
                        }""",
    """                        item(key = "titulo-temporadas") {
                            // Temporadas como abas rolaveis, igual ao
                            // print (Specials/Extras). INKVERSE
                            // (auditoria 39): titulo com contagem e
                            // a temporada atual destacada; tocar
                            // nela nao empilha a mesma tela.
                            Text(
                                text = "Temporadas (" + temporadas.size + ")",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
                            Spacer(Modifier.height(8.dp))
                            Row(
                                modifier = Modifier.horizontalScroll(
                                    rememberScrollState(),
                                ),
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                temporadas.forEach { temporada ->
                                    val atual = temporada.url == animeUrl
                                    FilterChip(
                                        selected = atual,
                                        onClick = {
                                            if (!atual) {
                                                AnimeFontes.lembrarAnime(
                                                    fonteId,
                                                    temporada,
                                                )
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        fonteId,
                                                        temporada.url,
                                                    ),
                                                )
                                            }
                                        },
                                        label = { Text(temporada.title) },
                                    )
                                }
                            }
                            Spacer(Modifier.height(8.dp))
                        }""",
)

# --- Detalhes: secao Relacionados no fim da lista ---
edicao(
    DETALHES,
    'item(key = "relacionados")',
    """                            HorizontalDivider()
                        }
                    }
                }
            }
        }
    }

    // Botao flutuante Iniciar/Continuar, igual ao print.""",
    """                            HorizontalDivider()
                        }
                    }
                    if (relacionados.isNotEmpty()) {
                        item(key = "relacionados") {
                            Spacer(Modifier.height(16.dp))
                            Text(
                                text = "Relacionados",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
                            relacionados.forEach { (nomeGrupo, itens) ->
                                GrupoRelacionados(
                                    nome = nomeGrupo,
                                    itens = itens,
                                ) { relacionado ->
                                    AnimeFontes.lembrarAnime(
                                        fonteId,
                                        relacionado,
                                    )
                                    navigator.push(
                                        AnimeDetailsRoute(
                                            fonteId,
                                            relacionado.url,
                                        ),
                                    )
                                }
                            }
                            Spacer(Modifier.height(8.dp))
                        }
                    }
                }
            }
        }
    }

    // Botao flutuante Iniciar/Continuar, igual ao print.""",
)

# --- Detalhes: grupo e capa de relacionado ---
edicao(
    DETALHES,
    "private fun GrupoRelacionados(",
    "@Composable\nprivate fun CabecalhoAnime(",
    """// INKVERSE (auditoria 39): grupo de relacionados com
// nome da fonte (quando ela manda) e fileira rolavel de
// capas, no mesmo padrao da busca global.
@Composable
private fun GrupoRelacionados(
    nome: String,
    itens: List<SAnime>,
    onAbrir: (SAnime) -> Unit,
) {
    Column(modifier = Modifier.fillMaxWidth()) {
        if (nome.isNotBlank()) {
            Spacer(Modifier.height(10.dp))
            Text(
                text = TraducaoAutomatica.textoTraduzido(nome),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.primary,
            )
        }
        Spacer(Modifier.height(8.dp))
        Row(
            modifier = Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            itens.forEach { relacionado ->
                CapaRelacionado(relacionado) { onAbrir(relacionado) }
            }
        }
    }
}

@Composable
private fun CapaRelacionado(anime: SAnime, onClick: () -> Unit) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .width(104.dp)
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = runCatching { anime.thumbnail_url }.getOrNull()
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(72.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(anime.title),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
    }
}

@Composable
private fun CabecalhoAnime(""",
)

# --- README: credito do comportamento de referencia ---
edicao(
    README,
    "temporadas e relacionados nos detalhes de anime",
    "a migração de anime entre fontes, ",
    "a migração de anime entre fontes, as temporadas e "
    "relacionados nos detalhes de anime, ",
)


def main():
    textos = {}
    erros = []
    aplicadas = 0
    ja = 0
    for arquivo, marcador, antigo, novo in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                erros.append("arquivo nao encontrado: " + arquivo)
                textos[arquivo] = None
                continue
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if texto is None:
            continue
        if marcador in texto:
            ja += 1
            continue
        if antigo not in texto:
            erros.append(
                "ancora nao encontrada em " + arquivo + ": " + marcador
            )
            continue
        textos[arquivo] = texto.replace(antigo, novo, 1)
        aplicadas += 1
    if erros:
        print("Pacote 39 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print(
        "Pacote 39 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
