#!/usr/bin/env python3
"""INKVERSE pacote 216 - adaptadores de anime do catalogo unificado.

Fatia da arquitetura: a descoberta do Inicio passa a
buscar tambem nas fontes de anime instaladas, no mesmo
catalogo dos mangas, com selo Anime e toque abrindo a
ficha certa. Valem as regras da busca global de anime:
fonte desativada fora, 18+ so com o interruptor ligado,
ocultar ja-na-biblioteca escondendo o salvo; busca sem
gravar historico (anonimo sem o que pausar). Sem
migracao, sem apagar dado. Nunca toca
.github/workflows/. Exige o pacote 215 aplicado; antes
dele, aborta sem escrever. Idempotente e convergente.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent
NUMERO = 216
GATE = '## INKVERSE pacote 215'
SECAO_MARCA = '## INKVERSE pacote 216'
NOVOS = {'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/InstalledAnimeSourceHomeSearchProvider.kt': 'package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport android.content.Context\nimport app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchProvider\nimport app.inkverse.feature.home.discovery.HomeCatalogSourceEntry\nimport eu.kanade.tachiyomi.animesource.model.AnimeFilter\nimport eu.kanade.tachiyomi.animesource.model.AnimeFilterList\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\nimport eu.kanade.tachiyomi.ui.browse.anime.FonteAnimeCarregada\nimport eu.kanade.tachiyomi.ui.browse.anime.chamarFonte\nimport eu.kanade.tachiyomi.ui.browse.anime.sanitizarAnimes\nimport eu.kanade.tachiyomi.util.BuscaAnimePreferencias\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.sync.Semaphore\nimport kotlinx.coroutines.sync.withPermit\nimport kotlinx.coroutines.withContext\nimport mihon.app.di.appGraph\n\n// INKVERSE pacote 216: adaptadores de anime pro catalogo\n// unificado da descoberta. As fontes de anime instaladas\n// entram no mesmo catalogo das de manga, com selo Anime e\n// toque abrindo a ficha certa (AnimeDetailsRoute). Valem\n// as mesmas regras da busca global de anime: fonte\n// desativada nao entra, fonte 18+ so com "Incluir fontes\n// 18+" ligado, e "Ocultar titulos que ja estao na\n// biblioteca" esconde o ja salvo. A busca nao grava\n// historico nem ultima fonte, entao o modo anonimo nao\n// tem o que pausar aqui; lembrarAnime e so cache em\n// memoria pra ficha abrir, igual a busca global.\n// No maximo 4 fontes de anime ao mesmo tempo, igual a\n// busca global, pra nao travar rede nem as fontes.\n\nprivate const val RESULTADOS_POR_FONTE_ANIME = 30\n\nclass InstalledAnimeSourceHomeSearchProvider(\n    private val context: Context,\n    private val carregada: FonteAnimeCarregada,\n    private val permissoes: Semaphore,\n) : HomeCatalogSearchProvider {\n\n    // Prefixo anime: nao colide com o id numerico da\n    // fonte de manga no catalogo unificado.\n    override val sourceKey: String = "anime:" + carregada.id\n\n    override suspend fun search(\n        query: String,\n    ): List<HomeCatalogSourceEntry> = permissoes.withPermit {\n        if (query.isBlank()) return@withPermit emptyList()\n        val pagina = chamarFonte {\n            withContext(Dispatchers.IO) {\n                val fonte = carregada.fonte\n                val filtros = try {\n                    fonte.getFilterList()\n                } catch (e: Throwable) {\n                    AnimeFilterList()\n                }\n                val uteis = AnimeFilterList(\n                    filtros.filter {\n                        it !is AnimeFilter.Header &&\n                            it !is AnimeFilter.Separator\n                    },\n                )\n                fonte.getSearchAnime(1, query, uteis)\n            }\n        }\n        var animes = sanitizarAnimes(pagina.animes)\n            .take(RESULTADOS_POR_FONTE_ANIME)\n        val ocultar = runCatching {\n            context.applicationContext.appGraph\n                .sourcePreferences.hideInLibraryItems.get()\n        }.getOrDefault(false)\n        if (ocultar && animes.isNotEmpty()) {\n            val salvas = runCatching {\n                AnimeBanco.urlsNaBiblioteca(\n                    context,\n                    carregada.id,\n                    animes.map { it.url },\n                )\n            }.getOrDefault(emptySet())\n            animes = animes.filter { it.url !in salvas }\n        }\n        animes.mapNotNull { anime ->\n            val title = anime.title.trim()\n            val contentId = anime.url.trim()\n            if (title.isEmpty() || contentId.isEmpty()) {\n                return@mapNotNull null\n            }\n            AnimeFontes.lembrarAnime(carregada.id, anime)\n            HomeCatalogSourceEntry(\n                sourceKey = sourceKey,\n                contentId = contentId,\n                title = title,\n                subtitle = carregada.nome +\n                    if (carregada.adulta) " \\u2022 18+" else "",\n                format = HomeCatalogFormat.ANIME,\n                genreIds = anime.genre\n                    ?.split(\',\')\n                    ?.map { it.trim() }\n                    ?.filter { it.isNotEmpty() }\n                    ?.toSet()\n                    .orEmpty(),\n                coverUrl = anime.thumbnail_url,\n            )\n        }\n    }\n}\n\n/** Fontes de anime instaladas, nas regras da busca global. */\nclass InstalledAnimeSourceHomeSearchProviderFactory(\n    private val context: Context,\n) {\n    suspend fun create(): List<HomeCatalogSearchProvider> {\n        AnimeFontes.carregar(context)\n        val desativadas = context\n            .getSharedPreferences(\n                AnimeFontes.PREFS_ANIME,\n                Context.MODE_PRIVATE,\n            )\n            .getStringSet("fontes_desativadas", emptySet())\n            .orEmpty()\n        val incluirAdultas =\n            BuscaAnimePreferencias.incluirFontes18(context)\n        val permissoes = Semaphore(4)\n        return AnimeFontes.fontes.filter { carregada ->\n            "fonte:" + carregada.id !in desativadas &&\n                carregada.pacote !in desativadas &&\n                (incluirAdultas || !carregada.adulta)\n        }.sortedBy { it.nome.lowercase() }\n            .map { carregada ->\n                InstalledAnimeSourceHomeSearchProvider(\n                    context = context,\n                    carregada = carregada,\n                    permissoes = permissoes,\n                )\n            }\n    }\n}\n', 'docs/architecture/ANIME-CATALOG-ADAPTERS-216.md': '# Adaptadores de anime do catalogo unificado — pacote 216\n\nFatia da fila da arquitetura: a descoberta unificada do\nInicio (pacotes 129-142) so buscava nas fontes de manga\ninstaladas. O formato ANIME ja existia no catalogo\n(`HomeCatalogFormat.ANIME`, com rotulo na tela), mas sem\nadaptador: nenhum resultado de anime entrava.\n\n## O que o 216 fez\n\n- `InstalledAnimeSourceHomeSearchProvider` (novo, em\n  `ui/inicio/discovery`): uma fonte de anime instalada\n  vira provedora do mesmo catalogo, chave\n  `anime:<id da fonte>` pra nao colidir com o id numerico\n  da fonte de manga, selo Anime, capa, generos e nome da\n  fonte (com 18+ quando adulta) no cartao.\n- `DiscoveryViewModel` passou a consultar mangas e\n  animes na mesma busca; no maximo 4 fontes de anime ao\n  mesmo tempo, igual a busca global de anime.\n- Toque num resultado de anime abre a ficha certa\n  (`AnimeDetailsRoute`); mangas continuam abrindo a\n  ficha da descoberta. Campo de busca virou "Pesquisar\n  mangas e animes".\n\n## Regras reaproveitadas (nada duplicado)\n\n- Fonte desativada nao entra; fonte 18+ so com\n  "Incluir fontes 18+" ligado (mesma preferencia da\n  busca global, pacote 163).\n- "Ocultar titulos que ja estao na biblioteca" (mesma\n  opcao do manga, pacote 192) esconde anime ja salvo.\n- A busca nao grava historico, assistido nem ultima\n  fonte: modo anonimo nao tem o que pausar aqui.\n  `lembrarAnime` e cache em memoria pra ficha abrir,\n  igual a busca global.\n- Filtros uteis da fonte (sem cabecalho/separador),\n  `chamarFonte` com timeout e `sanitizarAnimes`: os\n  mesmos caminhos da busca global.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt': [('import androidx.lifecycle.ViewModel\n', 'import android.content.Context\nimport androidx.lifecycle.ViewModel\n'), ('class DiscoveryViewModel(\n    private val sourceManager: SourceManager,\n) : ViewModel() {', 'class DiscoveryViewModel(\n    private val context: Context,\n    private val sourceManager: SourceManager,\n) : ViewModel() {'), ('                val providers: List<HomeCatalogSearchProvider> =\n                    InstalledSourceHomeSearchProviderFactory(sourceManager).create()', '                // INKVERSE pacote 216: mangas e animes no\n                // mesmo catalogo da descoberta.\n                val providers: List<HomeCatalogSearchProvider> =\n                    InstalledSourceHomeSearchProviderFactory(sourceManager).create() +\n                        InstalledAnimeSourceHomeSearchProviderFactory(context).create()')], 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt': [('import mihon.core.navigation.DiscoveryMangaDetailsRoute\n', 'import mihon.core.navigation.AnimeDetailsRoute\nimport mihon.core.navigation.DiscoveryMangaDetailsRoute\n'), ('"Pesquisar mangás e quadrinhos"', '"Pesquisar mangás e animes"'), ("                visibleItems.forEach { item ->\n                    val sourceId = item.id.substringBefore(':').toLongOrNull()", '                visibleItems.forEach { item ->\n                    // INKVERSE pacote 216: resultado de anime\n                    // tem chave anime:<fonte>:<url> e abre a\n                    // ficha de anime; manga segue como antes.\n                    val ehAnime = item.format == HomeCatalogFormat.ANIME\n                    val restoAnime = item.id.removePrefix("anime:")\n                    val fonteAnimeId = if (ehAnime) {\n                        restoAnime.substringBefore(\':\').toLongOrNull()\n                    } else {\n                        null\n                    }\n                    val sourceId = if (ehAnime) {\n                        fonteAnimeId\n                    } else {\n                        item.id.substringBefore(\':\').toLongOrNull()\n                    }'), ("                                sourceId?.let {\n                                    navigator.push(\n                                        DiscoveryMangaDetailsRoute(\n                                            it,\n                                            item.id.substringAfter(':'),\n                                            item.title,\n                                        ),\n                                    )\n                                }", "                                sourceId?.let {\n                                    if (ehAnime) {\n                                        navigator.push(\n                                            AnimeDetailsRoute(\n                                                it,\n                                                restoAnime.substringAfter(':'),\n                                            ),\n                                        )\n                                    } else {\n                                        navigator.push(\n                                            DiscoveryMangaDetailsRoute(\n                                                it,\n                                                item.id.substringAfter(':'),\n                                                item.title,\n                                            ),\n                                        )\n                                    }\n                                }"), ('                                Text(\n                                    "${item.format.label()} · Fonte ${item.id.substringBefore(\':\')}",\n                                    style = MaterialTheme.typography.bodySmall,\n                                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                                )', '                                Text(\n                                    if (ehAnime) {\n                                        item.format.label()\n                                    } else {\n                                        "${item.format.label()} · Fonte " +\n                                            item.id.substringBefore(\':\')\n                                    },\n                                    style = MaterialTheme.typography.bodySmall,\n                                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                                )')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 216 — adaptadores de anime do catalogo unificado\n\nFatia da arquitetura: a descoberta unificada do Inicio\n(pacotes 129-142) so buscava fontes de manga; o formato\nANIME existia no catalogo sem adaptador. O 216 liga as\nfontes de anime instaladas ao mesmo catalogo\n(`InstalledAnimeSourceHomeSearchProvider`, chave\n`anime:<id>`, selo Anime, capa e generos, no maximo 4\nfontes ao mesmo tempo), com toque abrindo a ficha de\nanime e o campo virando "Pesquisar mangas e animes".\nRegras da busca global reaproveitadas sem duplicar:\nfonte desativada fora, 18+ so com "Incluir fontes 18+"\nligado, ocultar ja-na-biblioteca escondendo o salvo;\nbusca sem gravar historico/ultima fonte (anonimo sem o\nque pausar). Doc em\n`docs/architecture/ANIME-CATALOG-ADAPTERS-216.md`. Sem\nmigracao, sem apagar dado. NOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- A descoberta do Início agora procura mangás e animes juntos: o mesmo campo busca nas fontes de mangá e nas de anime instaladas, o resultado de anime vem com selo Anime, capa e nome da fonte, e tocar abre a ficha do anime. Valem as suas escolhas de sempre: fonte desativada não entra, fonte 18+ só com o interruptor ligado e o que já está na biblioteca continua oculto se você mandou ocultar.\n'

NOVIDADE_EN = '- Home discovery now searches manga and anime together: the same field searches installed manga and anime sources, anime results carry an Anime badge, cover and source name, and tapping opens the anime page. Your existing choices still apply: disabled sources stay out, 18+ sources only with the switch on, and library titles stay hidden if you chose to hide them.\n'

MENSAGEM = 'Pacote 216 aplicado: anime no catalogo unificado da descoberta.'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if GATE not in texto_changelog:
        print("Pacote %d aguardando: o pacote anterior ainda "
              "nao aplicou (secao dele ausente no CHANGELOG). "
              "Nada foi escrito." % NUMERO)
        return 1
    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print("Pacote %d abortado: arquivo novo ja "
                      "existe diferente: %s" % (NUMERO, caminho))
                return 1
            continue
        arquivos[caminho] = conteudo
    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print("Pacote %d abortado: ancora nao unica "
                      "em %s" % (NUMERO, caminho))
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto
    if SECAO_MARCA not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )
    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        ancora = "### O que melhorou\n"
        if novidades.count(ancora) != 1:
            print("Pacote %d abortado: NOVIDADES sem ancora pt." % NUMERO)
            return 1
        novidades = novidades.replace(ancora, ancora + NOVIDADE_PT, 1)
    if NOVIDADE_EN not in novidades:
        ancora_en = "### What improved\n"
        if novidades.count(ancora_en) != 1:
            print("Pacote %d abortado: NOVIDADES sem ancora en." % NUMERO)
            return 1
        novidades = novidades.replace(
            ancora_en, ancora_en + NOVIDADE_EN, 1
        )
    arquivos["NOVIDADES.md"] = novidades
    for caminho, conteudo in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8")
    print(MENSAGEM)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
