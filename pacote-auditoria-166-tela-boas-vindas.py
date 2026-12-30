#!/usr/bin/env python3
# INKVERSE pacote 166 - item 51 do PDF de sugestoes:
# tela de boas-vindas. Primeira etapa do fluxo de
# configuracao que ja existia, compacta: logo dele,
# manga e anime, fontes/repositorios, layouts e o
# basico pra comecar, com pular. So na primeira abertura
# de instalacao nova: quem ja usa (preferencias do
# anime/player ja existem) nunca ve, marca como ja
# vista. Rever em Configuracoes -> Avancado.
# Construido sobre o main com 11-165, sem desfazer nada.
# Idempotente e de estado parcial: confere tudo antes
# de escrever; ancora ausente ou repetida, ou arquivo
# novo diferente, aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

EDITS = {'app/src/main/java/eu/kanade/presentation/more/onboarding/OnboardingScreen.kt': [('fun OnboardingScreen(\n    onComplete: () -> Unit,\n    onRestoreBackup: () -> Unit,\n) {', 'fun OnboardingScreen(\n    onComplete: () -> Unit,\n    onRestoreBackup: () -> Unit,\n    onSkip: () -> Unit = onComplete,\n) {'), ('        listOf(\n            ThemeStep(),', '        listOf(\n            // INKVERSE pacote 166: boas-vindas primeiro.\n            WelcomeStep(onSkip = onSkip),\n            ThemeStep(),'), ('        headingText = stringResource(MR.strings.onboarding_heading),\n        subtitleText = stringResource(MR.strings.onboarding_description),', '        headingText = stringResource(\n            MR.strings.ink_boas_vindas_titulo,\n        ),\n        subtitleText = stringResource(\n            MR.strings.ink_boas_vindas_subtitulo,\n        ),')], 'app/src/main/java/eu/kanade/tachiyomi/ui/more/OnboardingScreen.kt': [('    OnboardingScreen(\n        onComplete = finishOnboarding,', '    OnboardingScreen(\n        onComplete = finishOnboarding,\n        onSkip = finishOnboarding,')], 'app/src/main/java/eu/kanade/tachiyomi/ui/main/MainActivity.kt': [('        LaunchedEffect(Unit) {\n            if (!preferences.shownOnboardingFlow.get() && OnboardingRoute !in navigator.routes) {\n                navigator.push(OnboardingRoute)\n            }\n        }', '        LaunchedEffect(Unit) {\n            if (!preferences.shownOnboardingFlow.get() && OnboardingRoute !in navigator.routes) {\n                // INKVERSE pacote 166 (item 51 do PDF): boas-vindas\n                // so na primeira abertura de instalacao nova. Quem\n                // ja usa o app (arquivos de preferencia do anime/\n                // player ja existem) nunca ve a tela: marca como\n                // ja vista e segue direto pro app.\n                val jaUsava = listOf(\n                    "inkverse_anime",\n                    "inkverse_player",\n                    "inkverse_videos",\n                ).any { nome ->\n                    java.io.File(\n                        filesDir.parentFile,\n                        "shared_prefs/" + nome + ".xml",\n                    ).exists()\n                }\n                if (jaUsava) {\n                    preferences.shownOnboardingFlow.set(true)\n                } else {\n                    navigator.push(OnboardingRoute)\n                }\n            }\n        }')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAdvancedScreen.kt': [('                title = stringResource(MR.strings.pref_onboarding_guide),', '                // INKVERSE pacote 166: rever as boas-vindas.\n                title = stringResource(\n                    MR.strings.ink_boas_vindas_rever,\n                ),')]}

NOVOS = {'app/src/main/java/eu/kanade/presentation/more/onboarding/WelcomeStep.kt': 'package eu.kanade.presentation.more.onboarding\n\nimport androidx.compose.foundation.Image\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.foundation.rememberScrollState\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.foundation.verticalScroll\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clip\nimport androidx.compose.ui.res.painterResource\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.text.style.TextAlign\nimport androidx.compose.ui.unit.dp\nimport eu.kanade.tachiyomi.R\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.components.material.padding\nimport tachiyomi.presentation.core.i18n.stringResource\n\n// INKVERSE pacote 166 (item 51 do PDF): tela de boas-vindas.\n// Primeira etapa do fluxo que ja existia, compacta: logo dele,\n// manga e anime, fontes/repositorios, layouts e o basico pra\n// comecar, com pular. So aparece na primeira abertura de\n// instalacao nova; quem ja usa nunca ve (ver MainActivity).\ninternal class WelcomeStep(\n    private val onSkip: () -> Unit,\n) : OnboardingStep {\n\n    override val isComplete: Boolean = true\n\n    @Composable\n    override fun Content() {\n        Column(\n            modifier = Modifier\n                .verticalScroll(rememberScrollState())\n                .padding(16.dp),\n            verticalArrangement = Arrangement.spacedBy(\n                MaterialTheme.padding.small,\n            ),\n            horizontalAlignment = Alignment.CenterHorizontally,\n        ) {\n            Image(\n                painter = painterResource(R.drawable.ink_icon),\n                contentDescription = null,\n                modifier = Modifier\n                    .size(88.dp)\n                    .clip(RoundedCornerShape(22.dp)),\n            )\n            Text(\n                text = stringResource(\n                    MR.strings.ink_boas_vindas_titulo,\n                ),\n                style = MaterialTheme.typography.titleLarge,\n                fontWeight = FontWeight.Bold,\n                textAlign = TextAlign.Center,\n            )\n            Text(\n                text = stringResource(\n                    MR.strings.ink_boas_vindas_subtitulo,\n                ),\n                style = MaterialTheme.typography.bodyMedium,\n                textAlign = TextAlign.Center,\n            )\n            Spacer(modifier = Modifier.height(4.dp))\n            Linha(\n                MR.strings.ink_boas_vindas_manga_titulo,\n                MR.strings.ink_boas_vindas_manga_descricao,\n            )\n            Linha(\n                MR.strings.ink_boas_vindas_anime_titulo,\n                MR.strings.ink_boas_vindas_anime_descricao,\n            )\n            Linha(\n                MR.strings.ink_boas_vindas_fontes_titulo,\n                MR.strings.ink_boas_vindas_fontes_descricao,\n            )\n            Linha(\n                MR.strings.ink_boas_vindas_visual_titulo,\n                MR.strings.ink_boas_vindas_visual_descricao,\n            )\n            TextButton(\n                onClick = onSkip,\n                modifier = Modifier.align(Alignment.End),\n            ) {\n                Text(\n                    stringResource(MR.strings.ink_boas_vindas_pular),\n                )\n            }\n        }\n    }\n\n    @Composable\n    private fun Linha(\n        titulo: dev.icerock.moko.resources.StringResource,\n        descricao: dev.icerock.moko.resources.StringResource,\n    ) {\n        Column(modifier = Modifier.fillMaxWidth()) {\n            Text(\n                text = stringResource(titulo),\n                style = MaterialTheme.typography.titleSmall,\n                fontWeight = FontWeight.Bold,\n            )\n            Text(\n                text = stringResource(descricao),\n                style = MaterialTheme.typography.bodySmall,\n            )\n        }\n    }\n}\n'}

STRINGS = {'i18n/src/commonMain/moko-resources/base/strings.xml': ['    <string name="ink_boas_vindas_titulo">Welcome to INKVERSE</string>', '    <string name="ink_boas_vindas_subtitulo">Manga and anime in one universe, your way</string>', '    <string name="ink_boas_vindas_manga_titulo">Manga and comics</string>', '    <string name="ink_boas_vindas_manga_descricao">Library, history and a reader made for long sessions. Your progress stays saved</string>', '    <string name="ink_boas_vindas_anime_titulo">Anime with a real player</string>', '    <string name="ink_boas_vindas_anime_descricao">Streaming-style player, skip opening, downloads to watch offline and continue where you stopped</string>', '    <string name="ink_boas_vindas_fontes_titulo">Your sources, your repositories</string>', '    <string name="ink_boas_vindas_fontes_descricao">In Browse you add manga and anime repositories by pasting the address, and install the extensions you want</string>', '    <string name="ink_boas_vindas_visual_titulo">Make it yours</string>', '    <string name="ink_boas_vindas_visual_descricao">App layouts, themes, icon and language following your phone, in Settings - Appearance</string>', '    <string name="ink_boas_vindas_pular">Skip</string>', '    <string name="ink_boas_vindas_rever">Welcome screen</string>'], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': ['    <string name="ink_boas_vindas_titulo">Bem-vindo ao INKVERSE</string>', '    <string name="ink_boas_vindas_subtitulo">Mangá e anime num universo só, do seu jeito</string>', '    <string name="ink_boas_vindas_manga_titulo">Mangás e quadrinhos</string>', '    <string name="ink_boas_vindas_manga_descricao">Biblioteca, histórico e um leitor feito pra ler por horas. Seu progresso fica salvo</string>', '    <string name="ink_boas_vindas_anime_titulo">Anime com player de verdade</string>', '    <string name="ink_boas_vindas_anime_descricao">Player estilo streaming, pular abertura, downloads pra assistir offline e continuar de onde parou</string>', '    <string name="ink_boas_vindas_fontes_titulo">Suas fontes, seus repositórios</string>', '    <string name="ink_boas_vindas_fontes_descricao">Em Navegar você cadastra repositórios de mangá e anime colando o endereço e instala as extensões que quiser</string>', '    <string name="ink_boas_vindas_visual_titulo">Deixe do seu jeito</string>', '    <string name="ink_boas_vindas_visual_descricao">Layouts do app, temas, ícone e idioma seguindo o celular, em Configurações - Aparência</string>', '    <string name="ink_boas_vindas_pular">Pular</string>', '    <string name="ink_boas_vindas_rever">Tela de boas-vindas</string>'], 'i18n/src/commonMain/moko-resources/pt/strings.xml': ['    <string name="ink_boas_vindas_titulo">Bem-vindo ao INKVERSE</string>', '    <string name="ink_boas_vindas_subtitulo">Mangá e anime num universo só, do seu jeito</string>', '    <string name="ink_boas_vindas_manga_titulo">Mangás e quadrinhos</string>', '    <string name="ink_boas_vindas_manga_descricao">Biblioteca, histórico e um leitor feito pra ler por horas. Seu progresso fica salvo</string>', '    <string name="ink_boas_vindas_anime_titulo">Anime com player de verdade</string>', '    <string name="ink_boas_vindas_anime_descricao">Player estilo streaming, pular abertura, downloads pra assistir offline e continuar de onde parou</string>', '    <string name="ink_boas_vindas_fontes_titulo">Suas fontes, seus repositórios</string>', '    <string name="ink_boas_vindas_fontes_descricao">Em Navegar você cadastra repositórios de mangá e anime colando o endereço e instala as extensões que quiser</string>', '    <string name="ink_boas_vindas_visual_titulo">Deixe do seu jeito</string>', '    <string name="ink_boas_vindas_visual_descricao">Layouts do app, temas, ícone e idioma seguindo o celular, em Configurações - Aparência</string>', '    <string name="ink_boas_vindas_pular">Pular</string>', '    <string name="ink_boas_vindas_rever">Tela de boas-vindas</string>']}

CHANGELOG_SECTION = '\n## INKVERSE pacote 166 — tela de boas-vindas (item 51 do PDF)\n\n- Instalação nova abre com uma tela de boas-vindas do INKVERSE: a logo, mangá e anime, fontes e repositórios, layouts e o básico pra começar, com botão de pular, antes das etapas de configuração que já existiam. Quem já usa o app nunca vê essa tela. Dá pra rever quando quiser em Configurações -> Avançado -> Tela de boas-vindas.\n'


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
    if "INKVERSE pacote 165" not in changelog:
        abortar("pacote 165 ainda nao aplicado")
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
    for relativo, conteudo in NOVOS.items():
        caminho = ROOT / relativo
        if caminho.exists():
            if caminho.read_text(encoding="utf-8") != conteudo:
                abortar("arquivo novo diferente: " + relativo)
            continue
        planejados[relativo] = conteudo
    for relativo, linhas in STRINGS.items():
        texto = ler(relativo)
        faltando = [
            linha
            for linha in linhas
            if linha.split('"')[1] not in texto
        ]
        if faltando:
            marcador = 'name="ink_icone_aviso"'
            posicao = texto.find(marcador)
            if posicao < 0:
                abortar("ancora de strings ausente em " + relativo)
            fim_linha = texto.find("\n", posicao)
            if fim_linha < 0:
                abortar("linha de strings sem fim em " + relativo)
            texto = (
                texto[: fim_linha + 1]
                + "\n".join(faltando)
                + "\n"
                + texto[fim_linha + 1 :]
            )
        planejados[relativo] = texto
    if "INKVERSE pacote 166" not in changelog:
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
    print("pacote 166 ok")


if __name__ == "__main__":
    main()
