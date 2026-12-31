#!/usr/bin/env python3
# INKVERSE pacote 235 - Etapa 7 recomendacoes
# controladas (ultima fatia; com ele a Etapa 7
# fecha). Etapa 6 dispensada pelo Jefferson e nao
# implementada. Conta por ultimo: dados so neste
# aparelho. Exige a secao do pacote 234 no
# CHANGELOG e aborta sem escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'docs/architecture/INKVERSE-RECOMENDACOES-CONTROLADAS-235.md': '# INKVERSE — Etapa 7: recomendacoes controladas (pacote 235)\n\nUltima fatia da Etapa 7, na fila do pacote 234.\nA Etapa 6 foi dispensada pelo Jefferson em\n2026-12-31 e nao deve ser implementada. Conta por\nultimo: tudo guardado so neste aparelho, sem\nsincronizacao simulada. Com este pacote aplicado,\na Etapa 7 fecha.\n\n## O que entrou\n\n- Configuracoes > Aparencia > Recomendacoes:\n  interruptor de personalizacao do Para voce,\n  ligado por padrao como ja era. Desligado, nada\n  e coletado e a secao volta a ordem normal, igual\n  ao modo anonimo.\n- Limpar dados de recomendacao, com confirmacao:\n  apaga so as interacoes locais aprendidas (generos\n  do que ele leu e assistiu). Biblioteca, historico,\n  progresso e as preferencias de conteudo declaradas\n  nao sao tocados.\n- A limpeza grava o instante em que foi feita: o\n  historico antigo nao e recoletado sozinho; so\n  leitura e episodio novos, depois da limpeza,\n  voltam a alimentar o perfil.\n\n## Fila da Etapa 7\n\n1. Perfil local editavel (pacote 231).\n2. Home configuravel (pacote 232).\n3. Preferencias de conteudo (pacote 233).\n4. Personalizacao visual fina (pacote 234).\n5. Recomendacoes controladas (este pacote).\n\nEtapa 7 fechada com o 235 aplicado. Sync de\nperfil e preferencias so com a Etapa 2 concluida,\nconta por ultimo.\n'}

