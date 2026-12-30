#!/usr/bin/env python3
# INKVERSE pacote 142 - arquitetura v39: encaminhamento
# da descoberta para o fluxo de leitura (acao Abrir em
# cada capitulo). Construido sobre o main com pacotes
# 11-141; nao desfaz nada. MUDA A TELA.
# Conferido no main (141 aplicado, commit Aplicar
# pacote apos o upload a0ccb68; tela de detalhes ja com
# o ajuste do favorito do 141 e CHANGELOG na etapa 38):
# ancoras pos-141 unicas na tela; weight e membro do
# RowScope (sem import, dentro do Row); Arrangement ja
# importado; MangaRoute/networkToLocalManga/updateManga
# ja ligados no 141.
# AJUSTES vs zip: (1) a v39 do zip NAO tinha o ajuste
# do favorito do 141 - preservado: ao persistir, se nao
# for favorito, updateManga.awaitUpdateFavorite(id,
# true) marca, senao a obra nao entra na biblioteca;
# (2) date_upload e epoch - o zip exibia o numero cru
# ("Publicado: 1735..."), aqui formata dd/MM/yyyy;
# (3) runCatching do zip engolia CancellationException
# - try/catch relancando, como no 141; linhas <=120;
# imports java.time em ordem spotless.
# Limite explicito: Abrir no capitulo encaminha pra
# ficha padrao, nao abre aquele capitulo direto nem
# sincroniza a lista remota; proximo passo integra
# UpdateMangaFromRemote/SyncChaptersWithSource.
# Doc verbatim do zip. Secao do CHANGELOG no fim,
# padrao das etapas. Exige etapa 38 aplicada antes.
# Rodar de novo nao duplica; arquivo diferente ou
# ancora nao unica aborta sem escrever (confere tudo
# antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/DISCOVERY-READER-HANDOFF-STEP-39.md': '# INKVERSE v39 — Encaminhamento da descoberta para o fluxo de leitura\n\n## Objetivo\nConectar as ações da lista de capítulos da descoberta ao fluxo de leitura já existente, sem criar um segundo leitor.\n\n## Implementação\n- A ação de cada capítulo prepara/adiciona a obra pelo `NetworkToLocalManga` existente.\n- Após obter o ID local, abre `MangaRoute(localMangaId, true)`, reutilizando a ficha padrão e o leitor já integrado ao app.\n- O ID local fica no estado da tela para que ações seguintes não repitam a inclusão enquanto a tela estiver aberta.\n- A ação principal também muda para “Abrir obra na biblioteca” após a primeira inclusão.\n\n## Limite explícito\nA ação do capítulo ainda encaminha para a ficha padrão da obra; ela não seleciona nem abre aquele capítulo diretamente. A lista remota ainda não é sincronizada aqui. O próximo passo deve integrar `UpdateMangaFromRemote`/`SyncChaptersWithSource` antes de implementar abertura direta, para garantir IDs locais e progresso consistentes.\n'}
EDITS = [('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', 'import eu.kanade.tachiyomi.source.online.HttpSource\n', 'import eu.kanade.tachiyomi.source.online.HttpSource\nimport java.time.Instant\nimport java.time.ZoneId\nimport java.time.format.DateTimeFormatter\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '    val saved: Boolean = false,\n)\n', '    val saved: Boolean = false,\n    val localMangaId: Long? = null,\n)\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '    var state by remember(sourceId, mangaUrl) { mutableStateOf(DiscoveryMangaDetailsState()) }\n', '    var state by remember(sourceId, mangaUrl) { mutableStateOf(DiscoveryMangaDetailsState()) }\n\n    val saveAndOpenManga: () -> Unit = {\n        val loadedManga = state.manga\n        if (loadedManga != null && !state.saving) {\n            val existingId = state.localMangaId\n            if (existingId != null) {\n                navigator.push(MangaRoute(existingId, true))\n            } else {\n                state = state.copy(saving = true, error = null)\n                scope.launch {\n                    try {\n                        val localManga = withContext(Dispatchers.IO) {\n                            val persisted = context.appGraph.networkToLocalManga(\n                                loadedManga.toDomainManga(sourceId),\n                            )\n                            // insertNetworkManga nao marca favorito: sem\n                            // favoriteAt a obra nao entra na biblioteca.\n                            if (!persisted.favorite) {\n                                context.appGraph.updateManga\n                                    .awaitUpdateFavorite(persisted.id, true)\n                            }\n                            persisted\n                        }\n                        state = state.copy(\n                            saving = false,\n                            saved = true,\n                            localMangaId = localManga.id,\n                        )\n                        navigator.push(MangaRoute(localManga.id, true))\n                    } catch (error: CancellationException) {\n                        throw error\n                    } catch (error: Exception) {\n                        state = state.copy(\n                            saving = false,\n                            error = error.message\n                                ?: "Não foi possível preparar a leitura.",\n                        )\n                    }\n                }\n            }\n        }\n    }\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '            item {\n                Button(\n                    enabled = !state.saving && !state.saved,\n                    onClick = {\n                        state = state.copy(saving = true, error = null)\n                        scope.launch {\n                            try {\n                                val localManga = withContext(Dispatchers.IO) {\n                                    val persisted = context.appGraph.networkToLocalManga(\n                                        manga.toDomainManga(sourceId),\n                                    )\n                                    // insertNetworkManga nao marca favorito: sem\n                                    // favoriteAt a obra nao entra na biblioteca.\n                                    if (!persisted.favorite) {\n                                        context.appGraph.updateManga\n                                            .awaitUpdateFavorite(persisted.id, true)\n                                    }\n                                    persisted\n                                }\n                                state = state.copy(saving = false, saved = true)\n                                navigator.push(MangaRoute(localManga.id, true))\n                            } catch (error: CancellationException) {\n                                throw error\n                            } catch (error: Exception) {\n                                state = state.copy(\n                                    saving = false,\n                                    error = error.message\n                                        ?: "Não foi possível adicionar à biblioteca.",\n                                )\n                            }\n                        }\n                    },\n                ) {\n                    Text(\n                        when {\n                            state.saving -> "Adicionando..."\n                            state.saved -> "Adicionado à biblioteca"\n                            else -> "Adicionar à biblioteca"\n                        },\n                    )\n                }\n            }\n', '            item {\n                Button(\n                    enabled = !state.saving,\n                    onClick = saveAndOpenManga,\n                ) {\n                    Text(\n                        when {\n                            state.saving -> "Preparando..."\n                            state.localMangaId != null -> "Abrir obra na biblioteca"\n                            else -> "Adicionar à biblioteca e abrir"\n                        },\n                    )\n                }\n            }\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '            items(state.chapters) { chapter ->\n                Row(modifier = Modifier.fillMaxWidth().padding(vertical = 6.dp)) {\n                    Text(chapter.name, style = MaterialTheme.typography.bodyMedium)\n                }\n            }\n', '            items(state.chapters) { chapter ->\n                Row(\n                    modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp),\n                    horizontalArrangement = Arrangement.SpaceBetween,\n                ) {\n                    Column(modifier = Modifier.weight(1f).padding(end = 8.dp)) {\n                        Text(chapter.name, style = MaterialTheme.typography.bodyMedium)\n                        chapter.date_upload.takeIf { it > 0L }?.let { uploadedAt ->\n                            Text(\n                                "Publicado em ${formatUploadDate(uploadedAt)}",\n                                style = MaterialTheme.typography.labelSmall,\n                                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                            )\n                        }\n                    }\n                    Button(enabled = !state.saving, onClick = saveAndOpenManga) {\n                        Text("Abrir")\n                    }\n                }\n            }\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', 'private fun statusLabel(status: Int): String = when (status) {\n', 'private val uploadDateFormatter: DateTimeFormatter =\n    DateTimeFormatter.ofPattern("dd/MM/yyyy").withZone(ZoneId.systemDefault())\n\n// date_upload e epoch em milissegundos: formata em vez de exibir o numero cru.\nprivate fun formatUploadDate(epochMillis: Long): String =\n    uploadDateFormatter.format(Instant.ofEpochMilli(epochMillis))\n\nprivate fun statusLabel(status: Int): String = when (status) {\n')]
CHANGELOG = '\n## INKVERSE etapa 39 — encaminhamento da descoberta para o fluxo de leitura\n\n- Cada capítulo da lista de descoberta ganhou a ação **Abrir**: prepara/adiciona a obra pelo `NetworkToLocalManga` (marcando o favorito), guarda o ID local no estado da tela e abre a ficha padrão (`MangaRoute`), reutilizando o leitor existente sem criar um segundo. Ações seguintes reutilizam o ID sem repetir a inclusão, e o botão principal vira **Abrir obra na biblioteca** depois da primeira inclusão. A data de publicação do capítulo é exibida formatada.\n- Limite explícito: a ação do capítulo ainda encaminha para a ficha padrão, sem selecionar nem abrir aquele capítulo diretamente, e a lista remota ainda não é sincronizada aqui; o próximo passo integra `UpdateMangaFromRemote`/`SyncChaptersWithSource` antes da abertura direta.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 38" not in changelog:
        print("ABORTA: etapa 38 nao aplicada (pacote 141); nada foi escrito.")
        return 1
    if ler("docs/architecture/DISCOVERY-LIBRARY-INTEGRATION-STEP-38.md") is None:
        print("ABORTA: doc da etapa 38 nao existe (pacote 141); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    novos = {}
    for rel, antigo, novo in EDITS:
        atual = novos.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            novos[rel] = atual
            continue
        if atual.count(antigo) != 1:
            print(f"ABORTA: ancora nao unica em {rel}: {antigo[:60]!r}; nada foi escrito.")
            return 1
        novos[rel] = atual.replace(antigo, novo)
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in novos.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 39" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 142")
    return 0


if __name__ == "__main__":
    sys.exit(main())
