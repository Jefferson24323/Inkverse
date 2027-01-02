# Pacote 357 - organizacao das configuracoes,
# fatia 3: textos fixos virando recurso de
# idioma e grupos do Avancado avaliados.
#
# "Proxima" dela de 2027-01-02 08:43,
# continuando a fila registrada depois do
# 356 (fatia 2: grupos avancados do Player
# junto dos grupos base; organizacao comecou
# no 298).
#
# Textos fixos em portugues: o grupo de
# atualizacao automatica de animes na
# Biblioteca e o grupo de traducao automatica
# no Navegar tinham titulo, subtitulo e
# opcoes escritos direto no codigo, entao
# quem usa o app em ingles via portugues
# nessas duas telas. Agora sao recurso de
# idioma nos tres idiomas (base, pt-rBR e
# pt), com o mesmo texto em portugues de
# antes. Nome de idioma na lista de traducao
# (Portugues/English/Espanol) fica como
# esta: nome de idioma se escreve nele
# mesmo. A chave ink_biblioteca_toda ja
# existia e foi reusada.
#
# Grupos Biblioteca/Leitor/Extensoes dentro
# do Avancado, avaliados um a um:
# - Leitor: o unico item era o renderizador
#   de alta qualidade, que e opcao do leitor;
#   foi pra tela do Leitor, grupo proprio.
# - Extensoes: instalador de extensao e
#   revogar confianca sao do Navegar, onde
#   ficam as lojas de extensao; o grupo foi
#   pra tela do Navegar, igualzinho, com o
#   dialogo do Shizuku junto.
# - Biblioteca: fica no Avancado. Redefinir
#   marcadores de visualizacao e acao
#   tecnica que mexe em tudo de uma vez, e
#   nome de arquivo/hash de capitulo sao
#   ajuste fino de download - nao e opcao
#   do dia a dia da tela da Biblioteca.
# Nenhuma opcao mudou de chave, valor,
# padrao ou comportamento: so onde ela mora
# e o texto virando recurso.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 356\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 356 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)

