# INKVERSE pacote 300 - backup compativel com
# Mihon e AniZen/Aniyomi nos dois lados.
# Pergunta do Jefferson: o arquivo de backup
# funciona em outro app, tipo Mihon e AniZen?
# Conferencia: o formato e o mesmo .tachibk
# (protobuf com gzip). Manga, categorias,
# fontes, lojas e configuracoes vao nos campos
# padrao do Mihon, entao o Mihon restaura a
# parte de manga e ignora o anime. O problema:
# o anime so ia nos campos proprios 107-120,
# que o AniZen/Aniyomi nao conhece (o anime
# deles fica nos campos 501/502/505) - la, o
# anime sumia na restauracao.
# Correcao: escrever o anime tambem espelhado
# nos campos 501/502/505, no formato deles.
# Na restauracao aqui, o formato proprio manda:
# se o backup tem anime nos campos proprios, os
# campos espelhados sao ignorados, sem duplicar
# e sem pular as configuracoes. Backup antigo
# so do AniZen continua restaurando como antes.
# Custo: o arquivo fica maior, porque a parte
# de anime vai escrita duas vezes.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if "## INKVERSE pacote 299" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 299 ainda nao aplicado; abortando sem escrever.")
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


# Conversoes pro formato do AniZen/Aniyomi, ao
# lado das conversoes de leitura que ja existem.
MODELO = (
    "app/src/main/java/eu/kanade/tachiyomi/data/"
    "backup/models/BackupAniZen.kt"
)
editar(
    MODELO,
    """fun BackupAniZenStore.toBackupAnimeRepository(): BackupAnimeRepository {
    return BackupAnimeRepository(name = name, indexUrl = indexUrl)
}""",
    """fun BackupAniZenStore.toBackupAnimeRepository(): BackupAnimeRepository {
    return BackupAnimeRepository(name = name, indexUrl = indexUrl)
}

// INKVERSE pacote 300: escrita espelhada no formato
// do AniZen/Aniyomi (campos 501/502/505), pra o
// backup restaurar o anime la tambem. So o que o
// formato deles guarda: pastas, anotacao, assistir
// depois, capa personalizada e posicao exata em
// milissegundos ficam so nos campos proprios.
fun BackupAnime.toBackupAniZenAnime(
    ordemPorNome: Map<String, Long>,
): BackupAniZenAnime {
    return BackupAniZenAnime(
        source = source,
        url = url,
        title = title,
        artist = artist,
        author = author,
        description = description,
        genre = genre
            ?.split(",")
            ?.map { it.trim() }
            ?.filter { it.isNotEmpty() }
            ?: emptyList(),
        status = status.toInt(),
        thumbnailUrl = thumbnailUrl,
        dateAdded = favoriteAt ?: 0,
        episodes = episodes.map { episodio ->
            BackupAniZenEpisode(
                url = episodio.url,
                name = episodio.name,
                scanlator = episodio.scanlator,
                seen = episodio.seen,
                lastSecondSeen = episodio.lastPositionMs
                    .coerceAtLeast(0) / 1000,
                dateUpload = episodio.dateUpload,
                episodeNumber = episodio.episodeNumber.toFloat(),
            )
        },
        categories = categories.mapNotNull { ordemPorNome[it] },
        favorite = favorite,
        history = history?.let { item ->
            listOf(
                BackupAniZenHistory(
                    url = item.episodeUrl,
                    lastRead = item.watchedAt,
                ),
            )
        } ?: emptyList(),
    )
}

fun BackupAnimeCategory.toBackupAniZenCategory(): BackupAniZenCategory {
    return BackupAniZenCategory(name = name, order = order, flags = flags)
}

fun BackupAnimeRepository.toBackupAniZenStore(): BackupAniZenStore {
    return BackupAniZenStore(indexUrl = indexUrl, name = name)
}""",
    "fun BackupAnime.toBackupAniZenAnime(",
)

