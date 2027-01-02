package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.ViewModel
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.components.TabContent
import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.BuscaUnificadaRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Newspaper
import mihon.icons.materialsymbols.rounded.TravelExplore
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

/*
 * INKVERSE - Fontes de anime na aba Navegar (fase 2a, refinamento visual).
 *
 * Em Navegar -> Animes, a aba Fontes mostra as extensões de anime
 * instaladas com ícone e nome de verdade (como nas fontes de mangá)
 * e a aba Extensões lista o catálogo dos repositórios CADASTRADOS
 * pelo usuário, agrupado por idioma, com ícone, selo do repositório
 * e botão de baixar. A navegação dentro da fonte (buscar anime,
 * episódios, vídeos) entra na fase 2b. As extensões são de
 * terceiros; o INKVERSE não hospeda nem distribui nenhum conteúdo.
 */
// INKVERSE pacote 271, correcao 274: resultado
// da leitura de uma loja do catalogo, pra ler
// todas em paralelo e juntar na ordem de
// cadastro. A criacao tinha sido pulada porque
// a guarda colidiu com o uso.
private data class LeituraLoja(
    val repositorio: RepositorioAnime,
    val oculta: Boolean,
    val meta: MetaRepositorio,
    val extensoes: List<ExtensaoAnime>,
    val falha: String?,
)

// INKVERSE pacote 349: falha ao instalar extensao
// de anime com a extensao guardada, pro dialogo
// com motivo inteiro e tentar de novo da mesma
// loja, igual ao manga.
data class ErroInstalacaoExtensaoAnime(
    val extensao: ExtensaoAnime,
    val mensagem: String,
)

