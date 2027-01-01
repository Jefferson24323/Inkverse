#!/usr/bin/env python3
# INKVERSE pacote 271: velocidade, primeira fatia.
# Pedido dele de 2027-01-01: "Pode melhorar a
# velocidade de tudo relacionado ao aplicativo".
# Passada medida nos caminhos quentes, calibrada
# pelo volume real dele (~94 mil animes, 11 mil
# obras). O que ja estava rapido nao se refaz
# (207, 251, 259, 263-270). Esta fatia ataca os
# tres desperdicios medidos: biblioteca de anime
# relendo ~94 mil linhas a cada volta pra tela,
# catalogo de extensoes lendo as lojas em serie
# (e o PackageManager duas vezes) e o Inicio
# decodificando o avatar em tamanho cheio na
# thread da tela. Sobre o 270, sem desfazer
# pacote anterior, nenhuma funcao sai.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — velocidade, primeira fatia (pacote 271)

Pedido do Jefferson em 2027-01-01: "Pode melhorar
a velocidade de tudo relacionado ao aplicativo".
Item da fila do plano 2027 (medicoes antes/depois
antes de otimizar), calibrado pelo volume real
dele: ~94 mil animes na biblioteca, 11.041 obras
de manga, 12.707 capitulos lidos.

## O que foi medido/conferido antes

Caminhos quentes conferidos no codigo atual:
abertura/Início (banner, Para voce, Descobrir,
Continuar), Biblioteca manga e anime, Historico,
Navegar/Extensoes, fonte aberta, detalhes, busca
global/unica, player, downloads e atualizacao.

Ja estava rapido e nao se refaz:

- Biblioteca de anime: consulta agregada, indices
  e filtro/busca/ordenacao fora da thread da tela
  (pacotes 202 e 207); grades com chave por item.
- Anime inteiro com prazo de fonte (269), manga
  idem; pulo do player fora da thread da tela
  (270); play direto na maior qualidade (259);
  torrent ajustado (251).
- Abertura: grafo preguiçoso, preferencias e
  Dispatchers.Main pre-carregados em thread,
  Coil com cache de memoria e paralelismo
  limitado; Historico/Atualizacoes do manga com
  fluxo assinado e porteiro de assinante.
- Capas via Coil com tamanho do recipiente;
  busca de extensoes atravessando filtros (263).

Desperdicios medidos (contagem estatica no
codigo, volume dele):

1. Biblioteca de Animes: toda volta pra tela
   (ON_RESUME) relia a biblioteca inteira —
   consulta com JOIN/GROUP BY sobre ~94 mil
   favoritos, montagem de ~94 mil objetos,
   categorias, atribuicoes, pastas — e depois
   remontava o indice de busca normalizando
   ~94 mil titulos e refiltrava/reordenava a
   lista, mesmo sem nada ter mudado.
2. Catalogo de extensoes de anime: as lojas
   cadastradas eram lidas em serie, uma
   esperando a outra (nos indices reais dele,
   267 + 103 + 299 extensoes), e o
   PackageManager era varrido duas vezes por
   atualizacao (instaladas e assinaturas, cada
   uma com getInstalledPackages de todos os
   apps do aparelho), com a deduplicacao do
   catalogo rodando na thread da tela.
3. Inicio: o avatar do cabecalho era
   decodificado do arquivo em tamanho cheio,
   na thread da tela, pra mostrar em 34dp; e
   as derivacoes de novidades/recentes (filtro,
   distinct, take) rodavam a cada recomposicao,
   gerando listas novas que redisparavam o
   efeito das recomendacoes.

## O que a fatia acelera

- Biblioteca de Animes com carimbo: antes de
  reler, uma consulta agregada barata
  (getAnimeLibraryStamp) resume o que a tela
  mostra — total de favoritos, tamanhos de
  titulo/capa/autor/artista/generos, estados,
  ultimo favorito, episodios, vistos, em
  progresso, ultimo visto, ultimo episodio e
  categorias/pastas com ligacoes. Carimbo igual
  ao da ultima leitura boa: nao rele nada, a
  lista e o indice de busca ficam. Mudou
  qualquer coisa visivel, rele igual a antes.
  Erro de leitura nao usa carimbo: tentar de
  novo continua forcando. O carimbo nao inclui
  last_update de proposito: sincronizar os
  detalhes carimba a hora mesmo sem mudar nada
  visivel, e incluir isso anularia o ganho na
  volta dos detalhes; episodio novo, visto,
  favorito e texto continuam mudando o carimbo.
