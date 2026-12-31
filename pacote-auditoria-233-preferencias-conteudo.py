#!/usr/bin/env python3
# INKVERSE pacote 233 - Etapa 7 preferencias de
# conteudo (terceira fatia). Etapa 6 dispensada
# pelo Jefferson e nao implementada. Conta por
# ultimo: preferencias so neste aparelho. Exige a
# secao do pacote 232 no CHANGELOG e aborta sem
# escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'docs/architecture/INKVERSE-CONTEUDO-PREFERENCIAS-233.md': '# INKVERSE — Etapa 7: preferencias de conteudo (pacote 233)\n\nTerceira fatia da Etapa 7, na fila do pacote 232.\nA Etapa 6 foi dispensada pelo Jefferson em\n2026-12-31 e nao deve ser implementada. Conta por\nultimo: preferencias guardadas so neste aparelho,\nsem sincronizacao simulada.\n\n## O que entrou\n\n- Configuracoes > Aparencia > Preferencias de\n  conteudo: generos preferidos e categorias\n  preferidas (separados por virgula) e tipos\n  preferidos (manga, manhwa, manhua, HQ e anime),\n  com Limpar preferencias.\n- A secao Para voce do Inicio usa isso de verdade:\n  candidato com genero preferido, categoria\n  preferida da biblioteca ou tipo preferido sobe\n  na ordem, sem esconder o resto e sem inventar\n  obra. Sem preferencia nenhuma, a ordem e a de\n  antes (perfil aprendido do que ele le e assiste).\n- Preferencia sozinha ja ranqueia: mesmo sem\n  historico suficiente pro perfil aprendido, os\n  generos/categorias/tipos escolhidos ordenam as\n  novidades. Modo anonimo continua sem coletar\n  nem recomendar.\n\n## Fila da Etapa 7\n\n1. Perfil local editavel (pacote 231).\n2. Home configuravel (pacote 232).\n3. Preferencias de conteudo (este pacote).\n4. Personalizacao visual fina: densidade e\n   tamanho de texto com previa.\n5. Recomendacoes controladas: desligar\n   personalizacao e limpar dados locais.\n'}

