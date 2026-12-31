#!/usr/bin/env python3
# INKVERSE pacote 236 - Etapa 7 personalizar menu
# inferior (requisito novo do material
# INKVERSE-Etapa7-Personalizacao-Menu). Etapa 6
# dispensada pelo Jefferson e nao implementada.
# Conta por ultimo: dados so neste aparelho.
# Exige a secao do pacote 235 no CHANGELOG e
# aborta sem escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'app/src/main/java/eu/kanade/domain/ui/MenuConfig.kt': 'package eu.kanade.domain.ui\n\n// INKVERSE pacote 236 (Etapa 7, documento do menu):\n// personalizar o menu inferior do layout principal.\n// Ordem e ocultos guardados so neste aparelho\n// (conta por ultimo). Vazio = padrao dos prints:\n// Inicio, Biblioteca, Historico, Navegar e Mais,\n// com Atualizacoes fora da barra como sempre foi.\nobject MenuConfig {\n\n    val destinosPadrao = listOf(\n        "inicio",\n        "biblioteca",\n        "historico",\n        "navegar",\n        "atualizacoes",\n        "mais",\n    )\n\n    // Nunca saem da barra: Inicio e a entrada do app,\n    // Biblioteca e area essencial e Mais guarda as\n    // configuracoes. Ocultar os outros nao quebra\n    // rota: Historico tem atalho no Inicio, Navegar\n    // e alcancado pela busca global e Atualizacoes\n    // pela secao de novidades e notificacoes.\n    val essenciais = setOf("inicio", "biblioteca", "mais")\n\n    val ocultosPadrao = setOf("atualizacoes")\n\n    // Limites do componente atual da barra: no maximo\n    // 5 itens legiveis, no minimo os 3 essenciais.\n    const val MAXIMO_VISIVEL = 5\n    const val MINIMO_VISIVEL = 3\n\n    fun ordem(salvo: String): List<String> {\n        return HomeConfig.ordem(salvo, destinosPadrao)\n    }\n\n    // Valor ausente ou corrompido volta ao padrao com\n    // seguranca; essencial nunca fica oculto.\n    fun ocultos(salvo: String): Set<String> {\n        if (salvo.isBlank()) return ocultosPadrao\n        return HomeConfig.ocultos(salvo, destinosPadrao) -\n            essenciais\n    }\n\n    fun visiveis(\n        ordemSalva: String,\n        ocultosSalvos: String,\n    ): List<String> {\n        val ocultos = ocultos(ocultosSalvos)\n        val visiveis = ordem(ordemSalva)\n            .filter { it !in ocultos }\n            .toMutableList()\n        // Teto do componente: se um valor antigo ou\n        // corrompido mostrar demais, sai o nao\n        // essencial do fim, nunca um essencial.\n        while (visiveis.size > MAXIMO_VISIVEL) {\n            val removivel = visiveis.lastOrNull {\n                it !in essenciais\n            } ?: break\n            visiveis.remove(removivel)\n        }\n        return visiveis\n    }\n}\n', 'docs/architecture/INKVERSE-MENU-INFERIOR-236.md': '# INKVERSE — Etapa 7: personalizar menu inferior (pacote 236)\n\nMaterial novo do Jefferson em 2026-12-31\n(INKVERSE-Etapa7-Personalizacao-Menu), diferenciado\ndo zip anterior da Etapa 7: o requisito novo e o\nitem 4, personalizar o menu inferior. Perfil,\naparencia, Home configuravel e preferencias de\nconteudo ja entraram nos pacotes 231-235 e nao\nforam refeitos. A Etapa 6 foi dispensada por ele e\nnao deve ser implementada. Conta por ultimo: tudo\nguardado so neste aparelho, sem sincronizacao\nsimulada; sincronizar so com a Etapa 2 concluida.\n\n## O que entrou\n\n- Configuracoes > Aparencia > Personalizar menu\n  inferior: lista dos destinos que realmente\n  existem (Inicio, Biblioteca, Historico, Navegar,\n  Atualizacoes e Mais), mostrar/ocultar com\n  interruptor e reordenar com subir/descer.\n- Pre-visualizacao da barra antes de salvar, com\n  botoes Salvar, Cancelar e Restaurar padrao. Nada\n  muda na barra ate salvar.\n- Essenciais travados: Inicio, Biblioteca e Mais\n  nunca saem da barra (Mais guarda as\n  configuracoes). Minimo de 3 e maximo de 5 itens\n  visiveis, limite do componente atual da barra.\n- Padrao identico ao visual aprovado nos prints:\n  Inicio, Biblioteca, Historico, Navegar e Mais.\n  Atualizacoes entra na barra se ele mostrar, no\n  lugar de outro item nao essencial.\n- Destino oculto continua acessivel: Historico\n  pelo atalho no Inicio, Navegar pela busca\n  global do Inicio e Atualizacoes pela secao de\n  novidades e pelas notificacoes. Rotas, deep\n  links e back stack nao mudam: e a mesma\n  navegacao, so muda o que a barra mostra.\n- Vale no layout principal INKVERSE (barra\n  flutuante e trilho de tablet). Os outros layouts\n  mantem a estrutura propria do pacote 175.\n- Icones alternativos nao entraram: os icones\n  atuais sao animados e nao ha um conjunto\n  alternativo consistente no app; inventar um\n  quebraria a identidade. Fica como evolucao se um\n  conjunto suportado existir.\n- Valor ausente ou corrompido volta ao padrao com\n  seguranca. Sem migracao, sem apagar dado.\n'}

