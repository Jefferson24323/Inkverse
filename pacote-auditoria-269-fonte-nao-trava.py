#!/usr/bin/env python3
# INKVERSE pacote 269: fonte nao fica carregando
# infinitamente. Relato dele de 2027-01-01: "Tem
# algumas fontes que fica carregando infinitamente".
# Causa conferida: o lado anime ja tinha prazo de
# 90s por chamada (chamarFonte), mas o lado manga
# nao tinha prazo nenhum fora da rede (fonte aberta
# pelo Paging, busca global, detalhes/capitulos e
# descoberta do Inicio): extensao travada fora da
# rede (cliente proprio sem prazo, leitura sem fim,
# espera de WebView em cadeia) deixava a tela
# girando pra sempre. E fonte que repete a mesma
# pagina com hasNextPage verdadeiro fazia a
# paginacao pedir pagina vazia sem fim nos dois
# lados, inclusive no laco do pacote 265 (teto de
# 10 paginas conferido, mas repetida nao parava).
# Correcao: prazo de 90s igual ao anime em todo
# carregamento de fonte do manga, virando erro com
# tentar de novo; paginacao para quando a pagina
# nao traz titulo novo. Sobre o 268, sem desfazer
# pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — fonte nao trava carregando (pacote 269)

Relato do Jefferson em 2027-01-01: "Tem algumas
fontes que fica carregando infinitamente". Ele nao
disse quais nem em qual tela, entao o caminho
inteiro foi conferido nos dois lados.

## O que ja tinha prazo

- Anime: toda chamada de fonte da tela da fonte
  (Popular/Recentes/busca/filtros), detalhes,
  busca global, Feed, busca unica e migracao ja
  passava por `chamarFonte`, prazo de 90s virando
  "A fonte demorou demais pra responder. Tente de
  novo." com tentar de novo na tela.
- Rede do app: connect/read de 30s e callTimeout
  de 2 minutos no cliente compartilhado; espera do
  Cloudflare/WebView com prazo de 30s.
- Laco do pacote 265 (pagina toda oculta carrega
  a proxima): teto de 10 paginas seguidas
  conferido nos dois lados.

## Onde girava pra sempre

- Manga sem prazo fora da rede: fonte aberta
  (Paging), busca global, detalhes/capitulos
  (`UpdateMangaFromRemote`) e descoberta do
  Inicio nao tinham prazo nenhum. Extensao com
  cliente proprio sem prazo, leitura/parse sem
  fim ou espera de WebView em cadeia nunca
  devolvia, e a tela ficava carregando sem erro
  nem tentar de novo. O anime ja tinha os 90s; o
  manga nao — paridade quebrada.
- Fonte que repete a mesma pagina com
  `hasNextPage` verdadeiro: no manga, a pagina
  repetida vinha vazia depois da deduplicacao e
  o Paging pedia outra, e outra, sem fim; no
  anime, `temProxima` so olhava a pagina nao ser
  vazia, sem conferir se trouxe titulo novo; nos
  lacos de ocultos dos dois lados e na busca
  unica de manga, pagina repetida so parava no
  teto de 10, cada uma podendo levar o prazo
  inteiro.

## Correcao

- Prazo de 90s, igual ao anime, em todo
  carregamento de fonte do manga: fonte aberta
  (Paging), busca global, detalhes/capitulos e
  descoberta do Inicio (60s, devolvendo vazio pra
  nao travar o Inicio). Estourar o prazo vira
  erro "A fonte demorou demais pra responder.
  Tente de novo." na tela que ja mostra erro com
  tentar de novo; nunca mais gira pra sempre.
- Paginacao para quando a pagina nao traz titulo
  novo: fonte aberta de manga e de anime, lacos
  de ocultos (busca global/Feed/busca unica de
  anime e busca unica de manga). Pagina vazia com
  `hasNextPage` verdadeiro tambem para, porque
  nao traz titulo novo.
- Nada muda pra fonte que responde: mesmo prazo
  generoso do anime, mesma lista, mesmo aviso de
  ocultos do pacote 265.

