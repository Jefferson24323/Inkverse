#!/usr/bin/env python3
"""INKVERSE pacote 209 - fatias da arquitetura.

Sincronizar capitulos da descoberta e abertura direta
do capitulo, fechando o limite da etapa 39: Abrir num
capitulo da ficha da descoberta persiste a obra
(marcando favorito), sincroniza com a fonte pelo
UpdateMangaFromRemote (que usa o
SyncChaptersWithSource, preservando lido, progresso e
historico) quando o capitulo ainda nao existe no
banco, acha o capitulo local pelo endereco igual ao
deeplink e abre aquele capitulo direto no leitor.
Capitulo ja sincronizado abre sem buscar de novo;
falha mostra o motivo e nao abre obra errada. Sem
migracao, sem apagar dado, biblioteca, historico ou
progresso. Nunca toca .github/workflows/. Exige o
pacote 208 ja aplicado (secao dele no CHANGELOG);
antes dele, aborta sem escrever nada. Idempotente e
convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [('app/src/main/java/mihon/app/di/AppGraph.kt', 'import mihon.domain.extension.repository.ExtensionStoreRepository\n', 'import mihon.domain.extension.repository.ExtensionStoreRepository\nimport mihon.domain.source.interactor.UpdateMangaFromRemote\n'), ('app/src/main/java/mihon/app/di/AppGraph.kt', 'import tachiyomi.domain.category.interactor.ResetCategoryFlags\n', 'import tachiyomi.domain.category.interactor.ResetCategoryFlags\nimport tachiyomi.domain.chapter.interactor.GetChapterByUrlAndMangaId\n'), ('app/src/main/java/mihon/app/di/AppGraph.kt', '    val networkToLocalManga: NetworkToLocalManga\n    val updateManga: UpdateManga\n', '    val networkToLocalManga: NetworkToLocalManga\n    val updateManga: UpdateManga\n    // INKVERSE pacote 209: descoberta sincroniza os\n    // capitulos e abre o capitulo direto no leitor,\n    // pelo mesmo caminho do deeplink.\n    val updateMangaFromRemote: UpdateMangaFromRemote\n    val getChapterByUrlAndMangaId: GetChapterByUrlAndMangaId\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', 'import eu.kanade.tachiyomi.source.online.HttpSource\n', 'import eu.kanade.tachiyomi.source.online.HttpSource\nimport eu.kanade.tachiyomi.ui.reader.ReaderActivity\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '    val saved: Boolean = false,\n    val localMangaId: Long? = null,\n', '    val saved: Boolean = false,\n    val localMangaId: Long? = null,\n    val openingChapterUrl: String? = null,\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '    }\n\n    LaunchedEffect(sourceId, mangaUrl) {\n', '    }\n\n    // INKVERSE pacote 209: Abrir no capitulo sincroniza\n    // os capitulos da descoberta e abre aquele capitulo\n    // direto no leitor, igual ao fluxo normal (mesmo\n    // caminho do deeplink): persiste a obra marcando o\n    // favorito, se o capitulo ainda nao existe no banco\n    // sincroniza com a fonte pelo UpdateMangaFromRemote\n    // (que usa o SyncChaptersWithSource, preservando\n    // lido/progresso/historico), acha o capitulo local\n    // pelo endereco e abre o ReaderActivity. Capitulo\n    // ja sincronizado abre sem buscar de novo. Falha\n    // mostra o motivo e nao abre obra errada.\n    val openChapter: (SChapter) -> Unit = { chapter ->\n        val loadedManga = state.manga\n        if (loadedManga != null && !state.saving) {\n            state = state.copy(\n                saving = true,\n                openingChapterUrl = chapter.url,\n                error = null,\n            )\n            scope.launch {\n                try {\n                    val ids = withContext(Dispatchers.IO) {\n                        val persisted = context.appGraph.networkToLocalManga(\n                            loadedManga.toDomainManga(sourceId),\n                        )\n                        if (!persisted.favorite) {\n                            context.appGraph.updateManga\n                                .awaitUpdateFavorite(persisted.id, true)\n                        }\n                        var localChapter = context.appGraph\n                            .getChapterByUrlAndMangaId\n                            .await(chapter.url, persisted.id)\n                        if (localChapter == null) {\n                            context.appGraph.updateMangaFromRemote(\n                                persisted,\n                                updateDetails = true,\n                                updateChapters = true,\n                                manualFetch = true,\n                            ).getOrElse { throw it }\n                            localChapter = context.appGraph\n                                .getChapterByUrlAndMangaId\n                                .await(chapter.url, persisted.id)\n                        }\n                        val chapterId = localChapter?.id\n                            ?: error(\n                                "Este capítulo não foi encontrado " +\n                                    "na fonte. Tente de novo.",\n                            )\n                        persisted.id to chapterId\n                    }\n                    state = state.copy(\n                        saving = false,\n                        saved = true,\n                        localMangaId = ids.first,\n                        openingChapterUrl = null,\n                    )\n                    context.startActivity(\n                        ReaderActivity.newIntent(\n                            context,\n                            ids.first,\n                            ids.second,\n                        ),\n                    )\n                } catch (error: CancellationException) {\n                    throw error\n                } catch (error: Exception) {\n                    state = state.copy(\n                        saving = false,\n                        openingChapterUrl = null,\n                        error = error.message\n                            ?: "Não foi possível abrir o capítulo.",\n                    )\n                }\n            }\n        }\n    }\n\n    LaunchedEffect(sourceId, mangaUrl) {\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '                    Button(enabled = !state.saving, onClick = saveAndOpenManga) {\n                        Text("Abrir")\n                    }\n', '                    Button(\n                        enabled = !state.saving,\n                        onClick = { openChapter(chapter) },\n                    ) {\n                        Text(\n                            if (state.openingChapterUrl == chapter.url) {\n                                "Abrindo..."\n                            } else {\n                                "Abrir"\n                            },\n                        )\n                    }\n')]

NOVOS = {'docs/architecture/DISCOVERY-CHAPTER-SYNC-209.md': '# INKVERSE pacote 209 — capítulos da descoberta sincronizados e abertura direta\n\n## Objetivo\nFechar o limite explícito da etapa 39: a ação **Abrir** de cada capítulo da\ndescoberta encaminhava pra ficha padrão, sem sincronizar a lista remota nem\nabrir aquele capítulo.\n\n## Implementação\n- Tocar em **Abrir** num capítulo persiste a obra pelo `NetworkToLocalManga`\n  existente, marcando o favorito (sem isso ela não entra na biblioteca).\n- Se o capítulo ainda não existe no banco local, sincroniza com a fonte pelo\n  `UpdateMangaFromRemote` (detalhes + capítulos, busca manual), que usa o\n  `SyncChaptersWithSource` — lido, progresso, marcadores e histórico são\n  preservados pela sincronização normal, sem função duplicada.\n- O capítulo local é achado pelo endereço (`GetChapterByUrlAndMangaId`, o\n  mesmo caminho do deeplink) e aberto direto no leitor\n  (`ReaderActivity.newIntent`), igual ao toque num capítulo da ficha padrão.\n- Capítulo já sincronizado abre sem buscar de novo. Falha de rede/fonte\n  mostra o motivo na tela e não abre obra nem capítulo errado; cancelar a\n  tela cancela o trabalho (CancellationException relançada).\n- O botão principal continua abrindo a ficha padrão; os outros layouts e o\n  lado anime não mudam. Nenhum dado, biblioteca, histórico ou progresso é\n  apagado; sem migração.\n\n## Fatias da arquitetura restantes (fila, uma de cada vez)\n1. Esconder o marcador de formato das anotações e/ou menu individual por capa.\n2. Consulta do último capítulo + retomada na biblioteca com timestamp real.\n3. Adaptador MPV ↔ WatchRepository fora da thread principal.\n4. Inventário das entradas de anime antes da aba WATCH dedicada.\n5. Adaptadores em `app` traduzindo destinos pras rotas atuais, uma seção de cada vez.\n6. Adaptadores concretos de anime pro catálogo unificado.\n7. UI consumindo `HomePresentation`.\n'}

SECAO_CHANGELOG = '\n## INKVERSE pacote 209 — descoberta: sincronizar capítulos e abrir direto\n\nFecha o limite da etapa 39: **Abrir** num capítulo da\ndescoberta agora sincroniza os capítulos com a fonte\npelo `UpdateMangaFromRemote` (que usa o\n`SyncChaptersWithSource`, preservando lido, progresso\ne histórico) quando o capítulo ainda não existe no\nbanco, acha o capítulo local pelo endereço igual ao\ndeeplink e abre aquele capítulo direto no leitor,\nigual ao fluxo normal. Capítulo já sincronizado abre\nsem buscar de novo; falha mostra o motivo e não abre\nobra errada. Botão principal segue abrindo a ficha\npadrão. Sem migração, sem apagar dado, biblioteca,\nhistórico ou progresso. Doc em\n`docs/architecture/DISCOVERY-CHAPTER-SYNC-209.md`,\ncom a fila das fatias restantes da arquitetura.\nNOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- Na descoberta do Início, tocar em Abrir num capítulo agora abre aquele capítulo direto no leitor, igual ao resto do app: a obra entra na biblioteca, os capítulos são sincronizados com a fonte e a leitura começa no capítulo que você tocou, mantendo seu progresso e histórico.\n'

NOVIDADE_EN = '- In Home discovery, tapping Open on a chapter now opens that chapter straight in the reader, just like the rest of the app: the work joins your library, chapters sync with the source and reading starts at the chapter you tapped, keeping your progress and history.\n'


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 208" not in texto_changelog:
        print(
            "Pacote 209 aguardando: o pacote 208 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 208."
        )
        return 1

    arquivos = {}
    for caminho, antigo, novo in EDICOES:
        texto = arquivos.get(caminho)
        if texto is None:
            texto = ler(caminho)
        if novo in texto:
            arquivos[caminho] = texto
            continue
        if texto.count(antigo) != 1:
            print(
                "Pacote 209 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1
        arquivos[caminho] = texto.replace(antigo, novo, 1)

    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 209 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    if "## INKVERSE pacote 209" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 209 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 209 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 209 aplicado: capitulo da descoberta "
        "sincroniza com a fonte e abre direto no leitor, "
        "igual ao fluxo normal."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
