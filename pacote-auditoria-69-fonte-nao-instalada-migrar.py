#!/usr/bin/env python3
# INKVERSE - auditoria 69: ver os animes da fonte nao
# instalada na aba Migrar (print do Jefferson
# 2026-12-29 12:30: linha "Fonte nao instalada" com
# 1212 animes e o aviso "Instale a extensao pra
# migrar estes animes", sem abrir nada).
# Causa: no pacote 62 a linha so era tocavel com a
# fonte carregada (clickable enabled = carregada !=
# null) e a lista carregava a biblioteca inteira
# (~94 mil) pra filtrar na tela.
# Correcao: tocar em qualquer fonte da aba Migrar
# abre a lista dos animes dela na biblioteca (capa,
# titulo e busca), lida direto no banco por fonte;
# tocar no anime abre o mesmo fluxo de migracao dos
# detalhes, que so precisa da fonte de destino e
# dos dados salvos (assistidos, posicao, categorias
# e historico casam no banco); o i abre os detalhes
# salvos, que agora abrem sem a extensao instalada
# (capa, sinopse, episodios e assistidos do banco,
# aviso em portugues, assistir/baixar/recarregar
# avisam em vez de toque morto, migrar pelo menu).
# Construido sobre o main com 11-67 + 68b aplicados
# e o 68 (layout Netflix) aplicado na copia de
# teste: subir SO DEPOIS do 68 e do 68b.
# Idempotente e de estado parcialmente aplicado:
# valida todas as ancoras antes de escrever.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
if not (RAIZ / "app").exists():
    RAIZ = pathlib.Path.cwd()

NAVEGAR = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBrowseTab.kt"
)
BANCO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBanco.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)
SQL = "data/src/main/sqldelight/tachiyomi/data/anime.sq"

