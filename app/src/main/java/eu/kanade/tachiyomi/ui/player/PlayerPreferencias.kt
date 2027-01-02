
package eu.kanade.tachiyomi.ui.player

import android.content.Context
import android.content.SharedPreferences
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import tachiyomi.core.common.preference.Preference

// INKVERSE (auditoria 27) - configuracoes do player de anime,
// no padrao AniZen/Aniyomi: so entra preferencia com acao real
// no player atual (MPV, gestos, tela e PiP). Os padroes sao
// exatamente o comportamento de antes deste pacote: velocidade
// 1x, pular abertura 85s, proximo episodio automatico com
// contagem de 5s, legenda no tamanho normal sem atraso,
// portugues primeiro no audio e na legenda, dois toques de
// 10s, segurar acelera pra 2x, arrastar nas laterais ajusta
// brilho/volume, tela sempre ligada, paisagem e PiP so manual.
// INKVERSE pacote 350: botoes do player por
// regiao, igual ao editor do AniZen (Apache
// 2.0, adaptado com credito). La as regioes
// sao topo direito, baixo esquerdo, baixo
// direito e retrato; aqui sao as duas
// fileiras reais do player: cima (Transmitir
// e HQ, do lado do titulo) e baixo (a fileira
// de acoes). O padrao e exatamente a ordem e
// o lugar de antes deste pacote.
internal val BOTOES_PLAYER_TODOS = listOf(
    "transmitir",
    "hq",
    "velocidade",
    "bloquear",
    "episodios",
    "audio_legendas",
    "proximo",
    "mais_opcoes",
)
internal val BOTOES_TOPO_PADRAO = listOf(
    "transmitir",
    "hq",
)
internal val BOTOES_BAIXO_PADRAO = listOf(
    "velocidade",
    "bloquear",
    "episodios",
    "audio_legendas",
    "proximo",
    "mais_opcoes",
)

// Le a ordem guardada separada por virgula,
// igual ao parseButtons do AniZen: nome
// desconhecido e repetido sai, e fileira
// vazia de proposito continua vazia. Sem
// nada guardado, vale o padrao.
internal fun analisarBotoesPlayer(
    guardado: String?,
    padrao: List<String>,
): List<String> {
    if (guardado == null) return padrao
    return guardado.split(",")
        .map { it.trim() }
        .filter { it in BOTOES_PLAYER_TODOS }
        .distinct()
}

