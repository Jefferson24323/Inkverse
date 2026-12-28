#!/usr/bin/env python3
# INKVERSE - auditoria 35: modo anonimo e "so baixados" no anime.
#
# Modo anonimo: o manga ja tinha o interruptor global em Mais
# (BasePreferences.incognitoMode, com faixa no topo do app,
# notificacao pra desligar e desligar ao reabrir o app). Este
# pacote unifica: o anime passa a respeitar a MESMA preferencia,
# sem interruptor paralelo. Ligado, assistir episodio nao grava
# historico, nao marca assistido, nao salva posicao (nem no banco
# nem no inkverse_videos), nao registra ultima fonte utilizada
# (nem na tela, nem salvo), nao lembra servidor/qualidade e nao
# apaga download ao terminar. O avanco automatico/proximo
# episodio continua funcionando, so nao grava nada. Marcar
# assistido na mao (detalhes/atualizacoes) continua valendo: e
# acao explicita da pessoa, igual ao manga. O player mostra
# "Modo anonimo" no topo enquanto estiver ligado.
#
# So baixados: filtro novo na folha Filtrar da Biblioteca de
# animes, lembrado como os outros filtros (bib_so_baixados),
# combinando com busca, categoria e os demais filtros. Usa o
# conjunto de animes baixados que a tela ja montava pro selo
# (uma passada nos downloads + consulta O(1) por anime, sem
# N+1 mesmo com ~94 mil animes), agora conferindo tambem se o
# arquivo concluido ainda existe no aparelho.
#
# Idempotente e de estado parcialmente aplicado: rodar de novo
# nao duplica nada. Nao compila aqui; a compilacao real e no
# Montar INKVERSE.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"

ARQUIVO_NOVO = ANIME + "AnimeAnonimo.kt"

CONTEUDO_NOVO = '''package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import mihon.app.di.appGraph

// INKVERSE pacote 35: modo anonimo do anime e o mesmo do
// manga (interruptor em Mais, faixa no topo do app e
// notificacao pra desligar), sem preferencia paralela. Quem
// grava historico/assistido/posicao/ultima fonte do anime
// consulta aqui antes de gravar. Leitura ao vivo: desligar
// pelo aviso volta a gravar na hora, sem reiniciar o player.
fun modoAnonimoAtivo(context: Context): Boolean {
    return runCatching {
        context.applicationContext.appGraph.basePreferences.incognitoMode.get()
    }.getOrDefault(false)
}
'''

