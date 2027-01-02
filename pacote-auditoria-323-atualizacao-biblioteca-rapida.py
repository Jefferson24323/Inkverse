# Pacote 323 - atualizacao da biblioteca mais
# rapida.
# Ele mandou print em 2027-01-01 21:40 da
# Biblioteca de animes atualizando, "3716 de
# 94960", e pediu: "Pode deixa a atualizacao
# da biblioteca mais rapido".
#
# Onde o tempo ia, conferido no codigo: o
# lado de manga ja anda com 5 fontes ao mesmo
# tempo, sem barreira, e a gravacao de
# capitulos ja e por diferenca em transacao.
# O lado de anime estava atras: so 3 fontes
# ao mesmo tempo; cada pagina de 500 esperava
# a fonte mais lenta da pagina terminar pra
# proxima pagina entrar; todo titulo regravava
# todos os episodios no banco, um por um sem
# transacao, mesmo sem episodio novo; cada
# titulo gravava a verificacao nas
# preferencias, arquivo que cresce com a
# biblioteca e e reescrito a cada gravacao; e
# com categoria protegida, cada titulo fazia
# consulta de categorias no banco.
#
# Correcao, sem perder episodio novo e sem
# limite novo: anime anda com 5 fontes ao
# mesmo tempo igual ao manga, um titulo por
# vez dentro da mesma fonte pra nao martelar
# o site; pagina nova entra quando uma fonte
# libera, sem esperar a pagina inteira;
# episodio igual ao salvo nao regrava nada, e
# quando grava e numa transacao so;
# verificacao so grava pra titulo com
# intervalo configurado, que e quem usa;
# categorias protegidas carregam uma vez no
# comeco. Cancelar, notificacao de progresso
# (311), contador (321/322) e manual sem
# limite (191) nao mudam. O que continua da
# fonte: cada titulo ainda e uma chamada ao
# site dela, um por vez por fonte; fonte
# lenta continua lenta, o app nao inventa
# resposta.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 322" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 322 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
BANCO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBanco.kt"
)
FINOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDetalhesFinos.kt"
)

# 1) Imports que a fila nova nao usa mais.
editar(
    ATUALIZACOES,
    "import kotlinx.coroutines.SupervisorJob\n"
    "import kotlinx.coroutines.async\n"
    "import kotlinx.coroutines.awaitAll\n"
    "import kotlinx.coroutines.coroutineScope\n",
    "import kotlinx.coroutines.SupervisorJob\n"
    "import kotlinx.coroutines.coroutineScope\n",
)
editar(
    ATUALIZACOES,
    "import kotlinx.coroutines.sync.Semaphore\n"
    "import kotlinx.coroutines.sync.withPermit\n",
    "import kotlinx.coroutines.sync.Mutex\n"
    "import kotlinx.coroutines.sync.Semaphore\n",
)

# 2) Categorias protegidas uma vez so, sem
#    consulta por titulo. Se a leitura falhar,
#    trata tudo como protegido: titulo de
#    categoria protegida nao vaza.
editar(
    ATUALIZACOES,
    "        val bloqueadas = runCatching { categoriasBloqueadas(context) }\n"
    "            .getOrDefault(emptySet())\n",
    "        val bloqueadas = runCatching { categoriasBloqueadas(context) }\n"
    "            .getOrDefault(emptySet())\n"
    "        // INKVERSE pacote 323: quem esta em\n"
    "        // categoria protegida carrega uma vez\n"
    "        // no comeco, sem consulta no banco por\n"
    "        // titulo. Leitura falhando, tudo conta\n"
    "        // como protegido e nada vaza.\n"
    "        val protegidosIds: Set<Long>? = if (bloqueadas.isEmpty()) {\n"
    "            emptySet()\n"
    "        } else {\n"
    "            try {\n"
    "                AnimeBanco.atribuicoesBiblioteca(context)\n"
    "                    .filterValues { categorias ->\n"
    "                        categorias.any { it in bloqueadas }\n"
    "                    }\n"
    "                    .keys\n"
    "            } catch (e: CancellationException) {\n"
    "                throw e\n"
    "            } catch (e: Throwable) {\n"
    "                null\n"
    "            }\n"
    "        }\n"
    "        fun protegidaAnime(animeId: Long): Boolean =\n"
    "            bloqueadas.isNotEmpty() &&\n"
    "                (protegidosIds == null || animeId in protegidosIds)\n",
)
editar(
    ATUALIZACOES,
    "                                        if (bloqueadas.isEmpty() ||\n"
    "                                            runCatching {\n"
    "                                                AnimeBanco\n"
    "                                                    .categoriasDoAnime(\n"
    "                                                        context,\n"
    "                                                        anime.id,\n"
    "                                                    )\n"
    "                                            }.getOrDefault(emptySet())\n"
    "                                                .none { it in bloqueadas }\n"
    "                                        ) {\n",
    "                                        if (!protegidaAnime(anime.id)) {\n",
)
editar(
    ATUALIZACOES,
    "                                                val protegida =\n"
    "                                                    bloqueadas.isNotEmpty() &&\n"
    "                                                        runCatching {\n"
    "                                                            AnimeBanco\n"
    "                                                                .categoriasDoAnime(\n"
    "                                                                    context,\n"
    "                                                                    anime.id,\n"
    "                                                                )\n"
    "                                                        }.getOrDefault(emptySet())\n"
    "                                                            .any { it in bloqueadas }\n",
    "                                                val protegida =\n"
    "                                                    protegidaAnime(anime.id)\n",
)

