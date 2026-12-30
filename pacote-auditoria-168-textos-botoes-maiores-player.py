#!/usr/bin/env python3
# INKVERSE pacote 168 - item 54 do PDF de sugestoes:
# textos e botoes maiores no player. Opcao "Tamanho
# dos textos e botoes do player" em Configuracoes ->
# Player -> Botoes customizados e layout: Normal
# (padrao, tamanho de sempre), Grande e Muito grande.
# A escala entra na densidade so da tela do player,
# entao botoes, textos, barra de tempo, botoes
# customizados, folhas e alvos de toque crescem
# juntos na mesma proporcao, sem redesenhar cada
# peca e sem cobrir o video (AndroidView em tela
# cheia e gestos em pixels nao mudam). A fileira de
# baixo ja rola na horizontal, entao nao estoura a
# largura. Construido sobre o main com 11-167, sem
# desfazer nada. Idempotente e de estado parcial:
# confere tudo antes de escrever; ancora ausente ou
# repetida aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

EDITS = {'app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt': [('    val modoNoiteVolume: Boolean = false,\n)', '    val modoNoiteVolume: Boolean = false,\n    // INKVERSE pacote 168 (item 54 do PDF): tamanho dos\n    // textos e botoes do player. "normal" (padrao) e o\n    // tamanho de sempre; "grande" e "muito_grande" crescem\n    // botoes, textos, barra de tempo e alvos de toque\n    // juntos, sem mudar o video.\n    val tamanhoControles: String = "normal",\n)'), ('            modoNoiteVolume = guardado.getBoolean(\n                "modo_noite_volume",\n                false,\n            ),\n        )', '            modoNoiteVolume = guardado.getBoolean(\n                "modo_noite_volume",\n                false,\n            ),\n            tamanhoControles = (\n                guardado.getString("tamanho_controles", "normal")\n                    ?: "normal"\n                ).takeIf { it in TAMANHOS_CONTROLES } ?: "normal",\n        )'), ('    fun prefModoNoiteVolume(\n        context: Context,\n    ): Preference<Boolean> {\n        return prefInterruptor(\n            context,\n            "modo_noite_volume",\n            false,\n        )\n    }\n', '    fun prefModoNoiteVolume(\n        context: Context,\n    ): Preference<Boolean> {\n        return prefInterruptor(\n            context,\n            "modo_noite_volume",\n            false,\n        )\n    }\n\n    // INKVERSE pacote 168 (item 54 do PDF).\n    fun prefTamanhoControles(context: Context): Preference<String> {\n        return prefTexto(context, "tamanho_controles", "normal")\n    }\n\n    // Leitura direta pra abertura do player, igual a\n    // manterTelaLigada/pipAutomatico.\n    fun tamanhoControles(context: Context): String {\n        return (prefs(context).getString("tamanho_controles", "normal")\n            ?: "normal").takeIf { it in TAMANHOS_CONTROLES } ?: "normal"\n    }\n\n    // Quanto os controles crescem em cada tamanho. A escala\n    // vale pra densidade da tela do player: botao, texto,\n    // barra de tempo, folha e alvo de toque crescem juntos\n    // na mesma proporcao, sem redesenhar cada peca.\n    fun escalaControles(tamanho: String): Float {\n        return when (tamanho) {\n            "grande" -> 1.25f\n            "muito_grande" -> 1.45f\n            else -> 1f\n        }\n    }\n'), ('    private val QUALIDADES_PADRAO = setOf(0, 480, 720, 1080)\n', '    private val QUALIDADES_PADRAO = setOf(0, 480, 720, 1080)\n    private val TAMANHOS_CONTROLES =\n        setOf("normal", "grande", "muito_grande")\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt': [('import androidx.compose.runtime.Composable\nimport androidx.compose.runtime.DisposableEffect', 'import androidx.compose.runtime.Composable\nimport androidx.compose.runtime.CompositionLocalProvider\nimport androidx.compose.runtime.DisposableEffect'), ('import androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight', 'import androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.platform.LocalDensity\nimport androidx.compose.ui.text.font.FontWeight'), ('import androidx.compose.ui.unit.dp\nimport androidx.compose.ui.viewinterop.AndroidView', 'import androidx.compose.ui.unit.Density\nimport androidx.compose.ui.unit.dp\nimport androidx.compose.ui.viewinterop.AndroidView'), ('                TelaPlayerInkverse(\n                    uriInicial = uriInicial,\n                    tituloInicial = tituloInicial,\n                    headersIniciais = headersIniciais,\n                    legendasIniciais = legendasIniciais,\n                    audiosIniciais = audiosIniciais,\n                    mpvArgsIniciais = mpvArgsIniciais,\n                    timestampsIniciais = timestampsIniciais,\n                    animeId = animeIdInicial,\n                    episodioId = episodioIdInicial,\n                    posicaoInicialMs = posicaoInicial,\n                    animeUrl = animeUrlInicial,\n                    animeTitulo = animeTituloInicial,\n                    servidorPreferido = servidorInicial,\n                    qualidadePreferida = qualidadeInicial,\n                    ordemCrescente = ordemCrescenteInicial,\n                    fonteId = fonteIdInicial,\n                    onVoltar = { finish() },\n                )', '                // INKVERSE pacote 168 (item 54 do PDF):\n                // textos e botoes maiores no player. A escala\n                // entra na densidade so desta tela: botoes,\n                // textos, barra de tempo, botoes customizados,\n                // folhas e alvos de toque crescem juntos na\n                // mesma proporcao. O video (AndroidView em\n                // tela cheia) e os gestos em pixels nao mudam;\n                // "normal" mantem a densidade de sempre.\n                val escalaControles = PlayerPreferencias\n                    .escalaControles(\n                        PlayerPreferencias.tamanhoControles(this),\n                    )\n                val densidade = LocalDensity.current\n                CompositionLocalProvider(\n                    LocalDensity provides Density(\n                        density = densidade.density * escalaControles,\n                        fontScale = densidade.fontScale,\n                    ),\n                ) {\n                    TelaPlayerInkverse(\n                        uriInicial = uriInicial,\n                        tituloInicial = tituloInicial,\n                        headersIniciais = headersIniciais,\n                        legendasIniciais = legendasIniciais,\n                        audiosIniciais = audiosIniciais,\n                        mpvArgsIniciais = mpvArgsIniciais,\n                        timestampsIniciais = timestampsIniciais,\n                        animeId = animeIdInicial,\n                        episodioId = episodioIdInicial,\n                        posicaoInicialMs = posicaoInicial,\n                        animeUrl = animeUrlInicial,\n                        animeTitulo = animeTituloInicial,\n                        servidorPreferido = servidorInicial,\n                        qualidadePreferida = qualidadeInicial,\n                        ordemCrescente = ordemCrescenteInicial,\n                        fonteId = fonteIdInicial,\n                        onVoltar = { finish() },\n                    )\n                }')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt': [('            Preference.PreferenceGroup(\n                title = stringResource(MR.strings.ink_botoes_customizados_e_layout),\n                preferenceItems = listOf(\n                    Preference.PreferenceItem.SwitchPreference(\n                        preference =\n                        PlayerPreferencias.prefMostrarPilula85(context),', '            Preference.PreferenceGroup(\n                title = stringResource(MR.strings.ink_botoes_customizados_e_layout),\n                preferenceItems = listOf(\n                    // INKVERSE pacote 168 (item 54 do PDF):\n                    // tamanho dos textos e botoes do player.\n                    Preference.PreferenceItem.ListPreference(\n                        preference = PlayerPreferencias\n                            .prefTamanhoControles(context),\n                        entries = mapOf(\n                            "normal" to stringResource(\n                                MR.strings.ink_normal_padrao,\n                            ),\n                            "grande" to stringResource(\n                                MR.strings.ink_controles_grandes,\n                            ),\n                            "muito_grande" to stringResource(\n                                MR.strings\n                                    .ink_controles_muito_grandes,\n                            ),\n                        ),\n                        title = stringResource(\n                            MR.strings.ink_tamanho_controles_player,\n                        ),\n                        subtitle = stringResource(\n                            MR.strings.ink_tamanho_controles_resumo,\n                        ),\n                    ),\n                    Preference.PreferenceItem.SwitchPreference(\n                        preference =\n                        PlayerPreferencias.prefMostrarPilula85(context),')], 'i18n/src/commonMain/moko-resources/base/strings.xml': [('</resources>\n', '    <string name="ink_tamanho_controles_player">Player text and button size</string>\n    <string name="ink_tamanho_controles_resumo">Buttons, labels, the seek bar and touch targets grow together, including custom buttons and player sheets. The video does not change</string>\n    <string name="ink_controles_grandes">Large</string>\n    <string name="ink_controles_muito_grandes">Extra large</string>\n</resources>\n')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('</resources>\n', '    <string name="ink_tamanho_controles_player">Tamanho dos textos e botões do player</string>\n    <string name="ink_tamanho_controles_resumo">Botões, textos, barra de tempo e alvos de toque crescem juntos, inclusive os botões customizados e as folhas do player. O vídeo não muda</string>\n    <string name="ink_controles_grandes">Grande</string>\n    <string name="ink_controles_muito_grandes">Muito grande</string>\n</resources>\n')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('</resources>\n', '    <string name="ink_tamanho_controles_player">Tamanho dos textos e botões do player</string>\n    <string name="ink_tamanho_controles_resumo">Botões, textos, barra de tempo e alvos de toque crescem juntos, inclusive os botões customizados e as folhas do player. O vídeo não muda</string>\n    <string name="ink_controles_grandes">Grande</string>\n    <string name="ink_controles_muito_grandes">Muito grande</string>\n</resources>\n')]}

CHANGELOG_SECTION = '\n## INKVERSE pacote 168 — textos e botões maiores no player (item 54 do PDF)\n\n- Nova opção "Tamanho dos textos e botões do player" em Configurações -> Player: Normal (padrão, o tamanho de sempre), Grande ou Muito grande. Botões, textos, barra de tempo, botões customizados, folhas do player e alvos de toque crescem juntos na mesma proporção, sem mudar o vídeo.\n'


def abortar(mensagem):
    print("ABORTADO sem escrever nada: " + mensagem)
    sys.exit(1)


def ler(relativo):
    caminho = ROOT / relativo
    if not caminho.exists():
        abortar("arquivo nao encontrado: " + relativo)
    return caminho.read_text(encoding="utf-8")


def main():
    changelog = ler("CHANGELOG.md")
    if "INKVERSE pacote 167" not in changelog:
        abortar("pacote 167 ainda nao aplicado")
    planejados = {}
    for relativo, edicoes in EDITS.items():
        texto = ler(relativo)
        for antigo, novo in edicoes:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                abortar(
                    "ancora ausente ou repetida em "
                    + relativo
                    + ": "
                    + antigo[:80].replace("\n", " / "),
                )
            texto = texto.replace(antigo, novo, 1)
        planejados[relativo] = texto
    if "INKVERSE pacote 168" not in changelog:
        if not changelog.endswith("\n"):
            changelog += "\n"
        changelog += CHANGELOG_SECTION
    planejados["CHANGELOG.md"] = changelog
    for relativo, texto in planejados.items():
        caminho = ROOT / relativo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        if not caminho.exists() or \
                caminho.read_text(encoding="utf-8") != texto:
            caminho.write_text(texto, encoding="utf-8")
            print("aplicado: " + relativo)
        else:
            print("ja aplicado: " + relativo)
    print("pacote 168 ok")


if __name__ == "__main__":
    main()
