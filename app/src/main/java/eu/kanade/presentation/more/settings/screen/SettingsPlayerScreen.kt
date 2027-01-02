
package eu.kanade.presentation.more.settings.screen

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shadow
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.presentation.more.settings.widget.TextPreferenceWidget
import eu.kanade.tachiyomi.ui.player.LegendasInternet
import eu.kanade.tachiyomi.ui.player.MpvConf
import eu.kanade.tachiyomi.ui.player.MpvConfigUsuario
import eu.kanade.tachiyomi.ui.player.PlayerPreferencias
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.DragHandle
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Remove
import sh.calvin.reorderable.ReorderableColumn
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState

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
            "pt,por,pob,en" to stringResource(MR.strings.ink_portugues_primeiro_padrao),
            "en,eng,pt,por,pob" to stringResource(MR.strings.ink_ingles_primeiro),
            "ja,jpn,pt,por,pob,en" to stringResource(MR.strings.ink_japones_primeiro),
            "es,spa,pt,por,pob,en" to stringResource(MR.strings.ink_espanhol_primeiro),
        )
        // INKVERSE pacote 280: mesmas instancias
        // pras opcoes de legenda e pra previa ao
        // vivo, pra previa acompanhar a troca.
        val prefTamanhoLegenda =
            PlayerPreferencias.prefTamanhoLegenda(context)
        val prefCorLegenda =
            PlayerPreferencias.prefCorLegenda(context)
        val prefBordaLegenda =
            PlayerPreferencias.prefBordaLegenda(context)
        val prefFundoLegenda =
            PlayerPreferencias.prefFundoLegenda(context)
        val prefFonteLegenda =
            PlayerPreferencias.prefFonteLegenda(context)
        val prefPosicaoLegenda =
            PlayerPreferencias.prefPosicaoLegenda(context)
        val tamanhoLegenda by prefTamanhoLegenda.collectAsState()
        val corLegenda by prefCorLegenda.collectAsState()
        val bordaLegenda by prefBordaLegenda.collectAsState()
        val fundoLegenda by prefFundoLegenda.collectAsState()
        val fonteLegenda by prefFonteLegenda.collectAsState()
        val posicaoLegenda by prefPosicaoLegenda.collectAsState()
        return listOf(
            Preference.PreferenceItem.InfoPreference(
                stringResource(MR.strings.ink_as_mudancas_valem_na_proxima_vez_que),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_reproducao),
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVelocidadePadrao(context),
                        entries = mapOf(
                            "0.5" to "0,5x",
                            "0.75" to "0,75x",
                            "1" to stringResource(MR.strings.ink_1x_padrao),
                            "1.25" to "1,25x",
                            "1.5" to "1,5x",
                            "2" to "2x",
                        ),
                        title = stringResource(MR.strings.ink_velocidade_padrao),
                        subtitle = stringResource(MR.strings.ink_velocidade_ao_abrir_o_episodio),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefPularAbertura(context),
                        entries = mapOf(
                            30 to stringResource(MR.strings.ink_30_segundos),
                            60 to stringResource(MR.strings.ink_60_segundos),
                            85 to stringResource(MR.strings.ink_85_segundos_padrao),
                            90 to stringResource(MR.strings.ink_90_segundos),
                            120 to stringResource(MR.strings.ink_120_segundos),
                        ),
                        title = stringResource(MR.strings.ink_pular_abertura),
                        subtitle = stringResource(MR.strings.ink_quanto_o_botao_pular_abertura_avanca),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefAvancoAutomatico(context),
                        title = stringResource(MR.strings.ink_proximo_episodio_automatico),
                        subtitle = stringResource(MR.strings.ink_ao_terminar_conta_e_abre_o_proximo),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefContagemProximo(context),
                        entries = mapOf(
                            3 to stringResource(MR.strings.ink_3_segundos),
                            5 to stringResource(MR.strings.ink_5_segundos_padrao),
                            10 to stringResource(MR.strings.ink_10_segundos),
                            15 to stringResource(MR.strings.ink_15_segundos),
                        ),
                        title = stringResource(MR.strings.ink_tempo_da_contagem),
                        subtitle = stringResource(MR.strings.ink_espera_antes_do_proximo_episodio),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefPerguntarAposEpisodios(context),
                        entries = mapOf(
                            0 to stringResource(MR.strings.ink_nunca),
                            2 to stringResource(
                                MR.strings.ink_apos_2_episodios,
                            ),
                            3 to stringResource(
                                MR.strings.ink_apos_3_episodios,
                            ),
                            4 to stringResource(
                                MR.strings.ink_apos_4_episodios,
                            ),
                            5 to stringResource(
                                MR.strings.ink_apos_5_episodios,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_perguntar_ainda_assistindo,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_perguntar_ainda_assistindo_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefAniSkip(context),
                        title = stringResource(MR.strings.ink_aniskip_pular_abertura_encerramento),
                        subtitle = stringResource(MR.strings.ink_busca_os_tempos_exatos_de_abertura_e),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefPularInteligente(context),
                        title = stringResource(MR.strings.ink_pular_abertura_inteligente),
                        subtitle = stringResource(MR.strings.ink_o_botao_so_aparece_durante_a_abertura),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefMiniaturaArrasto(context),
                        title = stringResource(MR.strings.ink_miniatura_ao_arrastar_a_barra),
                        subtitle = stringResource(MR.strings.ink_ao_arrastar_a_barra_de_tempo_mostra),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefControlesMidia(context),
                        title = stringResource(
                            MR.strings.ink_controles_fone_bluetooth,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_controles_fone_bluetooth_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefPausarAoDesconectarFone(context),
                        title = stringResource(
                            MR.strings.ink_pausar_ao_desconectar_fone,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_pausar_ao_desconectar_fone_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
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
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefVoltarAoRetomar(context),
                        entries = mapOf(
                            0 to stringResource(
                                MR.strings.ink_desligado,
                            ),
                            5 to stringResource(
                                MR.strings.ink_5_segundos,
                            ),
                            10 to stringResource(
                                MR.strings.ink_10_segundos,
                            ),
                            15 to stringResource(
                                MR.strings.ink_15_segundos,
                            ),
                            30 to stringResource(
                                MR.strings.ink_30_segundos,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_voltar_ao_retomar,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_voltar_ao_retomar_sub,
                        ),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_legendas_e_audio),
                preferenceItems = listOf(
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_previa_legenda,
                        ),
                    ) {
                        PreviaLegenda(
                            tamanhoPercento = tamanhoLegenda,
                            cor = corLegenda,
                            borda = bordaLegenda,
                            fundo = fundoLegenda,
                            fonte = fonteLegenda,
                            posicao = posicaoLegenda,
                        )
                    },
                    Preference.PreferenceItem.ListPreference(
                        preference = prefTamanhoLegenda,
                        entries = mapOf(
                            70 to stringResource(MR.strings.ink_menor_70),
                            85 to "85%",
                            100 to stringResource(MR.strings.ink_normal_padrao),
                            115 to "115%",
                            130 to "130%",
                            150 to stringResource(MR.strings.ink_maior_150),
                        ),
                        title = stringResource(MR.strings.ink_tamanho_da_legenda),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAtrasoLegenda(context),
                        entries = mapOf(
                            -2000 to stringResource(MR.strings.ink_2_segundos_antes),
                            -1000 to stringResource(MR.strings.ink_1_segundo_antes),
                            -500 to stringResource(MR.strings.ink_meio_segundo_antes),
                            0 to stringResource(MR.strings.ink_sem_atraso_padrao),
                            500 to stringResource(MR.strings.ink_meio_segundo_depois),
                            1000 to stringResource(MR.strings.ink_1_segundo_depois),
                            2000 to stringResource(MR.strings.ink_2_segundos_depois),
                        ),
                        title = stringResource(MR.strings.ink_atraso_padrao_da_legenda),
                        subtitle = stringResource(MR.strings.ink_pra_legenda_fora_de_sincronia),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAtrasoAudio(context),
                        entries = mapOf(
                            -2000 to stringResource(MR.strings.ink_2_segundos_antes),
                            -1000 to stringResource(MR.strings.ink_1_segundo_antes),
                            -500 to stringResource(MR.strings.ink_meio_segundo_antes),
                            0 to stringResource(MR.strings.ink_sem_atraso_padrao),
                            500 to stringResource(MR.strings.ink_meio_segundo_depois),
                            1000 to stringResource(MR.strings.ink_1_segundo_depois),
                            2000 to stringResource(MR.strings.ink_2_segundos_depois),
                        ),
                        title = stringResource(
                            MR.strings.ink_atraso_padrao_do_audio,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_pra_audio_fora_de_sincronia,
                        ),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = prefCorLegenda,
                        entries = mapOf(
                            "padrao" to stringResource(MR.strings.ink_padrao_do_video),
                            "branco" to stringResource(MR.strings.ink_branco),
                            "amarelo" to stringResource(MR.strings.ink_amarelo),
                            "ciano" to stringResource(MR.strings.ink_ciano),
                            "verde" to stringResource(MR.strings.ink_verde),
                            "rosa" to stringResource(MR.strings.ink_rosa),
                        ),
                        title = stringResource(MR.strings.ink_cor_da_legenda),
                        subtitle = stringResource(MR.strings.ink_cor_do_texto_da_legenda),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = prefBordaLegenda,
                        entries = mapOf(
                            "padrao" to stringResource(MR.strings.ink_padrao_do_video),
                            "sem" to stringResource(MR.strings.ink_sem_borda),
                            "fina" to stringResource(MR.strings.ink_borda_fina),
                            "normal" to stringResource(MR.strings.ink_borda_normal),
                            "grossa" to stringResource(MR.strings.ink_borda_grossa),
                        ),
                        title = stringResource(MR.strings.ink_borda_da_legenda),
                        subtitle = stringResource(MR.strings.ink_contorno_em_volta_das_letras),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = prefFundoLegenda,
                        entries = mapOf(
                            "padrao" to stringResource(MR.strings.ink_padrao_do_video),
                            "sem" to stringResource(MR.strings.ink_sem_fundo),
                            "fundo" to stringResource(MR.strings.ink_fundo_escuro_atras_do_texto),
                        ),
                        title = stringResource(MR.strings.ink_fundo_da_legenda),
                        subtitle = stringResource(MR.strings.ink_caixa_escura_atras_da_legenda),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = prefFonteLegenda,
                        entries = mapOf(
                            "padrao" to stringResource(MR.strings.ink_padrao_do_video),
                            "sans" to stringResource(MR.strings.ink_sem_serifa_limpa),
                            "serif" to stringResource(MR.strings.ink_com_serifa_classica),
                            "mono" to stringResource(MR.strings.ink_monoespacada),
                        ),
                        title = stringResource(MR.strings.ink_fonte_da_legenda),
                        subtitle = stringResource(MR.strings.ink_letra_da_legenda),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = prefPosicaoLegenda,
                        entries = mapOf(
                            100 to stringResource(MR.strings.ink_embaixo_padrao),
                            95 to stringResource(MR.strings.ink_um_pouco_acima),
                            90 to stringResource(MR.strings.ink_acima),
                            85 to stringResource(MR.strings.ink_bem_acima),
                            80 to stringResource(MR.strings.ink_perto_do_meio),
                        ),
                        title = stringResource(MR.strings.ink_posicao_da_legenda),
                        subtitle = stringResource(MR.strings.ink_altura_da_legenda_na_tela),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaLegenda(context),
                        entries = idiomas,
                        title = stringResource(MR.strings.ink_idioma_preferido_da_legenda),
                        subtitle = stringResource(MR.strings.ink_quando_o_episodio_tem_varias_legendas),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaAudio(context),
                        entries = idiomas,
                        title = stringResource(MR.strings.ink_idioma_preferido_do_audio),
                        subtitle = stringResource(MR.strings.ink_quando_o_episodio_tem_varios_audios),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_gestos),
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefDoisToques(context),
                        entries = mapOf(
                            5 to stringResource(MR.strings.ink_5_segundos),
                            10 to stringResource(MR.strings.ink_10_segundos_padrao),
                            15 to stringResource(MR.strings.ink_15_segundos),
                            30 to stringResource(MR.strings.ink_30_segundos),
                        ),
                        title = stringResource(MR.strings.ink_dois_toques_pra_pular),
                        subtitle = stringResource(MR.strings.ink_tambem_muda_os_botoes_do_centro),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefSegurarAcelera(context),
                        title = stringResource(MR.strings.ink_segurar_pra_acelerar),
                        subtitle = stringResource(MR.strings.ink_segurar_o_dedo_na_tela_acelera_enquanto),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVelocidadeSegurar(context),
                        entries = mapOf(
                            "1.5" to "1,5x",
                            "2" to stringResource(MR.strings.ink_2x_padrao),
                            "2.5" to "2,5x",
                            "3" to "3x",
                        ),
                        title = stringResource(MR.strings.ink_velocidade_ao_segurar),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefArrastarBrilhoVolume(context),
                        title = stringResource(MR.strings.ink_arrastar_pra_brilho_e_volume),
                        subtitle = stringResource(MR.strings.ink_lado_esquerdo_ajusta_o_brilho_direito_o),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_tela),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefManterTelaLigada(context),
                        title = stringResource(MR.strings.ink_manter_a_tela_ligada),
                        subtitle = stringResource(MR.strings.ink_a_tela_nao_apaga_enquanto_o_episodio),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefOrientacao(context),
                        entries = mapOf(
                            "paisagem" to stringResource(MR.strings.ink_paisagem_padrao),
                            "livre" to stringResource(MR.strings.ink_livre_gira_com_o_aparelho),
                            "retrato" to stringResource(MR.strings.ink_retrato),
                        ),
                        title = stringResource(MR.strings.ink_orientacao_preferida),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefProporcaoTela(context),
                        entries = mapOf(
                            "ajustar" to stringResource(MR.strings.ink_ajustar_padrao_sem_cortar),
                            "preencher" to stringResource(MR.strings.ink_preencher_corta_as_bordas),
                            "esticar" to stringResource(MR.strings.ink_esticar_deforma_a_imagem),
                            "16_9" to "16:9",
                            "4_3" to "4:3",
                            "21_9" to "21:9",
                        ),
                        title = stringResource(MR.strings.ink_proporcao_da_tela),
                        subtitle = stringResource(MR.strings.ink_tambem_muda_no_botao_tela_do_player),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVideoVertical(context),
                        entries = mapOf(
                            "sem_cortar" to
                                stringResource(MR.strings.ink_vertical_sem_cortar_padrao),
                            "tela_cheia" to
                                stringResource(MR.strings.ink_vertical_tela_cheia),
                            "desligado" to
                                stringResource(MR.strings.ink_vertical_desligado),
                        ),
                        title = stringResource(MR.strings.ink_video_vertical),
                        subtitle = stringResource(MR.strings.ink_video_vertical_sub),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefEvitarRecorteTela(context),
                        title = stringResource(
                            MR.strings.ink_evitar_recorte_tela,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_evitar_recorte_tela_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),
                        title = stringResource(MR.strings.ink_pip_automatico_ao_sair),
                        subtitle = stringResource(MR.strings.ink_sair_do_app_com_o_episodio_tocando),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_imagem_e_decodificador),
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(
                        stringResource(MR.strings.ink_decodificador_e_filtros_valem_na_proxima),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefDecodificador(context),
                        entries = mapOf(
                            "automatico" to stringResource(MR.strings.ink_automatico_padrao),
                            "hardware" to stringResource(MR.strings.ink_hardware),
                            "hardware_direto" to
                                stringResource(MR.strings.ink_hardware_direto_pode_falhar_em_alguns_videos),
                            "software" to
                                stringResource(MR.strings.ink_software_pode_gastar_mais_bateria),
                        ),
                        title = stringResource(MR.strings.ink_decodificador_de_video),
                        subtitle = stringResource(MR.strings.ink_como_o_video_e_decodificado),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAnime4k(context),
                        entries = mapOf(
                            "desligado" to stringResource(MR.strings.ink_desligado_padrao),
                            "rapido" to stringResource(MR.strings.ink_rapido_mais_leve),
                            "equilibrado" to stringResource(MR.strings.ink_equilibrado),
                            "qualidade" to stringResource(MR.strings.ink_qualidade_mais_pesado),
                        ),
                        title = stringResource(MR.strings.ink_anime4k_melhorar_imagem),
                        subtitle = stringResource(MR.strings.ink_amplia_e_limpa_a_imagem_com_shaders),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefAnime4kAdaptativo(context),
                        title = stringResource(
                            MR.strings.ink_anime4k_adaptativo,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_anime4k_adaptativo_sub,
                        ),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefInterpolacaoMovimento(context),
                        entries = mapOf(
                            "desligado" to stringResource(MR.strings.ink_desligado_padrao),
                            "oversample" to stringResource(MR.strings.ink_interpolacao_oversample),
                            "mitchell" to stringResource(MR.strings.ink_interpolacao_mitchell),
                            "catmull_rom" to stringResource(MR.strings.ink_interpolacao_catmull),
                        ),
                        title = stringResource(MR.strings.ink_interpolacao_movimento),
                        subtitle = stringResource(MR.strings.ink_interpolacao_movimento_sub),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefBrilhoImagem(context),
                        entries = mapOf(
                            -50 to stringResource(MR.strings.ink_menos50_bem_mais_escuro),
                            -25 to stringResource(MR.strings.ink_menos25_mais_escuro),
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            25 to stringResource(MR.strings.ink_mais25_mais_claro),
                            50 to stringResource(MR.strings.ink_mais50_bem_mais_claro),
                        ),
                        title = stringResource(MR.strings.ink_brilho_da_imagem),
                        subtitle = stringResource(MR.strings.ink_brilho_do_video),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefContrasteImagem(context),
                        entries = mapOf(
                            -50 to stringResource(MR.strings.ink_menos50_bem_menos_contraste),
                            -25 to stringResource(MR.strings.ink_menos25_menos_contraste),
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            25 to stringResource(MR.strings.ink_mais25_mais_contraste),
                            50 to stringResource(MR.strings.ink_mais50_bem_mais_contraste),
                        ),
                        title = stringResource(MR.strings.ink_contraste_da_imagem),
                        subtitle = stringResource(MR.strings.ink_contraste_do_video),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefSaturacaoImagem(context),
                        entries = mapOf(
                            -50 to stringResource(MR.strings.ink_menos50_cores_bem_apagadas),
                            -25 to stringResource(MR.strings.ink_menos25_cores_apagadas),
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            25 to stringResource(MR.strings.ink_mais25_cores_mais_vivas),
                            50 to stringResource(MR.strings.ink_mais50_cores_bem_vivas),
                        ),
                        title = stringResource(MR.strings.ink_saturacao_da_imagem),
                        subtitle = stringResource(MR.strings.ink_forca_das_cores_do_video),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefGamaImagem(context),
                        entries = mapOf(
                            -50 to stringResource(MR.strings.ink_menos50_sombras_bem_mais_escuras),
                            -25 to stringResource(MR.strings.ink_menos25_sombras_mais_escuras),
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            25 to stringResource(MR.strings.ink_mais25_sombras_mais_claras),
                            50 to stringResource(MR.strings.ink_mais50_sombras_bem_mais_claras),
                        ),
                        title = stringResource(MR.strings.ink_gama_da_imagem),
                        subtitle = stringResource(MR.strings.ink_clareia_ou_escurece_as_sombras),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefMatizImagem(context),
                        entries = mapOf(
                            -50 to "-50",
                            -25 to "-25",
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            25 to "+25",
                            50 to "+50",
                        ),
                        title = stringResource(MR.strings.ink_matiz_da_imagem),
                        subtitle = stringResource(MR.strings.ink_matiz_sub),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefNitidezImagem(context),
                        entries = mapOf(
                            -5 to "-5",
                            -2 to "-2",
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            2 to "+2",
                            5 to "+5",
                        ),
                        title = stringResource(MR.strings.ink_nitidez_da_imagem),
                        subtitle = stringResource(MR.strings.ink_nitidez_sub),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_gestos_avancado),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefTrocarLadosBrilhoVolume(
                            context,
                        ),
                        title = stringResource(MR.strings.ink_trocar_lados_de_brilho_e_volume),
                        subtitle = stringResource(MR.strings.ink_esquerda_vira_volume_e_direita_vira_brilho),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefSensibilidadeArrasto(context),
                        entries = mapOf(
                            50 to stringResource(MR.strings.ink_suave_50),
                            100 to stringResource(MR.strings.ink_normal_padrao),
                            150 to stringResource(MR.strings.ink_rapida_150),
                            200 to stringResource(MR.strings.ink_muito_rapida_200),
                        ),
                        title = stringResource(MR.strings.ink_sensibilidade_do_arrastar_lateral),
                        subtitle = stringResource(MR.strings.ink_quanto_brilho_volume_muda_por_arrasto),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBuscaHorizontal(context),
                        title = stringResource(MR.strings.ink_buscar_arrastando_na_horizontal),
                        subtitle = stringResource(MR.strings.ink_arrastar_o_dedo_pro_lado_avanca_ou),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefSensibilidadeBuscaSeg(
                            context,
                        ),
                        entries = mapOf(
                            60 to stringResource(MR.strings.ink_precisa_1_min_por_tela),
                            120 to stringResource(MR.strings.ink_normal_2_min_por_tela),
                            240 to stringResource(MR.strings.ink_rapida_4_min_por_tela),
                            480 to stringResource(MR.strings.ink_muito_rapida_8_min_por_tela),
                        ),
                        title = stringResource(MR.strings.ink_sensibilidade_da_busca_horizontal),
                        subtitle = stringResource(MR.strings.ink_quanto_um_arrasto_de_tela_inteira_anda),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefPinchZoom(context),
                        title = stringResource(MR.strings.ink_pinch_to_zoom_no_video),
                        subtitle = stringResource(MR.strings.ink_dois_dedos_pra_aproximar_a_imagem_ate),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefAcaoDuploEsquerda(context),
                        entries = mapOf(
                            "voltar" to stringResource(MR.strings.ink_voltar_padrao),
                            "avancar" to stringResource(MR.strings.ink_avancar),
                            "pausar" to stringResource(MR.strings.ink_pausar_continuar),
                            "nada" to stringResource(MR.strings.ink_nada),
                        ),
                        title = stringResource(MR.strings.ink_dois_toques_na_esquerda),
                        subtitle = stringResource(MR.strings.ink_acao_do_toque_duplo_no_lado_esquerdo),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefAcaoDuploCentro(context),
                        entries = mapOf(
                            "pausar" to stringResource(MR.strings.ink_pausar_continuar_padrao),
                            "voltar" to stringResource(MR.strings.ink_voltar),
                            "avancar" to stringResource(MR.strings.ink_avancar),
                            "nada" to stringResource(MR.strings.ink_nada),
                        ),
                        title = stringResource(MR.strings.ink_dois_toques_no_centro),
                        subtitle = stringResource(MR.strings.ink_acao_do_toque_duplo_no_meio_da),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefAcaoDuploDireita(context),
                        entries = mapOf(
                            "avancar" to stringResource(MR.strings.ink_avancar_padrao),
                            "voltar" to stringResource(MR.strings.ink_voltar),
                            "pausar" to stringResource(MR.strings.ink_pausar_continuar),
                            "nada" to stringResource(MR.strings.ink_nada),
                        ),
                        title = stringResource(MR.strings.ink_dois_toques_na_direita),
                        subtitle = stringResource(MR.strings.ink_acao_do_toque_duplo_no_lado_direito),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_decodificador_avancado),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefGpuNext(context),
                        title = "gpu-next",
                        subtitle = stringResource(MR.strings.ink_motor_de_imagem_novo_do_mpv_se),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefDebandar(context),
                        title = stringResource(MR.strings.ink_debandar_deband),
                        subtitle = stringResource(MR.strings.ink_suaviza_faixas_de_cor_em_ceu_e),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefEscalaAltaQualidade(context),
                        title = stringResource(MR.strings.ink_escala_de_alta_qualidade),
                        subtitle = stringResource(MR.strings.ink_imagem_mais_nitida_ao_ampliar_ewa_lanczos),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefSuavizarMovimento(context),
                        title = stringResource(MR.strings.ink_suavizar_movimento),
                        subtitle = stringResource(MR.strings.ink_display_resample_movimento_mais_liso_em),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefYuv420p(context),
                        title = "YUV420P",
                        subtitle = stringResource(MR.strings.ink_forca_o_formato_de_cor_yuv420p_ajuda),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_audio_avancado),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefCorrecaoTom(context),
                        title = stringResource(MR.strings.ink_correcao_de_tom),
                        subtitle = stringResource(MR.strings.ink_mudar_a_velocidade_sem_deixar_a_voz),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefCanaisAudio(context),
                        entries = mapOf(
                            "padrao" to stringResource(MR.strings.ink_padrao_do_episodio),
                            "estereo" to stringResource(MR.strings.ink_estereo_2_canais),
                            "mono" to stringResource(MR.strings.ink_mono_1_canal),
                            "51" to stringResource(MR.strings.ink_5_1_6_canais),
                        ),
                        title = stringResource(MR.strings.ink_canais_de_audio),
                        subtitle = stringResource(MR.strings.ink_saida_de_som),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefBoostAudio(context),
                        entries = mapOf(
                            0 to stringResource(MR.strings.ink_sem_boost_padrao),
                            50 to "+50%",
                            100 to "+100%",
                            150 to "+150%",
                        ),
                        title = stringResource(MR.strings.ink_boost_de_volume),
                        subtitle = stringResource(MR.strings.ink_volume_inicial_acima_do_normal_pra_episodio),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefVolumeMaximoGesto(context),
                        entries = mapOf(
                            100 to "100%",
                            150 to "150%",
                            200 to "200%",
                        ),
                        title = stringResource(
                            MR.strings.ink_volume_maximo_gesto,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_volume_maximo_gesto_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefModoNoiteVolume(context),
                        title = stringResource(
                            MR.strings.ink_modo_noite_volume,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_modo_noite_volume_sub,
                        ),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_legendas_avancado),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLegendaAutomatica(context),
                        title = stringResource(MR.strings.ink_selecionar_legenda_automatica),
                        subtitle = stringResource(MR.strings.ink_desligado_o_episodio_abre_sem_legenda_e),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLegendaBarrasPretas(context),
                        title = stringResource(MR.strings.ink_legenda_nas_barras_pretas),
                        subtitle = stringResource(MR.strings.ink_renderiza_a_legenda_na_faixa_preta_embaixo),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLegendaFontesSistema(context),
                        title = stringResource(MR.strings.ink_usar_fontes_do_sistema),
                        subtitle = stringResource(MR.strings.ink_letras_instaladas_no_aparelho_pra_legenda),
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_palavras_bloqueadas_na_legenda),
                    ) {
                        EditorTextoPlayer(
                            titulo = stringResource(MR.strings.ink_palavras_bloqueadas),
                            chave = "legenda_bloqueadas",
                            ajuda = stringResource(MR.strings.ink_uma_palavra_ou_frase_por_linha_linha),
                        )
                    },
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_palavras_permitidas_na_legenda),
                    ) {
                        EditorTextoPlayer(
                            titulo = stringResource(MR.strings.ink_palavras_permitidas),
                            chave = "legenda_permitidas",
                            ajuda = stringResource(MR.strings.ink_uma_palavra_ou_frase_por_linha_so),
                        )
                    },
                    // INKVERSE pacote 172 (item 15 do PDF):
                    // chave do OpenSubtitles pra legenda da
                    // internet, guardada so neste aparelho.
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_opensubtitles_chave,
                        ),
                    ) {
                        EditorOpenSubtitles()
                    },
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_player_interno),
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefPontoVistoPercento(context),
                        entries = mapOf(
                            70 to stringResource(MR.strings.ink_70_assistido),
                            80 to stringResource(MR.strings.ink_80_assistido),
                            85 to stringResource(MR.strings.ink_85_assistido),
                            90 to stringResource(MR.strings.ink_90_assistido_padrao),
                            95 to stringResource(MR.strings.ink_95_assistido),
                        ),
                        title = stringResource(MR.strings.ink_marcar_como_visto_em),
                        subtitle = stringResource(MR.strings.ink_episodio_conta_como_visto_ao_passar_de),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLembrarBrilhoVolume(context),
                        title = stringResource(MR.strings.ink_lembrar_brilho_e_volume),
                        subtitle = stringResource(MR.strings.ink_o_proximo_episodio_abre_com_o_brilho),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefCacheMb(context),
                        entries = mapOf(
                            32 to stringResource(MR.strings.ink_32_mb_economiza_dados),
                            64 to stringResource(MR.strings.ink_64_mb_padrao),
                            128 to "128 MB",
                            256 to stringResource(MR.strings.ink_256_mb_mais_fluido),
                        ),
                        title = stringResource(MR.strings.ink_cache_do_stream),
                        subtitle = stringResource(MR.strings.ink_quanto_o_player_guarda_a_frente),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference =
                        PlayerPreferencias.prefPreloadSeg(context),
                        entries = mapOf(
                            0 to stringResource(MR.strings.ink_desligado_padrao),
                            30 to stringResource(MR.strings.ink_30_segundos),
                            60 to stringResource(MR.strings.ink_1_minuto),
                            120 to stringResource(MR.strings.ink_2_minutos),
                        ),
                        title = stringResource(MR.strings.ink_pre_carregar_a_frente),
                        subtitle = stringResource(MR.strings.ink_baixar_a_frente_pra_nao_travar),
                    ),
                    // INKVERSE pacote 348:
                    // pre-carregar o proximo
                    // episodio, desligado por
                    // padrao, igual ao AniZen.
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefPreCarregarProximoModo(context),
                        entries = mapOf(
                            0 to stringResource(
                                MR.strings.ink_desligado_padrao,
                            ),
                            1 to stringResource(
                                MR.strings.ink_somente_wifi,
                            ),
                            2 to stringResource(
                                MR.strings.ink_sempre,
                            ),
                        ),
                        title = stringResource(
                            MR.strings
                                .ink_pre_carregar_proximo_episodio,
                        ),
                        subtitle = stringResource(
                            MR.strings
                                .ink_pre_carregar_proximo_sub,
                        ),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefQualidadePreferidaPadrao(context),
                        entries = mapOf(
                            0 to stringResource(MR.strings.ink_automatica_maior_disponivel),
                            480 to stringResource(MR.strings.ink_480p_economiza_dados),
                            720 to "720p",
                            1080 to "1080p",
                        ),
                        title = stringResource(MR.strings.ink_qualidade_preferida),
                        subtitle = stringResource(MR.strings.ink_quando_nao_ha_qualidade_lembrada_daquele),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefQualidadeAutomaticaInternet(
                                context,
                            ),
                        title = stringResource(
                            MR.strings
                                .ink_qualidade_automatica_internet,
                        ),
                        subtitle = stringResource(
                            MR.strings
                                .ink_qualidade_automatica_resumo,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefExternoSempre(context),
                        title = stringResource(MR.strings.ink_sempre_abrir_em_player_externo),
                        subtitle = stringResource(MR.strings.ink_episodio_abre_direto_no_vlc_mx_torrent),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefMostrarRelogio(context),
                        title = stringResource(MR.strings.ink_mostrar_relogio),
                        subtitle = stringResource(MR.strings.ink_hora_atual_no_canto_da_tela_com),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefPularFiller(context),
                        title = stringResource(MR.strings.ink_pular_filler_e_recap),
                        subtitle = stringResource(MR.strings.ink_capitulo_chamado_filler_recap_e_pulado),
                    ),
                ),
            ),
            // INKVERSE pacote 298: organizacao das
            // configuracoes; torrent com torrent. Os
            // trackers extras sairam do Player interno
            // pro grupo proprio, mesma chave de sempre:
            // o valor ja colado continua valendo.
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_torrent),
                preferenceItems = listOf(
                    // INKVERSE pacote 316: tela Torrent
                    // completa no grupo que ja existia.
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefTorrentMotorLigado(context),
                        title = stringResource(
                            MR.strings.ink_torrent_motor,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_torrent_motor_resumo,
                        ),
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_torrent_porta,
                        ),
                    ) {
                        EditorTorrentTexto(
                            titulo = stringResource(
                                MR.strings.ink_torrent_porta,
                            ),
                            chave = "torrent_porta",
                            ajuda = stringResource(
                                MR.strings.ink_torrent_porta_ajuda,
                            ),
                            mostrarValor = true,
                            salvar = { ctx, texto ->
                                PlayerPreferencias
                                    .salvarTorrentPorta(ctx, texto)
                            },
                        )
                    },
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefTorrentProxyModo(context),
                        entries = mapOf(
                            "nenhum" to stringResource(
                                MR.strings.ink_torrent_proxy_nenhum,
                            ),
                            "completo" to stringResource(
                                MR.strings.ink_torrent_proxy_completo,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_torrent_proxy,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_torrent_proxy_resumo,
                        ),
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_torrent_proxy_endereco,
                        ),
                    ) {
                        EditorTorrentTexto(
                            titulo = stringResource(
                                MR.strings
                                    .ink_torrent_proxy_endereco,
                            ),
                            chave = "torrent_proxy_endereco",
                            ajuda = stringResource(
                                MR.strings
                                    .ink_torrent_proxy_endereco_ajuda,
                            ),
                            mostrarValor = false,
                            salvar = { ctx, texto ->
                                PlayerPreferencias
                                    .salvarTorrentProxy(ctx, texto)
                            },
                        )
                    },
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_trackers_extras_do_torrent),
                    ) {
                        EditorTextoPlayer(
                            titulo = stringResource(MR.strings.ink_trackers_extras),
                            chave = "trackers_torrent",
                            ajuda = stringResource(MR.strings.ink_um_tracker_por_linha_udp_ou_http),
                        )
                    },
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_botoes_customizados_e_layout),
                preferenceItems = listOf(
                    // INKVERSE pacote 168 (item 54 do PDF):
                    // tamanho dos textos e botoes do player.
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefTamanhoControles(context),
                        entries = mapOf(
                            "normal" to stringResource(
                                MR.strings.ink_normal_padrao,
                            ),
                            "grande" to stringResource(
                                MR.strings.ink_controles_grandes,
                            ),
                            "muito_grande" to stringResource(
                                MR.strings
                                    .ink_controles_muito_grandes,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_tamanho_controles_player,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_tamanho_controles_resumo,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefMostrarPilula85(context),
                        title = stringResource(MR.strings.ink_pilula_mais85s_na_tela),
                        subtitle = stringResource(MR.strings.ink_botao_mais85s_do_lado_do_pular_abertura),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoPular85(context),
                        title = stringResource(MR.strings.ink_botao_mais85s_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_avanca_85_segundos),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoVoltar85(context),
                        title = stringResource(MR.strings.ink_botao_menos85s_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_volta_85_segundos),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoLegenda(context),
                        title = stringResource(MR.strings.ink_botao_de_legenda_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_troca_desliga_a_legenda),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference =
                        PlayerPreferencias.prefBotaoCaptura(context),
                        title = stringResource(MR.strings.ink_botao_de_captura_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_salva_a_tela_na_galeria),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefBotaoVelocidade(context),
                        title = stringResource(MR.strings.ink_botao_de_velocidade_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_alterna_1x_1_5x_2x),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefMostrarBotaoHq(context),
                        title = stringResource(
                            MR.strings.ink_botao_hq_no_player,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_botao_hq_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefMostrarBotaoTransmitir(context),
                        title = stringResource(
                            MR.strings.ink_botao_transmitir_no_player,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_botao_transmitir_sub,
                        ),
                    ),
                    // INKVERSE pacote 350: editor da
                    // ordem dos botoes por fileira,
                    // igual ao editor do AniZen.
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_ordem_botoes_player,
                        ),
                    ) {
                        EditorBotoesPlayer()
                    },
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_editar_input_conf),
                    ) {
                        EditorTextoPlayer(
                            titulo = "input.conf",
                            chave = "input_conf",
                            ajuda = stringResource(MR.strings.ink_uma_linha_por_botao_tecla_comando_exemplos),
                            validarInputConf = true,
                        )
                    },
                ),
            ),
            // INKVERSE (auditoria 42): editor mpv.conf no fim,
            // igual ao AniZen/Aniyomi. So opcao com acao real:
            // salvar grava e o player aplica na abertura.
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_avancado_mpv_conf),
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(
                        stringResource(MR.strings.ink_pra_quem_sabe_o_que_esta_fazendo),
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_editar_mpv_conf),
                    ) {
                        EditorMpvConf()
                    },
                    // INKVERSE pacote 354: arquivos do
                    // usuario na pasta mpv-config.
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_arquivos_mpv_usuario,
                        ),
                    ) {
                        ArquivosMpvUsuario()
                    },
                ),
            ),
        )
    }
}

