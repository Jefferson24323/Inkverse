#!/usr/bin/env python3
# INKVERSE pacote 148 - arquitetura v45, central de
# continuidade na Home (2026-12-30). Construido sobre
# o main com pacotes 11-147; nao desfaz nada.
# MUDA A TELA (Inicio/Home).
# O QUE ENTRA: doc CONTINUE-FEED-V45.md;
# UnifiedProgressViewModel (Metro, padrao do
# DiscoveryViewModel) e SecaoContinuarUnificado em
# ui/inicio/continuefeed: fileira unica "Continuar
# lendo e assistindo" com os cartoes do feed das
# etapas 43-44 (capa ou inicial, selo Manga/Anime,
# capitulo/episodio, barra so com total conhecido),
# atualizando no ON_RESUME. Manga abre o capitulo
# salvo (ReaderActivity.newIntent conferido:
# context, mangaId, chapterId); anime correlaciona
# pelo episodioId com AnimeBanco.continuarAssistindo
# (limite 50L, assinatura conferida) e retoma pelo
# retomarEpisodioSalvo existente (private vira
# internal), com erro em portugues na secao e
# indicador no cartao ativo; modo anonimo esconde
# os animes (modoAnonimoAtivo conferido), como a
# secao antiga. Secao "etapa 45" no fim do
# CHANGELOG. Exige a etapa 44 aplicada antes.
# O QUE SAI DA HOME: a secao antiga "Continuar
# assistindo" (SecaoContinuarAssistindo), o cartao
# destaque "Ultima leitura" e a fileira "Continue
# lendo" - substituidos pela fileira unificada. O
# bloco removido do InicioTab foi conferido contra
# o main pos-147: identico ao snapshot v44, salvo a
# ordem de dois imports que o spotless ja tinha
# arrumado (LocalResultEventBus e TabEvent); nada
# alem do que a v45 remove e apagado, e os imports
# que so o bloco usava saem junto (background,
# PaddingValues, ButtonDefaults, formatChapterNumber,
# SecaoContinuarAssistindo, HistoryWithRelations e o
# lambda continuar).
# AJUSTE vs zip: o estado vazio inicial ("Seu
# proximo universo comeca aqui" + botao "Abrir a
# biblioteca") foi MANTIDO - do jeito do zip ele
# sumia junto com o destaque e uma Home sem
# historico de manga perdia a chamada inicial (a
# secao nova retorna vazia sem erro). Agora ele
# aparece quando o historico carregou e esta vazio,
# mesmo comportamento de antes. Import da secao
# nova em ordem spotless (continuefeed antes de
# discovery; o zip punha depois). Comentario do
# limite de idioma (pacote 75) na secao nova, igual
# a SecaoDescoberta; textos fixos em portugues.
# Doc e ViewModel verbatim; imports dos arquivos
# novos conferidos em ordem, linhas <=120.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente ou ancora nao unica aborta
# sem escrever (confere tudo antes de escrever).
# Nao compilado localmente; Montar e print da Home
# sao a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()
INICIO = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt"
BLOCO_INICIO = "            val destaque = recentes?.firstOrNull()\n"
BLOCO_FIM = (
    "            Row(verticalAlignment = Alignment.CenterVertically) {\n"
    "                Text(\n"
    "                    text = stringResource(MR.strings.ink_novidades_pra_voce),"
)
ESTADO_VAZIO = (
    "            if (recentes != null && recentes.isEmpty()) {\n"
    "                Text(\n"
    "                    stringResource(MR.strings.ink_seu_proximo_universo_comeca_aqui),\n"
    "                    style = MaterialTheme.typography.headlineMedium,\n"
    "                )\n"
    "                Text(stringResource(MR.strings.ink_leia_um_quadrinho_e_ele))\n"
    "                Button(onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) }) {\n"
    "                    Text(stringResource(MR.strings.ink_abrir_a_biblioteca))\n"
    "                }\n"
    "            }\n"
)

