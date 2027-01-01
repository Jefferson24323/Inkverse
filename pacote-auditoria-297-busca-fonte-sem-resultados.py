#!/usr/bin/env python3
# INKVERSE pacote 297: busca na fonte que nao
# encontra nada nao e erro. Print dele de
# 2027-01-01: busca "Open-0604" na MissAV
# devolveu a tela de erro com detalhe tecnico
# "Exception: No more results found", e ele
# reforçou: "Eu to pesquisando e nao ta
# encontrando nada" e "melhore a busca quando
# pesquiso pro anime".
# Causa conferida: varias fontes sinalizam
# "sem resultados/sem mais resultados"
# lancando excecao em vez de devolver lista
# vazia. O app tratava como erro de verdade,
# com cara de erro e detalhe cru em ingles,
# nos dois lados (anime: tela da fonte, busca
# global e busca unica; manga: Paging da fonte
# aberta). E a busca desistia na primeira
# forma do texto: codigo com hifen nao achava
# sem hifen, acento nao achava sem acento, e
# filtro padrao da fonte podia esconder tudo.
# Correcao: "sem resultados" da fonte vira
# estado vazio claro, sem cara de erro e sem
# detalhe tecnico; na busca, antes de desistir
# o app tenta as variantes do texto (sem
# acento, hifen virando espaco, tudo junto) e
# uma vez sem os filtros padrao da fonte.
# Erro de verdade continua erro com tentar de
# novo. Sobre o 296, sem desfazer anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — busca na fonte sem resultados nao e erro (pacote 297)

Print do Jefferson em 2027-01-01: busca por
"Open-0604" dentro da fonte MissAV devolveu
"A fonte devolveu um erro... Detalhe tecnico:
Exception: No more results found", com botao
Tentar de novo. Ele reforçou: "Eu to
pesquisando e nao ta encontrando nada" e
pediu melhorar a busca de anime.

## Causa conferida no codigo

- Varias fontes (formato Aniyomi/Mihon)
  sinalizam "sem resultados" ou "sem mais
  resultados" lancando excecao, em vez de
  devolver lista vazia. E o jeito que a
  extensao tem de dizer "acabou".
- Anime: a tela da fonte, a busca global e a
  busca unica tratavam essa excecao como erro
  de verdade — tela vermelha, detalhe tecnico
  cru em ingles e Tentar de novo, mesmo nao
  havendo nada quebrado.
- Manga: a fonte aberta pelo Paging ja
  tratava pagina vazia como estado vazio
  (NoResultsException), mas a excecao da
  fonte virava LoadResult.Error, com cara de
  erro igual ao anime.
- A busca desistia na primeira forma do
  texto: codigo com hifen nao achava a forma
  sem hifen (e o contrario), texto com acento
  nao achava sem acento, e filtro padrao que
  a fonte ja traz ligado podia esconder o
  resultado inteiro sem aviso.

## Correcao

- Detector unico de "sem resultados" da
  fonte (mensagem ou classe da excecao, na
  cadeia de causas), nos dois lados.
- Anime, tela da fonte: sem resultados vira
  o estado vazio que ja existia ("Nenhum
  anime encontrado com essa busca" e os
  vazios de Popular/Recentes), sem vermelho
  e sem detalhe tecnico. Na paginacao, so
  marca que nao tem proxima pagina, sem erro
  de paginacao.
- Busca de anime que volta sem resultados
  tenta de novo sozinha, antes de mostrar
  vazio: variantes do texto (sem acento,
  hifen/sublinhado virando espaco, tudo
  junto) e uma tentativa sem os filtros
  padrao da fonte. A primeira que trouxer
  titulo vence; se nenhuma trouxer, ai sim
  e vazio de verdade.
- Busca global e busca unica: fonte sem
  resultados aparece como "Nenhum resultado
  nesta fonte", igual a fonte que devolve
  lista vazia, sem icone de erro.
- Manga, fonte aberta: excecao de sem
  resultados vira o mesmo estado vazio da
  pagina vazia; na busca, as mesmas
  variantes e a tentativa sem filtros
  valem antes de desistir; na paginacao,
  so encerra a lista.
- Erro de verdade (conexao, demora, fonte
  incompativel, qualquer outro) continua
  erro em portugues com tentar de novo,
  como antes. Nada esconde por padrao e
  nenhum filtro escolhido por ele e mexido:
  a tentativa sem filtros so acontece
  quando a busca com filtros nao achou nada.