// INKVERSE pacote 280: previa ao vivo da legenda
// (ideia do OtakuWorld, codigo proprio). Mostra o
// resultado das opcoes de tamanho, cor, borda,
// fundo, fonte e posicao sobre fundo escuro,
// mudando na hora ao trocar uma opcao.
@Composable
private fun PreviaLegenda(
    tamanhoPercento: Int,
    cor: String,
    borda: String,
    fundo: String,
    fonte: String,
    posicao: Int,
) {
    val corTexto = when (cor) {
        "amarelo" -> Color(0xFFFFFF00)
        "ciano" -> Color(0xFF00E5FF)
        "verde" -> Color(0xFF69F0AE)
        "rosa" -> Color(0xFFFF80AB)
        else -> Color.White
    }
    val familia = when (fonte) {
        "serif" -> FontFamily.Serif
        "mono" -> FontFamily.Monospace
        else -> FontFamily.SansSerif
    }
    val sombra = when (borda) {
        "sem" -> null
        "fina" -> Shadow(Color.Black, blurRadius = 2f)
        "grossa" -> Shadow(Color.Black, blurRadius = 10f)
        else -> Shadow(Color.Black, blurRadius = 5f)
    }
    // Posicao 100 e embaixo, 80 e perto do meio:
    // quanto menor, mais respiro embaixo.
    val respiroBaixo = ((100 - posicao) * 3).dp + 10.dp
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 150.dp)
            .clip(RoundedCornerShape(12.dp))
            .background(Color(0xFF101018))
            .padding(horizontal = 16.dp),
        contentAlignment = Alignment.BottomCenter,
    ) {
        Text(
            text = stringResource(
                MR.strings.ink_previa_legenda_texto,
            ),
            color = corTexto,
            fontSize = (18 * tamanhoPercento / 100).sp,
            fontFamily = familia,
            textAlign = TextAlign.Center,
            style = TextStyle(shadow = sombra),
            modifier = Modifier
                .padding(bottom = respiroBaixo)
                .then(
                    if (fundo == "fundo") {
                        Modifier
                            .clip(RoundedCornerShape(6.dp))
                            .background(
                                Color.Black.copy(alpha = 0.6f),
                            )
                            .padding(
                                horizontal = 10.dp,
                                vertical = 4.dp,
                            )
                    } else {
                        Modifier
                    },
                ),
        )
    }
}

