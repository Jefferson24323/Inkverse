# Pacote 341 - Atualizacao de animes achando
# os novos e barra de baixo cabendo.
#
# Print dele de 2027-01-02 01:01: aba
# Atualizacoes de animes atualizando a
# biblioteca, 12054 de 96618, 0 novo(s), e a
# barra de baixo apertada, com rotulo cortando
# e um por cima do outro. "Eu add muito anime
# e ainda nao achou nenhum e tbm os botoes em
# baixo ta empresados".
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la a fila
# da atualizacao e estavel (ordenada antes de
# comecar, agrupada por fonte, 5 fontes ao
# mesmo tempo) e a barra de baixo tem 5 abas
# com rotulo que cabe. Aqui sao 6 abas, entao
# a barra precisa encolher margem, icone e
# rotulo quando tem 6, sem tirar aba nenhuma
# (pacote 335 separou Historico e
# Atualizacoes de proposito).
#
# Por que nenhum novo aparecia: anime
# adicionado em lote entra na biblioteca sem
# episodio salvo. A fila antiga ordenava por
# data do episodio mais novo, entao quem nao
# tinha episodio nenhum (data zero) ia pro
# fim dos 96618 e nem era verificado nos
# primeiros 12054. E quando chegava nele, a
# primeira sincronizacao era tratada so como
# base e contava 0, mesmo achando episodio.
# A lista tambem so recarregava no fim da
# rodada, entao novo achado no meio nao
# aparecia na tela aberta.
#
# Entrou: fila fotografada no comeco da
# rodada (ids na ordem certa, estavel enquanto
# atualiza), quem nunca foi verificado
# primeiro, depois quem esta ha mais tempo sem
# verificar e os adicionados por ultimo entre
# os iguais; primeira sincronizacao conta o
# episodio mais novo como novidade (1 por
# anime, sem inundar a lista com o catalogo
# inteiro de uma serie longa); lista recarrega
# durante a rodada quando acha novo; titulo
# verificado sem mudanca marca a data pra nao
# ficar sempre na frente da fila. Barra de
# baixo com 6 abas: margem menor, icone
# menor, rotulo menor e curto (Novidades,
# Lista) so na barra apertada, texto
# centralizado sem sobrepor o vizinho.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 340" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 340 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeAtualizacoes.kt"
)
BANCO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBanco.kt"
)
HOME = "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt"
ANIME_SQ = "data/src/main/sqldelight/tachiyomi/data/anime.sq"

# 1) Consultas da fila fotografada: ids na
#    ordem certa e detalhes por ids. Sem
#    mudar esquema, sem migracao.
editar(
    ANIME_SQ,
    """-- INKVERSE pacote 207: o atualizador so precisa das
-- urls ja salvas pra saber o que e novo, e dos ids dos
""",
    """-- INKVERSE pacote 341: fila da atualizacao
-- fotografada no comeco da rodada. Quem nunca
-- foi verificado (sem episodio salvo, o caso
-- do anime adicionado em lote) vem primeiro,
-- depois quem esta ha mais tempo sem
-- verificar; adicionado por ultimo desempata.
-- Antes a ordem era a data do episodio mais
-- novo e quem nao tinha episodio ia pro fim
-- da biblioteca inteira. A foto dos ids nao
-- muda enquanto a rodada anda, entao pagina
-- nenhuma pula nem repete titulo.
getAnimeLibraryUpdateIds:
SELECT a.id
FROM anime a
LEFT JOIN anime_episode e ON e.anime_id = a.id
WHERE a.favorite = 1
GROUP BY a.id
HAVING :somenteAssistindo = 0
    OR coalesce(sum(
        CASE
            WHEN e.seen = 1 OR e.last_position_ms > 0 THEN 1
            ELSE 0
        END
    ), 0) > 0
ORDER BY
    CASE WHEN count(e.id) = 0 THEN 0 ELSE 1 END,
    a.last_update ASC,
    coalesce(a.favorite_at, 0) DESC,
    a.id DESC;

getAnimeLibraryUpdateByIds:
SELECT
    id, source_id, url, title,
    coalesce(custom_thumbnail_url, thumbnail_url) AS thumbnail_url
FROM anime
WHERE favorite = 1 AND id IN :ids;

-- INKVERSE pacote 207: o atualizador so precisa das
-- urls ja salvas pra saber o que e novo, e dos ids dos
""",
)

