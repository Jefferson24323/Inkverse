#!/usr/bin/env python3
"""INKVERSE pacote 206 - paridade manga x anime (leva 14).

Estatisticas/perfil contando anime, igual ao manga: o
Seu universo soma capitulos lidos e episodios assistidos
no nivel (mesma curva, so soma, nunca rebaixa quem ja era
veterano na leitura), sequencia e calendario juntam dias
de leitura e dias assistindo sem contar o dia duas vezes,
conquistas ganham episodios/animes concluidos/colecao e
tempo e sequencia somados (tempo assistido ja vem com
teto de 6h por episodio dos pacotes 169/189), compartilhar
texto e imagem mostram episodios, a retrospectiva usa a
mesma funcao de nivel, e a aba Animes das estatisticas
ganha bloco de trackers (animes monitorados e servicos,
sem nota inventada) e bloco de atualizacao automatica
(quantos entram, ligada a cada quantas horas e limite
por rodada), igual aos blocos do manga. Sem migracao,
sem apagar dado. Nunca toca .github/workflows/. Exige o
pacote 205 ja aplicado (secao dele no CHANGELOG); antes
dele, aborta sem escrever nada. Idempotente e
convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [('app/src/main/java/eu/kanade/presentation/more/stats/data/StatsData.kt',
  '        val downloadsBytes: Long,\n'
  '        val fontesMaisAssistidas: List<Fonte>,\n'
  '    ) : StatsData {',
  '        val downloadsBytes: Long,\n'
  '        val fontesMaisAssistidas: List<Fonte>,\n'
  '        // INKVERSE pacote 206 (paridade, leva 14): o\n'
  '        // perfil Seu universo soma o anime: dias em que\n'
  '        // assistiu (sequencia e calendario junto da\n'
  '        // leitura), vinculos de tracker e o bloco de\n'
  '        // atualizacao automatica, igual ao do manga.\n'
  '        val diasAssistidos: List<Long> = emptyList(),\n'
  '        val animesVinculadosTracker: Long = 0L,\n'
  '        val servicosTracker: Long = 0L,\n'
  '        val atualizacaoAutomaticaLigada: Boolean = false,\n'
  '        val atualizacaoAutomaticaIntervaloHoras: Int = 0,\n'
  '        val atualizacaoAutomaticaLimite: Int = 0,\n'
  '        val animesNaAtualizacaoAutomatica: Long = 0L,\n'
  '    ) : StatsData {'),
 ('data/src/main/sqldelight/tachiyomi/data/anime.sq',
  '-- Fontes mais assistidas: o nome bonito e resolvido no app',
  '-- INKVERSE pacote 206 (paridade, leva 14): dias em que\n'
  '-- assistiu, pro perfil somar sequencia e calendario com\n'
  '-- os dias de leitura. O deslocamento e o do fuso atual\n'
  '-- do aparelho, passado pelo app; dia distinto no banco,\n'
  '-- sem carregar o historico inteiro.\n'
  'getAnimeWatchedDays:\n'
  'SELECT DISTINCT (watched_at + :deslocamentoMs) / 86400000\n'
  '    AS dia\n'
  'FROM anime_history\n'
  'WHERE watched_at > 0\n'
  'ORDER BY dia;\n'
  '\n'
  '-- INKVERSE pacote 206: quantos animes entram na rodada\n'
  '-- de atualizacao automatica com o escopo escolhido, igual\n'
  '-- ao "na atualizacao global" do manga. Somente assistindo\n'
  '-- e quem ja assistiu ou parou no meio de um episodio.\n'
  'getAnimeAutoUpdateCount:\n'
  'SELECT count(*) FROM anime a\n'
  'WHERE a.favorite = 1\n'
  '    AND (\n'
  '        :somenteAssistindo = 0\n'
  '        OR EXISTS (\n'
  '            SELECT 1 FROM anime_episode e\n'
  '            WHERE e.anime_id = a.id\n'
  '                AND (e.seen = 1 OR e.last_position_ms > 0)\n'
  '        )\n'
  '    );\n'
  '\n'
  '-- Fontes mais assistidas: o nome bonito e resolvido no app'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
  '    val downloadsBytes: Long,\n    val fontesMaisAssistidas: List<FonteMaisAssistida>,\n)',
  '    val downloadsBytes: Long,\n'
  '    val fontesMaisAssistidas: List<FonteMaisAssistida>,\n'
  '    // INKVERSE pacote 206 (paridade, leva 14): dias\n'
  '    // assistidos, vinculos de tracker e atualizacao\n'
  '    // automatica, pro perfil e pros blocos das\n'
  '    // estatisticas de anime igual aos do manga.\n'
  '    val diasAssistidos: List<Long> = emptyList(),\n'
  '    val animesVinculadosTracker: Long = 0L,\n'
  '    val servicosTracker: Long = 0L,\n'
  '    val atualizacaoAutomaticaLigada: Boolean = false,\n'
  '    val atualizacaoAutomaticaIntervaloHoras: Int = 0,\n'
  '    val atualizacaoAutomaticaLimite: Int = 0,\n'
  '    val animesNaAtualizacaoAutomatica: Long = 0L,\n'
  ')'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
  '        AnimeDownloads.inicializar(context)\n'
  '        val downloads = AnimeDownloads.itens.value\n'
  '        return base.copy(',
  '        // INKVERSE pacote 206: dias assistidos no fuso\n'
  '        // atual, resumo dos vinculos de tracker (so\n'
  '        // contagem, nenhum token sai daqui) e a\n'
  '        // atualizacao automatica com quantos animes\n'
  '        // entram na rodada dela.\n'
  '        val deslocamentoMs = java.util.TimeZone\n'
  '            .getDefault()\n'
  '            .getOffset(System.currentTimeMillis())\n'
  '            .toLong()\n'
  '        val diasAssistidos = queries\n'
  '            .getAnimeWatchedDays(deslocamentoMs)\n'
  '            .awaitAsList()\n'
  '        val vinculos = AnimeTrackers.resumoVinculos(context)\n'
  '        val automatica = AnimeAtualizacaoAutomatica.ler(context)\n'
  '        val naAutomatica = queries.getAnimeAutoUpdateCount(\n'
  '            if (automatica.somenteAssistindo) 1L else 0L,\n'
  '        ).awaitAsOne()\n'
  '        AnimeDownloads.inicializar(context)\n'
  '        val downloads = AnimeDownloads.itens.value\n'
  '        return base.copy(\n'
  '            diasAssistidos = diasAssistidos,\n'
  '            animesVinculadosTracker = vinculos.animes,\n'
  '            servicosTracker = vinculos.servicos,\n'
  '            atualizacaoAutomaticaLigada = automatica.ligada,\n'
  '            atualizacaoAutomaticaIntervaloHoras =\n'
  '            automatica.intervaloHoras,\n'
  '            atualizacaoAutomaticaLimite = automatica.limite,\n'
  '            animesNaAtualizacaoAutomatica = naAutomatica,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeTrackers.kt',
  '    fun nomeServico(servico: String): String {',
  '    // INKVERSE pacote 206 (paridade, leva 14): quantos\n'
  '    // animes tem vinculo e em quantos servicos, pras\n'
  '    // estatisticas igual ao bloco de trackers do manga.\n'
  '    // So contagem das chaves de vinculo: token, usuario e\n'
  '    // titulo nao saem daqui.\n'
  '    data class ResumoVinculos(\n'
  '        val animes: Long,\n'
  '        val servicos: Long,\n'
  '    )\n'
  '\n'
  '    fun resumoVinculos(context: Context): ResumoVinculos {\n'
  '        val animes = mutableSetOf<String>()\n'
  '        val servicos = mutableSetOf<String>()\n'
  '        for (chave in prefs(context).all.keys) {\n'
  '            if (!chave.startsWith("vinculo:") ||\n'
  '                chave.endsWith(":titulo")\n'
  '            ) {\n'
  '                continue\n'
  '            }\n'
  '            val resto = chave.removePrefix("vinculo:")\n'
  "            val servico = resto.substringBefore(':')\n"
  '            val anime = resto.substringAfter(\':\', "")\n'
  '            if (servico.isBlank() || anime.isBlank()) continue\n'
  '            servicos += servico\n'
  '            animes += anime\n'
  '        }\n'
  '        return ResumoVinculos(\n'
  '            animes = animes.size.toLong(),\n'
  '            servicos = servicos.size.toLong(),\n'
  '        )\n'
  '    }\n'
  '\n'
  '    fun nomeServico(servico: String): String {'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/stats/StatsViewModel.kt',
  '                fontesMaisAssistidas = dados.fontesMaisAssistidas.map {\n'
  '                    StatsData.Anime.Fonte(\n'
  '                        nome = it.nome,\n'
  '                        assistidos = it.assistidos,\n'
  '                    )\n'
  '                },\n'
  '            )',
  '                fontesMaisAssistidas = dados.fontesMaisAssistidas.map {\n'
  '                    StatsData.Anime.Fonte(\n'
  '                        nome = it.nome,\n'
  '                        assistidos = it.assistidos,\n'
  '                    )\n'
  '                },\n'
  '                diasAssistidos = dados.diasAssistidos,\n'
  '                animesVinculadosTracker =\n'
  '                dados.animesVinculadosTracker,\n'
  '                servicosTracker = dados.servicosTracker,\n'
  '                atualizacaoAutomaticaLigada =\n'
  '                dados.atualizacaoAutomaticaLigada,\n'
  '                atualizacaoAutomaticaIntervaloHoras =\n'
  '                dados.atualizacaoAutomaticaIntervaloHoras,\n'
  '                atualizacaoAutomaticaLimite =\n'
  '                dados.atualizacaoAutomaticaLimite,\n'
  '                animesNaAtualizacaoAutomatica =\n'
  '                dados.animesNaAtualizacaoAutomatica,\n'
  '            )'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '@Composable\n'
  'private fun LazyItemScope.PerfilInkverseSection(\n'
  '    state: StatsScreenState.Success,\n'
  ') {\n'
  '    val capitulosLidos = state.chapters.readChapterCount\n'
  '\n'
  '    // Curva progressiva: cada nivel pede mais capitulos que o anterior.\n'
  '    fun capitulosParaNivel(n: Int): Int {\n'
  '        val anterior = n - 1\n'
  '        return 8 * anterior * anterior + 20 * anterior\n'
  '    }\n'
  '    var nivel = 1\n'
  '    while (capitulosLidos >= capitulosParaNivel(nivel + 1)) {\n'
  '        nivel++\n'
  '    }\n'
  '    val baseNivel = capitulosParaNivel(nivel)\n'
  '    val proximoNivel = capitulosParaNivel(nivel + 1)\n'
  '    val progressoNivel = (capitulosLidos - baseNivel).toFloat() / (proximoNivel - baseNivel)\n'
  '    val faltam = proximoNivel - capitulosLidos\n'
  '    val tituloNivel = when {\n'
  '        nivel >= 50 -> "Lenda da Tinta"\n'
  '        nivel >= 40 -> "Mestre do Universo"\n'
  '        nivel >= 30 -> "Devorador de Capítulos"\n'
  '        nivel >= 20 -> "Leitor Voraz"\n'
  '        nivel >= 12 -> "Explorador de Mundos"\n'
  '        nivel >= 5 -> "Aprendiz de Tinta"\n'
  '        else -> "Primeiros Passos"\n'
  '    }',
  '// INKVERSE pacote 206 (paridade, leva 14): nivel do Seu\n'
  '// universo somando capitulos lidos e episodios\n'
  '// assistidos na mesma curva de sempre. Como so soma, o\n'
  '// nivel nunca cai: quem ja era veterano na leitura\n'
  '// continua no mesmo nivel ou sobe com o que assiste.\n'
  'internal data class NivelInkverse(\n'
  '    val nivel: Int,\n'
  '    val titulo: String,\n'
  '    val progresso: Float,\n'
  '    val faltam: Int,\n'
  ')\n'
  '\n'
  'internal fun nivelInkverse(pontos: Int): NivelInkverse {\n'
  '    // Curva progressiva: cada nivel pede mais que o anterior.\n'
  '    fun pontosParaNivel(n: Int): Int {\n'
  '        val anterior = n - 1\n'
  '        return 8 * anterior * anterior + 20 * anterior\n'
  '    }\n'
  '    var nivel = 1\n'
  '    while (pontos >= pontosParaNivel(nivel + 1)) {\n'
  '        nivel++\n'
  '    }\n'
  '    val baseNivel = pontosParaNivel(nivel)\n'
  '    val proximoNivel = pontosParaNivel(nivel + 1)\n'
  '    val titulo = when {\n'
  '        nivel >= 50 -> "Lenda da Tinta"\n'
  '        nivel >= 40 -> "Mestre do Universo"\n'
  '        nivel >= 30 -> "Devorador de Capítulos"\n'
  '        nivel >= 20 -> "Leitor Voraz"\n'
  '        nivel >= 12 -> "Explorador de Mundos"\n'
  '        nivel >= 5 -> "Aprendiz de Tinta"\n'
  '        else -> "Primeiros Passos"\n'
  '    }\n'
  '    return NivelInkverse(\n'
  '        nivel = nivel,\n'
  '        titulo = titulo,\n'
  '        progresso = (pontos - baseNivel).toFloat() /\n'
  '            (proximoNivel - baseNivel),\n'
  '        faltam = proximoNivel - pontos,\n'
  '    )\n'
  '}\n'
  '\n'
  '// INKVERSE pacote 206: sequencia atual e melhor somando\n'
  '// dias de leitura e dias assistindo, sem contar o mesmo\n'
  '// dia duas vezes.\n'
  'internal fun sequenciasInkverse(\n'
  '    dias: Collection<Long>,\n'
  '): Pair<Int, Int> {\n'
  '    val ordenados = dias.distinct().sorted()\n'
  '    val conjunto = ordenados.toHashSet()\n'
  '    val fuso = java.util.TimeZone.getDefault()\n'
  '    val agora = System.currentTimeMillis()\n'
  '    val hoje = (agora + fuso.getOffset(agora)) / 86_400_000L\n'
  '    var atual = 0\n'
  '    var dia = if (hoje in conjunto) hoje else hoje - 1\n'
  '    while (dia in conjunto) {\n'
  '        atual++\n'
  '        dia--\n'
  '    }\n'
  '    var melhor = 0\n'
  '    var corrida = 0\n'
  '    var anterior: Long? = null\n'
  '    for (diaAtivo in ordenados) {\n'
  '        corrida = if (anterior != null &&\n'
  '            diaAtivo == anterior + 1\n'
  '        ) {\n'
  '            corrida + 1\n'
  '        } else {\n'
  '            1\n'
  '        }\n'
  '        if (corrida > melhor) melhor = corrida\n'
  '        anterior = diaAtivo\n'
  '    }\n'
  '    return atual to melhor\n'
  '}\n'
  '\n'
  '@Composable\n'
  'private fun LazyItemScope.PerfilInkverseSection(\n'
  '    state: StatsScreenState.Success,\n'
  ') {\n'
  '    val capitulosLidos = state.chapters.readChapterCount\n'
  '    val episodiosAssistidos = state.anime\n'
  '        ?.episodiosAssistidos\n'
  '        ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '        ?.toInt() ?: 0\n'
  '    val nivelAtual = nivelInkverse(\n'
  '        capitulosLidos + episodiosAssistidos,\n'
  '    )\n'
  '    val nivel = nivelAtual.nivel\n'
  '    val tituloNivel = nivelAtual.titulo\n'
  '    val progressoNivel = nivelAtual.progresso\n'
  '    val faltam = nivelAtual.faltam\n'
  '    val diasAtivos = state.profile.readingDays +\n'
  '        state.anime?.diasAssistidos.orEmpty()\n'
  '    val sequenciaAtual = sequenciasInkverse(diasAtivos).first'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '                Text(\n'
  '                    text = when (state.profile.currentStreak) {\n'
  '                        0 -> "Leia hoje para começar uma sequência"\n'
  '                        1 -> "Sequência de 1 dia lendo"\n'
  '                        else -> "Sequência de ${state.profile.currentStreak} dias lendo"\n'
  '                    },',
  '                Text(\n'
  '                    text = when (sequenciaAtual) {\n'
  '                        0 -> stringResource(\n'
  '                            MR.strings.ink_perfil_sequencia_zero,\n'
  '                        )\n'
  '                        1 -> stringResource(\n'
  '                            MR.strings.ink_perfil_sequencia_um,\n'
  '                        )\n'
  '                        else -> stringResource(\n'
  '                            MR.strings.ink_perfil_sequencia_dias,\n'
  '                            sequenciaAtual,\n'
  '                        )\n'
  '                    },'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '        Text(\n'
  '            text = "${formatarNumeroInkverse(capitulosLidos)} capítulos lidos · " +\n'
  '                "faltam ${formatarNumeroInkverse(faltam)} para o nível ${nivel + 1}",',
  '        Text(\n'
  '            text = stringResource(\n'
  '                MR.strings.ink_perfil_nivel_detalhe,\n'
  '                formatarNumeroInkverse(capitulosLidos),\n'
  '                formatarNumeroInkverse(episodiosAssistidos),\n'
  '                formatarNumeroInkverse(faltam),\n'
  '                nivel + 1,\n'
  '            ),'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '        CalendarioLeitura(state.profile.readingDays)',
  '        CalendarioLeitura(diasAtivos)'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '                val texto = "Meu universo no INKVERSE: nível $nivel ($tituloNivel), " +\n'
  '                    "${formatarNumeroInkverse(capitulosLidos)} capítulos lidos, " +\n'
  '                    "${state.overview.libraryMangaCount} obras na biblioteca e " +\n'
  '                    "sequência de ${state.profile.currentStreak} dias lendo."\n'
  '                compartilharProgressoInkverse(\n'
  '                    context = context,\n'
  '                    nome = nomeLeitor,\n'
  '                    nivel = nivel,\n'
  '                    tituloNivel = tituloNivel,\n'
  '                    capitulosLidos = capitulosLidos,\n'
  '                    sequenciaDias = state.profile.currentStreak,',
  '                val texto = textoCompartilharPerfil(\n'
  '                    nivel = nivel,\n'
  '                    tituloNivel = tituloNivel,\n'
  '                    capitulosLidos = capitulosLidos,\n'
  '                    episodiosAssistidos = episodiosAssistidos,\n'
  '                    obrasBiblioteca =\n'
  '                    state.overview.libraryMangaCount,\n'
  '                    animesBiblioteca = state.anime\n'
  '                        ?.biblioteca\n'
  '                        ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                        ?.toInt() ?: 0,\n'
  '                    sequenciaDias = sequenciaAtual,\n'
  '                )\n'
  '                compartilharProgressoInkverse(\n'
  '                    context = context,\n'
  '                    nome = nomeLeitor,\n'
  '                    nivel = nivel,\n'
  '                    tituloNivel = tituloNivel,\n'
  '                    capitulosLidos = capitulosLidos,\n'
  '                    episodiosAssistidos = episodiosAssistidos,\n'
  '                    sequenciaDias = sequenciaAtual,'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  'internal data class ConquistaInkverse(',
  '@Composable\n'
  'private fun textoCompartilharPerfil(\n'
  '    nivel: Int,\n'
  '    tituloNivel: String,\n'
  '    capitulosLidos: Int,\n'
  '    episodiosAssistidos: Int,\n'
  '    obrasBiblioteca: Int,\n'
  '    animesBiblioteca: Int,\n'
  '    sequenciaDias: Int,\n'
  '): String {\n'
  '    return stringResource(\n'
  '        MR.strings.ink_perfil_compartilhar_texto,\n'
  '        nivel,\n'
  '        tituloNivel,\n'
  '        formatarNumeroInkverse(capitulosLidos),\n'
  '        formatarNumeroInkverse(episodiosAssistidos),\n'
  '        obrasBiblioteca,\n'
  '        animesBiblioteca,\n'
  '        sequenciaDias,\n'
  '    )\n'
  '}\n'
  '\n'
  'internal data class ConquistaInkverse('),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  'private fun compartilharProgressoInkverse(\n'
  '    context: Context,\n'
  '    nome: String,\n'
  '    nivel: Int,\n'
  '    tituloNivel: String,\n'
  '    capitulosLidos: Int,\n'
  '    sequenciaDias: Int,',
  'private fun compartilharProgressoInkverse(\n'
  '    context: Context,\n'
  '    nome: String,\n'
  '    nivel: Int,\n'
  '    tituloNivel: String,\n'
  '    capitulosLidos: Int,\n'
  '    episodiosAssistidos: Int,\n'
  '    sequenciaDias: Int,'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '            capitulosLidos = capitulosLidos,\n'
  '            sequenciaDias = sequenciaDias,\n'
  '            conquistasDesbloqueadas = conquistasDesbloqueadas,',
  '            capitulosLidos = capitulosLidos,\n'
  '            episodiosAssistidos = episodiosAssistidos,\n'
  '            sequenciaDias = sequenciaDias,\n'
  '            conquistasDesbloqueadas = conquistasDesbloqueadas,'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  'private fun gerarImagemProgressoInkverse(\n'
  '    context: Context,\n'
  '    nome: String,\n'
  '    nivel: Int,\n'
  '    tituloNivel: String,\n'
  '    capitulosLidos: Int,\n'
  '    sequenciaDias: Int,',
  'private fun gerarImagemProgressoInkverse(\n'
  '    context: Context,\n'
  '    nome: String,\n'
  '    nivel: Int,\n'
  '    tituloNivel: String,\n'
  '    capitulosLidos: Int,\n'
  '    episodiosAssistidos: Int,\n'
  '    sequenciaDias: Int,'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '    // Tres numeros: capitulos, sequencia e conquistas.\n'
  '    val numeros = listOf(\n'
  '        formatarNumeroInkverse(capitulosLidos) to "capítulos lidos",\n'
  '        sequenciaDias.toString() to if (sequenciaDias == 1) "dia seguido" else "dias '
  'seguidos",\n'
  '        "$conquistasDesbloqueadas de $totalConquistas" to "conquistas",\n'
  '    )\n'
  '    numeros.forEachIndexed { indice, (valor, rotulo) ->\n'
  '        val x = 270f + indice * 270f\n'
  '        canvas.drawText(valor, x, 786f, pincel(0xFFFFFFFF.toInt(), 62f, negrito = true))\n'
  '        canvas.drawText(rotulo, x, 836f, pincel(0xFF9AA3B8.toInt(), 34f))\n'
  '    }',
  '    // Quatro numeros: capitulos, episodios, sequencia e\n'
  '    // conquistas (pacote 206: o anime entra na imagem).\n'
  '    val numeros = listOf(\n'
  '        formatarNumeroInkverse(capitulosLidos) to "capítulos lidos",\n'
  '        formatarNumeroInkverse(episodiosAssistidos) to\n'
  '            "episódios assistidos",\n'
  '        sequenciaDias.toString() to if (sequenciaDias == 1) {\n'
  '            "dia seguido"\n'
  '        } else {\n'
  '            "dias seguidos"\n'
  '        },\n'
  '        "$conquistasDesbloqueadas de $totalConquistas" to "conquistas",\n'
  '    )\n'
  '    numeros.forEachIndexed { indice, (valor, rotulo) ->\n'
  '        val x = 192f + indice * 232f\n'
  '        canvas.drawText(\n'
  '            valor,\n'
  '            x,\n'
  '            786f,\n'
  '            pincel(0xFFFFFFFF.toInt(), 54f, negrito = true),\n'
  '        )\n'
  '        canvas.drawText(\n'
  '            rotulo,\n'
  '            x,\n'
  '            836f,\n'
  '            pincel(0xFF9AA3B8.toInt(), 30f),\n'
  '        )\n'
  '    }'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '    canvas.drawText(\n'
  '        "Faltam ${formatarNumeroInkverse(faltam)} capítulos para o nível ${nivel + 1}",',
  '    canvas.drawText(\n'
  '        "Faltam ${formatarNumeroInkverse(faltam)} capítulos " +\n'
  '            "ou episódios para o nível ${nivel + 1}",'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '        "meu universo de leitura",',
  '        "meu universo de leitura e anime",'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '    val capitulosLidos = state.chapters.readChapterCount\n'
  '    val horasLidas =\n'
  '        (state.overview.totalReadDuration / 3_600_000L).toInt()\n'
  '    return listOf(',
  '    val capitulosLidos = state.chapters.readChapterCount\n'
  '    // INKVERSE pacote 206: conquistas somam o anime.\n'
  '    // Tempo assistido ja vem com teto de 6h por episodio\n'
  '    // (pacotes 169/189), sequencia junta dias de leitura\n'
  '    // e dias assistindo, e entram conquistas de\n'
  '    // episodios, animes concluidos e colecao de animes.\n'
  '    val anime = state.anime\n'
  '    val episodiosAssistidos = anime\n'
  '        ?.episodiosAssistidos\n'
  '        ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '        ?.toInt() ?: 0\n'
  '    val horasTotais = (\n'
  '        (state.overview.totalReadDuration +\n'
  '            (anime?.tempoAssistidoMs ?: 0L)) / 3_600_000L\n'
  '        ).toInt()\n'
  '    val melhorSequencia = sequenciasInkverse(\n'
  '        state.profile.readingDays +\n'
  '            anime?.diasAssistidos.orEmpty(),\n'
  '    ).second\n'
  '    return listOf('),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '        ConquistaInkverse(\n'
  '            "Semana perfeita",\n'
  '            "Leia 7 dias seguidos",\n'
  '            state.profile.bestStreak,\n'
  '            7,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Mês de Tinta",\n'
  '            "Leia 30 dias seguidos",\n'
  '            state.profile.bestStreak,\n'
  '            30,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Cem Dias de Tinta",\n'
  '            "Leia 100 dias seguidos",\n'
  '            state.profile.bestStreak,\n'
  '            100,\n'
  '        ),\n'
  '        ConquistaInkverse("Tempo de tinta", "Some 10 horas de leitura", horasLidas, 10),\n'
  '        ConquistaInkverse("Cem Horas de Tinta", "Some 100 horas de leitura", horasLidas, 100),\n'
  '        ConquistaInkverse("Eternidade em Tinta", "Some 500 horas de leitura", horasLidas, '
  '500),\n'
  '    )',
  '        ConquistaInkverse(\n'
  '            "Semana perfeita",\n'
  '            "Leia ou assista 7 dias seguidos",\n'
  '            melhorSequencia,\n'
  '            7,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Mês de Tinta",\n'
  '            "Leia ou assista 30 dias seguidos",\n'
  '            melhorSequencia,\n'
  '            30,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Cem Dias de Tinta",\n'
  '            "Leia ou assista 100 dias seguidos",\n'
  '            melhorSequencia,\n'
  '            100,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Tempo de tinta",\n'
  '            "Some 10 horas lendo e assistindo",\n'
  '            horasTotais,\n'
  '            10,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Cem Horas de Tinta",\n'
  '            "Some 100 horas lendo e assistindo",\n'
  '            horasTotais,\n'
  '            100,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Eternidade em Tinta",\n'
  '            "Some 500 horas lendo e assistindo",\n'
  '            horasTotais,\n'
  '            500,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Primeiro episódio",\n'
  '            "Assista o primeiro episódio",\n'
  '            episodiosAssistidos,\n'
  '            1,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Maratona de Anime",\n'
  '            "Assista 100 episódios",\n'
  '            episodiosAssistidos,\n'
  '            100,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Mil Episódios",\n'
  '            "Assista 1.000 episódios",\n'
  '            episodiosAssistidos,\n'
  '            1_000,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Cinco Mil Episódios",\n'
  '            "Assista 5.000 episódios",\n'
  '            episodiosAssistidos,\n'
  '            5_000,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Anime concluído",\n'
  '            "Conclua um anime da biblioteca",\n'
  '            anime?.concluidos\n'
  '                ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                ?.toInt() ?: 0,\n'
  '            1,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Finalizador de Animes",\n'
  '            "Conclua 10 animes da biblioteca",\n'
  '            anime?.concluidos\n'
  '                ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                ?.toInt() ?: 0,\n'
  '            10,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Colecionador de Animes",\n'
  '            "Tenha 100 animes na biblioteca",\n'
  '            anime?.biblioteca\n'
  '                ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                ?.toInt() ?: 0,\n'
  '            100,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Universo de Animes",\n'
  '            "Tenha 1.000 animes na biblioteca",\n'
  '            anime?.biblioteca\n'
  '                ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                ?.toInt() ?: 0,\n'
  '            1_000,\n'
  '        ),\n'
  '        ConquistaInkverse(\n'
  '            "Galáxia de Animes",\n'
  '            "Tenha 10.000 animes na biblioteca",\n'
  '            anime?.biblioteca\n'
  '                ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                ?.toInt() ?: 0,\n'
  '            10_000,\n'
  '        ),\n'
  '    )'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt',
  '    if (data.fontesMaisAssistidas.isNotEmpty()) {',
  '    // INKVERSE pacote 206: bloco de trackers e de\n'
  '    // atualizacao automatica do anime, igual aos blocos\n'
  '    // do manga (monitorados/usados e na atualizacao\n'
  '    // global). Sem nota media: o vinculo de anime nao\n'
  '    // guarda nota, entao nada e inventado.\n'
  '    item {\n'
  '        SectionCard(MR.strings.label_tracker_section) {\n'
  '            Row {\n'
  '                StatsItem(\n'
  '                    formatarNumeroLongoInkverse(\n'
  '                        data.animesVinculadosTracker,\n'
  '                    ),\n'
  '                    stringResource(\n'
  '                        MR.strings.ink_stats_anime_monitorados,\n'
  '                    ),\n'
  '                )\n'
  '                StatsItem(\n'
  '                    formatarNumeroLongoInkverse(\n'
  '                        data.servicosTracker,\n'
  '                    ),\n'
  '                    stringResource(\n'
  '                        MR.strings.ink_stats_anime_servicos,\n'
  '                    ),\n'
  '                )\n'
  '            }\n'
  '        }\n'
  '    }\n'
  '    item {\n'
  '        SectionCard {\n'
  '            Text(\n'
  '                text = stringResource(\n'
  '                    MR.strings\n'
  '                        .ink_stats_anime_atualizacao_automatica,\n'
  '                ),\n'
  '                style = MaterialTheme.typography.titleSmall,\n'
  '                fontWeight = FontWeight.Bold,\n'
  '            )\n'
  '            Spacer(Modifier.height(12.dp))\n'
  '            Row {\n'
  '                StatsItem(\n'
  '                    formatarNumeroLongoInkverse(\n'
  '                        data.animesNaAtualizacaoAutomatica,\n'
  '                    ),\n'
  '                    stringResource(\n'
  '                        MR.strings\n'
  '                            .ink_stats_anime_na_atualizacao,\n'
  '                    ),\n'
  '                )\n'
  '                StatsItem(\n'
  '                    if (data.atualizacaoAutomaticaLigada) {\n'
  '                        stringResource(\n'
  '                            MR.strings\n'
  '                                .ink_stats_anime_atualizacao_ligada,\n'
  '                            data\n'
  '                                .atualizacaoAutomaticaIntervaloHoras,\n'
  '                        )\n'
  '                    } else {\n'
  '                        stringResource(\n'
  '                            MR.strings\n'
  '                                .ink_stats_anime_atualizacao_desligada,\n'
  '                        )\n'
  '                    },\n'
  '                    stringResource(\n'
  '                        MR.strings\n'
  '                            .ink_stats_anime_atualizacao_automatica,\n'
  '                    ),\n'
  '                )\n'
  '                StatsItem(\n'
  '                    formatarNumeroInkverse(\n'
  '                        data.atualizacaoAutomaticaLimite,\n'
  '                    ),\n'
  '                    stringResource(\n'
  '                        MR.strings\n'
  '                            .ink_stats_anime_atualizacao_limite,\n'
  '                    ),\n'
  '                )\n'
  '            }\n'
  '        }\n'
  '    }\n'
  '    if (data.fontesMaisAssistidas.isNotEmpty()) {'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/RetrospectivaInkverse.kt',
  '    val (nivel, tituloNivel) = nivelRetrospectiva(\n'
  '        state.chapters.readChapterCount,\n'
  '    )',
  '    // INKVERSE pacote 206: mesmo nivel do perfil,\n'
  '    // somando capitulos e episodios, sem rebaixar.\n'
  '    val nivelAtual = nivelInkverse(\n'
  '        state.chapters.readChapterCount +\n'
  '            (state.anime?.episodiosAssistidos\n'
  '                ?.coerceAtMost(Int.MAX_VALUE.toLong())\n'
  '                ?.toInt() ?: 0),\n'
  '    )\n'
  '    val nivel = nivelAtual.nivel\n'
  '    val tituloNivel = nivelAtual.titulo'),
 ('app/src/main/java/eu/kanade/presentation/more/stats/RetrospectivaInkverse.kt',
  '// Mesma curva e mesmos titulos do perfil Seu universo.\n'
  'private fun nivelRetrospectiva(capitulosLidos: Int): Pair<Int, String> {\n'
  '    fun capitulosParaNivel(n: Int): Int {\n'
  '        val anterior = n - 1\n'
  '        return 8 * anterior * anterior + 20 * anterior\n'
  '    }\n'
  '    var nivel = 1\n'
  '    while (capitulosLidos >= capitulosParaNivel(nivel + 1)) {\n'
  '        nivel++\n'
  '    }\n'
  '    val titulo = when {\n'
  '        nivel >= 50 -> "Lenda da Tinta"\n'
  '        nivel >= 40 -> "Mestre do Universo"\n'
  '        nivel >= 30 -> "Devorador de Capítulos"\n'
  '        nivel >= 20 -> "Leitor Voraz"\n'
  '        nivel >= 12 -> "Explorador de Mundos"\n'
  '        nivel >= 5 -> "Aprendiz de Tinta"\n'
  '        else -> "Primeiros Passos"\n'
  '    }\n'
  '    return nivel to titulo\n'
  '}\n'
  '\n',
  '// INKVERSE pacote 206: o nivel vem da funcao unica do\n'
  '// perfil (nivelInkverse), somando capitulos e episodios.\n'),
 ('i18n/src/commonMain/moko-resources/base/strings.xml',
  '    <string name="ink_stats_duracoes_limitadas">%1$s episodes had an absurd imported duration '
  'and were capped at 6h in this total.</string>\n',
  '    <string name="ink_stats_duracoes_limitadas">%1$s episodes had an absurd imported duration '
  'and were capped at 6h in this total.</string>\n'
  '    <string name="ink_perfil_sequencia_zero">Read or watch today to start a streak</string>\n'
  '    <string name="ink_perfil_sequencia_um">1-day streak reading and watching</string>\n'
  '    <string name="ink_perfil_sequencia_dias">%1$d-day streak reading and watching</string>\n'
  '    <string name="ink_perfil_nivel_detalhe">%1$s chapters read · %2$s episodes watched · %3$s '
  'to level %4$d</string>\n'
  '    <string name="ink_perfil_compartilhar_texto">My INKVERSE universe: level %1$d (%2$s), %3$s '
  'chapters read, %4$s episodes watched, %5$d works and %6$d anime in the library and a %7$d-day '
  'streak reading and watching.</string>\n'
  '    <string name="ink_stats_anime_monitorados">Tracked anime</string>\n'
  '    <string name="ink_stats_anime_servicos">Services used</string>\n'
  '    <string name="ink_stats_anime_atualizacao_automatica">Automatic update</string>\n'
  '    <string name="ink_stats_anime_na_atualizacao">In automatic update</string>\n'
  '    <string name="ink_stats_anime_atualizacao_ligada">On · every %1$d h</string>\n'
  '    <string name="ink_stats_anime_atualizacao_desligada">Off</string>\n'
  '    <string name="ink_stats_anime_atualizacao_limite">Limit per round</string>\n'),
 ('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml',
  '    <string name="ink_stats_duracoes_limitadas">%1$s episódios tinham duração absurda importada '
  'e foram limitados a 6h nesta conta.</string>\n',
  '    <string name="ink_stats_duracoes_limitadas">%1$s episódios tinham duração absurda importada '
  'e foram limitados a 6h nesta conta.</string>\n'
  '    <string name="ink_perfil_sequencia_zero">Leia ou assista hoje para começar uma '
  'sequência</string>\n'
  '    <string name="ink_perfil_sequencia_um">Sequência de 1 dia lendo e assistindo</string>\n'
  '    <string name="ink_perfil_sequencia_dias">Sequência de %1$d dias lendo e '
  'assistindo</string>\n'
  '    <string name="ink_perfil_nivel_detalhe">%1$s capítulos lidos · %2$s episódios assistidos · '
  'faltam %3$s para o nível %4$d</string>\n'
  '    <string name="ink_perfil_compartilhar_texto">Meu universo no INKVERSE: nível %1$d (%2$s), '
  '%3$s capítulos lidos, %4$s episódios assistidos, %5$d obras e %6$d animes na biblioteca e '
  'sequência de %7$d dias lendo e assistindo.</string>\n'
  '    <string name="ink_stats_anime_monitorados">Animes monitorados</string>\n'
  '    <string name="ink_stats_anime_servicos">Serviços usados</string>\n'
  '    <string name="ink_stats_anime_atualizacao_automatica">Atualização automática</string>\n'
  '    <string name="ink_stats_anime_na_atualizacao">Na atualização automática</string>\n'
  '    <string name="ink_stats_anime_atualizacao_ligada">Ligada · a cada %1$d h</string>\n'
  '    <string name="ink_stats_anime_atualizacao_desligada">Desligada</string>\n'
  '    <string name="ink_stats_anime_atualizacao_limite">Limite por rodada</string>\n'),
 ('i18n/src/commonMain/moko-resources/pt/strings.xml',
  '    <string name="ink_stats_duracoes_limitadas">%1$s episódios tinham duração absurda importada '
  'e foram limitados a 6h nesta conta.</string>\n',
  '    <string name="ink_stats_duracoes_limitadas">%1$s episódios tinham duração absurda importada '
  'e foram limitados a 6h nesta conta.</string>\n'
  '    <string name="ink_perfil_sequencia_zero">Leia ou assista hoje para começar uma '
  'sequência</string>\n'
  '    <string name="ink_perfil_sequencia_um">Sequência de 1 dia lendo e assistindo</string>\n'
  '    <string name="ink_perfil_sequencia_dias">Sequência de %1$d dias lendo e '
  'assistindo</string>\n'
  '    <string name="ink_perfil_nivel_detalhe">%1$s capítulos lidos · %2$s episódios assistidos · '
  'faltam %3$s para o nível %4$d</string>\n'
  '    <string name="ink_perfil_compartilhar_texto">Meu universo no INKVERSE: nível %1$d (%2$s), '
  '%3$s capítulos lidos, %4$s episódios assistidos, %5$d obras e %6$d animes na biblioteca e '
  'sequência de %7$d dias lendo e assistindo.</string>\n'
  '    <string name="ink_stats_anime_monitorados">Animes monitorados</string>\n'
  '    <string name="ink_stats_anime_servicos">Serviços usados</string>\n'
  '    <string name="ink_stats_anime_atualizacao_automatica">Atualização automática</string>\n'
  '    <string name="ink_stats_anime_na_atualizacao">Na atualização automática</string>\n'
  '    <string name="ink_stats_anime_atualizacao_ligada">Ligada · a cada %1$d h</string>\n'
  '    <string name="ink_stats_anime_atualizacao_desligada">Desligada</string>\n'
  '    <string name="ink_stats_anime_atualizacao_limite">Limite por rodada</string>\n')]

NOVIDADE_PT = "- Seu universo agora conta o anime junto: o nível soma capítulos lidos e episódios assistidos (sem nunca cair), a sequência e o calendário juntam os dias que você leu e os dias que assistiu, entraram conquistas de episódios e de animes concluídos, e compartilhar mostra os episódios também. Nas Estatísticas de animes entraram o bloco de monitoramento (quantos animes vinculados e em quantos serviços) e o da atualização automática (quantos animes entram, de quantas em quantas horas e o limite por rodada), igual aos mangás.\n"
NOVIDADE_EN = "- Your universe now counts anime too: the level adds chapters read and episodes watched (it never goes down), the streak and calendar join the days you read and the days you watched, new achievements cover episodes and completed anime, and sharing shows episodes too. Anime statistics gained the tracking block (how many anime are linked and in how many services) and the automatic update block (how many anime are included, how often and the limit per round), just like manga.\n"
SECAO_CHANGELOG = """
## INKVERSE pacote 206 — paridade mangá x anime (leva 14)

