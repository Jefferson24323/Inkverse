#!/usr/bin/env python3
# INKVERSE pacote 291: primeira fatia do link
# do Kiroku que o Jefferson mandou em
# 2027-01-01 (github.com/Nahiro18/Kiroku),
# conferido contra o app atual. Kiroku e um
# fork do ReDantotsu/Dantotsu: cliente de
# anime e manga centrado no AniList, com
# extensoes de terceiros, downloads, pular
# abertura e presenca no Discord. Licenca
# UPL, que incorpora a GPLv3: codigo dele
# nao entra no INKVERSE, so comportamento
# com codigo proprio, igual Animiru, Project
# Nox, Yugen e Zangetsu.
# A novidade que ele anuncia e o carregamento
# progressivo de servidores: os servidores de
# video aparecem do mais rapido pro mais
# lento, sem esperar todos, e o resto continua
# carregando em segundo plano. Aqui a busca de
# servidores ja era em paralelo, mas esperava
# o servidor mais lento (ate 90s de prazo)
# pra mostrar qualquer um na folha de baixar.
# Entra o progressivo na folha de baixar/
# manual. O toque direto continua esperando
# todos, pra entrar na maior qualidade como
# ele escolheu no pacote 259.
# Sobre o 290, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Kiroku conferido, servidores
# progressivos (pacote 291)

Link que o Jefferson mandou em 2027-01-01:
github.com/Nahiro18/Kiroku. O Kiroku e um
fork do ReDantotsu, que e uma refacao do
Dantotsu: cliente de anime e manga centrado
no AniList (sincronizacao, listas e
descoberta pela conta), extensoes de
terceiros cadastradas pela pessoa, downloads
offline, pular abertura/encerramento/resumo
com tempos da comunidade, presenca no
Discord e visual "liquid glass" com desfoque
atras das superficies. A novidade que ele
anuncia sobre a base e o carregamento
progressivo de servidores de video: os
servidores aparecem do mais rapido pro mais
lento, sem esperar todos responderem, e o
resto continua carregando em segundo plano.

Licenca UPL (Unabandon Public License), que
incorpora todos os termos da GPLv3: codigo
dele nao entra no INKVERSE. So comportamento,
com codigo proprio, igual Animiru, Project
Nox, Yugen e Zangetsu. Nada subiu inteiro.

## O que ja existia (nao refeito)

- Fontes e lojas cadastradas pela pessoa nos
  dois lados, sem fonte embutida; busca
  global e unica com chips (276) e por voz
  (278); biblioteca, historico, downloads,
  categorias e listas.
- Trackers dos dois lados (AniList, MAL,
  Kitsu, Shikimori, Bangumi, Simkl e
  MangaBaka), so anime vinculado na mao e
  progresso nunca pra tras (277). Aqui a
  conta do tracker nao e obrigatoria nem o
  centro do app.
- Pular abertura/encerramento com tempos da
  fonte e da comunidade, funcionando offline
  (279), e pular filler/resumo.
- Servidores buscados em paralelo, cada um
  com prazo e erro isolado; toque direto na
  maior qualidade com folha HQ e queda pra
  proxima alternativa (259); torrent com
  cache pela memoria e envio limitado
  (251, 272); atualizacao propria.

## Fila do Kiroku

1. Presenca no Discord (ja estava na fila do
   Zangetsu, pacote 278): mostrar o que esta
   assistindo/lendo, so com a pessoa ligando
   e com a conta dela; nada sai do aparelho
   sem ela pedir.