# 2) Banco: ids da fila, detalhes por ids na
#    mesma ordem e marca de verificado.
editar(
    BANCO,
    """    suspend fun bibliotecaAtualizacaoTotal(
        context: Context,
        somenteAssistindo: Boolean,
    ): Long {
        return banco(context).animeQueries
            .getAnimeLibraryUpdateCount(
                somenteAssistindo = if (somenteAssistindo) 1L else 0L,
            )
            .awaitAsOne()
    }
""",
    """    suspend fun bibliotecaAtualizacaoTotal(
        context: Context,
        somenteAssistindo: Boolean,
    ): Long {
        return banco(context).animeQueries
            .getAnimeLibraryUpdateCount(
                somenteAssistindo = if (somenteAssistindo) 1L else 0L,
            )
            .awaitAsOne()
    }

    // INKVERSE pacote 341: ids da fila da
    // atualizacao fotografados no comeco da
    // rodada, quem nunca foi verificado
    // primeiro. So ids: 96618 numeros nao pesam
    // e a ordem nao muda enquanto atualiza.
    suspend fun bibliotecaAtualizacaoIds(
        context: Context,
        somenteAssistindo: Boolean,
    ): List<Long> {
        return banco(context).animeQueries
            .getAnimeLibraryUpdateIds(
                somenteAssistindo = if (somenteAssistindo) 1L else 0L,
            )
            .awaitAsList()
    }

    // INKVERSE pacote 341: detalhes leves dos
    // ids da fila, devolvidos na ordem da foto.
    suspend fun bibliotecaAtualizacaoPorIds(
        context: Context,
        ids: List<Long>,
    ): List<AnimeSalvo> {
        if (ids.isEmpty()) return emptyList()
        val porId = banco(context).animeQueries
            .getAnimeLibraryUpdateByIds(ids) {
                    id, fonteId, url, titulo, capa,
                ->
                AnimeSalvo(
                    id = id,
                    fonteId = fonteId,
                    url = url,
                    titulo = titulo,
                    capa = capa,
                    totalEpisodios = 0,
                    naoAssistidos = 0,
                )
            }
            .awaitAsList()
            .associateBy { it.id }
        return ids.mapNotNull { porId[it] }
    }

    // INKVERSE pacote 341: titulo verificado
    // sem episodio novo marca a data, pra fila
    // da proxima rodada comecar por quem esta
    // ha mais tempo sem verificar.
    suspend fun marcarVerificado(
        context: Context,
        animeId: Long,
    ) {
        if (animeId < 0) return
        banco(context).animeQueries.updateAnimeLastUpdate(
            lastUpdate = System.currentTimeMillis(),
            id = animeId,
        )
    }
""",
)

# 3) Rodada usa a foto da fila, sem pagina por
#    deslocamento sobre ordem que muda.
editar(
    ATUALIZACOES,
    """            val limiteEfetivo = limite?.coerceIn(1, 5000)
            total = AnimeBanco.bibliotecaAtualizacaoTotal(
                context,
                somenteAssistindo,
            ).let { totalBanco ->
                if (limiteEfetivo == null) {
                    totalBanco
                } else {
                    minOf(totalBanco, limiteEfetivo.toLong())
                }
            }.toInt()
""",
    """            val limiteEfetivo = limite?.coerceIn(1, 5000)
            // INKVERSE pacote 341: fila fotografada
            // no comeco, quem nunca foi verificado
            // primeiro. Antes a ordem era a data do
            // episodio mais novo e o anime
            // adicionado em lote, sem episodio
            // salvo, ficava no fim dos 96618: nos
            // primeiros 12054 nenhum dos novos era
            // nem verificado.
            val idsFila = AnimeBanco.bibliotecaAtualizacaoIds(
                context,
                somenteAssistindo,
            )
            total = if (limiteEfetivo == null) {
                idsFila.size
            } else {
                minOf(idsFila.size, limiteEfetivo)
            }
""",
)
editar(
    ATUALIZACOES,
    """            var deslocamento = 0L
            var selecionadosTotal = 0
            coroutineScope {
                while (
                    limiteEfetivo == null ||
                    selecionadosTotal < limiteEfetivo
                ) {
                    currentCoroutineContext().ensureActive()
                    val pagina = AnimeBanco
                        .bibliotecaAtualizacaoPagina(
                            context = context,
                            somenteAssistindo = somenteAssistindo,
                            tamanhoPagina = 500L,
                            deslocamento = deslocamento,
                        )
                    if (pagina.isEmpty()) break
                    deslocamento += pagina.size
""",
    """            var selecionadosTotal = 0
            coroutineScope {
                for (loteIds in idsFila.chunked(500)) {
                    if (limiteEfetivo != null &&
                        selecionadosTotal >= limiteEfetivo
                    ) {
                        break
                    }
                    currentCoroutineContext().ensureActive()
                    val pagina = AnimeBanco
                        .bibliotecaAtualizacaoPorIds(
                            context,
                            loteIds,
                        )
                    if (pagina.isEmpty()) continue
""",
)