DADOS = {'LIB': 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsLibraryScreen.kt', 'BRO': 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsBrowseScreen.kt', 'ADV': 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAdvancedScreen.kt', 'REA': 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsReaderScreen.kt', 'pares_lib': [('    private fun getGrupoAtualizacaoAutomaticaAnimes(', '    @Composable\n    private fun getGrupoAtualizacaoAutomaticaAnimes('), ('title = "Animes: atualização automática",', 'title = stringResource(MR.strings.ink_anime_atualizacao_automatica_grupo),'), ('                Preference.PreferenceItem.InfoPreference(\n                    "Desligada por padrão. Ligando, o INKVERSE " +\n                        "procura episódios novos sozinho no " +\n                        "intervalo escolhido e só avisa se " +\n                        "encontrar algum. O resultado fica em " +\n                        "Histórico, na aba Atualizações dos animes.",\n                ),', '                Preference.PreferenceItem.InfoPreference(\n                    stringResource(MR.strings.ink_anime_atualizacao_automatica_info),\n                ),'), ('title = "Atualizar animes automaticamente",', 'title = stringResource(MR.strings.ink_anime_atualizar_automaticamente),'), ('                    subtitle = "Procura episódios novos em segundo " +\n                        "plano e avisa se achar",', '                    subtitle = stringResource(MR.strings.ink_anime_atualizar_automaticamente_resumo),'), ('6 to "A cada 6 horas",', '6 to stringResource(MR.strings.ink_a_cada_6_horas),'), ('12 to "A cada 12 horas (padrão)",', '12 to stringResource(MR.strings.ink_a_cada_12_horas_padrao),'), ('24 to "A cada 24 horas",', '24 to stringResource(MR.strings.ink_a_cada_24_horas),'), ('title = "Intervalo",', 'title = stringResource(MR.strings.ink_anime_atualizacao_intervalo),'), ('subtitle = "De quanto em quanto tempo procurar: %s",', 'subtitle = stringResource(MR.strings.ink_anime_atualizacao_intervalo_resumo),'), ('true to "Que estou assistindo (padrão)",', 'true to stringResource(MR.strings.ink_que_estou_assistindo_padrao),'), ('false to "Biblioteca toda",', 'false to stringResource(MR.strings.ink_biblioteca_toda),'), ('title = "Quais animes verificar",', 'title = stringResource(MR.strings.ink_anime_atualizacao_quais),'), ('subtitle = "Escopo de cada rodada: %s",', 'subtitle = stringResource(MR.strings.ink_anime_atualizacao_quais_resumo),'), ('50 to "50 animes",', '50 to stringResource(MR.strings.ink_quantidade_animes, 50),'), ('100 to "100 animes (padrão)",', '100 to stringResource(\n                            MR.strings.ink_quantidade_animes_padrao,\n                            100,\n                        ),'), ('200 to "200 animes",', '200 to stringResource(MR.strings.ink_quantidade_animes, 200),'), ('500 to "500 animes",', '500 to stringResource(MR.strings.ink_quantidade_animes, 500),'), ('title = "Limite por vez",', 'title = stringResource(MR.strings.ink_anime_atualizacao_limite),'), ('subtitle = "Máximo verificado em cada rodada: %s",', 'subtitle = stringResource(MR.strings.ink_anime_atualizacao_limite_resumo),'), ('title = "Só no Wi-Fi",', 'title = stringResource(MR.strings.ink_so_no_wifi),'), ('                    subtitle = "Ligado por padrão, pra não gastar " +\n                        "dados móveis",', '                    subtitle = stringResource(MR.strings.ink_so_no_wifi_resumo),')], 'pares_bro': [('title = "Tradução automática (INKVERSE)",', 'title = stringResource(MR.strings.ink_traducao_automatica_grupo),'), ('title = "Traduzir títulos e filtros",', 'title = stringResource(MR.strings.ink_traduzir_titulos_filtros),'), ('                        subtitle = "Títulos da biblioteca (mangás e animes, " +\n                            "em lote ao abrir) e textos das fontes " +\n                            "traduzidos automaticamente, com o título " +\n                            "original guardado. Só o título/rótulo é " +\n                            "enviado ao serviço de tradução; desligado, " +\n                            "nada sai do aparelho.",', '                        subtitle = stringResource(MR.strings.ink_traduzir_titulos_filtros_resumo),'), ('title = "Idioma da tradução",', 'title = stringResource(MR.strings.ink_idioma_traducao),')], 'textos': {'base': [('ink_anime_atualizacao_automatica_grupo', 'Anime: automatic update'), ('ink_anime_atualizacao_automatica_info', 'Off by default. When on, INKVERSE looks for new episodes on its own at the chosen interval and only lets you know if it finds any. The result stays in History, in the anime Updates tab.'), ('ink_anime_atualizar_automaticamente', 'Update anime automatically'), ('ink_anime_atualizar_automaticamente_resumo', 'Looks for new episodes in the background and lets you know if it finds any'), ('ink_a_cada_6_horas', 'Every 6 hours'), ('ink_a_cada_12_horas_padrao', 'Every 12 hours (default)'), ('ink_a_cada_24_horas', 'Every 24 hours'), ('ink_anime_atualizacao_intervalo', 'Interval'), ('ink_anime_atualizacao_intervalo_resumo', 'How often to check: %s'), ('ink_que_estou_assistindo_padrao', 'Ones I am watching (default)'), ('ink_anime_atualizacao_quais', 'Which anime to check'), ('ink_anime_atualizacao_quais_resumo', 'Scope of each round: %s'), ('ink_quantidade_animes', '%d anime'), ('ink_quantidade_animes_padrao', '%d anime (default)'), ('ink_anime_atualizacao_limite', 'Limit at a time'), ('ink_anime_atualizacao_limite_resumo', 'Most checked in each round: %s'), ('ink_so_no_wifi', 'Wi-Fi only'), ('ink_so_no_wifi_resumo', 'On by default, so it does not use mobile data'), ('ink_traducao_automatica_grupo', 'Automatic translation (INKVERSE)'), ('ink_traduzir_titulos_filtros', 'Translate titles and filters'), ('ink_traduzir_titulos_filtros_resumo', 'Library titles (manga and anime, in bulk when opening) and source texts translated automatically, with the original title kept. Only the title/label is sent to the translation service; when off, nothing leaves the device.'), ('ink_idioma_traducao', 'Translation language')], 'pt-rBR': [('ink_anime_atualizacao_automatica_grupo', 'Animes: atualização automática'), ('ink_anime_atualizacao_automatica_info', 'Desligada por padrão. Ligando, o INKVERSE procura episódios novos sozinho no intervalo escolhido e só avisa se encontrar algum. O resultado fica em Histórico, na aba Atualizações dos animes.'), ('ink_anime_atualizar_automaticamente', 'Atualizar animes automaticamente'), ('ink_anime_atualizar_automaticamente_resumo', 'Procura episódios novos em segundo plano e avisa se achar'), ('ink_a_cada_6_horas', 'A cada 6 horas'), ('ink_a_cada_12_horas_padrao', 'A cada 12 horas (padrão)'), ('ink_a_cada_24_horas', 'A cada 24 horas'), ('ink_anime_atualizacao_intervalo', 'Intervalo'), ('ink_anime_atualizacao_intervalo_resumo', 'De quanto em quanto tempo procurar: %s'), ('ink_que_estou_assistindo_padrao', 'Que estou assistindo (padrão)'), ('ink_anime_atualizacao_quais', 'Quais animes verificar'), ('ink_anime_atualizacao_quais_resumo', 'Escopo de cada rodada: %s'), ('ink_quantidade_animes', '%d animes'), ('ink_quantidade_animes_padrao', '%d animes (padrão)'), ('ink_anime_atualizacao_limite', 'Limite por vez'), ('ink_anime_atualizacao_limite_resumo', 'Máximo verificado em cada rodada: %s'), ('ink_so_no_wifi', 'Só no Wi-Fi'), ('ink_so_no_wifi_resumo', 'Ligado por padrão, pra não gastar dados móveis'), ('ink_traducao_automatica_grupo', 'Tradução automática (INKVERSE)'), ('ink_traduzir_titulos_filtros', 'Traduzir títulos e filtros'), ('ink_traduzir_titulos_filtros_resumo', 'Títulos da biblioteca (mangás e animes, em lote ao abrir) e textos das fontes traduzidos automaticamente, com o título original guardado. Só o título/rótulo é enviado ao serviço de tradução; desligado, nada sai do aparelho.'), ('ink_idioma_traducao', 'Idioma da tradução')], 'pt': [('ink_anime_atualizacao_automatica_grupo', 'Animes: atualização automática'), ('ink_anime_atualizacao_automatica_info', 'Desligada por padrão. Ligando, o INKVERSE procura episódios novos sozinho no intervalo escolhido e só avisa se encontrar algum. O resultado fica em Histórico, na aba Atualizações dos animes.'), ('ink_anime_atualizar_automaticamente', 'Atualizar animes automaticamente'), ('ink_anime_atualizar_automaticamente_resumo', 'Procura episódios novos em segundo plano e avisa se achar'), ('ink_a_cada_6_horas', 'A cada 6 horas'), ('ink_a_cada_12_horas_padrao', 'A cada 12 horas (padrão)'), ('ink_a_cada_24_horas', 'A cada 24 horas'), ('ink_anime_atualizacao_intervalo', 'Intervalo'), ('ink_anime_atualizacao_intervalo_resumo', 'De quanto em quanto tempo procurar: %s'), ('ink_que_estou_assistindo_padrao', 'Que estou assistindo (padrão)'), ('ink_anime_atualizacao_quais', 'Quais animes verificar'), ('ink_anime_atualizacao_quais_resumo', 'Escopo de cada rodada: %s'), ('ink_quantidade_animes', '%d animes'), ('ink_quantidade_animes_padrao', '%d animes (padrão)'), ('ink_anime_atualizacao_limite', 'Limite por vez'), ('ink_anime_atualizacao_limite_resumo', 'Máximo verificado em cada rodada: %s'), ('ink_so_no_wifi', 'Só no Wi-Fi'), ('ink_so_no_wifi_resumo', 'Ligado por padrão, pra não gastar dados móveis'), ('ink_traducao_automatica_grupo', 'Tradução automática (INKVERSE)'), ('ink_traduzir_titulos_filtros', 'Traduzir títulos e filtros'), ('ink_traduzir_titulos_filtros_resumo', 'Títulos da biblioteca (mangás e animes, em lote ao abrir) e textos das fontes traduzidos automaticamente, com o título original guardado. Só o título/rótulo é enviado ao serviço de tradução; desligado, nada sai do aparelho.'), ('ink_idioma_traducao', 'Idioma da tradução')]}, 'imports_bro': [('import androidx.compose.material3.TextButton\n', 'import androidx.compose.runtime.Composable\n'), ('import androidx.compose.material3.Text\n', 'import androidx.compose.material3.TextButton\n'), ('import androidx.compose.material3.AlertDialog\n', 'import androidx.compose.material3.Text\n'), ('import androidx.compose.runtime.mutableStateOf\n', 'import androidx.compose.runtime.remember\n'), ('import androidx.compose.runtime.setValue\n', 'import androidx.compose.ui.platform.LocalContext\n'), ('import androidx.compose.runtime.saveable.rememberSaveable\n', 'import androidx.compose.runtime.setValue\n'), ('import androidx.compose.ui.platform.LocalUriHandler\n', 'import androidx.fragment.app.FragmentActivity\n'), ('import eu.kanade.domain.base.BasePreferences\n', 'import eu.kanade.presentation.more.settings.Preference\n'), ('import eu.kanade.tachiyomi.util.system.isShizukuInstalled\n', 'import kotlinx.serialization.Serializable\n'), ('import eu.kanade.tachiyomi.util.system.isReleaseBuildType\n', 'import eu.kanade.tachiyomi.util.system.isShizukuInstalled\n')], 'remover_adv': ['import androidx.compose.material3.AlertDialog\n', 'import androidx.compose.material3.Text\n', 'import androidx.compose.material3.TextButton\n', 'import androidx.compose.runtime.mutableStateOf\n', 'import androidx.compose.runtime.saveable.rememberSaveable\n', 'import androidx.compose.runtime.setValue\n', 'import eu.kanade.domain.base.BasePreferences\n', 'import eu.kanade.tachiyomi.util.system.isReleaseBuildType\n', 'import eu.kanade.tachiyomi.util.system.isShizukuInstalled\n', '        val basePreferences = remember { graph.basePreferences }\n', '            getReaderGroup(basePreferences = basePreferences),\n', '            getExtensionsGroup(basePreferences = basePreferences),\n'], 'func_ext': '    @Composable\n    private fun getExtensionsGroup(\n        basePreferences: BasePreferences,\n    ): Preference.PreferenceGroup {\n        val context = LocalContext.current\n        val uriHandler = LocalUriHandler.current\n        val extensionInstallerPref = basePreferences.extensionInstaller\n        var shizukuMissing by rememberSaveable { mutableStateOf(false) }\n        val trustExtension = remember { context.appGraph.trustExtension }\n\n        if (shizukuMissing) {\n            val dismiss = { shizukuMissing = false }\n            AlertDialog(\n                onDismissRequest = dismiss,\n                title = { Text(text = stringResource(MR.strings.ext_installer_shizuku)) },\n                text = { Text(text = stringResource(MR.strings.ext_installer_shizuku_unavailable_dialog)) },\n                dismissButton = {\n                    TextButton(onClick = dismiss) {\n                        Text(text = stringResource(MR.strings.action_cancel))\n                    }\n                },\n                confirmButton = {\n                    TextButton(\n                        onClick = {\n                            dismiss()\n                            uriHandler.openUri("https://shizuku.rikka.app/download")\n                        },\n                    ) {\n                        Text(text = stringResource(MR.strings.action_ok))\n                    }\n                },\n            )\n        }\n        return Preference.PreferenceGroup(\n            title = stringResource(MR.strings.label_extensions),\n            preferenceItems = listOf(\n                Preference.PreferenceItem.ListPreference(\n                    preference = extensionInstallerPref,\n                    entries = extensionInstallerPref.entries\n                        .filter {\n                            // TODO: allow private option in stable versions once URL handling is more fleshed out\n                            if (isReleaseBuildType) {\n                                it != BasePreferences.ExtensionInstaller.PRIVATE\n                            } else {\n                                true\n                            }\n                        }\n                        .associateWith { stringResource(it.titleRes) },\n                    title = stringResource(MR.strings.ext_installer_pref),\n                    onValueChanged = {\n                        if (it == BasePreferences.ExtensionInstaller.SHIZUKU &&\n                            !context.isShizukuInstalled\n                        ) {\n                            shizukuMissing = true\n                            false\n                        } else {\n                            true\n                        }\n                    },\n                ),\n                Preference.PreferenceItem.TextPreference(\n                    title = stringResource(MR.strings.ext_revoke_trust),\n                    onClick = { trustExtension.revokeAll() },\n                ),\n            ),\n        )\n    }\n', 'func_leitor': '    // INKVERSE pacote 357: renderizador de alta\n    // qualidade mora no Leitor, nao no Avancado.\n    @Composable\n    private fun getRendererGroup(\n        basePreferences: BasePreferences,\n    ): Preference.PreferenceGroup {\n        return Preference.PreferenceGroup(\n            title = stringResource(MR.strings.pref_category_reader),\n            preferenceItems = listOf(\n                Preference.PreferenceItem.SwitchPreference(\n                    preference = basePreferences.highQualityRenderer,\n                    title = stringResource(MR.strings.pref_high_quality_renderer),\n                ),\n            ),\n        )\n    }\n'}


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


