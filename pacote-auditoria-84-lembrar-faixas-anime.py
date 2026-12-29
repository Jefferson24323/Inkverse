# Pacote 84 - lembrar audio e legenda por anime (item 8
# do PDF de sugestoes que o Jefferson mandou em
# 2026-12-29). Ao trocar a faixa de audio ou a legenda
# num episodio, o player guarda a escolha daquele anime
# (pelo idioma e nome da faixa, nao pelo numero, que muda
# de episodio pra episodio); ao abrir outro episodio do
# mesmo anime, inclusive avancando sozinho, ja entra na
# mesma faixa. Legenda desligada tambem fica lembrada.
# Sem faixa igual no episodio novo, fica o padrao das
# Configuracoes (idioma preferido). Modo anonimo nao
# grava nem le essa memoria. Interruptor em
# Configuracoes -> Player, ligado por padrao (e a memoria
# em si). Texto novo como recurso de idioma (ingles na
# base, portugues em pt-rBR e pt); layouts (74) e temas
# (72) valem. Idempotente: rodar de novo nao duplica.

import os
import sys

RAIZ = os.getcwd()

def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()

def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)

def editar(caminho, edicoes):
    t = ler(caminho)
    for ancora, novo in edicoes:
        if novo in t:
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)

PREF = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
editar(PREF, [
    (
        """    val perguntarAposEpisodios: Int = 0,
)""",
        """    val perguntarAposEpisodios: Int = 0,
    // INKVERSE (sugestoes 8): lembrar a faixa de audio
    // e a legenda escolhidas por anime. Ligado por
    // padrao; desligado, vale so o idioma preferido.
    val lembrarFaixasAnime: Boolean = true,
)""",
    ),
    (
        """            perguntarAposEpisodios = guardado.getInt(
                "perguntar_apos_episodios",
                0,
            ).takeIf { it in PERGUNTAR_APOS } ?: 0,
        )""",
        """            perguntarAposEpisodios = guardado.getInt(
                "perguntar_apos_episodios",
                0,
            ).takeIf { it in PERGUNTAR_APOS } ?: 0,
            lembrarFaixasAnime = guardado.getBoolean(
                "lembrar_faixas_anime",
                true,
            ),
        )""",
    ),
    (
        """    fun prefPerguntarAposEpisodios(context: Context): Preference<Int> {
        return prefInteiro(context, "perguntar_apos_episodios", 0)
    }
""",
        """    fun prefPerguntarAposEpisodios(context: Context): Preference<Int> {
        return prefInteiro(context, "perguntar_apos_episodios", 0)
    }

    fun prefLembrarFaixasAnime(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "lembrar_faixas_anime", true)
    }

    // INKVERSE (sugestoes 8): memoria de faixa por anime.
    // A chave e a fonte + endereco do anime (vale pra
    // todos os episodios dele); sem endereco, o id do
    // banco. Link/arquivo avulso nao tem chave e nao
    // guarda nada. O valor guardado e idioma|nome da
    // faixa, nunca o numero dela no episodio.
    fun chaveFaixasAnime(
        fonteId: Long,
        animeUrl: String?,
        animeId: Long,
    ): String? {
        val url = animeUrl?.trim().orEmpty()
        return when {
            fonteId >= 0 && url.isNotBlank() ->
                "faixas:$fonteId:$url"
            animeId >= 0 -> "faixas:id:$animeId"
            else -> null
        }
    }

    fun normalizarIdiomaFaixa(idioma: String?): String {
        val limpo = idioma?.trim()?.lowercase()
            ?.substringBefore("-").orEmpty()
        return when (limpo) {
            "por", "pob" -> "pt"
            "eng" -> "en"
            "jpn" -> "ja"
            "spa" -> "es"
            else -> limpo
        }
    }

    fun valorFaixa(idioma: String?, titulo: String?): String {
        val nome = titulo?.trim()?.lowercase()
            ?.replace("|", " ").orEmpty()
        return normalizarIdiomaFaixa(idioma) + "|" + nome
    }

    fun salvarFaixaAnime(
        context: Context,
        chave: String,
        propriedade: String,
        valor: String,
    ) {
        prefs(context).edit()
            .putString(chave + ":" + propriedade, valor)
            .apply()
    }

    // Devolve (audio guardado, legenda guardada); null
    // = nenhuma escolha guardada pra aquela faixa.
    fun lerFaixasAnime(
        context: Context,
        chave: String,
    ): Pair<String?, String?> {
        val guardado = prefs(context)
        return guardado.getString(chave + ":aid", null) to
            guardado.getString(chave + ":sid", null)
    }
""",
    ),
])