data class ConfigPlayer(
    val velocidadePadrao: Float,
    val pularAberturaSegundos: Int,
    val avancoAutomatico: Boolean,
    val contagemProximoSegundos: Int,
    // INKVERSE (auditoria 41): AniSkip ligado por padrao,
    // igual a traducao automatica; desligado, nada sai do
    // aparelho e o pulo volta a capitulo/avanco fixo.
    val aniSkip: Boolean,
    val tamanhoLegendaPercento: Int,
    val atrasoLegendaMs: Int,
    val idiomaLegenda: String,
    val idiomaAudio: String,
    val doisToquesSegundos: Int,
    val segurarAcelera: Boolean,
    val velocidadeSegurar: Float,
    val arrastarBrilhoVolume: Boolean,
    val manterTelaLigada: Boolean,
    val orientacao: String,
    val pipAutomatico: Boolean,
    // INKVERSE (auditoria 37): aparencia da legenda e
    // proporcao da tela. "padrao"/100 = comportamento atual,
    // sem mandar propriedade nenhuma pro MPV.
    val corLegenda: String,
    val bordaLegenda: String,
    val fundoLegenda: String,
    val fonteLegenda: String,
    val posicaoLegenda: Int,
    val proporcaoTela: String,
    // INKVERSE (auditoria 38): decodificador manual e
    // filtros de imagem. "automatico"/0 = comportamento
    // atual (hwdec auto-copy, sem mandar filtro nenhum).
    val decodificador: String,
    val brilhoImagem: Int,
    val contrasteImagem: Int,
    val saturacaoImagem: Int,
    val gamaImagem: Int,
    // INKVERSE pacote 347: matiz e nitidez,
    // completando os filtros do AniZen.
    // Zero = imagem original.
    val matizImagem: Int = 0,
    val nitidezImagem: Int = 0,
    // INKVERSE (auditoria 42): texto do editor mpv.conf.
    // Vazio = nenhuma opcao do usuario, comportamento atual.
    val mpvConf: String,
    val trocarLadosBrilhoVolume: Boolean = false,
    val sensibilidadeArrasto: Int = 100,
    val buscaHorizontal: Boolean = false,
    val sensibilidadeBuscaSeg: Int = 120,
    val pinchZoom: Boolean = false,
    val acaoDuploEsquerda: String = "voltar",
    val acaoDuploCentro: String = "pausar",
    val acaoDuploDireita: String = "avancar",
    val gpuNext: Boolean = false,
    val debandar: Boolean = false,
    val escalaAltaQualidade: Boolean = false,
    val suavizarMovimento: Boolean = false,
    val yuv420p: Boolean = false,
    val correcaoTom: Boolean = true,
    val canaisAudio: String = "padrao",
    val boostAudio: Int = 0,
    val legendaAutomatica: Boolean = true,
    val legendaBarrasPretas: Boolean = false,
    val legendaFontesSistema: Boolean = true,
    val legendaBloqueadas: String = "",
    val legendaPermitidas: String = "",
    val pontoVistoPercento: Int = 90,
    val lembrarBrilhoVolume: Boolean = false,
    val cacheMb: Int = 64,
    val preloadSeg: Int = 0,
    val qualidadePreferidaPadrao: Int = 0,
    // INKVERSE pacote 164 (item 46 do PDF):
    // qualidade automatica pela internet,
    // desligada por padrao; desligada, vale a
    // qualidade preferida de sempre.
    val qualidadeAutomaticaInternet: Boolean = false,
    val externoSempre: Boolean = false,
    val mostrarRelogio: Boolean = false,
    val pularFiller: Boolean = false,
    val trackersTorrent: String = "",
    val botaoPular85: Boolean = true,
    val botaoVoltar85: Boolean = false,
    val botaoLegenda: Boolean = false,
    val botaoCaptura: Boolean = false,
    val botaoVelocidade: Boolean = false,
    val mostrarPilula85: Boolean = false,
    val inputConf: String = "",
    // INKVERSE (auditoria 65): miniatura do quadro
    // ao arrastar a barra de tempo, ligado por padrao.
    val miniaturaArrasto: Boolean = true,
    // INKVERSE (auditoria 66): Anime4K desligado por
    // padrao; rapido/equilibrado/qualidade ligam a
    // cadeia de shaders do modo (Anime4k.kt).
    val anime4k: String = "desligado",
    // INKVERSE pacote 282: interpolacao de
    // movimento do AniZen, desligada por
    // padrao; oversample/mitchell/
    // catmull_rom ligam no MPV.
    val interpolacaoMovimento: String = "desligado",
    // INKVERSE (auditoria 70): botao Pular abertura
    // so aparece na janela da abertura/encerramento,
    // ligado por padrao; desligado, aparece sempre.
    val pularInteligente: Boolean = true,
    // INKVERSE (sugestoes 1 a 4): controles por fone/
    // Bluetooth e tela de bloqueio, pausar ao
    // desconectar o fone e audio com a tela apagada.
    val controlesMidia: Boolean = true,
    val pausarAoDesconectarFone: Boolean = true,
    val audioTelaApagada: Boolean = true,
    // INKVERSE (sugestoes 7): perguntar "ainda esta
    // assistindo?" depois de N episodios seguidos
    // avancando sozinho. 0 = nunca (padrao, desligado).
    val perguntarAposEpisodios: Int = 0,
    // INKVERSE (sugestoes 8): lembrar a faixa de audio
    // e a legenda escolhidas por anime. Ligado por
    // padrao; desligado, vale so o idioma preferido.
    val lembrarFaixasAnime: Boolean = true,
    // INKVERSE (sugestoes 9): atraso padrao do audio
    // em milissegundos, de -2000 a 2000. Zero (padrao)
    // nao muda nada; o ajuste no player fica lembrado
    // por anime e ganha deste padrao.
    val atrasoAudioMs: Int = 0,
    // INKVERSE (sugestoes 11): voltar alguns segundos
    // ao retomar um episodio de onde parou, pra
    // lembrar a cena. 0 = desligado (padrao).
    val voltarAoRetomarSegundos: Int = 0,
    // INKVERSE (sugestoes 12): modo noite de volume,
    // iguala o som (dynaudnorm do MPV). Desligado
    // por padrao; liga nas Configuracoes ou em
    // Mais opcoes do player, valendo na hora.
    val modoNoiteVolume: Boolean = false,
    // INKVERSE pacote 168 (item 54 do PDF): tamanho dos
    // textos e botoes do player. "normal" (padrao) e o
    // tamanho de sempre; "grande" e "muito_grande" crescem
    // botoes, textos, barra de tempo e alvos de toque
    // juntos, sem mudar o video.
    val tamanhoControles: String = "normal",
    // INKVERSE pacote 252: video vertical (9:16) em pe
    // automatico. "sem_cortar" (padrao) mostra o video
    // inteiro; "tela_cheia" preenche cortando um pouco;
    // "desligado" nao gira sozinho.
    val videoVertical: String = "sem_cortar",
    // INKVERSE pacote 285: evitar o recorte da
    // camera no player. Desligado (padrao), a
    // janela abre igual a antes; ligado, o video
    // nao passa sobre o recorte da tela.
    val evitarRecorteTela: Boolean = false,
    // INKVERSE pacote 347: Anime4K adaptativo
    // (desligado por padrao), teto do gesto de
    // volume (100 = maximo do aparelho, como
    // hoje; 150/200 passam dele) e botoes HQ e
    // Transmitir do topo ligaveis.
    val anime4kAdaptativo: Boolean = false,
    val volumeMaximoGesto: Int = 100,
    val mostrarBotaoHq: Boolean = true,
    val mostrarBotaoTransmitir: Boolean = true,
    // INKVERSE pacote 348: pre-carregar o
    // proximo episodio igual ao AniZen.
    // 0 = desligado (padrao), 1 = so no
    // Wi-Fi, 2 = sempre. Perto do fim,
    // resolve servidor e qualidade do
    // proximo antes da troca, sem baixar
    // arquivo nem marcar assistido.
    val preCarregarProximoModo: Int = 0,
    // INKVERSE pacote 350: ordem dos botoes
    // das duas fileiras, igual ao editor do
    // AniZen. Padrao igual ao de antes.
    val botoesTopo: List<String> = BOTOES_TOPO_PADRAO,
    val botoesBaixo: List<String> = BOTOES_BAIXO_PADRAO,
)

object PlayerPreferencias {

    private const val PREFS = "inkverse_player"
    private const val IDIOMAS_PADRAO = "pt,por,pob,en"