def trocar(texto, velho, novo, onde):
    if novo in texto:
        return texto
    if texto.count(velho) != 1:
        print(f"Ancora nao unica em {onde}: {velho[:60]}")
        sys.exit(1)
    return texto.replace(velho, novo, 1)


def remover(texto, linha, onde):
    if linha not in texto:
        return texto
    if texto.count(linha) != 1:
        print(f"Linha nao unica em {onde}: {linha[:60]}")
        sys.exit(1)
    return texto.replace(linha, "", 1)


def fecha_chave(texto, abre):
    profundidade = 0
    i = abre
    while i < len(texto):
        c = texto[i]
        if c == '"':
            i += 1
            while i < len(texto) and texto[i] != '"':
                if texto[i] == "\\":
                    i += 1
                i += 1
        elif c == "{":
            profundidade += 1
        elif c == "}":
            profundidade -= 1
            if profundidade == 0:
                return i
        i += 1
    print("Chave sem fechar; abortando sem escrever.")
    sys.exit(1)


def tirar_funcao(texto, nome, onde):
    marca = "    @Composable\n    private fun " + nome + "("
    if marca not in texto:
        return texto
    if texto.count(marca) != 1:
        print(f"Funcao nao unica em {onde}: {nome}")
        sys.exit(1)
    inicio = texto.index(marca)
    abre = texto.index("{", texto.index(")", inicio))
    fim = fecha_chave(texto, abre) + 1
    if texto[fim:fim + 1] == "\n":
        fim += 1
    return texto[:inicio] + texto[fim:]