// INKVERSE pacote 172 (item 15 do PDF): chave do
// OpenSubtitles pra legenda da internet. A chave e do
// Jefferson, colada por ele e guardada so neste aparelho
// (nunca no codigo nem no repositorio). Entrar com a conta
// gratuita aumenta a cota de download; a senha nao fica
// guardada, so o token da sessao (24 horas).
@Composable
private fun EditorOpenSubtitles() {
    val context = LocalContext.current
    val uriHandler = LocalUriHandler.current
    val escopo = rememberCoroutineScope()
    var atual by remember {
        mutableStateOf(LegendasInternet.chave(context))
    }
    var logadoAgora by remember {
        mutableStateOf(LegendasInternet.logado(context))
    }
    var aberto by remember { mutableStateOf(false) }
    var chave by remember { mutableStateOf("") }
    var usuario by remember { mutableStateOf("") }
    var senha by remember { mutableStateOf("") }
    var status by remember { mutableStateOf<String?>(null) }
    var entrando by remember { mutableStateOf(false) }
    val textoLogado = stringResource(
        MR.strings.ink_logado_opensubtitles,
    )
    TextPreferenceWidget(
        title = stringResource(MR.strings.ink_opensubtitles_chave),
        subtitle = stringResource(
            if (atual.isBlank()) {
                MR.strings.ink_chave_nao_guardada
            } else {
                MR.strings.ink_chave_guardada
            },
        ),
        onPreferenceClick = {
            chave = atual
            usuario = LegendasInternet.usuario(context)
            senha = ""
            status = null
            aberto = true
        },
    )
    if (aberto) {
        AlertDialog(
            onDismissRequest = { aberto = false },
            title = {
                Text(
                    text = stringResource(
                        MR.strings.ink_opensubtitles_chave,
                    ),
                )
            },
            text = {
                Column(
                    modifier = Modifier
                        .heightIn(max = 460.dp)
                        .verticalScroll(rememberScrollState()),
                ) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_opensubtitles_ajuda,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    OutlinedTextField(
                        value = chave,
                        onValueChange = {
                            chave = it
                            status = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true,
                        label = {
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_opensubtitles_chave,
                                ),
                            )
                        },
                    )
                    OutlinedTextField(
                        value = usuario,
                        onValueChange = {
                            usuario = it
                            status = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true,
                        label = {
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_usuario_opensubtitles,
                                ),
                            )
                        },
                    )
                    OutlinedTextField(
                        value = senha,
                        onValueChange = {
                            senha = it
                            status = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true,
                        visualTransformation =
                        PasswordVisualTransformation(),
                        label = {
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_senha_opensubtitles,
                                ),
                            )
                        },
                    )
                    val statusAtual = status
                    if (statusAtual != null) {
                        Text(
                            text = statusAtual,
                            style = MaterialTheme
                                .typography.bodySmall,
                        )
                    } else if (logadoAgora) {
                        Text(
                            text = textoLogado,
                            style = MaterialTheme
                                .typography.bodySmall,
                        )
                    }
                    Row {
                        TextButton(
                            onClick = {
                                runCatching {
                                    uriHandler.openUri(
                                        LegendasInternet.URL_CHAVE,
                                    )
                                }
                            },
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_abrir_opensubtitles,
                                ),
                            )
                        }
                        if (logadoAgora) {
                            TextButton(
                                onClick = {
                                    LegendasInternet.sair(context)
                                    logadoAgora = false
                                    status = null
                                },
                            ) {
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_sair_opensubtitles,
                                    ),
                                )
                            }
                        } else {
                            TextButton(
                                onClick = {
                                    if (entrando) {
                                        return@TextButton
                                    }
                                    val problemaChave =
                                        LegendasInternet
                                            .salvarChave(
                                                context,
                                                chave,
                                            )
                                    if (problemaChave != null) {
                                        status = problemaChave
                                        return@TextButton
                                    }
                                    atual = chave.trim()
                                    entrando = true
                                    status = null
                                    escopo.launch {
                                        val erro = withContext(
                                            Dispatchers.IO,
                                        ) {
                                            LegendasInternet.entrar(
                                                context,
                                                chave,
                                                usuario,
                                                senha,
                                            )
                                        }
                                        entrando = false
                                        if (erro == null) {
                                            logadoAgora = true
                                            senha = ""
                                            status = textoLogado
                                        } else {
                                            status = erro
                                        }
                                    }
                                },
                                enabled = !entrando,
                            ) {
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_entrar_opensubtitles,
                                    ),
                                )
                            }
                        }
                    }
                }
            },
            confirmButton = {
                Row {
                    TextButton(
                        onClick = {
                            chave = ""
                            status = null
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_limpar,
                            ),
                        )
                    }
                    TextButton(
                        onClick = {
                            val problema = LegendasInternet
                                .salvarChave(context, chave)
                            if (problema == null) {
                                atual = chave.trim()
                                aberto = false
                            } else {
                                status = problema
                            }
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_salvar,
                            ),
                        )
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_cancelar,
                        ),
                    )
                }
            },
        )
    }
}