/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
class AnimeCatalogoState {
    var carregando by mutableStateOf(true)
    var erro by mutableStateOf<String?>(null)
    var erroInstalacao by
        mutableStateOf<ErroInstalacaoExtensaoAnime?>(null)
    var extensoes by mutableStateOf<List<ExtensaoAnime>>(emptyList())
    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())

    // INKVERSE pacote 363: codigo da versao de
    // cada extensao instalada e hora da ultima
    // leitura boa do catalogo das lojas.
    var instaladasCodigos by
        mutableStateOf<Map<String, Int>>(emptyMap())
    var ultimaLeituraCatalogo = 0L
    var assinaturasPorPacote by mutableStateOf<Map<String, List<String>>>(emptyMap())

    // Busca no topo igual ao manga: null = fechada.
    var busca by mutableStateOf<String?>(null)
    var buscaFontes by mutableStateOf<String?>(null)

    // INKVERSE (auditoria 62): busca da aba Migrar.
    var buscaMigrar by mutableStateOf<String?>(null)

    // INKVERSE pacote 310: busca do anime dentro
    // da fonte escolhida no Migrar, no estado
    // segurado, nao em remember local.
    val buscaAnimeMigrar = mutableStateOf("")

    // INKVERSE pacote 190: filtro de idiomas das
    // extensoes de anime igual ao AniZen: um interruptor
    // por idioma que existe nas lojas dele, escolha
    // salva no aparelho. Padrao de quem nunca mexeu:
    // Multiplos, English, Portugues e Portugues
    // (Brasil) ligados, como a escolha dele.
    var idiomasAtivos by mutableStateOf<Set<String>>(
        setOf("all", "en", "pt", "pt-BR"),
    )

    // INKVERSE pacote 176: nasce mostrando todas; a tela
    // sincroniza com Configuracoes -> Navegar ao abrir.
    var mostrarAdultas by mutableStateOf(true)
    var soAdultasFontes by mutableStateOf(false)
    var baixando by mutableStateOf<Set<String>>(emptySet())
    var repositorios by mutableStateOf<List<RepositorioAnime>>(emptyList())
    var metas by mutableStateOf<Map<String, MetaRepositorio>>(emptyMap())
    var contagens by mutableStateOf<Map<String, Int>>(emptyMap())
    var ocultos by mutableStateOf<Set<String>>(emptySet())

    // INKVERSE pacote 249: lojas que falharam ao ler
    // na ultima atualizacao do catalogo.
    var lojasComFalha by mutableStateOf(0)

    // INKVERSE pacote 250: extensoes nao instaladas
    // de loja oculta, fora da lista por escolha dele.
    // A tela avisa quantas sao, com botao Mostrar.
    var escondidasLojaOculta by mutableStateOf(0)

    // INKVERSE pacote 263: catalogo de loja oculta
    // guardado a parte, so pra busca explicita achar.
    // Sem busca, fora da lista como no pacote 249.
    var extensoesLojaOculta by mutableStateOf<List<ExtensaoAnime>>(
        emptyList(),
    )

    // INKVERSE pacote 296: catalogo inteiro por
    // pacote, antes de juntar mesmo nome e
    // idioma numa linha so. A busca explicita
    // usa ele, pra copia nao instalada de
    // outra loja nao sumir atras da instalada.
    var extensoesBusca by mutableStateOf<List<ExtensaoAnime>>(
        emptyList(),
    )
    var fixadas by mutableStateOf<Set<String>>(emptySet())
    var ultimaFonteId by mutableStateOf<Long?>(null)
    var fontesDesativadas by mutableStateOf<Set<String>>(emptySet())
    var mostrarFiltroFontes by mutableStateOf(false)
    var mostrarFiltroExtensoes by mutableStateOf(false)

    // INKVERSE pacote 98: titulo vindo dos animes da
    // temporada; a busca global abre com ele e ja
    // busca nas fontes instaladas.
    var termoBuscaGlobalPendente by mutableStateOf<String?>(null)

    // INKVERSE (auditoria 40): feed de buscas salvas.
    var mostrarFeed by mutableStateOf(false)

    // INKVERSE fase 2b: fontes de anime carregadas de verdade.
    var fontesCarregadas by mutableStateOf<List<FonteAnimeCarregada>>(emptyList())
    var errosFontes by mutableStateOf<List<ErroExtensaoAnime>>(emptyList())
    var carregandoFontes by mutableStateOf(false)
    var mostrarRepositorios by mutableStateOf(false)

    // INKVERSE pacote 199: atualizando sem apagar a
    // lista (pull-to-refresh igual ao manga),
    // contagem de atualizacoes pendentes pro selo da
    // aba e fila do Atualizar tudo (uma por vez,
    // porque cada atualizacao abre o instalador do
    // Android e a pessoa confirma nele).
    var atualizandoCatalogo by mutableStateOf(false)
    var contagemAtualizacoesExtensoes by mutableStateOf(0)
    var filaAtualizacaoExtensoes by
        mutableStateOf<List<ExtensaoAnime>>(emptyList())
    var adicionandoRepositorio by mutableStateOf(false)
    var mensagemRepositorio by mutableStateOf<String?>(null)
    var iniciou = false

    // INKVERSE (auditoria 51): evita conferir as instaladas
    // duas vezes ao mesmo tempo (voltar do instalador dispara
    // o aviso do Android e o retorno pra tela juntos).
    var recarregandoInstaladas = false

    fun atualizar(context: Context, escopo: CoroutineScope) {
        iniciou = true
        atualizandoCatalogo = true
        carregando = extensoes.isEmpty()
        erro = null
        repositorios = carregarRepositorios(context)
        fixadas = carregarFixadas(context)
        ultimaFonteId = AnimeFontes.ultimaFonte(context)
        fontesDesativadas = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getStringSet("fontes_desativadas", emptySet())
            .orEmpty()
            .toSet()
        ocultos = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getStringSet("repositorios_ocultos", emptySet())
            .orEmpty()
            .toSet()
        // Escolha salva do filtro de idiomas; sem nada
        // salvo, fica o padrao (nunca reseta a dele).
        idiomasAtivos = context
            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getStringSet("idiomas_extensoes_ativos", null)
            ?.toSet()
            ?: setOf("all", "en", "pt", "pt-BR")
        val cadastrados = repositorios
        val escondidos = ocultos
        // Fase 2b: instancia as fontes das extensoes instaladas.
        carregandoFontes = true
        escopo.launch {
            AnimeFontes.carregar(context, forcar = true)
            fontesCarregadas = AnimeFontes.fontes
            errosFontes = AnimeFontes.erros
            carregandoFontes = false
        }
        escopo.launch {
            val falhas = mutableListOf<String>()
            val contagem = mutableMapOf<String, Int>()
            val metasLidas = mutableMapOf<String, MetaRepositorio>()
            var falhasOcultas = 0
            // INKVERSE pacote 271: lojas lidas em
            // paralelo, nao uma esperando a outra; o
            // resultado e o mesmo, na mesma ordem de
            // cadastro. Loja oculta tambem e lida, numa
            // lista separada (pacote 249): nao mostra o
            // catalogo na lista, mas vale pras ja
            // instaladas dela.
            val leituras = withContext(Dispatchers.IO) {
                cadastrados.map { repositorio ->
                    async {
                        val oculta =
                            repositorio.indiceUrl in escondidos
                        try {
                            val resultado =
                                lerIndiceRepositorio(repositorio)
                            val meta = resultado.meta
                                ?: lerMetaRepositorio(repositorio)
                            LeituraLoja(
                                repositorio = repositorio,
                                oculta = oculta,
                                meta = meta,
                                extensoes = resultado.extensoes,
                                falha = null,
                            )
                        } catch (e: Exception) {
                            LeituraLoja(
                                repositorio = repositorio,
                                oculta = oculta,
                                meta = lerMetaRepositorio(
                                    repositorio,
                                ),
                                extensoes = emptyList(),
                                falha = motivoErroLeitura(e),
                            )
                        }
                    }
                }.awaitAll()
            }
            val todas = mutableListOf<ExtensaoAnime>()
            val listaOcultas = mutableListOf<ExtensaoAnime>()
            for (leitura in leituras) {
                metasLidas[leitura.repositorio.indiceUrl] =
                    leitura.meta
                if (leitura.falha == null) {
                    contagem[leitura.repositorio.indiceUrl] =
                        leitura.extensoes.size
                    if (leitura.oculta) {
                        listaOcultas += leitura.extensoes
                    } else {
                        todas += leitura.extensoes
                    }
                } else if (leitura.oculta) {
                    falhasOcultas++
                } else {
                    falhas += leitura.meta.nome +
                        " (" + leitura.falha + ")"
                }
            }
            metas = metasLidas
            contagens = contagem
            lojasComFalha = falhas.size + falhasOcultas
            // INKVERSE pacote 271: uma passada so do
            // PackageManager pras instaladas e pras
            // assinaturas.
            val (instaladasLidas, assinaturasLidas, codigosLidos) =
                withContext(Dispatchers.IO) {
                    instaladasEAssinaturasAnime(context)
                }
            instaladas = instaladasLidas
            assinaturasPorPacote = assinaturasLidas
            instaladasCodigos = codigosLidos
            // A mesma extensão pode estar em mais de um repositório.
            // Se ela ja esta instalada, a versao oferecida e a da
            // loja com a MESMA assinatura da instalada (senao o
            // Android recusa a atualizacao por conflito de pacote);
            // versao maior so em outra loja vira aviso, nao download
            // quebrado. Sem instalada, fica a de maior versao.
            fun maiorVersao(versoes: List<ExtensaoAnime>): ExtensaoAnime {
                return versoes.maxWithOrNull { x, y ->
                    val porVersao = compararVersoes(x.versao, y.versao)
                    if (porVersao != 0) porVersao else x.codigo.compareTo(y.codigo)
                } ?: versoes.first()
            }
            val porPacote = todas
                .groupBy { it.pacote }
                .values
                .map { versoes ->
                    val pacote = versoes.first().pacote
                    val assinaturas = assinaturasLidas[pacote].orEmpty()
                    val mesmaAssinatura = versoes.filter {
                        it.assinaturaRepositorio != null &&
                            it.assinaturaRepositorio in assinaturas
                    }
                    val escolhida = if (mesmaAssinatura.isNotEmpty()) {
                        maiorVersao(mesmaAssinatura)
                    } else {
                        maiorVersao(versoes)
                    }
                    val conflito = pacote in instaladasLidas &&
                        escolhida.assinaturaRepositorio != null &&
                        escolhida.assinaturaRepositorio !in assinaturas
                    escolhida.copy(conflitoAssinatura = conflito)
                }
            // Repositorios diferentes as vezes publicam a MESMA
            // extensao com pacotes diferentes (ex.: 4KHDHub no SB
            // e no Yu): na lista ela aparece uma vez so, a de
            // maior versao. Se uma delas ja esta instalada, fica
            // a instalada, pra atualizacao continuar no mesmo
            // pacote e nao instalar outra copia do lado.
            val catalogoVisivel = porPacote
                .groupBy { it.nome.trim().lowercase() + "|" + it.idioma }
                .values
                .flatMap { iguais ->
                    // INKVERSE pacote 249: instalada nunca
                    // e descartada aqui. Duas instaladas
                    // com mesmo nome e idioma, de pacotes
                    // diferentes, ficam as duas; descartar
                    // uma fazia ela ganhar o selo "Sem
                    // repositorio" estando na loja.
                    val instaladasDoGrupo = iguais.filter {
                        it.pacote in instaladasLidas
                    }
                    instaladasDoGrupo.ifEmpty {
                        listOf(maiorVersao(iguais))
                    }
                }
                .sortedWith(
                    compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                        .thenBy { it.nome.lowercase() },
                )
            // INKVERSE pacote 249: instalada de loja
            // oculta entra no catalogo (selo fora e
            // atualizacao de volta); o resto do catalogo
            // da loja oculta segue fora da lista.
            val pacotesVisiveis = catalogoVisivel
                .map { it.pacote }
                .toSet()
            val deLojaOculta = listaOcultas
                .filter {
                    it.pacote in instaladasLidas &&
                        it.pacote !in pacotesVisiveis
                }
                .groupBy { it.pacote }
                .values
                .map { versoes ->
                    val assinaturas = assinaturasLidas[
                        versoes.first().pacote,
                    ].orEmpty()
                    val mesmaAssinatura = versoes.filter {
                        it.assinaturaRepositorio != null &&
                            it.assinaturaRepositorio in assinaturas
                    }
                    val escolhida = if (mesmaAssinatura.isNotEmpty()) {
                        maiorVersao(mesmaAssinatura)
                    } else {
                        maiorVersao(versoes)
                    }
                    val conflito =
                        escolhida.assinaturaRepositorio != null &&
                            escolhida.assinaturaRepositorio !in assinaturas
                    escolhida.copy(conflitoAssinatura = conflito)
                }
            extensoes = (catalogoVisivel + deLojaOculta).sortedWith(
                compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                    .thenBy { it.nome.lowercase() },
            )
            // INKVERSE pacote 296: busca e folha
            // Filtrar enxergam o catalogo inteiro.
            extensoesBusca = porPacote
            // INKVERSE pacote 250: quantas extensoes de
            // loja oculta ficaram fora da lista (as ja
            // instaladas entraram acima, pacote 249).
            extensoesLojaOculta = listaOcultas
            escondidasLojaOculta = listaOcultas
                .map { it.pacote }
                .distinct()
                .count {
                    it !in instaladasLidas &&
                        it !in pacotesVisiveis
                }
            if (falhas.isNotEmpty()) {
                erro = "Não consegui ler: " + falhas.joinToString("; ") +
                    ". Confira a internet e toque em Atualizar."
            }
            contagemAtualizacoesExtensoes =
                extensoesComAtualizacao().size
            // INKVERSE pacote 363: leitura com loja
            // falhando nao conta como boa; abrir a
            // aba de novo tenta outra vez.
            ultimaLeituraCatalogo =
                if (lojasComFalha == 0) {
                    System.currentTimeMillis()
                } else {
                    0L
                }
            SeloExtensoesAnime.gravar(
                context,
                contagemAtualizacoesExtensoes,
            )
            context.getSharedPreferences(
                PREFS_ANIME,
                Context.MODE_PRIVATE,
            ).edit()
                .putInt(
                    "extensoes_anime_atualizacoes_pendentes",
                    contagemAtualizacoesExtensoes,
                )
                .apply()
            carregando = false
            atualizandoCatalogo = false
        }
    }

    // INKVERSE (auditoria 51): extensao recem-instalada nao
    // aparecia em Instalada nem em Fontes. Causa: a lista de
    // instaladas so era lida no primeiro atualizar() e nada
    // recarregava ao voltar do instalador do Android; ela so
    // surgia depois, ao reiniciar o app ou tocar em Atualizar.
    // Agora, ao voltar pra tela ou ao Android avisar que um
    // pacote foi instalado/removido/atualizado, confere de
    // novo: se mudou, recarrega catalogo e fontes na hora.
    fun recarregarInstaladas(
        context: Context,
        escopo: CoroutineScope,
        forcar: Boolean = false,
    ) {
        if (!iniciou || carregando || recarregandoInstaladas) return
        recarregandoInstaladas = true
        escopo.launch {
            try {
                val lidas = withContext(Dispatchers.IO) {
                    extensoesInstaladas(context)
                }
                if (forcar || lidas != instaladas) {
                    atualizar(context, escopo)
                }
            } catch (e: Exception) {
                // Conferir as instaladas nunca derruba a tela;
                // o botao Atualizar continua valendo.
            } finally {
                recarregandoInstaladas = false
            }
        }
    }

    // INKVERSE pacote 199: atualizacao pendente de
    // verdade e a da mesma assinatura (a escolhida
    // no catalogo ja e essa); versao maior so em
    // outra loja e conflito e fica fora da fila,
    // igual ao manga so oferecer o que atualiza.
    fun extensoesComAtualizacao(): List<ExtensaoAnime> {
        return extensoes.filter { extensao ->
            !extensao.conflitoAssinatura &&
                temAtualizacaoAnime(
                    extensao,
                    instaladas[extensao.pacote],
                    instaladasCodigos[extensao.pacote],
                )
        }
    }

    // Selo da aba antes do catalogo ler: vale a
    // contagem guardada da ultima leitura, igual ao
    // extensionUpdatesCount do manga.
    fun carregarContagemAtualizacoes(context: Context) {
        if (extensoes.isNotEmpty()) return
        contagemAtualizacoesExtensoes = context
            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getInt("extensoes_anime_atualizacoes_pendentes", 0)
    }

    fun atualizarTodasExtensoes(
        context: Context,
        escopo: CoroutineScope,
    ) {
        filaAtualizacaoExtensoes = extensoesComAtualizacao()
        processarProximaAtualizacao(context, escopo)
    }

    // Uma por vez: abre o instalador da proxima quando
    // a pessoa volta pra tela (ON_RESUME). Cancelar
    // no instalador so pula pra seguinte da fila.
    fun processarProximaAtualizacao(
        context: Context,
        escopo: CoroutineScope,
    ) {
        if (baixando.isNotEmpty()) return
        val proxima = filaAtualizacaoExtensoes.firstOrNull()
            ?: return
        filaAtualizacaoExtensoes =
            filaAtualizacaoExtensoes.drop(1)
        instalar(context, escopo, proxima)
    }

    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        if (extensao.conflitoAssinatura) {
            erroInstalacao = ErroInstalacaoExtensaoAnime(
                extensao = extensao,
                mensagem = extensao.nome + " (" + extensao.repositorio +
                    ", versão " + extensao.versao + ") já está instalada " +
                    "com a assinatura de outra loja. O Android não " +
                    "aceita atualizar por cima; desinstale a atual " +
                    "antes ou atualize pela mesma loja de antes.",
            )
            return
        }
        // INKVERSE pacote 349: lib fora de 12 a 17 nem
        // baixa; o dialogo diz qual e e quais aceita.
        val partesVersao = extensao.versao.split('.')
            .mapNotNull { it.toIntOrNull() }
        val libCatalogo = when {
            partesVersao.size >= 2 && partesVersao[0] == 1 &&
                partesVersao[1] in 12..17 -> partesVersao[1].toDouble()
            partesVersao.isNotEmpty() -> partesVersao[0].toDouble()
            else -> null
        }
        if (libCatalogo != null && (libCatalogo < 12.0 || libCatalogo >= 18.0)) {
            erroInstalacao = ErroInstalacaoExtensaoAnime(
                extensao = extensao,
                mensagem = extensao.nome + " (" + extensao.repositorio +
                    ", versão " + extensao.versao + ") foi feita pra " +
                    "biblioteca de extensões " +
                    libCatalogo.toInt() + ", e o INKVERSE aceita da " +
                    "12 à 17. Atualizar o app ou esperar uma versão " +
                    "mais nova da extensão pode ajudar.",
            )
            return
        }
        erroInstalacao = null
        val chave = chaveInstalacaoAnime(extensao)
        baixando = baixando + chave
        escopo.launch {
            try {
                withContext(Dispatchers.IO) { baixarEInstalar(context, extensao) }
            } catch (e: Exception) {
                erroInstalacao = ErroInstalacaoExtensaoAnime(
                    extensao = extensao,
                    mensagem = e.message?.takeIf { it.isNotBlank() }
                        ?: "Falha ao baixar " + extensao.nome +
                        " (" + extensao.repositorio + "). Tente de novo.",
                )
            }
            baixando = baixando - chave
        }
    }

    // INKVERSE pacote 190: liga/desliga idiomas do
    // filtro e salva na hora, pra escolha ficar.
    fun definirIdiomasAtivos(context: Context, idiomas: Set<String>) {
        idiomasAtivos = idiomas
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("idiomas_extensoes_ativos", idiomas)
            .apply()
    }

    fun alternarFixada(context: Context, pacote: String) {
        fixadas = if (pacote in fixadas) fixadas - pacote else fixadas + pacote
        salvarFixadas(context, fixadas)
    }

    fun alternarFonteDesativada(context: Context, chave: String) {
        fontesDesativadas = if (chave in fontesDesativadas) {
            fontesDesativadas - chave
        } else {
            fontesDesativadas + chave
        }
        salvarFontesDesativadas(context)
    }

    fun definirGrupoFontes(context: Context, chaves: List<String>, ativar: Boolean) {
        fontesDesativadas = if (ativar) {
            fontesDesativadas - chaves.toSet()
        } else {
            fontesDesativadas + chaves
        }
        salvarFontesDesativadas(context)
    }

    private fun salvarFontesDesativadas(context: Context) {
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("fontes_desativadas", fontesDesativadas)
            .apply()
    }

    // INKVERSE pacote 250: botao Mostrar do aviso de
    // loja oculta. Desoculta todas as lojas de uma
    // vez e recarrega o catalogo na hora.
    fun mostrarLojasOcultas(context: Context, escopo: CoroutineScope) {
        ocultos = emptySet()
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("repositorios_ocultos", ocultos)
            .apply()
        atualizar(context, escopo)
    }

    fun alternarOculto(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
        ocultos = if (repositorio.indiceUrl in ocultos) {
            ocultos - repositorio.indiceUrl
        } else {
            ocultos + repositorio.indiceUrl
        }
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("repositorios_ocultos", ocultos)
            .apply()
        atualizar(context, escopo)
    }

    /** Valida lendo o índice antes de salvar, igual ao mangá. */
    fun adicionarRepositorio(
        context: Context,
        escopo: CoroutineScope,
        entrada: String,
        aoCadastrar: () -> Unit = {},
    ) {
        val indiceUrl = normalizarUrlIndice(entrada)
        if (!indiceUrl.startsWith("https://")) {
            mensagemRepositorio = "Endereço inválido. Use o endereço https do " +
                "índice do repositório, terminando em index.pb ou " +
                "index.min.json. Repositório sem https não é aceito por " +
                "segurança."
            return
        }
        if (repositorios.any { it.indiceUrl == indiceUrl }) {
            mensagemRepositorio = "Esse repositório já está cadastrado."
            return
        }
        adicionandoRepositorio = true
        mensagemRepositorio = null
        escopo.launch {
            val resultado: Result<Pair<RepositorioAnime, Int>> = withContext(Dispatchers.IO) {
                try {
                    val candidato = RepositorioAnime(
                        nome = nomeDoRepositorio(indiceUrl),
                        indiceUrl = indiceUrl,
                    )
                    val resultado = lerIndiceRepositorio(candidato)
                    val meta = resultado.meta ?: lerMetaRepositorio(candidato)
                    val lidas = resultado.extensoes
                    val deAnime = lidas.count { it.pacote.contains("animeextension") }
                    when {
                        lidas.isEmpty() -> Result.failure(
                            IllegalStateException(
                                "O índice está vazio ou não é um índice de extensões.",
                            ),
                        )
                        deAnime == 0 -> Result.failure(
                            IllegalStateException(
                                "Isso não parece um índice de extensões de anime. " +
                                    "Confira se copiou o endereço certo.",
                            ),
                        )
                        else -> Result.success(
                            candidato.copy(nome = meta.nome) to lidas.size,
                        )
                    }
                } catch (e: Exception) {
                    Result.failure(
                        IllegalStateException(
                            "Não consegui ler esse endereço (" +
                                motivoErroLeitura(e) + "). Confira se ele " +
                                "termina em index.pb ou index.min.json e se " +
                                "a internet está funcionando.",
                        ),
                    )
                }
            }
            adicionandoRepositorio = false
            resultado
                .onSuccess { (repositorio, quantidade) ->
                    repositorios = repositorios + repositorio
                    salvarRepositorios(context, repositorios)
                    mensagemRepositorio = "Repositório " + repositorio.nome +
                        " cadastrado, com " + quantidade.toString() + " extensões."
                    aoCadastrar()
                    atualizar(context, escopo)
                }
                .onFailure { falha ->
                    mensagemRepositorio = falha.message
                }
        }
    }

    fun removerRepositorio(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
        repositorios = repositorios.filter { it.indiceUrl != repositorio.indiceUrl }
        salvarRepositorios(context, repositorios)
        mensagemRepositorio = "Repositório " + repositorio.nome + " removido."
        atualizar(context, escopo)
    }
}

