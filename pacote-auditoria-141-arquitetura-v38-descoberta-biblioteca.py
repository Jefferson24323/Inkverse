#!/usr/bin/env python3
# INKVERSE pacote 141 - arquitetura v38: integracao da
# descoberta com a biblioteca (botao Adicionar a
# biblioteca na tela de detalhes). Construido sobre o
# main com pacotes 11-140; nao desfaz nada. MUDA A TELA.
# Conferido no main (0ef65a1, 139 na raiz aplicando,
# 140 pronto; ancoras pos-140 da tela de detalhes):
# NetworkToLocalManga invocavel devolvendo Manga com id
# (domain, @Inject); SManga.toDomainManga(sourceId) em
# mihon.domain.manga.model; MangaRoute(mangaId,
# fromSource) em core/navigation; AppGraph Metro
# (interface, vals expostas como sourceManager).
# AJUSTE IMPORTANTE vs zip: insertNetworkManga NAO marca
# favorito (favoriteAt fica null e o ON CONFLICT nao mexe
# em user_favorite_at) - do jeito do zip o botao nao
# colocava a obra na biblioteca. Depois de persistir, se
# nao for favorito, updateManga.awaitUpdateFavorite(id,
# true) marca, como o BrowseSourceViewModel faz; AppGraph
# expoe tambem updateManga. Outros ajustes: runCatching
# do zip engolia CancellationException - virou try/catch
# relancando o cancelamento; linhas longas do zip
# quebradas (<=120, licao do 113); imports spotless.
# Limites: duplicata segue insertNetworkManga (obra ja na
# biblioteca mantem os dados do usuario); capitulos da
# descoberta nao abrem direto, leitura pela ficha padrao.
# Doc verbatim do zip. Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 37 aplicada antes. Rodar de
# novo nao duplica; arquivo diferente ou ancora nao unica
# aborta sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/DISCOVERY-LIBRARY-INTEGRATION-STEP-38.md': '# INKVERSE v38 — Integração da descoberta com a biblioteca\n\n## Objetivo\nConectar a tela de detalhes de uma obra encontrada em uma fonte online ao armazenamento e à ficha padrão de mangá do INKVERSE.\n\n## Fluxo implementado\n1. A tela consulta `HttpSource.fetchMangaDetails` e recebe um `SManga`.\n2. Ao solicitar a inclusão, converte o modelo com `SManga.toDomainManga(sourceId)`.\n3. Persiste pelo interactor `NetworkToLocalManga`, que delega a inserção ao `MangaRepository`.\n4. Com a obra persistida, navega para `MangaRoute(localManga.id, true)`, reutilizando a tela padrão.\n5. Durante a operação, a ação fica desabilitada e apresenta estado de carregamento; falhas são exibidas na tela.\n\n## Limites\n- O comportamento de duplicatas depende da implementação já existente de `MangaRepository.insertNetworkManga`.\n- A lista de capítulos exibida na tela de descoberta ainda não abre um capítulo individual diretamente. A leitura deve ser iniciada pelo fluxo padrão da ficha da obra.\n- A compilação precisa ser confirmada em ambiente com a distribuição Gradle 9.9.4 disponível.\n'}
EDITS = [('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', 'import androidx.compose.runtime.remember\n', 'import androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', 'import kotlinx.coroutines.Dispatchers\n', 'import kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.launch\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', 'import mihon.core.navigation.LocalNavigator\n', 'import mihon.core.navigation.LocalNavigator\nimport mihon.core.navigation.MangaRoute\nimport mihon.domain.manga.model.toDomainManga\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '    val error: String? = null,\n)\n', '    val error: String? = null,\n    val saving: Boolean = false,\n    val saved: Boolean = false,\n)\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '    val navigator = LocalNavigator.current\n', '    val navigator = LocalNavigator.current\n    val scope = rememberCoroutineScope()\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryMangaDetailsScreen.kt', '            item {\n                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {\n', '            item {\n                Button(\n                    enabled = !state.saving && !state.saved,\n                    onClick = {\n                        state = state.copy(saving = true, error = null)\n                        scope.launch {\n                            try {\n                                val localManga = withContext(Dispatchers.IO) {\n                                    val persisted = context.appGraph.networkToLocalManga(\n                                        manga.toDomainManga(sourceId),\n                                    )\n                                    // insertNetworkManga nao marca favorito: sem\n                                    // favoriteAt a obra nao entra na biblioteca.\n                                    if (!persisted.favorite) {\n                                        context.appGraph.updateManga\n                                            .awaitUpdateFavorite(persisted.id, true)\n                                    }\n                                    persisted\n                                }\n                                state = state.copy(saving = false, saved = true)\n                                navigator.push(MangaRoute(localManga.id, true))\n                            } catch (error: CancellationException) {\n                                throw error\n                            } catch (error: Exception) {\n                                state = state.copy(\n                                    saving = false,\n                                    error = error.message\n                                        ?: "Não foi possível adicionar à biblioteca.",\n                                )\n                            }\n                        }\n                    },\n                ) {\n                    Text(\n                        when {\n                            state.saving -> "Adicionando..."\n                            state.saved -> "Adicionado à biblioteca"\n                            else -> "Adicionar à biblioteca"\n                        },\n                    )\n                }\n            }\n            item {\n                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {\n'), ('app/src/main/java/mihon/app/di/AppGraph.kt', 'import eu.kanade.domain.extension.interactor.TrustExtension\n', 'import eu.kanade.domain.extension.interactor.TrustExtension\nimport eu.kanade.domain.manga.interactor.UpdateManga\n'), ('app/src/main/java/mihon/app/di/AppGraph.kt', 'import tachiyomi.domain.manga.interactor.GetFavorites\n', 'import tachiyomi.domain.manga.interactor.GetFavorites\nimport tachiyomi.domain.manga.interactor.NetworkToLocalManga\n'), ('app/src/main/java/mihon/app/di/AppGraph.kt', '    val getFavorites: GetFavorites\n', '    val getFavorites: GetFavorites\n    val networkToLocalManga: NetworkToLocalManga\n    val updateManga: UpdateManga\n')]
CHANGELOG = '\n## INKVERSE etapa 38 — integração da descoberta com a biblioteca\n\n- A tela de detalhes da descoberta ganhou o botão **Adicionar à biblioteca**: converte a obra com `SManga.toDomainManga(sourceId)`, persiste pelo `NetworkToLocalManga`, marca o favorito e navega pra ficha padrão (`MangaRoute`), com estado de carregamento e erro na tela. `AppGraph` expõe `networkToLocalManga` e `updateManga`.\n- Limites: duplicata segue o comportamento existente de `insertNetworkManga` (obra já na biblioteca mantém os dados do usuário); a lista de capítulos da descoberta ainda não abre capítulo direto — a leitura começa pela ficha padrão.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 37" not in changelog:
        print("ABORTA: etapa 37 nao aplicada (pacote 140); nada foi escrito.")
        return 1
    if ler("docs/architecture/DISCOVERY-DETAILS-STEP-37.md") is None:
        print("ABORTA: doc da etapa 37 nao existe (pacote 140); nada foi escrito.")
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
    if "etapa 38" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 141")
    return 0


if __name__ == "__main__":
    sys.exit(main())