# 4) Lista igual a salva marca verificado e
#    primeira sincronizacao conta o episodio
#    mais novo como novidade.
editar(
    ATUALIZACOES,
    """        if (existentes.isNotEmpty() &&
            episódios.map { it.url }.toSet() == existentes
        ) {
            return emptyList()
        }
""",
    """        if (existentes.isNotEmpty() &&
            episódios.map { it.url }.toSet() == existentes
        ) {
            // INKVERSE pacote 341: verificado sem
            // mudanca marca a data, pra nao ficar
            // sempre na frente da fila.
            runCatching {
                AnimeBanco.marcarVerificado(context, anime.id)
            }
            return emptyList()
        }
""",
)
editar(
    ATUALIZACOES,
    """        AnimeBanco.sincronizarEpisodios(context, anime.id, episódios)
        // Primeira vez que este anime tem episódios salvos: so
        // cria a base. Sem isso, a primeira atualizacao marcaria
        // a biblioteca restaurada inteira como novidade.
        if (existentes.isEmpty()) return emptyList()
        val novosEpisodios = episódios.filter { it.url !in existentes }
""",
    """        AnimeBanco.sincronizarEpisodios(context, anime.id, episódios)
        // INKVERSE pacote 341: primeira vez que
        // este anime tem episodios salvos, o
        // episodio mais novo conta como
        // novidade. Antes a primeira
        // sincronizacao era so base e contava 0:
        // ele adicionava muito anime, a
        // atualizacao achava os episodios e o
        // contador continuava em 0. So o mais
        // novo entra, pra serie longa recem
        // adicionada nao inundar a lista com o
        // catalogo inteiro.
        val novosEpisodios = if (existentes.isEmpty()) {
            listOfNotNull(
                episódios.maxWithOrNull(
                    compareBy<SEpisode> { it.episode_number }
                        .thenBy { it.date_upload },
                ),
            )
        } else {
            episódios.filter { it.url !in existentes }
        }
""",
)

# 5) Lista recarrega durante a rodada quando
#    acha novo, sem martelar o banco.
editar(
    ATUALIZACOES,
    "import kotlinx.coroutines.currentCoroutineContext\n"
    "import kotlinx.coroutines.ensureActive\n",
    "import kotlinx.coroutines.currentCoroutineContext\n"
    "import kotlinx.coroutines.delay\n"
    "import kotlinx.coroutines.ensureActive\n",
)
editar(
    ATUALIZACOES,
    "    LaunchedEffect(recarregar, estado.rodando) {\n",
    """    // INKVERSE pacote 341: achou novo no meio
    // da rodada, a lista aberta mostra sem
    // esperar o fim. O respiro junta achados
    // seguidos numa recarga so.
    LaunchedEffect(estado.novos) {
        if (estado.rodando && estado.novos > 0) {
            delay(1500)
            recarregar++
        }
    }
    LaunchedEffect(recarregar, estado.rodando) {
""",
)