2. Desfoque atras das superficies ("liquid
   glass"): so como opcao visual, sem mexer
   no layout principal dos prints dele nem
   no preto absoluto; medir o custo na
   rolagem antes, na biblioteca grande dele.

Fora: marca/nome dele, AniList obrigatorio
ou como centro do app, fonte embutida e
scraping especifico.

## O que faltava e entrou

- Servidores progressivos, comportamento do
  Kiroku com codigo proprio: a resolucao de
  cada servidor virou uma funcao so,
  compartilhada entre a busca comum e a
  progressiva. Na progressiva, cada servidor
  entra na lista assim que responde, do mais
  rapido pro mais lento, e a folha de baixar
  ja mostra os que chegaram, com aviso de
  que o resto continua buscando. Da pra
  escolher um servidor rapido sem esperar o
  pior (o prazo por servidor e de 90s).
- O toque direto no episodio nao muda:
  continua esperando todos os servidores pra
  entrar na maior qualidade, como ele
  escolheu no pacote 259. A lista final da
  busca progressiva e a mesma da comum.
"""

CHANGELOG = """
## INKVERSE pacote 291
- Primeira fatia do Kiroku (fork do
  Dantotsu, licenca UPL/GPLv3: so
  comportamento, codigo proprio) conferido
  contra o app: fontes cadastradas, trackers
  sem andar pra tras, pular offline e toque
  direto na maior qualidade ja existiam;
  presenca no Discord e desfoque visual ficam
  na fila. Entra o carregamento progressivo
  de servidores: na folha de baixar, cada
  servidor aparece assim que responde, do
  mais rapido pro mais lento, com aviso de
  que o resto continua buscando, sem esperar
  o servidor pior. O toque direto continua
  esperando todos pra maior qualidade (259).
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 290" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 290 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


VIDEOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeVideos.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)

# 1) Imports do canal e do launch, na ordem
# da casa. Guarda e o import novo, que so
# esta edicao escreve neste arquivo.
trocar(
    VIDEOS,
    "import kotlinx.coroutines.awaitAll\n"
    "import kotlinx.coroutines.coroutineScope\n"
    "import kotlinx.coroutines.withContext\n",
    "import kotlinx.coroutines.awaitAll\n"
    "import kotlinx.coroutines.channels.Channel\n"
    "import kotlinx.coroutines.coroutineScope\n"
    "import kotlinx.coroutines.launch\n"
    "import kotlinx.coroutines.withContext\n",
    "channels.Channel",
)

