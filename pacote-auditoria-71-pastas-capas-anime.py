#!/usr/bin/env python3
# INKVERSE - auditoria 71: pastas na biblioteca de
# animes e capas personalizadas de anime.
# Pastas: tabelas proprias (anime_folder/anime_folders,
# migracao 26), no mesmo padrao das categorias do
# pacote 25, sem tocar em nenhuma tabela de manga.
# Na biblioteca, linha de pastas abaixo das categorias,
# filtro combinado, menu "Editar pastas" e segurar na
# capa/linha agora pergunta Categorias ou Pastas.
# Nos detalhes, menu ganha "Pastas" e "Trocar capa".
# Capa personalizada: coluna custom_thumbnail_url na
# tabela anime; vale na biblioteca, historico,
# atualizacoes, detalhes (cabecalho e capa ampliada),
# busca global, Feed e tela da fonte. A capa da fonte
# (thumbnail_url) nao e sobrescrita: voltar a original
# e so apagar a personalizada. Trocar capa aceita foto
# da galeria (copiada pra dentro do app, fica so neste
# aparelho e NAO vai no backup) ou link http/https
# (esse vai no backup, junto com as pastas).
# Construido sobre o main com 11-70 aplicados: subir
# SO DEPOIS do 70.
# Idempotente e de estado parcialmente aplicado:
# valida todas as ancoras antes de escrever.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
if not (RAIZ / "app").exists():
    RAIZ = pathlib.Path.cwd()

ANIME_SQ = "data/src/main/sqldelight/tachiyomi/data/anime.sq"
BANCO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBanco.kt"
)
BIBLIOTECA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBiblioteca.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeDetailsScreen.kt"
)
SELO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeSeloBiblioteca.kt"
)
BUSCA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBuscaGlobal.kt"
)
FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeFeed.kt"
)
FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeSourceScreen.kt"
)
BACKUP_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
    "models/BackupAnime.kt"
)
BACKUP = (
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
    "models/Backup.kt"
)
CRIADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
    "create/creators/AnimeBackupCreator.kt"
)
BACKUP_CREATOR = (
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
    "create/BackupCreator.kt"
)
RESTAURADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
    "restore/restorers/AnimeRestorer.kt"
)
BACKUP_RESTORER = (
    "app/src/main/java/eu/kanade/tachiyomi/data/backup/"
    "restore/BackupRestorer.kt"
)