EDICOES = [
    # Ultima fonte: guarda central (cobre abrir fonte, tela da
    # fonte e busca global) ...
    (
        ANIME + "AnimeExtensionLoader.kt",
        '''    fun registrarUltimaFonte(context: Context, fonteId: Long) {
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)''',
        '''    fun registrarUltimaFonte(context: Context, fonteId: Long) {
        // Pacote 35: em modo anonimo nao registra a ultima
        // fonte utilizada, igual ao manga.
        if (modoAnonimoAtivo(context)) return
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)''',
        "ultima fonte nao registra em anonimo",
    ),
    # ... e a secao "Ultima utilizada" tambem nao muda na tela
    # durante a sessao anonima.
    (
        ANIME + "AnimeBrowseTab.kt",
        '''    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id))''',
        '''    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            if (!modoAnonimoAtivo(context)) estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id))''',
        "abrir fonte nao muda ultima utilizada em anonimo",
    ),
    (
        ANIME + "AnimeBrowseTab.kt",
        '''    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id, recentes = true))''',
        '''    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            if (!modoAnonimoAtivo(context)) estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id, recentes = true))''',
        "recentes nao muda ultima utilizada em anonimo",
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        '''                            onAbrirFonte = {
                                estado.ultimaFonteId = resultado.fonte.id''',
        '''                            onAbrirFonte = {
                                if (!modoAnonimoAtivo(context)) {
                                    estado.ultimaFonteId =
                                        resultado.fonte.id
                                }''',
        "busca global nao muda ultima utilizada em anonimo",
    ),
    # Banco: defesa central do historico/assistido/posicao. So o
    # player chama salvarProgresso; marcar assistido na mao usa
    # marcarAssistido e continua valendo.
    (
        ANIME + "AnimeBanco.kt",
        '''    ) {
        if (animeId < 0 || episodioId < 0 || posicaoMs < 0) return
        val terminou = duracaoMs > 0 &&''',
        '''    ) {
        if (animeId < 0 || episodioId < 0 || posicaoMs < 0) return
        // Pacote 35: em modo anonimo assistir nao grava
        // historico, nao marca assistido e nao salva posicao.
        if (modoAnonimoAtivo(context)) return
        val terminou = duracaoMs > 0 &&''',
        "banco nao grava progresso em anonimo",
    ),
    # Servidor/qualidade lembrados tambem nao gravam em anonimo.
    (
        ANIME + "AnimeDetailsScreen.kt",
        '''private fun lembrarEscolhaVideo(
    context: Context,
    baixar: Boolean,
    servidor: String,
    qualidade: Int?,
) {
    val prefixo = if (baixar) "download" else "assistir"''',
        '''private fun lembrarEscolhaVideo(
    context: Context,
    baixar: Boolean,
    servidor: String,
    qualidade: Int?,
) {
    // Pacote 35: em modo anonimo nao lembra servidor/qualidade.
    if (modoAnonimoAtivo(context)) return
    val prefixo = if (baixar) "download" else "assistir"''',
        "nao lembra servidor em anonimo",
    ),
    # Player: import, estado do indicador, atualizacao ao vivo
    # no ciclo que ja existe, indicador no topo e a guarda que
    # bloqueia posicao salva + apagar download + progresso.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt",
        '''import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte
import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo''',
        '''import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo''',
        "player importa modo anonimo",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt",
        '''    var contagemProximo by remember { mutableStateOf<Int?>(null) }
    var avancoCancelado by remember { mutableStateOf(false) }''',
        '''    var contagemProximo by remember { mutableStateOf<Int?>(null) }
    var avancoCancelado by remember { mutableStateOf(false) }
    // Pacote 35: indicador do modo anonimo no topo do player.
    var modoAnonimo by remember { mutableStateOf(modoAnonimoAtivo(context)) }''',
        "player estado do modo anonimo",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt",
        '''                emPip = activity?.isInPictureInPictureMode == true''',
        '''                emPip = activity?.isInPictureInPictureMode == true
                modoAnonimo = modoAnonimoAtivo(context)''',
        "player indicador acompanha o interruptor",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt",
        '''                        if (subtituloTopo != null) {
                            Text(
                                text = subtituloTopo,
                                color = Color(0xFFB9BED6),
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }''',
        '''                        if (subtituloTopo != null) {
                            Text(
                                text = subtituloTopo,
                                color = Color(0xFFB9BED6),
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                        if (modoAnonimo) {
                            Text(
                                text = "Modo anônimo — não grava histórico",
                                color = Color(0xFF06B6D4),
                                style = MaterialTheme.typography.bodySmall,
                                fontWeight = FontWeight.Bold,
                                maxLines = 1,
                            )
                        }
                    }''',
        "player mostra modo anonimo no topo",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt",
        '''private fun salvarPosicao(
    context: Context,
    uri: Uri,
    motor: MPV,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    val posicaoMs = (''',
        '''private fun salvarPosicao(
    context: Context,
    uri: Uri,
    motor: MPV,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    // Pacote 35: em modo anonimo nada daqui grava — nem a
    // posicao do inkverse_videos, nem historico/assistido/
    // posicao no banco, nem apagar o download ao terminar.
    // O avanco automatico nao passa por aqui pra avancar (so
    // chama salvar antes), entao ele continua avancando.
    if (modoAnonimoAtivo(context)) return
    val posicaoMs = (''',
        "player nao salva nada em anonimo",
    ),
    # Resumo do interruptor em Mais passa a dizer que vale pros
    # dois lados.
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '''    <string name="pref_incognito_mode_summary">Pauses reading history</string>''',
        '''    <string name="pref_incognito_mode_summary">Pauses reading and anime history</string>''',
        "resumo do anonimo em ingles",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '''    <string name="pref_incognito_mode_summary">Pausa o histórico de leitura</string>''',
        '''    <string name="pref_incognito_mode_summary">Pausa o histórico de leitura e de anime</string>''',
        "resumo do anonimo em portugues",
    ),
    # Biblioteca de animes: filtro "So baixados" na folha
    # Filtrar, lembrado como os outros filtros.
    (
        ANIME + "AnimeBiblioteca.kt",
        '''import kotlin.random.Random''',
        '''import kotlin.random.Random
import java.io.File''',
        "biblioteca importa File",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''    val concluidos: Boolean = false,
    val emAndamento: Boolean = false,
    val fonteId: Long = -1L,''',
        '''    val concluidos: Boolean = false,
    val emAndamento: Boolean = false,
    val soBaixados: Boolean = false,
    val fonteId: Long = -1L,''',
        "config ganha so baixados",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''        emAndamento = prefs.getBoolean("bib_em_andamento", false),
        fonteId = prefs.getLong("bib_fonte", -1L),''',
        '''        emAndamento = prefs.getBoolean("bib_em_andamento", false),
        soBaixados = prefs.getBoolean("bib_so_baixados", false),
        fonteId = prefs.getLong("bib_fonte", -1L),''',
        "le so baixados salvo",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''        .putBoolean("bib_em_andamento", config.emAndamento)
        .putLong("bib_fonte", config.fonteId)''',
        '''        .putBoolean("bib_em_andamento", config.emAndamento)
        .putBoolean("bib_so_baixados", config.soBaixados)
        .putLong("bib_fonte", config.fonteId)''',
        "salva so baixados",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''    // Um conjunto por emissao do motor: capa so consulta o par
    // fonte+url, sem varrer a lista de downloads a cada item.
    val animesBaixados = remember(downloads) {
        downloads.filter {
            it.estado == EstadoDownloadAnime.CONCLUIDO
        }.map { it.fonteId to it.animeUrl }.toSet()
    }''',
        '''    // Um conjunto por emissao do motor: capa e filtro "So
    // baixados" so consultam o par fonte+url, sem varrer a
    // lista de downloads a cada anime (nada de N+1 com a
    // biblioteca grande). So conta download concluido com o
    // arquivo ainda no aparelho, igual ao assistir offline.
    val animesBaixados = remember(downloads) {
        downloads.filter { item ->
            val arquivo = item.arquivo
            item.estado == EstadoDownloadAnime.CONCLUIDO &&
                arquivo != null &&
                File(arquivo).let { it.exists() && it.length() > 0 }
        }.map { it.fonteId to it.animeUrl }.toSet()
    }''',
        "conjunto de baixados confere arquivo",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''    val filtrados = remember(
        animes,
        config,
        busca,
        sementeAleatoria,
        categoriaSelecionada,
        atribuicoes,
    ) {''',
        '''    val filtrados = remember(
        animes,
        config,
        busca,
        sementeAleatoria,
        categoriaSelecionada,
        atribuicoes,
        animesBaixados,
    ) {''',
        "filtrados reage a downloads",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''        if (config.emAndamento) lista = lista.filter { it.status == 1L }
        if (config.fonteId >= 0) lista = lista.filter { it.fonteId == config.fonteId }''',
        '''        if (config.emAndamento) lista = lista.filter { it.status == 1L }
        if (config.soBaixados) {
            lista = lista.filter {
                (it.fonteId to it.url) in animesBaixados
            }
        }
        if (config.fonteId >= 0) lista = lista.filter { it.fonteId == config.fonteId }''',
        "filtro so baixados combina com os outros",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''    val filtroAtivo = config.naoVisto || config.iniciados || config.continuar ||
        config.concluidos || config.emAndamento || config.fonteId >= 0''',
        '''    val filtroAtivo = config.naoVisto || config.iniciados || config.continuar ||
        config.concluidos || config.emAndamento || config.soBaixados ||
        config.fonteId >= 0''',
        "funil acende com so baixados",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''                    } else {
                        "Nenhum anime com esses filtros.\\n\\n" +
                            "Limpe a busca ou ajuste o filtro no ícone acima."
                    },''',
        '''                    } else if (config.soBaixados) {
                        "Nenhum anime com episódio baixado offline.\\n\\n" +
                            "Baixe um episódio nos detalhes do anime ou " +
                            "desligue \\"Só baixados\\" no filtro acima."
                    } else {
                        "Nenhum anime com esses filtros.\\n\\n" +
                            "Limpe a busca ou ajuste o filtro no ícone acima."
                    },''',
        "vazio explica so baixados",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        '''                    LinhaAlternar("Em andamento", config.emAndamento) {
                        onMudar(config.copy(emAndamento = it))
                    }''',
        '''                    LinhaAlternar("Em andamento", config.emAndamento) {
                        onMudar(config.copy(emAndamento = it))
                    }
                    LinhaAlternar("Só baixados", config.soBaixados) {
                        onMudar(config.copy(soBaixados = it))
                    }''',
        "folha filtrar ganha so baixados",
    ),
]


def aplicar(texto, antigo, novo, rotulo, falhas):
    # Novo primeiro: em edicao de insercao o trecho antigo
    # continua dentro do novo, e conferir o antigo antes
    # duplicaria a insercao na segunda rodada.
    if novo in texto:
        print("ja aplicado: " + rotulo)
        return texto
    if antigo in texto:
        print("aplicado: " + rotulo)
        return texto.replace(antigo, novo, 1)
    print("aviso: trecho nao encontrado: " + rotulo, file=sys.stderr)
    falhas.append(rotulo)
    return texto


def main() -> int:
    falhas = []
    textos = {}
    for arquivo, antigo, novo, rotulo in EDICOES:
        caminho = RAIZ / arquivo
        if arquivo not in textos:
            if not caminho.exists():
                print("erro: " + arquivo + " nao encontrado",
                      file=sys.stderr)
                return 1
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        textos[arquivo] = aplicar(
            textos[arquivo], antigo, novo, rotulo, falhas,
        )
    for arquivo, texto in textos.items():
        (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    caminho_novo = RAIZ / ARQUIVO_NOVO
    if caminho_novo.exists() and "fun modoAnonimoAtivo" in (
        caminho_novo.read_text(encoding="utf-8")
    ):
        print("ja aplicado: AnimeAnonimo.kt")
    else:
        caminho_novo.write_text(CONTEUDO_NOVO, encoding="utf-8")
        print("aplicado: AnimeAnonimo.kt")
    if falhas:
        print(
            "terminou com avisos: " + ", ".join(falhas),
            file=sys.stderr,
        )
        return 1
    print("pacote 35 pronto: anonimo e so baixados no anime")
    return 0


if __name__ == "__main__":
    sys.exit(main())