Sem migracao, nenhum texto novo de tela
(reusa os estados vazios que ja existiam).
"""

CHANGELOG = """
## INKVERSE pacote 297
- Busca na fonte sem resultados nao e erro:
  fonte que sinaliza "sem resultados" por
  excecao (ex.: "No more results found")
  agora vira estado vazio claro nos dois
  lados (tela da fonte, busca global e busca
  unica de anime; fonte aberta de manga),
  sem detalhe tecnico cru. A busca tenta
  variantes do texto (sem acento, hifen
  virando espaco, tudo junto) e uma vez sem
  os filtros padrao da fonte antes de
  desistir. Erro de verdade continua erro
  com tentar de novo.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 296" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 296 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, guarda):
    texto = ler(caminho)
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho + ": " + antigo[:60])
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


LOADER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeExtensionLoader.kt"
)
FONTE_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)
BUSCA_GLOBAL = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBuscaGlobal.kt"
)
UNIFICADA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt"
PAGING = "data/src/main/java/tachiyomi/data/source/SourcePagingSource.kt"

# 1) Detector de sem resultados + variantes do
# texto, junto da mensagem de erro da fonte.
trocar(
    LOADER,
    "/**\n"
    " * Mensagem em português pra erro vindo de dentro da fonte. A\n",
    "// INKVERSE pacote 297: fonte que sinaliza \"sem\n"
    "// resultados\" lancando excecao nao quebrou; e o\n"
    "// jeito dela dizer que nao achou nada ou que a\n"
    "// lista acabou. Isso vira estado vazio, nunca\n"
    "// tela de erro com detalhe tecnico cru.\n"
    "fun ehSemResultadosFonte(e: Throwable): Boolean =\n"
    "    generateSequence(e) { it.cause }.any { causa ->\n"
    "        val nome = causa.javaClass.simpleName\n"
    "        val mensagem = (causa.message ?: \"\").lowercase()\n"
    "        nome.contains(\"NoResults\") ||\n"
    "            nome.contains(\"NoResult\") ||\n"
    "            mensagem.contains(\"no more results\") ||\n"
    "            mensagem.contains(\"no results\") ||\n"
    "            mensagem.contains(\"no result found\") ||\n"
    "            mensagem.contains(\"sem resultados\") ||\n"
    "            mensagem.contains(\"nenhum resultado\")\n"
    "    }\n"
    "\n"
    "// INKVERSE pacote 297: outras formas do mesmo\n"
    "// texto pra tentar antes de desistir da busca:\n"
    "// sem acento, hifen/sublinhado virando espaco e\n"
    "// tudo junto (codigo \"Open-0604\" acha \"Open 0604\"\n"
    "// e \"Open0604\", e o contrario tambem).\n"
    "fun variantesBuscaFonte(texto: String): List<String> {\n"
    "    val semAcento = java.text.Normalizer.normalize(\n"
    "        texto,\n"
    "        java.text.Normalizer.Form.NFD,\n"
    "    ).replace(Regex(\"\\\\p{Mn}+\"), \"\")\n"
    "    val comEspaco = semAcento\n"
    "        .replace('-', ' ')\n"
    "        .replace('_', ' ')\n"
    "        .replace(Regex(\"\\\\s+\"), \" \")\n"
    "        .trim()\n"
    "    val junto = comEspaco.replace(\" \", \"\")\n"
    "    return listOf(semAcento, comEspaco, junto)\n"
    "        .map { it.trim() }\n"
    "        .filter { it.isNotBlank() && it != texto }\n"
    "        .distinct()\n"
    "}\n"
    "\n"
    "/**\n"
    " * Mensagem em português pra erro vindo de dentro da fonte. A\n",
    "fun ehSemResultadosFonte",
)

# 2) Mensagem: sem resultados sem detalhe tecnico.
trocar(
    LOADER,
    "    if (e is DeadTorrentException) {\n",
    "    if (ehSemResultadosFonte(e)) {\n"
    "        return \"Nenhum resultado encontrado nesta fonte.\"\n"
    "    }\n"
    "    if (e is DeadTorrentException) {\n",
    "Nenhum resultado encontrado nesta fonte.",
)