Sem migracao, nada apagado, nenhuma protecao
afrouxada. O que ele vai ver agora quando uma
fonte nao responder: no maximo o prazo, e depois
a mensagem de que a fonte demorou demais, com
tentar de novo — em vez de carregando sem parar.
"""

CHANGELOG = """
## INKVERSE pacote 269
- Fonte nao fica carregando infinitamente: prazo
  de 90s em todo carregamento de fonte do manga
  (fonte aberta, busca global, detalhes/capitulos,
  descoberta do Inicio), igual ao anime, virando
  erro com tentar de novo; paginacao dos dois
  lados para quando a fonte repete a pagina ou
  devolve vazia com proxima pagina.
"""

NOV_PT = "- Algumas fontes ficavam carregando\n  infinitamente. Agora todo carregamento de\n  fonte tem prazo: se a fonte nao responder,\n  aparece o aviso de que demorou demais, com\n  tentar de novo, em vez de girar sem parar.\n"
NOV_EN = "- Some sources kept loading forever. Now\n  every source load has a deadline: if the\n  source does not answer, you get the took-too-\n  long message with try again, instead of\n  spinning forever.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-CHAVE-PUBLISHABLE-268.md"
if not GATE.exists():
    print("Pacote 268 ainda nao aplicado; abortando sem escrever.")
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


PAGING = "data/src/main/java/tachiyomi/data/source/SourcePagingSource.kt"
BUSCA_GLOBAL = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "source/globalsearch/SearchViewModel.kt"
)
DETALHES = (
    "app/src/main/java/mihon/domain/source/interactor/"
    "UpdateMangaFromRemote.kt"
)
DESCOBERTA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/"
    "discovery/InstalledSourceHomeSearchProvider.kt"
)
FONTE_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)
SELO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSeloBiblioteca.kt"
)
UNIFICADA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt"

# 1. Fonte aberta de manga (Paging): prazo de 90s
# por pagina, igual ao chamarFonte do anime, e
# paginacao para quando a pagina nao traz titulo
# novo (fonte repetindo a mesma pagina).
trocar(
    PAGING,
    """import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
""",
    """import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
""",
    "import kotlinx.coroutines.withTimeout",
)
trocar(
    PAGING,
    """                val mangasPage = withContext(Dispatchers.IO) {
                    requestNextPage(source, paginaAtual.toInt())
                }
""",
    """                // INKVERSE pacote 269: prazo por pagina,
                // igual ao chamarFonte do anime. Fonte
                // travada fora da rede vira erro com
                // tentar de novo, nao carregando eterno.
                val mangasPage = try {
                    withTimeout(TIMEOUT_FONTE_MS) {
                        withContext(Dispatchers.IO) {
                            requestNextPage(source, paginaAtual.toInt())
                        }
                    }
                } catch (e: TimeoutCancellationException) {
                    throw java.util.concurrent.TimeoutException(
                        "A fonte demorou demais pra responder. " +
                            "Tente de novo.",
                    )
                }
""",
    "TIMEOUT_FONTE_MS) {",
)
trocar(
    PAGING,
    """                primeira = false
                val manga = mangasPage.mangas
                    .map { it.toDomainManga(source.id) }
                    .filter { seenManga.add(it.url) }
                    .let { networkToLocalManga(it) }
""",
    """                primeira = false
                val manga = mangasPage.mangas
                    .map { it.toDomainManga(source.id) }
                    .filter { seenManga.add(it.url) }
                    .let { networkToLocalManga(it) }
                // INKVERSE pacote 269: pagina sem titulo
                // novo e fonte repetindo a mesma pagina
                // com hasNextPage verdadeiro; sem parar
                // aqui, o Paging pede pagina vazia sem
                // fim e a tela fica carregando.
                if (manga.isEmpty()) {
                    temProxima = false
                    break
                }
""",
    "fonte repetindo a mesma pagina",
)
trocar(
    PAGING,
    """// INKVERSE pacote 265: teto de paginas seguidas