// INKVERSE pacote 316: editor de uma linha da
// tela Torrent (porta e endereco do proxy).
// mostrarValor falso nao expoe o endereco, que
// pode ter usuario e senha, no resumo da lista.
@Composable
private fun EditorTorrentTexto(
    titulo: String,
    chave: String,
    ajuda: String,
    mostrarValor: Boolean,
    salvar: (Context, String) -> String?,
) {
    val context = LocalContext.current
    var atual by remember {
        mutableStateOf(PlayerPreferencias.textoLivre(context, chave))
    }
    var aberto by remember { mutableStateOf(false) }
    var texto by remember { mutableStateOf("") }
    var erro by remember { mutableStateOf<String?>(null) }
    TextPreferenceWidget(
        title = titulo,
        subtitle = when {
            atual.isBlank() -> stringResource(MR.strings.ink_vazio)
            mostrarValor -> atual
            else -> stringResource(
                MR.strings.ink_torrent_proxy_guardado,
            )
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
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true,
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
                        Text(text = stringResource(MR.strings.ink_limpar))
                    }
                    TextButton(
                        onClick = {
                            val problema = salvar(context, texto)
                            if (problema == null) {
                                atual = texto.trim()
                                aberto = false
                            } else {
                                erro = problema
                            }
                        },
                    ) {
                        Text(text = stringResource(MR.strings.ink_salvar))
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = stringResource(MR.strings.ink_cancelar))
                }
            },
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
            0 -> stringResource(MR.strings.ink_vazio)
            1 -> stringResource(MR.strings.ink_1_linha_guardada)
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
                        Text(text = stringResource(MR.strings.ink_limpar))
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
                        Text(text = stringResource(MR.strings.ink_salvar))
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = stringResource(MR.strings.ink_cancelar))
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
        title = stringResource(MR.strings.ink_editar_mpv_conf),
        subtitle = when (quantidade) {
            0 -> stringResource(MR.strings.ink_vazio_vale_o_padrao_do_app)
            1 -> stringResource(MR.strings.ink_1_opcao_sua_valendo_na_abertura_do)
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
                        Text(text = stringResource(MR.strings.ink_limpar))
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
                        Text(text = stringResource(MR.strings.ink_salvar))
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}