# 3) Tela da fonte de anime: sem resultados vira
# estado vazio; busca tenta variantes e sem os
# filtros padrao antes de desistir.
trocar(
    FONTE_ANIME,
    "            } catch (e: CancellationException) {\n"
    "                throw e\n"
    "            } catch (e: Throwable) {\n"
    "                if (minhaGeracao != geracao) return@launch\n"
    "                if (proxima) {\n",
    "            } catch (e: CancellationException) {\n"
    "                throw e\n"
    "            } catch (e: Throwable) {\n"
    "                if (minhaGeracao != geracao) return@launch\n"
    "                if (ehSemResultadosFonte(e)) {\n"
    "                    // INKVERSE pacote 297: sem resultados\n"
    "                    // nao e erro. Na busca, tenta as\n"
    "                    // variantes do texto e uma vez sem\n"
    "                    // os filtros padrao da fonte, que\n"
    "                    // podem esconder tudo; so desiste\n"
    "                    // se nenhuma trouxer titulo.\n"
    "                    var achou = false\n"
    "                    if (!proxima && modo == ListagemAnime.BUSCA &&\n"
    "                        texto.isNotBlank()\n"
    "                    ) {\n"
    "                        val tentativas =\n"
    "                            variantesBuscaFonte(texto)\n"
    "                                .map { it to true } +\n"
    "                                listOf(texto to false)\n"
    "                        for ((termo, comFiltros) in tentativas) {\n"
    "                            if (achou) break\n"
    "                            try {\n"
    "                                val resultado = chamarFonte {\n"
    "                                    withContext(Dispatchers.IO) {\n"
    "                                        val lista = if (comFiltros) {\n"
    "                                            filtrosAtuais\n"
    "                                                ?: atual.fonte\n"
    "                                                    .getFilterList()\n"
    "                                        } else {\n"
    "                                            AnimeFilterList()\n"
    "                                        }\n"
    "                                        val uteis = AnimeFilterList(\n"
    "                                            lista.filter {\n"
    "                                                it !is AnimeFilter.Header &&\n"
    "                                                    it !is\n"
    "                                                    AnimeFilter.Separator\n"
    "                                            },\n"
    "                                        )\n"
    "                                        atual.fonte.getSearchAnime(\n"
    "                                            1,\n"
    "                                            termo,\n"
    "                                            uteis,\n"
    "                                        )\n"
    "                                    }\n"
    "                                }\n"
    "                                if (minhaGeracao != geracao) {\n"
    "                                    return@launch\n"
    "                                }\n"
    "                                val novos =\n"
    "                                    sanitizarAnimes(resultado.animes)\n"
    "                                if (novos.isNotEmpty()) {\n"
    "                                    animes = novos\n"
    "                                    pagina = 1\n"
    "                                    temProxima = resultado.hasNextPage\n"
    "                                    erro = null\n"
    "                                    erroPaginacao = null\n"
    "                                    achou = true\n"
    "                                }\n"
    "                            } catch (e2: CancellationException) {\n"
    "                                throw e2\n"
    "                            } catch (e2: Throwable) {\n"
    "                                if (!ehSemResultadosFonte(e2)) {\n"
    "                                    if (minhaGeracao == geracao) {\n"
    "                                        animes = emptyList()\n"
    "                                        erro = mensagemErroFonte(e2)\n"
    "                                    }\n"
    "                                    achou = true\n"
    "                                }\n"
    "                            }\n"
    "                        }\n"
    "                    }\n"
    "                    if (!achou) {\n"
    "                        if (proxima) {\n"
    "                            temProxima = false\n"
    "                        } else {\n"
    "                            animes = emptyList()\n"
    "                            temProxima = false\n"
    "                            erro = null\n"
    "                        }\n"
    "                    }\n"
    "                } else if (proxima) {\n",
    "ehSemResultadosFonte(e)",
)

# 3b) Busca que devolve lista vazia (sem excecao)
# entra no mesmo caminho de tentar variantes.
trocar(
    FONTE_ANIME,
    "                val novos = sanitizarAnimes(resultado.animes)\n",
    "                val novos = sanitizarAnimes(resultado.animes)\n"
    "                if (!proxima && modo == ListagemAnime.BUSCA &&\n"
    "                    texto.isNotBlank() && novos.isEmpty()\n"
    "                ) {\n"
    "                    // INKVERSE pacote 297: lista vazia na\n"
    "                    // busca tenta as variantes igual a\n"
    "                    // excecao de sem resultados.\n"
    "                    throw Exception(\"No more results found\")\n"
    "                }\n",
    "lista vazia na",
)