EDICOES = [
    (
        ANIME_SQ,
        "coluna da capa personalizada",
        r"""    initialized INTEGER NOT NULL DEFAULT 0,
    UNIQUE(source_id, url)
);
""",
        r"""    initialized INTEGER NOT NULL DEFAULT 0,
    custom_thumbnail_url TEXT,
    UNIQUE(source_id, url)
);
""",
    ),
    (
        ANIME_SQ,
        "tabelas das pastas de anime",
        r"""CREATE INDEX anime_categories_anime_id_index
ON anime_categories(anime_id);
""",
        r"""CREATE INDEX anime_categories_anime_id_index
ON anime_categories(anime_id);

-- INKVERSE pacote 71: pastas de anime (migracao 26.sqm),
-- no mesmo padrao das categorias: pasta e um agrupamento
-- a mais, sem misturar com categoria nem com manga.
CREATE TABLE anime_folder(
    id INTEGER NOT NULL PRIMARY KEY,
    name TEXT NOT NULL,
    sort_order INTEGER NOT NULL UNIQUE,
    flags INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE anime_folders(
    anime_id INTEGER NOT NULL,
    folder_id INTEGER NOT NULL,
    UNIQUE(anime_id, folder_id),
    FOREIGN KEY(folder_id) REFERENCES anime_folder (id)
    ON DELETE CASCADE,
    FOREIGN KEY(anime_id) REFERENCES anime (id)
    ON DELETE CASCADE
);

CREATE INDEX anime_folders_folder_id_index
ON anime_folders(folder_id);

CREATE INDEX anime_folders_anime_id_index
ON anime_folders(anime_id);
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada nos detalhes salvos",
        r"""getAnimeSavedBySourceAndUrl:
SELECT
    id, title, thumbnail_url, author, artist,
""",
        r"""getAnimeSavedBySourceAndUrl:
SELECT
    id, title,
    coalesce(custom_thumbnail_url, thumbnail_url) AS thumbnail_url,
    author, artist,
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada na biblioteca",
        r"""getAnimeLibrary:
SELECT
    a.id, a.source_id, a.url, a.title, a.thumbnail_url, a.status,
""",
        r"""getAnimeLibrary:
SELECT
    a.id, a.source_id, a.url, a.title,
    coalesce(a.custom_thumbnail_url, a.thumbnail_url) AS thumbnail_url,
    a.status,
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada na biblioteca simples",
        r"""getAnimeLibrarySimple:
SELECT
    id, source_id, url, title, thumbnail_url, status,
    favorite_at, last_update
FROM anime
WHERE favorite = 1
""",
        r"""getAnimeLibrarySimple:
SELECT
    id, source_id, url, title,
    coalesce(custom_thumbnail_url, thumbnail_url) AS thumbnail_url,
    status, favorite_at, last_update
FROM anime
WHERE favorite = 1
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada na biblioteca da fonte",
        r"""getAnimeLibraryBySource:
SELECT
    id, source_id, url, title, thumbnail_url, status,
    favorite_at, last_update
FROM anime
WHERE favorite = 1 AND source_id = :sourceId
""",
        r"""getAnimeLibraryBySource:
SELECT
    id, source_id, url, title,
    coalesce(custom_thumbnail_url, thumbnail_url) AS thumbnail_url,
    status, favorite_at, last_update
FROM anime
WHERE favorite = 1 AND source_id = :sourceId
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada no historico",
        r"""getAnimeHistory:
SELECT
    a.id, a.source_id, a.url, a.title, a.thumbnail_url,
""",
        r"""getAnimeHistory:
SELECT
    a.id, a.source_id, a.url, a.title,
    coalesce(a.custom_thumbnail_url, a.thumbnail_url) AS thumbnail_url,
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada no backup",
        r"""    description, genre, status, favorite, favorite_at, last_update,
    initialized
FROM anime
ORDER BY id;
""",
        r"""    description, genre, status, favorite, favorite_at, last_update,
    initialized, custom_thumbnail_url
FROM anime
ORDER BY id;
""",
    ),
    (
        ANIME_SQ,
        "consultas das pastas e da capa personalizada",
        r"""getAllAnimeCategoryLinksForBackup:
SELECT anime_id, category_id
FROM anime_categories;
""",
        r"""getAllAnimeCategoryLinksForBackup:
SELECT anime_id, category_id
FROM anime_categories;

-- INKVERSE pacote 71: pastas de anime, espelhando as
-- consultas de categoria.
getAnimeFolders:
SELECT
    f.id, f.name, f.sort_order, f.flags, count(a.id) AS total
FROM anime_folder f
LEFT JOIN anime_folders af ON af.folder_id = f.id
LEFT JOIN anime a ON a.id = af.anime_id AND a.favorite = 1
GROUP BY f.id
ORDER BY f.sort_order;

insertAnimeFolder:
-- Posicao tirada dentro do insert, igual a categoria.
INSERT INTO anime_folder(name, sort_order, flags)
SELECT :name, coalesce(max(sort_order), -1) + 1, :flags
FROM anime_folder;

renameAnimeFolder:
UPDATE anime_folder
SET name = :name
WHERE id = :id;

deleteAnimeFolder:
DELETE FROM anime_folder
WHERE id = :id;

updateAnimeFolderOrder:
UPDATE anime_folder
SET sort_order = :sortOrder
WHERE id = :id;

getFolderIdsForAnime:
SELECT folder_id
FROM anime_folders
WHERE anime_id = :animeId;

getAnimeFolderAssignments:
SELECT af.anime_id, af.folder_id
FROM anime_folders af
JOIN anime a ON a.id = af.anime_id
WHERE a.favorite = 1;

insertAnimeFolderLink:
INSERT INTO anime_folders(anime_id, folder_id)
VALUES (:animeId, :folderId)
ON CONFLICT(anime_id, folder_id) DO NOTHING;

deleteAnimeFolderLinks:
DELETE FROM anime_folders
WHERE anime_id = :animeId;

getAllAnimeFoldersForBackup:
SELECT id, name, sort_order, flags
FROM anime_folder
ORDER BY sort_order;

getAllAnimeFolderLinksForBackup:
SELECT anime_id, folder_id
FROM anime_folders;

-- INKVERSE pacote 71: capa personalizada. Null volta
-- pra capa original da fonte.
setAnimeCustomCover:
UPDATE anime
SET custom_thumbnail_url = :customThumbnailUrl
WHERE id = :id;

getAnimeCustomCover:
SELECT custom_thumbnail_url
FROM anime
WHERE source_id = :sourceId AND url = :url;
""",
    ),
    (
        ANIME_SQ,
        "capa personalizada nas atualizacoes",
        r"""getAnimeEpisodeUpdates:
SELECT
    a.id, a.source_id, a.url, a.title, a.thumbnail_url,
""",
        r"""getAnimeEpisodeUpdates:
SELECT
    a.id, a.source_id, a.url, a.title,
    coalesce(a.custom_thumbnail_url, a.thumbnail_url) AS thumbnail_url,
""",
    ),
    (
        BANCO,
        "classe da pasta de anime",
        r"""data class CategoriaAnime(
    val id: Long,
    val nome: String,
    val ordem: Long,
    val total: Long,
)
""",
        r"""data class CategoriaAnime(
    val id: Long,
    val nome: String,
    val ordem: Long,
    val total: Long,
)

// INKVERSE pacote 71: pasta da biblioteca de animes.
data class PastaAnime(
    val id: Long,
    val nome: String,
    val ordem: Long,
    val total: Long,
)
""",
    ),
    (
        BANCO,
        "funcoes de pastas e capa personalizada",
        r"""    /**
     * Salva na biblioteca ja atribuindo as categorias escolhidas
""",
        r"""    // INKVERSE pacote 71: pastas de anime, espelhando
    // as funcoes de categoria acima.

    /** Pastas na ordem do usuario, com a contagem da aba. */
    suspend fun pastas(context: Context): List<PastaAnime> {
        return banco(context).animeQueries.getAnimeFolders {
                id,
                nome,
                ordem,
                flags,
                total,
            ->
            PastaAnime(
                id = id,
                nome = nome,
                ordem = ordem,
                total = total,
            )
        }.awaitAsList()
    }

    /** Cria se o nome estiver livre; devolve se criou. */
    suspend fun criarPasta(context: Context, nome: String): Boolean {
        val limpo = nome.trim()
        if (limpo.isEmpty()) return false
        val existe = pastas(context).any {
            it.nome.equals(limpo, ignoreCase = true)
        }
        if (existe) return false
        banco(context).animeQueries.insertAnimeFolder(
            name = limpo,
            flags = 0L,
        )
        return true
    }

    suspend fun renomearPasta(
        context: Context,
        pastaId: Long,
        nome: String,
    ): Boolean {
        val limpo = nome.trim()
        if (limpo.isEmpty()) return false
        val existe = pastas(context).any {
            it.id != pastaId && it.nome.equals(limpo, ignoreCase = true)
        }
        if (existe) return false
        banco(context).animeQueries.renameAnimeFolder(
            name = limpo,
            id = pastaId,
        )
        return true
    }

    /** Exclui a pasta; os animes dela nao sao apagados. */
    suspend fun excluirPasta(context: Context, pastaId: Long) {
        banco(context).animeQueries.deleteAnimeFolder(pastaId)
    }

    /**
     * Grava a nova ordem das pastas. Duas passadas (negativo,
     * depois final) porque a posicao e unica no banco.
     */
    suspend fun reordenarPastas(
        context: Context,
        idsNaOrdem: List<Long>,
    ) {
        val queries = banco(context).animeQueries
        idsNaOrdem.forEachIndexed { indice, id ->
            queries.updateAnimeFolderOrder(
                sortOrder = -(indice + 1).toLong(),
                id = id,
            )
        }
        idsNaOrdem.forEachIndexed { indice, id ->
            queries.updateAnimeFolderOrder(
                sortOrder = indice.toLong(),
                id = id,
            )
        }
    }

    suspend fun pastasDoAnime(
        context: Context,
        animeId: Long,
    ): Set<Long> {
        if (animeId < 0) return emptySet()
        return banco(context).animeQueries
            .getFolderIdsForAnime(animeId)
            .awaitAsList()
            .toSet()
    }

    /** Define exatamente as pastas do anime (dialogo). */
    suspend fun definirPastas(
        context: Context,
        animeId: Long,
        pastaIds: Set<Long>,
    ) {
        if (animeId < 0) return
        val queries = banco(context).animeQueries
        queries.deleteAnimeFolderLinks(animeId)
        pastaIds.forEach { pastaId ->
            queries.insertAnimeFolderLink(animeId, pastaId)
        }
    }

    /**
     * Atribuicoes de pastas da biblioteca numa consulta so
     * (so ids), pra filtrar em memoria sem consulta por capa.
     */
    suspend fun atribuicoesPastas(
        context: Context,
    ): Map<Long, Set<Long>> {
        return banco(context).animeQueries
            .getAnimeFolderAssignments()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.folder_id })
            .mapValues { it.value.toSet() }
    }

    /**
     * Capa personalizada do anime, se houver. Consulta leve
     * pelo indice unico (fonte, url), fora da thread
     * principal: a busca/Feed/fonte chama por capa.
     */
    suspend fun capaPersonalizada(
        context: Context,
        fonteId: Long,
        url: String,
    ): String? {
        return withContext(Dispatchers.IO) {
            banco(context).animeQueries
                .getAnimeCustomCover(fonteId, url)
                .awaitAsOneOrNull()
                ?.takeIf { it.isNotBlank() }
        }
    }

    /** Grava a capa personalizada; null volta a original. */
    suspend fun definirCapaPersonalizada(
        context: Context,
        animeId: Long,
        capa: String?,
    ) {
        if (animeId < 0) return
        banco(context).animeQueries.setAnimeCustomCover(
            customThumbnailUrl = capa,
            id = animeId,
        )
    }

    /**
     * Salva na biblioteca ja atribuindo as categorias escolhidas
""",
    ),
    (
        BIBLIOTECA,
        "imports de dialogo da biblioteca",
        r"""import androidx.compose.material3.Button
""",
        r"""import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
""",
    ),
    (
        BIBLIOTECA,
        "import de botao de texto da biblioteca",
        r"""import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
""",
        r"""import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
""",
    ),
    (
        BIBLIOTECA,
        "estado das pastas na biblioteca",
        r"""    var mostrarEditarCategorias by remember { mutableStateOf(false) }
    var animeParaCategorias by remember {
        mutableStateOf<AnimeSalvo?>(null)
    }
""",
        r"""    var mostrarEditarCategorias by remember { mutableStateOf(false) }
    var animeParaCategorias by remember {
        mutableStateOf<AnimeSalvo?>(null)
    }
    // INKVERSE pacote 71: pastas, no mesmo padrao das
    // categorias. Segurar na capa/linha pergunta antes
    // se e Categorias ou Pastas.
    var pastas by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var atribuicoesPastas by remember {
        mutableStateOf<Map<Long, Set<Long>>>(emptyMap())
    }
    var pastaSelecionada by remember {
        mutableStateOf<Long?>(
            context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
                .getLong("bib_pasta", -1L)
                .takeIf { it >= 0 },
        )
    }
    var mostrarEditarPastas by remember { mutableStateOf(false) }
    var animeParaPastas by remember {
        mutableStateOf<AnimeSalvo?>(null)
    }
    var animeParaEscolher by remember {
        mutableStateOf<AnimeSalvo?>(null)
    }
""",
    ),
    (
        BIBLIOTECA,
        "selecionar pasta na biblioteca",
        r"""    fun atualizar(nova: ConfigBibliotecaAnimes) {
""",
        r"""    fun selecionarPasta(pastaId: Long?) {
        pastaSelecionada = pastaId
        context.getSharedPreferences(PREFS_BIBLIOTECA, Context.MODE_PRIVATE)
            .edit()
            .putLong("bib_pasta", pastaId ?: -1L)
            .apply()
    }

    fun atualizar(nova: ConfigBibliotecaAnimes) {
""",
    ),
    (
        BIBLIOTECA,
        "limpar filtros limpa a pasta",
        r"""    fun limparFiltros() {
        busca = ""
        selecionarCategoria(null)
""",
        r"""    fun limparFiltros() {
        busca = ""
        selecionarCategoria(null)
        selecionarPasta(null)
""",
    ),
    (
        BIBLIOTECA,
        "carregar pastas junto das categorias",
        r"""        } catch (e: Exception) {
            // Categoria nao esconde a biblioteca: sem elas a
            // lista continua aparecendo na aba Todas.
        }
    }
""",
        r"""        } catch (e: Exception) {
            // Categoria nao esconde a biblioteca: sem elas a
            // lista continua aparecendo na aba Todas.
        }
        try {
            pastas = AnimeBanco.pastas(context)
            atribuicoesPastas = AnimeBanco.atribuicoesPastas(context)
            // Pasta excluida nao deixa a aba presa numa
            // que sumiu.
            val selecionada = pastaSelecionada
            if (selecionada != null &&
                pastas.none { it.id == selecionada }
            ) {
                selecionarPasta(null)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // Pasta nao esconde a biblioteca: sem elas a
            // lista continua aparecendo.
        }
    }
""",
    ),
    (
        BIBLIOTECA,
        "filtro de pasta na biblioteca",
        r"""        categoriaSelecionada,
        atribuicoes,
        animesBaixados,
    ) {
        var lista = animes
        val categoria = categoriaSelecionada
        if (categoria != null) {
            lista = lista.filter {
                categoria in atribuicoes[it.id].orEmpty()
            }
        }
""",
        r"""        categoriaSelecionada,
        atribuicoes,
        pastaSelecionada,
        atribuicoesPastas,
        animesBaixados,
    ) {
        var lista = animes
        val categoria = categoriaSelecionada
        if (categoria != null) {
            lista = lista.filter {
                categoria in atribuicoes[it.id].orEmpty()
            }
        }
        val pasta = pastaSelecionada
        if (pasta != null) {
            lista = lista.filter {
                pasta in atribuicoesPastas[it.id].orEmpty()
            }
        }
""",
    ),
    (
        BIBLIOTECA,
        "pasta conta como filtro ativo",
        r"""        config.fonteId >= 0 || busca.isNotBlank() ||
        categoriaSelecionada != null
""",
        r"""        config.fonteId >= 0 || busca.isNotBlank() ||
        categoriaSelecionada != null || pastaSelecionada != null
""",
    ),
    (
        BIBLIOTECA,
        "menu editar pastas na biblioteca",
        r"""                    DropdownMenuItem(
                        text = { Text("Editar categorias") },
                        onClick = {
                            menuAberto = false
                            mostrarEditarCategorias = true
                        },
                    )
""",
        r"""                    DropdownMenuItem(
                        text = { Text("Editar categorias") },
                        onClick = {
                            menuAberto = false
                            mostrarEditarCategorias = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text("Editar pastas") },
                        onClick = {
                            menuAberto = false
                            mostrarEditarPastas = true
                        },
                    )
""",
    ),
    (
        BIBLIOTECA,
        "linha de pastas na biblioteca",
        r"""        if (!carregou && erroCarregar == null) {
""",
        r"""        if (pastas.isNotEmpty()) {
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 4.dp),
            ) {
                FilterChip(
                    selected = pastaSelecionada == null,
                    onClick = { selecionarPasta(null) },
                    label = { Text("Todas as pastas") },
                )
                pastas.forEach { pasta ->
                    FilterChip(
                        selected = pastaSelecionada == pasta.id,
                        onClick = { selecionarPasta(pasta.id) },
                        label = {
                            Text("${pasta.nome} (${pasta.total})")
                        },
                    )
                }
            }
        }
        if (!carregou && erroCarregar == null) {
""",
    ),
    (
        BIBLIOTECA,
        "segurar na linha pergunta categorias ou pastas",
        r"""                        LinhaAnimeBiblioteca(
                            anime = anime,
                            seloNaoVistos = config.seloNaoVistos,
                            temBaixado = (anime.fonteId to anime.url) in
                                animesBaixados,
                            onClick = { abrir(anime) },
                            onLongClick = { animeParaCategorias = anime },
                        )
""",
        r"""                        LinhaAnimeBiblioteca(
                            anime = anime,
                            seloNaoVistos = config.seloNaoVistos,
                            temBaixado = (anime.fonteId to anime.url) in
                                animesBaixados,
                            onClick = { abrir(anime) },
                            onLongClick = { animeParaEscolher = anime },
                        )
""",
    ),
    (
        BIBLIOTECA,
        "segurar na capa pergunta categorias ou pastas",
        r"""                        CapaAnimeBiblioteca(
                            anime = anime,
                            config = config,
                            temBaixado = (anime.fonteId to anime.url) in
                                animesBaixados,
                            onClick = { abrir(anime) },
                            onLongClick = { animeParaCategorias = anime },
                        )
""",
        r"""                        CapaAnimeBiblioteca(
                            anime = anime,
                            config = config,
                            temBaixado = (anime.fonteId to anime.url) in
                                animesBaixados,
                            onClick = { abrir(anime) },
                            onLongClick = { animeParaEscolher = anime },
                        )
""",
    ),
    (
        BIBLIOTECA,
        "dialogos de pastas na biblioteca",
        r"""            onFechar = { animeParaCategorias = null },
        )
    }
}

private fun agrupar(
""",
        r"""            onFechar = { animeParaCategorias = null },
        )
    }

    if (mostrarEditarPastas) {
        EditarPastasAnime(
            onMudou = { recarregar++ },
            onFechar = { mostrarEditarPastas = false },
        )
    }

    animeParaEscolher?.let { anime ->
        AlertDialog(
            onDismissRequest = { animeParaEscolher = null },
            title = { Text(anime.titulo) },
            text = {
                Column {
                    TextButton(
                        onClick = {
                            animeParaCategorias = anime
                            animeParaEscolher = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text("Categorias")
                    }
                    TextButton(
                        onClick = {
                            animeParaPastas = anime
                            animeParaEscolher = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text("Pastas")
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { animeParaEscolher = null }) {
                    Text("Cancelar")
                }
            },
        )
    }

    animeParaPastas?.let { anime ->
        DialogoPastasAnime(
            iniciais = atribuicoesPastas[anime.id].orEmpty(),
            onSalvar = { escolhidas ->
                escopo.launch {
                    runCatching {
                        AnimeBanco.definirPastas(
                            context,
                            anime.id,
                            escolhidas,
                        )
                        recarregar++
                    }
                }
            },
            onFechar = { animeParaPastas = null },
        )
    }
}

private fun agrupar(
""",
    ),
    (
        DETALHES,
        "icones de pasta e imagem nos detalhes",
        r"""import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.HourglassEmpty
""",
        r"""import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Folder
import mihon.icons.materialsymbols.rounded.HourglassEmpty
import mihon.icons.materialsymbols.rounded.Image
""",
    ),
    (
        DETALHES,
        "estado de pastas e capa nos detalhes",
        r"""    var categoriasIniciais by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
""",
        r"""    var categoriasIniciais by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    // INKVERSE pacote 71: pastas e capa personalizada.
    var mostrarPastas by remember { mutableStateOf(false) }
    var pastasIniciais by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var mostrarTrocarCapa by remember { mutableStateOf(false) }
    var capaPersonalizada by remember {
        mutableStateOf<String?>(null)
    }
""",
    ),
    (
        DETALHES,
        "abrir pastas e carregar capa nos detalhes",
        r"""                mostrarCategorias = true
            }
        }
    }
    var episodiosSalvos by remember {
""",
        r"""                mostrarCategorias = true
            }
        }
    }

    fun abrirPastas() {
        val atual = anime ?: return
        escopo.launch {
            runCatching {
                val id = AnimeBanco.sincronizar(
                    context,
                    fonteId,
                    atual,
                    emptyList(),
                )
                pastasIniciais = if (id >= 0) {
                    AnimeBanco.pastasDoAnime(context, id)
                } else {
                    emptySet()
                }
                mostrarPastas = true
            }
        }
    }

    // Capa personalizada guardada no banco; sem ela, a
    // tela usa a capa da fonte como antes.
    LaunchedEffect(fonteId, animeUrl) {
        capaPersonalizada = try {
            AnimeBanco.capaPersonalizada(context, fonteId, animeUrl)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }
    var episodiosSalvos by remember {
""",
    ),
    (
        DETALHES,
        "menu pastas e trocar capa nos detalhes",
        r"""                        DropdownMenuItem(
                            text = { Text("Migrar pra outra fonte") },
""",
        r"""                        DropdownMenuItem(
                            text = { Text("Pastas") },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Folder,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                abrirPastas()
                            },
                        )
                        DropdownMenuItem(
                            text = { Text("Trocar capa") },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Image,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                mostrarTrocarCapa = true
                            },
                        )
                        DropdownMenuItem(
                            text = { Text("Migrar pra outra fonte") },
""",
    ),
    (
        DETALHES,
        "dialogos de pastas e capa nos detalhes",
        r"""        if (mostrarMigracao) {
""",
        r"""        if (mostrarPastas) {
            DialogoPastasAnime(
                iniciais = pastasIniciais,
                onSalvar = { escolhidas ->
                    val atual = anime
                    if (atual != null) {
                        escopo.launch {
                            runCatching {
                                val id = AnimeBanco.sincronizar(
                                    context,
                                    fonteId,
                                    atual,
                                    emptyList(),
                                )
                                if (id >= 0) {
                                    AnimeBanco.definirPastas(
                                        context,
                                        id,
                                        escolhidas,
                                    )
                                }
                            }
                        }
                    }
                },
                onFechar = { mostrarPastas = false },
            )
        }

        if (mostrarTrocarCapa) {
            DialogoTrocarCapaAnime(
                capaAtualPersonalizada = capaPersonalizada,
                onEscolher = { escolhida ->
                    val atual = anime
                    if (atual != null) {
                        escopo.launch {
                            runCatching {
                                val id = AnimeBanco.sincronizar(
                                    context,
                                    fonteId,
                                    atual,
                                    emptyList(),
                                )
                                if (id >= 0) {
                                    AnimeBanco.definirCapaPersonalizada(
                                        context,
                                        id,
                                        escolhida,
                                    )
                                    capaPersonalizada = escolhida
                                    context.toast(
                                        if (escolhida == null) {
                                            "Capa original de volta."
                                        } else {
                                            "Capa trocada."
                                        },
                                    )
                                }
                            }
                        }
                    }
                },
                onFechar = { mostrarTrocarCapa = false },
            )
        }

        if (mostrarMigracao) {
""",
    ),
    (
        DETALHES,
        "capa ampliada usa a personalizada",
        r"""                DialogoCapaAnime(
                    anime = atual,
                    onFechar = { mostrarCapa = false },
                )
""",
        r"""                DialogoCapaAnime(
                    anime = atual,
                    capaPersonalizada = capaPersonalizada,
                    onFechar = { mostrarCapa = false },
                )
""",
    ),
    (
        DETALHES,
        "cabecalho recebe a capa personalizada",
        r"""                        CabecalhoAnime(
                            anime = anime,
                            nomeFonte = carregada?.nome
                                ?: "Fonte não instalada",
                            idiomaFonte = carregada?.idioma.orEmpty(),
                            onCapaClick = {
                                if (!anime?.thumbnail_url
                                        .isNullOrBlank()
                                ) {
                                    mostrarCapa = true
                                }
                            },
                        )
""",
        r"""                        CabecalhoAnime(
                            anime = anime,
                            nomeFonte = carregada?.nome
                                ?: "Fonte não instalada",
                            idiomaFonte = carregada?.idioma.orEmpty(),
                            capaPersonalizada = capaPersonalizada,
                            onCapaClick = {
                                if (!capaPersonalizada.isNullOrBlank() ||
                                    !anime?.thumbnail_url
                                        .isNullOrBlank()
                                ) {
                                    mostrarCapa = true
                                }
                            },
                        )
""",
    ),
    (
        DETALHES,
        "cabecalho mostra a capa personalizada",
        r"""private fun CabecalhoAnime(
    anime: SAnime?,
    nomeFonte: String,
    idiomaFonte: String = "",
    onCapaClick: () -> Unit,
) {
    if (anime == null) return
    Box(modifier = Modifier.fillMaxWidth()) {
        val capa = anime.thumbnail_url
""",
        r"""private fun CabecalhoAnime(
    anime: SAnime?,
    nomeFonte: String,
    idiomaFonte: String = "",
    capaPersonalizada: String? = null,
    onCapaClick: () -> Unit,
) {
    if (anime == null) return
    Box(modifier = Modifier.fillMaxWidth()) {
        // A personalizada manda; a da fonte fica guardada
        // no SAnime e no banco, sem ser sobrescrita.
        val capa = capaPersonalizada ?: anime.thumbnail_url
""",
    ),
    (
        DETALHES,
        "dialogo da capa mostra a personalizada",
        r"""private fun DialogoCapaAnime(anime: SAnime, onFechar: () -> Unit) {
    val context = LocalContext.current
""",
        r"""private fun DialogoCapaAnime(
    anime: SAnime,
    capaPersonalizada: String? = null,
    onFechar: () -> Unit,
) {
    val capaExibida = capaPersonalizada ?: anime.thumbnail_url
    val context = LocalContext.current
""",
    ),
    (
        DETALHES,
        "imagem da capa ampliada personalizada",
        r"""            AsyncImage(
                model = anime.thumbnail_url,
                contentDescription = anime.title,
""",
        r"""            AsyncImage(
                model = capaExibida,
                contentDescription = anime.title,
""",
    ),
    (
        DETALHES,
        "compartilhar a capa exibida",
        r"""                                val ok = compartilharCapaAnime(
                                    context,
                                    anime,
                                )
""",
        r"""                                val ok = compartilharCapaAnime(
                                    context,
                                    anime,
                                    capaExibida,
                                )
""",
    ),
    (
        DETALHES,
        "salvar a capa exibida",
        r"""                                val ok = salvarCapaAnime(context, anime)
""",
        r"""                                val ok = salvarCapaAnime(
                                    context,
                                    anime,
                                    capaExibida,
                                )
""",
    ),
    (
        DETALHES,
        "salvar capa recebe a capa exibida",
        r"""private suspend fun salvarCapaAnime(
    context: Context,
    anime: SAnime,
): Boolean {
    val bitmap = bitmapDaCapa(context, anime.thumbnail_url)
""",
        r"""private suspend fun salvarCapaAnime(
    context: Context,
    anime: SAnime,
    capa: String?,
): Boolean {
    val bitmap = bitmapDaCapa(context, capa)
""",
    ),
    (
        DETALHES,
        "compartilhar capa recebe a capa exibida",
        r"""private suspend fun compartilharCapaAnime(
    context: Context,
    anime: SAnime,
): Boolean {
    val bitmap = bitmapDaCapa(context, anime.thumbnail_url)
""",
        r"""private suspend fun compartilharCapaAnime(
    context: Context,
    anime: SAnime,
    capa: String?,
): Boolean {
    val bitmap = bitmapDaCapa(context, capa)
""",
    ),
    (
        SELO,
        "ajudante da capa personalizada",
        r"""    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, versao, retomada) {
        resultado = try {
            AnimeBanco.urlsNaBiblioteca(context, fonteId, urls)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptySet()
        }
    }
    return resultado
}
""",
        r"""    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, versao, retomada) {
        resultado = try {
            AnimeBanco.urlsNaBiblioteca(context, fonteId, urls)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptySet()
        }
    }
    return resultado
}

// INKVERSE pacote 71: capa personalizada pra busca
// global, Feed e tela da fonte, onde a capa vem do
// SAnime e nao do banco. Consulta leve por capa (fonte
// + url); falha ou ausencia devolve null e a tela usa
// a capa da fonte. Voltar dos detalhes recarrega, pra
// capa trocada la aparecer aqui sem reiniciar o app.
@Composable
fun capaPersonalizadaAnime(fonteId: Long, url: String): String? {
    val context = LocalContext.current
    var resultado by remember(fonteId, url) {
        mutableStateOf<String?>(null)
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    LaunchedEffect(fonteId, url, retomada) {
        resultado = try {
            AnimeBanco.capaPersonalizada(context, fonteId, url)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }
    return resultado
}
""",
    ),
    (
        BUSCA,
        "busca global passa a fonte pra capa",
        r"""                        CapaBuscaGlobal(
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
""",
        r"""                        CapaBuscaGlobal(
                            fonteId = fonte.id,
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
""",
    ),
    (
        BUSCA,
        "capa da busca global personalizada",
        r"""private fun CapaBuscaGlobal(
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
""",
        r"""private fun CapaBuscaGlobal(
    fonteId: Long,
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
""",
    ),
    (
        BUSCA,
        "imagem da busca global personalizada",
        r"""        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
""",
        r"""        val capa = capaPersonalizadaAnime(fonteId, anime.url)
            ?: anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
""",
    ),
    (
        FEED,
        "feed passa a fonte pra capa",
        r"""                        CapaFeed(
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
""",
        r"""                        CapaFeed(
                            fonteId = salva.fonteId,
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
""",
    ),
    (
        FEED,
        "capa do feed personalizada",
        r"""private fun CapaFeed(
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
""",
        r"""private fun CapaFeed(
    fonteId: Long,
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
""",
    ),
    (
        FEED,
        "imagem do feed personalizada",
        r"""        val capa = runCatching { anime.thumbnail_url }.getOrNull()
""",
        r"""        val capa = capaPersonalizadaAnime(fonteId, anime.url)
            ?: runCatching { anime.thumbnail_url }.getOrNull()
""",
    ),
    (
        FONTE,
        "grade da fonte passa a fonte pra capa",
        r"""                            ItemAnimeGrade(
                                anime = anime,
                                selecionado = anime.url in selecionados,
""",
        r"""                            ItemAnimeGrade(
                                fonteId = fonteId,
                                anime = anime,
                                selecionado = anime.url in selecionados,
""",
    ),
    (
        FONTE,
        "lista da fonte passa a fonte pra capa",
        r"""                                ItemAnimeLista(
                                    anime = anime,
                                    selecionado = anime.url in selecionados,
""",
        r"""                                ItemAnimeLista(
                                    fonteId = fonteId,
                                    anime = anime,
                                    selecionado = anime.url in selecionados,
""",
    ),
    (
        FONTE,
        "item de grade com capa personalizada",
        r"""private fun ItemAnimeGrade(
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""",
        r"""private fun ItemAnimeGrade(
    fonteId: Long,
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""",
    ),
    (
        FONTE,
        "imagem da grade personalizada",
        r"""        contentAlignment = Alignment.Center,
    ) {
        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
""",
        r"""        contentAlignment = Alignment.Center,
    ) {
        val capa = capaPersonalizadaAnime(fonteId, anime.url)
            ?: anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
""",
    ),
    (
        FONTE,
        "item de lista com capa personalizada",
        r"""private fun ItemAnimeLista(
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""",
        r"""private fun ItemAnimeLista(
    fonteId: Long,
    anime: SAnime,
    selecionado: Boolean,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""",
    ),
    (
        FONTE,
        "imagem da lista personalizada",
        r"""                contentAlignment = Alignment.Center,
            ) {
                val capa = anime.thumbnail_url
""",
        r"""                contentAlignment = Alignment.Center,
            ) {
                val capa = capaPersonalizadaAnime(fonteId, anime.url)
                    ?: anime.thumbnail_url
""",
    ),
    (
        BACKUP_ANIME,
        "capa e pastas no modelo de backup",
        r"""    // INKVERSE pacote 25: nomes das categorias do anime. Nome, e
    // nao id: restaurando em outro aparelho, casa pelo nome.
    @ProtoNumber(16) var categories: List<String> = emptyList(),
)
""",
        r"""    // INKVERSE pacote 25: nomes das categorias do anime. Nome, e
    // nao id: restaurando em outro aparelho, casa pelo nome.
    @ProtoNumber(16) var categories: List<String> = emptyList(),
    // INKVERSE pacote 71: capa personalizada por link e
    // nomes das pastas. Capa da galeria (arquivo local)
    // nao entra: nao existiria no outro aparelho.
    @ProtoNumber(17) var customThumbnailUrl: String? = null,
    @ProtoNumber(18) var folders: List<String> = emptyList(),
)
""",
    ),
    (
        BACKUP_ANIME,
        "classe da pasta no backup",
        r"""@Serializable
class BackupAnimeCategory(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var order: Long = 0,
    @ProtoNumber(3) var flags: Long = 0,
)
""",
        r"""@Serializable
class BackupAnimeCategory(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var order: Long = 0,
    @ProtoNumber(3) var flags: Long = 0,
)

// INKVERSE pacote 71: pasta de anime no backup.
@Serializable
class BackupAnimeFolder(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var order: Long = 0,
    @ProtoNumber(3) var flags: Long = 0,
)
""",
    ),
    (
        BACKUP,
        "pastas no backup geral",
        r"""    @ProtoNumber(111) var backupAnimeCategories: List<BackupAnimeCategory> = emptyList(),
""",
        r"""    @ProtoNumber(111) var backupAnimeCategories: List<BackupAnimeCategory> = emptyList(),
    // INKVERSE pacote 71: pastas de anime (campo novo;
    // backup antigo restaura sem pastas).
    @ProtoNumber(112) var backupAnimeFolders: List<BackupAnimeFolder> = emptyList(),
""",
    ),
    (
        CRIADOR,
        "import da pasta no criador de backup",
        r"""import eu.kanade.tachiyomi.data.backup.models.BackupAnimeEpisode
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeHistory
""",
        r"""import eu.kanade.tachiyomi.data.backup.models.BackupAnimeEpisode
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeFolder
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeHistory
""",
    ),
    (
        CRIADOR,
        "resultado do backup ganha pastas",
        r"""        val categorias: List<BackupAnimeCategory> = emptyList(),
    )
""",
        r"""        val categorias: List<BackupAnimeCategory> = emptyList(),
        val pastas: List<BackupAnimeFolder> = emptyList(),
    )
""",
    ),
    (
        CRIADOR,
        "ler pastas pro backup",
        r"""        val categoriasPorAnime = queries
            .getAllAnimeCategoryLinksForBackup()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.category_id })
""",
        r"""        val categoriasPorAnime = queries
            .getAllAnimeCategoryLinksForBackup()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.category_id })
        val pastasBanco = queries.getAllAnimeFoldersForBackup()
            .awaitAsList()
        val nomePasta = pastasBanco.associate { it.id to it.name }
        val pastasPorAnime = queries
            .getAllAnimeFolderLinksForBackup()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.folder_id })
""",
    ),
    (
        CRIADOR,
        "capa e pastas de cada anime no backup",
        r"""                categories = categoriasPorAnime[anime.id].orEmpty()
                    .mapNotNull { nomeCategoria[it] },
""",
        r"""                categories = categoriasPorAnime[anime.id].orEmpty()
                    .mapNotNull { nomeCategoria[it] },
                // So capa por link vai no backup; capa da
                // galeria e arquivo deste aparelho.
                customThumbnailUrl = anime.custom_thumbnail_url
                    ?.takeIf { it.startsWith("http") },
                folders = pastasPorAnime[anime.id].orEmpty()
                    .mapNotNull { nomePasta[it] },
""",
    ),
    (
        CRIADOR,
        "lista de pastas no backup",
        r"""        val categorias = categoriasBanco.map { categoria ->
            BackupAnimeCategory(
                name = categoria.name,
                order = categoria.sort_order,
                flags = categoria.flags,
            )
        }
        return Resultado(animes, repositorios, fixadas, ultimaFonte, categorias)
""",
        r"""        val categorias = categoriasBanco.map { categoria ->
            BackupAnimeCategory(
                name = categoria.name,
                order = categoria.sort_order,
                flags = categoria.flags,
            )
        }
        val pastas = pastasBanco.map { pasta ->
            BackupAnimeFolder(
                name = pasta.name,
                order = pasta.sort_order,
                flags = pasta.flags,
            )
        }
        return Resultado(
            animes,
            repositorios,
            fixadas,
            ultimaFonte,
            categorias,
            pastas,
        )
""",
    ),
    (
        BACKUP_CREATOR,
        "pastas no arquivo de backup",
        r"""                            backupAnimeCategories = anime.categorias,
""",
        r"""                            backupAnimeCategories = anime.categorias,
                            backupAnimeFolders = anime.pastas,
""",
    ),
    (
        RESTAURADOR,
        "import da pasta no restaurador",
        r"""import eu.kanade.tachiyomi.data.backup.models.BackupAnimeCategory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeRepository
""",
        r"""import eu.kanade.tachiyomi.data.backup.models.BackupAnimeCategory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeFolder
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeRepository
""",
    ),
    (
        RESTAURADOR,
        "restaurador recebe as pastas",
        r"""        categorias: List<BackupAnimeCategory> = emptyList(),
    ) {
        val queries = database.animeQueries
        val idCategoriaPorNome = restaurarCategorias(categorias)
""",
        r"""        categorias: List<BackupAnimeCategory> = emptyList(),
        pastas: List<BackupAnimeFolder> = emptyList(),
    ) {
        val queries = database.animeQueries
        val idCategoriaPorNome = restaurarCategorias(categorias)
        val idPastaPorNome = restaurarPastas(pastas)
""",
    ),
    (
        RESTAURADOR,
        "restaurar pastas e capa de cada anime",
        r"""            for (nome in anime.categories) {
                val categoriaId = idCategoriaPorNome[nome.lowercase()]
                if (categoriaId != null) {
                    queries.insertAnimeCategoryLink(salvo.id, categoriaId)
                }
            }
""",
        r"""            for (nome in anime.categories) {
                val categoriaId = idCategoriaPorNome[nome.lowercase()]
                if (categoriaId != null) {
                    queries.insertAnimeCategoryLink(salvo.id, categoriaId)
                }
            }
            // Pastas somam as que ja estao no aparelho,
            // igual as categorias.
            for (nome in anime.folders) {
                val pastaId = idPastaPorNome[nome.lowercase()]
                if (pastaId != null) {
                    queries.insertAnimeFolderLink(salvo.id, pastaId)
                }
            }
            // Capa personalizada por link volta junto; a
            // da galeria nao vai no backup.
            val capaPersonalizada = anime.customThumbnailUrl
                ?.takeIf { it.startsWith("http") }
            if (capaPersonalizada != null) {
                queries.setAnimeCustomCover(
                    customThumbnailUrl = capaPersonalizada,
                    id = salvo.id,
                )
            }
""",
    ),
    (
        RESTAURADOR,
        "criar pastas do backup que faltam",
        r"""    private fun restaurarUltimaFonte(ultimaFonte: Long?) {
""",
        r"""    /**
     * Cria as pastas do backup que ainda nao existem (casa
     * pelo nome, sem diferenciar maiuscula) na ordem do
     * backup, depois das que ja estao no aparelho. Devolve
     * nome em minuscula -> id, pra atribuir os animes.
     */
    private suspend fun restaurarPastas(
        pastas: List<BackupAnimeFolder>,
    ): Map<String, Long> {
        val queries = database.animeQueries
        val porNome = queries.getAllAnimeFoldersForBackup()
            .awaitAsList()
            .associate { it.name.lowercase() to it.id }
            .toMutableMap()
        for (pasta in pastas.sortedBy { it.order }) {
            val nome = pasta.name.trim()
            if (nome.isEmpty() || nome.lowercase() in porNome) continue
            queries.insertAnimeFolder(name = nome, flags = pasta.flags)
            val criada = queries.getAllAnimeFoldersForBackup()
                .awaitAsList()
                .firstOrNull { it.name.equals(nome, ignoreCase = true) }
            if (criada != null) {
                porNome[nome.lowercase()] = criada.id
            }
        }
        return porNome
    }

    private fun restaurarUltimaFonte(ultimaFonte: Long?) {
""",
    ),
    (
        BACKUP_RESTORER,
        "passar as pastas pro restaurador",
        r"""                backup.backupAnimeCategories + categoriasAniZen.map {
                    it.toBackupAnimeCategory()
                },
            )
""",
        r"""                backup.backupAnimeCategories + categoriasAniZen.map {
                    it.toBackupAnimeCategory()
                },
                backup.backupAnimeFolders,
            )
""",
    ),
]

