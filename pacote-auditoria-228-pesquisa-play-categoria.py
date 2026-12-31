#!/usr/bin/env python3
"""INKVERSE pacote 228 - Etapa 5 pesquisa Play.

Terceira fatia da Etapa 5, na fila do pacote 227:
pesquisa unificada por categoria (filmes, series,
animes, doramas) na busca global existente, so com
fontes instaladas e habilitadas que declaram o tipo
e a capacidade SEARCH no contrato do pacote 226.
Extensao de anime atual e LEGACY_ANIME: entra em
Anime/Todos e nunca em Filme, Serie ou Dorama por
presuncao; categoria sem fonte compativel mostra
aviso honesto, sem tela falsa. Reusa concorrencia
limitada, timeout, cancelamento, 18+, ocultar na
biblioteca e fonte identificada no grupo, que ja
valem na busca global. Nenhuma extensao substituida,
nenhuma fonte embutida, nenhum scraping. Conta por
ultimo (decisao do Jefferson, 2026-12-31). Nunca
toca .github/workflows/. Exige o pacote 227
aplicado; antes dele, aborta sem escrever.
Idempotente e convergente de estado parcial.
"""

import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {
    "docs/architecture/INKVERSE-PLAY-EXTENSIONS-228.md": """# INKVERSE Play + Extensions — pacote 228

Terceira fatia da Etapa 5, na fila do pacote 227:
pesquisa unificada por categoria. Conta/sincronizacao
por ultimo (decisao do Jefferson em 2026-12-31).

## O que o 228 fez

- Chips de categoria na busca global de anime
  (Todos, Filme, Serie, Anime, Dorama), reusando a
  tela e o motor de busca existentes: concorrencia
  limitada a 4 fontes, timeout por fonte,
  cancelamento, 18+ pela preferencia de sempre,
  ocultar na biblioteca e grupo identificado pela
  fonte, agora com o tipo no cabecalho do grupo.
- So entra fonte instalada e habilitada que declara
  o tipo escolhido e a capacidade SEARCH no contrato
  do pacote 226 (`PlaySourceCapabilities.supports`).
  A extensao de anime atual declara `LEGACY_ANIME`:
  entra em Anime e em Todos, e nunca em Filme, Serie
  ou Dorama por presuncao.
- Categoria sem fonte compativel nao inventa
  resultado nem tela falsa: mostra aviso de que
  nenhuma fonte habilitada suporta a categoria ainda.
  Filme, serie e dorama aparecem na pesquisa quando
  uma fonte instalada declarar o tipo no contrato.
- Nenhuma extensao existente substituida, nenhuma
  fonte embutida, nenhum scraping, nenhum dado
  tocado. Texto novo nos tres idiomas.

## Fila da Etapa 5

1. Catalogo e detalhes do Play por tipo, reusando
   biblioteca, historico, downloads e player do
   anime.
2. Listas e acompanhamento locais por tipo (quero
   assistir, assistindo, pausado, concluido,
   abandonado; filme: quero assistir/assistido).
""",
}

BUSCA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBuscaGlobal.kt"
)

