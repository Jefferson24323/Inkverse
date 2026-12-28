# INKVERSE - pacote-auditoria-23-ultima-fonte-dominio
#
# Dois pedidos do Jefferson (2026-12-27 23:59, prints da tela de
# configuracoes de uma fonte com escolha de dominio e da aba
# Fontes):
# 1. "Ultima utilizada" na aba Animes -> Fontes, igual ao lado
#    manga: a fonte de anime aberta por ultimo ganha uma secao
#    no topo da lista (antes das Fixadas), sem sair do lugar dela
#    na lista por idioma. Fica salva entre aberturas do app e
#    entra no backup de anime (campo novo 110; backup antigo
#    restaura como antes, versao antiga ignora o campo).
# 2. "O site da extensao nao pega": trocar o dominio (ou qualquer
#    preferencia) nas configuracoes da fonte de anime nao valia.
#    Causa: a instancia da fonte fica em cache no AnimeFontes pra
#    sempre (so recarrega se o pacote mudar), e muita extensao le
#    o dominio uma vez so, ao nascer. Agora qualquer mudanca de
#    preferencia invalida o cache e a fonte e recriada na proxima
#    abertura (tela da fonte, detalhes, historico), sem reiniciar
#    o app. Vale pra lista, texto e interruptor.
#
# Construido sobre os pacotes 19 a 22; aplicar depois deles, um
# de cada vez. Idempotente: rodar de novo nao duplica nem quebra,
# inclusive de estado parcialmente aplicado.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {
    "loader": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensionLoader.kt",
    "navegar": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt",
    "fonte": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt",
    "detalhes": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt",
    "prefs": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt",
    "backup": "app/src/main/java/eu/kanade/tachiyomi/data/backup/models/Backup.kt",
    "criador": "app/src/main/java/eu/kanade/tachiyomi/data/backup/create/creators/AnimeBackupCreator.kt",
    "backup_criador": "app/src/main/java/eu/kanade/tachiyomi/data/backup/create/BackupCreator.kt",
    "restaurador": "app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/restorers/AnimeRestorer.kt",
    "backup_restaurador": "app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/BackupRestorer.kt",
}

textos = {}
for chave, caminho in ARQUIVOS.items():
    alvo = RAIZ / caminho
    if not alvo.exists():
        print(caminho, "nao encontrado; rode na raiz do repositorio.")
        sys.exit(1)
    textos[chave] = alvo.read_text(encoding="utf-8")

originais = dict(textos)


def trocar(chave, antigo, novo, rotulo):
    if novo in textos[chave]:
        print("ja aplicado:", rotulo)
        return
    if antigo not in textos[chave]:
        print("AVISO: trecho nao encontrado:", rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo, 1)
    print("aplicado:", rotulo)


# --- loader: invalidar cache + ultima fonte utilizada -------------------
trocar(
    "loader",
    """object AnimeFontes {
    private val mutex = Mutex()
    private var carregou = false
    private var chaveCache: String = ""
""",
    """object AnimeFontes {
    private val mutex = Mutex()
    private var carregou = false
    private var chaveCache: String = ""

    // Preferencia de fonte mudou (ex.: dominio/site nas
    // configuracoes da extensao): a instancia em cache leu o
    // valor antigo ao nascer, entao a proxima carga recria as
    // fontes em vez de reusar a instancia velha.
    private var precisaRecarregar = false

    fun invalidar() {
        precisaRecarregar = true
    }
""",
    "loader: invalidar cache das fontes",
)
trocar(
    "loader",
    "                if (carregou && !forcar && chave == chaveCache) return\n",
    "                if (carregou && !forcar && !precisaRecarregar &&\n"
    "                    chave == chaveCache\n"
    "                ) {\n"
    "                    return\n"
    "                }\n",
    "loader: recarrega apos mudanca de preferencia",
)
trocar(
    "loader",
    """                chaveCache = chave
                carregou = true
""",
    """                chaveCache = chave
                carregou = true
                precisaRecarregar = false
""",
    "loader: limpa o pedido de recarga",
)
trocar(
    "loader",
    """    fun fonte(id: Long): FonteAnimeCarregada? = fontes.firstOrNull { it.id == id }
""",
    """    fun fonte(id: Long): FonteAnimeCarregada? = fontes.firstOrNull { it.id == id }

    // Ultima fonte de anime utilizada (igual ao manga): fica
    // salva no mesmo arquivo de preferencias da area de animes
    // e entra no backup junto das fixadas.
    fun registrarUltimaFonte(context: Context, fonteId: Long) {
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putLong(CHAVE_ULTIMA_FONTE, fonteId)
            .apply()
    }

    fun ultimaFonte(context: Context): Long? {
        val id = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getLong(CHAVE_ULTIMA_FONTE, -1L)
        return id.takeIf { it != -1L }
    }

    const val PREFS_ANIME = "inkverse_anime"
    const val CHAVE_ULTIMA_FONTE = "fonte_anime_ultima_utilizada"
""",
    "loader: ultima fonte utilizada salva",
)

