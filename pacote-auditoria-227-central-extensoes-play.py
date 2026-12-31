#!/usr/bin/env python3
"""INKVERSE pacote 227 - Etapa 5 central de extensoes.

Segunda fatia da Etapa 5, na fila do pacote 226: a
lista de extensoes de anime e os detalhes da extensao
mostram tipo e capacidades do contrato do Play
(LEGACY_ANIME: so ANIME, sem presumir filme, serie ou
dorama). Nenhuma extensao substituida, nenhuma fonte
embutida, nenhum scraping, nenhuma tela falsa. Conta
por ultimo (decisao do Jefferson, 2026-12-31). Nunca
toca .github/workflows/. Exige o pacote 226 aplicado;
antes dele, aborta sem escrever. Idempotente e
convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {'docs/architecture/INKVERSE-PLAY-EXTENSIONS-227.md': '# INKVERSE Play + Extensions — pacote 227\n\nSegunda fatia da Etapa 5, na fila do pacote 226:\ncentral de extensoes mostrando capacidades e\ncategorias. Conta/sincronizacao por ultimo (decisao do\nJefferson em 2026-12-31).\n\n## O que o 227 fez\n\n- Selos de tipo e capacidades do contrato do Play\n  (`PlaySourceCapabilities`, pacote 226) em cada item\n  da lista de extensoes de anime (instaladas e\n  disponiveis) e na secao "Suporta" dos detalhes da\n  extensao instalada.\n- Extensao de anime atual e `LEGACY_ANIME`: selo\n  Anime + catalogo, busca, detalhes, episodios e\n  reproducao. Nenhuma extensao vira filme, serie ou\n  dorama por presuncao; tipo novo so aparece quando\n  uma fonte declarar no contrato.\n- Nenhuma extensao existente substituida, nenhuma\n  fonte embutida, nenhum scraping, nenhuma tela falsa,\n  nenhum dado tocado. Textos novos nos tres idiomas.\n\n## Fila da Etapa 5\n\n1. Pesquisa unificada por categoria, so fontes\n   habilitadas compativeis, concorrencia limitada,\n   timeout/cancelamento e fonte identificada no\n   resultado (reusando busca global/unificada atual).\n2. Catalogo e detalhes do Play por tipo, reusando\n   biblioteca, historico, downloads e player do anime.\n3. Listas e acompanhamento locais por tipo (quero\n   assistir, assistindo, pausado, concluido, abandonado;\n   filme: quero assistir/assistido).\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeComponentesTab.kt': [('import androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.PaddingValues\n', 'import androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.FlowRow\nimport androidx.compose.foundation.layout.PaddingValues\n'), ('import androidx.compose.ui.unit.dp\nimport coil3.compose.AsyncImage\n', 'import androidx.compose.ui.unit.dp\nimport app.inkverse.feature.watch.PlayCapability\nimport app.inkverse.feature.watch.PlaySourceCapabilities\nimport app.inkverse.feature.watch.WatchContentType\nimport coil3.compose.AsyncImage\n'), ('/**\n * Ícone da extensão:', '// INKVERSE pacote 227 (Etapa 5): central de extensoes\n// mostrando tipo e capacidades do contrato do Play\n// (pacote 226). Extensao de anime atual e LEGACY_ANIME:\n// so ANIME, sem presumir filme, serie ou dorama.\n@Composable\ninternal fun rotuloTipoPlay(tipo: WatchContentType): String =\n    stringResource(\n        when (tipo) {\n            WatchContentType.ANIME -> MR.strings.ink_anime\n            WatchContentType.MOVIE -> MR.strings.ink_play_filme\n            WatchContentType.SERIES -> MR.strings.ink_play_serie\n            WatchContentType.DRAMA -> MR.strings.ink_play_dorama\n        },\n    )\n\n@Composable\ninternal fun rotuloCapacidadePlay(\n    capacidade: PlayCapability,\n): String =\n    stringResource(\n        when (capacidade) {\n            PlayCapability.CATALOG ->\n                MR.strings.ink_play_capacidade_catalogo\n            PlayCapability.SEARCH ->\n                MR.strings.ink_play_capacidade_busca\n            PlayCapability.DETAILS ->\n                MR.strings.ink_play_capacidade_detalhes\n            PlayCapability.EPISODES ->\n                MR.strings.ink_play_capacidade_episodios\n            PlayCapability.PLAYBACK ->\n                MR.strings.ink_play_capacidade_reproducao\n            PlayCapability.TRACKING ->\n                MR.strings.ink_play_capacidade_acompanhamento\n        },\n    )\n\n@Composable\ninternal fun SeloPlay(texto: String) {\n    Text(\n        text = texto,\n        style = MaterialTheme.typography.labelSmall,\n        color = MaterialTheme.colorScheme.onSecondaryContainer,\n        maxLines = 1,\n        softWrap = false,\n        modifier = Modifier\n            .background(\n                color = MaterialTheme.colorScheme\n                    .secondaryContainer,\n                shape = MaterialTheme.shapes.small,\n            )\n            .padding(horizontal = 8.dp, vertical = 2.dp),\n    )\n}\n\n@Composable\ninternal fun SelosCapacidadesPlay(\n    capacidades: PlaySourceCapabilities =\n        PlaySourceCapabilities.LEGACY_ANIME,\n) {\n    FlowRow(\n        horizontalArrangement = Arrangement.spacedBy(6.dp),\n        verticalArrangement = Arrangement.spacedBy(4.dp),\n    ) {\n        capacidades.contentTypes.forEach { tipo ->\n            SeloPlay(rotuloTipoPlay(tipo))\n        }\n        capacidades.capabilities.forEach { capacidade ->\n            SeloPlay(rotuloCapacidadePlay(capacidade))\n        }\n    }\n}\n\n/**\n * Ícone da extensão:')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt': [('                if (extensao.adulta) {\n                    Spacer(Modifier.width(6.dp))\n                    SeloAdultoAnime()\n                }\n            }\n        }\n        // INKVERSE pacote 177:', '                if (extensao.adulta) {\n                    Spacer(Modifier.width(6.dp))\n                    SeloAdultoAnime()\n                }\n            }\n            // INKVERSE pacote 227: tipo e\n            // capacidades que a extensao suporta\n            // (contrato do Play, pacote 226).\n            Spacer(Modifier.height(4.dp))\n            SelosCapacidadesPlay()\n        }\n        // INKVERSE pacote 177:')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensaoDetalhesScreen.kt': [('                HorizontalDivider()\n                PreferenceGroupHeader(\n                    title = stringResource(MR.strings.label_sources),\n                )\n', '                HorizontalDivider()\n                // INKVERSE pacote 227: tipo e\n                // capacidades do contrato do Play\n                // (pacote 226) nos detalhes.\n                PreferenceGroupHeader(\n                    title = stringResource(\n                        MR.strings.ink_play_suporta,\n                    ),\n                )\n                Column(\n                    modifier = Modifier.padding(\n                        horizontal = 16.dp,\n                        vertical = 8.dp,\n                    ),\n                ) {\n                    SelosCapacidadesPlay()\n                }\n                HorizontalDivider()\n                PreferenceGroupHeader(\n                    title = stringResource(MR.strings.label_sources),\n                )\n')], 'i18n/src/commonMain/moko-resources/base/strings.xml': [('    <string name="ink_pip_janela_flutuante">PiP (floating window)</string>\n', '    <string name="ink_pip_janela_flutuante">PiP (floating window)</string>\n    <string name="ink_play_capacidade_acompanhamento">Tracking</string>\n    <string name="ink_play_capacidade_busca">Search</string>\n    <string name="ink_play_capacidade_catalogo">Catalog</string>\n    <string name="ink_play_capacidade_detalhes">Details</string>\n    <string name="ink_play_capacidade_episodios">Episodes</string>\n    <string name="ink_play_capacidade_reproducao">Playback</string>\n    <string name="ink_play_dorama">Drama</string>\n    <string name="ink_play_filme">Movie</string>\n    <string name="ink_play_serie">Series</string>\n    <string name="ink_play_suporta">Supports</string>\n')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('    <string name="ink_pip_janela_flutuante">PiP (janela flutuante)</string>\n', '    <string name="ink_pip_janela_flutuante">PiP (janela flutuante)</string>\n    <string name="ink_play_capacidade_acompanhamento">Acompanhamento</string>\n    <string name="ink_play_capacidade_busca">Busca</string>\n    <string name="ink_play_capacidade_catalogo">Catálogo</string>\n    <string name="ink_play_capacidade_detalhes">Detalhes</string>\n    <string name="ink_play_capacidade_episodios">Episódios</string>\n    <string name="ink_play_capacidade_reproducao">Reprodução</string>\n    <string name="ink_play_dorama">Dorama</string>\n    <string name="ink_play_filme">Filme</string>\n    <string name="ink_play_serie">Série</string>\n    <string name="ink_play_suporta">Suporta</string>\n')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('    <string name="ink_pip_janela_flutuante">PiP (janela flutuante)</string>\n', '    <string name="ink_pip_janela_flutuante">PiP (janela flutuante)</string>\n    <string name="ink_play_capacidade_acompanhamento">Acompanhamento</string>\n    <string name="ink_play_capacidade_busca">Busca</string>\n    <string name="ink_play_capacidade_catalogo">Catálogo</string>\n    <string name="ink_play_capacidade_detalhes">Detalhes</string>\n    <string name="ink_play_capacidade_episodios">Episódios</string>\n    <string name="ink_play_capacidade_reproducao">Reprodução</string>\n    <string name="ink_play_dorama">Dorama</string>\n    <string name="ink_play_filme">Filme</string>\n    <string name="ink_play_serie">Série</string>\n    <string name="ink_play_suporta">Suporta</string>\n')], 'NOVIDADES.md': [('<!-- ate-pacote: 225 -->\n\n## Português\n\n## English\n', '<!-- ate-pacote: 227 -->\n\n## Português\n\n- A lista de extensões de anime agora mostra o que\n  cada uma suporta: o tipo de conteúdo e as\n  capacidades (catálogo, busca, detalhes, episódios\n  e reprodução), também nos detalhes da extensão.\n\n## English\n\n- The anime extension list now shows what each one\n  supports: content type and capabilities (catalog,\n  search, details, episodes and playback), also in\n  the extension details.\n')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 227 — Etapa 5 central de extensões\n\nSegunda fatia da Etapa 5 (fila do pacote 226): a\nlista de extensões de anime e os detalhes da extensão\nmostram tipo e capacidades do contrato do Play\n(`LEGACY_ANIME`: Anime + catálogo, busca, detalhes,\nepisódios e reprodução), sem presumir filme, série ou\ndorama. Nenhuma extensão existente substituída,\nnenhuma fonte embutida, nenhum scraping, nenhuma tela\nfalsa, nenhum dado tocado. Conta/sincronização segue\npor último (decisão do Jefferson em 2026-12-31). Sem\nmigração; textos novos nos três idiomas e NOVIDADES\nanotado pt+en.\n'


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 226" not in texto_changelog:
        print(
            "Pacote 227 aguardando: o pacote 226 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 226."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 227 abortado: arquivo novo ja "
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
                    "Pacote 227 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 227" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 227 aplicado: central de extensoes Play.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