- Catalogo de extensoes: lojas lidas em
  paralelo (async/awaitAll), instaladas e
  assinaturas numa passada so do PackageManager
  (instaladasEAssinaturasAnime). Resultado
  identico: mesma
  escolha de versao, mesmo selo, mesma ordem.
- Inicio: avatar decodificado ja reduzido pro
  tamanho de exibicao (amostragem por potencia
  de dois, alvo 128px) e derivacoes de
  novidades/recentes/ids memorizadas por lista
  de origem, sem lista nova a cada recomposicao.

Nada automatico nasce ligado e nenhuma funcao
sai pra ganhar velocidade.

## Fila das proximas fatias de velocidade

1. Busca global de anime e busca unica mantendo
   estado ao voltar dos detalhes (classe do
   266; item 3 da fila do plano 2027).
2. Historico de anime e Continuar assistindo
   com o mesmo carimbo da biblioteca, se a
   medicao no aparelho mostrar peso.
3. Abertura do episodio: medir o caminho
   toque -> primeiro quadro por tipo de fonte
   (stream, HLS, servidor local, torrent) antes
   de mexer; play direto ja e o 259.
4. Downloads e atualizacao de biblioteca:
   medir espera em serie entre fontes antes de
   paralelizar mais (hoje 3 fontes ao mesmo
   tempo na atualizacao manual).
5. Medicao no aparelho (antes/depois) dos
   tempos de abrir Inicio, Biblioteca de
   Animes, Navegar e voltar dos detalhes, pra
   decidir a fatia seguinte com numero real.
"""

CHANGELOG = """
## INKVERSE pacote 271
- Velocidade, primeira fatia: Biblioteca de
  Animes nao rele ~94 mil linhas ao voltar pra
  tela quando nada mudou (carimbo agregado
  barato antes da leitura); catalogo de
  extensoes de anime le as lojas em paralelo,
  instaladas e assinaturas numa passada so do
  PackageManager; Inicio decodifica o avatar reduzido
  pro tamanho de exibicao e memoriza as
  derivacoes de novidades/recentes.
"""

NOV_PT = "- O aplicativo abre e volta pras telas mais\n  rapido: a Biblioteca de Animes nao recarrega\n  tudo quando nada mudou, as lojas de extensoes\n  carregam juntas em vez de uma esperar a outra\n  e o Inicio ficou mais leve.\n"
NOV_EN = "- The app opens and returns to screens faster:\n  the Anime Library no longer reloads everything\n  when nothing changed, extension stores load\n  together instead of waiting for each other and\n  Home got lighter.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-PULO-NAO-TRAVA-270.md"
if not GATE.exists():
    print("Pacote 270 ainda nao aplicado; abortando sem escrever.")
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


ANIME_SQ = "data/src/main/sqldelight/tachiyomi/data/anime.sq"
BANCO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBanco.kt"
)
BIBLIOTECA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBiblioteca.kt"
)
BROWSE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBrowseTab.kt"
)
REPOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeRepositorios.kt"
)
INICIO = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt"

# 1. Carimbo agregado da biblioteca de anime: uma
# linha so, sem montar as ~94 mil linhas.
trocar(
    ANIME_SQ,
    "ORDER BY a.title COLLATE NOCASE;\n",
    """ORDER BY a.title COLLATE NOCASE;

