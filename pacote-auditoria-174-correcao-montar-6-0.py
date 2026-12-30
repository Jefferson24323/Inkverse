#!/usr/bin/env python3
# INKVERSE pacote 174 - correcao dos 4 erros do Montar
# da release 6.0 (log enviado pelo Jefferson). Erros
# antigos da leva sem Montar, todos no modulo :app:
# 1. BuscaUnificada.kt:185 (pacote 171): getAll() e
#    suspend e era chamado fora de corrotina. A busca
#    agora roda inteira dentro do escopo da tela.
# 2. AnimeBanco.kt:1973 (pacote 169): o sum(min(...))
#    da retrospectiva volta Double do SQLDelight e o
#    campo espera Long; converte com toLong(), mantendo
#    o teto de 6 horas por episodio da consulta.
# 3-4. ContadorDadosMoveis.kt:219-220 (pacote 162):
#    TrafficStats.UNSUPPORTED e Int e os bytes sao
#    Long; compara com toLong().
# Varredura nos arquivos dos pacotes 162, 169 e 171:
# nenhum outro do mesmo tipo (UNSUPPORTED so ali,
# sum(min so na retrospectiva, getAll suspend so ali).
# Construido sobre o main com 11-173, sem desfazer
# nada. Nao toca em .github/workflows/. Idempotente e
# de estado parcial: confere tudo antes de escrever;
# ancora ausente ou repetida aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

SECAO = """
## INKVERSE pacote 174 — correção do Montar da 6.0

- Corrige os 4 erros de compilação que o Montar da
  release 6.0 mostrou, antigos da leva sem Montar: a
  busca única chamava a lista de fontes de mangá fora
  de corrotina (agora a busca roda inteira no escopo
  da tela), o tempo assistido da retrospectiva voltava
  número decimal do banco e vira inteiro mantendo o
  teto de 6 horas por episódio, e o contador de dados
  móveis comparava os bytes com a constante do Android
  no tipo errado. Nenhuma função muda.
"""

BUSCA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt"
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"