# 6) Barra de baixo cabendo com 6 abas:
#    margem, icone e rotulo menores e rotulo
#    curto so na barra apertada.
editar(
    HOME,
    "import androidx.compose.foundation.layout.padding\n"
    "import androidx.compose.foundation.layout.width\n",
    "import androidx.compose.foundation.layout.padding\n"
    "import androidx.compose.foundation.layout.size\n"
    "import androidx.compose.foundation.layout.width\n",
)
editar(
    HOME,
    "import androidx.compose.ui.text.style.TextOverflow\n"
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.text.style.TextAlign\n"
    "import androidx.compose.ui.text.style.TextOverflow\n"
    "import androidx.compose.ui.unit.dp\n"
    "import androidx.compose.ui.unit.sp\n",
)
editar(
    HOME,
    """@Composable
private fun rotuloAba(layout: AppLayout, tab: TopLevelRoute): String {
    if (layout == AppLayout.INKVERSE) {
        return tab.options(false).title
    }
""",
    """@Composable
private fun rotuloAba(
    layout: AppLayout,
    tab: TopLevelRoute,
    apertado: Boolean = false,
): String {
    // INKVERSE pacote 341: com 6 abas o rotulo
    // longo corta e sobrepoe o vizinho; na
    // barra apertada ele encurta, sem tirar
    // aba nenhuma.
    if (apertado && tab == TopLevelRoute.Updates) {
        return stringResource(MR.strings.ink_atualizacoes_curto)
    }
    if (apertado &&
        tab == TopLevelRoute.Library &&
        layout != AppLayout.INKVERSE
    ) {
        return stringResource(MR.strings.ink_lista_curto)
    }
    if (layout == AppLayout.INKVERSE) {
        return tab.options(false).title
    }
""",
)
editar(
    HOME,
    "    val flutuante = layout.barraFlutuante\n",
    "    val flutuante = layout.barraFlutuante\n"
    "    // INKVERSE pacote 341: 6 abas na barra\n"
    "    // apertam; margem, icone e rotulo\n"
    "    // encolhem pra caber sem cortar nem\n"
    "    // sobrepor, em todos os layouts.\n"
    "    val apertado = abas.size >= 6\n",
)
editar(
    HOME,
    """            .padding(
                horizontal = if (flutuante) 16.dp else 0.dp,
                vertical = if (flutuante) 12.dp else 0.dp,
            )
""",
    """            .padding(
                horizontal = when {
                    !flutuante -> 0.dp
                    apertado -> 8.dp
                    else -> 16.dp
                },
                vertical = if (flutuante) 12.dp else 0.dp,
            )
""",
)
editar(
    HOME,
    """            modifier = Modifier.padding(
                horizontal = 8.dp,
                vertical = if (flutuante) 8.dp else 6.dp,
            ),
""",
    """            modifier = Modifier.padding(
                horizontal = if (apertado) 2.dp else 8.dp,
                vertical = if (flutuante) 8.dp else 6.dp,
            ),
""",
)
editar(
    HOME,
    """                        .padding(vertical = 6.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
""",
    """                        .padding(
                            horizontal = if (apertado) 1.dp else 0.dp,
                            vertical = 6.dp,
                        ),
                    horizontalAlignment = Alignment.CenterHorizontally,
""",
)
editar(
    HOME,
    """                        if (vetor != null) {
                            Icon(
                                imageVector = vetor,
                                contentDescription = options.title,
""",
    """                        if (vetor != null) {
                            Icon(
                                imageVector = vetor,
                                contentDescription = options.title,
                                modifier = Modifier.size(
                                    if (apertado) 22.dp else 24.dp,
                                ),
""",
)
editar(
    HOME,
    """                        } else {
                            Icon(
                                painter = options.icon,
                                contentDescription = options.title,
""",
    """                        } else {
                            Icon(
                                painter = options.icon,
                                contentDescription = options.title,
                                modifier = Modifier.size(
                                    if (apertado) 22.dp else 24.dp,
                                ),
""",
)
editar(
    HOME,
    """                    Text(
                        text = rotuloAba(layout, tab),
                        style = MaterialTheme.typography.labelSmall,
                        color = if (selected) corEscolhida else corNormal,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
""",
    """                    Text(
                        text = rotuloAba(layout, tab, apertado),
                        style = if (apertado) {
                            MaterialTheme.typography.labelSmall.copy(
                                fontSize = 10.sp,
                                lineHeight = 12.sp,
                                letterSpacing = 0.sp,
                            )
                        } else {
                            MaterialTheme.typography.labelSmall
                        },
                        color = if (selected) corEscolhida else corNormal,
                        maxLines = 1,
                        softWrap = false,
                        textAlign = TextAlign.Center,
                        overflow = TextOverflow.Ellipsis,
                    )
""",
)