# 4) Busca global de anime: sem resultados e
# vazio, sem icone de erro.
trocar(
    BUSCA_GLOBAL,
    "                                    ResultadoBuscaGlobal(\n"
    "                                        fonte = carregada,\n"
    "                                        erro = mensagemErroFonte(e)\n"
    "                                            .substringBefore(\"\\n\"),\n"
    "                                        carregando = false,\n"
    "                                    )\n",
    "                                    ResultadoBuscaGlobal(\n"
    "                                        fonte = carregada,\n"
    "                                        // INKVERSE pacote 297: sem\n"
    "                                        // resultados e vazio, nao erro.\n"
    "                                        erro = if (\n"
    "                                            ehSemResultadosFonte(e)\n"
    "                                        ) {\n"
    "                                            null\n"
    "                                        } else {\n"
    "                                            mensagemErroFonte(e)\n"
    "                                                .substringBefore(\"\\n\")\n"
    "                                        },\n"
    "                                        carregando = false,\n"
    "                                    )\n",
    "ehSemResultadosFonte(e)",
)

# 5) Busca unica: import do detector e os dois
# lados sem cara de erro.
trocar(
    UNIFICADA,
    "import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.ehSemResultadosFonte\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte\n",
    "ehSemResultadosFonte",
)
trocar(
    UNIFICADA,
    "            // INKVERSE pacote 276: mesma mensagem\n"
    "            // em portugues do lado anime, sem o\n"
    "            // erro tecnico cru em ingles na tela.\n"
    "            erro = mensagemErroFonte(e).substringBefore(\"\\n\"),\n",
    "            // INKVERSE pacote 276: mesma mensagem\n"
    "            // em portugues do lado anime, sem o\n"
    "            // erro tecnico cru em ingles na tela.\n"
    "            // INKVERSE pacote 297: sem resultados\n"
    "            // e vazio, nao erro.\n"
    "            erro = if (ehSemResultadosFonte(e)) {\n"
    "                null\n"
    "            } else {\n"
    "                mensagemErroFonte(e).substringBefore(\"\\n\")\n"
    "            },\n",
    "sem resultados\n            // e vazio",
)
trocar(
    UNIFICADA,
    "        base.copy(\n"
    "            erro = mensagemErroFonte(e).substringBefore(\"\\n\"),\n"
    "            carregando = false,\n"
    "        )\n",
    "        base.copy(\n"
    "            // INKVERSE pacote 297: sem resultados\n"
    "            // e vazio, nao erro.\n"
    "            erro = if (ehSemResultadosFonte(e)) {\n"
    "                null\n"
    "            } else {\n"
    "                mensagemErroFonte(e).substringBefore(\"\\n\")\n"
    "            },\n"
    "            carregando = false,\n"
    "        )\n",
    "erro = if (ehSemResultadosFonte(e))",
)

