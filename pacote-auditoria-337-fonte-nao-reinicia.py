# Pacote 337 - fonte de anime nao reinicia
# ao voltar pra ela.
#
# Print dele de 2027-01-02 00:32: fonte
# aberta em Popular na tela "Procurando
# titulos fora da sua biblioteca...", depois
# de adicionar 27 e ja ter 75 na biblioteca.
# "Quando vai pra essa tela ele reiniciar a
# fonte".
#
# Causa: o estado da fonte aberta (pacote
# 266) morava so no ViewModel da entrada de
# navegacao. Voltar dos detalhes mantinha,
# mas sair da fonte descartava tudo: reabrir
# a mesma fonte comecava da pagina 1 e, com
# ocultar na biblioteca ligado, a procura
# por titulo fora da biblioteca (265/318)
# revarria desde o comeco as paginas que ele
# ja tinha adicionado, perdendo pagina,
# posicao, busca e filtros.
#
# Correcao: o estado fica guardado por fonte
# fora da entrada (ultimas fontes abertas,
# so em memoria). Reabrir a mesma fonte
# continua de onde estava, e a procura
# retoma da pagina carregada, sem revarrer
# o comeco. Entrada pedindo busca ou
# Recentes so reusa se for o mesmo pedido;
# pedido diferente comeca a listagem nova.
# Se a instancia da fonte mudou (preferencia
# da extensao), a listagem recarrega como
# antes, agora zerando pagina e proxima
# junto. Lado manga: o BrowseSourceViewModel
# e da familia Mihon, com Pager preso ao
# escopo dele; guardar alem da entrada nao
# e seguro ali e fica como esta.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 336" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 336 ainda nao aplicado; abortando sem escrever.")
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


FONTE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt"

# 1) Comentario do pacote 266 atualizado:
#    sair e reabrir nao descarta mais.
editar(
    FONTE,
    "// carregadas e rolagem; sair da fonte de vez\n"
    "// descarta o estado.\n",
    "// carregadas e rolagem. Pacote 337: sair e\n"
    "// reabrir a mesma fonte continua de onde\n"
    "// estava (AnimeFonteEstadoGuardado).\n",
)

# 2) Estado guardado por fonte, fora da
#    entrada de navegacao.
editar(
    FONTE,
    "private class AnimeFonteEstadoViewModel(\n"
    "    val estado: AnimeFonteEstado,\n"
    ") : ViewModel()\n",
    "private class AnimeFonteEstadoViewModel(\n"
    "    val estado: AnimeFonteEstado,\n"
    ") : ViewModel()\n"
    "\n"
    "// INKVERSE pacote 337: estado guardado por\n"
    "// fonte fora da entrada de navegacao. Antes\n"
    "// sair da fonte descartava tudo: reabrir\n"
    "// voltava pra pagina 1 e, com ocultar na\n"
    "// biblioteca ligado, a tela \"Procurando\n"
    "// titulos fora da sua biblioteca\" revarria\n"
    "// as paginas ja adicionadas desde o comeco\n"
    "// (print dele de 2027-01-02). Agora reabrir\n"
    "// a mesma fonte continua de onde estava:\n"
    "// listagem, busca, filtros, paginas e\n"
    "// rolagem, e a procura retoma da pagina\n"
    "// carregada. Entrada com busca ou Recentes\n"
    "// pedidos so reusa se for o mesmo pedido;\n"
    "// pedido diferente comeca a listagem nova.\n"
    "// Guarda as ultimas fontes abertas, so em\n"
    "// memoria; fechar o app descarta.\n"
    "private object AnimeFonteEstadoGuardado {\n"
    "    private val estados =\n"
    "        LinkedHashMap<Long, AnimeFonteEstado>()\n"
    "\n"
    "    fun obter(\n"
    "        fonteId: Long,\n"
    "        recentesInicial: Boolean,\n"
    "        buscaInicial: String?,\n"
    "        generoInicial: Boolean,\n"
    "        criar: () -> AnimeFonteEstado,\n"
    "    ): AnimeFonteEstado {\n"
    "        val guardado = estados[fonteId]\n"
    "        val mesmoPedido = guardado != null && when {\n"
    "            !buscaInicial.isNullOrBlank() ->\n"
    "                guardado.busca.value == buscaInicial &&\n"
    "                    guardado.listagem.value ==\n"
    "                    ListagemAnime.BUSCA\n"
    "            recentesInicial ->\n"
    "                guardado.listagem.value ==\n"
    "                    ListagemAnime.RECENTES\n"
    "            generoInicial -> false\n"
    "            else -> true\n"
    "        }\n"
    "        val estado = if (guardado != null && mesmoPedido) {\n"
    "            guardado\n"
    "        } else {\n"
    "            criar()\n"
    "        }\n"
    "        // Tarefa da entrada anterior foi cancelada\n"
    "        // ao sair; nao deixar carregando preso. A\n"
    "        // procura automatica retoma sozinha da\n"
    "        // pagina carregada quando a tela volta.\n"
    "        if (estado.tarefa.value?.isActive != true) {\n"
    "            estado.carregandoMais.value = false\n"
    "            if (estado.animes.value.isNotEmpty()) {\n"
    "                estado.carregando.value = false\n"
    "            }\n"
    "        }\n"
    "        estados.remove(fonteId)\n"
    "        estados[fonteId] = estado\n"
    "        while (estados.size > 3) {\n"
    "            val antiga = estados.keys.firstOrNull {\n"
    "                it != fonteId\n"
    "            } ?: break\n"
    "            estados.remove(antiga)\n"
    "        }\n"
    "        return estado\n"
    "    }\n"
    "}\n",
)

