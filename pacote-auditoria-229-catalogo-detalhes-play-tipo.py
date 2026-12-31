#!/usr/bin/env python3
# INKVERSE pacote 229 - Etapa 5 catalogo/detalhes Play
# por tipo. Selo do tipo declarado pela fonte (contrato
# do pacote 226) na ficha e nos cartoes do catalogo;
# biblioteca, historico, downloads e player do anime
# reusados, sem substituir extensao, sem fonte
# embutida, sem scraping e sem tela falsa. Extensao
# antiga vale como so ANIME (LEGACY_ANIME). Conta por
# ultimo. Exige a secao do pacote 228 no CHANGELOG e
# aborta sem escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'docs/architecture/INKVERSE-PLAY-EXTENSIONS-229.md': '# INKVERSE Play — catalogo e detalhes por tipo (pacote 229)\n\nQuarta fatia da Etapa 5 (fila do pacote 228), conta\npor ultimo: o catalogo e a ficha do conteudo mostram\no tipo do Play (filme, serie, anime, dorama) pelo\ncontrato declarado pela fonte no pacote 226.\n\n## O que ja existia e foi reusado\n\n- Biblioteca, historico, downloads, categorias,\n  pastas, assistir depois, anotacoes, backup e player\n  MPV do lado anime: a ficha ja usa todos, e nenhum\n  foi duplicado nem substituido.\n- Selos e rotulos de tipo/capacidade da central de\n  extensoes (pacote 227) e chips de categoria da\n  pesquisa (pacote 228).\n- Extensao de anime atual declarada `LEGACY_ANIME`:\n  so ANIME, sem presumir filme, serie ou dorama.\n\n## O que o 229 fez\n\n- `SeloTipoPlay`: selo do tipo unico declarado pela\n  fonte; fonte com mais de um tipo nao ganha selo\n  unico inventado.\n- Ficha do conteudo: selo do tipo no cabecalho, junto\n  de status e fonte.\n- Catalogo da fonte: selo do tipo no cartao em grade\n  (some na selecao em lote) e no item em lista.\n\nNenhuma extensao existente substituida, nenhuma fonte\nembutida, nenhum scraping, nenhuma tela falsa, nenhum\ndado tocado. Sem migracao. Textos reusados dos pacotes\n227/228, sem texto novo.\n\n## Fila restante da Etapa 5\n\nListas e acompanhamento locais por tipo (quero\nassistir, assistindo, pausado, concluido, abandonado;\nfilme: quero assistir/assistido), sem simular sync\nenquanto a conta segue por ultimo.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeComponentesTab.kt': [('        capacidades.capabilities.forEach { capacidade ->\n            SeloPlay(rotuloCapacidadePlay(capacidade))\n        }\n    }\n}\n', '        capacidades.capabilities.forEach { capacidade ->\n            SeloPlay(rotuloCapacidadePlay(capacidade))\n        }\n    }\n}\n\n// INKVERSE pacote 229 (Etapa 5): selo do tipo do\n// conteudo no catalogo e na ficha do Play. O tipo vem\n// do contrato declarado pela fonte (pacote 226); a\n// extensao de anime atual declara LEGACY_ANIME, entao\n// o selo diz Anime, sem presumir filme, serie ou\n// dorama. Fonte com mais de um tipo nao ganha selo\n// unico: quem chama mostra os tipos declarados.\n@Composable\ninternal fun SeloTipoPlay(\n    capacidades: PlaySourceCapabilities =\n        PlaySourceCapabilities.LEGACY_ANIME,\n    modifier: Modifier = Modifier,\n) {\n    val tipo = capacidades.contentTypes.singleOrNull()\n        ?: return\n    Box(modifier = modifier) {\n        SeloPlay(rotuloTipoPlay(tipo))\n    }\n}\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt': [('                    if (fonteRotulo.isNotBlank()) {\n                        Text(\n                            text = " \\u2022 ",\n                            style = MaterialTheme.typography.bodyMedium,\n                        )\n                        Text(\n                            text = fonteRotulo,\n                            style = MaterialTheme.typography.bodyMedium,\n                            maxLines = 1,\n                            overflow = TextOverflow.Ellipsis,\n                        )\n                    }\n                }\n            }\n', '                    if (fonteRotulo.isNotBlank()) {\n                        Text(\n                            text = " \\u2022 ",\n                            style = MaterialTheme.typography.bodyMedium,\n                        )\n                        Text(\n                            text = fonteRotulo,\n                            style = MaterialTheme.typography.bodyMedium,\n                            maxLines = 1,\n                            overflow = TextOverflow.Ellipsis,\n                        )\n                    }\n                }\n                // INKVERSE pacote 229 (Etapa 5): a ficha\n                // mostra o tipo do Play declarado pela\n                // fonte; biblioteca, historico, downloads\n                // e player sao os do anime, reusados.\n                Spacer(Modifier.height(4.dp))\n                SeloTipoPlay()\n            }\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt': [('        if (selecionado) {\n            Icon(\n                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,\n                contentDescription = stringResource(MR.strings.ink_selecionado),\n                tint = MaterialTheme.colorScheme.primary,\n                modifier = Modifier\n                    .align(Alignment.TopEnd)\n                    .padding(6.dp)\n                    .size(24.dp)\n                    .background(Color.White, RoundedCornerShape(50)),\n            )\n        }\n', '        // INKVERSE pacote 229 (Etapa 5): tipo do Play\n        // no cartao do catalogo; some na selecao, onde\n        // o canto e do marcador de selecionado.\n        if (!selecionado) {\n            SeloTipoPlay(\n                modifier = Modifier\n                    .align(Alignment.TopEnd)\n                    .padding(6.dp),\n            )\n        }\n        if (selecionado) {\n            Icon(\n                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,\n                contentDescription = stringResource(MR.strings.ink_selecionado),\n                tint = MaterialTheme.colorScheme.primary,\n                modifier = Modifier\n                    .align(Alignment.TopEnd)\n                    .padding(6.dp)\n                    .size(24.dp)\n                    .background(Color.White, RoundedCornerShape(50)),\n            )\n        }\n'), ('            Text(\n                text = TraducaoAutomatica.textoTraduzido(anime.title),\n                style = MaterialTheme.typography.bodyLarge,\n                fontWeight = FontWeight.SemiBold,\n                maxLines = 3,\n                overflow = TextOverflow.Ellipsis,\n                modifier = Modifier.weight(1f),\n            )\n', '            Column(modifier = Modifier.weight(1f)) {\n                Text(\n                    text = TraducaoAutomatica\n                        .textoTraduzido(anime.title),\n                    style = MaterialTheme.typography.bodyLarge,\n                    fontWeight = FontWeight.SemiBold,\n                    maxLines = 3,\n                    overflow = TextOverflow.Ellipsis,\n                )\n                Spacer(Modifier.height(4.dp))\n                SeloTipoPlay()\n            }\n')]}