# 2) Resolucao de um servidor vira funcao so,
# usada pela busca comum e pela progressiva.
# Guarda e o nome da funcao nova, que so as
# edicoes deste pacote escrevem neste arquivo
# (a chamada entra junto, na mesma edicao).
trocar(
    VIDEOS,
    "    coroutineScope {\n"
    "        hosters.map { hoster ->\n"
    "            async {\n"
    "                val doHoster = try {\n"
    "                    chamarFonte {\n"
    "                        hoster.videoList ?: fonte.getVideoList(hoster)\n"
    "                    }\n"
    "                } catch (e: CancellationException) {\n"
    "                    throw e\n"
    "                } catch (e: Throwable) {\n"
    "                    emptyList()\n"
    "                }\n"
    "                doHoster.map { video ->\n"
    "                    val resolvido = if (!video.initialized &&\n"
    "                        fonte is AnimeHttpSource\n"
    "                    ) {\n"
    "                        try {\n"
    "                            chamarFonte { fonte.resolveVideo(video) } ?: video\n"
    "                        } catch (e: CancellationException) {\n"
    "                            throw e\n"
    "                        } catch (e: Throwable) {\n"
    "                            video\n"
    "                        }\n"
    "                    } else {\n"
    "                        video\n"
    "                    }\n"
    "                    val headers = mutableMapOf<String, String>()\n"
    "                    val brutos = resolvido.headers\n"
    "                        ?: (fonte as? AnimeHttpSource)?.headers\n"
    "                    brutos?.forEach { (nome, valor) ->\n"
    "                        if (nome !in headers) headers[nome] = valor\n"
    "                    }\n"
    "                    VideoEscolhivel(\n"
    "                        servidor = hoster.hosterName\n"
    "                            .takeIf {\n"
    "                                it.isNotBlank() && it != \"no_hoster_list\"\n"
    "                            } ?: carregada.nome,\n"
    "                        video = resolvido,\n"
    "                        headers = headers,\n"
    "                    )\n"
    "                }\n"
    "            }\n"
    "        }.awaitAll().flatten()\n"
    "    }\n"
    "}\n",
    "    coroutineScope {\n"
    "        hosters.map { hoster ->\n"
    "            async { resolverVideosDoHoster291(carregada, hoster) }\n"
    "        }.awaitAll().flatten()\n"
    "    }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 291: resolve os videos de um\n"
    "// servidor so, com prazo e erro isolados: um\n"
    "// servidor lento ou quebrado nao trava os\n"
    "// outros. Compartilhado entre a busca comum e\n"
    "// a progressiva.\n"
    "private suspend fun resolverVideosDoHoster291(\n"
    "    carregada: FonteAnimeCarregada,\n"
    "    hoster: Hoster,\n"
    "): List<VideoEscolhivel> {\n"
    "    val fonte = carregada.fonte\n"
    "    val doHoster = try {\n"
    "        chamarFonte {\n"
    "            hoster.videoList ?: fonte.getVideoList(hoster)\n"
    "        }\n"
    "    } catch (e: CancellationException) {\n"
    "        throw e\n"
    "    } catch (e: Throwable) {\n"
    "        emptyList()\n"
    "    }\n"
    "    return doHoster.map { video ->\n"
    "        val resolvido = if (!video.initialized &&\n"
    "            fonte is AnimeHttpSource\n"
    "        ) {\n"
    "            try {\n"
    "                chamarFonte { fonte.resolveVideo(video) } ?: video\n"
    "            } catch (e: CancellationException) {\n"
    "                throw e\n"
    "            } catch (e: Throwable) {\n"
    "                video\n"
    "            }\n"
    "        } else {\n"
    "            video\n"
    "        }\n"
    "        val headers = mutableMapOf<String, String>()\n"
    "        val brutos = resolvido.headers\n"
    "            ?: (fonte as? AnimeHttpSource)?.headers\n"
    "        brutos?.forEach { (nome, valor) ->\n"
    "            if (nome !in headers) headers[nome] = valor\n"
    "        }\n"
    "        VideoEscolhivel(\n"
    "            servidor = hoster.hosterName\n"
    "                .takeIf {\n"
    "                    it.isNotBlank() && it != \"no_hoster_list\"\n"
    "                } ?: carregada.nome,\n"
    "            video = resolvido,\n"
    "            headers = headers,\n"
    "        )\n"
    "    }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 291: servidores chegando aos\n"
    "// poucos (carregamento progressivo do Kiroku,\n"
    "// codigo proprio): cada servidor entra na\n"
    "// lista assim que responde, do mais rapido pro\n"
    "// mais lento, e aoChegar recebe a lista parcial\n"
    "// a cada chegada. A lista final devolvida e a\n"
    "// mesma da busca comum; quem chama decide se\n"
    "// espera tudo (toque direto na maior qualidade,\n"
    "// pacote 259) ou ja mostra o que chegou (folha\n"
    "// de baixar/manual).\n"
    "suspend fun buscarVideosEpisodioProgressivo(\n"
    "    carregada: FonteAnimeCarregada,\n"
    "    anime: SAnime,\n"
    "    episodio: SEpisode,\n"
    "    aoChegar: (List<VideoEscolhivel>) -> Unit,\n"
    "): List<VideoEscolhivel> = withContext(Dispatchers.IO) {\n"
    "    val fonte = carregada.fonte\n"
    "    val hosters = try {\n"
    "        chamarFonte { fonte.getHosterList(anime, episodio) }\n"
    "    } catch (e: IllegalStateException) {\n"
    "        // Fonte antiga (pre-hoster): videos direto\n"
    "        // do episodio, igual a busca comum.\n"
    "        listOf(\n"
    "            Hoster(\n"
    "                hosterName = carregada.nome,\n"
    "                videoList = chamarFonte { fonte.getVideoList(episodio) },\n"
    "            ),\n"
    "        )\n"
    "    }\n"
    "    coroutineScope {\n"
    "        val chegadas = Channel<List<VideoEscolhivel>>(hosters.size)\n"
    "        hosters.forEach { hoster ->\n"
    "            launch {\n"
    "                chegadas.send(\n"
    "                    resolverVideosDoHoster291(carregada, hoster),\n"
    "                )\n"
    "            }\n"
    "        }\n"
    "        val acumulados = mutableListOf<VideoEscolhivel>()\n"
    "        repeat(hosters.size) {\n"
    "            acumulados += chegadas.receive()\n"
    "            if (acumulados.isNotEmpty()) {\n"
    "                aoChegar(acumulados.toList())\n"
    "            }\n"
    "        }\n"
    "        acumulados.toList()\n"
    "    }\n"
    "}\n",
    "resolverVideosDoHoster291",
)