    private fun prefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    // Le tudo de uma vez, ja validando: valor fora das opcoes
    // da tela de configuracoes volta pro padrao, nunca quebra
    // a abertura do player.
    fun ler(context: Context): ConfigPlayer {
        val guardado = prefs(context)
        return ConfigPlayer(
            velocidadePadrao = guardado.getString("velocidade_padrao", "1")
                ?.toFloatOrNull()?.takeIf { it in VELOCIDADES } ?: 1f,
            pularAberturaSegundos = guardado.getInt("pular_abertura", 85)
                .takeIf { it in PULOS_ABERTURA } ?: 85,
            avancoAutomatico = guardado.getBoolean("avanco_automatico", true),
            contagemProximoSegundos = guardado.getInt("contagem_proximo", 5)
                .takeIf { it in CONTAGENS } ?: 5,
            aniSkip = guardado.getBoolean("aniskip", true),
            tamanhoLegendaPercento = guardado.getInt("tamanho_legenda", 100)
                .takeIf { it in TAMANHOS_LEGENDA } ?: 100,
            atrasoLegendaMs = guardado.getInt("atraso_legenda", 0)
                .takeIf { it in ATRASOS_LEGENDA } ?: 0,
            idiomaLegenda = guardado.getString("idioma_legenda", IDIOMAS_PADRAO)
                ?.takeIf { it.isNotBlank() } ?: IDIOMAS_PADRAO,
            idiomaAudio = guardado.getString("idioma_audio", IDIOMAS_PADRAO)
                ?.takeIf { it.isNotBlank() } ?: IDIOMAS_PADRAO,
            doisToquesSegundos = guardado.getInt("dois_toques", 10)
                .takeIf { it in DOIS_TOQUES } ?: 10,
            segurarAcelera = guardado.getBoolean("segurar_acelera", true),
            velocidadeSegurar = guardado.getString("velocidade_segurar", "2")
                ?.toFloatOrNull()?.takeIf { it in VELOCIDADES_SEGURAR } ?: 2f,
            arrastarBrilhoVolume = guardado.getBoolean("arrastar_brilho_volume", true),
            manterTelaLigada = guardado.getBoolean("manter_tela_ligada", true),
            orientacao = guardado.getString("orientacao", "paisagem")
                ?.takeIf { it in ORIENTACOES } ?: "paisagem",
            pipAutomatico = guardado.getBoolean("pip_automatico", false),
            corLegenda = guardado.getString("cor_legenda", "padrao")
                ?.takeIf { it in CORES_LEGENDA } ?: "padrao",
            bordaLegenda = guardado.getString("borda_legenda", "padrao")
                ?.takeIf { it in BORDAS_LEGENDA } ?: "padrao",
            fundoLegenda = guardado.getString("fundo_legenda", "padrao")
                ?.takeIf { it in FUNDOS_LEGENDA } ?: "padrao",
            fonteLegenda = guardado.getString("fonte_legenda", "padrao")
                ?.takeIf { it in FONTES_LEGENDA } ?: "padrao",
            posicaoLegenda = guardado.getInt("posicao_legenda", 100)
                .takeIf { it in POSICOES_LEGENDA } ?: 100,
            proporcaoTela = guardado.getString("proporcao_tela", "ajustar")
                ?.takeIf { it in PROPORCOES_TELA } ?: "ajustar",
            decodificador = guardado.getString("decodificador", "automatico")
                ?.takeIf { it in DECODIFICADORES } ?: "automatico",
            brilhoImagem = guardado.getInt("brilho_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            contrasteImagem = guardado.getInt("contraste_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            saturacaoImagem = guardado.getInt("saturacao_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            gamaImagem = guardado.getInt("gama_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            matizImagem = guardado.getInt("matiz_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            nitidezImagem = guardado.getInt("nitidez_imagem", 0)
                .takeIf { it in NITIDEZ_IMAGEM } ?: 0,
            // Texto guardado que nao valida mais (ex.: veio de
            // backup antigo) volta pra vazio, nunca quebra a
            // abertura do player.
            mpvConf = (guardado.getString("mpv_conf", "") ?: "")
                .takeIf { MpvConf.validar(it) == null } ?: "",
            trocarLadosBrilhoVolume = guardado.getBoolean("trocar_lados_brilho_volume", false),
            sensibilidadeArrasto = guardado.getInt("sensibilidade_arrasto", 100)
                .takeIf { it in SENSIBILIDADES_ARRASTO } ?: 100,
            buscaHorizontal = guardado.getBoolean("busca_horizontal", false),
            sensibilidadeBuscaSeg = guardado.getInt("sensibilidade_busca_seg", 120)
                .takeIf { it in SENSIBILIDADES_BUSCA } ?: 120,
            pinchZoom = guardado.getBoolean("pinch_zoom", false),
            acaoDuploEsquerda = (guardado.getString("acao_duplo_esquerda", "voltar") ?: "voltar")
                .takeIf { it in ACOES_DUPLO } ?: "voltar",
            acaoDuploCentro = (guardado.getString("acao_duplo_centro", "pausar") ?: "pausar")
                .takeIf { it in ACOES_DUPLO } ?: "pausar",
            acaoDuploDireita = (guardado.getString("acao_duplo_direita", "avancar") ?: "avancar")
                .takeIf { it in ACOES_DUPLO } ?: "avancar",
            gpuNext = guardado.getBoolean("gpu_next", false),
            debandar = guardado.getBoolean("debandar", false),
            escalaAltaQualidade = guardado.getBoolean("escala_alta_qualidade", false),
            suavizarMovimento = guardado.getBoolean("suavizar_movimento", false),
            yuv420p = guardado.getBoolean("yuv420p", false),
            correcaoTom = guardado.getBoolean("correcao_tom", true),
            canaisAudio = (guardado.getString("canais_audio", "padrao") ?: "padrao")
                .takeIf { it in CANAIS_AUDIO } ?: "padrao",
            boostAudio = guardado.getInt("boost_audio", 0)
                .takeIf { it in BOOSTS_AUDIO } ?: 0,
            legendaAutomatica = guardado.getBoolean("legenda_automatica", true),
            legendaBarrasPretas = guardado.getBoolean("legenda_barras_pretas", false),
            legendaFontesSistema = guardado.getBoolean("legenda_fontes_sistema", true),
            legendaBloqueadas = (guardado.getString("legenda_bloqueadas", "") ?: ""),
            legendaPermitidas = (guardado.getString("legenda_permitidas", "") ?: ""),
            pontoVistoPercento = guardado.getInt("ponto_visto_percento", 90)
                .takeIf { it in PONTOS_VISTO } ?: 90,
            lembrarBrilhoVolume = guardado.getBoolean("lembrar_brilho_volume", false),
            cacheMb = guardado.getInt("cache_mb", 64)
                .takeIf { it in CACHES_MB } ?: 64,
            preloadSeg = guardado.getInt("preload_seg", 0)
                .takeIf { it in PRELOADS_SEG } ?: 0,
            qualidadePreferidaPadrao = guardado.getInt("qualidade_preferida_padrao", 0)
                .takeIf { it in QUALIDADES_PADRAO } ?: 0,
            qualidadeAutomaticaInternet = guardado.getBoolean(
                "qualidade_automatica_internet",
                false,
            ),
            externoSempre = guardado.getBoolean("externo_sempre", false),
            mostrarRelogio = guardado.getBoolean("mostrar_relogio", false),
            pularFiller = guardado.getBoolean("pular_filler", false),
            trackersTorrent = (guardado.getString("trackers_torrent", "") ?: ""),
            botaoPular85 = guardado.getBoolean("botao_pular_85", true),
            botaoVoltar85 = guardado.getBoolean("botao_voltar_85", false),
            botaoLegenda = guardado.getBoolean("botao_legenda", false),
            botaoCaptura = guardado.getBoolean("botao_captura", false),
            botaoVelocidade = guardado.getBoolean("botao_velocidade", false),
            mostrarPilula85 = guardado.getBoolean("mostrar_pilula_85", false),
            inputConf = (guardado.getString("input_conf", "") ?: ""),
            miniaturaArrasto = guardado.getBoolean("miniatura_arrasto", true),
            anime4k = (guardado.getString("anime4k", "desligado") ?: "desligado")
                .takeIf { it in Anime4k.MODOS } ?: "desligado",
            interpolacaoMovimento = (
                guardado.getString("interpolacao_movimento", "desligado")
                    ?: "desligado"
                ).takeIf {
                it in setOf("oversample", "mitchell", "catmull_rom")
            } ?: "desligado",
            pularInteligente = guardado.getBoolean(
                "pular_inteligente",
                true,
            ),
            controlesMidia = guardado.getBoolean(
                "controles_midia",
                true,
            ),
            pausarAoDesconectarFone = guardado.getBoolean(
                "pausar_desconectar_fone",
                true,
            ),
            audioTelaApagada = guardado.getBoolean(
                "audio_tela_apagada",
                true,
            ),
            perguntarAposEpisodios = guardado.getInt(
                "perguntar_apos_episodios",
                0,
            ).takeIf { it in PERGUNTAR_APOS } ?: 0,
            lembrarFaixasAnime = guardado.getBoolean(
                "lembrar_faixas_anime",
                true,
            ),
            atrasoAudioMs = guardado.getInt("atraso_audio", 0)
                .takeIf { it in ATRASOS_AUDIO } ?: 0,
            voltarAoRetomarSegundos = guardado.getInt(
                "voltar_ao_retomar",
                0,
            ).takeIf { it in VOLTAR_RETOMAR } ?: 0,
            modoNoiteVolume = guardado.getBoolean(
                "modo_noite_volume",
                false,
            ),
            tamanhoControles = (
                guardado.getString("tamanho_controles", "normal")
                    ?: "normal"
                ).takeIf { it in TAMANHOS_CONTROLES } ?: "normal",
            videoVertical = (
                guardado.getString("video_vertical", "sem_cortar")
                    ?: "sem_cortar"
                ).takeIf { it in VIDEOS_VERTICAIS } ?: "sem_cortar",
            evitarRecorteTela = guardado.getBoolean(
                "evitar_recorte_tela",
                false,
            ),
            anime4kAdaptativo = guardado.getBoolean(
                "anime4k_adaptativo",
                false,
            ),
            volumeMaximoGesto = guardado.getInt(
                "volume_maximo_gesto",
                100,
            ).takeIf { it in VOLUMES_MAXIMO_GESTO } ?: 100,
            mostrarBotaoHq = guardado.getBoolean(
                "mostrar_botao_hq",
                true,
            ),
            mostrarBotaoTransmitir = guardado.getBoolean(
                "mostrar_botao_transmitir",
                true,
            ),
            preCarregarProximoModo = guardado.getInt(
                "pre_carregar_proximo_modo",
                0,
            ).takeIf { it in MODOS_PRE_CARREGAR_PROXIMO }
                ?: 0,
            botoesTopo = analisarBotoesPlayer(
                guardado.getString("botoes_topo_player", null),
                BOTOES_TOPO_PADRAO,
            ),
            botoesBaixo = analisarBotoesPlayer(
                guardado.getString("botoes_baixo_player", null),
                BOTOES_BAIXO_PADRAO,
            ),
        )
    }

    fun manterTelaLigada(context: Context): Boolean {
        return prefs(context).getBoolean("manter_tela_ligada", true)
    }

    fun pipAutomatico(context: Context): Boolean {
        return prefs(context).getBoolean("pip_automatico", false)
    }

    // INKVERSE pacote 285: leitura direta pra
    // abertura do player, igual a pipAutomatico.
    fun evitarRecorteTela(context: Context): Boolean {
        return prefs(context).getBoolean(
            "evitar_recorte_tela",
            false,
        )
    }

    fun prefVelocidadePadrao(context: Context): Preference<String> {
        return prefTexto(context, "velocidade_padrao", "1")
    }

    fun prefPularAbertura(context: Context): Preference<Int> {
        return prefInteiro(context, "pular_abertura", 85)
    }

    fun prefAvancoAutomatico(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "avanco_automatico", true)
    }

    fun prefContagemProximo(context: Context): Preference<Int> {
        return prefInteiro(context, "contagem_proximo", 5)
    }

    fun prefAniSkip(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "aniskip", true)
    }

    fun prefPularInteligente(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "pular_inteligente", true)
    }