EDICOES = {
    BUSCA: [
        (
            "import androidx.compose.ui.unit.dp\n"
            "import coil3.compose.AsyncImage\n",
            "import androidx.compose.ui.unit.dp\n"
            "import app.inkverse.feature.watch.PlayCapability\n"
            "import app.inkverse.feature.watch"
            ".PlaySourceCapabilities\n"
            "import app.inkverse.feature.watch.WatchContentType\n"
            "import coil3.compose.AsyncImage\n",
        ),
        (
            "    var resultados by remember {\n"
            "        mutableStateOf<List<ResultadoBuscaGlobal>>"
            "(emptyList())\n"
            "    }\n",
            "    // INKVERSE pacote 228 (Etapa 5): categoria do\n"
            "    // Play escolhida na pesquisa unificada; null\n"
            "    // e todas as categorias que a fonte declara.\n"
            "    var tipoPlay by remember {\n"
            "        mutableStateOf<WatchContentType?>(null)\n"
            "    }\n"
            "    var resultados by remember {\n"
            "        mutableStateOf<List<ResultadoBuscaGlobal>>"
            "(emptyList())\n"
            "    }\n",
        ),
        (
            "    fun executarBusca(textoAlvo: String, "
            "incluirAdultasAlvo: Boolean) {\n",
            "    fun executarBusca(\n"
            "        textoAlvo: String,\n"
            "        incluirAdultasAlvo: Boolean,\n"
            "        tipoAlvo: WatchContentType? = tipoPlay,\n"
            "    ) {\n",
        ),
        (
            "        val fontes = estado.fontesCarregadas"
            ".filter { carregada ->\n"
            "            val chave = \"fonte:\" + carregada.id\n"
            "            chave !in estado.fontesDesativadas &&\n",
            "        val fontes = estado.fontesCarregadas"
            ".filter { carregada ->\n"
            "            val chave = \"fonte:\" + carregada.id\n"
            "            // INKVERSE pacote 228 (Etapa 5): so\n"
            "            // fonte habilitada compativel com a\n"
            "            // categoria. Extensao de anime atual\n"
            "            // declara LEGACY_ANIME (pacote 226):\n"
            "            // entra em Anime/Todos, nunca em\n"
            "            // Filme, Serie ou Dorama por presuncao.\n"
            "            val capacidades =\n"
            "                PlaySourceCapabilities.LEGACY_ANIME\n"
            "            val compativel = if (tipoAlvo == null) {\n"
            "                PlayCapability.SEARCH in\n"
            "                    capacidades.capabilities\n"
            "            } else {\n"
            "                capacidades.supports(\n"
            "                    tipoAlvo,\n"
            "                    PlayCapability.SEARCH,\n"
            "                )\n"
            "            }\n"
            "            compativel &&\n"
            "                chave !in estado.fontesDesativadas &&\n",
        ),
        (
            "        Row(\n"
            "            horizontalArrangement = "
            "Arrangement.spacedBy(8.dp),\n"
            "            modifier = Modifier.padding(top = 4.dp),\n"
            "        ) {\n"
            "            listOf(\n"
            "                MR.strings.ink_todos,\n",
            "        // INKVERSE pacote 228 (Etapa 5): chips de\n"
            "        // categoria do Play; trocar a categoria\n"
            "        // refaz a busca so nas fontes compativeis.\n"
            "        LazyRow(\n"
            "            horizontalArrangement = "
            "Arrangement.spacedBy(8.dp),\n"
            "            modifier = Modifier.padding(top = 4.dp),\n"
            "        ) {\n"
            "            item {\n"
            "                FilterChip(\n"
            "                    selected = tipoPlay == null,\n"
            "                    onClick = {\n"
            "                        tipoPlay = null\n"
            "                        if (termoBuscado.isNotBlank()) {\n"
            "                            executarBusca(\n"
            "                                termoBuscado,\n"
            "                                incluirAdultas,\n"
            "                                null,\n"
            "                            )\n"
            "                        }\n"
            "                    },\n"
            "                    label = {\n"
            "                        Text(\n"
            "                            stringResource(\n"
            "                                MR.strings.ink_todos,\n"
            "                            ),\n"
            "                        )\n"
            "                    },\n"
            "                )\n"
            "            }\n"
            "            items(\n"
            "                listOf(\n"
            "                    WatchContentType.MOVIE,\n"
            "                    WatchContentType.SERIES,\n"
            "                    WatchContentType.ANIME,\n"
            "                    WatchContentType.DRAMA,\n"
            "                ),\n"
            "            ) { tipo ->\n"
            "                FilterChip(\n"
            "                    selected = tipoPlay == tipo,\n"
            "                    onClick = {\n"
            "                        tipoPlay = tipo\n"
            "                        if (termoBuscado.isNotBlank()) {\n"
            "                            executarBusca(\n"
            "                                termoBuscado,\n"
            "                                incluirAdultas,\n"
            "                                tipo,\n"
            "                            )\n"
            "                        }\n"
            "                    },\n"
            "                    label = {\n"
            "                        Text(rotuloTipoPlay(tipo))\n"
            "                    },\n"
            "                )\n"
            "            }\n"
            "        }\n"
            "        Row(\n"
            "            horizontalArrangement = "
            "Arrangement.spacedBy(8.dp),\n"
            "            modifier = Modifier.padding(top = 4.dp),\n"
            "        ) {\n"
            "            listOf(\n"
            "                MR.strings.ink_todos,\n",
        ),
        (
            "                    text = stringResource("
            "MR.strings.ink_nenhuma_fonte_entrou_nesta_busca),\n",
            "                    text = stringResource(\n"
            "                        if (\n"
            "                            tipoPlay != null &&\n"
            "                            tipoPlay !=\n"
            "                            WatchContentType.ANIME\n"
            "                        ) {\n"
            "                            MR.strings\n"
            "                                .ink_play_sem_fonte_categoria\n"
            "                        } else {\n"
            "                            MR.strings\n"
            "                                .ink_nenhuma_fonte_entrou_nesta_busca\n"
            "                        },\n"
            "                    ),\n",
        ),
        (
            "                    text = rotuloIdiomaBusca"
            "(fonte.idioma) +\n"
            "                        if (fonte.adulta) "
            "\" \\u2022 18+\" else \"\",\n",
            "                    text = rotuloIdiomaBusca"
            "(fonte.idioma) +\n"
            "                        \" \\u2022 \" +\n"
            "                        rotuloTipoPlay"
            "(WatchContentType.ANIME) +\n"
            "                        if (fonte.adulta) "
            "\" \\u2022 18+\" else \"\",\n",
        ),
    ],
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        (
            '    <string name="ink_play_suporta">Supports</string>\n',
            '    <string name="ink_play_suporta">Supports</string>\n'
            '    <string name="ink_play_sem_fonte_categoria">'
            "No enabled source supports this category yet. "
            "Installed anime extensions only declare Anime; "
            "movies, series and dramas appear when a source "
            "declares them.</string>\n",
        ),
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        (
            '    <string name="ink_play_suporta">Suporta</string>\n',
            '    <string name="ink_play_suporta">Suporta</string>\n'
            '    <string name="ink_play_sem_fonte_categoria">'
            "Nenhuma fonte habilitada suporta esta categoria "
            "ainda. As extensões de anime instaladas só "
            "declaram Anime; filmes, séries e doramas "
            "aparecem quando uma fonte declarar.</string>\n",
        ),
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        (
            '    <string name="ink_play_suporta">Suporta</string>\n',
            '    <string name="ink_play_suporta">Suporta</string>\n'
            '    <string name="ink_play_sem_fonte_categoria">'
            "Nenhuma fonte habilitada suporta esta categoria "
            "ainda. As extensões de anime instaladas só "
            "declaram Anime; filmes, séries e doramas "
            "aparecem quando uma fonte declarar.</string>\n",
        ),
    ],
}