AJUD = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerAjudantes.kt"
editar(AJUD, [
    (
        """/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */
internal data class FaixaPlayer(
    val id: Int,
    val rotulo: String,
    val selecionada: Boolean,
)""",
        """/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */
internal data class FaixaPlayer(
    val id: Int,
    val rotulo: String,
    val selecionada: Boolean,
    // INKVERSE (sugestoes 8): idioma e nome crus da
    // faixa, pra lembrar a escolha por anime sem
    // depender do numero da faixa no episodio.
    val idioma: String? = null,
    val tituloFaixa: String? = null,
)""",
    ),
    (
        """            val faixa = FaixaPlayer(id, rotulo, selecionada)""",
        """            val faixa = FaixaPlayer(
                id,
                rotulo,
                selecionada,
                idioma,
                tituloFaixa,
            )""",
    ),
    (
        """/** Link colado so vale http/https com host, content:// ou file://. */""",
        """// INKVERSE (sugestoes 8): acha, nas faixas deste
// episodio, a que corresponde a escolha guardada do
// anime (idioma|nome). Prefere idioma e nome iguais,
// depois so o idioma, depois so o nome. Sem igual,
// devolve null e fica o padrao das Configuracoes.
internal fun faixaGuardadaCorrespondente(
    faixas: List<FaixaPlayer>,
    guardado: String,
): FaixaPlayer? {
    val partes = guardado.split("|", limit = 2)
    val idioma = partes.getOrNull(0).orEmpty()
    val titulo = partes.getOrNull(1).orEmpty()
    fun idiomaDaFaixa(faixa: FaixaPlayer): String {
        return PlayerPreferencias
            .normalizarIdiomaFaixa(faixa.idioma)
    }
    fun tituloDaFaixa(faixa: FaixaPlayer): String {
        return faixa.tituloFaixa?.trim()?.lowercase()
            .orEmpty()
    }
    return faixas.firstOrNull { faixa ->
        idioma.isNotBlank() && titulo.isNotBlank() &&
            idiomaDaFaixa(faixa) == idioma &&
            tituloDaFaixa(faixa) == titulo
    } ?: faixas.firstOrNull { faixa ->
        idioma.isNotBlank() &&
            idiomaDaFaixa(faixa) == idioma
    } ?: faixas.firstOrNull { faixa ->
        titulo.isNotBlank() &&
            tituloDaFaixa(faixa) == titulo
    }
}

/** Link colado so vale http/https com host, content:// ou file://. */""",
    ),
])

