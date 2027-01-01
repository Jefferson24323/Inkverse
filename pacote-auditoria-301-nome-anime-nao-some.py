# INKVERSE pacote 301 - o nome do anime nao some
# nos detalhes.
# Print do Jefferson (2027-01-01): detalhes de um
# anime da fonte Hentai Torrent com titulo so
# "Anime", capa vazia, autor desconhecido e estado
# Desconhecido, enquanto a sinopse e o episodio
# mostravam o nome de verdade.
# Causa: a tela trocava o anime da lista (com nome
# e capa) pelo objeto que a fonte devolve nos
# detalhes; fonte que nao preenche titulo/capa/
# autor/estado nos detalhes apagava tudo, e o
# cabecalho caia no generico "Anime". Pior: ao
# gravar, o banco sobrescrevia o titulo salvo pelo
# vazio e o estado pelo Desconhecido (capa/autor
# so eram preservados se viessem nulos, nao em
# branco), envenenando biblioteca, historico e
# backup. No manga isso ja era protegido
# (UpdateMangaFromRemote ignora titulo/capa vazios
# da fonte); o anime nao tinha a mesma protecao.
# Correcao: mesclar os detalhes com o que ja se
# sabia (lista/salvo) preenchendo so o que veio em
# branco; sem nome em lugar nenhum, usar o nome do
# episodio ou a primeira linha da sinopse; e o
# banco nunca sobrescrever nome/capa/autor/estado
# salvos por vazio/generico, em qualquer caminho
# (detalhes, migracao e restauracao de backup).
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if "## INKVERSE pacote 300" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 300 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo, guarda):
    arquivo = raiz / caminho
    texto = arquivo.read_text(encoding="utf-8")
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica em {caminho}: {antigo[:60]!r}")
        sys.exit(1)
    arquivo.write_text(texto.replace(antigo, novo), encoding="utf-8")


LOADER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeExtensionLoader.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)
MIGRACAO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeMigracao.kt"
)
MIGRACAO_LOTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeMigracaoLote.kt"
)
ANIME_SQ = "data/src/main/sqldelight/tachiyomi/data/anime.sq"

# 1) Mescla dos detalhes com o que ja se sabia, ao
# lado da sanitizacao que ja existe.
editar(
    LOADER,
    """/** Descarta anime sem url, preenche titulo que falta e deduplica. */""",
    """// INKVERSE pacote 301: titulo generico nao e nome.
// Fonte que nao preenche o titulo nos detalhes (ex.:
// torrent) fazia a tela mostrar so "Anime" e ainda
// gravava o vazio por cima do nome salvo.
fun tituloAnimeGenerico(titulo: String?): Boolean {
    val limpo = titulo?.trim().orEmpty()
    return limpo.isBlank() ||
        limpo.equals("Anime", ignoreCase = true) ||
        limpo.equals("Sem título", ignoreCase = true) ||
        limpo.equals("Sem titulo", ignoreCase = true)
}

// INKVERSE pacote 301: detalhes da fonte mesclados
// com o que ja se sabia (lista ou salvo). Campo que
// veio em branco nao apaga o que existia: titulo,
// capa, autor, artista, sinopse, generos e estado
// so trocam quando a fonte manda valor de verdade,
// igual ao manga. Sem nome em lugar nenhum, o nome
// do episodio (limpo de extensao de arquivo) ou a
// primeira linha curta da sinopse viram o titulo,
// nunca o generico.
fun mesclarDetalhesAnime(
    anterior: SAnime?,
    novo: SAnime,
    urlPadrao: String,
    episodios: List<SEpisode> = emptyList(),
): SAnime {
    sanitizarAnime(novo, urlPadrao)
    if (anterior != null) {
        sanitizarAnime(anterior, urlPadrao)
        if (tituloAnimeGenerico(novo.title) &&
            !tituloAnimeGenerico(anterior.title)
        ) {
            novo.title = anterior.title
        }
        if (novo.thumbnail_url.isNullOrBlank()) {
            novo.thumbnail_url = anterior.thumbnail_url
        }
        if (novo.background_url.isNullOrBlank()) {
            novo.background_url = anterior.background_url
        }
        if (novo.author.isNullOrBlank()) {
            novo.author = anterior.author
        }
        if (novo.artist.isNullOrBlank()) {
            novo.artist = anterior.artist
        }
        if (novo.description.isNullOrBlank()) {
            novo.description = anterior.description
        }
        if (novo.genre.isNullOrBlank()) {
            novo.genre = anterior.genre
        }
        if (novo.status == SAnime.UNKNOWN &&
            anterior.status != SAnime.UNKNOWN
        ) {
            novo.status = anterior.status
        }
    }
    if (tituloAnimeGenerico(novo.title)) {
        val doEpisodio = episodios
            .firstOrNull { !tituloAnimeGenerico(it.name) }
            ?.name
            ?.substringBefore("📂")
            ?.replace(
                Regex("(?i)\\.(mp4|mkv|avi|webm|mov)$"),
                "",
            )
            ?.trim()
            ?.takeIf { !tituloAnimeGenerico(it) }
        val daSinopse = novo.description
            ?.lineSequence()
            ?.firstOrNull { it.isNotBlank() }
            ?.substringBefore("-Ano de lançamento")
            ?.substringBefore("Ano de lançamento")
            ?.trim()
            ?.trimEnd('-', ' ')
            ?.takeIf {
                it.length in 1..120 &&
                    !tituloAnimeGenerico(it)
            }
        novo.title = doEpisodio ?: daSinopse ?: novo.title
    }
    return novo
}

/** Descarta anime sem url, preenche titulo que falta e deduplica. */""",
    "fun mesclarDetalhesAnime",
)