ARQUIVOS_NOVOS = [
    (
        "data/src/main/sqldelight/tachiyomi/"
        "migrations/26.sqm",
        "migracao das pastas e da capa",
        "anime_folder",
        r"""-- INKVERSE pacote 71: pastas de anime e capa
-- personalizada. Nenhuma tabela de manga e tocada;
-- anime ja salvo continua como esta, sem pasta e com
-- a capa original ate o usuario trocar.

ALTER TABLE anime ADD COLUMN custom_thumbnail_url TEXT;

CREATE TABLE anime_folder(
    id INTEGER NOT NULL PRIMARY KEY,
    name TEXT NOT NULL,
    sort_order INTEGER NOT NULL UNIQUE,
    flags INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE anime_folders(
    anime_id INTEGER NOT NULL,
    folder_id INTEGER NOT NULL,
    UNIQUE(anime_id, folder_id),
    FOREIGN KEY(folder_id) REFERENCES anime_folder (id)
    ON DELETE CASCADE,
    FOREIGN KEY(anime_id) REFERENCES anime (id)
    ON DELETE CASCADE
);

CREATE INDEX anime_folders_folder_id_index
ON anime_folders(folder_id);

CREATE INDEX anime_folders_anime_id_index
ON anime_folders(anime_id);
""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/"
        "ui/browse/anime/AnimePastasCapa.kt",
        "arquivo das pastas e da troca de capa",
        "fun DialogoTrocarCapaAnime",
        r"""package eu.kanade.tachiyomi.ui.browse.anime

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.Image
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import java.io.File

// INKVERSE pacote 71: pastas de anime e troca de capa,
// no mesmo padrao visual das categorias (AnimeCategorias):
// dialogo com checkbox pra atribuir, tela de editar
// (criar, renomear, excluir e reordenar com as setas) e
// dialogo de trocar capa (galeria ou link).

@Composable
private fun CampoNovaPasta(onCriar: (String) -> Unit) {
    var nome by remember { mutableStateOf("") }
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth(),
    ) {
        OutlinedTextField(
            value = nome,
            onValueChange = { nome = it },
            placeholder = { Text("Nova pasta") },
            singleLine = true,
            modifier = Modifier.weight(1f),
        )
        Spacer(Modifier.width(8.dp))
        IconButton(
            onClick = {
                if (nome.isNotBlank()) {
                    onCriar(nome.trim())
                    nome = ""
                }
            },
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Add,
                contentDescription = "Criar pasta",
            )
        }
    }
}