EDICOES = {'app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt': [('    val homeShortcutsHidden: Preference<String> =\n        preferenceStore.getString("pref_home_shortcuts_hidden", "")\n', '    val homeShortcutsHidden: Preference<String> =\n        preferenceStore.getString("pref_home_shortcuts_hidden", "")\n\n    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo, vazias = sem preferencia declarada.\n    val contentGenres: Preference<String> =\n        preferenceStore.getString("pref_content_genres", "")\n    val contentCategories: Preference<String> =\n        preferenceStore.getString("pref_content_categories", "")\n    val contentTypes: Preference<String> =\n        preferenceStore.getString("pref_content_types", "")\n')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAppearanceScreen.kt': [('import androidx.compose.runtime.getValue\n', 'import androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\n'), ('import androidx.compose.runtime.remember\n', 'import androidx.compose.runtime.remember\nimport androidx.compose.runtime.setValue\n'), ('import androidx.compose.material3.MaterialTheme\n', 'import androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.OutlinedTextField\n'), ('            getHomeGroup(uiPreferences = uiPreferences),\n', '            getHomeGroup(uiPreferences = uiPreferences),\n            getContentGroup(uiPreferences = uiPreferences),\n'), ('    }\n}\n\n@Composable\nprivate fun LinhasOrdemInicio(\n', '    }\n\n    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo que influenciam o Para voce local.\n    @Composable\n    private fun getContentGroup(\n        uiPreferences: UiPreferences,\n    ): Preference.PreferenceGroup {\n        var generos by remember {\n            mutableStateOf(uiPreferences.contentGenres.get())\n        }\n        var categorias by remember {\n            mutableStateOf(uiPreferences.contentCategories.get())\n        }\n        val tiposSalvos by uiPreferences.contentTypes\n            .collectAsState()\n        val tipos = tiposSalvos.split(",")\n            .map { it.trim() }\n            .filter { it.isNotEmpty() }\n            .toSet()\n        val rotulosTipos = listOf(\n            "manga" to stringResource(MR.strings.ink_mangas),\n            "manhwa" to stringResource(\n                MR.strings.ink_retro_formato_manhwa,\n            ),\n            "manhua" to stringResource(\n                MR.strings.ink_retro_formato_manhua,\n            ),\n            "comic" to stringResource(\n                MR.strings.ink_retro_formato_hq,\n            ),\n            "anime" to stringResource(MR.strings.ink_animes),\n        )\n        return Preference.PreferenceGroup(\n            title = stringResource(\n                MR.strings.ink_conteudo_preferencias,\n            ),\n            preferenceItems = listOf(\n                Preference.PreferenceItem.CustomPreference(\n                    title = stringResource(\n                        MR.strings.ink_conteudo_preferencias,\n                    ),\n                ) {\n                    Column {\n                        Text(\n                            text = stringResource(\n                                MR.strings.ink_conteudo_resumo,\n                            ),\n                            style = MaterialTheme\n                                .typography.bodySmall,\n                        )\n                        OutlinedTextField(\n                            value = generos,\n                            onValueChange = {\n                                generos = it\n                                uiPreferences.contentGenres.set(it)\n                            },\n                            label = {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_conteudo_generos,\n                                    ),\n                                )\n                            },\n                            placeholder = {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_conteudo_generos_dica,\n                                    ),\n                                )\n                            },\n                            singleLine = true,\n                            modifier = Modifier\n                                .fillMaxWidth()\n                                .padding(top = 12.dp),\n                        )\n                        OutlinedTextField(\n                            value = categorias,\n                            onValueChange = {\n                                categorias = it\n                                uiPreferences.contentCategories\n                                    .set(it)\n                            },\n                            label = {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_conteudo_categorias,\n                                    ),\n                                )\n                            },\n                            placeholder = {\n                                Text(\n                                    stringResource(\n                                        MR.strings\n                                            .ink_conteudo_categorias_dica,\n                                    ),\n                                )\n                            },\n                            singleLine = true,\n                            modifier = Modifier\n                                .fillMaxWidth()\n                                .padding(top = 12.dp),\n                        )\n                        Text(\n                            text = stringResource(\n                                MR.strings.ink_conteudo_tipos,\n                            ),\n                            style = MaterialTheme\n                                .typography.titleSmall,\n                            modifier = Modifier.padding(top = 12.dp),\n                        )\n                        rotulosTipos.forEach { (chave, rotulo) ->\n                            Row(\n                                modifier = Modifier.fillMaxWidth(),\n                                verticalAlignment =\n                                Alignment.CenterVertically,\n                            ) {\n                                Text(\n                                    text = rotulo,\n                                    modifier = Modifier.weight(1f),\n                                )\n                                Switch(\n                                    checked = chave in tipos,\n                                    onCheckedChange = { ligado ->\n                                        val novos = if (ligado) {\n                                            tipos + chave\n                                        } else {\n                                            tipos - chave\n                                        }\n                                        uiPreferences.contentTypes\n                                            .set(\n                                                novos\n                                                    .joinToString(","),\n                                            )\n                                    },\n                                )\n                            }\n                        }\n                        TextButton(\n                            onClick = {\n                                generos = ""\n                                categorias = ""\n                                uiPreferences.contentGenres.set("")\n                                uiPreferences.contentCategories\n                                    .set("")\n                                uiPreferences.contentTypes.set("")\n                            },\n                        ) {\n                            Text(\n                                stringResource(\n                                    MR.strings.ink_conteudo_limpar,\n                                ),\n                            )\n                        }\n                    }\n                },\n            ),\n        )\n    }\n}\n\n@Composable\nprivate fun LinhasOrdemInicio(\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/RecomendacoesInicioViewModel.kt': [('    preferenceStore: PreferenceStore,\n', '    private val preferenceStore: PreferenceStore,\n'), ('            "|" + anonimo\n', '            "|" + anonimo + "|" + preferenciasConteudo()\n'), ('        if (perfil.genreWeights.isEmpty()) {\n            return RecomendacoesInicioUiState()\n        }\n', '        // INKVERSE pacote 233 (Etapa 7): preferencia\n        // declarada ranqueia mesmo sem perfil aprendido.\n        if (perfil.genreWeights.isEmpty() &&\n            preferenciasConteudo().isBlank()\n        ) {\n            return RecomendacoesInicioUiState()\n        }\n'), ('        val generosTop = perfil.genreWeights.entries\n', '        // INKVERSE pacote 233 (Etapa 7): generos,\n        // categorias e tipos preferidos sobem na ordem\n        // do Para voce, sem esconder o resto.\n        val prefGeneros = conjuntoPreferencia(\n            "pref_content_genres",\n        )\n        val prefCategorias = conjuntoPreferencia(\n            "pref_content_categories",\n        )\n        val prefTipos = conjuntoPreferencia(\n            "pref_content_types",\n        )\n        val categoriasPorManga = if (prefCategorias.isEmpty()) {\n            emptyMap()\n        } else {\n            database.categoryQueries\n                .getCategoriesByMangaIds(candidatos.map { it.id })\n                .awaitAsList { mangaId, _, nome, _, _ ->\n                    mangaId to nome\n                }\n                .groupBy({ it.first }, { it.second })\n        }\n        val candidatosPorId = candidatos.associateBy { it.id }\n        val ranqueadasOrdenadas = ranqueadas\n            .sortedByDescending { recomendacao ->\n                val mangaId = recomendacao.item.id\n                    .substringAfterLast(\':\')\n                    .toLongOrNull()\n                val manga = mangaId?.let { candidatosPorId[it] }\n                if (manga == null) {\n                    0\n                } else {\n                    val generosManga = generosDe(manga)\n                        .map { it.lowercase(Locale.ROOT) }\n                        .toSet()\n                    val categoriasManga = categoriasPorManga\n                        .getOrDefault(manga.id, emptyList())\n                        .map { it.lowercase(Locale.ROOT) }\n                        .toSet()\n                    generosManga.intersect(prefGeneros).size * 3 +\n                        categoriasManga\n                            .intersect(prefCategorias).size * 2 +\n                        if (formatoDe(manga).name\n                                .lowercase(Locale.ROOT) in prefTipos\n                        ) {\n                            2\n                        } else {\n                            0\n                        }\n                }\n            }\n        val generosTop = perfil.genreWeights.entries\n'), ('            recomendacoes = ranqueadas.mapNotNull { recomendacao ->\n', '            recomendacoes = ranqueadasOrdenadas\n                .mapNotNull { recomendacao ->\n'), ('    private fun generosDe(manga: Manga): List<String> =\n', '    // INKVERSE pacote 233 (Etapa 7): preferencias de\n    // conteudo guardadas so neste aparelho.\n    private fun preferenciasConteudo(): String =\n        listOf(\n            "pref_content_genres",\n            "pref_content_categories",\n            "pref_content_types",\n        ).joinToString("|") { chave ->\n            preferenceStore.getString(chave, "").get()\n        }\n\n    private fun conjuntoPreferencia(chave: String): Set<String> =\n        preferenceStore.getString(chave, "").get()\n            .split(\',\')\n            .map { it.trim().lowercase(Locale.ROOT) }\n            .filter { it.isNotEmpty() }\n            .toSet()\n\n    private fun generosDe(manga: Manga): List<String> =\n')]}

TEXTOS = {'i18n/src/commonMain/moko-resources/base/strings.xml': [('ink_conteudo_preferencias', 'Content preferences'), ('ink_conteudo_resumo', 'Preferred genres, categories and types move up in For you. Stored only on this device.'), ('ink_conteudo_generos', 'Preferred genres'), ('ink_conteudo_generos_dica', 'Action, Romance, Fantasy'), ('ink_conteudo_categorias', 'Preferred categories'), ('ink_conteudo_categorias_dica', 'Library category names'), ('ink_conteudo_tipos', 'Preferred types'), ('ink_conteudo_limpar', 'Clear preferences')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('ink_conteudo_preferencias', 'Preferências de conteúdo'), ('ink_conteudo_resumo', 'Gêneros, categorias e tipos preferidos sobem no Para você. Guardado só neste aparelho.'), ('ink_conteudo_generos', 'Gêneros preferidos'), ('ink_conteudo_generos_dica', 'Ação, Romance, Fantasia'), ('ink_conteudo_categorias', 'Categorias preferidas'), ('ink_conteudo_categorias_dica', 'Nomes das categorias da biblioteca'), ('ink_conteudo_tipos', 'Tipos preferidos'), ('ink_conteudo_limpar', 'Limpar preferências')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('ink_conteudo_preferencias', 'Preferências de conteúdo'), ('ink_conteudo_resumo', 'Gêneros, categorias e tipos preferidos sobem no Para você. Guardado só neste aparelho.'), ('ink_conteudo_generos', 'Gêneros preferidos'), ('ink_conteudo_generos_dica', 'Ação, Romance, Fantasia'), ('ink_conteudo_categorias', 'Categorias preferidas'), ('ink_conteudo_categorias_dica', 'Nomes das categorias da biblioteca'), ('ink_conteudo_tipos', 'Tipos preferidos'), ('ink_conteudo_limpar', 'Limpar preferências')]}

NOVIDADE_PT = '- Preferências de conteúdo chegaram em Configurações → Aparência: gêneros, categorias e tipos preferidos sobem no Para você, guardados só neste aparelho.\n'
NOVIDADE_EN = '- Content preferences arrived in Settings → Appearance: preferred genres, categories and types move up in For you, stored only on this device.\n'

SECAO_CHANGELOG = '\n## INKVERSE pacote 233 — Etapa 7 preferencias de conteudo\n\nTerceira fatia da Etapa 7, na fila do pacote 232\n(documento em\ndocs/architecture/INKVERSE-CONTEUDO-PREFERENCIAS-233.md;\na Etapa 6 foi dispensada pelo Jefferson em\n2026-12-31 e nao deve ser implementada).\nConfiguracoes > Aparencia > Preferencias de\nconteudo: generos e categorias preferidos\n(separados por virgula) e tipos preferidos\n(manga, manhwa, manhua, HQ e anime), com Limpar\npreferencias. A secao Para voce do Inicio sobe\ncandidato com genero, categoria da biblioteca ou\ntipo preferido, sem esconder o resto; preferencia\ndeclarada ranqueia mesmo sem perfil aprendido, e\nsem preferencia a ordem e a de antes. Conta por\nultimo (decisao dele de 2026-12-31): guardado so\nneste aparelho, sem sincronizacao simulada. Fila\nda etapa: personalizacao visual fina e\nrecomendacoes controladas. Sem migracao, sem\napagar dado; NOVIDADES anotado pt+en.\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "Preferências de conteúdo chegaram" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 233 -->",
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
    if "## INKVERSE pacote 232" not in texto_changelog:
        print(
            "Pacote 233 aguardando: o pacote 232 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 232."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 233 abortado: arquivo novo ja "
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
                    "Pacote 233 abortado: ancora nao unica "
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
                if "ink_home_configuravel" in linha
                and "ink_home_configuravel_resumo" not in linha
            ]
            if len(linha) != 1:
                print(
                    "Pacote 233 abortado: ancora de texto "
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

    if "## INKVERSE pacote 233" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 233 aplicado: preferencias de conteudo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
