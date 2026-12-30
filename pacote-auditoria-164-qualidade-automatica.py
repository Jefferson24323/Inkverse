#!/usr/bin/env python3
# INKVERSE pacote 164 - item 46 do PDF de sugestoes:
# qualidade automatica pela internet. Nova opcao em
# Configuracoes -> Player, desligada por padrao;
# desligada, vale a qualidade preferida de sempre.
# Ligada, ao resolver o episodio pela resolucao
# automatica (continuar assistindo, historico) e ao
# trocar de episodio no player, a qualidade segue a
# conexao: Wi-Fi sem custo pega a maior disponivel,
# rede medida (dados moveis ou Wi-Fi cobrado, mesma
# leitura do contador do pacote 162) pega a mais
# perto de 480p. Escolha manual/lembrada continua
# mandando por cima do automatico, e nada troca de
# qualidade no meio do episodio sozinho. Construido
# sobre o main com 11-163, sem desfazer nada.
# Idempotente e de estado parcial: confere tudo
# antes de escrever; ancora ausente ou repetida
# aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

EDITS = {'app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt': [('    val qualidadePreferidaPadrao: Int = 0,\n', '    val qualidadePreferidaPadrao: Int = 0,\n    // INKVERSE pacote 164 (item 46 do PDF):\n    // qualidade automatica pela internet,\n    // desligada por padrao; desligada, vale a\n    // qualidade preferida de sempre.\n    val qualidadeAutomaticaInternet: Boolean = false,\n'), ('            qualidadePreferidaPadrao = guardado.getInt("qualidade_preferida_padrao", 0)\n                .takeIf { it in QUALIDADES_PADRAO } ?: 0,\n', '            qualidadePreferidaPadrao = guardado.getInt("qualidade_preferida_padrao", 0)\n                .takeIf { it in QUALIDADES_PADRAO } ?: 0,\n            qualidadeAutomaticaInternet = guardado.getBoolean(\n                "qualidade_automatica_internet",\n                false,\n            ),\n'), ('    fun prefQualidadePreferidaPadrao(context: Context): Preference<Int> {\n        return prefInteiro(context, "qualidade_preferida_padrao", 0)\n    }\n', '    fun prefQualidadePreferidaPadrao(context: Context): Preference<Int> {\n        return prefInteiro(context, "qualidade_preferida_padrao", 0)\n    }\n\n    // INKVERSE pacote 164 (item 46 do PDF).\n    fun prefQualidadeAutomaticaInternet(\n        context: Context,\n    ): Preference<Boolean> {\n        return prefInterruptor(\n            context,\n            "qualidade_automatica_internet",\n            false,\n        )\n    }\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/ContadorDadosMoveis.kt': [('    private fun amostrarInterno(context: Context, forcar: Boolean) {\n', '    // INKVERSE pacote 164 (item 46 do PDF): a rede\n    // ativa agora e medida (dados moveis ou Wi-Fi\n    // cobrado)? Mesma leitura do contador, pra\n    // qualidade automatica economizar dados.\n    fun redeMedidaAgora(context: Context): Boolean {\n        return runCatching {\n            redeAtual(context.applicationContext) ==\n                Rede.MOVEL\n        }.getOrDefault(false)\n    }\n\n    private fun amostrarInterno(context: Context, forcar: Boolean) {\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeVideos.kt': [('fun escolherVideoAutomatico(\n', '// INKVERSE pacote 164 (item 46 do PDF): qualidade\n// automatica pela internet. Desligada (padrao),\n// vale o de sempre: escolha manual/lembrada, senao\n// a qualidade preferida padrao. Ligada, a escolha\n// manual dele continua mandando por cima; sem\n// escolha manual, Wi-Fi sem custo pega a maior\n// qualidade disponivel (null) e rede medida\n// (dados moveis ou Wi-Fi cobrado, mesma leitura\n// do contador do pacote 162) pega a mais perto\n// de 480p, a economica. Vale ao abrir pela\n// resolucao automatica e ao trocar de episodio;\n// nunca troca no meio do episodio sozinho.\nfun qualidadeEfetivaPelaInternet(\n    context: Context,\n    qualidadeManual: Int?,\n    qualidadePadrao: Int? = null,\n): Int? {\n    val automatica = context.getSharedPreferences(\n        "inkverse_player",\n        Context.MODE_PRIVATE,\n    ).getBoolean("qualidade_automatica_internet", false)\n    if (!automatica) {\n        return qualidadeManual ?: qualidadePadrao\n    }\n    if (qualidadeManual != null) return qualidadeManual\n    return if (ContadorDadosMoveis.redeMedidaAgora(context)) {\n        480\n    } else {\n        null\n    }\n}\n\nfun escolherVideoAutomatico(\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt': [('import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo\n', 'import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo\nimport eu.kanade.tachiyomi.ui.browse.anime.qualidadeEfetivaPelaInternet\n'), ('                val escolhido = resolverEpisodioVizinho(\n                    context = context,\n                    fonteId = fonteId,\n                    animeUrl = urlAnime,\n                    animeTitulo = animeTitulo.orEmpty(),\n                    episodio = vizinho,\n                    servidorPreferido = servidorPreferido,\n                    qualidadePreferida = qualidadePreferida\n                        ?: configPlayer.qualidadePreferidaPadrao\n                            .takeIf { it > 0 },\n                )\n', '                val escolhido = resolverEpisodioVizinho(\n                    context = context,\n                    fonteId = fonteId,\n                    animeUrl = urlAnime,\n                    animeTitulo = animeTitulo.orEmpty(),\n                    episodio = vizinho,\n                    servidorPreferido = servidorPreferido,\n                    // INKVERSE pacote 164: qualidade\n                    // automatica pela internet na\n                    // troca de episodio; a escolha\n                    // manual lembrada manda por cima.\n                    qualidadePreferida =\n                    qualidadeEfetivaPelaInternet(\n                        context = context,\n                        qualidadeManual = qualidadePreferida,\n                        qualidadePadrao =\n                        configPlayer.qualidadePreferidaPadrao\n                            .takeIf { it > 0 },\n                    ),\n                )\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/ContinuarAssistindo.kt': [('            qualidadePreferida = qualidadePreferidaDaFonte(\n                context,\n                carregada.pacote,\n            ),\n', '            // INKVERSE pacote 164: qualidade\n            // automatica pela internet ao retomar;\n            // a preferida da fonte manda por cima.\n            qualidadePreferida =\n            qualidadeEfetivaPelaInternet(\n                context = context,\n                qualidadeManual = qualidadePreferidaDaFonte(\n                    context,\n                    carregada.pacote,\n                ),\n            ),\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeHistorico.kt': [('                    qualidadePreferida = qualidadePreferidaDaFonte(\n                        context,\n                        carregada.pacote,\n                    ),\n', '                    // INKVERSE pacote 164: qualidade\n                    // automatica pela internet ao\n                    // retomar do historico; a preferida\n                    // da fonte manda por cima.\n                    qualidadePreferida =\n                    qualidadeEfetivaPelaInternet(\n                        context = context,\n                        qualidadeManual =\n                        qualidadePreferidaDaFonte(\n                            context,\n                            carregada.pacote,\n                        ),\n                    ),\n')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt': [('                    Preference.PreferenceItem.SwitchPreference(\n                        preference =\n                        PlayerPreferencias.prefExternoSempre(context),\n', '                    Preference.PreferenceItem.SwitchPreference(\n                        preference = PlayerPreferencias\n                            .prefQualidadeAutomaticaInternet(\n                                context,\n                            ),\n                        title = stringResource(\n                            MR.strings\n                                .ink_qualidade_automatica_internet,\n                        ),\n                        subtitle = stringResource(\n                            MR.strings\n                                .ink_qualidade_automatica_resumo,\n                        ),\n                    ),\n                    Preference.PreferenceItem.SwitchPreference(\n                        preference =\n                        PlayerPreferencias.prefExternoSempre(context),\n')]}

STRINGS = {'i18n/src/commonMain/moko-resources/base/strings.xml': ['    <string name="ink_qualidade_automatica_internet">Automatic quality by connection</string>', '    <string name="ink_qualidade_automatica_resumo">On Wi-Fi it picks the best quality available; on mobile data it picks an economical one (around 480p). A quality you chose by hand still wins. Off, the preferred quality above applies</string>'], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': ['    <string name="ink_qualidade_automatica_internet">Qualidade automática pela internet</string>', '    <string name="ink_qualidade_automatica_resumo">No Wi-Fi pega a melhor qualidade disponível; nos dados móveis pega uma econômica (perto de 480p). Qualidade escolhida na mão continua mandando. Desligado, vale a qualidade preferida acima</string>'], 'i18n/src/commonMain/moko-resources/pt/strings.xml': ['    <string name="ink_qualidade_automatica_internet">Qualidade automática pela internet</string>', '    <string name="ink_qualidade_automatica_resumo">No Wi-Fi pega a melhor qualidade disponível; nos dados móveis pega uma econômica (perto de 480p). Qualidade escolhida na mão continua mandando. Desligado, vale a qualidade preferida acima</string>']}

CHANGELOG_SECTION = '\n## INKVERSE pacote 164 — qualidade automática pela internet (item 46 do PDF)\n\n- Nova opção "Qualidade automática pela internet" em Configurações -> Player, desligada por padrão. Ligada, ao abrir um episódio pela resolução automática (continuar assistindo, histórico) e ao trocar de episódio no player, a qualidade segue a conexão: no Wi-Fi pega a melhor disponível e nos dados móveis (ou rede medida) pega uma econômica, perto de 480p. Qualidade escolhida na mão continua mandando por cima do automático, nada troca no meio do episódio sozinho, e desligada vale a qualidade preferida de sempre.\n'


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
    if "INKVERSE pacote 163" not in changelog:
        abortar("pacote 163 ainda nao aplicado")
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
    for relativo, linhas in STRINGS.items():
        texto = ler(relativo)
        if "ink_qualidade_automatica_internet" not in texto:
            marcador = 'name="ink_qualidade_preferida"'
            posicao = texto.find(marcador)
            if posicao < 0:
                abortar("ancora de strings ausente em " + relativo)
            fim_linha = texto.find("\n", posicao)
            if fim_linha < 0:
                abortar("linha de strings sem fim em " + relativo)
            texto = (
                texto[: fim_linha + 1]
                + "\n".join(linhas)
                + "\n"
                + texto[fim_linha + 1 :]
            )
        planejados[relativo] = texto
    if "INKVERSE pacote 164" not in changelog:
        if not changelog.endswith("\n"):
            changelog += "\n"
        changelog += CHANGELOG_SECTION
    planejados["CHANGELOG.md"] = changelog
    for relativo, texto in planejados.items():
        destino = ROOT / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
        print("aplicado: " + relativo)
    print("Pacote 164 aplicado (qualidade automatica).")


if __name__ == "__main__":
    main()