// INKVERSE pacote 354: arquivos MPV do usuario na
// pasta mpv-config. Mostra a pasta e o estado de cada
// arquivo, importa mpv.conf/input.conf validando antes
// de gravar (invalido nao grava e mantem o que ja
// estava la) e remove os dois. Arquivo invalido na
// pasta e ignorado pelo player, com o motivo aqui.
@Composable
private fun ArquivosMpvUsuario() {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var recarregar by remember { mutableStateOf(0) }
    var aviso by remember { mutableStateOf<String?>(null) }
    val estadoMpv = remember(recarregar) {
        MpvConfigUsuario.estadoMpvConf(context)
    }
    val estadoInput = remember(recarregar) {
        MpvConfigUsuario.estadoInputConf(context)
    }
    fun importar(nome: String, uri: Uri?) {
        if (uri == null) return
        escopo.launch {
            val resultado = withContext(Dispatchers.IO) {
                val texto = runCatching {
                    context.contentResolver
                        .openInputStream(uri)
                        ?.use { entrada ->
                            val bytes = entrada.readBytes()
                            if (bytes.size > 64 * 1024) {
                                null
                            } else {
                                String(bytes, Charsets.UTF_8)
                            }
                        }
                }.getOrNull()
                if (texto == null) {
                    "nao deu pra ler o arquivo escolhido"
                } else {
                    MpvConfigUsuario.importar(
                        context,
                        nome,
                        texto,
                    )
                }
            }
            aviso = resultado
            recarregar++
        }
    }
    val escolherMpv = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument(),
    ) { uri ->
        importar(MpvConfigUsuario.NOME_MPV_CONF, uri)
    }
    val escolherInput = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument(),
    ) { uri ->
        importar(MpvConfigUsuario.NOME_INPUT_CONF, uri)
    }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Text(
            text = stringResource(
                MR.strings.ink_arquivos_mpv_usuario,
            ),
            style = MaterialTheme.typography.bodyLarge,
        )
        Text(
            text = stringResource(
                MR.strings.ink_arquivos_mpv_usuario_ajuda,
            ) + "\n" + MpvConfigUsuario.caminhoTexto(context),
            style = MaterialTheme.typography.bodySmall,
        )
        Text(
            text = linhaEstadoArquivo(estadoMpv),
            style = MaterialTheme.typography.bodySmall,
        )
        Text(
            text = linhaEstadoArquivo(estadoInput),
            style = MaterialTheme.typography.bodySmall,
        )
        aviso?.let { mensagem ->
            Text(
                text = mensagem,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error,
            )
        }
        Row {
            TextButton(
                onClick = {
                    escolherMpv.launch(arrayOf("*/*"))
                },
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_importar_mpv_conf,
                    ),
                )
            }
            TextButton(
                onClick = {
                    escolherInput.launch(arrayOf("*/*"))
                },
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_importar_input_conf,
                    ),
                )
            }
            TextButton(
                onClick = {
                    MpvConfigUsuario.remover(context)
                    aviso = null
                    recarregar++
                },
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_remover_arquivos_mpv,
                    ),
                )
            }
        }
    }
}