NOVIDADE_PT = (
    "- A busca global ganhou chips de categoria do Play\n"
    "  (Todos, Filme, Série, Anime e Dorama): a pesquisa\n"
    "  só usa fontes habilitadas que suportam a categoria\n"
    "  escolhida, e avisa quando nenhuma fonte suporta.\n"
)
NOVIDADE_EN = (
    "- Global search gained Play category chips (All,\n"
    "  Movie, Series, Anime and Drama): search only uses\n"
    "  enabled sources that support the chosen category,\n"
    "  and says so when no source supports it.\n"
)

SECAO_CHANGELOG = """
## INKVERSE pacote 228 — Etapa 5 pesquisa Play por categoria

Terceira fatia da Etapa 5 (fila do pacote 227):
pesquisa unificada por categoria na busca global
existente, com chips Todos/Filme/Série/Anime/Dorama.
Só entra fonte instalada e habilitada que declara o
tipo e a capacidade SEARCH no contrato do pacote 226;
a extensão de anime atual declara `LEGACY_ANIME`, então
entra em Anime/Todos e nunca em Filme, Série ou Dorama
por presunção, e categoria sem fonte compatível mostra
aviso honesto, sem tela falsa. Concorrência limitada,
timeout, cancelamento, 18+, ocultar na biblioteca e
fonte identificada no grupo seguem como já valiam.
Nenhuma extensão existente substituída, nenhuma fonte
embutida, nenhum scraping, nenhum dado tocado.
Conta/sincronização segue por último (decisão do
Jefferson em 2026-12-31). Sem migração; texto novo nos
três idiomas e NOVIDADES anotado pt+en.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "chips de categoria do Play" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 228 -->",
        texto,
        count=1,
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n",
            "## Português\n\n" + NOVIDADE_PT,
            1,
        )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n",
            "## English\n\n" + NOVIDADE_EN,
            1,
        )
    return texto


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 227" not in texto_changelog:
        print(
            "Pacote 228 aguardando: o pacote 227 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 227."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 228 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 228 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    arquivos["NOVIDADES.md"] = novidades(ler("NOVIDADES.md"))

    if "## INKVERSE pacote 228" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 228 aplicado: pesquisa Play por categoria.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