ACT = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
editar(ACT, [
    (
        """    var faixasAudio by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var faixasLegenda by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var legendaDesligada by remember { mutableStateOf(false) }""",
        """    var faixasAudio by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var faixasLegenda by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var legendaDesligada by remember { mutableStateOf(false) }
    // INKVERSE (sugestoes 8): chave da memoria de faixa
    // deste anime e marca de troca manual neste
    // episodio (troca manual ganha da memoria).
    val chaveFaixasAnime = remember(fonteId, animeUrl, animeId) {
        PlayerPreferencias.chaveFaixasAnime(
            fonteId,
            animeUrl,
            animeId,
        )
    }
    var faixaManual by remember(uri) { mutableStateOf(false) }""",
    ),
    (
        """    fun abrirMenuFaixas() {""",
        """    // INKVERSE (sugestoes 8): ao abrir o episodio,
    // reaplica o audio e a legenda guardados deste
    // anime assim que as faixas chegam, sem travar a
    // abertura (leitura fora da thread da tela, igual
    // ao ciclo de estado). Troca manual neste episodio
    // cancela a reaplicacao; faixa guardada que nao
    // existe aqui deixa o padrao das Configuracoes.
    // Modo anonimo nao le a memoria.
    LaunchedEffect(uri) {
        if (!configPlayer.lembrarFaixasAnime ||
            modoAnonimoAtivo(context)
        ) {
            return@LaunchedEffect
        }
        val chave = chaveFaixasAnime
            ?: return@LaunchedEffect
        val (audioGuardado, legendaGuardada) =
            PlayerPreferencias.lerFaixasAnime(context, chave)
        if (audioGuardado == null && legendaGuardada == null) {
            return@LaunchedEffect
        }
        var audioAplicado = audioGuardado == null
        var legendaAplicada = legendaGuardada == null
        var ciclosComFaixas = 0
        repeat(40) {
            if (destruido || faixaManual || castAtivo) {
                return@LaunchedEffect
            }
            if (audioAplicado && legendaAplicada) {
                return@LaunchedEffect
            }
            delay(500)
            val (audios, legendasFaixas) =
                withContext(Dispatchers.IO) {
                    if (destruido) {
                        emptyList<FaixaPlayer>() to
                            emptyList<FaixaPlayer>()
                    } else {
                        lerFaixas(motor)
                    }
                }
            if (audios.isEmpty() && legendasFaixas.isEmpty()) {
                return@repeat
            }
            ciclosComFaixas++
            if (!audioAplicado && audioGuardado != null) {
                val faixa = faixaGuardadaCorrespondente(
                    audios,
                    audioGuardado,
                )
                if (faixa != null) {
                    runCatching {
                        motor.setPropertyString(
                            "aid",
                            faixa.id.toString(),
                        )
                    }
                    audioAplicado = true
                }
            }
            if (!legendaAplicada && legendaGuardada != null) {
                if (legendaGuardada == "desligada") {
                    runCatching {
                        motor.setPropertyString("sid", "no")
                    }
                    legendaDesligada = true
                    legendaAplicada = true
                } else {
                    val faixa = faixaGuardadaCorrespondente(
                        legendasFaixas,
                        legendaGuardada,
                    )
                    if (faixa != null) {
                        runCatching {
                            motor.setPropertyString(
                                "sid",
                                faixa.id.toString(),
                            )
                        }
                        legendaDesligada = false
                        legendaAplicada = true
                    }
                }
            }
            if (ciclosComFaixas >= 6) {
                return@LaunchedEffect
            }
        }
    }

    fun abrirMenuFaixas() {""",
    ),
    (
        """    // propriedade e "aid" ou "sid"; id null desliga (sid=no).
    fun escolherFaixa(propriedade: String, id: Int?) {
        if (destruido) return
        runCatching { motor.setPropertyString(propriedade, id?.toString() ?: "no") }""",
        """    // propriedade e "aid" ou "sid"; id null desliga (sid=no).
    fun escolherFaixa(propriedade: String, id: Int?) {
        if (destruido) return
        runCatching { motor.setPropertyString(propriedade, id?.toString() ?: "no") }
        // INKVERSE (sugestoes 8): a troca manual vira a
        // escolha lembrada deste anime (modo anonimo
        // nao grava).
        faixaManual = true
        if (configPlayer.lembrarFaixasAnime &&
            !modoAnonimoAtivo(context)
        ) {
            val faixa = if (propriedade == "aid") {
                faixasAudio.firstOrNull { it.id == id }
            } else {
                faixasLegenda.firstOrNull { it.id == id }
            }
            val valor = when {
                id == null -> "desligada"
                faixa != null -> PlayerPreferencias.valorFaixa(
                    faixa.idioma,
                    faixa.tituloFaixa,
                )
                else -> null
            }
            val chave = chaveFaixasAnime
            if (valor != null && chave != null) {
                PlayerPreferencias.salvarFaixaAnime(
                    context,
                    chave,
                    propriedade,
                    valor,
                )
            }
        }""",
    ),
    (
        """    // INKVERSE (auditoria 49): executa comando seguro do
    // input.conf (ja validado ao salvar e ao ler).
    fun executarComandoInputConf(comando: String) {""",
        """    // INKVERSE (sugestoes 8): depois de alternar a
    // faixa pelo botao customizado, guarda a faixa que
    // ficou selecionada como escolha deste anime.
    fun salvarFaixaAtual(propriedade: String) {
        faixaManual = true
        if (!configPlayer.lembrarFaixasAnime ||
            modoAnonimoAtivo(context)
        ) {
            return
        }
        val chave = chaveFaixasAnime ?: return
        if (propriedade == "sid" &&
            runCatching { motor.getPropertyString("sid") }
                .getOrNull() == "no"
        ) {
            legendaDesligada = true
            PlayerPreferencias.salvarFaixaAnime(
                context,
                chave,
                propriedade,
                "desligada",
            )
            return
        }
        val (audios, legendasFaixas) = lerFaixas(motor)
        val faixa = if (propriedade == "aid") {
            audios.firstOrNull { it.selecionada }
        } else {
            legendasFaixas.firstOrNull { it.selecionada }
        } ?: return
        if (propriedade == "sid") legendaDesligada = false
        PlayerPreferencias.salvarFaixaAnime(
            context,
            chave,
            propriedade,
            PlayerPreferencias.valorFaixa(
                faixa.idioma,
                faixa.tituloFaixa,
            ),
        )
    }

    // INKVERSE (auditoria 49): executa comando seguro do
    // input.conf (ja validado ao salvar e ao ler).
    fun executarComandoInputConf(comando: String) {""",
    ),
    (
        """                comando == "cycle sub" ->
                    motor.command("cycle", "sub")
                comando == "cycle audio" ->
                    motor.command("cycle", "audio")""",
        """                comando == "cycle sub" -> {
                    motor.command("cycle", "sub")
                    salvarFaixaAtual("sid")
                }
                comando == "cycle audio" -> {
                    motor.command("cycle", "audio")
                    salvarFaixaAtual("aid")
                }""",
    ),
])