EDICOES = [
    (
        SQL,
        "consulta dos detalhes salvos por fonte e url",
        """getAnimeBySourceAndUrl:
SELECT id, favorite
FROM anime
WHERE source_id = :sourceId AND url = :url;
""",
        """getAnimeBySourceAndUrl:
SELECT id, favorite
FROM anime
WHERE source_id = :sourceId AND url = :url;

-- INKVERSE (auditoria 69): detalhes salvos do anime,
-- pra tela de detalhes abrir mesmo sem a extensao da
-- fonte instalada.
getAnimeSavedBySourceAndUrl:
SELECT
    id, title, thumbnail_url, author, artist,
    description, genre, status, favorite
FROM anime
WHERE source_id = :sourceId AND url = :url;
""",
    ),
    (
        SQL,
        "consulta da biblioteca de uma fonte so",
        """getAnimeLibrarySimple:
SELECT
    id, source_id, url, title, thumbnail_url, status,
    favorite_at, last_update
FROM anime
WHERE favorite = 1
ORDER BY title COLLATE NOCASE;
""",
        """getAnimeLibrarySimple:
SELECT
    id, source_id, url, title, thumbnail_url, status,
    favorite_at, last_update
FROM anime
WHERE favorite = 1
ORDER BY title COLLATE NOCASE;

-- INKVERSE (auditoria 69): animes da biblioteca de
-- uma fonte so, pra aba Migrar abrir tambem a fonte
-- nao instalada sem carregar a biblioteca inteira.
getAnimeLibraryBySource:
SELECT
    id, source_id, url, title, thumbnail_url, status,
    favorite_at, last_update
FROM anime
WHERE favorite = 1 AND source_id = :sourceId
ORDER BY title COLLATE NOCASE;
""",
    ),
    (
        BANCO,
        "dados dos detalhes salvos",
        """data class EpisodioSalvo(
""",
        """// INKVERSE (auditoria 69): detalhes salvos de um
// anime, pra tela de detalhes abrir mesmo sem a
// extensao da fonte instalada.
data class AnimeDetalheSalvo(
    val id: Long,
    val titulo: String,
    val capa: String?,
    val autor: String?,
    val artista: String?,
    val descricao: String?,
    val generos: String?,
    val status: Long,
    val naBiblioteca: Boolean,
)

data class EpisodioSalvo(
""",
    ),
    (
        BANCO,
        "biblioteca da fonte e detalhes salvos no banco",
        """    /** Episódios salvos do anime, indexados pela url da fonte. */
""",
        """    // INKVERSE (auditoria 69): animes da biblioteca
    // de uma fonte so, direto no banco, sem carregar
    // a biblioteca inteira. Vale tambem pra fonte
    // nao instalada: os dados salvos ficam no banco.
    suspend fun bibliotecaDaFonte(
        context: Context,
        fonteId: Long,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries
            .getAnimeLibraryBySource(fonteId) {
                    id,
                    fonte,
                    url,
                    titulo,
                    capa,
                    status,
                    incluidoEm,
                    atualizadoEm,
                ->
                AnimeSalvo(
                    id = id,
                    fonteId = fonte,
                    url = url,
                    titulo = titulo,
                    capa = capa,
                    totalEpisodios = 0,
                    naoAssistidos = 0,
                    status = status,
                    incluidoEm = incluidoEm ?: atualizadoEm,
                )
            }
            .awaitAsList()
    }

    // INKVERSE (auditoria 69): detalhes salvos de um
    // anime, pra tela de detalhes abrir mesmo sem a
    // extensao da fonte instalada.
    suspend fun animeDetalheSalvo(
        context: Context,
        fonteId: Long,
        url: String,
    ): AnimeDetalheSalvo? {
        return banco(context).animeQueries
            .getAnimeSavedBySourceAndUrl(fonteId, url) {
                    id,
                    titulo,
                    capa,
                    autor,
                    artista,
                    descricao,
                    generos,
                    status,
                    favorito,
                ->
                AnimeDetalheSalvo(
                    id = id,
                    titulo = titulo,
                    capa = capa,
                    autor = autor,
                    artista = artista,
                    descricao = descricao,
                    generos = generos,
                    status = status,
                    naBiblioteca = favorito == 1L,
                )
            }
            .awaitAsOneOrNull()
    }

    /** Episódios salvos do anime, indexados pela url da fonte. */
""",
    ),
    (
        NAVEGAR,
        "import do icone de detalhes salvos",
        "import mihon.icons.materialsymbols.rounded.FilterList\n",
        "import mihon.icons.materialsymbols.rounded.FilterList\n"
        "import mihon.icons.materialsymbols.rounded.Info\n",
    ),
    (
        NAVEGAR,
        "fonte escolhida pelo id e nome",
        """    var fonteEscolhida by remember {
        mutableStateOf<FonteAnimeCarregada?>(null)
    }
    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }
    var carregandoAnimes by remember { mutableStateOf(false) }
""",
        """    // INKVERSE (auditoria 69): fonte escolhida pelo
    // id + nome, pra fonte nao instalada tambem abrir
    // a lista dos animes salvos dela.
    var fonteEscolhida by remember {
        mutableStateOf<Pair<Long, String>?>(null)
    }
    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }
    var carregandoAnimes by remember { mutableStateOf(false) }
    var erroAnimes by remember { mutableStateOf(false) }
""",
    ),
    (
        NAVEGAR,
        "linha da fonte sempre tocavel, lista direto no banco",
        """                                .clickable(enabled = carregada != null) {
                                    fonteEscolhida = carregada
                                    buscaAnime = ""
                                    animes = emptyList()
                                    carregandoAnimes = true
                                    escopo.launch {
                                        try {
                                            animes = withContext(
                                                Dispatchers.IO,
                                            ) {
                                                AnimeBanco
                                                    .biblioteca(context)
                                                    .filter {
                                                        it.fonteId ==
                                                            fonteId
                                                    }
                                                    .sortedBy {
                                                        it.titulo
                                                            .lowercase()
                                                    }
                                            }
                                        } catch (
                                            e: CancellationException,
                                        ) {
                                            throw e
                                        } catch (e: Exception) {
                                            animes = emptyList()
                                        }
                                        carregandoAnimes = false
                                    }
                                }
""",
        """                                .clickable {
                                    fonteEscolhida = fonteId to
                                        (carregada?.nome
                                            ?: "Fonte não instalada")
                                    buscaAnime = ""
                                    animes = emptyList()
                                    erroAnimes = false
                                    carregandoAnimes = true
                                    escopo.launch {
                                        try {
                                            animes = withContext(
                                                Dispatchers.IO,
                                            ) {
                                                AnimeBanco
                                                    .bibliotecaDaFonte(
                                                        context,
                                                        fonteId,
                                                    )
                                            }
                                        } catch (
                                            e: CancellationException,
                                        ) {
                                            throw e
                                        } catch (e: Exception) {
                                            animes = emptyList()
                                            erroAnimes = true
                                        }
                                        carregandoAnimes = false
                                    }
                                }
""",
    ),
    (
        NAVEGAR,
        "subtitulo da fonte nao instalada vira convite",
        """                                Text(
                                    text = if (carregada != null) {
                                        rotuloIdioma(carregada.idioma)
                                    } else {
                                        "Instale a extensão pra " +
                                            "migrar estes animes"
                                    },
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = if (carregada != null) {
                                        MaterialTheme.colorScheme
                                            .onSurfaceVariant
                                    } else {
                                        MaterialTheme.colorScheme.error
                                    },
""",
        """                                Text(
                                    text = if (carregada != null) {
                                        rotuloIdioma(carregada.idioma)
                                    } else {
                                        "Toque pra ver e migrar " +
                                            "estes animes"
                                    },
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
""",
    ),
    (
        NAVEGAR,
        "titulo do dialogo pelo nome guardado",
        """            onDismissRequest = { fonteEscolhida = null },
            title = { Text("Migrar de " + fonte.nome) },
""",
        """            onDismissRequest = { fonteEscolhida = null },
            title = { Text("Migrar de " + fonte.second) },
""",
    ),
    (
        NAVEGAR,
        "erro ao ler a lista avisa em portugues",
        """                        animes.isEmpty() -> {
                            Text(
                                text = "Nenhum anime da biblioteca " +
                                    "esta nesta fonte.",
                            )
                        }
""",
        """                        erroAnimes -> {
                            Text(
                                text = "Não consegui ler os " +
                                    "animes desta fonte. Feche " +
                                    "e tente de novo.",
                            )
                        }
                        animes.isEmpty() -> {
                            Text(
                                text = "Nenhum anime da biblioteca " +
                                    "esta nesta fonte.",
                            )
                        }
""",
    ),
    (
        NAVEGAR,
        "dica do dialogo com detalhes salvos",
        """                                text = animes.size.toString() +
                                    " anime(s) na biblioteca " +
                                    "nesta fonte. Toque no que " +
                                    "quer migrar pra outra fonte.",
""",
        """                                text = animes.size.toString() +
                                    " anime(s) na biblioteca " +
                                    "nesta fonte. Toque no anime " +
                                    "pra migrar pra outra fonte, " +
                                    "ou no i pra ver os detalhes " +
                                    "salvos.",
""",
    ),
    (
        NAVEGAR,
        "linha do anime com capa e detalhes salvos",
        """                                items(
                                    visiveis.take(200),
                                    key = { it.id },
                                ) { anime ->
                                    Row(
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable {
                                                escolhido = anime
                                                fonteEscolhida = null
                                            }
                                            .padding(vertical = 10.dp),
                                    ) {
                                        Text(
                                            text = anime.titulo,
                                            style = MaterialTheme
                                                .typography.bodyMedium,
                                            maxLines = 2,
                                            overflow = TextOverflow.Ellipsis,
                                            modifier = Modifier.weight(1f),
                                        )
                                    }
                                }
""",
        """                                items(
                                    visiveis.take(200),
                                    key = { it.id },
                                ) { anime ->
                                    Row(
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable {
                                                escolhido = anime
                                                fonteEscolhida = null
                                            }
                                            .padding(vertical = 6.dp),
                                    ) {
                                        Box(
                                            modifier = Modifier
                                                .width(42.dp)
                                                .height(60.dp)
                                                .clip(
                                                    RoundedCornerShape(
                                                        6.dp,
                                                    ),
                                                )
                                                .background(
                                                    MaterialTheme
                                                        .colorScheme
                                                        .surfaceVariant,
                                                ),
                                        ) {
                                            if (!anime.capa
                                                    .isNullOrBlank()
                                            ) {
                                                AsyncImage(
                                                    model = anime.capa,
                                                    contentDescription =
                                                    null,
                                                    contentScale =
                                                    ContentScale.Crop,
                                                    modifier = Modifier
                                                        .fillMaxSize(),
                                                )
                                            }
                                        }
                                        Spacer(Modifier.width(12.dp))
                                        Text(
                                            text = anime.titulo,
                                            style = MaterialTheme
                                                .typography.bodyMedium,
                                            maxLines = 2,
                                            overflow = TextOverflow.Ellipsis,
                                            modifier = Modifier.weight(1f),
                                        )
                                        IconButton(
                                            onClick = {
                                                fonteEscolhida = null
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        anime.fonteId,
                                                        anime.url,
                                                    ),
                                                )
                                            },
                                        ) {
                                            Icon(
                                                imageVector =
                                                MaterialSymbols.Rounded
                                                    .Info,
                                                contentDescription =
                                                "Ver detalhes salvos",
                                            )
                                        }
                                    }
                                }
""",
    ),
    (
        NAVEGAR,
        "nome da fonte de origem no dialogo de migracao",
        """            fonteAtualNome = estado.fontesCarregadas
                .firstOrNull { it.id == anime.fonteId }?.nome
                ?: "fonte atual",
""",
        """            fonteAtualNome = estado.fontesCarregadas
                .firstOrNull { it.id == anime.fonteId }?.nome
                ?: "Fonte não instalada",
""",
    ),
    (
        DETALHES,
        "recarregar sem fonte avisa em vez de toque morto",
        """    fun carregar() {
        val atual = carregada ?: return
""",
        """    fun carregar() {
        val atual = carregada
        if (atual == null) {
            // INKVERSE (auditoria 69): detalhes salvos
            // sem a fonte; recarregar pede a extensao.
            context.toast(
                "Fonte não instalada: instale a extensão " +
                    "pra recarregar, ou migre pra outra " +
                    "fonte no menu.",
            )
            return
        }
""",
    ),
    (
        DETALHES,
        "assistir ou baixar sem fonte avisa",
        """    fun buscarVideos(episodio: SEpisode, baixar: Boolean = false) {
        val atual = carregada ?: return
""",
        """    fun buscarVideos(episodio: SEpisode, baixar: Boolean = false) {
        val atual = carregada
        if (atual == null) {
            // INKVERSE (auditoria 69): episodio baixado
            // toca offline; online pede a extensao.
            context.toast(
                "Fonte não instalada: instale a extensão " +
                    "pra assistir online, ou migre pra " +
                    "outra fonte no menu.",
            )
            return
        }
""",
    ),
    (
        DETALHES,
        "sem fonte abre os detalhes salvos",
        """        if (carregada != null) {
            carregar()
        } else {
            carregando = false
            erro = "Esta fonte não está mais carregada. Volte e abra de novo " +
                "pela aba Fontes."
        }
""",
        """        if (carregada != null) {
            carregar()
        } else {
            carregarSalvo()
        }
""",
    ),
    (
        DETALHES,
        "funcao que le os detalhes salvos do banco",
        """    LaunchedEffect(fonteId, animeUrl) {
""",
        """    // INKVERSE (auditoria 69): sem a extensao da
    // fonte, os detalhes abrem com os dados salvos no
    // banco (capa, sinopse, episodios, assistidos e
    // posicao). Migrar pra outra fonte funciona pelo
    // menu, sem instalar nada.
    fun carregarSalvo() {
        carregando = true
        escopo.launch {
            try {
                val salvo = withContext(Dispatchers.IO) {
                    AnimeBanco.animeDetalheSalvo(
                        context,
                        fonteId,
                        animeUrl,
                    )
                }
                if (salvo == null) {
                    erro = "Esta fonte não está mais " +
                        "carregada. Volte e abra de novo " +
                        "pela aba Fontes."
                } else {
                    anime = SAnime.create().apply {
                        url = animeUrl
                        title = salvo.titulo
                        thumbnail_url = salvo.capa
                        author = salvo.autor
                        artist = salvo.artista
                        description = salvo.descricao
                        genre = salvo.generos
                        status = salvo.status.toInt()
                        initialized = true
                    }
                    animeIdSalvo = salvo.id
                    naBiblioteca = salvo.naBiblioteca
                    val salvos = withContext(Dispatchers.IO) {
                        AnimeBanco.episodiosSalvos(
                            context,
                            salvo.id,
                        )
                    }
                    episodiosSalvos = salvos
                    episodios = salvos.values.map { episodio ->
                        SEpisode.create().apply {
                            url = episodio.url
                            name = episodio.nome
                            episode_number =
                                episodio.numero.toFloat()
                        }
                    }
                    erro = "Fonte não instalada: mostrando " +
                        "os dados salvos no aparelho. Pra " +
                        "assistir online, instale a " +
                        "extensão ou migre pra outra fonte " +
                        "no menu."
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                erro = "Esta fonte não está mais " +
                    "carregada. Volte e abra de novo " +
                    "pela aba Fontes."
            } finally {
                carregando = false
            }
        }
    }

    LaunchedEffect(fonteId, animeUrl) {
""",
    ),
    (
        DETALHES,
        "detalhes salvos sem episodios nao viram tela de erro",
        "            erro != null && episodios.isEmpty() && temporadas.isEmpty() -> {\n",
        "            erro != null && episodios.isEmpty() &&\n"
        "                temporadas.isEmpty() &&\n"
        "                anime?.title.isNullOrBlank() -> {\n",
    ),
    (
        DETALHES,
        "cabecalho mostra fonte nao instalada",
        "                            nomeFonte = carregada?.nome.orEmpty(),\n",
        "                            nomeFonte = carregada?.nome\n"
        "                                ?: \"Fonte não instalada\",\n",
    ),
    (
        DETALHES,
        "nome da fonte de origem na migracao dos detalhes",
        """                    fonteAtualNome = carregada?.nome ?: "fonte atual",
""",
        """                    fonteAtualNome = carregada?.nome
                        ?: "Fonte não instalada",
""",
    ),
]


def main() -> int:
    textos = {}
    for arquivo, _rotulo, _antes, _depois in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                print("erro: " + arquivo + " nao encontrado",
                      file=sys.stderr)
                return 1
            textos[arquivo] = caminho.read_text(encoding="utf-8")
    for arquivo, rotulo, antes, depois in EDICOES:
        texto = textos[arquivo]
        if depois and depois in texto:
            print("ja aplicado: " + rotulo)
        elif not depois and antes not in texto:
            print("ja aplicado: " + rotulo)
        elif texto.count(antes) == 1:
            textos[arquivo] = texto.replace(antes, depois, 1)
            print("aplicado: " + rotulo)
        else:
            print("erro: ancora nao unica: " + rotulo,
                  file=sys.stderr)
            return 1
    for arquivo, texto in textos.items():
        (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print("Fonte nao instalada abrindo no Migrar (pacote 69).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