# 2) Detalhes: mesclar em vez de trocar o anime da
# lista pelo objeto cru da fonte, e lembrar o
# mesclado (nao o cru) pra proxima abertura.
editar(
    DETALHES,
    """                anime = sanitizarAnime(resultado.first, animeUrl)
                episodios = sanitizarEpisodios(resultado.second)
                temporadas = sanitizarTemporadas(resultado.third)
                AnimeFontes.lembrarAnime(fonteId, resultado.first)""",
    """                // INKVERSE pacote 301: detalhes em
                // branco nao apagam nome/capa/autor/
                // estado que a lista ja tinha.
                anime = mesclarDetalhesAnime(
                    base,
                    resultado.first,
                    animeUrl,
                    resultado.second,
                )
                episodios = sanitizarEpisodios(resultado.second)
                temporadas = sanitizarTemporadas(resultado.third)
                AnimeFontes.lembrarAnime(
                    fonteId,
                    anime ?: resultado.first,
                )""",
    "mesclarDetalhesAnime(\n                    base,",
)

# 3) Migracao (manual e em lote): destino com
# detalhes em branco mantem o nome escolhido na
# busca, em vez de gravar generico.
for caminho in (MIGRACAO, MIGRACAO_LOTE):
    editar(
        caminho,
        """        val destinoBuscado = sanitizarAnime(atualizacao.anime, base.url)
        val episodios = sanitizarEpisodios(atualizacao.episodes)""",
        """        val episodios = sanitizarEpisodios(atualizacao.episodes)
        // INKVERSE pacote 301: destino sem titulo nos
        // detalhes mantem o nome da busca.
        val destinoBuscado = mesclarDetalhesAnime(
            base,
            atualizacao.anime,
            base.url,
            episodios,
        )""",
        "val destinoBuscado = mesclarDetalhesAnime(",
    )

# 4) Banco: gravar nunca sobrescreve o salvo por
# vazio/generico. Vale pra detalhes, migracao e
# restauracao de backup (mesmo upsert). Mudanca so
# de consulta, sem migracao de banco.
editar(
    ANIME_SQ,
    """ON CONFLICT(source_id, url) DO UPDATE SET
    title = excluded.title,
    thumbnail_url = coalesce(excluded.thumbnail_url, anime.thumbnail_url),
    author = coalesce(excluded.author, anime.author),
    artist = coalesce(excluded.artist, anime.artist),
    description = coalesce(excluded.description, anime.description),
    genre = coalesce(excluded.genre, anime.genre),
    status = excluded.status,""",
    """ON CONFLICT(source_id, url) DO UPDATE SET
    -- INKVERSE pacote 301: vazio/generico nao apaga
    -- nome, capa, autor, sinopse, generos nem estado
    -- ja salvos (fonte sem detalhes envenenava tudo).
    title = CASE
        WHEN excluded.title IS NULL
            OR trim(excluded.title) = ''
            OR lower(trim(excluded.title)) IN (
                'anime', 'sem título', 'sem titulo'
            )
        THEN anime.title
        ELSE excluded.title
    END,
    thumbnail_url = coalesce(
        nullif(trim(excluded.thumbnail_url), ''),
        anime.thumbnail_url
    ),
    author = coalesce(
        nullif(trim(excluded.author), ''),
        anime.author
    ),
    artist = coalesce(
        nullif(trim(excluded.artist), ''),
        anime.artist
    ),
    description = coalesce(
        nullif(trim(excluded.description), ''),
        anime.description
    ),
    genre = coalesce(
        nullif(trim(excluded.genre), ''),
        anime.genre
    ),
    status = CASE
        WHEN excluded.status = 0 THEN anime.status
        ELSE excluded.status
    END,""",
    "vazio/generico nao apaga",
)