# Criador: escreve os campos espelhados junto.
CRIADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/data/"
    "backup/create/BackupCreator.kt"
)
editar(
    CRIADOR,
    "import eu.kanade.tachiyomi.data.backup.models.BackupSourcePreferences\n",
    "import eu.kanade.tachiyomi.data.backup.models.BackupSourcePreferences\n"
    "import eu.kanade.tachiyomi.data.backup.models.toBackupAniZenAnime\n"
    "import eu.kanade.tachiyomi.data.backup.models.toBackupAniZenCategory\n"
    "import eu.kanade.tachiyomi.data.backup.models.toBackupAniZenStore\n",
    "models.toBackupAniZenAnime",
)
editar(
    CRIADOR,
    "                    writer.writeMetadata(\n",
    "                    // INKVERSE pacote 300: ordem das\n"
    "                    // categorias pelo nome, pro espelho\n"
    "                    // no formato do AniZen/Aniyomi.\n"
    "                    val ordemPorNome = anime.categorias\n"
    "                        .associate { it.name to it.order }\n"
    "                    writer.writeMetadata(\n",
    "val ordemPorNome = anime.categorias",
)
editar(
    CRIADOR,
    """                            backupAnimeSourcePrivatePreferences =
                            anime.preferenciasFontesPrivadas,
                        ),""",
    """                            backupAnimeSourcePrivatePreferences =
                            anime.preferenciasFontesPrivadas,
                            // INKVERSE pacote 300: espelho do
                            // anime nos campos do AniZen/
                            // Aniyomi (501/502/505), pra
                            // restaurar la tambem.
                            backupAniZenAnime = anime.animes.map {
                                it.toBackupAniZenAnime(ordemPorNome)
                            },
                            backupAniZenCategories = anime.categorias.map {
                                it.toBackupAniZenCategory()
                            },
                            backupAniZenStores = anime.repositorios.map {
                                it.toBackupAniZenStore()
                            },
                        ),""",
    "backupAniZenAnime = anime.animes.map {",
)

# Restaurador: formato proprio manda. Com anime
# nos campos proprios, o espelho e ignorado (sem
# duplicar) e as configuracoes nao sao puladas.
RESTAURADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/data/"
    "backup/restore/BackupRestorer.kt"
)
editar(
    RESTAURADOR,
    """        if (options.anime) {
            restoreAmount += backup.backupAnime.size + backup.backupAniZenAnime.size
        }""",
    """        if (options.anime) {
            // INKVERSE pacote 300: com anime nos campos
            // proprios, o espelho AniZen nao conta.
            restoreAmount += if (backup.backupAnime.isNotEmpty()) {
                backup.backupAnime.size
            } else {
                backup.backupAniZenAnime.size
            }
        }""",
    "o espelho AniZen nao conta",
)
editar(
    RESTAURADOR,
    "            if (options.appSettings && backup.backupAniZenAnime.isEmpty()) {",
    "            if (options.appSettings &&\n"
    "                (backup.backupAniZenAnime.isEmpty() ||\n"
    "                    backup.backupAnime.isNotEmpty())\n"
    "            ) {",
    "options.appSettings &&\n                (backup.backupAniZenAnime.isEmpty()",
)
editar(
    RESTAURADOR,
    "            if (options.sourceSettings && backup.backupAniZenAnime.isEmpty()) {",
    "            if (options.sourceSettings &&\n"
    "                (backup.backupAniZenAnime.isEmpty() ||\n"
    "                    backup.backupAnime.isNotEmpty())\n"
    "            ) {",
    "options.sourceSettings &&\n                (backup.backupAniZenAnime.isEmpty()",
)
editar(
    RESTAURADOR,
    """            val categoriasAniZen = backup.backupAniZenCategories
                .filter { it.name.isNotBlank() }""",
    """            // INKVERSE pacote 300: formato proprio manda;
            // o espelho so vale em backup so do AniZen.
            val espelhoAniZen = backup.backupAnime.isEmpty()
            val categoriasAniZen = if (espelhoAniZen) {
                backup.backupAniZenCategories
                    .filter { it.name.isNotBlank() }
            } else {
                emptyList()
            }
            val animesAniZen = if (espelhoAniZen) {
                backup.backupAniZenAnime
            } else {
                emptyList()
            }
            val lojasAniZen = if (espelhoAniZen) {
                backup.backupAniZenStores
            } else {
                emptyList()
            }""",
    "val espelhoAniZen = backup.backupAnime.isEmpty()",
)
editar(
    RESTAURADOR,
    """                backup.backupAnime + backup.backupAniZenAnime.map {
                    it.toBackupAnime(nomePorOrdemAniZen)
                },
                backup.backupAnimeRepositories +
                    backup.backupAniZenStores.map { it.toBackupAnimeRepository() },""",
    """                backup.backupAnime + animesAniZen.map {
                    it.toBackupAnime(nomePorOrdemAniZen)
                },
                backup.backupAnimeRepositories +
                    lojasAniZen.map { it.toBackupAnimeRepository() },""",
    "backup.backupAnime + animesAniZen.map {",
)
editar(
    RESTAURADOR,
    "        restoreProgress += backup.backupAnime.size + backup.backupAniZenAnime.size",
    "        restoreProgress += if (backup.backupAnime.isNotEmpty()) {\n"
    "            backup.backupAnime.size\n"
    "        } else {\n"
    "            backup.backupAniZenAnime.size\n"
    "        }",
    "restoreProgress += if (backup.backupAnime.isNotEmpty()) {",
)

