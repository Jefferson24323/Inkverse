#!/usr/bin/env python3
# INKVERSE - pacote auditoria 15: ler backup do AniZen/Aniyomi (.tachibk).
# O formato de anime deles usa campos proprios no protobuf (501 anime,
# 503 fontes de anime, 505 lojas de extensoes de anime), espelhando o
# modelo de manga. Sem este pacote o INKVERSE ignorava a parte de anime
# e ainda importava as preferencias do outro app. Agora: biblioteca,
# episodios (assistido/posicao), historico e repositorios de anime sao
# importados pela opcao "Animes" da tela de restauracao, sem duplicar
# e sem apagar o que ja esta no aparelho. Preferencias e configuracoes
# de fonte do AniZen NAO sao importadas (podem quebrar o INKVERSE);
# categorias de anime e tracking tambem ficam de fora (o INKVERSE nao
# tem categorias de anime). Backup proprio e backup antigo so de manga
# continuam restaurando como antes.
# Modelo adaptado do formato publico AniZen/Aniyomi (Apache 2.0).
# Idempotente e de estado parcialmente aplicado.
import pathlib

R = pathlib.Path.cwd()


def w(p, s):
    destino = R / p
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() and destino.read_text() == s:
        print("ja aplicado:", p)
        return
    destino.write_text(s)
    print("aplicado:", p)


def rep(p, a, b):
    destino = R / p
    t = destino.read_text()
    if b in t:
        print("ja aplicado:", p)
        return
    if a not in t:
        print("AVISO trecho nao encontrado em", p)
        return
    destino.write_text(t.replace(a, b, 1))
    print("aplicado:", p)


w(
    'app/src/main/java/eu/kanade/tachiyomi/data/backup/models/BackupAniZen.kt',
    '''package eu.kanade.tachiyomi.data.backup.models

import kotlinx.serialization.Serializable
import kotlinx.serialization.protobuf.ProtoNumber

// INKVERSE: leitura de backup do AniZen/Aniyomi (.tachibk). O anime
// deles fica nos campos 501/503/505 do Backup, espelhando o modelo de
// manga (fonte, url, titulo, episodios no 16, favorito no 100,
// historico no 104). Formato publico AniZen/Aniyomi (Apache 2.0);
// aqui so declaramos o que o INKVERSE importa. Categorias de anime,
// tracking e preferencias do outro app ficam de fora de proposito.

@Serializable
class BackupAniZenAnime(
    @ProtoNumber(1) var source: Long,
    @ProtoNumber(2) var url: String,
    @ProtoNumber(3) var title: String = "",
    @ProtoNumber(4) var artist: String? = null,
    @ProtoNumber(5) var author: String? = null,
    @ProtoNumber(6) var description: String? = null,
    @ProtoNumber(7) var genre: List<String> = emptyList(),
    @ProtoNumber(8) var status: Int = 0,
    @ProtoNumber(9) var thumbnailUrl: String? = null,
    @ProtoNumber(13) var dateAdded: Long = 0,
    @ProtoNumber(16) var episodes: List<BackupAniZenEpisode> = emptyList(),
    @ProtoNumber(100) var favorite: Boolean = true,
    @ProtoNumber(104) var history: List<BackupAniZenHistory> = emptyList(),
)

@Serializable
class BackupAniZenEpisode(
    @ProtoNumber(1) var url: String,
    @ProtoNumber(2) var name: String = "",
    @ProtoNumber(3) var scanlator: String? = null,
    @ProtoNumber(4) var seen: Boolean = false,
    @ProtoNumber(6) var lastSecondSeen: Long = 0,
    @ProtoNumber(8) var dateUpload: Long = 0,
    @ProtoNumber(9) var episodeNumber: Float = 0F,
)

@Serializable
class BackupAniZenHistory(
    @ProtoNumber(1) var url: String,
    @ProtoNumber(2) var lastRead: Long = 0,
)

@Serializable
class BackupAniZenSource(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var sourceId: Long = 0,
)

@Serializable
class BackupAniZenStore(
    @ProtoNumber(1) var indexUrl: String = "",
    @ProtoNumber(2) var name: String = "",
)

fun BackupAniZenAnime.toBackupAnime(): BackupAnime {
    val historico = history.maxByOrNull { it.lastRead }
    val posicaoHistorico = historico?.let { item ->
        episodes.firstOrNull { it.url == item.url }?.lastSecondSeen ?: 0
    } ?: 0
    return BackupAnime(
        source = source,
        url = url,
        title = title,
        thumbnailUrl = thumbnailUrl,
        author = author,
        artist = artist,
        description = description,
        genre = genre.joinToString(", ").ifBlank { null },
        status = status.toLong(),
        favorite = favorite,
        favoriteAt = dateAdded.takeIf { it > 0 },
        initialized = description != null,
        episodes = episodes.map { episodio ->
            BackupAnimeEpisode(
                url = episodio.url,
                name = episodio.name,
                episodeNumber = episodio.episodeNumber.toDouble(),
                scanlator = episodio.scanlator,
                dateUpload = episodio.dateUpload,
                seen = episodio.seen,
                // No AniZen a posicao salva e em segundos.
                lastPositionMs = episodio.lastSecondSeen.coerceAtLeast(0) * 1000,
            )
        },
        history = historico?.let { item ->
            BackupAnimeHistory(
                episodeUrl = item.url,
                positionMs = posicaoHistorico.coerceAtLeast(0) * 1000,
                watchedAt = item.lastRead,
            )
        },
    )
}

fun BackupAniZenStore.toBackupAnimeRepository(): BackupAnimeRepository {
    return BackupAnimeRepository(name = name, indexUrl = indexUrl)
}
''',
)