@Composable
fun DialogoPastasAnime(
    iniciais: Set<Long>,
    onSalvar: (Set<Long>) -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var pastas by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var selecionadas by remember(iniciais) { mutableStateOf(iniciais) }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        pastas = runCatching { AnimeBanco.pastas(context) }
            .getOrDefault(emptyList())
    }

    fun criar(nome: String) {
        escopo.launch {
            runCatching {
                if (AnimeBanco.criarPasta(context, nome)) {
                    // Ja entra marcada: quem criou quer usar.
                    val nova = AnimeBanco.pastas(context)
                        .firstOrNull { it.nome.equals(nome, true) }
                    if (nova != null) {
                        selecionadas = selecionadas + nova.id
                    }
                    recarregar++
                } else {
                    context.toast("Já existe uma pasta com esse nome.")
                }
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text("Pastas") },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (pastas.isEmpty()) {
                    Text(
                        text = "Nenhuma pasta ainda. " +
                            "Crie a primeira aqui embaixo.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                pastas.forEach { pasta ->
                    val marcada = pasta.id in selecionadas
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                selecionadas = if (marcada) {
                                    selecionadas - pasta.id
                                } else {
                                    selecionadas + pasta.id
                                }
                            }
                            .padding(vertical = 2.dp),
                    ) {
                        Checkbox(
                            checked = marcada,
                            onCheckedChange = { marcar ->
                                selecionadas = if (marcar) {
                                    selecionadas + pasta.id
                                } else {
                                    selecionadas - pasta.id
                                }
                            },
                        )
                        Text(
                            text = pasta.nome,
                            style = MaterialTheme.typography.bodyLarge,
                        )
                    }
                }
                Spacer(Modifier.height(12.dp))
                CampoNovaPasta(onCriar = { criar(it) })
            }
        },
        confirmButton = {
            TextButton(
                onClick = {
                    onSalvar(selecionadas)
                    onFechar()
                },
            ) {
                Text("Salvar")
            }
        },
        dismissButton = {
            TextButton(onClick = onFechar) {
                Text("Cancelar")
            }
        },
    )
}