# 3) Cinco fontes ao mesmo tempo, igual ao
#    manga, e a rodada inteira num escopo so:
#    pagina nova entra quando uma fonte
#    libera, sem barreira de pagina.
editar(
    ATUALIZACOES,
    "            // No maximo 3 fontes ao mesmo tempo e um anime por vez\n"
    "            // dentro da mesma fonte, pra não martelar o site dela.\n"
    "            val permissoes = Semaphore(3)\n"
    "            var deslocamento = 0L\n"
    "            var selecionadosTotal = 0\n"
    "            while (\n",
    "            // INKVERSE pacote 323: no maximo 5 fontes\n"
    "            // ao mesmo tempo, igual a atualizacao do\n"
    "            // manga, e um anime por vez dentro da\n"
    "            // mesma fonte, pra nao martelar o site\n"
    "            // dela. A rodada inteira mora num escopo\n"
    "            // so: pagina nova entra quando uma fonte\n"
    "            // libera, sem esperar a pagina inteira\n"
    "            // terminar na fonte mais lenta dela.\n"
    "            val permissoes = Semaphore(5)\n"
    "            // Grupos esperando vaga sao poucos, pra\n"
    "            // nao segurar a biblioteca inteira na\n"
    "            // memoria; trava por fonte mantem um\n"
    "            // titulo por vez em cada fonte mesmo\n"
    "            // com grupos da mesma fonte em paginas\n"
    "            // diferentes.\n"
    "            val vagas = Semaphore(10)\n"
    "            val travasPorFonte = mutableMapOf<Long, Mutex>()\n"
    "            var deslocamento = 0L\n"
    "            var selecionadosTotal = 0\n"
    "            coroutineScope {\n"
    "            while (\n",
)
editar(
    ATUALIZACOES,
    "                if (devidos.isEmpty()) continue\n"
    "                coroutineScope {\n"
    "                    // INKVERSE pacote 284: fontes com\n"
    "                    // mais animes primeiro, igual a\n"
    "                    // atualizacao do manga. Com 3 fontes\n"
    "                    // ao mesmo tempo, a maior comeca logo\n"
    "                    // e nao fica pro fim segurando a\n"
    "                    // rodada inteira sozinha.\n"
    "                    devidos.groupBy { it.fonteId }.entries\n"
    "                        .sortedByDescending { it.value.size }\n"
    "                        .map { entrada ->\n"
    "                            async {\n"
    "                                permissoes.withPermit {\n",
    "                if (devidos.isEmpty()) continue\n"
    "                // INKVERSE pacote 284: fontes com mais\n"
    "                // animes primeiro, igual a atualizacao\n"
    "                // do manga; a maior comeca logo e nao\n"
    "                // fica pro fim segurando a rodada.\n"
    "                // Pacote 323: quem espera vaga e a\n"
    "                // pagina seguinte, nao a rodada\n"
    "                // inteira; fonte que libera ja recebe\n"
    "                // o proximo grupo.\n"
    "                devidos.groupBy { it.fonteId }.entries\n"
    "                    .sortedByDescending { it.value.size }\n"
    "                    .forEach { entrada ->\n"
    "                        vagas.acquire()\n"
    "                        val travaFonte = travasPorFonte\n"
    "                            .getOrPut(entrada.key) { Mutex() }\n"
    "                        launch {\n"
    "                            try {\n"
    "                                travaFonte.lock()\n"
    "                                try {\n"
    "                                    permissoes.acquire()\n"
    "                                    try {\n",
)
editar(
    ATUALIZACOES,
    "                                        publicar()\n"
    "                                        return@withPermit\n",
    "                                        publicar()\n"
    "                                        return@launch\n",
)
editar(
    ATUALIZACOES,
    "                                    if (falhas > 0) {\n"
    "                                        erros.add(\n"
    "                                            carregada.nome + \": \" + falhas +\n"
    "                                                \" anime(s) não atualizaram. \" +\n"
    "                                                (primeiroErro ?: \"\"),\n"
    "                                        )\n"
    "                                        publicar()\n"
    "                                    }\n"
    "                                }\n"
    "                            }\n"
    "                        }.awaitAll()\n"
    "                }\n"
    "            }\n"
    "            if (selecionadosTotal == 0) {\n",
    "                                    if (falhas > 0) {\n"
    "                                        erros.add(\n"
    "                                            carregada.nome + \": \" + falhas +\n"
    "                                                \" anime(s) não atualizaram. \" +\n"
    "                                                (primeiroErro ?: \"\"),\n"
    "                                        )\n"
    "                                        publicar()\n"
    "                                    }\n"
    "                                    } finally {\n"
    "                                        permissoes.release()\n"
    "                                    }\n"
    "                                } finally {\n"
    "                                    travaFonte.unlock()\n"
    "                                }\n"
    "                            } finally {\n"
    "                                vagas.release()\n"
    "                            }\n"
    "                        }\n"
    "                    }\n"
    "            }\n"
    "            }\n"
    "            if (selecionadosTotal == 0) {\n",
)

