#!/usr/bin/env python3
# INKVERSE pacote 234 - Etapa 7 personalizacao
# visual fina (quarta fatia). Etapa 6 dispensada
# pelo Jefferson e nao implementada. Conta por
# ultimo: preferencias so neste aparelho. Exige a
# secao do pacote 233 no CHANGELOG e aborta sem
# escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'docs/architecture/INKVERSE-VISUAL-FINO-234.md': '# INKVERSE — Etapa 7: personalizacao visual fina (pacote 234)\n\nQuarta fatia da Etapa 7, na fila do pacote 233.\nA Etapa 6 foi dispensada pelo Jefferson em\n2026-12-31 e nao deve ser implementada. Conta por\nultimo: preferencias guardadas so neste aparelho,\nsem sincronizacao simulada.\n\n## O que entrou\n\n- Configuracoes > Aparencia > Personalizacao\n  visual: densidade da interface de 85% a 115%\n  e tamanho do texto de 85% a 130%, em passos\n  de 5%, com previa ao vivo e restaurar padrao.\n- O padrao dos dois e 100%: quem nao mexer ve\n  exatamente o visual aprovado nos prints. A\n  densidade multiplica a densidade da tela e o\n  tamanho do texto multiplica a escala de fonte\n  do sistema, sem apagar a acessibilidade dele.\n- Vale nas telas do app pelo tema global. O\n  player mantem o controle proprio de tamanho\n  dos textos e botoes que ja existia.\n\n## Fila da Etapa 7\n\n1. Perfil local editavel (pacote 231).\n2. Home configuravel (pacote 232).\n3. Preferencias de conteudo (pacote 233).\n4. Personalizacao visual fina (este pacote).\n5. Recomendacoes controladas: desligar\n   personalizacao e limpar dados locais.\n'}