# Doc, CHANGELOG e NOVIDADES.
doc = raiz / "docs/architecture/INKVERSE-NOME-ANIME-301.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# O nome do anime nao some (pacote 301)\n\n"
        "Print do Jefferson: detalhes de um anime da\n"
        "fonte Hentai Torrent com titulo so \"Anime\",\n"
        "capa vazia, autor desconhecido e estado\n"
        "Desconhecido, com o nome de verdade na\n"
        "sinopse e no episodio.\n\n"
        "Causa: a tela trocava o anime da lista (com\n"
        "nome e capa) pelo objeto dos detalhes da\n"
        "fonte; fonte que nao preenche titulo/capa/\n"
        "autor/estado nos detalhes apagava tudo e o\n"
        "cabecalho caia no generico. Ao gravar, o\n"
        "upsert sobrescrevia o titulo salvo pelo\n"
        "vazio e o estado pelo Desconhecido (capa e\n"
        "autor so eram preservados se nulos, nao em\n"
        "branco): biblioteca, historico e backup\n"
        "ficavam sem nome. No manga a protecao ja\n"
        "existia (titulo/capa vazios da fonte sao\n"
        "ignorados); faltava no anime.\n\n"
        "Entrou: mesclarDetalhesAnime preenche campo\n"
        "em branco dos detalhes com o que a lista/\n"
        "salvo ja tinha e, sem nome em lugar nenhum,\n"
        "usa o nome do episodio limpo ou a primeira\n"
        "linha curta da sinopse. Detalhes e migracao\n"
        "(manual e em lote) usam a mescla. O upsert\n"
        "do anime nunca sobrescreve nome/capa/autor/\n"
        "artista/sinopse/generos/estado salvos por\n"
        "vazio ou generico, valendo tambem pra\n"
        "restauracao de backup. So consulta, sem\n"
        "migracao de banco. Titulo ja apagado antes\n"
        "desta correcao volta ao reabrir os detalhes\n"
        "pela lista ou ao atualizar a fonte; linha\n"
        "nova sem nome em lugar nenhum continua sem\n"
        "nome inventado.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 301" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 301\n"
        "- Print do Jefferson: detalhes com titulo so\n"
        "  \"Anime\", capa vazia e autor desconhecido\n"
        "  em fonte que nao preenche os detalhes.\n"
        "  A tela trocava o anime da lista pelo objeto\n"
        "  cru da fonte e o banco gravava o vazio por\n"
        "  cima do nome salvo. Agora os detalhes sao\n"
        "  mesclados com o que ja se sabia (nome do\n"
        "  episodio/sinopse como reserva) e o upsert\n"
        "  nunca apaga nome/capa/autor/estado salvos\n"
        "  por vazio/generico, igual ao manga.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "- O nome do anime nao some mais nos detalhes."
if guarda not in texto:
    novidades.write_text(
        texto.rstrip() + "\n\n" + guarda + "\n"
        "  Em algumas fontes a tela mostrava so \"Anime\"\n"
        "  com a capa vazia, mesmo tendo o nome de\n"
        "  verdade na lista. Agora o nome, a capa e o\n"
        "  autor que ja apareciam continuam nos\n"
        "  detalhes, na biblioteca e no historico.\n"
        "- Anime titles no longer vanish on the details screen.\n"
        "  Some sources showed only \"Anime\" with an\n"
        "  empty cover even though the list had the\n"
        "  real name. Now the name, cover and author\n"
        "  you already saw stay in details, library\n"
        "  and history.\n",
        encoding="utf-8",
    )

print("Pacote 301 aplicado.")
