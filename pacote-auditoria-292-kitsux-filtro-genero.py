#!/usr/bin/env python3
# INKVERSE pacote 292: primeira fatia do link
# github.com/richtunic/Kitsu-X que o Jefferson
# mandou em 2027-01-01, conferido contra o app
# atual. Kitsu X: continuacao independente do
# Aniyomi (v1.1.1), anime e manga com visual
# proprio, fontes por repositorio cadastrado,
# Inicio com Continuar, Descobrir com temporada/
# tendencias/genero (Jikan e AniList, com cache),
# Recentes em quatro modos, player mpv e
# trackers. Licenca Apache 2.0 (LICENSE do
# repositorio): adaptar com credito; a ideia
# entra com codigo proprio.
# Quase tudo ja existe: fontes e lojas
# cadastradas, Navegar de anime igual ao manga
# (275), busca global igual (276) e por voz
# (278), Inicio com Continuar e banner, animes
# da temporada do AniList com cache de 12h e
# tocar pra buscar nas fontes (98), biblioteca
# com categorias/filtros, historico unico,
# atualizacoes agrupadas por dia, downloads,
# player MPV com play direto (259), pulo offline
# (279) e escurecer (286), trackers dos dois
# lados sem andar pra tras (277) e filtro de
# tracker (281), velocidade (271).
# O que faltava e entra, ideia do Descobrir
# dele (filtrar por genero): a fileira de animes
# da temporada/recomendados do Inicio ganha
# chips de genero (Todos + generos da lista,
# os mais frequentes primeiro) e filtra na
# hora, sem buscar de novo. Os generos ja
# vinham na resposta do AniList e so apareciam
# no cartao; a posicao no ranking continua a
# original. Genero que some numa atualizacao
# volta pra Todos sozinho.
# Sobre o 291, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Kitsu X conferido, filtro por
# genero na temporada (pacote 292)

Link que o Jefferson mandou em 2027-01-01:
github.com/richtunic/Kitsu-X. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Kitsu X (v1.1.1): continuacao independente
  do Aniyomi, anime e manga num app so, com
  visual proprio (capas arredondadas, progresso
  na capa, barra inferior flutuante), fontes
  por repositorio que a pessoa cadastra, sem
  conteudo embutido. Inicio com Continuar
  assistindo/lendo, Explorar com Descobrir
  (temporada, estreias e tendencias com filtro
  de genero, metadados Jikan/AniList com
  cache), Buscar, Extensoes e Migracoes;
  Recentes com Novos/Historico/Todos/Agrupados
  por obra expansivel; player mpv, downloads
  com erro copiavel, atualizacao programada
  com resumo de pulados/erros e trackers
  AniList/MyAnimeList/Kitsu/Shikimori/Bangumi.
- Licenca Apache 2.0, conferida no LICENSE
  do repositorio. Adaptar com credito; a
  fatia entrou com codigo proprio.

## O que ja existia (nao refeito)

- Fontes e lojas cadastradas pelo usuario
  nos dois lados, Navegar de anime igual ao
  manga (275), busca global igual ao manga
  com chips e estado mantido (276) e busca
  por voz (278).
- Inicio com Continuar, banner Em alta que
  gira (248) e animes da temporada do AniList
  com cache de 12 horas, tocar abrindo a busca
  nas fontes instaladas e erro com tentar de
  novo (98).
- Biblioteca dos dois lados com categorias,
  pastas, filtros e selecao em lote; historico
  unico; atualizacoes agrupadas por dia com
  erros em portugues; downloads com fila,
  pausar/retomar e motivos.
- Player MPV com play direto na maior
  qualidade e folha HQ (259), pulo com tempos
  guardados offline (279), escurecer alem do
  minimo (286), torrent (251, 272) e previa
  da legenda (280).
- Trackers dos dois lados inclusive
  MangaBaka, progresso nunca pra tras (277),
  filtro de tracker na biblioteca de animes
  (281), conta Supabase, velocidade pra
  biblioteca grande (271) e atualizacao
  propria com origem/tamanho/SHA-256.

## O que nao cabe ou esta adiado

- Marca e visual dele (paleta, logo, barra
  flutuante do jeito dele): fora; a identidade
  do INKVERSE e roxo/ciano com preto absoluto
  e os layouts escolhiveis que ja existem.
- Fonte embutida e scraping especifico: fora,
  como sempre; fonte aqui e cadastrada pelo
  usuario.
- Cor dinamica seguindo a capa: briga com a
  identidade, fora como nas outras referencias.

## O que entrou

Filtro por genero na fileira de animes da
temporada (Animes Recomendados no layout
principal), ideia do Descobrir do Kitsu X:
chips Todos + os generos presentes na lista
carregada, os mais frequentes primeiro, acima
da fileira. Tocar num genero filtra na hora,
sem rede e sem buscar de novo (os generos ja
vinham na resposta do AniList e so apareciam
no cartao); tocar de novo ou em Todos volta
a lista inteira. O numero de posicao no canto
da capa continua sendo o do ranking original,
nao o da lista filtrada. Se uma atualizacao
trouxer lista sem o genero escolhido, o
filtro volta pra Todos sozinho em vez de
mostrar fileira vazia. Nada nasce ligado:
sem tocar em chip, a fileira e a mesma de
antes.

## Fila do Kitsu X pras proximas fatias

1. Recentes agrupados por obra expansivel
   (Novos/Todos/Agrupados dele) nos dois
   lados, sem perder o agrupado por dia.
2. Tentar de novo uma fonte so na busca
   global, mantendo os resultados das outras
   (casa com a busca igual ao manga, 276).
3. Erro de download com detalhe copiavel
   pra reportar, nos dois lados.
4. Resumo da atualizacao programada com
   novidades, pulados e erros separados
   (casa com a fila do 280).