EDICOES = {'app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt': [('    val recommendationsClearedAt: Preference<Long> =\n        preferenceStore.getLong(\n            "pref_recommendations_cleared_at",\n            0L,\n        )\n', '    val recommendationsClearedAt: Preference<Long> =\n        preferenceStore.getLong(\n            "pref_recommendations_cleared_at",\n            0L,\n        )\n\n    // INKVERSE pacote 236 (Etapa 7, documento do\n    // menu): menu inferior personalizavel, ordem e\n    // ocultos vazios = padrao dos prints.\n    val bottomMenuOrder: Preference<String> =\n        preferenceStore.getString(\n            "pref_bottom_menu_order",\n            "",\n        )\n    val bottomMenuHidden: Preference<String> =\n        preferenceStore.getString(\n            "pref_bottom_menu_hidden",\n            "",\n        )\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt': [('import eu.kanade.domain.ui.model.AppLayout\n', 'import eu.kanade.domain.ui.MenuConfig\nimport eu.kanade.domain.ui.model.AppLayout\n'), ('import tachiyomi.presentation.core.i18n.stringResource\n', 'import tachiyomi.presentation.core.i18n.stringResource\nimport tachiyomi.presentation.core.util.collectAsState\n'), ('    val navigationSuiteState = rememberNavigationSuiteScaffoldState()\n', '    val navigationSuiteState = rememberNavigationSuiteScaffoldState()\n\n    // INKVERSE pacote 236 (Etapa 7, documento do\n    // menu): menu inferior personalizavel no layout\n    // principal; vazio = padrao dos prints.\n    val context = LocalContext.current\n    val uiPreferences = remember {\n        context.appGraph.uiPreferences\n    }\n    val menuOrdemSalva by uiPreferences.bottomMenuOrder\n        .collectAsState()\n    val menuOcultosSalvos by uiPreferences\n        .bottomMenuHidden.collectAsState()\n    val abas = abasDoLayout(\n        layout,\n        menuOrdemSalva,\n        menuOcultosSalvos,\n    )\n'), ('            abasDoLayout(layout).fastForEach {\n                NavigationSuiteItem(it, tabNavigator, navigationSuiteType)\n            }\n', '            abas.fastForEach {\n                NavigationSuiteItem(it, tabNavigator, navigationSuiteType)\n            }\n'), ('                    BarraFlutuanteInkverse(tabNavigator = tabNavigator)\n', '                    BarraFlutuanteInkverse(\n                        tabNavigator = tabNavigator,\n                        abas = abas,\n                    )\n'), ('private fun abasDoLayout(layout: AppLayout): List<TopLevelRoute> =\n    when (layout) {\n        AppLayout.INKVERSE -> TABS\n', '// INKVERSE pacote 236 (Etapa 7, documento do\n// menu): no layout principal a barra segue a\n// personalizacao salva (essenciais travados,\n// maximo de 5); os outros layouts mantem a\n// estrutura propria do pacote 175.\nprivate fun destinoMenu(chave: String): TopLevelRoute =\n    when (chave) {\n        "biblioteca" -> TopLevelRoute.Library\n        "historico" -> TopLevelRoute.History\n        "navegar" -> TopLevelRoute.Browse\n        "atualizacoes" -> TopLevelRoute.Updates\n        "mais" -> TopLevelRoute.More\n        else -> TopLevelRoute.Inicio\n    }\n\nprivate fun abasDoLayout(\n    layout: AppLayout,\n    menuOrdemSalva: String = "",\n    menuOcultosSalvos: String = "",\n): List<TopLevelRoute> =\n    when (layout) {\n        AppLayout.INKVERSE -> if (\n            menuOrdemSalva.isBlank() &&\n            menuOcultosSalvos.isBlank()\n        ) {\n            TABS\n        } else {\n            MenuConfig.visiveis(\n                menuOrdemSalva,\n                menuOcultosSalvos,\n            ).map { destinoMenu(it) }\n        }\n'), ('private fun BarraFlutuanteInkverse(\n    tabNavigator: Navigator,\n    modifier: Modifier = Modifier,\n) {\n', 'private fun BarraFlutuanteInkverse(\n    tabNavigator: Navigator,\n    abas: List<TopLevelRoute>,\n    modifier: Modifier = Modifier,\n) {\n'), ('            abasDoLayout(layout).fastForEach { tab ->\n', '            abas.fastForEach { tab ->\n')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAppearanceScreen.kt': [('import eu.kanade.domain.ui.HomeConfig\n', 'import eu.kanade.domain.ui.HomeConfig\nimport eu.kanade.domain.ui.MenuConfig\n'), ('            getRecommendationsGroup(\n                uiPreferences = uiPreferences,\n            ),\n', '            getRecommendationsGroup(\n                uiPreferences = uiPreferences,\n            ),\n            getMenuGroup(uiPreferences = uiPreferences),\n'), ('    }\n}\n\n@Composable\nprivate fun LinhasOrdemInicio(\n', '    }\n\n    // INKVERSE pacote 236 (Etapa 7, documento do\n    // menu): personalizar o menu inferior com\n    // previa, salvar, cancelar e restaurar padrao.\n    // Nada muda na barra ate salvar.\n    @Composable\n    private fun getMenuGroup(\n        uiPreferences: UiPreferences,\n    ): Preference.PreferenceGroup {\n        val context = LocalContext.current\n        val ordemSalva by uiPreferences.bottomMenuOrder\n            .collectAsState()\n        val ocultosSalvos by uiPreferences\n            .bottomMenuHidden.collectAsState()\n        var ordem by remember(ordemSalva) {\n            mutableStateOf(MenuConfig.ordem(ordemSalva))\n        }\n        var ocultos by remember(ocultosSalvos) {\n            mutableStateOf(\n                MenuConfig.ocultos(ocultosSalvos),\n            )\n        }\n        val rotulos = mapOf(\n            "inicio" to stringResource(\n                MR.strings.ink_inicio,\n            ),\n            "biblioteca" to stringResource(\n                MR.strings.label_library,\n            ),\n            "historico" to stringResource(\n                MR.strings.ink_historico,\n            ),\n            "navegar" to stringResource(MR.strings.browse),\n            "atualizacoes" to stringResource(\n                MR.strings.label_recent_updates,\n            ),\n            "mais" to stringResource(MR.strings.label_more),\n        )\n        val visiveis = ordem.filter { it !in ocultos }\n        return Preference.PreferenceGroup(\n            title = stringResource(MR.strings.ink_menu_titulo),\n            preferenceItems = listOf(\n                Preference.PreferenceItem.CustomPreference(\n                    title = stringResource(\n                        MR.strings.ink_menu_titulo,\n                    ),\n                ) {\n                    Column {\n                        Text(\n                            text = stringResource(\n                                MR.strings.ink_menu_resumo,\n                            ),\n                            style = MaterialTheme\n                                .typography.bodySmall,\n                        )\n                        Text(\n                            text = stringResource(\n                                MR.strings.ink_menu_previa,\n                            ),\n                            style = MaterialTheme\n                                .typography.titleSmall,\n                            modifier = Modifier\n                                .padding(top = 12.dp),\n                        )\n                        Card(\n                            modifier = Modifier\n                                .fillMaxWidth()\n                                .padding(vertical = 8.dp),\n                        ) {\n                            Row(\n                                modifier = Modifier\n                                    .fillMaxWidth()\n                                    .padding(12.dp),\n                            ) {\n                                visiveis.forEach { chave ->\n                                    Text(\n                                        text = rotulos[chave]\n                                            ?: chave,\n                                        style = MaterialTheme\n                                            .typography\n                                            .labelSmall,\n                                        modifier = Modifier\n                                            .weight(1f),\n                                    )\n                                }\n                            }\n                        }\n                        LinhasMenuInferior(\n                            ordem = ordem,\n                            ocultos = ocultos,\n                            rotulos = rotulos,\n                            onOrdem = { ordem = it },\n                            onOcultos = { ocultos = it },\n                        )\n                        Row(\n                            modifier = Modifier.fillMaxWidth(),\n                        ) {\n                            TextButton(\n                                onClick = {\n                                    uiPreferences\n                                        .bottomMenuOrder.set(\n                                            ordem.joinToString(\n                                                ",",\n                                            ),\n                                        )\n                                    uiPreferences\n                                        .bottomMenuHidden.set(\n                                            ocultos\n                                                .joinToString(\n                                                    ",",\n                                                ),\n                                        )\n                                    context.toast(\n                                        MR.strings\n                                            .ink_menu_salvo,\n                                    )\n                                },\n                                modifier = Modifier.weight(1f),\n                            ) {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_menu_salvar,\n                                    ),\n                                )\n                            }\n                            TextButton(\n                                onClick = {\n                                    ordem = MenuConfig\n                                        .ordem(ordemSalva)\n                                    ocultos = MenuConfig\n                                        .ocultos(\n                                            ocultosSalvos,\n                                        )\n                                },\n                                modifier = Modifier.weight(1f),\n                            ) {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_menu_cancelar,\n                                    ),\n                                )\n                            }\n                            TextButton(\n                                onClick = {\n                                    ordem = MenuConfig\n                                        .destinosPadrao\n                                    ocultos = MenuConfig\n                                        .ocultosPadrao\n                                },\n                                modifier = Modifier.weight(1f),\n                            ) {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_home_restaurar_padrao,\n                                    ),\n                                )\n                            }\n                        }\n                    }\n                },\n            ),\n        )\n    }\n}\n\n@Composable\nprivate fun LinhasMenuInferior(\n    ordem: List<String>,\n    ocultos: Set<String>,\n    rotulos: Map<String, String>,\n    onOrdem: (List<String>) -> Unit,\n    onOcultos: (Set<String>) -> Unit,\n) {\n    val visiveis = ordem.count { it !in ocultos }\n    ordem.forEachIndexed { indice, chave ->\n        val essencial = chave in MenuConfig.essenciais\n        val mostrando = chave !in ocultos\n        Row(\n            modifier = Modifier.fillMaxWidth(),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            Column(modifier = Modifier.weight(1f)) {\n                Text(text = rotulos[chave] ?: chave)\n                if (essencial) {\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_menu_essencial,\n                        ),\n                        style = MaterialTheme\n                            .typography.bodySmall,\n                    )\n                }\n            }\n            IconButton(\n                onClick = {\n                    onOrdem(HomeConfig.mover(ordem, chave, -1))\n                },\n                enabled = indice > 0,\n            ) {\n                Icon(\n                    imageVector =\n                    MaterialSymbols.Rounded.KeyboardArrowUp,\n                    contentDescription = stringResource(\n                        MR.strings.ink_home_subir,\n                    ),\n                )\n            }\n            IconButton(\n                onClick = {\n                    onOrdem(HomeConfig.mover(ordem, chave, 1))\n                },\n                enabled = indice < ordem.lastIndex,\n            ) {\n                Icon(\n                    imageVector =\n                    MaterialSymbols.Rounded.KeyboardArrowDown,\n                    contentDescription = stringResource(\n                        MR.strings.ink_home_descer,\n                    ),\n                )\n            }\n            Switch(\n                checked = mostrando,\n                onCheckedChange = { mostrar ->\n                    onOcultos(\n                        if (mostrar) {\n                            ocultos - chave\n                        } else {\n                            ocultos + chave\n                        },\n                    )\n                },\n                enabled = !essencial && if (mostrando) {\n                    visiveis > MenuConfig.MINIMO_VISIVEL\n                } else {\n                    visiveis < MenuConfig.MAXIMO_VISIVEL\n                },\n            )\n        }\n    }\n}\n\n@Composable\nprivate fun LinhasOrdemInicio(\n')]}

TEXTOS = {'i18n/src/commonMain/moko-resources/base/strings.xml': [('ink_menu_titulo', 'Customize bottom menu'), ('ink_menu_resumo', 'Show, hide and reorder the bottom bar items. Essential items always stay. Nothing changes until you save.'), ('ink_menu_previa', 'Preview'), ('ink_menu_salvar', 'Save'), ('ink_menu_cancelar', 'Cancel'), ('ink_menu_essencial', 'Essential, always visible'), ('ink_menu_salvo', 'Bottom menu saved')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('ink_menu_titulo', 'Personalizar menu inferior'), ('ink_menu_resumo', 'Mostre, oculte e reordene os itens da barra de baixo. Os essenciais ficam sempre. Nada muda até salvar.'), ('ink_menu_previa', 'Pré-visualização'), ('ink_menu_salvar', 'Salvar'), ('ink_menu_cancelar', 'Cancelar'), ('ink_menu_essencial', 'Essencial, sempre visível'), ('ink_menu_salvo', 'Menu inferior salvo')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('ink_menu_titulo', 'Personalizar menu inferior'), ('ink_menu_resumo', 'Mostre, oculte e reordene os itens da barra de baixo. Os essenciais ficam sempre. Nada muda até salvar.'), ('ink_menu_previa', 'Pré-visualização'), ('ink_menu_salvar', 'Salvar'), ('ink_menu_cancelar', 'Cancelar'), ('ink_menu_essencial', 'Essencial, sempre visível'), ('ink_menu_salvo', 'Menu inferior salvo')]}

NOVIDADE_PT = '- Menu inferior personalizável em Configurações → Aparência: mostre, oculte e reordene os itens da barra de baixo com pré-visualização, sem perder os essenciais.\n'
NOVIDADE_EN = '- Customizable bottom menu in Settings → Appearance: show, hide and reorder the bottom bar items with a preview, keeping the essentials.\n'

SECAO_CHANGELOG = '\n## INKVERSE pacote 236 — Etapa 7 personalizar menu inferior\n\nMaterial novo do Jefferson em 2026-12-31\n(INKVERSE-Etapa7-Personalizacao-Menu), diferenciado\ndo zip anterior da Etapa 7: o requisito novo e o\nitem 4, personalizar o menu inferior (documento em\ndocs/architecture/INKVERSE-MENU-INFERIOR-236.md; a\nEtapa 6 foi dispensada por ele e nao deve ser\nimplementada). Configuracoes > Aparencia >\nPersonalizar menu inferior: destinos reais (Inicio,\nBiblioteca, Historico, Navegar, Atualizacoes e\nMais), mostrar/ocultar e reordenar com\nsubir/descer, pre-visualizacao da barra e botoes\nSalvar, Cancelar e Restaurar padrao; nada muda na\nbarra ate salvar. Essenciais travados (Inicio,\nBiblioteca e Mais), minimo de 3 e maximo de 5\nitens visiveis, limite do componente atual. Padrao\nidentico aos prints; destino oculto continua\nacessivel pelo Inicio e pelas notificacoes, sem\nmudar rota, deep link nem back stack. Vale no\nlayout principal; os outros layouts mantem a\nestrutura do pacote 175. Icones alternativos nao\nentraram: nao ha conjunto alternativo consistente\nno app. Conta por ultimo: guardado so neste\naparelho, sem sincronizacao simulada. Sem\nmigracao; NOVIDADES anotado pt+en.\n'


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "Menu inferior personalizável em" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 236 -->",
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
    if "## INKVERSE pacote 235" not in texto_changelog:
        print(
            "Pacote 236 aguardando: o pacote 235 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 235."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 236 abortado: arquivo novo ja "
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
                    "Pacote 236 abortado: ancora nao unica "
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
                if "ink_recomendacoes_titulo" in linha
            ]
            if len(linha) != 1:
                print(
                    "Pacote 236 abortado: ancora de texto "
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

    if "## INKVERSE pacote 236" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n")
            + "\n"
            + SECAO_CHANGELOG
        )

    for caminho, conteudo in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8")
    print("Pacote 236 aplicado: menu inferior personalizavel.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