EDICOES = {'app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt': [('import dev.zacsweers.metro.AppScope\n', 'import app.inkverse.feature.home.discovery.PersistentHomePreferenceInteractionStore\nimport dev.zacsweers.metro.AppScope\n'), ('class UiPreferences(\n    preferenceStore: PreferenceStore,\n) {\n', 'class UiPreferences(\n    private val preferenceStore: PreferenceStore,\n) {\n'), ('    val textSizePercent: Preference<Int> =\n        preferenceStore.getInt("pref_text_size_percent", 100)\n', '    val textSizePercent: Preference<Int> =\n        preferenceStore.getInt("pref_text_size_percent", 100)\n\n    // INKVERSE pacote 235 (Etapa 7): recomendacoes\n    // controladas. Personalizacao ligada por padrao\n    // como ja era; desligada, nada e coletado e o\n    // Para voce volta a ordem normal.\n    val recommendationsPersonalization: Preference<Boolean> =\n        preferenceStore.getBoolean(\n            "pref_recommendations_personalization",\n            true,\n        )\n    val recommendationsClearedAt: Preference<Long> =\n        preferenceStore.getLong(\n            "pref_recommendations_cleared_at",\n            0L,\n        )\n\n    // Apaga so as interacoes locais aprendidas e marca\n    // o instante: historico antigo nao recoletado, so\n    // leitura/episodio novo alimenta o perfil de novo.\n    // Biblioteca, historico e progresso nao sao tocados.\n    fun clearRecommendationData() {\n        PersistentHomePreferenceInteractionStore(\n            preferenceStore,\n        ).clear()\n        recommendationsClearedAt.set(\n            System.currentTimeMillis(),\n        )\n    }\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/RecomendacoesInicioViewModel.kt': [('            "|" + anonimo + "|" + preferenciasConteudo()\n', '            "|" + anonimo + "|" + preferenciasConteudo() +\n            "|" + controleRecomendacoes()\n'), ('        if (anonimo || candidatosIds.isEmpty()) {\n', '        // INKVERSE pacote 235 (Etapa 7): personalizacao\n        // desligada nao coleta nem ranqueia, igual ao\n        // modo anonimo; a secao volta a ordem normal.\n        if (anonimo || candidatosIds.isEmpty() ||\n            !personalizacaoAtiva()\n        ) {\n'), ('        interacoes.forEach(interactionStore::append)\n', '        // INKVERSE pacote 235 (Etapa 7): depois de\n        // limpar os dados, o historico antigo nao e\n        // recoletado; so interacao nova entra.\n        val limpoEm = preferenceStore.getLong(\n            "pref_recommendations_cleared_at",\n            0L,\n        ).get()\n        interacoes\n            .filter { it.occurredAtEpochMs > limpoEm }\n            .forEach(interactionStore::append)\n'), ('    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo guardadas so neste aparelho.\n    private fun preferenciasConteudo(): String =\n', '    // INKVERSE pacote 235 (Etapa 7): controle da\n    // personalizacao guardado so neste aparelho.\n    private fun personalizacaoAtiva(): Boolean =\n        preferenceStore.getBoolean(\n            "pref_recommendations_personalization",\n            true,\n        ).get()\n\n    private fun controleRecomendacoes(): String =\n        personalizacaoAtiva().toString() + "|" +\n            preferenceStore.getLong(\n                "pref_recommendations_cleared_at",\n                0L,\n            ).get()\n\n    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo guardadas so neste aparelho.\n    private fun preferenciasConteudo(): String =\n')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAppearanceScreen.kt': [('import androidx.compose.material3.Card\n', 'import androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.Card\n'), ('            getVisualGroup(uiPreferences = uiPreferences),\n            getContentGroup(uiPreferences = uiPreferences),\n', '            getVisualGroup(uiPreferences = uiPreferences),\n            getContentGroup(uiPreferences = uiPreferences),\n            getRecommendationsGroup(\n                uiPreferences = uiPreferences,\n            ),\n'), ('    }\n}\n\n@Composable\nprivate fun LinhasOrdemInicio(\n', '    }\n\n    // INKVERSE pacote 235 (Etapa 7): recomendacoes\n    // controladas, ultima fatia da etapa.\n    @Composable\n    private fun getRecommendationsGroup(\n        uiPreferences: UiPreferences,\n    ): Preference.PreferenceGroup {\n        val context = LocalContext.current\n        var confirmarLimpar by remember {\n            mutableStateOf(false)\n        }\n        if (confirmarLimpar) {\n            AlertDialog(\n                onDismissRequest = {\n                    confirmarLimpar = false\n                },\n                title = {\n                    Text(\n                        stringResource(\n                            MR.strings\n                                .ink_recomendacoes_limpar_titulo,\n                        ),\n                    )\n                },\n                text = {\n                    Text(\n                        stringResource(\n                            MR.strings\n                                .ink_recomendacoes_limpar_texto,\n                        ),\n                    )\n                },\n                confirmButton = {\n                    TextButton(\n                        onClick = {\n                            confirmarLimpar = false\n                            uiPreferences\n                                .clearRecommendationData()\n                            context.toast(\n                                MR.strings\n                                    .ink_recomendacoes_limpo,\n                            )\n                        },\n                    ) {\n                        Text(\n                            stringResource(\n                                MR.strings\n                                    .ink_recomendacoes_limpar,\n                            ),\n                        )\n                    }\n                },\n                dismissButton = {\n                    TextButton(\n                        onClick = {\n                            confirmarLimpar = false\n                        },\n                    ) {\n                        Text(\n                            stringResource(\n                                MR.strings\n                                    .ink_recomendacoes_cancelar,\n                            ),\n                        )\n                    }\n                },\n            )\n        }\n        return Preference.PreferenceGroup(\n            title = stringResource(\n                MR.strings.ink_recomendacoes_titulo,\n            ),\n            preferenceItems = listOf(\n                Preference.PreferenceItem.SwitchPreference(\n                    preference = uiPreferences\n                        .recommendationsPersonalization,\n                    title = stringResource(\n                        MR.strings\n                            .ink_recomendacoes_personalizacao,\n                    ),\n                    subtitle = stringResource(\n                        MR.strings\n                            .ink_recomendacoes_personalizacao_resumo,\n                    ),\n                ),\n                Preference.PreferenceItem.CustomPreference(\n                    title = stringResource(\n                        MR.strings.ink_recomendacoes_limpar,\n                    ),\n                ) {\n                    Column {\n                        Text(\n                            text = stringResource(\n                                MR.strings\n                                    .ink_recomendacoes_limpar_resumo,\n                            ),\n                            style = MaterialTheme\n                                .typography.bodySmall,\n                        )\n                        TextButton(\n                            onClick = {\n                                confirmarLimpar = true\n                            },\n                        ) {\n                            Text(\n                                stringResource(\n                                    MR.strings\n                                        .ink_recomendacoes_limpar,\n                                ),\n                            )\n                        }\n                    }\n                },\n            ),\n        )\n    }\n}\n\n@Composable\nprivate fun LinhasOrdemInicio(\n')]}

TEXTOS = {'i18n/src/commonMain/moko-resources/base/strings.xml': [('ink_recomendacoes_titulo', 'Recommendations'), ('ink_recomendacoes_personalizacao', 'Personalize For you'), ('ink_recomendacoes_personalizacao_resumo', 'Uses genres from what you read and watch, only on this device. Off, nothing is collected and the section keeps its normal order.'), ('ink_recomendacoes_limpar', 'Clear recommendation data'), ('ink_recomendacoes_limpar_resumo', 'Erases only the learned local data. Your library, history, progress and content preferences stay untouched.'), ('ink_recomendacoes_limpar_titulo', 'Clear recommendation data?'), ('ink_recomendacoes_limpar_texto', 'The learned genres are erased from this device. Old history will not be collected again; only new reading and episodes will feed recommendations again.'), ('ink_recomendacoes_cancelar', 'Cancel'), ('ink_recomendacoes_limpo', 'Recommendation data cleared')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('ink_recomendacoes_titulo', 'Recomendações'), ('ink_recomendacoes_personalizacao', 'Personalizar o Para você'), ('ink_recomendacoes_personalizacao_resumo', 'Usa os gêneros do que você lê e assiste, só neste aparelho. Desligado, nada é coletado e a seção fica na ordem normal.'), ('ink_recomendacoes_limpar', 'Limpar dados de recomendação'), ('ink_recomendacoes_limpar_resumo', 'Apaga só os dados locais aprendidos. Biblioteca, histórico, progresso e preferências de conteúdo ficam intactos.'), ('ink_recomendacoes_limpar_titulo', 'Limpar dados de recomendação?'), ('ink_recomendacoes_limpar_texto', 'Os gêneros aprendidos são apagados deste aparelho. O histórico antigo não é coletado de novo; só leitura e episódios novos voltam a alimentar as recomendações.'), ('ink_recomendacoes_cancelar', 'Cancelar'), ('ink_recomendacoes_limpo', 'Dados de recomendação limpos')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('ink_recomendacoes_titulo', 'Recomendações'), ('ink_recomendacoes_personalizacao', 'Personalizar o Para você'), ('ink_recomendacoes_personalizacao_resumo', 'Usa os gêneros do que você lê e assiste, só neste aparelho. Desligado, nada é coletado e a seção fica na ordem normal.'), ('ink_recomendacoes_limpar', 'Limpar dados de recomendação'), ('ink_recomendacoes_limpar_resumo', 'Apaga só os dados locais aprendidos. Biblioteca, histórico, progresso e preferências de conteúdo ficam intactos.'), ('ink_recomendacoes_limpar_titulo', 'Limpar dados de recomendação?'), ('ink_recomendacoes_limpar_texto', 'Os gêneros aprendidos são apagados deste aparelho. O histórico antigo não é coletado de novo; só leitura e episódios novos voltam a alimentar as recomendações.'), ('ink_recomendacoes_cancelar', 'Cancelar'), ('ink_recomendacoes_limpo', 'Dados de recomendação limpos')]}

NOVIDADE_PT = '- Recomendações controladas em Configurações → Aparência: desligue a personalização do Para você e limpe os dados locais aprendidos, sem tocar na biblioteca, no histórico nem no progresso.\n'
NOVIDADE_EN = '- Controlled recommendations in Settings → Appearance: turn off For you personalization and clear the learned local data, without touching your library, history or progress.\n'

SECAO_CHANGELOG = '\n## INKVERSE pacote 235 — Etapa 7 recomendacoes controladas\n\nUltima fatia da Etapa 7, na fila do pacote 234\n(documento em\ndocs/architecture/INKVERSE-RECOMENDACOES-CONTROLADAS-235.md;\na Etapa 6 foi dispensada pelo Jefferson em\n2026-12-31 e nao deve ser implementada).\nConfiguracoes > Aparencia > Recomendacoes:\ninterruptor de personalizacao do Para voce,\nligado por padrao como ja era; desligado, nada e\ncoletado e a secao volta a ordem normal, igual ao\nmodo anonimo. Limpar dados de recomendacao, com\nconfirmacao, apaga so as interacoes locais\naprendidas e marca o instante da limpeza, entao o\nhistorico antigo nao e recoletado sozinho; so\nleitura e episodio novos alimentam o perfil de\nnovo. Biblioteca, historico, progresso e\npreferencias de conteudo nao sao tocados. Conta\npor ultimo (decisao dele de 2026-12-31): guardado\nso neste aparelho, sem sincronizacao simulada.\nCom este pacote a Etapa 7 fecha. Sem migracao;\nNOVIDADES anotado pt+en.\n'


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "Recomendações controladas em" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 235 -->",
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
    if "## INKVERSE pacote 234" not in texto_changelog:
        print(
            "Pacote 235 aguardando: o pacote 234 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 234."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 235 abortado: arquivo novo ja "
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
                    "Pacote 235 abortado: ancora nao unica "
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
                if "ink_visual_titulo" in linha
            ]
            if len(linha) != 1:
                print(
                    "Pacote 235 abortado: ancora de texto "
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

    if "## INKVERSE pacote 235" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 235 aplicado: recomendacoes controladas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