NEW_FILES = {'docs/architecture/CONTINUE-FEED-V45.md': '# INKVERSE v45 — central de continuidade\n\n## Objetivo\n\nApresentar, em uma única fileira da Home, os conteúdos de mangá e anime que podem ser retomados, sem substituir as fontes de persistência existentes.\n\n## Fluxo\n\n1. `UnifiedProgressRepositoryImpl` reúne o histórico de leitura (`HistoryRepository`) e o progresso de reprodução (`WatchRepository`).\n2. `UnifiedProgressViewModel` consulta o repositório e expõe itens, carregamento e erro via `StateFlow`.\n3. `SecaoContinuarUnificado` renderiza cartões ordenados pelo timestamp do feed.\n4. Mangás abrem o capítulo salvo via `ReaderActivity.newIntent`.\n5. Animes são correlacionados pelo ID do episódio com `AnimeBanco.continuarAssistindo` e usam `retomarEpisodioSalvo`, preservando a descoberta do vídeo e a posição de reprodução já existentes.\n\n## Comportamento e limites\n\n- A Home atualiza o feed quando volta ao primeiro plano.\n- O limite de consulta é 30 itens; a origem de anime é novamente carregada com limite 50 para localizar o registro completo do episódio a retomar.\n- O indicador de progresso só aparece quando o total é conhecido. Para páginas de mangá, o histórico atual não fornece o total de páginas, então o cartão não inventa percentual.\n- No modo anônimo, itens de anime são ocultados, acompanhando o comportamento existente da seção de continuidade de anime.\n- O cartão de anime depende de a fonte ainda estar disponível e de a fonte retornar um servidor de vídeo válido; erros são apresentados na seção.\n- Esta etapa não cria uma nova tabela nem altera as migrações: utiliza os repositórios e tabelas já existentes.\n\n## Validação necessária\n\nExecutar `:app:compileReleaseKotlin` e os testes de `:domain:test` no CI. Depois, testar em dispositivo: abrir um capítulo de mangá a partir da Home; retomar um episódio com posição salva; retornar à Home e confirmar a atualização e a ordenação dos cartões.\n', 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/continuefeed/UnifiedProgressViewModel.kt': 'package eu.kanade.tachiyomi.ui.inicio.continuefeed\n\nimport androidx.lifecycle.ViewModel\nimport androidx.lifecycle.viewModelScope\nimport app.inkverse.domain.progress.UnifiedProgressEntry\nimport app.inkverse.domain.progress.UnifiedProgressRepository\nimport dev.zacsweers.metro.AppScope\nimport dev.zacsweers.metro.ContributesIntoMap\nimport dev.zacsweers.metro.Inject\nimport dev.zacsweers.metro.binding\nimport dev.zacsweers.metrox.viewmodel.ViewModelKey\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Job\nimport kotlinx.coroutines.flow.MutableStateFlow\nimport kotlinx.coroutines.flow.StateFlow\nimport kotlinx.coroutines.flow.asStateFlow\nimport kotlinx.coroutines.flow.update\nimport kotlinx.coroutines.launch\n\n/** UI state for the single Continue Reading / Watching row on Home. */\ndata class UnifiedProgressUiState(\n    val entries: List<UnifiedProgressEntry> = emptyList(),\n    val isLoading: Boolean = false,\n    val errorMessage: String? = null,\n)\n\n@Inject\n@ViewModelKey\n@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())\nclass UnifiedProgressViewModel(\n    private val repository: UnifiedProgressRepository,\n) : ViewModel() {\n\n    private val _state = MutableStateFlow(UnifiedProgressUiState())\n    val state: StateFlow<UnifiedProgressUiState> = _state.asStateFlow()\n    private var refreshJob: Job? = null\n\n    init {\n        refresh()\n    }\n\n    fun refresh() {\n        refreshJob?.cancel()\n        refreshJob = viewModelScope.launch {\n            _state.update { it.copy(isLoading = true, errorMessage = null) }\n            try {\n                val entries = repository.getContinueFeed(limit = FEED_LIMIT)\n                _state.update { it.copy(entries = entries, isLoading = false) }\n            } catch (error: CancellationException) {\n                throw error\n            } catch (error: Exception) {\n                _state.update {\n                    it.copy(\n                        isLoading = false,\n                        errorMessage = error.message?.takeIf(String::isNotBlank)\n                            ?: "Não foi possível carregar seu progresso agora.",\n                    )\n                }\n            }\n        }\n    }\n\n    private companion object {\n        const val FEED_LIMIT = 30\n    }\n}\n', 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/continuefeed/SecaoContinuarUnificado.kt': 'package eu.kanade.tachiyomi.ui.inicio.continuefeed\n\nimport androidx.compose.foundation.background\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.aspectRatio\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.foundation.layout.width\nimport androidx.compose.foundation.lazy.LazyRow\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.shape.CircleShape\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.LinearProgressIndicator\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clip\nimport androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.style.TextOverflow\nimport androidx.compose.ui.unit.dp\nimport androidx.lifecycle.Lifecycle\nimport androidx.lifecycle.compose.LifecycleEventEffect\nimport androidx.lifecycle.compose.collectAsStateWithLifecycle\nimport app.inkverse.domain.progress.ProgressMediaType\nimport app.inkverse.domain.progress.UnifiedProgressEntry\nimport coil3.compose.AsyncImage\nimport dev.zacsweers.metrox.viewmodel.metroViewModel\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\nimport eu.kanade.tachiyomi.ui.browse.anime.HistoricoAnimeSalvo\nimport eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo\nimport eu.kanade.tachiyomi.ui.browse.anime.retomarEpisodioSalvo\nimport eu.kanade.tachiyomi.ui.reader.ReaderActivity\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.launch\n\n// Textos fixos em português (limite do pacote 75: extração pra\n// recursos de idioma fica pra uma passada futura).\n@Composable\nfun SecaoContinuarUnificado() {\n    val context = LocalContext.current\n    val viewModel = metroViewModel<UnifiedProgressViewModel>()\n    val state by viewModel.state.collectAsStateWithLifecycle()\n    val scope = rememberCoroutineScope()\n    var animeHistory by remember { mutableStateOf<List<HistoricoAnimeSalvo>>(emptyList()) }\n    var animeHistoryLoaded by remember { mutableStateOf(false) }\n    var activeKey by remember { mutableStateOf<String?>(null) }\n    var actionError by remember { mutableStateOf<String?>(null) }\n\n    LaunchedEffect(state.entries) {\n        animeHistoryLoaded = false\n        animeHistory = if (modoAnonimoAtivo(context)) {\n            emptyList()\n        } else {\n            try {\n                AnimeBanco.continuarAssistindo(context, limite = 50L)\n            } catch (error: CancellationException) {\n                throw error\n            } catch (_: Exception) {\n                emptyList()\n            }\n        }\n        animeHistoryLoaded = true\n    }\n\n    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {\n        viewModel.refresh()\n    }\n\n    val visibleEntries = if (modoAnonimoAtivo(context)) {\n        state.entries.filter { it.mediaType == ProgressMediaType.MANGA }\n    } else {\n        state.entries\n    }\n\n    if (state.isLoading && visibleEntries.isEmpty()) {\n        Row(\n            modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),\n            horizontalArrangement = Arrangement.spacedBy(10.dp),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp)\n            Text("Carregando seu progresso…", style = MaterialTheme.typography.bodySmall)\n        }\n        return\n    }\n\n    if (visibleEntries.isEmpty() && state.errorMessage == null) return\n\n    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {\n        Text(\n            text = "Continuar lendo e assistindo",\n            style = MaterialTheme.typography.titleMedium,\n        )\n        state.errorMessage?.let { message ->\n            Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)\n        }\n        actionError?.let { message ->\n            Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)\n        }\n        LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {\n            items(visibleEntries, key = { it.stableKey }) { entry ->\n                CartaoProgressoUnificado(\n                    entry = entry,\n                    isActive = activeKey == entry.stableKey,\n                    onClick = {\n                        if (activeKey == null) {\n                            actionError = null\n                            when (entry.mediaType) {\n                                ProgressMediaType.MANGA -> {\n                                    val mangaId = entry.mediaId.toLongOrNull()\n                                    val chapterId = entry.itemId.toLongOrNull()\n                                    if (mangaId == null || chapterId == null) {\n                                        actionError = "Não foi possível identificar este capítulo salvo."\n                                    } else {\n                                        context.startActivity(\n                                            ReaderActivity.newIntent(context, mangaId, chapterId),\n                                        )\n                                    }\n                                }\n                                ProgressMediaType.ANIME -> {\n                                    if (!animeHistoryLoaded) {\n                                        actionError = "Carregando os dados do episódio. " +\n                                            "Tente novamente em instantes."\n                                    } else {\n                                        val episodeId = entry.itemId.toLongOrNull()\n                                        val saved = animeHistory.firstOrNull { it.episodioId == episodeId }\n                                        if (saved == null) {\n                                            actionError = "O episódio não está disponível para retomada. " +\n                                                "Abra o anime pela biblioteca."\n                                        } else {\n                                            activeKey = entry.stableKey\n                                            scope.launch {\n                                                actionError = retomarEpisodioSalvo(context, saved)\n                                                activeKey = null\n                                            }\n                                        }\n                                    }\n                                }\n                            }\n                        }\n                    },\n                )\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun CartaoProgressoUnificado(\n    entry: UnifiedProgressEntry,\n    isActive: Boolean,\n    onClick: () -> Unit,\n) {\n    Column(modifier = Modifier.width(164.dp)) {\n        Box(\n            modifier = Modifier\n                .fillMaxWidth()\n                .aspectRatio(16f / 10f)\n                .clip(RoundedCornerShape(12.dp))\n                .background(MaterialTheme.colorScheme.surfaceVariant)\n                .clickable(onClick = onClick),\n            contentAlignment = Alignment.Center,\n        ) {\n            if (!entry.thumbnailUrl.isNullOrBlank()) {\n                AsyncImage(\n                    model = entry.thumbnailUrl,\n                    contentDescription = entry.title,\n                    contentScale = ContentScale.Crop,\n                    modifier = Modifier.fillMaxSize(),\n                )\n            } else {\n                Text(\n                    text = entry.title.take(1).uppercase(),\n                    style = MaterialTheme.typography.headlineMedium,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            Box(\n                modifier = Modifier\n                    .size(38.dp)\n                    .clip(CircleShape)\n                    .background(Color.Black.copy(alpha = 0.58f)),\n                contentAlignment = Alignment.Center,\n            ) {\n                if (isActive) {\n                    CircularProgressIndicator(modifier = Modifier.size(22.dp), color = Color.White, strokeWidth = 2.dp)\n                } else {\n                    Text("▶", color = Color.White, style = MaterialTheme.typography.titleMedium)\n                }\n            }\n            if (entry.total > 0L) {\n                LinearProgressIndicator(\n                    progress = { entry.progressFraction },\n                    modifier = Modifier.align(Alignment.BottomCenter).fillMaxWidth().height(4.dp),\n                )\n            }\n        }\n        Text(\n            text = entry.title,\n            modifier = Modifier.padding(top = 6.dp),\n            style = MaterialTheme.typography.bodySmall,\n            maxLines = 2,\n            overflow = TextOverflow.Ellipsis,\n        )\n        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {\n            Text(\n                text = if (entry.mediaType == ProgressMediaType.MANGA) "Mangá" else "Anime",\n                style = MaterialTheme.typography.labelSmall,\n                color = MaterialTheme.colorScheme.primary,\n            )\n            Text(\n                "·",\n                style = MaterialTheme.typography.labelSmall,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n            Text(\n                text = entry.itemTitle,\n                style = MaterialTheme.typography.labelSmall,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                maxLines = 1,\n                overflow = TextOverflow.Ellipsis,\n            )\n        }\n    }\n}\n'}
EDITS = [('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/ContinuarAssistindo.kt', 'private suspend fun retomarEpisodioSalvo(\n    context: Context,\n    item: HistoricoAnimeSalvo,', 'internal suspend fun retomarEpisodioSalvo(\n    context: Context,\n    item: HistoricoAnimeSalvo,'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import androidx.compose.foundation.background\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import androidx.compose.foundation.layout.PaddingValues\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import androidx.compose.material3.ButtonDefaults\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import eu.kanade.presentation.util.formatChapterNumber\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import eu.kanade.tachiyomi.ui.browse.anime.SecaoContinuarAssistindo\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import tachiyomi.domain.history.model.HistoryWithRelations\n', ''), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', 'import eu.kanade.tachiyomi.ui.home.TabEvent\nimport eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta\n', 'import eu.kanade.tachiyomi.ui.home.TabEvent\nimport eu.kanade.tachiyomi.ui.inicio.continuefeed.SecaoContinuarUnificado\nimport eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', '\n    val continuar = { item: HistoryWithRelations ->\n        viewModel.getNextChapterForManga(item.mangaId, item.chapterId)\n    }\n\n', '\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt', '            SecaoContinuarAssistindo()\n', '            SecaoContinuarUnificado()\n')]
CHANGELOG = '\n## INKVERSE etapa 45 — central de continuidade na Home\n\n- A Home ganha a fileira unica "Continuar lendo e assistindo" (`SecaoContinuarUnificado` + `UnifiedProgressViewModel` em `ui/inicio/continuefeed`, padrao Metro/`metroViewModel` e `collectAsStateWithLifecycle` do projeto, atualizando no `ON_RESUME`): cartoes do feed unificado das etapas 43-44 ordenados por timestamp, com capa ou inicial do titulo, selo Manga/Anime, capitulo/episodio e barra de progresso so quando o total e conhecido (manga nao inventa percentual). Tocar num manga abre o capitulo salvo no leitor (`ReaderActivity.newIntent`); tocar num anime correlaciona o episodio com `AnimeBanco.continuarAssistindo` (limite 50) e retoma pelo caminho existente (`retomarEpisodioSalvo`, agora `internal`), preservando servidores e posicao, com erro em portugues na secao; no modo anonimo os animes somem da fileira, como na secao anterior. Saem da Home a secao antiga "Continuar assistindo", o cartao destaque "Ultima leitura" e a fileira "Continue lendo", substituidos pela fileira unificada; o estado vazio inicial ("Seu proximo universo comeca aqui" + botao "Abrir a biblioteca") foi mantido. Sem tabela nem migracao nova. Textos fixos em portugues (limite do pacote 75).\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 44" not in changelog:
        print("ABORTA: etapa 44 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/UNIFIED-PROGRESS-INTEGRATION-STEP-44.md") is None:
        print("ABORTA: doc da etapa 44 ausente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    textos = {}
    for rel, antigo, novo in EDITS:
        atual = textos.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} ausente; nada foi escrito.")
            return 1
        if antigo in atual:
            if atual.count(antigo) != 1:
                print(f"ABORTA: ancora nao unica em {rel}; nada foi escrito.")
                return 1
            textos[rel] = atual.replace(antigo, novo)
        elif novo == "" or novo in atual:
            textos.setdefault(rel, atual)
            print(f"ja aplicado: {rel}")
        else:
            print(f"ABORTA: ancora nao encontrada em {rel}; nada foi escrito.")
            return 1
    inicio = textos.get(INICIO, ler(INICIO))
    if BLOCO_INICIO in inicio:
        if inicio.count(BLOCO_INICIO) != 1 or inicio.count(BLOCO_FIM) != 1:
            print("ABORTA: bloco do destaque nao unico; nada foi escrito.")
            return 1
        ini = inicio.index(BLOCO_INICIO)
        fim = inicio.index(BLOCO_FIM)
        bloco = inicio[ini:fim]
        esperado = ("ink_ultima_leitura", "ink_continue_lendo",
                    "ink_seu_proximo_universo_comeca_aqui", "ink_abrir_a_biblioteca")
        if fim <= ini or not 90 <= bloco.count("\n") <= 120 or \
                any(e not in bloco for e in esperado):
            print("ABORTA: bloco do destaque diferente do esperado; nada foi escrito.")
            return 1
        textos[INICIO] = inicio[:ini] + ESTADO_VAZIO + inicio[fim:]
    elif ESTADO_VAZIO in inicio:
        textos.setdefault(INICIO, inicio)
        print(f"ja aplicado: {INICIO} (bloco do destaque)")
    else:
        print("ABORTA: bloco do destaque nao encontrado; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in textos.items():
        if ler(rel) != conteudo:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 45" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(
            changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8"
        )
        print("atualizado: CHANGELOG.md")
    print("OK pacote 148")
    return 0


if __name__ == "__main__":
    sys.exit(main())