# --- navegar: secao Ultima utilizada no topo de Fontes ------------------
trocar(
    "navegar",
    "    var fixadas by mutableStateOf<Set<String>>(emptySet())\n",
    "    var fixadas by mutableStateOf<Set<String>>(emptySet())\n"
    "    var ultimaFonteId by mutableStateOf<Long?>(null)\n",
    "navegar: estado da ultima fonte",
)
trocar(
    "navegar",
    "        fixadas = carregarFixadas(context)\n",
    "        fixadas = carregarFixadas(context)\n"
    "        ultimaFonteId = AnimeFontes.ultimaFonte(context)\n",
    "navegar: carrega a ultima fonte",
)
trocar(
    "navegar",
    """    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            navigator.push(AnimeSourceRoute(id))
""",
    """    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id))
""",
    "navegar: registra ultima fonte ao abrir",
)
trocar(
    "navegar",
    """    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            navigator.push(AnimeSourceRoute(id, recentes = true))
""",
    """    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id, recentes = true))
""",
    "navegar: registra ultima fonte nos recentes",
)
trocar(
    "navegar",
    """    // Pin por id da fonte; pin antigo por pacote continua valendo.
    val fixadas = visiveis.filter {
""",
    """    // Ultima utilizada (igual ao manga): secao no topo com a
    // fonte aberta por ultimo, sem tirar ela do lugar dela na
    // lista (fixadas/idioma continuam mostrando a mesma fonte).
    val ultimaUtilizada = visiveis.firstOrNull {
        it.fonteId != null && it.fonteId == estado.ultimaFonteId
    }
    // Pin por id da fonte; pin antigo por pacote continua valendo.
    val fixadas = visiveis.filter {
""",
    "navegar: resolve a ultima utilizada",
)
trocar(
    "navegar",
    """                ) {
                    if (fixadas.isNotEmpty()) {
""",
    """                ) {
                    if (ultimaUtilizada != null) {
                        item(key = "secao-ultima-utilizada") {
                            TituloSecao("Última utilizada")
                        }
                        item(key = "ultima|" + ultimaUtilizada.chave) {
                            ItemFonteAnime(
                                fonte = ultimaUtilizada,
                                fixada = ultimaUtilizada.chaveFixada in
                                    estado.fixadas ||
                                    ultimaUtilizada.pacote in estado.fixadas,
                                onFixar = {
                                    estado.alternarFixada(
                                        context,
                                        ultimaUtilizada.chaveFixada,
                                    )
                                },
                                onClick = { abrirFonte(ultimaUtilizada) },
                                onRecentes = {
                                    abrirFonteRecentes(ultimaUtilizada)
                                },
                            )
                        }
                    }
                    if (fixadas.isNotEmpty()) {
""",
    "navegar: secao Ultima utilizada",
)

# --- tela da fonte: registra uso e pega instancia nova ------------------
trocar(
    "fonte",
    """    LaunchedEffect(fonteId) {
        if (carregada == null) {
            AnimeFontes.carregar(context)
            carregada = AnimeFontes.fonte(fonteId)
        }
""",
    """    LaunchedEffect(fonteId) {
        // Sempre passa pela carga: se uma preferencia da fonte
        // mudou (dominio/site), a instancia e recriada aqui em
        // vez de reusar a velha; sem mudanca, e so conferir o
        // cache. Abrir a fonte tambem marca a ultima utilizada.
        val anterior = carregada
        AnimeFontes.carregar(context)
        carregada = AnimeFontes.fonte(fonteId)
        if (carregada != null) {
            AnimeFontes.registrarUltimaFonte(context, fonteId)
            if (carregada !== anterior) {
                filtros = null
                animes = emptyList()
            }
        }
""",
    "fonte: instancia nova apos preferencia e ultima utilizada",
)

# --- detalhes: idem, pra episodio/servidor usar o dominio novo ----------
trocar(
    "detalhes",
    """    LaunchedEffect(fonteId, animeUrl) {
        if (carregada == null) {
            AnimeFontes.carregar(context)
            carregada = AnimeFontes.fonte(fonteId)
            if (anime == null) anime = AnimeFontes.animeVisto(fonteId, animeUrl)
        }
""",
    """    LaunchedEffect(fonteId, animeUrl) {
        // Sempre passa pela carga: preferencia da fonte que
        // mudou (dominio/site) recria a instancia antes de
        // buscar episodios e servidores.
        AnimeFontes.carregar(context)
        carregada = AnimeFontes.fonte(fonteId)
        if (anime == null) anime = AnimeFontes.animeVisto(fonteId, animeUrl)
""",
    "detalhes: instancia nova apos preferencia",
)