-- INKVERSE pacote 271: carimbo barato da biblioteca
-- de anime. Resume, numa linha so, tudo que a tela
-- mostra (favoritos, textos, estados, episodios,
-- vistos, progresso e categorias/pastas), pra volta
-- pra tela nao reler as ~94 mil linhas quando nada
-- mudou. Sem last_update de proposito: sincronizar
-- detalhes carimba a hora mesmo sem mudar o visivel.
getAnimeLibraryStamp:
SELECT
    count(*) AS total,
    CAST(coalesce(sum(length(a.title)), 0) AS INTEGER)
        AS titulos,
    CAST(coalesce(sum(length(coalesce(
        a.custom_thumbnail_url, a.thumbnail_url, ''
    ))), 0) AS INTEGER) AS capas,
    CAST(coalesce(sum(a.status), 0) AS INTEGER)
        AS estados,
    CAST(coalesce(max(a.favorite_at), 0) AS INTEGER)
        AS ultimo_favorito,
    CAST(coalesce(sum(
        length(coalesce(a.author, ''))
        + length(coalesce(a.artist, ''))
        + length(coalesce(a.genre, ''))
    ), 0) AS INTEGER) AS textos,
    (SELECT count(*) FROM anime_episode e
        JOIN anime f ON f.id = e.anime_id
        WHERE f.favorite = 1) AS episodios,
    (SELECT CAST(coalesce(sum(e.seen), 0) AS INTEGER)
        FROM anime_episode e
        JOIN anime f ON f.id = e.anime_id
        WHERE f.favorite = 1) AS vistos,
    (SELECT CAST(coalesce(sum(CASE
            WHEN e.last_position_ms > 0 THEN 1 ELSE 0
        END), 0) AS INTEGER)
        FROM anime_episode e
        JOIN anime f ON f.id = e.anime_id
        WHERE f.favorite = 1) AS em_progresso,
    (SELECT CAST(coalesce(max(e.last_seen_at), 0)
            AS INTEGER)
        FROM anime_episode e
        JOIN anime f ON f.id = e.anime_id
        WHERE f.favorite = 1) AS ultimo_visto,
    (SELECT CAST(coalesce(max(e.date_upload), 0)
            AS INTEGER)
        FROM anime_episode e
        JOIN anime f ON f.id = e.anime_id
        WHERE f.favorite = 1) AS ultimo_episodio,
    (SELECT count(*) FROM anime_categories)
        AS ligacoes_categoria,
    (SELECT count(*) FROM anime_category)
        AS categorias,
    (SELECT CAST(coalesce(sum(length(name)), 0)
            AS INTEGER)
        FROM anime_category) AS nomes_categoria,
    (SELECT count(*) FROM anime_folders)
        AS ligacoes_pasta,
    (SELECT count(*) FROM anime_folder) AS pastas,
    (SELECT CAST(coalesce(sum(length(name)), 0)
            AS INTEGER)
        FROM anime_folder) AS nomes_pasta
FROM anime a
WHERE a.favorite = 1;
""",
    "getAnimeLibraryStamp",
)

# 2. Leitura do carimbo no AnimeBanco.
trocar(
    BANCO,
    """    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
""",
    """    // INKVERSE pacote 271: carimbo barato do que a
    // Biblioteca de Animes mostra. Igual ao da ultima
    // leitura boa, a tela nao rele as ~94 mil linhas
    // nem remonta o indice de busca ao voltar.
    suspend fun carimboBiblioteca(context: Context): String {
        return banco(context).animeQueries
            .getAnimeLibraryStamp { total, titulos, capas,
                estados, ultimoFavorito, textos, episodios,
                vistos, emProgresso, ultimoVisto,
                ultimoEpisodio, ligacoesCategoria,
                categorias, nomesCategoria, ligacoesPasta,
                pastas, nomesPasta ->
                listOf(
                    total, titulos, capas, estados,
                    ultimoFavorito, textos, episodios,
                    vistos, emProgresso, ultimoVisto,
                    ultimoEpisodio, ligacoesCategoria,
                    categorias, nomesCategoria,
                    ligacoesPasta, pastas, nomesPasta,
                ).joinToString("|")
            }
            .awaitAsOne()
    }

    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
""",
    "carimboBiblioteca",
)

# 3. Biblioteca guarda o carimbo da ultima leitura
# boa e pula a releitura quando ele nao mudou.
trocar(
    BIBLIOTECA,
    """    var erroCarregar by remember { mutableStateOf<String?>(null) }
    var recarregar by remember { mutableIntStateOf(0) }