    fun prefMiniaturaArrasto(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "miniatura_arrasto", true)
    }

    fun prefControlesMidia(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "controles_midia", true)
    }

    fun prefPausarAoDesconectarFone(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "pausar_desconectar_fone",
            true,
        )
    }

    fun prefAudioTelaApagada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "audio_tela_apagada", true)
    }

    fun prefPerguntarAposEpisodios(context: Context): Preference<Int> {
        return prefInteiro(context, "perguntar_apos_episodios", 0)
    }

    fun prefLembrarFaixasAnime(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "lembrar_faixas_anime", true)
    }

    fun prefAtrasoAudio(context: Context): Preference<Int> {
        return prefInteiro(context, "atraso_audio", 0)
    }

    fun prefVoltarAoRetomar(context: Context): Preference<Int> {
        return prefInteiro(context, "voltar_ao_retomar", 0)
    }

    fun prefModoNoiteVolume(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "modo_noite_volume",
            false,
        )
    }

    // INKVERSE pacote 168 (item 54 do PDF).
    fun prefTamanhoControles(context: Context): Preference<String> {
        return prefTexto(context, "tamanho_controles", "normal")
    }

    // Leitura direta pra abertura do player, igual a
    // manterTelaLigada/pipAutomatico.
    fun tamanhoControles(context: Context): String {
        return (
            prefs(context).getString("tamanho_controles", "normal")
                ?: "normal"
            ).takeIf { it in TAMANHOS_CONTROLES } ?: "normal"
    }

    // Quanto os controles crescem em cada tamanho. A escala
    // vale pra densidade da tela do player: botao, texto,
    // barra de tempo, folha e alvo de toque crescem juntos
    // na mesma proporcao, sem redesenhar cada peca.
    fun escalaControles(tamanho: String): Float {
        return when (tamanho) {
            "grande" -> 1.25f
            "muito_grande" -> 1.45f
            else -> 1f
        }
    }

    // INKVERSE (sugestoes 12): o atalho em Mais
    // opcoes do player grava direto, pra lembrar
    // na proxima abertura do episodio.
    fun salvarModoNoiteVolume(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("modo_noite_volume", valor)
            .apply()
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

    // INKVERSE (sugestoes 9): atraso do audio lembrado
    // por anime, na mesma chave das faixas (84). Null =
    // nenhum ajuste guardado, vale o padrao das
    // Configuracoes.
    fun salvarAtrasoAudioAnime(
        context: Context,
        chave: String,
        atrasoMs: Int,
    ) {
        prefs(context).edit()
            .putInt(
                chave + ":audio-delay",
                atrasoMs.coerceIn(-2000, 2000),
            )
            .apply()
    }

    fun lerAtrasoAudioAnime(
        context: Context,
        chave: String,
    ): Int? {
        val guardado = prefs(context)
        if (!guardado.contains(chave + ":audio-delay")) {
            return null
        }
        return guardado.getInt(chave + ":audio-delay", 0)
            .takeIf { it in ATRASOS_AUDIO }
    }

    fun prefAnime4k(context: Context): Preference<String> {
        return prefTexto(context, "anime4k", "desligado")
    }

    fun prefInterpolacaoMovimento(
        context: Context,
    ): Preference<String> {
        return prefTexto(context, "interpolacao_movimento", "desligado")
    }

    // INKVERSE (auditoria 66): o atalho em Mais opcoes
    // do player grava direto, pra lembrar na proxima
    // abertura do episodio.
    fun salvarAnime4k(context: Context, valor: String) {
        if (valor in Anime4k.MODOS) {
            prefs(context).edit().putString("anime4k", valor).apply()
        }
    }

    fun prefTamanhoLegenda(context: Context): Preference<Int> {
        return prefInteiro(context, "tamanho_legenda", 100)
    }

    fun prefAtrasoLegenda(context: Context): Preference<Int> {
        return prefInteiro(context, "atraso_legenda", 0)
    }

    fun prefIdiomaLegenda(context: Context): Preference<String> {
        return prefTexto(context, "idioma_legenda", IDIOMAS_PADRAO)
    }

    fun prefIdiomaAudio(context: Context): Preference<String> {
        return prefTexto(context, "idioma_audio", IDIOMAS_PADRAO)
    }

    fun prefDoisToques(context: Context): Preference<Int> {
        return prefInteiro(context, "dois_toques", 10)
    }

    fun prefSegurarAcelera(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "segurar_acelera", true)
    }

    fun prefVelocidadeSegurar(context: Context): Preference<String> {
        return prefTexto(context, "velocidade_segurar", "2")
    }

    fun prefArrastarBrilhoVolume(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "arrastar_brilho_volume", true)
    }

    fun prefManterTelaLigada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "manter_tela_ligada", true)
    }

    fun prefOrientacao(context: Context): Preference<String> {
        return prefTexto(context, "orientacao", "paisagem")
    }

    fun prefPipAutomatico(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "pip_automatico", false)
    }

    fun prefCorLegenda(context: Context): Preference<String> {
        return prefTexto(context, "cor_legenda", "padrao")
    }

    fun prefBordaLegenda(context: Context): Preference<String> {
        return prefTexto(context, "borda_legenda", "padrao")
    }

    fun prefFundoLegenda(context: Context): Preference<String> {
        return prefTexto(context, "fundo_legenda", "padrao")
    }

    fun prefFonteLegenda(context: Context): Preference<String> {
        return prefTexto(context, "fonte_legenda", "padrao")
    }

    fun prefPosicaoLegenda(context: Context): Preference<Int> {
        return prefInteiro(context, "posicao_legenda", 100)
    }

    fun prefProporcaoTela(context: Context): Preference<String> {
        return prefTexto(context, "proporcao_tela", "ajustar")
    }

    fun prefVideoVertical(context: Context): Preference<String> {
        return prefTexto(context, "video_vertical", "sem_cortar")
    }

    fun prefEvitarRecorteTela(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "evitar_recorte_tela",
            false,
        )
    }

    // Botao de proporcao no player grava direto, pra lembrar
    // na proxima abertura (auditoria 37).
    fun salvarProporcaoTela(context: Context, valor: String) {
        if (valor in PROPORCOES_TELA) {
            prefs(context).edit().putString("proporcao_tela", valor).apply()
        }
    }

    fun prefDecodificador(context: Context): Preference<String> {
        return prefTexto(context, "decodificador", "automatico")
    }

    fun prefBrilhoImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "brilho_imagem", 0)
    }

    fun prefContrasteImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "contraste_imagem", 0)
    }

    fun prefSaturacaoImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "saturacao_imagem", 0)
    }

    fun prefGamaImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "gama_imagem", 0)
    }

    fun prefMatizImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "matiz_imagem", 0)
    }

    fun prefNitidezImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "nitidez_imagem", 0)
    }

    fun prefAnime4kAdaptativo(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "anime4k_adaptativo",
            false,
        )
    }

    fun prefVolumeMaximoGesto(
        context: Context,
    ): Preference<Int> {
        return prefInteiro(context, "volume_maximo_gesto", 100)
    }

    fun prefMostrarBotaoHq(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(context, "mostrar_botao_hq", true)
    }

    fun prefMostrarBotaoTransmitir(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "mostrar_botao_transmitir",
            true,
        )
    }

    // INKVERSE pacote 350: ordem dos botoes
    // das duas fileiras do player, pro editor
    // das Configuracoes ler, gravar e voltar
    // ao padrao. Apagar as chaves restaura a
    // ordem de sempre.
    fun botoesTopoPlayer(context: Context): List<String> {
        return analisarBotoesPlayer(
            prefs(context).getString(
                "botoes_topo_player",
                null,
            ),
            BOTOES_TOPO_PADRAO,
        )
    }

    fun botoesBaixoPlayer(context: Context): List<String> {
        return analisarBotoesPlayer(
            prefs(context).getString(
                "botoes_baixo_player",
                null,
            ),
            BOTOES_BAIXO_PADRAO,
        )
    }

    fun salvarBotoesPlayer(
        context: Context,
        topo: List<String>,
        baixo: List<String>,
    ) {
        prefs(context).edit()
            .putString(
                "botoes_topo_player",
                topo.filter { it in BOTOES_PLAYER_TODOS }
                    .distinct()
                    .joinToString(","),
            )
            .putString(
                "botoes_baixo_player",
                baixo.filter { it in BOTOES_PLAYER_TODOS }
                    .distinct()
                    .joinToString(","),
            )
            .apply()
    }

    fun botoesDisponiveisPlayer(
        naFileira: List<String>,
    ): List<String> {
        return BOTOES_PLAYER_TODOS.filter {
            it !in naFileira
        }
    }

    fun restaurarBotoesPlayer(context: Context) {
        prefs(context).edit()
            .remove("botoes_topo_player")
            .remove("botoes_baixo_player")
            .apply()
    }

    fun prefMpvConf(context: Context): Preference<String> {
        return prefTexto(context, "mpv_conf", "")
    }

    // Salva o texto do editor mpv.conf validando antes:
    // devolve o erro em portugues pra tela mostrar sem
    // fechar o dialogo, ou null quando gravou. Texto vazio
    // apaga as opcoes do usuario e volta ao padrao do app.
    fun salvarMpvConf(context: Context, texto: String): String? {
        val limpo = texto.trim()
        val erro = MpvConf.validar(limpo)
        if (erro != null) {
            return erro
        }
        prefs(context).edit().putString("mpv_conf", limpo).apply()
        return null
    }

    fun prefTrocarLadosBrilhoVolume(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "trocar_lados_brilho_volume", false)
    }

    fun prefSensibilidadeArrasto(context: Context): Preference<Int> {
        return prefInteiro(context, "sensibilidade_arrasto", 100)
    }

    fun prefBuscaHorizontal(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "busca_horizontal", false)
    }

    fun prefSensibilidadeBuscaSeg(context: Context): Preference<Int> {
        return prefInteiro(context, "sensibilidade_busca_seg", 120)
    }

    fun prefPinchZoom(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "pinch_zoom", false)
    }

    fun prefAcaoDuploEsquerda(context: Context): Preference<String> {
        return prefTexto(context, "acao_duplo_esquerda", "voltar")
    }

    fun prefAcaoDuploCentro(context: Context): Preference<String> {
        return prefTexto(context, "acao_duplo_centro", "pausar")
    }

    fun prefAcaoDuploDireita(context: Context): Preference<String> {
        return prefTexto(context, "acao_duplo_direita", "avancar")
    }

    fun prefGpuNext(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "gpu_next", false)
    }

    fun prefDebandar(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "debandar", false)
    }

    fun prefEscalaAltaQualidade(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "escala_alta_qualidade", false)
    }

    fun prefSuavizarMovimento(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "suavizar_movimento", false)
    }

    fun prefYuv420p(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "yuv420p", false)
    }

    fun prefCorrecaoTom(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "correcao_tom", true)
    }

    fun prefCanaisAudio(context: Context): Preference<String> {
        return prefTexto(context, "canais_audio", "padrao")
    }

    fun prefBoostAudio(context: Context): Preference<Int> {
        return prefInteiro(context, "boost_audio", 0)
    }

    fun prefLegendaAutomatica(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "legenda_automatica", true)
    }

    fun prefLegendaBarrasPretas(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "legenda_barras_pretas", false)
    }

    fun prefLegendaFontesSistema(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "legenda_fontes_sistema", true)
    }

    fun prefLegendaBloqueadas(context: Context): Preference<String> {
        return prefTexto(context, "legenda_bloqueadas", "")
    }

    fun prefLegendaPermitidas(context: Context): Preference<String> {
        return prefTexto(context, "legenda_permitidas", "")
    }

    // INKVERSE (auditoria 47): salva texto livre das
    // configuracoes (palavras da legenda, trackers,
    // input.conf) com limite de tamanho; devolve erro em
    // portugues ou null quando gravou.
    fun salvarTextoLivre(
        context: Context,
        chave: String,
        texto: String,
        maximo: Int = 4000,
    ): String? {
        val limpo = texto.trim()
        if (limpo.length > maximo) {
            return "Texto muito longo (maximo de $maximo letras)."
        }
        prefs(context).edit().putString(chave, limpo).apply()
        return null
    }

    fun textoLivre(context: Context, chave: String): String {
        return prefs(context).getString(chave, "") ?: ""
    }

    fun prefPontoVistoPercento(context: Context): Preference<Int> {
        return prefInteiro(context, "ponto_visto_percento", 90)
    }

    fun prefLembrarBrilhoVolume(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "lembrar_brilho_volume", false)
    }

    fun prefCacheMb(context: Context): Preference<Int> {
        return prefInteiro(context, "cache_mb", 64)
    }

    fun prefPreloadSeg(context: Context): Preference<Int> {
        return prefInteiro(context, "preload_seg", 0)
    }

    // INKVERSE pacote 348.
    fun prefPreCarregarProximoModo(
        context: Context,
    ): Preference<Int> {
        return prefInteiro(
            context,
            "pre_carregar_proximo_modo",
            0,
        )
    }

    fun prefQualidadePreferidaPadrao(context: Context): Preference<Int> {
        return prefInteiro(context, "qualidade_preferida_padrao", 0)
    }

    // INKVERSE pacote 164 (item 46 do PDF).
    fun prefQualidadeAutomaticaInternet(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "qualidade_automatica_internet",
            false,
        )
    }

    fun prefExternoSempre(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "externo_sempre", false)
    }

    fun prefMostrarRelogio(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "mostrar_relogio", false)
    }

    fun prefPularFiller(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "pular_filler", false)
    }

    fun prefTrackersTorrent(context: Context): Preference<String> {
        return prefTexto(context, "trackers_torrent", "")
    }

    fun prefBotaoPular85(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "botao_pular_85", true)
    }

    fun prefBotaoVoltar85(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "botao_voltar_85", false)
    }

    fun prefBotaoLegenda(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "botao_legenda", false)
    }

    fun prefBotaoCaptura(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "botao_captura", false)
    }

    fun prefBotaoVelocidade(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "botao_velocidade", false)
    }

    fun prefMostrarPilula85(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "mostrar_pilula_85", false)
    }

    fun prefInputConf(context: Context): Preference<String> {
        return prefTexto(context, "input_conf", "")
    }

    // INKVERSE pacote 316: tela Torrent. Padroes
    // sao o comportamento de hoje: motor ligado,
    // porta automatica e nenhum proxy. O motor le
    // estas chaves direto, igual aos trackers.
    fun prefTorrentMotorLigado(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "torrent_motor_ligado",
            true,
        )
    }

    fun prefTorrentProxyModo(
        context: Context,
    ): Preference<String> {
        return prefTexto(context, "torrent_proxy_modo", "nenhum")
    }

    // Porta vazia = automatica. Numero fora da
    // faixa nao grava e a tela mostra o motivo.
    fun salvarTorrentPorta(
        context: Context,
        texto: String,
    ): String? {
        val limpo = texto.trim()
        if (limpo.isEmpty()) {
            prefs(context).edit()
                .putString("torrent_porta", "")
                .apply()
            return null
        }
        val porta = limpo.toIntOrNull()
        if (porta == null || porta !in 1024..65535) {
            return "Porta invalida: use um numero " +
                "entre 1024 e 65535, ou deixe vazio " +
                "pra automatica."
        }
        prefs(context).edit()
            .putString("torrent_porta", porta.toString())
            .apply()
        return null
    }

    // Endereco do proxy: socks5:// ou http(s)://
    // com servidor e porta. Vazio apaga. Usuario
    // e senha, se houver, ficam so no aparelho.
    fun salvarTorrentProxy(
        context: Context,
        texto: String,
    ): String? {
        val limpo = texto.trim()
        if (limpo.isEmpty()) {
            prefs(context).edit()
                .putString("torrent_proxy_endereco", "")
                .apply()
            return null
        }
        val valido = Regex(
            "^(socks5|https?)://[^\\s/:@]+(:[^\\s/@]+)?@" +
                "[^\\s/:]+:[0-9]{1,5}$|" +
                "^(socks5|https?)://[^\\s/:]+:[0-9]{1,5}$",
        ).matches(limpo)
        if (!valido) {
            return "Endereco de proxy invalido: use " +
                "socks5://servidor:porta ou " +
                "http://servidor:porta, ou deixe " +
                "vazio pra nenhum."
        }
        prefs(context).edit()
            .putString("torrent_proxy_endereco", limpo)
            .apply()
        return null
    }

    // INKVERSE (auditoria 49): salva o input.conf
    // validando com a mesma regra do player.
    fun salvarInputConf(context: Context, texto: String): String? {
        val limpo = texto.trim()
        val erro = InputConf.validar(limpo)
        if (erro != null) {
            return erro
        }
        prefs(context).edit().putString("input_conf", limpo).apply()
        return null
    }

    private val VELOCIDADES = setOf(0.5f, 0.75f, 1f, 1.25f, 1.5f, 2f)
    private val VELOCIDADES_SEGURAR = setOf(1.5f, 2f, 2.5f, 3f)
    private val PULOS_ABERTURA = setOf(30, 60, 85, 90, 120)
    private val CONTAGENS = setOf(3, 5, 10, 15)
    private val PERGUNTAR_APOS = setOf(0, 2, 3, 4, 5)
    private val VOLTAR_RETOMAR = setOf(0, 5, 10, 15, 30)
    private val TAMANHOS_LEGENDA = setOf(70, 85, 100, 115, 130, 150)
    private val ATRASOS_LEGENDA = setOf(-2000, -1000, -500, 0, 500, 1000, 2000)
    private val ATRASOS_AUDIO = (-2000..2000 step 100).toSet()
    private val DOIS_TOQUES = setOf(5, 10, 15, 30)
    private val ORIENTACOES = setOf("paisagem", "livre", "retrato")
    private val CORES_LEGENDA =
        setOf("padrao", "branco", "amarelo", "ciano", "verde", "rosa")
    private val BORDAS_LEGENDA =
        setOf("padrao", "sem", "fina", "normal", "grossa")
    private val FUNDOS_LEGENDA = setOf("padrao", "sem", "fundo")
    private val FONTES_LEGENDA = setOf("padrao", "sans", "serif", "mono")
    private val POSICOES_LEGENDA = setOf(100, 95, 90, 85, 80)
    private val PROPORCOES_TELA = setOf(
        "ajustar",
        "preencher",
        "esticar",
        "16_9",
        "4_3",
        "21_9",
    )
    private val VIDEOS_VERTICAIS =
        setOf("sem_cortar", "tela_cheia", "desligado")
    private val DECODIFICADORES = setOf(
        "automatico",
        "hardware",
        "hardware_direto",
        "software",
    )
    private val FILTROS_IMAGEM = setOf(-50, -25, 0, 25, 50)
    private val NITIDEZ_IMAGEM = setOf(-5, -2, 0, 2, 5)
    private val VOLUMES_MAXIMO_GESTO = setOf(100, 150, 200)

    private val SENSIBILIDADES_ARRASTO = setOf(50, 100, 150, 200)
    private val SENSIBILIDADES_BUSCA = setOf(60, 120, 240, 480)
    private val ACOES_DUPLO =
        setOf("voltar", "avancar", "pausar", "nada")
    private val CANAIS_AUDIO =
        setOf("padrao", "estereo", "mono", "51")
    private val BOOSTS_AUDIO = setOf(0, 50, 100, 150)
    private val PONTOS_VISTO = setOf(70, 80, 85, 90, 95)
    private val CACHES_MB = setOf(32, 64, 128, 256)
    private val PRELOADS_SEG = setOf(0, 30, 60, 120)
    private val MODOS_PRE_CARREGAR_PROXIMO = setOf(0, 1, 2)
    private val QUALIDADES_PADRAO = setOf(0, 480, 720, 1080)
    private val TAMANHOS_CONTROLES =
        setOf("normal", "grande", "muito_grande")
    private fun prefTexto(
        context: Context,
        chave: String,
        padrao: String,
    ): Preference<String> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getString(k, d) ?: d },
            gravar = { editor, k, valor -> editor.putString(k, valor) },
        )
    }

    private fun prefInteiro(
        context: Context,
        chave: String,
        padrao: Int,
    ): Preference<Int> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getInt(k, d) },
            gravar = { editor, k, valor -> editor.putInt(k, valor) },
        )
    }

    private fun prefInterruptor(
        context: Context,
        chave: String,
        padrao: Boolean,
    ): Preference<Boolean> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getBoolean(k, d) },
            gravar = { editor, k, valor -> editor.putBoolean(k, valor) },
        )
    }

    // Preferencia simples sobre o SharedPreferences proprio, no
    // formato que a tela de configuracoes do app espera (mesmo
    // padrao da traducao automatica, pacote 24).
    private class PreferenciaLocal<T>(
        private val prefs: SharedPreferences,
        private val chave: String,
        private val padrao: T,
        private val ler: (SharedPreferences, String, T) -> T,
        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,
    ) : Preference<T> {
        private val fluxo = MutableStateFlow(get())

        override fun key(): String = chave

        override fun get(): T = ler(prefs, chave, padrao)

        override fun set(value: T) {
            val editor = prefs.edit()
            gravar(editor, chave, value)
            editor.apply()
            fluxo.value = value
        }

        override fun isSet(): Boolean = prefs.contains(chave)

        override fun delete() {
            prefs.edit().remove(chave).apply()
            fluxo.value = padrao
        }

        override fun defaultValue(): T = padrao

        override fun changes(): Flow<T> = fluxo

        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo
    }
}