# 3) Detalhes: busca progressiva alimentando a
# folha de baixar; toque direto espera a lista
# final, igual ao pacote 259. Guarda e o nome
# da funcao nova neste arquivo.
trocar(
    DETALHES,
    "                val encontrados =\n"
    "                    buscarVideosEpisodio(atual, animeAtual, episodio)\n",
    "                // INKVERSE pacote 291: servidores\n"
    "                // chegando aos poucos na folha de\n"
    "                // baixar; o toque direto continua\n"
    "                // esperando a lista final pra entrar\n"
    "                // na maior qualidade (pacote 259).\n"
    "                val encontrados =\n"
    "                    buscarVideosEpisodioProgressivo(\n"
    "                        atual,\n"
    "                        animeAtual,\n"
    "                        episodio,\n"
    "                    ) { parciais ->\n"
    "                        if (minhaGeracao == geracaoVideos &&\n"
    "                            modoFolhaBaixar\n"
    "                        ) {\n"
    "                            videos = parciais\n"
    "                        }\n"
    "                    }\n",
    "buscarVideosEpisodioProgressivo",
)

# 4) Folha: com servidor ja chegado, mostra a
# lista em vez do carregando sozinho. Guarda
# e a condicao nova inteira.
trocar(
    DETALHES,
    "                when {\n"
    "                    carregandoVideos -> {\n",
    "                when {\n"
    "                    carregandoVideos && videos.isEmpty() -> {\n",
    "carregandoVideos && videos.isEmpty()",
)

# 5) Folha: aviso de que o resto continua
# buscando, acima da lista parcial. Guarda e
# o texto novo neste arquivo.
trocar(
    DETALHES,
    "                    else -> {\n"
    "                        erroVideos?.let {\n",
    "                    else -> {\n"
    "                        // INKVERSE pacote 291: ja da pra\n"
    "                        // escolher; o resto continua\n"
    "                        // chegando em segundo plano.\n"
    "                        if (carregandoVideos) {\n"
    "                            Row(\n"
    "                                verticalAlignment =\n"
    "                                Alignment.CenterVertically,\n"
    "                            ) {\n"
    "                                CircularProgressIndicator(\n"
    "                                    modifier = Modifier.size(16.dp),\n"
    "                                    strokeWidth = 2.dp,\n"
    "                                )\n"
    "                                Spacer(Modifier.width(8.dp))\n"
    "                                Text(\n"
    "                                    text = stringResource(\n"
    "                                        MR.strings\n"
    "                                            .ink_buscando_mais_servidores,\n"
    "                                    ),\n"
    "                                    style = MaterialTheme\n"
    "                                        .typography.bodySmall,\n"
    "                                    color = MaterialTheme\n"
    "                                        .colorScheme\n"
    "                                        .onSurfaceVariant,\n"
    "                                )\n"
    "                            }\n"
    "                            Spacer(Modifier.height(8.dp))\n"
    "                        }\n"
    "                        erroVideos?.let {\n",
    "ink_buscando_mais_servidores",
)

# 6) Texto novo nos tres idiomas, depois do
# texto de buscando qualidades.
for caminho, linha in (
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "    <string name=\"ink_buscando_mais_servidores\">"
        "Still looking for more servers...</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "    <string name=\"ink_buscando_mais_servidores\">"
        "Buscando mais servidores...</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "    <string name=\"ink_buscando_mais_servidores\">"
        "A procurar mais servidores...</string>\n",
    ),
):
    texto = ler(caminho)
    if "ink_buscando_mais_servidores" in texto:
        continue
    ancora = [
        parte
        for parte in texto.splitlines(keepends=True)
        if "ink_buscando_qualidades" in parte
    ]
    if len(ancora) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(ancora[0], ancora[0] + linha, 1))

# 7) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-KIROKU-SERVIDORES-291.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 291" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "servidores vao aparecendo conforme" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Na folha de baixar um episodio, os\n"
        "  servidores vao aparecendo conforme\n"
        "  respondem, do mais rapido pro mais\n"
        "  lento, sem esperar o servidor pior\n"
        "  pra escolher.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- In the episode download sheet, servers\n"
        "  now appear as they respond, fastest\n"
        "  first, without waiting for the slowest\n"
        "  one before you can pick.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 291 aplicado.")