# 6) Manga, fonte aberta: busca tenta variantes
# e sem filtros; sem resultados vira o estado
# vazio que ja existia, paginacao so encerra.
trocar(
    PAGING,
    "    override suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage {\n"
    "        return source.getSearchManga(currentPage, query, filters)\n"
    "    }\n",
    "    override suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage {\n"
    "        try {\n"
    "            val primeiraPagina =\n"
    "                source.getSearchManga(currentPage, query, filters)\n"
    "            if (primeiraPagina.mangas.isNotEmpty() ||\n"
    "                currentPage > 1 || query.isBlank()\n"
    "            ) {\n"
    "                return primeiraPagina\n"
    "            }\n"
    "            // INKVERSE pacote 297: lista vazia na busca\n"
    "            // tenta as variantes igual a excecao.\n"
    "            throw NoResultsException()\n"
    "        } catch (e: Exception) {\n"
    "            // INKVERSE pacote 297: sem resultados nao\n"
    "            // e erro; na primeira pagina, tenta as\n"
    "            // variantes do texto e uma vez sem os\n"
    "            // filtros padrao antes de desistir.\n"
    "            if (!ehSemResultadosManga(e)) throw e\n"
    "            if (currentPage > 1 || query.isBlank()) throw e\n"
    "            val tentativas = variantesBuscaManga(query)\n"
    "                .map { it to filters } +\n"
    "                listOf(query to FilterList())\n"
    "            for ((termo, filtrosTentativa) in tentativas) {\n"
    "                try {\n"
    "                    val pagina = source.getSearchManga(\n"
    "                        currentPage,\n"
    "                        termo,\n"
    "                        filtrosTentativa,\n"
    "                    )\n"
    "                    if (pagina.mangas.isNotEmpty()) return pagina\n"
    "                } catch (e2: Exception) {\n"
    "                    if (!ehSemResultadosManga(e2)) throw e2\n"
    "                }\n"
    "            }\n"
    "            throw NoResultsException()\n"
    "        }\n"
    "    }\n",
    "ehSemResultadosManga(e)",
)
trocar(
    PAGING,
    "        } catch (e: CancellationException) {\n"
    "            throw e\n"
    "        } catch (e: Exception) {\n"
    "            LoadResult.Error(e)\n"
    "        }\n",
    "        } catch (e: CancellationException) {\n"
    "            throw e\n"
    "        } catch (e: Exception) {\n"
    "            // INKVERSE pacote 297: excecao de sem\n"
    "            // resultados vira o estado vazio da\n"
    "            // pagina vazia; na paginacao, so encerra.\n"
    "            when {\n"
    "                e is NoResultsException -> LoadResult.Error(e)\n"
    "                ehSemResultadosManga(e) && page > 1 ->\n"
    "                    LoadResult.Page(\n"
    "                        data = emptyList(),\n"
    "                        prevKey = null,\n"
    "                        nextKey = null,\n"
    "                    )\n"
    "                ehSemResultadosManga(e) ->\n"
    "                    LoadResult.Error(NoResultsException())\n"
    "                else -> LoadResult.Error(e)\n"
    "            }\n"
    "        }\n",
    "ehSemResultadosManga(e) && page > 1",
)
trocar(
    PAGING,
    "class NoResultsException : Exception()\n",
    "class NoResultsException : Exception()\n"
    "\n"
    "// INKVERSE pacote 297: mesmo detector do lado\n"
    "// anime; fonte que sinaliza sem resultados por\n"
    "// excecao nao quebrou.\n"
    "private fun ehSemResultadosManga(e: Throwable): Boolean =\n"
    "    generateSequence(e) { it.cause }.any { causa ->\n"
    "        val nome = causa.javaClass.simpleName\n"
    "        val mensagem = (causa.message ?: \"\").lowercase()\n"
    "        nome.contains(\"NoResults\") ||\n"
    "            nome.contains(\"NoResult\") ||\n"
    "            mensagem.contains(\"no more results\") ||\n"
    "            mensagem.contains(\"no results\") ||\n"
    "            mensagem.contains(\"no result found\") ||\n"
    "            mensagem.contains(\"sem resultados\") ||\n"
    "            mensagem.contains(\"nenhum resultado\")\n"
    "    }\n"
    "\n"
    "// INKVERSE pacote 297: outras formas do mesmo\n"
    "// texto pra tentar antes de desistir da busca.\n"
    "private fun variantesBuscaManga(texto: String): List<String> {\n"
    "    val semAcento = java.text.Normalizer.normalize(\n"
    "        texto,\n"
    "        java.text.Normalizer.Form.NFD,\n"
    "    ).replace(Regex(\"\\\\p{Mn}+\"), \"\")\n"
    "    val comEspaco = semAcento\n"
    "        .replace('-', ' ')\n"
    "        .replace('_', ' ')\n"
    "        .replace(Regex(\"\\\\s+\"), \" \")\n"
    "        .trim()\n"
    "    val junto = comEspaco.replace(\" \", \"\")\n"
    "    return listOf(semAcento, comEspaco, junto)\n"
    "        .map { it.trim() }\n"
    "        .filter { it.isNotBlank() && it != texto }\n"
    "        .distinct()\n"
    "}\n",
    "fun ehSemResultadosManga",
)

# 7) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-BUSCA-SEM-RESULTADOS-297.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 297" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "nao encontra nada nao aparece mais como erro" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Busca dentro da fonte que nao encontra nada nao aparece mais como erro: mostra que nao achou, e o app tenta outras formas do texto (com e sem hifen, sem acento) antes de desistir.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Searching inside a source and finding nothing no longer shows as an error: it says nothing was found, and the app tries other forms of the text (with and without hyphen, without accents) before giving up.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 297 aplicado.")