// atras de titulo fora da biblioteca por
// carregamento, igual ao lado anime.
private const val MAX_PAGINAS_OCULTAS = 10L
""",
    """// INKVERSE pacote 265: teto de paginas seguidas
// atras de titulo fora da biblioteca por
// carregamento, igual ao lado anime.
private const val MAX_PAGINAS_OCULTAS = 10L

// INKVERSE pacote 269: prazo de uma pagina da
// fonte, igual aos 90s do chamarFonte do anime.
private const val TIMEOUT_FONTE_MS = 90_000L
""",
    "private const val TIMEOUT_FONTE_MS",
)

# 2. Busca global de manga: prazo por fonte, pra
# fileira nao ficar em carregando pra sempre.
trocar(
    BUSCA_GLOBAL,
    """import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
""",
    """import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
""",
    "import kotlinx.coroutines.withTimeout",
)
trocar(
    BUSCA_GLOBAL,
    """                    try {
                        val page = withContext(coroutineDispatcher) {
                            source.getSearchManga(1, query, source.getFilterList())
                        }
""",
    """                    try {
                        // INKVERSE pacote 269: prazo por fonte,
                        // igual ao anime; fonte travada vira
                        // erro na fileira, nao carregando eterno.
                        val page = try {
                            withTimeout(90_000) {
                                withContext(coroutineDispatcher) {
                                    source.getSearchManga(
                                        1,
                                        query,
                                        source.getFilterList(),
                                    )
                                }
                            }
                        } catch (e: TimeoutCancellationException) {
                            throw java.util.concurrent.TimeoutException(
                                "A fonte demorou demais pra responder. " +
                                    "Tente de novo.",
                            )
                        }
""",
    "prazo por fonte,",
)

# 3. Detalhes/capitulos de manga: prazo na chamada
# da fonte, virando falha com mensagem em vez de
# tela carregando pra sempre.
trocar(
    DETALHES,
    """import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext
""",
    """import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
""",
    "import kotlinx.coroutines.withTimeout",
)
trocar(
    DETALHES,
    """            val update = source.getMangaUpdate(
                manga = manga.toSManga(),
                chapters = chapters.map(Chapter::toSChapter),
                fetchDetails = true,
                fetchChapters = updateChapters,
            )
            val newChapters = coroutineScope {
""",
    """            // INKVERSE pacote 269: prazo na chamada da
            // fonte, igual ao anime; fonte travada vira
            // falha com mensagem, nao carregando eterno
            // nos detalhes.
            val update = withTimeout(90_000) {
                source.getMangaUpdate(
                    manga = manga.toSManga(),
                    chapters = chapters.map(Chapter::toSChapter),
                    fetchDetails = true,
                    fetchChapters = updateChapters,
                )
            }
            val newChapters = coroutineScope {
""",
    "prazo na chamada da",
)
trocar(
    DETALHES,
    """            Result.success(RemoteMangaUpdate(manga = updatedManga, newChapters = newChapters))
        } catch (e: Exception) {
""",
    """            Result.success(RemoteMangaUpdate(manga = updatedManga, newChapters = newChapters))
        } catch (e: TimeoutCancellationException) {
            val erro = java.util.concurrent.TimeoutException(
                "A fonte demorou demais pra responder. Tente de novo.",
            )
            logcat(LogPriority.ERROR, erro)
            Result.failure(erro)
        } catch (e: Exception) {
""",
    "catch (e: TimeoutCancellationException)",
)

# 4. Descoberta do Inicio (manga): prazo menor e
# vazio no estouro, pra fonte travada nao segurar
# a secao do Inicio.
trocar(
    DESCOBERTA,
    """import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
""",
    """import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
""",
    "import kotlinx.coroutines.withTimeoutOrNull",
)
trocar(
    DESCOBERTA,
    """        source.getSearchManga(1, query, source.getFilterList()).mangas.mapNotNull { manga ->
""",
    """        // INKVERSE pacote 269: prazo na fonte da
        // descoberta; estourou, a secao segue sem
        // esta fonte em vez de ficar carregando.
        val pagina = withTimeoutOrNull(60_000) {
            source.getSearchManga(1, query, source.getFilterList())
        } ?: return@withContext emptyList()
        pagina.mangas.mapNotNull { manga ->
""",
    "prazo na fonte da",
)

# 5. Fonte de anime: proxima pagina so se a pagina
# trouxe titulo que ainda nao estava na lista.
trocar(
    FONTE_ANIME,
    """                val novos = sanitizarAnimes(resultado.animes)
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos
                }
                pagina = paginaAlvo
                temProxima = resultado.hasNextPage && novos.isNotEmpty()
""",
    """                val novos = sanitizarAnimes(resultado.animes)
                val urlsAntes = animes.map { it.url }.toSet()
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos
                }
                pagina = paginaAlvo
                // INKVERSE pacote 269: fonte repetindo a
                // mesma pagina com hasNextPage verdadeiro
                // nao tem proxima de verdade; sem isto a
                // paginacao pede pagina igual sem fim.
                temProxima = resultado.hasNextPage &&
                    if (proxima) {
                        novos.any { it.url !in urlsAntes }
                    } else {
                        novos.isNotEmpty()
                    }
""",
    "fonte repetindo a",
)

# 6. Laco de ocultos do anime (busca global, Feed
# e busca unica): para na pagina repetida/vazia,
# sem esperar o teto de 10.
trocar(
    SELO,
    """    val ocultar = ocultarNaBibliotecaAnimeAgora(context)
    val acumulados = mutableListOf<SAnime>()
    var pagina = 1
    while (true) {
""",
    """    val ocultar = ocultarNaBibliotecaAnimeAgora(context)
    val acumulados = mutableListOf<SAnime>()
    var pagina = 1
    var unicosAntes = 0
    while (true) {
""",
    "var unicosAntes = 0",
)
trocar(
    SELO,
    """        val visiveis = unicos.filter { it.url !in naBiblioteca }
        if (visiveis.isNotEmpty() || !resultado.hasNextPage ||
            pagina >= MAX_PAGINAS_OCULTAS_AUTOMATICAS
        ) {
            val ocultos = unicos.filter { it.url in naBiblioteca }
            return (visiveis + ocultos).take(limite)
        }
        pagina++
""",
    """        val visiveis = unicos.filter { it.url !in naBiblioteca }
        // INKVERSE pacote 269: pagina repetida ou
        // vazia com hasNextPage verdadeiro para aqui,
        // sem gastar o teto de paginas no prazo de
        // cada uma.
        if (visiveis.isNotEmpty() || !resultado.hasNextPage ||
            pagina >= MAX_PAGINAS_OCULTAS_AUTOMATICAS ||
            unicos.size == unicosAntes
        ) {
            val ocultos = unicos.filter { it.url in naBiblioteca }
            return (visiveis + ocultos).take(limite)
        }
        unicosAntes = unicos.size
        pagina++
""",
    "pagina repetida ou",
)

# 7. Busca unica de manga: mesmo freio na pagina
# repetida/vazia dentro do laco de ocultos.
trocar(
    UNIFICADA,
    """            val urlsVistas = acumuladas.map { it.url }.toSet()
            acumuladas += locais.filter { it.url !in urlsVistas }
            temProxima = pagina.hasNextPage && obras.isNotEmpty()
""",
    """            val urlsVistas = acumuladas.map { it.url }.toSet()
            val novosLocais = locais.filter { it.url !in urlsVistas }
            acumuladas += novosLocais
            // INKVERSE pacote 269: pagina repetida ou
            // vazia com hasNextPage verdadeiro para o
            // laco, igual ao lado anime.
            temProxima = pagina.hasNextPage && novosLocais.isNotEmpty()
""",
    "val novosLocais = locais.filter",
)

# 8. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-FONTE-NAO-TRAVA-269.md",
    DOC,
)
if "## INKVERSE pacote 269" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "carregando\n  infinitamente" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "loading forever" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 269 aplicado.")