""",
    """    var erroCarregar by remember { mutableStateOf<String?>(null) }
    var recarregar by remember { mutableIntStateOf(0) }
    // INKVERSE pacote 271: carimbo da ultima leitura
    // boa da biblioteca. Voltar pra tela com o mesmo
    // carimbo nao rele as ~94 mil linhas.
    var carimboCarregado by remember {
        mutableStateOf<String?>(null)
    }
""",
    "carimboCarregado",
)

trocar(
    BIBLIOTECA,
    """        try {
            val lidos = AnimeBanco.biblioteca(context)
            animes = lidos
            erroCarregar = null
            carregou = true
        } catch (e: CancellationException) {
""",
    """        // INKVERSE pacote 271: carimbo igual ao da
        // ultima leitura boa e nada mudou do que a
        // tela mostra; pula a releitura inteira
        // (biblioteca, categorias, pastas e indice
        // de busca). Erro anterior nunca pula: o
        // tentar de novo continua forcando.
        val carimbo = try {
            AnimeBanco.carimboBiblioteca(context)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
        if (carimbo != null && carimbo == carimboCarregado &&
            carregou && erroCarregar == null
        ) {
            return@LaunchedEffect
        }
        try {
            val lidos = AnimeBanco.biblioteca(context)
            animes = lidos
            erroCarregar = null
            carregou = true
            carimboCarregado = carimbo
        } catch (e: CancellationException) {
""",
    "carimboBiblioteca(context)",
)

# 4. Instaladas e assinaturas numa passada so do
# PackageManager.
trocar(
    REPOS,
    """/** Nome bonito da extensão instalada, pelo rótulo do app no Android. */
""",
    """// INKVERSE pacote 271: instaladas e assinaturas
// numa passada so do PackageManager. Antes o
// catalogo varria todos os apps do aparelho duas
// vezes por atualizacao (extensoesInstaladas e
// lerAssinaturasInstaladas, que continuam existindo
// pros outros chamadores).
internal fun instaladasEAssinaturasAnime(
    context: Context,
): Pair<Map<String, String>, Map<String, List<String>>> {
    val instaladas = mutableMapOf<String, String>()
    val assinaturas = mutableMapOf<String, List<String>>()
    val pm = context.packageManager
    val bandeiraAssinatura =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            PackageManager.GET_SIGNING_CERTIFICATES
        } else {
            @Suppress("DEPRECATION")
            PackageManager.GET_SIGNATURES
        }
    @Suppress("DEPRECATION")
    val pacotes = pm.getInstalledPackages(
        PackageManager.GET_CONFIGURATIONS or bandeiraAssinatura,
    )
    for (pacote in pacotes) {
        val ehAnime = pacote.reqFeatures.orEmpty()
            .any { it.name == "tachiyomi.animeextension" }
        if (!ehAnime) continue
        instaladas[pacote.packageName] =
            pacote.versionName.orEmpty()
        assinaturas[pacote.packageName] = try {
            val certificados =
                if (Build.VERSION.SDK_INT >=
                    Build.VERSION_CODES.P
                ) {
                    val signingInfo = pacote.signingInfo
                    when {
                        signingInfo == null -> null
                        signingInfo.hasMultipleSigners() ->
                            signingInfo.apkContentsSigners
                        else ->
                            signingInfo.signingCertificateHistory
                    }
                } else {
                    @Suppress("DEPRECATION")
                    pacote.signatures
                }
            certificados.orEmpty().map { assinatura ->
                MessageDigest.getInstance("SHA-256")
                    .digest(assinatura.toByteArray())
                    .joinToString("") { byte ->
                        "%02x".format(byte)
                    }
            }
        } catch (e: Exception) {
            emptyList()
        }
    }
    return instaladas to assinaturas
}

/** Nome bonito da extensão instalada, pelo rótulo do app no Android. */
""",
    "instaladasEAssinaturasAnime",
)

# 5. Catalogo: lojas em paralelo, uma passada do
# PackageManager e deduplicacao fora da thread da
# tela.
trocar(
    BROWSE,
    """import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
""",
    """import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.launch
""",
    "import kotlinx.coroutines.async",
)

trocar(
    BROWSE,
    """            val (todas, listaOcultas) = withContext(Dispatchers.IO) {
                val lista = mutableListOf<ExtensaoAnime>()
                val listaOcultas = mutableListOf<ExtensaoAnime>()
                for (repositorio in cadastrados) {
                    // INKVERSE pacote 249: loja oculta tambem
                    // e lida, numa lista separada. Ela nao
                    // mostra o catalogo na lista, mas volta
                    // a valer pras extensoes ja instaladas
                    // dela, que antes ganhavam o selo "Sem
                    // repositorio" e ficavam sem atualizacao.
                    val oculta = repositorio.indiceUrl in escondidos
                    try {
                        val resultado = lerIndiceRepositorio(repositorio)
                        val meta = resultado.meta
                            ?: lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        contagem[repositorio.indiceUrl] = resultado.extensoes.size
                        if (oculta) {
                            listaOcultas += resultado.extensoes
                        } else {
                            lista += resultado.extensoes
                        }
                    } catch (e: Exception) {
                        val meta = lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        if (oculta) {
                            falhasOcultas++
                        } else {
                            falhas += meta.nome + " (" + motivoErroLeitura(e) + ")"
                        }
                    }
                }
                lista to listaOcultas
            }
            metas = metasLidas
            contagens = contagem
            lojasComFalha = falhas.size + falhasOcultas
            val instaladasLidas = withContext(Dispatchers.IO) {
                extensoesInstaladas(context)
            }
            instaladas = instaladasLidas
            val assinaturasLidas = withContext(Dispatchers.IO) {
                lerAssinaturasInstaladas(context)
            }
            assinaturasPorPacote = assinaturasLidas
""",
    """            // INKVERSE pacote 271: lojas lidas em
            // paralelo, nao uma esperando a outra; o
            // resultado e o mesmo, na mesma ordem de
            // cadastro. Loja oculta tambem e lida, numa
            // lista separada (pacote 249): nao mostra o
            // catalogo na lista, mas vale pras ja
            // instaladas dela.
            val leituras = withContext(Dispatchers.IO) {
                cadastrados.map { repositorio ->
                    async {
                        val oculta =
                            repositorio.indiceUrl in escondidos
                        try {
                            val resultado =
                                lerIndiceRepositorio(repositorio)
                            val meta = resultado.meta
                                ?: lerMetaRepositorio(repositorio)
                            LeituraLoja(
                                repositorio = repositorio,
                                oculta = oculta,
                                meta = meta,
                                extensoes = resultado.extensoes,
                                falha = null,
                            )
                        } catch (e: Exception) {
                            LeituraLoja(
                                repositorio = repositorio,
                                oculta = oculta,
                                meta = lerMetaRepositorio(
                                    repositorio,
                                ),
                                extensoes = emptyList(),
                                falha = motivoErroLeitura(e),
                            )
                        }
                    }
                }.awaitAll()
            }
            val todas = mutableListOf<ExtensaoAnime>()
            val listaOcultas = mutableListOf<ExtensaoAnime>()
            for (leitura in leituras) {
                metasLidas[leitura.repositorio.indiceUrl] =
                    leitura.meta
                if (leitura.falha == null) {
                    contagem[leitura.repositorio.indiceUrl] =
                        leitura.extensoes.size
                    if (leitura.oculta) {
                        listaOcultas += leitura.extensoes
                    } else {
                        todas += leitura.extensoes
                    }
                } else if (leitura.oculta) {
                    falhasOcultas++
                } else {
                    falhas += leitura.meta.nome +
                        " (" + leitura.falha + ")"
                }
            }
            metas = metasLidas
            contagens = contagem
            lojasComFalha = falhas.size + falhasOcultas
            // INKVERSE pacote 271: uma passada so do
            // PackageManager pras instaladas e pras
            // assinaturas.
            val (instaladasLidas, assinaturasLidas) =
                withContext(Dispatchers.IO) {
                    instaladasEAssinaturasAnime(context)
                }
            instaladas = instaladasLidas
            assinaturasPorPacote = assinaturasLidas
""",
    "instaladasEAssinaturasAnime(context)",
)

# Tipo da leitura de uma loja, junto do estado do
# catalogo.
trocar(
    BROWSE,
    """/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
""",
    """// INKVERSE pacote 271: resultado da leitura de
// uma loja do catalogo, pra ler todas em paralelo
// e juntar na ordem de cadastro.
private data class LeituraLoja(
    val repositorio: RepositorioAnime,
    val oculta: Boolean,
    val meta: MetaRepositorio,
    val extensoes: List<ExtensaoAnime>,
    val falha: String?,
)

/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
""",
    "LeituraLoja",
)

# 6. Inicio: derivacoes memorizadas e avatar
# decodificado reduzido.
trocar(
    INICIO,
    """    val novidades = updatesState.items
        .map { it.update }
        .distinctBy { it.mangaId }
        .take(10)

    val capitulosNovos = updatesState.items.filter { !it.update.read }
    val state by viewModel.state.collectAsStateWithLifecycle()

    val recentes = state.list
        ?.filterIsInstance<HistoryUiModel.Item>()
        ?.map { it.item }
        ?.distinctBy { it.mangaId }
        ?.take(12)
""",
    """    // INKVERSE pacote 271: derivacoes memorizadas
    // pela lista de origem; sem isso, cada
    // recomposicao refiltrava e gerava lista nova,
    // redisparando o efeito das recomendacoes.
    val novidades = remember(updatesState.items) {
        updatesState.items
            .map { it.update }
            .distinctBy { it.mangaId }
            .take(10)
    }

    val capitulosNovos = remember(updatesState.items) {
        updatesState.items.filter { !it.update.read }
    }
    val state by viewModel.state.collectAsStateWithLifecycle()

    val recentes = remember(state.list) {
        state.list
            ?.filterIsInstance<HistoryUiModel.Item>()
            ?.map { it.item }
            ?.distinctBy { it.mangaId }
            ?.take(12)
    }
""",
    "derivacoes memorizadas",
)

trocar(
    INICIO,
    """    val idsNovidades = novidades.map { it.mangaId }
    val leiturasRecentes = recentes.orEmpty().map { item ->
        LeituraRecenteInicio(
            mangaId = item.mangaId,
            lidoEmMs = item.readAt?.toEpochMilliseconds() ?: 0L,
        )
    }
""",
    """    val idsNovidades = remember(novidades) {
        novidades.map { it.mangaId }
    }
    val leiturasRecentes = remember(recentes) {
        recentes.orEmpty().map { item ->
            LeituraRecenteInicio(
                mangaId = item.mangaId,
                lidoEmMs = item.readAt
                    ?.toEpochMilliseconds() ?: 0L,
            )
        }
    }
""",
    "val idsNovidades = remember(novidades)",
)

trocar(
    INICIO,
    """                                if (arquivo.exists()) {
                                    runCatching {
                                        BitmapFactory.decodeFile(
                                            arquivo.absolutePath,
                                        )
                                    }.getOrNull()
                                } else {
""",
    """                                if (arquivo.exists()) {
                                    // INKVERSE pacote 271:
                                    // decodifica ja reduzido
                                    // pro tamanho de exibicao
                                    // (34dp), nao a foto
                                    // inteira na thread da
                                    // tela.
                                    runCatching {
                                        val limites =
                                            BitmapFactory.Options()
                                                .apply {
                                                    inJustDecodeBounds =
                                                        true
                                                }
                                        BitmapFactory.decodeFile(
                                            arquivo.absolutePath,
                                            limites,
                                        )
                                        var amostra = 1
                                        while (
                                            limites.outWidth /
                                                (amostra * 2) >= 128 &&
                                            limites.outHeight /
                                                (amostra * 2) >= 128
                                        ) {
                                            amostra *= 2
                                        }
                                        BitmapFactory.decodeFile(
                                            arquivo.absolutePath,
                                            BitmapFactory.Options()
                                                .apply {
                                                    inSampleSize =
                                                        amostra
                                                },
                                        )
                                    }.getOrNull()
                                } else {
""",
    "decodifica ja reduzido",
)

# 7. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-VELOCIDADE-271.md",
    DOC,
)
if "## INKVERSE pacote 271" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "nao recarrega" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "no longer reloads everything" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 271 aplicado.")
