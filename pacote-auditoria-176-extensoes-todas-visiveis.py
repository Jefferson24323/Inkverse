#!/usr/bin/env python3
# INKVERSE pacote 176 - extensoes todas visiveis.
# Pedido do Jefferson com print de Navegar -> Animes ->
# Extensoes ("95 extensao(oes) 18+ oculta(s) pelo
# filtro. Mostrar todas as extensoes"): "Em vez de ter
# um botao de mostrar todas extensoes oculta, ja mostra
# as extensoes todas". Causa: o pacote 163 ligou
# "Incluir fontes 18+" em Configuracoes -> Navegar so
# pra busca; a lista de extensoes tinha estado proprio
# (mostrarAdultas) nascendo desligado a cada abertura.
# Agora a lista le e grava a mesma escolha das
# configuracoes, ligada por padrao, e o aviso/botao
# saem da tela. So esconde se ele desligar. O lado
# manga ja mostrava todas (sem filtro 18+).
# Construido sobre o main com 11-175, sem desfazer
# nada. Nao toca em .github/workflows/. Idempotente e
# de estado parcial: confere tudo antes de escrever;
# ancora ausente ou repetida aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

SECAO = '\n## INKVERSE pacote 176 — extensões todas visíveis\n\n- A lista de extensões de anime mostra todas direto,\n  sem o aviso de extensões 18+ ocultas nem o botão\n  "Mostrar todas as extensões". A causa era um estado\n  próprio da tela nascendo desligado, separado da\n  escolha "Incluir fontes 18+" de Configurações →\n  Navegar (pacote 163); agora a lista lê e grava a\n  mesma escolha, ligada por padrão. Só esconde se\n  desligar nas configurações (ou no filtro da tela,\n  que grava a mesma escolha). O lado mangá já\n  mostrava todas.\n'