# 3) A tela pede o estado guardado em vez de
#    criar um novo a cada entrada.
editar(
    FONTE,
    "                AnimeFonteEstadoViewModel(\n"
    "                    AnimeFonteEstado(\n"
    "                        fonteId = fonteId,\n"
    "                        recentesInicial = recentesInicial,\n"
    "                        buscaInicial = buscaInicial,\n"
    "                        buscasSalvas = AnimeFeed\n"
    "                            .carregar(context.applicationContext)\n"
    "                            .filter { it.fonteId == fonteId },\n"
    "                    ),\n"
    "                )\n",
    "                AnimeFonteEstadoViewModel(\n"
    "                    AnimeFonteEstadoGuardado.obter(\n"
    "                        fonteId = fonteId,\n"
    "                        recentesInicial = recentesInicial,\n"
    "                        buscaInicial = buscaInicial,\n"
    "                        generoInicial = generoInicial,\n"
    "                    ) {\n"
    "                        AnimeFonteEstado(\n"
    "                            fonteId = fonteId,\n"
    "                            recentesInicial = recentesInicial,\n"
    "                            buscaInicial = buscaInicial,\n"
    "                            buscasSalvas = AnimeFeed\n"
    "                                .carregar(\n"
    "                                    context.applicationContext,\n"
    "                                )\n"
    "                                .filter { it.fonteId == fonteId },\n"
    "                        )\n"
    "                    },\n"
    "                )\n",
)

# 4) Instancia da fonte trocada (preferencia
#    mudou): zera pagina e proxima junto da
#    listagem, pra procura nao retomar de
#    pagina velha sobre listagem nova.
editar(
    FONTE,
    "            if (carregada !== anterior) {\n"
    "                filtros = null\n"
    "                animes = emptyList()\n"
    "            }\n",
    "            if (carregada !== anterior) {\n"
    "                filtros = null\n"
    "                animes = emptyList()\n"
    "                pagina = 0\n"
    "                temProxima = false\n"
    "            }\n",
)

# 5) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-FONTE-NAO-REINICIA-337.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Fonte de anime nao reinicia (337)\n"
        "\n"
        "Print dele de 2027-01-02 00:32: fonte\n"
        "em Popular na tela \"Procurando titulos\n"
        "fora da sua biblioteca...\", depois de\n"
        "adicionar 27 e ja ter 75 na biblioteca.\n"
        "\"Quando vai pra essa tela ele reiniciar\n"
        "a fonte\".\n"
        "\n"
        "Causa: o estado da fonte aberta (pacote\n"
        "266) morava so no ViewModel da entrada\n"
        "de navegacao. Voltar dos detalhes\n"
        "mantinha busca, filtros, paginas e\n"
        "rolagem, mas sair da fonte descartava\n"
        "tudo. Reabrir a mesma fonte comecava da\n"
        "pagina 1 e, com ocultar na biblioteca\n"
        "ligado, a procura por titulo fora da\n"
        "biblioteca (pacotes 265 e 318) revarria\n"
        "desde o comeco as paginas ja\n"
        "adicionadas.\n"
        "\n"
        "Correcao: AnimeFonteEstadoGuardado guarda\n"
        "o estado por fonte fora da entrada, as\n"
        "ultimas fontes abertas, so em memoria.\n"
        "Reabrir a mesma fonte continua de onde\n"
        "estava e a procura retoma da pagina\n"
        "carregada. Entrada pedindo busca ou\n"
        "Recentes so reusa se for o mesmo pedido;\n"
        "pedido diferente comeca a listagem nova.\n"
        "Tarefa cancelada ao sair nao deixa\n"
        "carregando preso. Se a instancia da\n"
        "fonte mudou (preferencia da extensao),\n"
        "a listagem recarrega como antes, zerando\n"
        "pagina e proxima junto.\n"
        "\n"
        "Lado manga: o BrowseSourceViewModel e da\n"
        "familia Mihon, com Pager preso ao escopo\n"
        "dele; guardar alem da entrada nao e\n"
        "seguro ali e fica como esta.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 337" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 337\n"
        "- Fonte de anime nao reinicia ao voltar\n"
        "  pra ela, print dele de 2027-01-02 na\n"
        "  tela Procurando titulos fora da sua\n"
        "  biblioteca. O estado da fonte aberta\n"
        "  (266) morava so no ViewModel da\n"
        "  entrada: sair descartava tudo e\n"
        "  reabrir comecava da pagina 1,\n"
        "  revarrendo as paginas ja adicionadas\n"
        "  na procura por titulo fora da\n"
        "  biblioteca (265/318). Estado guardado\n"
        "  por fonte fora da entrada (ultimas\n"
        "  fontes, so em memoria): reabrir\n"
        "  continua listagem, busca, filtros,\n"
        "  paginas e rolagem, e a procura retoma\n"
        "  da pagina carregada. Pedido de busca\n"
        "  ou Recentes diferente comeca listagem\n"
        "  nova. Manga fica como esta (Pager do\n"
        "  BrowseSourceViewModel preso ao escopo\n"
        "  dele).\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A fonte de anime não reinicia mais ao voltar pra ela"
if guarda not in texto:
    item = (
        "- " + guarda + ": reabrir a mesma fonte continua "
        "de onde você estava, com a mesma listagem, busca, "
        "páginas carregadas e posição, sem procurar os "
        "títulos fora da biblioteca desde o começo de novo.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The anime source no longer restarts when you return" not in texto:
    item = (
        "- The anime source no longer restarts when you return "
        "to it: reopening the same source continues where you "
        "left off, with the same listing, search, loaded "
        "pages and position, without searching for titles "
        "outside your library from the start again.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 337 aplicado.")