@Composable
fun EditarPastasAnime(
    onMudou: () -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var pastas by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var recarregar by remember { mutableIntStateOf(0) }
    var renomear by remember { mutableStateOf<PastaAnime?>(null) }
    var excluir by remember { mutableStateOf<PastaAnime?>(null) }

    LaunchedEffect(recarregar) {
        pastas = runCatching { AnimeBanco.pastas(context) }
            .getOrDefault(emptyList())
    }

    fun atualizar() {
        recarregar++
        onMudou()
    }

    fun mover(indice: Int, direcao: Int) {
        val destino = indice + direcao
        if (destino !in pastas.indices) return
        val ids = pastas.map { it.id }.toMutableList()
        val id = ids.removeAt(indice)
        ids.add(destino, id)
        escopo.launch {
            runCatching {
                AnimeBanco.reordenarPastas(context, ids)
                atualizar()
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text("Editar pastas") },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                if (pastas.isEmpty()) {
                    Text(
                        text = "Nenhuma pasta ainda. " +
                            "Crie a primeira aqui embaixo.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                }
                pastas.forEachIndexed { indice, pasta ->
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(
                            text = pasta.nome +
                                " (${pasta.total})",
                            style = MaterialTheme.typography.bodyLarge,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.weight(1f),
                        )
                        IconButton(
                            onClick = { mover(indice, -1) },
                            enabled = indice > 0,
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded
                                    .KeyboardArrowUp,
                                contentDescription = "Subir",
                            )
                        }
                        IconButton(
                            onClick = { mover(indice, 1) },
                            enabled = indice < pastas.lastIndex,
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded
                                    .KeyboardArrowDown,
                                contentDescription = "Descer",
                            )
                        }
                        IconButton(onClick = { renomear = pasta }) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Edit,
                                contentDescription = "Renomear",
                            )
                        }
                        IconButton(onClick = { excluir = pasta }) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = "Excluir",
                            )
                        }
                    }
                }
                Spacer(Modifier.height(12.dp))
                CampoNovaPasta(
                    onCriar = { nome ->
                        escopo.launch {
                            runCatching {
                                if (AnimeBanco.criarPasta(
                                        context,
                                        nome,
                                    )
                                ) {
                                    atualizar()
                                } else {
                                    context.toast(
                                        "Já existe uma pasta " +
                                            "com esse nome.",
                                    )
                                }
                            }
                        }
                    },
                )
            }
        },
        confirmButton = {
            TextButton(onClick = onFechar) {
                Text("Fechar")
            }
        },
    )

    renomear?.let { pasta ->
        var nome by remember(pasta.id) {
            mutableStateOf(pasta.nome)
        }
        AlertDialog(
            onDismissRequest = { renomear = null },
            title = { Text("Renomear pasta") },
            text = {
                OutlinedTextField(
                    value = nome,
                    onValueChange = { nome = it },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        escopo.launch {
                            runCatching {
                                if (AnimeBanco.renomearPasta(
                                        context,
                                        pasta.id,
                                        nome,
                                    )
                                ) {
                                    atualizar()
                                } else {
                                    context.toast(
                                        "Já existe uma pasta " +
                                            "com esse nome.",
                                    )
                                }
                            }
                        }
                        renomear = null
                    },
                ) {
                    Text("Salvar")
                }
            },
            dismissButton = {
                TextButton(onClick = { renomear = null }) {
                    Text("Cancelar")
                }
            },
        )
    }

    excluir?.let { pasta ->
        AlertDialog(
            onDismissRequest = { excluir = null },
            title = { Text("Excluir pasta") },
            text = {
                Text(
                    "Excluir \"${pasta.nome}\"? Os animes dela " +
                        "continuam na biblioteca, só saem da pasta.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.excluirPasta(
                                    context,
                                    pasta.id,
                                )
                                atualizar()
                            }
                        }
                        excluir = null
                    },
                ) {
                    Text("Excluir")
                }
            },
            dismissButton = {
                TextButton(onClick = { excluir = null }) {
                    Text("Cancelar")
                }
            },
        )
    }
}