EDITS = [('app/src/main/java/eu/kanade/tachiyomi/util/BuscaAnimePreferencias.kt', '    fun preferenciaIncluirFontes18(context: Context): Preference<Boolean> {', '    // INKVERSE pacote 176: a lista de extensoes de anime\n    // le e grava a mesma escolha das configuracoes.\n    fun definirIncluirFontes18(context: Context, incluir: Boolean) {\n        prefs(context).edit().putBoolean(CHAVE_INCLUIR_18, incluir).apply()\n    }\n\n    fun preferenciaIncluirFontes18(context: Context): Preference<Boolean> {'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt', '    var mostrarAdultas by mutableStateOf(false)', '    // INKVERSE pacote 176: nasce mostrando todas; a tela\n    // sincroniza com Configuracoes -> Navegar ao abrir.\n    var mostrarAdultas by mutableStateOf(true)'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt', 'import eu.kanade.presentation.components.TabContent\n', 'import eu.kanade.presentation.components.TabContent\nimport eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt', '                onClick = { estado.mostrarAdultas = !estado.mostrarAdultas },', '                onClick = {\n                    estado.mostrarAdultas = !estado.mostrarAdultas\n                    BuscaAnimePreferencias.definirIncluirFontes18(\n                        context,\n                        estado.mostrarAdultas,\n                    )\n                },'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt', 'import androidx.compose.ui.unit.dp\n', 'import androidx.compose.ui.unit.dp\nimport eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt', '    LaunchedEffect(Unit) {\n        if (!estado.iniciou) estado.atualizar(context, escopo)\n    }', '    LaunchedEffect(Unit) {\n        // INKVERSE pacote 176: extensoes 18+ seguem a\n        // escolha de Configuracoes -> Navegar (ligada por\n        // padrao, pacote 163), sem aviso nem botao na tela.\n        estado.mostrarAdultas =\n            BuscaAnimePreferencias.incluirFontes18(context)\n        if (!estado.iniciou) estado.atualizar(context, escopo)\n    }'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt', '                                onCheckedChange = { estado.mostrarAdultas = it },', '                                onCheckedChange = {\n                                    estado.mostrarAdultas = it\n                                    BuscaAnimePreferencias\n                                        .definirIncluirFontes18(context, it)\n                                },'), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt', '    // INKVERSE (auditoria 61): extensao escondida pelo\n    // filtro (18+ desligado ou idioma escolhido) nao\n    // some em silencio: a lista avisa quantas sao e\n    // oferece mostrar tudo, igual ao aviso de Fontes.\n    val ocultasAdultas = if (estado.mostrarAdultas) {\n        0\n    } else {\n        estado.extensoes.count { extensao ->\n            extensao.adulta && combinaBusca(extensao)\n        }\n    }\n    val ocultasIdioma = if (estado.filtroIdioma == "todas") {\n        0\n    } else {\n        estado.extensoes.count { extensao ->\n            extensao.pacote !in estado.instaladas &&\n                extensao.idioma != estado.filtroIdioma &&\n                (estado.mostrarAdultas || !extensao.adulta) &&\n                combinaBusca(extensao)\n        }\n    }\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt', '                    if (ocultasAdultas > 0 || ocultasIdioma > 0) {\n                        item(key = "aviso-ocultas") {\n                            Column(\n                                modifier = Modifier.padding(\n                                    horizontal = 16.dp,\n                                    vertical = 8.dp,\n                                ),\n                            ) {\n                                if (ocultasAdultas > 0) {\n                                    Text(\n                                        text = ocultasAdultas.toString() +\n                                            " extensão(ões) 18+ oculta(s) " +\n                                            "pelo filtro.",\n                                        style = MaterialTheme.typography\n                                            .bodyMedium,\n                                        color = MaterialTheme.colorScheme\n                                            .onSurfaceVariant,\n                                    )\n                                }\n                                if (ocultasIdioma > 0) {\n                                    Text(\n                                        text = ocultasIdioma.toString() +\n                                            " extensão(ões) de outro " +\n                                            "idioma oculta(s) pelo filtro.",\n                                        style = MaterialTheme.typography\n                                            .bodyMedium,\n                                        color = MaterialTheme.colorScheme\n                                            .onSurfaceVariant,\n                                    )\n                                }\n                                TextButton(\n                                    onClick = {\n                                        estado.mostrarAdultas = true\n                                        estado.filtroIdioma = "todas"\n                                    },\n                                ) {\n                                    Text(stringResource(MR.strings.ink_mostrar_todas_as_extensoes))\n                                }\n                            }\n                        }\n                    }\n', ''), ('i18n/src/commonMain/moko-resources/base/strings.xml', '    <string name="ink_mostrar_todas_as_extensoes">Show all extensions</string>\n', ''), ('i18n/src/commonMain/moko-resources/pt/strings.xml', '    <string name="ink_mostrar_todas_as_extensoes">Mostrar todas as extensões</string>\n', ''), ('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml', '    <string name="ink_mostrar_todas_as_extensoes">Mostrar todas as extensões</string>\n', '')]


def main() -> int:
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("CHANGELOG.md nao encontrado; abortando.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 175" not in texto_changelog:
        print("Pacote 175 ainda nao aplicado; abortando sem escrever.")
        return 1
    textos = {}
    for caminho, antigo, novo in EDITS:
        if caminho not in textos:
            arquivo = ROOT / caminho
            if not arquivo.exists():
                print("Arquivo nao encontrado: " + caminho)
                return 1
            textos[caminho] = arquivo.read_text(encoding="utf-8")
        texto = textos[caminho]
        if novo and texto.count(novo) == 1 and (
            texto.count(antigo) == 0
            or (antigo in novo and texto.count(antigo) == 1)
        ):
            continue
        if not novo and texto.count(antigo) == 0:
            continue
        if texto.count(antigo) != 1:
            print("Ancora ausente ou repetida em " + caminho)
            return 1
        textos[caminho] = texto.replace(antigo, novo, 1)
    if "pacote 176" not in texto_changelog:
        textos["CHANGELOG.md"] = texto_changelog.rstrip("\n") + "\n" + SECAO
    for caminho, texto in textos.items():
        (ROOT / caminho).write_text(texto, encoding="utf-8")
    print("Pacote 176 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