rep(
    'app/src/main/java/eu/kanade/tachiyomi/data/backup/models/Backup.kt',
    '''    @ProtoNumber(109) var backupAnimePinnedSources: List<String> = emptyList(),
)''',
    '''    @ProtoNumber(109) var backupAnimePinnedSources: List<String> = emptyList(),
    // INKVERSE: backup do AniZen/Aniyomi (so leitura; nunca escrevemos
    // nestes campos). Backup proprio nao os tem e restaura como antes.
    @ProtoNumber(501) var backupAniZenAnime: List<BackupAniZenAnime> = emptyList(),
    @ProtoNumber(503) var backupAniZenSources: List<BackupAniZenSource> = emptyList(),
    @ProtoNumber(505) var backupAniZenStores: List<BackupAniZenStore> = emptyList(),
)''',
)

RESTORER = 'app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/BackupRestorer.kt'

rep(
    RESTORER,
    'import eu.kanade.tachiyomi.data.backup.models.BackupSourcePreferences\n',
    'import eu.kanade.tachiyomi.data.backup.models.BackupSourcePreferences\n'
    'import eu.kanade.tachiyomi.data.backup.models.toBackupAnime\n'
    'import eu.kanade.tachiyomi.data.backup.models.toBackupAnimeRepository\n',
)

rep(
    RESTORER,
    '''        if (options.anime) {
            restoreAmount += backup.backupAnime.size
        }''',
    '''        if (options.anime) {
            restoreAmount += backup.backupAnime.size + backup.backupAniZenAnime.size
        }''',
)

# Preferencias do AniZen/Aniyomi nao entram: chave e valor de outro app
# podem quebrar configuracao do INKVERSE. So o anime e importado.
rep(
    RESTORER,
    '''            if (options.appSettings) {
                restoreAppPreferences(''',
    '''            if (options.appSettings && backup.backupAniZenAnime.isEmpty()) {
                restoreAppPreferences(''',
)
rep(
    RESTORER,
    '''            if (options.sourceSettings) {
                restoreSourcePreferences(backup.backupSourcePreferences)
            }''',
    '''            if (options.sourceSettings && backup.backupAniZenAnime.isEmpty()) {
                restoreSourcePreferences(backup.backupSourcePreferences)
            }''',
)

rep(
    RESTORER,
    '''            animeRestorer(
                backup.backupAnime,
                backup.backupAnimeRepositories,
                backup.backupAnimePinnedSources,
            )''',
    '''            animeRestorer(
                backup.backupAnime + backup.backupAniZenAnime.map { it.toBackupAnime() },
                backup.backupAnimeRepositories +
                    backup.backupAniZenStores.map { it.toBackupAnimeRepository() },
                backup.backupAnimePinnedSources,
            )''',
)

rep(
    RESTORER,
    '        restoreProgress += backup.backupAnime.size\n',
    '        restoreProgress += backup.backupAnime.size + backup.backupAniZenAnime.size\n',
)

print("pacote auditoria 15 (backup do AniZen) aplicado")