SET = "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt"
editar(SET, [
    (
        """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefAudioTelaApagada(context),
                        title = stringResource(
                            MR.strings.ink_audio_com_tela_apagada,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_audio_com_tela_apagada_sub,
                        ),
                    ),""",
        """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefAudioTelaApagada(context),
                        title = stringResource(
                            MR.strings.ink_audio_com_tela_apagada,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_audio_com_tela_apagada_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLembrarFaixasAnime(context),
                        title = stringResource(
                            MR.strings.ink_lembrar_faixas_anime,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_lembrar_faixas_anime_sub,
                        ),
                    ),""",
    ),
])

for caminho, titulo, subtitulo in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "Remember audio and subtitles per anime",
        "Same audio and subtitle on the next episode of the anime",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Lembrar áudio e legenda por anime",
        "Mantém o mesmo áudio e legenda no próximo episódio do anime",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "Lembrar áudio e legenda por anime",
        "Mantém o mesmo áudio e legenda no próximo episódio do anime",
    ),
]:
    ancora = None
    for linha in ler(caminho).splitlines():
        if 'name="ink_perguntar_ainda_assistindo_sub"' in linha:
            ancora = linha
            break
    if ancora is None:
        sys.exit("ancora de strings nao achada em " + caminho)
    novo = ancora + "\n" + \
        '    <string name="ink_lembrar_faixas_anime">' + titulo + "</string>\n" + \
        '    <string name="ink_lembrar_faixas_anime_sub">' + subtitulo + "</string>"
    editar(caminho, [(ancora, novo)])

print("Pacote 84 aplicado.")