EDICOES = {'app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt': [('    val contentTypes: Preference<String> =\n        preferenceStore.getString("pref_content_types", "")\n', '    val contentTypes: Preference<String> =\n        preferenceStore.getString("pref_content_types", "")\n\n    // INKVERSE pacote 234 (Etapa 7): personalizacao\n    // visual fina. 100 = visual aprovado nos prints.\n    val visualDensityPercent: Preference<Int> =\n        preferenceStore.getInt("pref_visual_density_percent", 100)\n    val textSizePercent: Preference<Int> =\n        preferenceStore.getInt("pref_text_size_percent", 100)\n')], 'app/src/main/java/eu/kanade/presentation/theme/TachiyomiTheme.kt': [('import androidx.compose.ui.platform.LocalContext\n', 'import androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.platform.LocalDensity\nimport androidx.compose.ui.unit.Density\n'), ('    val appLayout by uiPreferences.appLayout.collectAsState()\n', '    val appLayout by uiPreferences.appLayout.collectAsState()\n    val densidadePercentual by uiPreferences\n        .visualDensityPercent.collectAsState()\n    val textoPercentual by uiPreferences\n        .textSizePercent.collectAsState()\n'), ('                MaterialTheme(\n                    colorScheme = esquema,\n                    typography = tipografia,\n                    shapes = appLayout.formas(),\n                    content = content,\n                )\n', '                // INKVERSE pacote 234 (Etapa 7): densidade\n                // e texto finos; 100% mantem o visual dos\n                // prints e a escala de fonte do sistema.\n                val densidadeBase = LocalDensity.current\n                val densidade = remember(\n                    densidadeBase,\n                    densidadePercentual,\n                    textoPercentual,\n                ) {\n                    Density(\n                        density = densidadeBase.density *\n                            densidadePercentual / 100f,\n                        fontScale = densidadeBase.fontScale *\n                            textoPercentual / 100f,\n                    )\n                }\n                CompositionLocalProvider(\n                    LocalDensity provides densidade,\n                ) {\n                    MaterialTheme(\n                        colorScheme = esquema,\n                        typography = tipografia,\n                        shapes = appLayout.formas(),\n                        content = content,\n                    )\n                }\n')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAppearanceScreen.kt': [('import androidx.compose.material3.Icon\n', 'import androidx.compose.material3.Card\nimport androidx.compose.material3.Icon\n'), ('            getHomeGroup(uiPreferences = uiPreferences),\n            getContentGroup(uiPreferences = uiPreferences),\n', '            getHomeGroup(uiPreferences = uiPreferences),\n            getVisualGroup(uiPreferences = uiPreferences),\n            getContentGroup(uiPreferences = uiPreferences),\n'), ('    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo que influenciam o Para voce local.\n    @Composable\n    private fun getContentGroup(\n', '    // INKVERSE pacote 234 (Etapa 7): densidade e\n    // tamanho de texto com previa ao vivo. O tema\n    // global aplica na hora, inclusive nesta tela.\n    @Composable\n    private fun getVisualGroup(\n        uiPreferences: UiPreferences,\n    ): Preference.PreferenceGroup {\n        val densidade by uiPreferences.visualDensityPercent\n            .collectAsState()\n        val texto by uiPreferences.textSizePercent\n            .collectAsState()\n        return Preference.PreferenceGroup(\n            title = stringResource(MR.strings.ink_visual_titulo),\n            preferenceItems = listOf(\n                Preference.PreferenceItem.SliderPreference(\n                    preference = uiPreferences.visualDensityPercent,\n                    title = stringResource(\n                        MR.strings.ink_visual_densidade,\n                    ),\n                    subtitle = stringResource(\n                        MR.strings.ink_visual_densidade_resumo,\n                    ),\n                    valueText = { "$it%" },\n                    valueRange = 85..115 step 5,\n                ),\n                Preference.PreferenceItem.SliderPreference(\n                    preference = uiPreferences.textSizePercent,\n                    title = stringResource(\n                        MR.strings.ink_visual_texto,\n                    ),\n                    subtitle = stringResource(\n                        MR.strings.ink_visual_texto_resumo,\n                    ),\n                    valueText = { "$it%" },\n                    valueRange = 85..130 step 5,\n                ),\n                Preference.PreferenceItem.CustomPreference(\n                    title = stringResource(\n                        MR.strings.ink_visual_previa,\n                    ),\n                ) {\n                    Column {\n                        Text(\n                            text = stringResource(\n                                MR.strings.ink_visual_resumo,\n                            ),\n                            style = MaterialTheme\n                                .typography.bodySmall,\n                        )\n                        Card(\n                            modifier = Modifier\n                                .fillMaxWidth()\n                                .padding(top = 12.dp),\n                        ) {\n                            Column(\n                                modifier = Modifier.padding(16.dp),\n                            ) {\n                                Text(\n                                    text = stringResource(\n                                        MR.strings\n                                            .ink_visual_previa_titulo,\n                                    ),\n                                    style = MaterialTheme\n                                        .typography.titleMedium,\n                                )\n                                Text(\n                                    text = stringResource(\n                                        MR.strings\n                                            .ink_visual_previa_texto,\n                                    ),\n                                    style = MaterialTheme\n                                        .typography.bodyMedium,\n                                    modifier = Modifier\n                                        .padding(top = 4.dp),\n                                )\n                                Row(\n                                    modifier = Modifier\n                                        .fillMaxWidth()\n                                        .padding(top = 8.dp),\n                                    verticalAlignment =\n                                    Alignment.CenterVertically,\n                                ) {\n                                    Text(\n                                        text = "$densidade% · $texto%",\n                                        style = MaterialTheme\n                                            .typography.bodySmall,\n                                        modifier = Modifier.weight(1f),\n                                    )\n                                    TextButton(\n                                        onClick = {\n                                            uiPreferences\n                                                .visualDensityPercent\n                                                .set(100)\n                                            uiPreferences\n                                                .textSizePercent\n                                                .set(100)\n                                        },\n                                    ) {\n                                        Text(\n                                            stringResource(\n                                                MR.strings\n                                                    .ink_home_restaurar_padrao,\n                                            ),\n                                        )\n                                    }\n                                }\n                            }\n                        }\n                    }\n                },\n            ),\n        )\n    }\n\n    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo que influenciam o Para voce local.\n    @Composable\n    private fun getContentGroup(\n')]}

TEXTOS = {'i18n/src/commonMain/moko-resources/base/strings.xml': [('ink_visual_titulo', 'Visual personalization'), ('ink_visual_resumo', '100% keeps the current look. Changes apply right away and stay only on this device.'), ('ink_visual_densidade', 'Interface density'), ('ink_visual_densidade_resumo', 'Spacing and size of interface elements'), ('ink_visual_texto', 'Text size'), ('ink_visual_texto_resumo', 'On top of the system font size'), ('ink_visual_previa', 'Preview'), ('ink_visual_previa_titulo', 'Your universe'), ('ink_visual_previa_texto', 'Continue reading and watching where you left off.')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('ink_visual_titulo', 'Personalização visual'), ('ink_visual_resumo', '100% mantém o visual atual. As mudanças valem na hora e ficam só neste aparelho.'), ('ink_visual_densidade', 'Densidade da interface'), ('ink_visual_densidade_resumo', 'Espaçamento e tamanho dos elementos da tela'), ('ink_visual_texto', 'Tamanho do texto'), ('ink_visual_texto_resumo', 'Por cima do tamanho de fonte do sistema'), ('ink_visual_previa', 'Prévia'), ('ink_visual_previa_titulo', 'Seu universo'), ('ink_visual_previa_texto', 'Continue lendo e assistindo de onde parou.')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('ink_visual_titulo', 'Personalização visual'), ('ink_visual_resumo', '100% mantém o visual atual. As mudanças valem na hora e ficam só neste aparelho.'), ('ink_visual_densidade', 'Densidade da interface'), ('ink_visual_densidade_resumo', 'Espaçamento e tamanho dos elementos da tela'), ('ink_visual_texto', 'Tamanho do texto'), ('ink_visual_texto_resumo', 'Por cima do tamanho de fonte do sistema'), ('ink_visual_previa', 'Prévia'), ('ink_visual_previa_titulo', 'Seu universo'), ('ink_visual_previa_texto', 'Continue lendo e assistindo de onde parou.')]}

NOVIDADE_PT = '- Personalização visual fina chegou em Configurações → Aparência: densidade da interface e tamanho do texto com prévia ao vivo, guardados só neste aparelho.\n'
NOVIDADE_EN = '- Fine visual personalization arrived in Settings → Appearance: interface density and text size with a live preview, stored only on this device.\n'

SECAO_CHANGELOG = '\n## INKVERSE pacote 234 — Etapa 7 personalizacao visual fina\n\nQuarta fatia da Etapa 7, na fila do pacote 233\n(documento em\ndocs/architecture/INKVERSE-VISUAL-FINO-234.md;\na Etapa 6 foi dispensada pelo Jefferson em\n2026-12-31 e nao deve ser implementada).\nConfiguracoes > Aparencia > Personalizacao\nvisual: densidade da interface de 85% a 115% e\ntamanho do texto de 85% a 130%, em passos de 5%,\ncom previa ao vivo e restaurar padrao. O padrao\ndos dois e 100%, entao quem nao mexer ve\nexatamente o visual aprovado nos prints; a\ndensidade multiplica a densidade da tela e o\ntexto multiplica a escala de fonte do sistema,\nvalendo nas telas do app pelo tema global (o\nplayer mantem o controle proprio de tamanho).\nConta por ultimo (decisao dele de 2026-12-31):\nguardado so neste aparelho, sem sincronizacao\nsimulada. Fila da etapa: recomendacoes\ncontroladas. Sem migracao, sem apagar dado;\nNOVIDADES anotado pt+en.\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "Personalização visual fina chegou" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 234 -->",
        texto,
        count=1,
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n",
            "## Português\n\n" + NOVIDADE_PT,
            1,
        )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n",
            "## English\n\n" + NOVIDADE_EN,
            1,
        )
    return texto


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 233" not in texto_changelog:
        print(
            "Pacote 234 aguardando: o pacote 233 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 233."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 234 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 234 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    for caminho, pares in TEXTOS.items():
        texto = ler(caminho)
        for nome, valor in pares:
            if 'name="' + nome + '"' in texto:
                continue
            linha = [
                linha
                for linha in texto.splitlines()
                if "ink_conteudo_preferencias" in linha
                and "ink_conteudo_resumo" not in linha
            ]
            if len(linha) != 1:
                print(
                    "Pacote 234 abortado: ancora de texto "
                    "nao unica em " + caminho
                )
                return 1
            texto = texto.replace(
                linha[0],
                linha[0]
                + '\n    <string name="'
                + nome
                + '">'
                + valor
                + "</string>",
                1,
            )
        arquivos[caminho] = texto

    arquivos["NOVIDADES.md"] = novidades(ler("NOVIDADES.md"))

    if "## INKVERSE pacote 234" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 234 aplicado: personalizacao visual fina.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