@Composable
private fun linhaEstadoArquivo(
    estado: MpvConfigUsuario.Estado,
): String {
    return when {
        !estado.presente ->
            estado.nome + ": " +
                stringResource(MR.strings.ink_arquivo_mpv_ausente)
        estado.valido ->
            estado.nome + ": " +
                stringResource(MR.strings.ink_arquivo_mpv_valendo) +
                " (" + estado.detalhe + ")"
        else ->
            estado.nome + ": " +
                stringResource(MR.strings.ink_arquivo_mpv_ignorado) +
                " - " + estado.detalhe
    }
}

// INKVERSE pacote 350: editor da ordem dos
// botoes do player por regiao, igual ao
// editor do AniZen (Apache 2.0, adaptado com
// credito): arrastar pela alca reordena,
// tocar no menos tira da fileira, a paleta
// de disponiveis adiciona e botao que esta
// na outra fileira fica apagado. Aqui as
// regioes sao as duas fileiras reais do
// player: cima e baixo.
@Composable
private fun EditorBotoesPlayer() {
    val context = LocalContext.current
    var topo by remember {
        mutableStateOf(
            PlayerPreferencias.botoesTopoPlayer(context),
        )
    }
    var baixo by remember {
        mutableStateOf(
            PlayerPreferencias.botoesBaixoPlayer(context),
        )
    }
    fun salvar(
        novoTopo: List<String>,
        novoBaixo: List<String>,
    ) {
        topo = novoTopo
        baixo = novoBaixo
        PlayerPreferencias.salvarBotoesPlayer(
            context,
            novoTopo,
            novoBaixo,
        )
    }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Text(
            text = stringResource(
                MR.strings.ink_ordem_botoes_player_ajuda,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(12.dp))
        RegiaoBotoesPlayer(
            titulo = stringResource(
                MR.strings.ink_botoes_topo_player,
            ),
            botoes = topo,
            outraFileira = baixo,
            onMudar = { salvar(it, baixo) },
        )
        Spacer(Modifier.height(16.dp))
        RegiaoBotoesPlayer(
            titulo = stringResource(
                MR.strings.ink_botoes_baixo_player,
            ),
            botoes = baixo,
            outraFileira = topo,
            onMudar = { salvar(topo, it) },
        )
        Spacer(Modifier.height(8.dp))
        TextButton(
            onClick = {
                PlayerPreferencias
                    .restaurarBotoesPlayer(context)
                topo = PlayerPreferencias
                    .botoesTopoPlayer(context)
                baixo = PlayerPreferencias
                    .botoesBaixoPlayer(context)
            },
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Refresh,
                contentDescription = null,
                modifier = Modifier.size(18.dp),
            )
            Spacer(Modifier.width(8.dp))
            Text(
                text = stringResource(
                    MR.strings.ink_restaurar_padrao_botoes,
                ),
            )
        }
    }
}