def juntar_funcao(texto, funcao, guarda, onde):
    if guarda in texto:
        return texto
    base = texto.rstrip()
    if not base.endswith("}"):
        print(f"Fim inesperado em {onde}; abortando.")
        sys.exit(1)
    return base[:-1].rstrip() + "\n\n" + funcao.rstrip() + "\n}\n"


# Textos novos nos tres idiomas, um a um pra
# convergir de estado parcial sem duplicar.
for idioma, lista in DADOS["textos"].items():
    caminho = raiz / (
        "i18n/src/commonMain/moko-resources/"
        + idioma + "/strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    for chave, valor in lista:
        if 'name="' + chave + '"' in texto:
            continue
        linha = (
            '    <string name="' + chave + '">'
            + valor + "</string>\n"
        )
        if texto.count("</resources>") != 1:
            print(f"strings.xml inesperado: {idioma}")
            sys.exit(1)
        texto = texto.replace(
            "</resources>", linha + "</resources>", 1
        )
    caminho.write_text(texto, encoding="utf-8")

# Biblioteca: atualizacao automatica de
# animes com texto de recurso de idioma.
caminho = raiz / DADOS["LIB"]
texto = caminho.read_text(encoding="utf-8")
for velho, novo in DADOS["pares_lib"]:
    texto = trocar(texto, velho, novo, "Biblioteca")
caminho.write_text(texto, encoding="utf-8")

# Navegar: traducao automatica com recurso
# de idioma e o grupo Extensoes vindo do
# Avancado, igualzinho.
caminho = raiz / DADOS["BRO"]
texto = caminho.read_text(encoding="utf-8")
for velho, novo in DADOS["pares_bro"]:
    texto = trocar(texto, velho, novo, "Navegar")
for linha, antes in DADOS["imports_bro"]:
    if linha not in texto:
        texto = trocar(texto, antes, linha + antes, "Navegar imports")
texto = trocar(
    texto,
    "        val reposAnimeCount = carregarRepositorios(context).size\n",
    "        val reposAnimeCount = carregarRepositorios(context).size\n"
    "        val basePreferences = remember {\n"
    "            context.appGraph.basePreferences\n"
    "        }\n",
    "Navegar preferencias",
)
if "getExtensionsGroup(basePreferences = basePreferences)," not in texto:
    texto = trocar(
        texto,
        "            ),\n        )\n    }\n}",
        "            ),\n"
        "            getExtensionsGroup(basePreferences = basePreferences),\n"
        "        )\n    }\n}",
        "Navegar lista",
    )
texto = juntar_funcao(
    texto, DADOS["func_ext"], "private fun getExtensionsGroup", "Navegar"
)
caminho.write_text(texto, encoding="utf-8")

# Leitor: renderizador de alta qualidade
# vindo do Avancado, grupo proprio.
caminho = raiz / DADOS["REA"]
texto = caminho.read_text(encoding="utf-8")
texto = trocar(
    texto,
    "import eu.kanade.presentation.more.settings.Preference\n",
    "import eu.kanade.domain.base.BasePreferences\n"
    "import eu.kanade.presentation.more.settings.Preference\n",
    "Leitor import",
)
texto = trocar(
    texto,
    "        val readerPref = remember { context.appGraph.readerPreferences }\n",
    "        val readerPref = remember { context.appGraph.readerPreferences }\n"
    "        val basePreferences = remember {\n"
    "            context.appGraph.basePreferences\n"
    "        }\n",
    "Leitor preferencias",
)
texto = trocar(
    texto,
    "            getActionsGroup(readerPreferences = readerPref),\n",
    "            getActionsGroup(readerPreferences = readerPref),\n"
    "            getRendererGroup(basePreferences = basePreferences),\n",
    "Leitor lista",
)
texto = juntar_funcao(
    texto, DADOS["func_leitor"], "private fun getRendererGroup", "Leitor"
)
caminho.write_text(texto, encoding="utf-8")

# Avancado: saem Leitor e Extensoes (foram
# pras telas proprias) e os imports que so
# eles usavam. Biblioteca fica, avaliado.
caminho = raiz / DADOS["ADV"]
texto = caminho.read_text(encoding="utf-8")
texto = tirar_funcao(texto, "getReaderGroup", "Avancado")
texto = tirar_funcao(texto, "getExtensionsGroup", "Avancado")
for linha in DADOS["remover_adv"]:
    texto = remover(texto, linha, "Avancado")
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
caminho.write_text(texto, encoding="utf-8")

criar(
    "docs/architecture/INKVERSE-ORGANIZACAO-CONFIGURACOES-357.md",
    "# Organizacao das configuracoes - fatia 3 (357)\n"
    "\n"
    "\"Proxima\" de 2027-01-02 08:43, continuando a\n"
    "fila registrada depois do 356. A organizacao\n"
    "comecou no 298; a fatia 2 (356) juntou os\n"
    "grupos avancados do Player nos grupos base.\n"
    "\n"
    "Entrou:\n"
    "\n"
    "- Textos fixos em portugues virando recurso de\n"
    "  idioma nos tres idiomas (base, pt-rBR, pt):\n"
    "  grupo de atualizacao automatica de animes na\n"
    "  Biblioteca e grupo de traducao automatica no\n"
    "  Navegar, com o mesmo texto em portugues de\n"
    "  antes. Nome de idioma na lista de traducao\n"
    "  fica nele mesmo. ink_biblioteca_toda ja\n"
    "  existia e foi reusada.\n"
    "- Grupos do Avancado avaliados um a um: Leitor\n"
    "  (renderizador de alta qualidade) foi pra tela\n"
    "  do Leitor e Extensoes (instalador e revogar\n"
    "  confianca, com o dialogo do Shizuku) foi pra\n"
    "  tela do Navegar, onde ficam as lojas.\n"
    "  Biblioteca fica no Avancado: redefinir\n"
    "  marcadores e acao tecnica em tudo de uma vez\n"
    "  e nome de arquivo/hash sao ajuste fino.\n"
    "- Nenhuma opcao mudou de chave, valor, padrao\n"
    "  ou comportamento: so onde ela mora e o texto\n"
    "  virando recurso.\n"
    "\n"
    "Fila registrada que ainda falta: itens do\n"
    "plano 2027 e filas das referencias/Hikari.\n",
    "Organizacao das configuracoes - fatia 3 (357)",
)

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 357\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 357\n"
        + "- Organizacao das configuracoes, fatia 3:\n"
        + "  textos fixos em portugues da atualizacao\n"
        + "  automatica de animes (Biblioteca) e da\n"
        + "  traducao automatica (Navegar) virando\n"
        + "  recurso de idioma nos tres idiomas; grupos\n"
        + "  do Avancado avaliados: Leitor foi pra tela\n"
        + "  do Leitor, Extensoes pra tela do Navegar e\n"
        + "  Biblioteca fica no Avancado (acao tecnica).\n"
        + "  Mesma chave, valor e comportamento.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Duas partes das configurações agora falam o idioma do app"
if guarda not in texto:
    item = (
        "- " + guarda + ": a atualização automática de "
        "animes e a tradução automática estavam sempre "
        "em português, mesmo com o app em outro idioma. "
        "E o renderizador de alta qualidade foi pras "
        "configurações do Leitor e o instalador de "
        "extensões pras do Navegar, onde ficam as lojas. "
        "Nada mudou de valor, só de lugar e de idioma.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Two parts of the settings now speak the app language" not in texto:
    item = (
        "- Two parts of the settings now speak the app "
        "language: automatic anime updates and automatic "
        "translation were always in Portuguese, even with "
        "the app in another language. And the high quality "
        "renderer moved to the Reader settings and the "
        "extension installer to the Browse settings, where "
        "the stores are. Nothing changed value, only place "
        "and language.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 357 aplicado.")