NOVIDADE_PT = (
    "- O catálogo e a ficha do conteúdo agora mostram "
    "o tipo do Play (filme, série, anime ou dorama) "
    "declarado pela fonte.\n"
)
NOVIDADE_EN = (
    "- The catalog and the title page now show the "
    "Play type (movie, series, anime or drama) "
    "declared by the source.\n"
)

SECAO_CHANGELOG = """
## INKVERSE pacote 229 — Etapa 5 catálogo/detalhes Play por tipo

Quarta fatia da Etapa 5 (fila do pacote 228): o
catálogo da fonte e a ficha do conteúdo mostram o
tipo do Play pelo contrato declarado pela fonte
(pacote 226), reusando os selos do pacote 227.
Biblioteca, histórico, downloads e player são os do
anime, reusados sem duplicar. A extensão de anime
atual declara `LEGACY_ANIME`, então o selo diz Anime,
sem presumir filme, série ou dorama. Nenhuma extensão
existente substituída, nenhuma fonte embutida, nenhum
scraping, nenhuma tela falsa, nenhum dado tocado.
Conta/sincronização segue por último (decisão do
Jefferson em 2026-12-31). Sem migração; NOVIDADES
anotado pt+en.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "catálogo e a ficha do conteúdo" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 229 -->",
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
    if "## INKVERSE pacote 228" not in texto_changelog:
        print(
            "Pacote 229 aguardando: o pacote 228 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 228."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 229 abortado: arquivo novo ja "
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
                    "Pacote 229 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    arquivos["NOVIDADES.md"] = novidades(ler("NOVIDADES.md"))

    if "## INKVERSE pacote 229" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 229 aplicado: catalogo/detalhes Play por tipo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
