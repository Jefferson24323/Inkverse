
package eu.kanade.presentation.more.settings.screen

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.presentation.more.settings.widget.TextPreferenceWidget
import eu.kanade.tachiyomi.ui.player.MpvConf
import eu.kanade.tachiyomi.ui.player.PlayerPreferencias
import kotlinx.serialization.Serializable
import tachiyomi.i18n.MR

// INKVERSE (auditoria 27) - Configuracoes -> Player, no padrao
// AniZen/Aniyomi. So preferencia com acao real no player atual;
// o que o player ainda nao tem (qualidade HLS) fica de fora
// em vez de virar botao morto. Os padroes sao o comportamento
// de antes do pacote. Auditoria 37 soma cor/borda/fundo/
// fonte/posicao da legenda e proporcao da tela; auditoria 38
// soma decodificador e filtros de imagem, no mesmo padrao.
@Serializable
data object SettingsPlayerScreen : SearchableSettings {

    @ReadOnlyComposable
    @Composable
    override fun getTitleRes() = MR.strings.pref_category_player

    @Composable
    override fun getPreferences(): List<Preference> {
        val context = LocalContext.current
        val idiomas = mapOf(
            "pt,por,pob,en" to "Português primeiro (padrão)",
            "en,eng,pt,por,pob" to "Inglês primeiro",
            "ja,jpn,pt,por,pob,en" to "Japonês primeiro",
            "es,spa,pt,por,pob,en" to "Espanhol primeiro",
        )
        return listOf(
            Preference.PreferenceItem.InfoPreference(
                "As mudanças valem na próxima vez que abrir um episódio.",
            ),
            Preference.PreferenceGroup(
                title = "Reprodução",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVelocidadePadrao(context),
                        entries = mapOf(
                            "0.5" to "0,5x",
                            "0.75" to "0,75x",
                            "1" to "1x (padrão)",
                            "1.25" to "1,25x",
                            "1.5" to "1,5x",
                            "2" to "2x",
                        ),
                        title = "Velocidade padrão",
                        subtitle = "Velocidade ao abrir o episódio: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefPularAbertura(context),
                        entries = mapOf(
                            30 to "30 segundos",
                            60 to "60 segundos",
                            85 to "85 segundos (padrão)",
                            90 to "90 segundos",
                            120 to "120 segundos",
                        ),
                        title = "Pular abertura",
                        subtitle = "Quanto o botão \"Pular abertura\" avança: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefAvancoAutomatico(context),
                        title = "Próximo episódio automático",
                        subtitle = "Ao terminar, conta e abre o próximo episódio sozinho",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefContagemProximo(context),
                        entries = mapOf(
                            3 to "3 segundos",
                            5 to "5 segundos (padrão)",
                            10 to "10 segundos",
                            15 to "15 segundos",
                        ),
                        title = "Tempo da contagem",
                        subtitle = "Espera antes do próximo episódio: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefAniSkip(context),
                        title = "AniSkip (pular abertura/encerramento)",
                        subtitle = "Busca os tempos exatos de abertura e " +
                            "encerramento na comunidade AniSkip. Pra achar " +
                            "o anime, envia só o título dele e o número " +
                            "do episódio. Desligado, nada sai do aparelho " +
                            "e o botão volta a usar capítulo ou o avanço " +
                            "configurado acima",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefPularInteligente(context),
                        title = "Pular abertura inteligente",
                        subtitle = "O botão só aparece durante a " +
                            "abertura e o encerramento, pelos " +
                            "tempos do AniSkip, da fonte ou dos " +
                            "capítulos. Sem tempo conhecido, " +
                            "estima pelo começo e pelo fim do " +
                            "episódio. Desligado, o botão " +
                            "aparece sempre",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefMiniaturaArrasto(context),
                        title = "Miniatura ao arrastar a barra",
                        subtitle = "Ao arrastar a barra de tempo, " +
                            "mostra a imagem do quadro naquele " +
                            "momento acima da bolinha, igual a " +
                            "Netflix. Em torrent, servidor local " +
                            "e DASH mostra so o tempo",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Legendas e áudio",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefTamanhoLegenda(context),
                        entries = mapOf(
                            70 to "Menor (70%)",
                            85 to "85%",
                            100 to "Normal (padrão)",
                            115 to "115%",
                            130 to "130%",
                            150 to "Maior (150%)",
                        ),
                        title = "Tamanho da legenda",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAtrasoLegenda(context),
                        entries = mapOf(
                            -2000 to "2 segundos antes",
                            -1000 to "1 segundo antes",
                            -500 to "Meio segundo antes",
                            0 to "Sem atraso (padrão)",
                            500 to "Meio segundo depois",
                            1000 to "1 segundo depois",
                            2000 to "2 segundos depois",
                        ),
                        title = "Atraso padrão da legenda",
                        subtitle = "Pra legenda fora de sincronia: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefCorLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "branco" to "Branco",
                            "amarelo" to "Amarelo",
                            "ciano" to "Ciano",
                            "verde" to "Verde",
                            "rosa" to "Rosa",
                        ),
                        title = "Cor da legenda",
                        subtitle = "Cor do texto da legenda: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefBordaLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "sem" to "Sem borda",
                            "fina" to "Borda fina",
                            "normal" to "Borda normal",
                            "grossa" to "Borda grossa",
                        ),
                        title = "Borda da legenda",
                        subtitle = "Contorno em volta das letras: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefFundoLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "sem" to "Sem fundo",
                            "fundo" to "Fundo escuro atrás do texto",
                        ),
                        title = "Fundo da legenda",
                        subtitle = "Caixa escura atrás da legenda: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefFonteLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "sans" to "Sem serifa (limpa)",
                            "serif" to "Com serifa (clássica)",
                            "mono" to "Monoespaçada",
                        ),
                        title = "Fonte da legenda",
                        subtitle = "Letra da legenda: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefPosicaoLegenda(context),
                        entries = mapOf(
                            100 to "Embaixo (padrão)",
                            95 to "Um pouco acima",
                            90 to "Acima",
                            85 to "Bem acima",
                            80 to "Perto do meio",
                        ),
                        title = "Posição da legenda",
                        subtitle = "Altura da legenda na tela: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaLegenda(context),
                        entries = idiomas,
                        title = "Idioma preferido da legenda",
                        subtitle = "Quando o episódio tem várias legendas: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaAudio(context),
                        entries = idiomas,
                        title = "Idioma preferido do áudio",
                        subtitle = "Quando o episódio tem vários áudios: %s",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Gestos",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefDoisToques(context),
                        entries = mapOf(
                            5 to "5 segundos",
                            10 to "10 segundos (padrão)",
                            15 to "15 segundos",
                            30 to "30 segundos",
                        ),
                        title = "Dois toques pra pular",
                        subtitle = "Também muda os botões do centro: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefSegurarAcelera(context),
                        title = "Segurar pra acelerar",
                        subtitle = "Segurar o dedo na tela acelera enquanto segura",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVelocidadeSegurar(context),
                        entries = mapOf(
                            "1.5" to "1,5x",
                            "2" to "2x (padrão)",
                            "2.5" to "2,5x",
                            "3" to "3x",
                        ),
                        title = "Velocidade ao segurar",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefArrastarBrilhoVolume(context),
                        title = "Arrastar pra brilho e volume",
                        subtitle = "Lado esquerdo ajusta o brilho, direito o volume",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Tela",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefManterTelaLigada(context),
                        title = "Manter a tela ligada",
                        subtitle = "A tela não apaga enquanto o episódio toca",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefOrientacao(context),
                        entries = mapOf(
                            "paisagem" to "Paisagem (padrão)",
                            "livre" to "Livre, gira com o aparelho",
                            "retrato" to "Retrato",
                        ),
                        title = "Orientação preferida",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefProporcaoTela(context),
                        entries = mapOf(
                            "ajustar" to "Ajustar (padrão, sem cortar)",
                            "preencher" to "Preencher (corta as bordas)",
                            "esticar" to "Esticar (deforma a imagem)",
                        ),
                        title = "Proporção da tela",
                        subtitle = "Também muda no botão Tela do player: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),
                        title = "PiP automático ao sair",
                        subtitle = "Sair do app com o episódio tocando abre a " +
                            "janelinha flutuante (PiP)",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Imagem e decodificador",
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(
                        "Decodificador e filtros valem na próxima " +
                            "abertura do episódio. O decodificador por " +
                            "software pode gastar mais bateria e esquentar " +
                            "o aparelho; use só se a imagem travar ou " +
                            "ficar preta.",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefDecodificador(context),
                        entries = mapOf(
                            "automatico" to "Automático (padrão)",
                            "hardware" to "Hardware",
                            "hardware_direto" to
                                "Hardware direto (pode falhar em alguns vídeos)",
                            "software" to
                                "Software (pode gastar mais bateria)",
                        ),
                        title = "Decodificador de vídeo",
                        subtitle = "Como o vídeo é decodificado: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAnime4k(context),
                        entries = mapOf(
                            "desligado" to "Desligado (padrão)",
                            "rapido" to "Rápido (mais leve)",
                            "equilibrado" to "Equilibrado",
                            "qualidade" to "Qualidade (mais pesado)",
                        ),
                        title = "Anime4K (melhorar imagem)",
                        subtitle = "Amplia e limpa a imagem com " +
                            "shaders Anime4K: %s. Usa mais " +
                            "bateria e pode esquentar; se o " +
                            "vídeo travar ou ficar preto, " +
                            "desligue aqui ou em Mais opções " +
                            "do player, sem reiniciar",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefBrilhoImagem(context),
                        entries = mapOf(
                            -50 to "-50 (bem mais escuro)",
                            -25 to "-25 (mais escuro)",
                            0 to "Normal (padrão)",
                            25 to "+25 (mais claro)",
                            50 to "+50 (bem mais claro)",
                        ),
                        title = "Brilho da imagem",
                        subtitle = "Brilho do vídeo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefContrasteImagem(context),
                        entries = mapOf(
                            -50 to "-50 (bem menos contraste)",
                            -25 to "-25 (menos contraste)",
                            0 to "Normal (padrão)",
                            25 to "+25 (mais contraste)",
                            50 to "+50 (bem mais contraste)",
                        ),
                        title = "Contraste da imagem",
                        subtitle = "Contraste do vídeo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefSaturacaoImagem(context),
                        entries = mapOf(
                            -50 to "-50 (cores bem apagadas)",
                            -25 to "-25 (cores apagadas)",
                            0 to "Normal (padrão)",
                            25 to "+25 (cores mais vivas)",
                            50 to "+50 (cores bem vivas)",
                        ),
                        title = "Saturação da imagem",
                        subtitle = "Força das cores do vídeo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefGamaImagem(context),
                        entries = mapOf(
                            -50 to "-50 (sombras bem mais escuras)",
                            -25 to "-25 (sombras mais escuras)",
                            0 to "Normal (padrão)",
                            25 to "+25 (sombras mais claras)",
                            50 to "+50 (sombras bem mais claras)",
                        ),
                        title = "Gama da imagem",
                        subtitle = "Clareia ou escurece as sombras: %s",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Gestos (avançado)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefTrocarLadosBrilhoVolume(
                            context,
                        ),
                        title = "Trocar lados de brilho e volume",
                        subtitle = "Esquerda vira volume e direita " +
                            "vira brilho ao arrastar",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefSensibilidadeArrasto(context),
                        entries = mapOf(
                            50 to "Suave (50%)",
                            100 to "Normal (padrão)",
                            150 to "Rápida (150%)",
                            200 to "Muito rápida (200%)",
                        ),
                        title = "Sensibilidade do arrastar lateral",
                        subtitle = "Quanto brilho/volume muda por " +
                            "arrasto: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBuscaHorizontal(context),
                        title = "Buscar arrastando na horizontal",
                        subtitle = "Arrastar o dedo pro lado avança " +
                            "ou volta no episódio; soltar confirma",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefSensibilidadeBuscaSeg(
                            context,
                        ),
                        entries = mapOf(
                            60 to "Precisa (1 min por tela)",
                            120 to "Normal (2 min por tela)",
                            240 to "Rápida (4 min por tela)",
                            480 to "Muito rápida (8 min por tela)",
                        ),
                        title = "Sensibilidade da busca horizontal",
                        subtitle = "Quanto um arrasto de tela " +
                            "inteira anda: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefPinchZoom(context),
                        title = "Pinch-to-zoom no vídeo",
                        subtitle = "Dois dedos pra aproximar a " +
                            "imagem (até 3x). Desligado por padrão " +
                            "pra não brigar com os outros gestos",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefAcaoDuploEsquerda(context),
                        entries = mapOf(
                            "voltar" to "Voltar (padrão)",
                            "avancar" to "Avançar",
                            "pausar" to "Pausar/continuar",
                            "nada" to "Nada",
                        ),
                        title = "Dois toques na esquerda",
                        subtitle = "Ação do toque duplo no lado " +
                            "esquerdo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefAcaoDuploCentro(context),
                        entries = mapOf(
                            "pausar" to "Pausar/continuar (padrão)",
                            "voltar" to "Voltar",
                            "avancar" to "Avançar",
                            "nada" to "Nada",
                        ),
                        title = "Dois toques no centro",
                        subtitle = "Ação do toque duplo no meio " +
                            "da tela: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefAcaoDuploDireita(context),
                        entries = mapOf(
                            "avancar" to "Avançar (padrão)",
                            "voltar" to "Voltar",
                            "pausar" to "Pausar/continuar",
                            "nada" to "Nada",
                        ),
                        title = "Dois toques na direita",
                        subtitle = "Ação do toque duplo no lado " +
                            "direito: %s",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Decodificador (avançado)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefGpuNext(context),
                        title = "gpu-next",
                        subtitle = "Motor de imagem novo do MPV. " +
                            "Se o vídeo ficar preto, desligue",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefDebandar(context),
                        title = "Debandar (deband)",
                        subtitle = "Suaviza faixas de cor em " +
                            "céu e sombras; usa mais bateria",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefEscalaAltaQualidade(context),
                        title = "Escala de alta qualidade",
                        subtitle = "Imagem mais nítida ao ampliar " +
                            "(ewa_lanczos); usa mais bateria",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefSuavizarMovimento(context),
                        title = "Suavizar movimento",
                        subtitle = "display-resample: movimento " +
                            "mais liso em telas de 60/120 Hz",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefYuv420p(context),
                        title = "YUV420P",
                        subtitle = "Força o formato de cor " +
                            "YUV420P (ajuda em alguns aparelhos)",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Áudio (avançado)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefCorrecaoTom(context),
                        title = "Correção de tom",
                        subtitle = "Mudar a velocidade sem deixar " +
                            "a voz fina ou grossa",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefCanaisAudio(context),
                        entries = mapOf(
                            "padrao" to "Padrão do episódio",
                            "estereo" to "Estéreo (2 canais)",
                            "mono" to "Mono (1 canal)",
                            "51" to "5.1 (6 canais)",
                        ),
                        title = "Canais de áudio",
                        subtitle = "Saída de som: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefBoostAudio(context),
                        entries = mapOf(
                            0 to "Sem boost (padrão)",
                            50 to "+50%",
                            100 to "+100%",
                            150 to "+150%",
                        ),
                        title = "Boost de volume",
                        subtitle = "Volume inicial acima do " +
                            "normal, pra episódio baixinho: %s",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Legendas (avançado)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLegendaAutomatica(context),
                        title = "Selecionar legenda automática",
                        subtitle = "Desligado, o episódio abre " +
                            "sem legenda e você escolhe na mão",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLegendaBarrasPretas(context),
                        title = "Legenda nas barras pretas",
                        subtitle = "Renderiza a legenda na faixa " +
                            "preta embaixo do vídeo, quando houver",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLegendaFontesSistema(context),
                        title = "Usar fontes do sistema",
                        subtitle = "Letras instaladas no aparelho " +
                            "pra legenda",
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = "Palavras bloqueadas na legenda",
                    ) {
                        EditorTextoPlayer(
                            titulo = "Palavras bloqueadas",
                            chave = "legenda_bloqueadas",
                            ajuda = "Uma palavra ou frase por " +
                                "linha. Linha da legenda que " +
                                "tiver uma delas some da tela.",
                        )
                    },
                    Preference.PreferenceItem.CustomPreference(
                        title = "Palavras permitidas na legenda",
                    ) {
                        EditorTextoPlayer(
                            titulo = "Palavras permitidas",
                            chave = "legenda_permitidas",
                            ajuda = "Uma palavra ou frase por " +
                                "linha. Só aparece linha da " +
                                "legenda que tiver uma delas. " +
                                "Vazio = mostrar tudo.",
                        )
                    },
                ),
            ),
            Preference.PreferenceGroup(
                title = "Player interno",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefPontoVistoPercento(context),
                        entries = mapOf(
                            70 to "70% assistido",
                            80 to "80% assistido",
                            85 to "85% assistido",
                            90 to "90% assistido (padrão)",
                            95 to "95% assistido",
                        ),
                        title = "Marcar como visto em",
                        subtitle = "Episódio conta como visto " +
                            "ao passar de: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLembrarBrilhoVolume(context),
                        title = "Lembrar brilho e volume",
                        subtitle = "O próximo episódio abre com " +
                            "o brilho/volume que você deixou",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefCacheMb(context),
                        entries = mapOf(
                            32 to "32 MB (economiza dados)",
                            64 to "64 MB (padrão)",
                            128 to "128 MB",
                            256 to "256 MB (mais fluido)",
                        ),
                        title = "Cache do stream",
                        subtitle = "Quanto o player guarda à " +
                            "frente: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefPreloadSeg(context),
                        entries = mapOf(
                            0 to "Desligado (padrão)",
                            30 to "30 segundos",
                            60 to "1 minuto",
                            120 to "2 minutos",
                        ),
                        title = "Pré-carregar à frente",
                        subtitle = "Baixar à frente pra não " +
                            "travar: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefQualidadePreferidaPadrao(context),
                        entries = mapOf(
                            0 to "Automática (maior disponível)",
                            480 to "480p (economiza dados)",
                            720 to "720p",
                            1080 to "1080p",
                        ),
                        title = "Qualidade preferida",
                        subtitle = "Quando não há qualidade " +
                            "lembrada daquele servidor: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefExternoSempre(context),
                        title = "Sempre abrir em player externo",
                        subtitle = "Episódio abre direto no VLC/" +
                            "MX. Torrent e servidor local " +
                            "continuam no player do app",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefMostrarRelogio(context),
                        title = "Mostrar relógio",
                        subtitle = "Hora atual no canto da tela " +
                            "com os controles abertos",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefPularFiller(context),
                        title = "Pular filler e recap",
                        subtitle = "Capítulo chamado filler/recap " +
                            "é pulado sozinho, quando o vídeo " +
                            "traz capítulos",
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = "Trackers extras do torrent",
                    ) {
                        EditorTextoPlayer(
                            titulo = "Trackers extras",
                            chave = "trackers_torrent",
                            ajuda = "Um tracker por linha " +
                                "(udp:// ou http://). Somam aos " +
                                "trackers padrão do TorrServer " +
                                "na próxima abertura do motor.",
                        )
                    },
                ),
            ),
            Preference.PreferenceGroup(
                title = "Botões customizados e layout",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefMostrarPilula85(context),
                        title = "Pílula +85s na tela",
                        subtitle = "Botão +85s do lado do Pular " +
                            "abertura, igual aos prints",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoPular85(context),
                        title = "Botão +85s em Mais opções",
                        subtitle = "Avança 85 segundos",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoVoltar85(context),
                        title = "Botão -85s em Mais opções",
                        subtitle = "Volta 85 segundos",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoLegenda(context),
                        title = "Botão de legenda em Mais opções",
                        subtitle = "Troca/desliga a legenda",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoCaptura(context),
                        title = "Botão de captura em Mais opções",
                        subtitle = "Salva a tela na galeria",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefBotaoVelocidade(context),
                        title = "Botão de velocidade em Mais opções",
                        subtitle = "Alterna 1x, 1,5x, 2x",
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = "Editar input.conf",
                    ) {
                        EditorTextoPlayer(
                            titulo = "input.conf",
                            chave = "input_conf",
                            ajuda = "Uma linha por botão: tecla " +
                                "comando. Exemplos: x seek 85, " +
                                "c cycle sub, p cycle pause. " +
                                "Cada linha vira um botão em " +
                                "Mais opções do player.",
                            validarInputConf = true,
                        )
                    },
                ),
            ),
            // INKVERSE (auditoria 42): editor mpv.conf no fim,
            // igual ao AniZen/Aniyomi. So opcao com acao real:
            // salvar grava e o player aplica na abertura.
            Preference.PreferenceGroup(
                title = "Avançado (mpv.conf)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(
                        "Pra quem sabe o que está fazendo: opções " +
                            "do motor MPV, uma por linha, tipo " +
                            "cache=yes. Opção errada pode deixar o " +
                            "vídeo preto ou sem som. Vale na próxima " +
                            "abertura do episódio, e apagar tudo e " +
                            "salvar volta ao padrão do app. Perfis " +
                            "[nome] e opções que carregam código ou " +
                            "arquivo não são aceitos.",
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = "Editar mpv.conf",
                    ) {
                        EditorMpvConf()
                    },
                ),
            ),
        )
    }
}