# 7) Textos novos nos tres idiomas.
for caminho, atualizacoes_curto, lista_curto in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "News",
        "List",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Novidades",
        "Lista",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "Novidades",
        "Lista",
    ),
]:
    editar(
        caminho,
        "</resources>\n",
        '    <string name="ink_atualizacoes_curto">'
        + atualizacoes_curto
        + "</string>\n"
        + '    <string name="ink_lista_curto">'
        + lista_curto
        + "</string>\n"
        + "</resources>\n",
    )

# 8) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-ATUALIZACAO-ACHANDO-NOVOS-341.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Atualizacao achando os novos e barra cabendo (341)\n"
        "\n"
        "Print dele de 2027-01-02: Atualizacoes de\n"
        "animes atualizando, 12054 de 96618, 0\n"
        "novo(s), barra de baixo apertada. AniZen\n"
        "conferido no repositorio (Apache 2.0,\n"
        "adaptar com credito): fila estavel\n"
        "ordenada antes de comecar e barra com 5\n"
        "abas; aqui sao 6 desde o pacote 335.\n"
        "\n"
        "Por que nenhum novo: anime adicionado em\n"
        "lote entra sem episodio salvo; a fila\n"
        "ordenava pela data do episodio mais novo\n"
        "e quem nao tinha episodio ia pro fim da\n"
        "biblioteca, fora dos primeiros 12054.\n"
        "Quando chegava, a primeira sincronizacao\n"
        "era so base e contava 0. A lista aberta\n"
        "tambem so recarregava no fim da rodada.\n"
        "\n"
        "Entrou: fila fotografada em ids no comeco\n"
        "da rodada, quem nunca foi verificado\n"
        "primeiro, depois quem esta ha mais tempo\n"
        "sem verificar; primeira sincronizacao\n"
        "conta o episodio mais novo como novidade,\n"
        "1 por anime; lista recarrega durante a\n"
        "rodada; verificado sem mudanca marca a\n"
        "data. Barra com 6 abas: margem, icone e\n"
        "rotulo menores e rotulo curto (Novidades,\n"
        "Lista) so na barra apertada, sem tirar\n"
        "aba e sem sobrepor vizinho.\n"
        "\n"
        "Limite honesto: titulo antigo de fonte\n"
        "que nao posta episodio novo continua sem\n"
        "novidade, porque nao ha episodio novo\n"
        "pra achar; a rodada inteira de 96618\n"
        "continua longa, mas os adicionados por\n"
        "ultimo agora sao verificados primeiro.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 341" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 341\n"
        "- Atualizacao de animes achando os novos\n"
        "  e barra de baixo cabendo, print dele\n"
        "  de 2027-01-02 com 12054 de 96618 e 0\n"
        "  novo(s). Causa: anime adicionado em\n"
        "  lote entra sem episodio salvo e a fila\n"
        "  ordenava pela data do episodio mais\n"
        "  novo, jogando quem nao tinha episodio\n"
        "  pro fim da biblioteca; quando chegava,\n"
        "  a primeira sincronizacao era so base e\n"
        "  contava 0. Fila fotografada em ids no\n"
        "  comeco, quem nunca foi verificado\n"
        "  primeiro; primeira sincronizacao conta\n"
        "  o episodio mais novo, 1 por anime;\n"
        "  lista recarrega durante a rodada;\n"
        "  verificado sem mudanca marca a data.\n"
        "  Barra com 6 abas encolhe margem, icone\n"
        "  e rotulo e usa rotulo curto, sem tirar\n"
        "  aba nem sobrepor vizinho. AniZen\n"
        "  conferido, Apache 2.0 com credito.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A atualização da biblioteca de animes agora acha os novos"
if guarda not in texto:
    item = (
        "- " + guarda + ": anime que você acabou de adicionar "
        "é verificado primeiro e o episódio mais novo dele "
        "aparece em Atualizações, sem esperar a biblioteca "
        "inteira. A barra de baixo também cabe sem apertar, "
        "com os nomes sem cortar um por cima do outro.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The anime library update now finds the new episodes" not in texto:
    item = (
        "- The anime library update now finds the new "
        "episodes: anime you just added is checked first "
        "and its newest episode shows up in Updates, "
        "without waiting for the whole library. The "
        "bottom bar also fits without squeezing, with "
        "labels no longer cut off over each other.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 341 aplicado.")