# 4) Episodio igual ao salvo nao regrava nada:
#    sem episodio novo, sem escrita no banco.
#    Abrir os detalhes continua sincronizando
#    nome, numero e data de cada episodio.
editar(
    ATUALIZACOES,
    "        val episódios = sanitizarEpisodios(resultado.episodes)\n"
    "        if (episódios.isEmpty()) return emptyList()\n"
    "        AnimeBanco.sincronizarEpisodios(context, anime.id, episódios)\n",
    "        val episódios = sanitizarEpisodios(resultado.episodes)\n"
    "        if (episódios.isEmpty()) return emptyList()\n"
    "        // INKVERSE pacote 323: lista igual a salva\n"
    "        // nao tem episodio novo e nao regrava\n"
    "        // episodio por episodio no banco; com\n"
    "        // 94960 animes, era escrita a toa na\n"
    "        // maioria dos titulos. Nome, numero e\n"
    "        // data continuam sincronizando ao abrir\n"
    "        // os detalhes do anime.\n"
    "        if (existentes.isNotEmpty() &&\n"
    "            episódios.map { it.url }.toSet() == existentes\n"
    "        ) {\n"
    "            return emptyList()\n"
    "        }\n"
    "        AnimeBanco.sincronizarEpisodios(context, anime.id, episódios)\n",
)

# 5) Quando grava episodio, grava numa
#    transacao so, nao uma escrita por
#    episodio.
editar(
    BANCO,
    "    suspend fun sincronizarEpisodios(\n"
    "        context: Context,\n"
    "        animeId: Long,\n"
    "        episódios: List<SEpisode>,\n"
    "    ) {\n"
    "        val queries = banco(context).animeQueries\n"
    "        episódios.forEach { episódio ->\n",
    "    suspend fun sincronizarEpisodios(\n"
    "        context: Context,\n"
    "        animeId: Long,\n"
    "        episódios: List<SEpisode>,\n"
    "    ) {\n"
    "        // INKVERSE pacote 323: todos os episodios\n"
    "        // numa transacao so; antes cada episodio\n"
    "        // era uma escrita separada no banco.\n"
    "        banco(context).transaction {\n"
    "        val queries = banco(context).animeQueries\n"
    "        episódios.forEach { episódio ->\n",
)
editar(
    BANCO,
    "        queries.updateAnimeLastUpdate(\n"
    "            lastUpdate = System.currentTimeMillis(),\n"
    "            id = animeId,\n"
    "        )\n"
    "    }\n",
    "        queries.updateAnimeLastUpdate(\n"
    "            lastUpdate = System.currentTimeMillis(),\n"
    "            id = animeId,\n"
    "        )\n"
    "        }\n"
    "    }\n",
)