// INKVERSE (auditoria 47): editor de texto livre das
// configuracoes do player (palavras da legenda, trackers,
// input.conf). Salvar grava no mesmo lugar que o player le.
@Composable
private fun EditorTextoPlayer(
    titulo: String,
    chave: String,
    ajuda: String,
    validarInputConf: Boolean = false,
) {
    val context = LocalContext.current
    var atual by remember {
        mutableStateOf(PlayerPreferencias.textoLivre(context, chave))
    }
    var aberto by remember { mutableStateOf(false) }
    var texto by remember { mutableStateOf("") }
    var erro by remember { mutableStateOf<String?>(null) }
    val linhas = atual.lines().count { it.isNotBlank() }
    TextPreferenceWidget(
        title = titulo,
        subtitle = when (linhas) {
            0 -> "Vazio"
            1 -> "1 linha guardada"
            else -> "$linhas linhas guardadas"
        },
        onPreferenceClick = {
            texto = atual
            erro = null
            aberto = true
        },
    )
    if (aberto) {
        AlertDialog(
            onDismissRequest = { aberto = false },
            title = { Text(text = titulo) },
            text = {
                Column {
                    OutlinedTextField(
                        value = texto,
                        onValueChange = {
                            texto = it
                            erro = null
                        },
                        modifier = Modifier
                            .fillMaxWidth()
                            .heightIn(min = 140.dp, max = 300.dp),
                        isError = erro != null,
                        supportingText = erro?.let { mensagem ->
                            { Text(text = mensagem) }
                        },
                    )
                    Text(
                        text = ajuda,
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
            },
            confirmButton = {
                Row {
                    TextButton(
                        onClick = {
                            texto = ""
                            erro = null
                        },
                    ) {
                        Text(text = "Limpar")
                    }
                    TextButton(
                        onClick = {
                            val problema = if (validarInputConf) {
                                PlayerPreferencias
                                    .salvarInputConf(context, texto)
                            } else {
                                PlayerPreferencias
                                    .salvarTextoLivre(
                                        context,
                                        chave,
                                        texto,
                                    )
                            }
                            if (problema == null) {
                                atual = texto.trim()
                                aberto = false
                            } else {
                                erro = problema
                            }
                        },
                    ) {
                        Text(text = "Salvar")
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = "Cancelar")
                }
            },
        )
    }
}

// INKVERSE (auditoria 42): editor multilinha do mpv.conf.
// Salvar valida com a mesma regra do player (MpvConf) e
// mostra o erro sem fechar o dialogo; Limpar esvazia o
// campo e salvar vazio volta ao padrao do app.
@Composable
private fun EditorMpvConf() {
    val context = LocalContext.current
    var atual by remember {
        mutableStateOf(PlayerPreferencias.ler(context).mpvConf)
    }
    var aberto by remember { mutableStateOf(false) }
    var texto by remember { mutableStateOf("") }
    var erro by remember { mutableStateOf<String?>(null) }
    val quantidade = MpvConf.analisar(atual).opcoes.size
    TextPreferenceWidget(
        title = "Editar mpv.conf",
        subtitle = when (quantidade) {
            0 -> "Vazio: vale o padrão do app"
            1 -> "1 opção sua valendo na abertura do episódio"
            else -> "$quantidade opções suas valendo na abertura"
        },
        onPreferenceClick = {
            texto = atual
            erro = null
            aberto = true
        },
    )
    if (aberto) {
        AlertDialog(
            onDismissRequest = { aberto = false },
            title = { Text(text = "mpv.conf") },
            text = {
                Column {
                    OutlinedTextField(
                        value = texto,
                        onValueChange = {
                            texto = it
                            erro = null
                        },
                        modifier = Modifier
                            .fillMaxWidth()
                            .heightIn(min = 180.dp, max = 320.dp),
                        placeholder = {
                            Text(text = "cache=yes\nvolume=80")
                        },
                        isError = erro != null,
                        supportingText = erro?.let { mensagem ->
                            { Text(text = mensagem) }
                        },
                    )
                    Text(
                        text = "Uma opção por linha. Linha com # " +
                            "é comentário. Máximo de " +
                            "${MpvConf.MAX_LINHAS} linhas.",
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
            },
            confirmButton = {
                Row {
                    TextButton(
                        onClick = {
                            texto = ""
                            erro = null
                        },
                    ) {
                        Text(text = "Limpar")
                    }
                    TextButton(
                        onClick = {
                            val problema =
                                PlayerPreferencias.salvarMpvConf(
                                    context,
                                    texto,
                                )
                            if (problema == null) {
                                atual = texto.trim()
                                aberto = false
                            } else {
                                erro = problema
                            }
                        },
                    ) {
                        Text(text = "Salvar")
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = "Cancelar")
                }
            },
        )
    }
}