# --- tela de configuracoes: mudanca invalida o cache --------------------
trocar(
    "prefs",
    """        ExtensionPreferenceScreen(
            context = context,
            title = carregada.nome,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> fonte.setupPreferenceScreen(screen) },
        )
""",
    """        ExtensionPreferenceScreen(
            context = context,
            title = carregada.nome,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> fonte.setupPreferenceScreen(screen) },
            // Dominio/site e qualquer outra preferencia: a
            // instancia em cache leu o valor antigo ao nascer,
            // entao ela e recriada na proxima abertura da fonte.
            aoMudarPreferencia = { AnimeFontes.invalidar() },
        )
""",
    "prefs: mudanca de preferencia invalida a fonte",
)
trocar(
    "prefs",
    """private class ExtensionPreferenceScreen(
    context: Context,
    val title: String,
    sourcePreferences: SharedPreferences?,
    dialogKey: String?,
    setup: (PreferenceScreen) -> Unit,
) {
""",
    """private class ExtensionPreferenceScreen(
    context: Context,
    val title: String,
    sourcePreferences: SharedPreferences?,
    dialogKey: String?,
    setup: (PreferenceScreen) -> Unit,
    private val aoMudarPreferencia: () -> Unit = {},
) {
""",
    "prefs: gancho de mudanca de preferencia",
)
trocar(
    "prefs",
    """        preference.setOnStateChangeListener {
            // A group changing may mean preferences were added to it
            if (it is PreferenceGroup) observe(it)
            version++
        }
""",
    """        preference.setOnStateChangeListener {
            // A group changing may mean preferences were added to it
            if (it is PreferenceGroup) observe(it)
            aoMudarPreferencia()
            version++
        }
""",
    "prefs: avisa a mudanca de preferencia",
)

# --- backup: ultima fonte entra junto das fixadas -----------------------
trocar(
    "backup",
    "    @ProtoNumber(109) var backupAnimePinnedSources: List<String> = emptyList(),\n",
    "    @ProtoNumber(109) var backupAnimePinnedSources: List<String> = emptyList(),\n"
    "    @ProtoNumber(110) var backupAnimeLastUsedSource: Long? = null,\n",
    "backup: campo da ultima fonte",
)
trocar(
    "criador",
    """    data class Resultado(
        val animes: List<BackupAnime>,
        val repositorios: List<BackupAnimeRepository>,
        val fixadas: List<String>,
    )
""",
    """    data class Resultado(
        val animes: List<BackupAnime>,
        val repositorios: List<BackupAnimeRepository>,
        val fixadas: List<String>,
        val ultimaFonte: Long? = null,
    )
""",
    "backup: resultado com ultima fonte",
)
trocar(
    "criador",
    """        val fixadas = prefs.getStringSet(CHAVE_FIXADAS, emptySet()).orEmpty().toList()
        return Resultado(animes, repositorios, fixadas)
""",
    """        val fixadas = prefs.getStringSet(CHAVE_FIXADAS, emptySet()).orEmpty().toList()
        val ultimaFonte = prefs.getLong(CHAVE_ULTIMA_FONTE, -1L)
            .takeIf { it != -1L }
        return Resultado(animes, repositorios, fixadas, ultimaFonte)
""",
    "backup: exporta a ultima fonte",
)
trocar(
    "criador",
    """        const val CHAVE_FIXADAS = "fontes_anime_fixadas"
""",
    """        const val CHAVE_FIXADAS = "fontes_anime_fixadas"
        const val CHAVE_ULTIMA_FONTE = "fonte_anime_ultima_utilizada"
""",
    "backup: chave da ultima fonte",
)
trocar(
    "backup_criador",
    "                            backupAnimePinnedSources = anime.fixadas,\n",
    "                            backupAnimePinnedSources = anime.fixadas,\n"
    "                            backupAnimeLastUsedSource = anime.ultimaFonte,\n",
    "backup: grava a ultima fonte",
)
trocar(
    "restaurador",
    """    suspend operator fun invoke(
        animes: List<BackupAnime>,
        repositorios: List<BackupAnimeRepository>,
        fixadas: List<String>,
    ) {
""",
    """    suspend operator fun invoke(
        animes: List<BackupAnime>,
        repositorios: List<BackupAnimeRepository>,
        fixadas: List<String>,
        ultimaFonte: Long? = null,
    ) {
""",
    "backup: restaurador recebe a ultima fonte",
)
trocar(
    "restaurador",
    """        restaurarRepositorios(repositorios)
        restaurarFixadas(fixadas)
    }
""",
    """        restaurarRepositorios(repositorios)
        restaurarFixadas(fixadas)
        restaurarUltimaFonte(ultimaFonte)
    }

    private fun restaurarUltimaFonte(ultimaFonte: Long?) {
        // Backup antigo nao tem o campo: nao apaga a ultima
        // fonte que ja esta no aparelho.
        if (ultimaFonte == null) return
        context.getSharedPreferences(AnimeBackupCreator.PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putLong(AnimeBackupCreator.CHAVE_ULTIMA_FONTE, ultimaFonte)
            .apply()
    }
""",
    "backup: restaura a ultima fonte",
)
trocar(
    "backup_restaurador",
    "                backup.backupAnimePinnedSources,\n",
    "                backup.backupAnimePinnedSources,\n"
    "                backup.backupAnimeLastUsedSource,\n",
    "backup: passa a ultima fonte ao restaurador",
)

for chave, caminho in ARQUIVOS.items():
    if textos[chave] != originais[chave]:
        (RAIZ / caminho).write_text(textos[chave], encoding="utf-8")
        print("gravado:", caminho)

print("Pronto. Rode o Montar INKVERSE e teste a ultima fonte e o dominio.")