# 6) Verificacao so grava pra quem usa: titulo
#    sem intervalo configurado nao precisa da
#    data, e gravar nas preferencias a cada
#    titulo reescrevia um arquivo do tamanho
#    da biblioteca.
editar(
    FINOS,
    "fun registrarVerificacaoAnime(\n"
    "    context: Context,\n"
    "    fonteId: Long,\n"
    "    animeUrl: String,\n"
    ") {\n"
    "    context.getSharedPreferences(PREFS_FINOS, Context.MODE_PRIVATE)\n",
    "fun registrarVerificacaoAnime(\n"
    "    context: Context,\n"
    "    fonteId: Long,\n"
    "    animeUrl: String,\n"
    ") {\n"
    "    // INKVERSE pacote 323: a data da verificacao\n"
    "    // so serve pra titulo com intervalo\n"
    "    // configurado. Gravar pra todo titulo fazia\n"
    "    // as preferencias crescerem com a biblioteca\n"
    "    // e o arquivo ser reescrito a cada anime da\n"
    "    // rodada. Sem intervalo, nao grava nada;\n"
    "    // configurando depois, a primeira rodada\n"
    "    // automatica verifica e grava.\n"
    "    if (lerIntervaloAnime(context, fonteId, animeUrl) <= 0) return\n"
    "    context.getSharedPreferences(PREFS_FINOS, Context.MODE_PRIVATE)\n",
)

# 7) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-ATUALIZACAO-RAPIDA-323.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Atualizacao da biblioteca mais rapida (323)\n"
        "\n"
        "Ele mandou a Biblioteca de animes\n"
        "atualizando, 3716 de 94960, e pediu a\n"
        "atualizacao da biblioteca mais rapida.\n"
        "\n"
        "Conferido nos dois lados: o manga ja anda\n"
        "com 5 fontes ao mesmo tempo, sem barreira\n"
        "de pagina, e grava capitulo por diferenca\n"
        "em transacao. O anime estava atras: 3\n"
        "fontes, barreira a cada pagina de 500,\n"
        "regravacao de todos os episodios de todo\n"
        "titulo um por um sem transacao mesmo sem\n"
        "episodio novo, gravacao da verificacao nas\n"
        "preferencias a cada titulo e consulta de\n"
        "categorias por titulo com categoria\n"
        "protegida.\n"
        "\n"
        "Correcao: anime com 5 fontes ao mesmo\n"
        "tempo igual ao manga, um titulo por vez\n"
        "por fonte; pagina nova entra quando uma\n"
        "fonte libera; lista de episodios igual a\n"
        "salva nao regrava nada e gravacao e numa\n"
        "transacao so; verificacao so grava pra\n"
        "titulo com intervalo configurado;\n"
        "categorias protegidas carregam uma vez.\n"
        "Cancelar, notificacao de progresso,\n"
        "contador e manual sem limite nao mudam.\n"
        "\n"
        "Limite honesto: cada titulo continua sendo\n"
        "uma chamada ao site da fonte, um por vez\n"
        "por fonte pra nao martelar nem tomar\n"
        "bloqueio. Com 94960 animes a rodada\n"
        "inteira continua longa; o que o app\n"
        "garante e nao segurar fonte rapida\n"
        "esperando a lenta nem gastar tempo\n"
        "gravando o que nao mudou.\n",
        encoding="utf-8",
    )

# 8) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Atualizar a biblioteca de animes ficou mais rápido"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": mais fontes ao mesmo "
        "tempo, sem esperar a fonte mais lenta da "
        "página e sem regravar episódio que não "
        "mudou.\n",
        1,
    )
if "Updating the anime library got faster" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Updating the anime library got faster: "
        "more sources at the same time, no waiting "
        "for the slowest source in the page, and no "
        "rewriting episodes that did not change.\n",
        1,
    )
texto = texto.replace("mudou.\n\n\n", "mudou.\n\n")
texto = texto.replace("change.\n\n\n", "change.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 323" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 323\n"
        "- Atualizacao da biblioteca mais rapida:\n"
        "  print dele com 3716 de 94960 animes. O\n"
        "  manga ja andava com 5 fontes sem\n"
        "  barreira e gravacao por diferenca; o\n"
        "  anime tinha 3 fontes, barreira a cada\n"
        "  pagina de 500, regravacao de todos os\n"
        "  episodios de todo titulo sem transacao\n"
        "  mesmo sem episodio novo, verificacao\n"
        "  gravada nas preferencias a cada titulo\n"
        "  e consulta de categorias por titulo.\n"
        "  Agora anime anda com 5 fontes igual ao\n"
        "  manga, um titulo por vez por fonte,\n"
        "  pagina nova entra quando uma fonte\n"
        "  libera, lista igual a salva nao regrava\n"
        "  nada, gravacao em transacao unica,\n"
        "  verificacao so pra titulo com intervalo\n"
        "  e categorias protegidas carregadas uma\n"
        "  vez. Cancelar, notificacao, contador e\n"
        "  manual sem limite nao mudam.\n",
        encoding="utf-8",
    )

print("Pacote 323 aplicado.")