- Estatísticas/perfil contando anime: o Seu universo soma
  capítulos lidos e episódios assistidos na mesma curva de
  nível (função única nivelInkverse, reusada pela
  retrospectiva no lugar da cópia dela; só soma, então o
  nível nunca cai — com 12.707 capítulos ele segue no
  nível 39 e os episódios só aproximam do próximo).
- Sequência atual/melhor e calendário de 28 dias juntam
  dias de leitura e dias assistindo (consulta nova
  getAnimeWatchedDays, dia distinto no banco no fuso
  atual), sem contar o mesmo dia duas vezes.
- Conquistas: tempo e sequência somados (tempo assistido
  com o teto de 6h por episódio dos pacotes 169/189) e
  conquistas novas de episódios (1/100/1.000/5.000),
  animes concluídos (1/10) e coleção de animes
  (100/1.000/10.000).
- Compartilhar progresso: texto e imagem com episódios
  assistidos, animes na biblioteca e sequência somada.
- Aba Animes das Estatísticas ganha bloco de trackers
  (animes monitorados e serviços usados, só contagem das
  chaves de vínculo, sem token e sem nota inventada) e
  bloco de atualização automática (animes na rodada pelo
  escopo escolhido, ligada a cada quantas horas e limite
  por rodada), igual aos blocos do mangá. 12 textos novos
  nos três idiomas; NOVIDADES pt/en anotado. Sem
  migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 205" not in texto_changelog:
        print(
            "Pacote 206 aguardando: o pacote 205 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 205."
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
                "Pacote 206 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1
        arquivos[caminho] = texto.replace(antigo, novo, 1)

    if "## INKVERSE pacote 206" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 206 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 206 abortado: NOVIDADES sem ancora en.")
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
        "Pacote 206 aplicado: estatisticas/perfil contando "
        "anime (nivel, sequencia, calendario, conquistas e "
        "compartilhar somando episodios sem rebaixar o "
        "nivel, blocos de trackers e de atualizacao "
        "automatica no anime)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
