#!/usr/bin/env python3
"""INKVERSE pacote 225 - correcao da compilacao do Montar.

Log do Montar INKVERSE de 2026-12-31 (execucao das
11:23 UTC, checkout 4418f5f, versao automatica 6.1.4):
:app:compileReleaseKotlin FAILED com 20 erros de codigo
em 8 arquivos, acumulados das levas sem Montar desde a
6.1.3. Nao e rede (sem 429) nem push recusado: e
compilacao, entao a correcao e pacote novo, nao re-run.

Correcoes, uma por causa:
- TabbedScreen: faltava import de dp (pacote 185).
- MangaScreen: MangaScreenLargeImpl sem o parametro
  onSetContentType que a chamada e o corpo ja usavam
  (pacote 210; a SmallImpl ja tinha).
- ClearDatabaseScreen: estadoMidia nao existe; a
  variavel delegada e midia (pacote 208).
- StatsScreenContent: textoCompartilharPerfil e
  @Composable (stringResource) e era chamada dentro do
  clique; o texto agora e lido antes do botao, no
  contexto composable (pacote 206).
- NotificationReceiver: LongArray nao tem
  isNullOrEmpty; checagem explicita de nulo e vazio
  (pacotes 196/205).
- AnimeAtualizacoes: ensureActive() fora de escopo de
  corrotina; agora currentCoroutineContext()
  .ensureActive() (pacote 207).
- AnimeComponentesTab: @Composable duplicado antes de
  SeloSemRepositorioAnime, resto da correcao 190b.
- InicioTab: coverData do banner tipado com o enum de
  apresentacao; o dado e o MangaCover do dominio
  (pacote 185).

Varredura do mesmo tipo: nenhum outro arquivo com
.dp sem import, nenhum outro @Composable duplicado e
os demais isNullOrEmpty sao de String/Lista, validos.
Conta/sincronizacao por ultimo (decisao do Jefferson,
2026-12-31). Sem migracao, sem apagar dado, sem
mudanca visivel pra quem instala (sem NOVIDADES; a
lista acumulada continua pra proxima release).
Nunca toca .github/workflows/. Exige o pacote 224
aplicado; antes dele, aborta sem escrever.
Idempotente e convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = {
    'app/src/main/java/eu/kanade/presentation/components/TabbedScreen.kt': [
        (
            r'''import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.zIndex''',
            r'''import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.zIndex''',
        ),
    ],
    'app/src/main/java/eu/kanade/presentation/manga/MangaScreen.kt': [
        (
            r'''    onFilterButtonClicked: () -> Unit,
    onRefresh: () -> Unit,
    onContinueReading: () -> Unit,
    onSearch: (query: String, global: Boolean) -> Unit,

    // For cover dialog
    onCoverClicked: () -> Unit,

    // For top action menu
    onShareClicked: (() -> Unit)?,
    onDownloadActionClicked: ((DownloadAction) -> Unit)?,
    onEditCategoryClicked: (() -> Unit)?,
    onEditIntervalClicked: (() -> Unit)?,
    onMigrateClicked: (() -> Unit)?,
    onEditNotesClicked: () -> Unit,

    // For bottom action menu''',
            r'''    onFilterButtonClicked: () -> Unit,
    onRefresh: () -> Unit,
    onContinueReading: () -> Unit,
    onSearch: (query: String, global: Boolean) -> Unit,

    // For cover dialog
    onCoverClicked: () -> Unit,

    // For top action menu
    onShareClicked: (() -> Unit)?,
    onDownloadActionClicked: ((DownloadAction) -> Unit)?,
    onEditCategoryClicked: (() -> Unit)?,
    onEditIntervalClicked: (() -> Unit)?,
    onMigrateClicked: (() -> Unit)?,
    onEditNotesClicked: () -> Unit,
    onSetContentType: (ReadContentType?) -> Unit = {},

    // For bottom action menu''',
        ),
    ],
    'app/src/main/java/eu/kanade/presentation/more/settings/screen/advanced/ClearDatabaseScreen.kt': [
        (
            r'''                        midia = estadoMidia.intValue,''',
            r'''                        midia = midia,''',
        ),
    ],
    'app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt': [
        (
            r'''        Spacer(Modifier.height(12.dp))
        Button(
            onClick = {
                val texto = textoCompartilharPerfil(
                    nivel = nivel,
                    tituloNivel = tituloNivel,
                    capitulosLidos = capitulosLidos,
                    episodiosAssistidos = episodiosAssistidos,
                    obrasBiblioteca =
                    state.overview.libraryMangaCount,
                    animesBiblioteca = state.anime
                        ?.biblioteca
                        ?.coerceAtMost(Int.MAX_VALUE.toLong())
                        ?.toInt() ?: 0,
                    sequenciaDias = sequenciaAtual,
                )
                compartilharProgressoInkverse(''',
            r'''        Spacer(Modifier.height(12.dp))
        // INKVERSE pacote 225: o texto e lido aqui, no
        // contexto composable (stringResource), e nao
        // dentro do clique do botao.
        val texto = textoCompartilharPerfil(
            nivel = nivel,
            tituloNivel = tituloNivel,
            capitulosLidos = capitulosLidos,
            episodiosAssistidos = episodiosAssistidos,
            obrasBiblioteca =
            state.overview.libraryMangaCount,
            animesBiblioteca = state.anime
                ?.biblioteca
                ?.coerceAtMost(Int.MAX_VALUE.toLong())
                ?.toInt() ?: 0,
            sequenciaDias = sequenciaAtual,
        )
        Button(
            onClick = {
                compartilharProgressoInkverse(''',
        ),
    ],
    'app/src/main/java/eu/kanade/tachiyomi/data/notification/NotificationReceiver.kt': [
        (
            r'''                val ids = intent.getLongArrayExtra(EXTRA_EPISODE_IDS)
                if (!ids.isNullOrEmpty()) {
                    launchAsync {
                        marcarAtualizacoesAnimeAssistidas(context, ids)
                    }
                }''',
            r'''                val ids = intent.getLongArrayExtra(EXTRA_EPISODE_IDS)
                if (ids != null && ids.isNotEmpty()) {
                    launchAsync {
                        marcarAtualizacoesAnimeAssistidas(context, ids)
                    }
                }''',
        ),
        (
            r'''                val ids = intent.getLongArrayExtra(EXTRA_EPISODE_IDS)
                if (!ids.isNullOrEmpty()) {
                    launchAsync {
                        baixarAtualizacoesAnime(context, ids)
                    }
                }''',
            r'''                val ids = intent.getLongArrayExtra(EXTRA_EPISODE_IDS)
                if (ids != null && ids.isNotEmpty()) {
                    launchAsync {
                        baixarAtualizacoesAnime(context, ids)
                    }
                }''',
        ),
    ],
    'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt': [
        (
            r'''import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.ensureActive''',
            r'''import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive''',
        ),
        (
            r'''            ) {
                ensureActive()
                val pagina = AnimeBanco''',
            r'''            ) {
                currentCoroutineContext().ensureActive()
                val pagina = AnimeBanco''',
        ),
    ],
    'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeComponentesTab.kt': [
        (
            r'''@Composable
// INKVERSE pacote 190: selo da instalada que nao esta
// em nenhuma loja cadastrada (o "Orphaned" do AniZen),
// em portugues.
@Composable
internal fun SeloSemRepositorioAnime() {''',
            r'''// INKVERSE pacote 190: selo da instalada que nao esta
// em nenhuma loja cadastrada (o "Orphaned" do AniZen),
// em portugues.
@Composable
internal fun SeloSemRepositorioAnime() {''',
        ),
    ],
    'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt': [
        (
            r'''    val coverData: MangaCover,''',
            r'''    val coverData: tachiyomi.domain.manga.model.MangaCover,''',
        ),
    ],
}

SECAO_CHANGELOG = '''
## INKVERSE pacote 225 — correcao da compilacao do Montar

Log do Montar de 2026-12-31 (11:23 UTC, versao
automatica 6.1.4): `:app:compileReleaseKotlin` falhou
com 20 erros de codigo em 8 arquivos, acumulados das
levas sem Montar desde a 6.1.3 — nao foi rede nem push
recusado. Correcoes: import de `dp` no TabbedScreen
(185); parametro `onSetContentType` que faltava no
MangaScreenLargeImpl (210); `estadoMidia` inexistente
no ClearDatabaseScreen, a variavel e `midia` (208);
texto de compartilhar lido no contexto composable, fora
do clique (206); `LongArray` sem `isNullOrEmpty` no
NotificationReceiver (196/205); `ensureActive()` via
`currentCoroutineContext()` no atualizador paginado
(207); `@Composable` duplicado removido do
SeloSemRepositorioAnime (resto do 190b); e `coverData`
do banner tipado com o MangaCover do dominio (185).
Varredura do mesmo tipo sem outro caso. Conta/
sincronizacao segue por ultimo, por decisao do
Jefferson em 2026-12-31. Sem migracao, sem apagar
dado, sem mudanca visivel pra quem instala (sem
NOVIDADES; a lista acumulada segue pra proxima
release).
'''


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 224" not in texto_changelog:
        print(
            "Pacote 225 aguardando: o pacote 224 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 224."
        )
        return 1

    arquivos = {}
    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            # O texto novo pode ser parte do antigo (remocao
            # do @Composable duplicado): so pula quando o
            # antigo ja sumiu e o novo esta presente.
            if antigo not in texto and novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 225 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 225" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 225 aplicado: correcao dos 20 erros de "
        "compilacao do Montar; conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