@Composable
private fun RegiaoBotoesPlayer(
    titulo: String,
    botoes: List<String>,
    outraFileira: List<String>,
    onMudar: (List<String>) -> Unit,
) {
    Text(
        text = titulo,
        style = MaterialTheme.typography.labelLarge,
        color = MaterialTheme.colorScheme.primary,
    )
    Spacer(Modifier.height(6.dp))
    if (botoes.isEmpty()) {
        Text(
            text = stringResource(
                MR.strings.ink_nenhum_botao_fileira,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
    ReorderableColumn(
        list = botoes,
        onSettle = { de, para ->
            onMudar(
                botoes.toMutableList().apply {
                    add(para, removeAt(de))
                },
            )
        },
    ) { _, botao, _ ->
        key(botao) {
            ReorderableItem {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(
                            MaterialTheme.colorScheme
                                .surfaceVariant,
                        )
                        .padding(
                            horizontal = 8.dp,
                            vertical = 4.dp,
                        ),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = MaterialSymbols
                            .Rounded.DragHandle,
                        contentDescription = null,
                        modifier = Modifier.draggableHandle(),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = nomeBotaoPlayer(botao),
                        modifier = Modifier.weight(1f),
                        style = MaterialTheme
                            .typography.bodyMedium,
                    )
                    IconButton(
                        onClick = { onMudar(botoes - botao) },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols
                                .Rounded.Remove,
                            contentDescription = null,
                        )
                    }
                }
            }
            Spacer(Modifier.height(6.dp))
        }
    }
    val disponiveis =
        PlayerPreferencias.botoesDisponiveisPlayer(botoes)
    if (disponiveis.isNotEmpty()) {
        Spacer(Modifier.height(4.dp))
        Text(
            text = stringResource(
                MR.strings.ink_botoes_disponiveis,
            ),
            style = MaterialTheme.typography.labelMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        disponiveis.forEach { botao ->
            val naOutra = botao in outraFileira
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .alpha(if (naOutra) 0.38f else 1f)
                    .clickable(enabled = !naOutra) {
                        onMudar(botoes + botao)
                    }
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Add,
                    contentDescription = null,
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = nomeBotaoPlayer(botao),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
    }
}

@Composable
private fun nomeBotaoPlayer(botao: String): String {
    return when (botao) {
        "transmitir" -> stringResource(
            MR.strings.ink_botao_transmitir,
        )
        "hq" -> stringResource(MR.strings.ink_botao_hq)
        "velocidade" -> stringResource(
            MR.strings.ink_botao_velocidade,
        )
        "bloquear" -> stringResource(MR.strings.ink_bloquear)
        "episodios" -> stringResource(MR.strings.ink_episodios)
        "audio_legendas" -> stringResource(
            MR.strings.ink_audio_e_legendas,
        )
        "proximo" -> stringResource(MR.strings.ink_proximo_ep)
        else -> stringResource(MR.strings.ink_mais_opcoes)
    }
}