# Doc, CHANGELOG e NOVIDADES.
doc = raiz / "docs/architecture/INKVERSE-BACKUP-COMPAT-ANIZEN-300.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Backup compativel com Mihon e AniZen (pacote 300)\n\n"
        "Pergunta do Jefferson: o arquivo de backup funciona\n"
        "em outro app, tipo Mihon e AniZen?\n\n"
        "Formato: o mesmo .tachibk (protobuf com gzip).\n"
        "Manga, categorias de manga, fontes, lojas de\n"
        "extensoes e configuracoes vao nos campos padrao\n"
        "do Mihon (1, 2, 101, 104, 105, 106): o Mihon\n"
        "restaura a parte de manga e ignora os campos de\n"
        "anime que nao conhece. Configuracao propria do\n"
        "INKVERSE em chave desconhecida e ignorada la.\n\n"
        "O anime ia so nos campos proprios 107-120. O\n"
        "AniZen/Aniyomi guarda anime nos campos 501\n"
        "(animes), 502 (categorias), 503 (fontes) e 505\n"
        "(lojas): restaurando la, o anime sumia.\n\n"
        "Entrou: escrita espelhada do anime nos campos\n"
        "501/502/505, no formato deles (episodios vistos,\n"
        "posicao em segundos, historico, categorias pela\n"
        "ordem, lojas cadastradas). Na restauracao aqui,\n"
        "o formato proprio manda: com anime nos campos\n"
        "proprios, o espelho e ignorado, sem duplicar e\n"
        "sem pular configuracoes. Backup antigo so do\n"
        "AniZen continua restaurando como antes.\n\n"
        "O que nao vai no espelho (so nos campos\n"
        "proprios): pastas, anotacao, assistir depois,\n"
        "capa personalizada, trackers de anime, fila de\n"
        "downloads, buscas salvas, fontes fixadas/\n"
        "desativadas e preferencias de anime/player.\n"
        "Fontes de anime (campo 503) tambem nao vao:\n"
        "sem elas, o outro app restaura o anime e so nao\n"
        "sabe o nome da fonte nao instalada. Custo: o\n"
        "arquivo fica maior, anime escrito duas vezes.\n\n"
        "Antes de restaurar em outro app: instalar as\n"
        "mesmas extensoes e cadastrar as mesmas lojas la\n"
        "(o backup leva a lista de lojas, nao as\n"
        "extensoes); login de tracker nao vai em backup\n"
        "nenhum; segredo so com configuracoes privadas\n"
        "ligado, e mesmo assim so o INKVERSE le.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 300" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 300\n"
        "- Pergunta do Jefferson: o backup funciona no\n"
        "  Mihon e no AniZen? Manga ja ia nos campos\n"
        "  padrao e restaura no Mihon; o anime so ia\n"
        "  nos campos proprios e sumia no AniZen.\n"
        "  Agora o anime tambem e escrito espelhado\n"
        "  nos campos 501/502/505 do AniZen/Aniyomi.\n"
        "  Restaurando aqui, o formato proprio manda\n"
        "  e o espelho e ignorado, sem duplicar.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "- O backup agora restaura os animes tambem no AniZen e no Aniyomi."
if guarda not in texto:
    novidades.write_text(
        texto.rstrip() + "\n\n" + guarda + "\n"
        "  Os mangas ja restauravam no Mihon; agora o\n"
        "  mesmo arquivo leva os animes no formato que\n"
        "  esses apps leem. O arquivo fica um pouco maior.\n"
        "- Backups now restore anime in AniZen and Aniyomi too.\n"
        "  Manga already restored in Mihon; the same file\n"
        "  now carries anime in the format those apps read.\n"
        "  The file gets a bit larger.\n",
        encoding="utf-8",
    )

print("Pacote 300 aplicado.")