// INKVERSE pacote 363: contagem de atualizacoes
// de extensao de anime pro selo do Explorar
// somar com a do manga. Antes o selo contava so
// manga e atualizacao de anime nao aparecia em
// lugar nenhum fora da aba.
object SeloExtensoesAnime {

    private const val CHAVE =
        "extensoes_anime_atualizacoes_pendentes"

    private val fluxo = MutableStateFlow(0)
    val contagem: StateFlow<Int> = fluxo

    fun carregar(context: Context) {
        fluxo.value = context
            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getInt(CHAVE, 0)
            .coerceAtLeast(0)
    }

    fun gravar(context: Context, valor: Int) {
        fluxo.value = valor.coerceAtLeast(0)
        context
            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putInt(CHAVE, fluxo.value)
            .apply()
    }
}

// INKVERSE pacote 310: estado do Navegar de
// animes fora do composable, segurado pelo
// ViewModel da entrada (padrao do 266).
// Antes morava em remember local do
// BrowseTab: abrir uma fonte descartava a
// pesquisa de Fontes, Extensoes e Migrar, e
// na volta tinha que escrever de novo.
class AnimeCatalogoViewModel : ViewModel() {
    val estado = AnimeCatalogoState()
}

@Composable
fun animeSourcesTab(estado: AnimeCatalogoState): TabContent {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    return TabContent(
        titleRes = MR.strings.label_sources,
        // INKVERSE pacote 275: sem icone de pesquisa
        // na barra - a pesquisa de fonte salva e o
        // campo da tela, igual ao manga e ao print.
        actions = listOf(
            // INKVERSE (auditoria 40): feed de buscas salvas
            // no topo de Fontes, ao lado da busca global. No
            // AniZen o Feed e aba propria; aqui fica neste
            // icone pra nao mexer na barra unica Mangas|Animes
            // nem nas abas Fontes/Extensoes.
            AppBar.Action(
                title = stringResource(MR.strings.ink_feed_de_buscas_salvas),
                icon = MaterialSymbols.Rounded.Newspaper,
                onClick = { estado.mostrarFeed = true },
            ),
            AppBar.Action(
                title = stringResource(MR.strings.action_global_search),
                icon = MaterialSymbols.Rounded.TravelExplore,
                onClick = { navigator.push(BuscaUnificadaRoute(midia = 1)) },
            ),
            AppBar.Action(
                title = stringResource(MR.strings.action_filter),
                icon = MaterialSymbols.Rounded.FilterList,
                onClick = { estado.mostrarFiltroFontes = true },
            ),
            AppBar.OverflowAction(
                title = if (estado.soAdultasFontes) {
                    stringResource(MR.strings.ink_mostrar_todas_as_fontes)
                } else {
                    stringResource(MR.strings.ink_mostrar_so_18)
                },
                onClick = { estado.soAdultasFontes = !estado.soAdultasFontes },
            ),
            AppBar.OverflowAction(
                title = stringResource(MR.strings.ink_atualizar),
                onClick = { estado.atualizar(context, escopo) },
            ),
        ),
        content = { contentPadding, _ ->
            AnimeFontesContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

// INKVERSE pacote 339: Feed como aba propria
// do Navegar de animes, igual ao AniZen
// (Fontes, Feed, Extensoes, Migrar). Reusa o
// Feed de buscas salvas que ja existia atras
// do icone na barra de Fontes.
@Composable
fun animeFeedTab(estado: AnimeCatalogoState): TabContent {
    return TabContent(
        titleRes = MR.strings.ink_feed,
        content = { contentPadding, _ ->
            AnimeFeedContent(
                estado = estado,
                contentPadding = contentPadding,
                comoAba = true,
            )
        },
    )
}

@Composable
fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    LaunchedEffect(Unit) {
        estado.carregarContagemAtualizacoes(context)
    }
    return TabContent(
        titleRes = MR.strings.label_extensions,
        badgeNumber = estado.contagemAtualizacoesExtensoes
            .takeIf { it > 0 },
        searchEnabled = true,
        actions = listOf(
            AppBar.OverflowAction(
                title = stringResource(MR.strings.action_filter),
                onClick = { estado.mostrarFiltroExtensoes = true },
            ),
            AppBar.OverflowAction(
                title = stringResource(
                    MR.strings.ink_lojas_de_extensoes,
                ),
                onClick = { estado.mostrarRepositorios = true },
            ),
            AppBar.OverflowAction(
                title = if (estado.mostrarAdultas) {
                    stringResource(MR.strings.ink_ocultar_extensoes_18)
                } else {
                    stringResource(MR.strings.ink_mostrar_extensoes_18)
                },
                onClick = {
                    estado.mostrarAdultas = !estado.mostrarAdultas
                    BuscaAnimePreferencias.definirIncluirFontes18(
                        context,
                        estado.mostrarAdultas,
                    )
                },
            ),
            AppBar.OverflowAction(
                title = stringResource(MR.strings.ink_atualizar),
                onClick = { estado.atualizar(context, escopo) },
            ),
        ),
        content = { contentPadding, _ ->
            AnimeExtensoesContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

// INKVERSE (auditoria 62): aba Migrar no Navegar ->
// Animes, igual ao print de referencia (Fontes |
// Extensoes | Migrar) e ao lado manga. Lista as fontes
// com animes na biblioteca, contagem direto no banco,
// selo com a contagem e aviso quando a fonte nao esta
// instalada. Tocar numa fonte lista os animes dela e
// abre o mesmo fluxo de migracao dos detalhes.
@Composable
fun animeMigrateTab(estado: AnimeCatalogoState): TabContent {
    return TabContent(
        titleRes = MR.strings.label_migration,
        searchEnabled = true,
        content = { contentPadding, _ ->
            AnimeMigrarContent(estado = estado, contentPadding = contentPadding)
        },
    )
}