@Composable
fun DialogoTrocarCapaAnime(
    capaAtualPersonalizada: String?,
    onEscolher: (String?) -> Unit,
    onFechar: () -> Unit,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var link by remember { mutableStateOf("") }
    var erroLink by remember { mutableStateOf<String?>(null) }
    var copiando by remember { mutableStateOf(false) }

    // A foto escolhida e copiada pra dentro do app, pra
    // capa nao sumir se a foto original for apagada.
    val escolherDaGaleria = rememberLauncherForActivityResult(
        ActivityResultContracts.GetContent(),
    ) { uri ->
        if (uri == null) return@rememberLauncherForActivityResult
        copiando = true
        escopo.launch {
            val copiada = withContext(Dispatchers.IO) {
                runCatching {
                    context.contentResolver.openInputStream(uri)
                        ?.use { entrada ->
                            val pasta = File(
                                context.filesDir,
                                "capas-anime-personalizadas",
                            )
                            pasta.mkdirs()
                            val destino = File(
                                pasta,
                                System.currentTimeMillis()
                                    .toString() + ".jpg",
                            )
                            destino.outputStream().use { saida ->
                                entrada.copyTo(saida)
                            }
                            "file://" + destino.absolutePath
                        }
                }.getOrNull()
            }
            copiando = false
            if (copiada != null) {
                onEscolher(copiada)
                onFechar()
            } else {
                context.toast("Não consegui usar essa imagem.")
            }
        }
    }

    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text("Trocar capa") },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
            ) {
                Text(
                    text = "Escolha uma foto da galeria ou cole " +
                        "o link de uma imagem. A capa da " +
                        "galeria fica só neste aparelho e " +
                        "não vai no backup; a capa por link " +
                        "vai no backup.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(16.dp))
                Button(
                    onClick = { escolherDaGaleria.launch("image/*") },
                    enabled = !copiando,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Image,
                        contentDescription = null,
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        if (copiando) {
                            "Copiando a imagem..."
                        } else {
                            "Escolher da galeria"
                        },
                    )
                }
                Spacer(Modifier.height(16.dp))
                OutlinedTextField(
                    value = link,
                    onValueChange = {
                        link = it
                        erroLink = null
                    },
                    label = { Text("Link da imagem") },
                    placeholder = { Text("https://...") },
                    singleLine = true,
                    isError = erroLink != null,
                    modifier = Modifier.fillMaxWidth(),
                )
                erroLink?.let { erro ->
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = erro,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
                TextButton(
                    onClick = {
                        val limpo = link.trim()
                        if (limpo.startsWith("http://") ||
                            limpo.startsWith("https://")
                        ) {
                            onEscolher(limpo)
                            onFechar()
                        } else {
                            erroLink = "Cole um link que comece " +
                                "com http:// ou https://."
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text("Usar este link")
                }
                if (capaAtualPersonalizada != null) {
                    TextButton(
                        onClick = {
                            onEscolher(null)
                            onFechar()
                        },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text("Voltar à capa original")
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onFechar) {
                Text("Fechar")
            }
        },
    )
}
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
    # Valida e aplica tudo em memoria antes de escrever:
    # se alguma ancora falhar, nenhum arquivo muda.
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
    novos = []
    for arquivo, rotulo, marca, conteudo in ARQUIVOS_NOVOS:
        caminho = RAIZ / arquivo
        if caminho.exists() and marca in caminho.read_text(
            encoding="utf-8",
        ):
            print("ja aplicado: " + rotulo)
        else:
            novos.append((caminho, conteudo))
            print("aplicado: " + rotulo)
    for arquivo, texto in textos.items():
        (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    for caminho, conteudo in novos:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")
    print("Pastas e capas personalizadas de anime (pacote 71).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