EDITS = [
    (
        BUSCA,
        "    fun fontesManga(): List<Source> {\n",
        "    suspend fun fontesManga(): List<Source> {\n",
    ),
    (
        BUSCA,
        """        termoBuscado = texto
        val mangas = fontesManga()
        val animes = fontesAnime()
        val iniciais = mangas.map { fonte ->
            ResultadoBuscaUnificada(
                midia = MIDIA_MANGA,
                fonteId = fonte.id,
                nome = fonte.name,
                idioma = fonte.legacyLang,
            )
        } + animes.map { carregada ->
            ResultadoBuscaUnificada(
                midia = MIDIA_ANIME,
                fonteId = carregada.id,
                nome = carregada.nome,
                idioma = carregada.idioma,
                adulta = carregada.adulta,
            )
        }
        resultados = iniciais
        buscando = iniciais.isNotEmpty()
        if (iniciais.isEmpty()) return

        fun publicar(resultado: ResultadoBuscaUnificada) {
            if (minhaGeracao != geracao) return
            resultados = resultados.map { atual ->
                if (atual.midia == resultado.midia &&
                    atual.fonteId == resultado.fonteId
                ) {
                    resultado
                } else {
                    atual
                }
            }
        }

        tarefa = escopo.launch {
            try {
                val permissoes = Semaphore(FONTES_AO_MESMO_TEMPO_UNIFICADA)
                coroutineScope {
                    val buscasManga = mangas.map { fonte ->
                        async {
                            permissoes.withPermit {
                                publicar(buscarNaFonteManga(context, fonte, texto))
                            }
                        }
                    }
                    val buscasAnime = animes.map { carregada ->
                        async {
                            permissoes.withPermit {
                                publicar(buscarNaFonteAnime(context, carregada, texto))
                            }
                        }
                    }
                    (buscasManga + buscasAnime).awaitAll()
                }
            } catch (e: CancellationException) {
                throw e
            } finally {
                if (minhaGeracao == geracao) {
                    buscando = false
                }
            }
        }
    }
""",
        """        termoBuscado = texto
        tarefa = escopo.launch {
            try {
                val mangas = fontesManga()
                val animes = fontesAnime()
                val iniciais = mangas.map { fonte ->
                    ResultadoBuscaUnificada(
                        midia = MIDIA_MANGA,
                        fonteId = fonte.id,
                        nome = fonte.name,
                        idioma = fonte.legacyLang,
                    )
                } + animes.map { carregada ->
                    ResultadoBuscaUnificada(
                        midia = MIDIA_ANIME,
                        fonteId = carregada.id,
                        nome = carregada.nome,
                        idioma = carregada.idioma,
                        adulta = carregada.adulta,
                    )
                }
                resultados = iniciais
                buscando = iniciais.isNotEmpty()
                if (iniciais.isEmpty()) return@launch

                fun publicar(resultado: ResultadoBuscaUnificada) {
                    if (minhaGeracao != geracao) return
                    resultados = resultados.map { atual ->
                        if (atual.midia == resultado.midia &&
                            atual.fonteId == resultado.fonteId
                        ) {
                            resultado
                        } else {
                            atual
                        }
                    }
                }

                val permissoes = Semaphore(FONTES_AO_MESMO_TEMPO_UNIFICADA)
                coroutineScope {
                    val buscasManga = mangas.map { fonte ->
                        async {
                            permissoes.withPermit {
                                publicar(buscarNaFonteManga(context, fonte, texto))
                            }
                        }
                    }
                    val buscasAnime = animes.map { carregada ->
                        async {
                            permissoes.withPermit {
                                publicar(buscarNaFonteAnime(context, carregada, texto))
                            }
                        }
                    }
                    (buscasManga + buscasAnime).awaitAll()
                }
            } catch (e: CancellationException) {
                throw e
            } finally {
                if (minhaGeracao == geracao) {
                    buscando = false
                }
            }
        }
    }
""",
    ),
    (
        ANIME + "AnimeBanco.kt",
        "            (tempoAssistidosMs + tempoParcialMs) to\n",
        "            (tempoAssistidosMs + tempoParcialMs).toLong() to\n",
    ),
    (
        ANIME + "ContadorDadosMoveis.kt",
        "        if (recebidos == TrafficStats.UNSUPPORTED ||\n"
        "            enviados == TrafficStats.UNSUPPORTED\n",
        "        if (recebidos == TrafficStats.UNSUPPORTED.toLong() ||\n"
        "            enviados == TrafficStats.UNSUPPORTED.toLong()\n",
    ),
]


def main() -> int:
    # O pacote 173 precisa ter aplicado antes (os dois
    # rodam em ordem alfabetica na mesma rodada).
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("CHANGELOG.md nao encontrado; abortando.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE 6.0" not in texto_changelog:
        print("Pacote 173 ainda nao aplicado; abortando sem escrever.")
        return 1

    # Confere tudo antes de escrever qualquer coisa.
    # Varias edicoes caem no mesmo arquivo, entao o plano
    # acumula sobre o texto ja editado de cada arquivo.
    textos = {}
    for caminho, antigo, novo in EDITS:
        if caminho not in textos:
            arquivo = ROOT / caminho
            if not arquivo.exists():
                print("Arquivo nao encontrado: " + caminho)
                return 1
            textos[caminho] = arquivo.read_text(encoding="utf-8")
        texto = textos[caminho]
        if texto.count(novo) == 1 and (
            texto.count(antigo) == 0
            or (antigo in novo and texto.count(antigo) == 1)
        ):
            continue
        if texto.count(antigo) == 1 and (
            texto.count(novo) == 0 or novo in antigo
        ):
            textos[caminho] = texto.replace(antigo, novo)
            continue
        print("Ancora ausente ou repetida em " + caminho)
        return 1

    if "pacote 174" in texto_changelog:
        if texto_changelog.count("pacote 174") != 1:
            print("Secao 174 repetida no CHANGELOG; abortando.")
            return 1
    else:
        textos["CHANGELOG.md"] = texto_changelog.rstrip("\n") + "\n" + SECAO

    for caminho, texto in textos.items():
        (ROOT / caminho).write_text(texto, encoding="utf-8")
    print("Pacote 174 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