5. Descobrir com estreias e tendencias alem
   da temporada, secoes com cache proprio
   que falham sem derrubar as outras.
6. Progresso do episodio desenhado na capa
   do Continuar assistindo do Inicio.
"""

CHANGELOG = """
## INKVERSE pacote 292
- Primeira fatia do link do Kitsu X conferido
  contra o app: continuacao do Aniyomi com
  visual proprio, licenca Apache 2.0, adaptar
  com credito. Quase tudo ja existia. Entra o
  filtro por genero do Descobrir dele na
  fileira de animes da temporada/recomendados
  do Inicio: chips Todos + generos da lista
  filtram na hora, sem buscar de novo, com a
  posicao do ranking original mantida.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 291" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 291 ainda nao aplicado; abortando sem escrever.")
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


TEMPORADA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimesTemporada.kt"
)

# 1) Imports do chip e da lista de generos, na
# ordem alfabetica da casa.
trocar(
    TEMPORADA,
    "import androidx.compose.foundation.lazy.LazyRow\n"
    "import androidx.compose.foundation.lazy.itemsIndexed\n",
    "import androidx.compose.foundation.lazy.LazyRow\n"
    "import androidx.compose.foundation.lazy.items\n"
    "import androidx.compose.foundation.lazy.itemsIndexed\n",
    "import androidx.compose.foundation.lazy.items\n",
)
trocar(
    TEMPORADA,
    "import androidx.compose.material3.CircularProgressIndicator\n"
    "import androidx.compose.material3.Icon\n",
    "import androidx.compose.material3.CircularProgressIndicator\n"
    "import androidx.compose.material3.FilterChip\n"
    "import androidx.compose.material3.Icon\n",
    "import androidx.compose.material3.FilterChip\n",
)

# 2) Genero escolhido, guardado na tela.
trocar(
    TEMPORADA,
    "    var erro by remember { mutableStateOf(false) }\n",
    "    var erro by remember { mutableStateOf(false) }\n"
    "    var generoSelecionado by remember {\n"
    "        mutableStateOf<String?>(null)\n"
    "    }\n",
    "var generoSelecionado by remember",
)

# 3) Generos da lista carregada e lista visivel.
# Genero que some numa atualizacao volta pra
# Todos sozinho; a posicao guardada e a do
# ranking original.
ANTIGO = """    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = if (
                        LocalAppLayout.current == AppLayout.INKVERSE
                    ) {
"""
NOVO = """    // INKVERSE pacote 292: filtro por genero na
    // fileira da temporada, ideia do Descobrir
    // do Kitsu X (Apache 2.0, codigo proprio).
    // Os generos ja vem na resposta do AniList;
    // filtrar e local, sem buscar de novo.
    val generosDisponiveis = remember(animes) {
        animes.flatMap { it.generos }
            .groupingBy { it }
            .eachCount()
            .entries
            .sortedWith(
                compareByDescending<Map.Entry<String, Int>> {
                    it.value
                }.thenBy { it.key },
            )
            .map { it.key }
    }
    val generoAtivo = generoSelecionado?.takeIf {
        it in generosDisponiveis
    }
    val animesVisiveis = animes.withIndex().filter { item ->
        generoAtivo == null || generoAtivo in item.value.generos
    }

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = if (
                        LocalAppLayout.current == AppLayout.INKVERSE
                    ) {
"""
trocar(TEMPORADA, ANTIGO, NOVO, "val generosDisponiveis = remember(animes)")

# 4) Chips acima da fileira e fileira filtrada,
# com a posicao original do ranking.
ANTIGO = """            else -> {
                LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    itemsIndexed(
                        animes,
                        key = { _, anime -> anime.tituloBusca },
                    ) { indice, anime ->
                        CartaoAnimeTemporada(
                            anime = anime,
                            posicao = indice + 1,
                            onClick = { onBuscar(anime.tituloBusca) },
                        )
                    }
                }
            }
"""
NOVO = """            else -> {
                if (generosDisponiveis.size > 1) {
                    LazyRow(
                        horizontalArrangement =
                        Arrangement.spacedBy(8.dp),
                    ) {
                        item {
                            FilterChip(
                                selected = generoAtivo == null,
                                onClick = {
                                    generoSelecionado = null
                                },
                                label = {
                                    Text(
                                        stringResource(
                                            MR.strings.ink_todos,
                                        ),
                                    )
                                },
                            )
                        }
                        items(
                            generosDisponiveis,
                            key = { genero -> genero },
                        ) { genero ->
                            FilterChip(
                                selected = generoAtivo == genero,
                                onClick = {
                                    generoSelecionado =
                                        if (generoAtivo == genero) {
                                            null
                                        } else {
                                            genero
                                        }
                                },
                                label = { Text(genero) },
                            )
                        }
                    }
                }
                LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    itemsIndexed(
                        animesVisiveis,
                        key = { _, item -> item.value.tituloBusca },
                    ) { _, item ->
                        CartaoAnimeTemporada(
                            anime = item.value,
                            posicao = item.index + 1,
                            onClick = {
                                onBuscar(item.value.tituloBusca)
                            },
                        )
                    }
                }
            }
"""
trocar(TEMPORADA, ANTIGO, NOVO, "generosDisponiveis.size > 1")

# 5) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-KITSUX-FILTRO-GENERO-292.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 292" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "filtrar os animes da temporada por genero" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra filtrar os animes da temporada por genero\n"
        "  no Inicio: toque num genero acima da fileira e so\n"
        "  ficam os daquele genero, sem esperar carregar de novo.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now filter this season's anime by genre on\n"
        "  Home: tap a genre above the row and only titles of\n"
        "  that genre stay, with no waiting for a reload.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 292 aplicado.")
