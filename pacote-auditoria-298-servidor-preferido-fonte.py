#!/usr/bin/env python3
# INKVERSE pacote 298: prints de outro app que o
# Jefferson mandou em 2027-01-01 ("Pode acrescentar
# essas coisas no meu app") + complemento: organizar
# as configuracoes espalhadas, cada uma na parte que
# faz mais sentido, sem perder opcao nem valor.
# Conferencia: quase tudo ja existia (detalhes com
# menu/acoes/sinopse/generos/baixar/Iniciar e
# relacionados 39/55; qualidade preferida por fonte
# 54; Configuracoes do Player em secoes, botoes
# customizados e input.conf seguro 49; editor
# mpv.conf 42; motor TorrServer 22 e trackers extras
# 48). Faltava o servidor preferido por fonte dos
# prints (Preferred server) valendo no toque direto,
# que hoje entra sempre na maior qualidade (259).
# Entra: servidor preferido por fonte na engrenagem
# da fonte, com a lista de servidores que a fonte ja
# mostrou; preferencia dele manda no toque direto e
# na escolha automatica, sem preferencia continua a
# maior qualidade. Organizacao, primeira fatia:
# "Trackers extras do torrent" sai do grupo Player
# interno e vai pro grupo proprio Torrent, mesma
# chave, valor dele intacto. Resto na fila do
# roteiro. Sobre o 297, sem desfazer anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — servidor preferido por fonte e organizacao (pacote 298)

Prints de outro app enviados pelo Jefferson em
2027-01-01: detalhes com menu de tres pontos,
configuracao da fonte com servidor e qualidade
preferidos, Configuracoes do Player em secoes,
tela Torrent (ligar/desligar, porta, trackers,
modo de proxy) e Avancado com arquivos MPV do
usuario. Complemento dele: organizar as
configuracoes espalhadas, cada uma na parte onde
faz mais sentido, sem perder opcao nem valor.

## O que ja existia (nao refeito)

- Detalhes do anime com menu (Recarregar,
  Compartilhar, Anotacoes, Configuracoes), acoes
  Adicionar a biblioteca/Monitoramento/WebView,
  sinopse expansivel, generos em pilulas, lista
  de episodios com baixar, Iniciar/Continuar e
  relacionados (pacotes 39 e 55).
- Qualidade preferida por fonte na engrenagem da
  fonte (pacote 54), valendo na escolha
  automatica.
- Configuracoes do Player em secoes: Reproducao,
  Legendas e audio, Gestos, Tela, Imagem e
  decodificador, avancados, Player interno,
  Botoes customizados e layout (com input.conf
  seguro, pacote 49) e Avancado com editor de
  mpv.conf (pacote 42).
- Motor TorrServer embutido (pacote 22) e
  trackers extras editaveis (pacote 48).

## O que entrou

- Servidor preferido por fonte, na mesma tela da
  engrenagem, em portugues: "Automatico (maior
  qualidade)" e os servidores que aquela fonte ja
  mostrou num episodio (a lista e lembrada por
  fonte; fonte nunca aberta explica que os
  servidores aparecem depois de abrir um
  episodio). Nasce automatico pra toda fonte.
- A preferencia dele manda: com servidor e/ou
  qualidade preferidos na fonte, o toque direto
  entra neles (a folha HQ continua trocando
  dentro do player e a queda pra proxima
  alternativa continua). Sem preferencia, nada
  muda: maior qualidade primeiro, como ele
  escolheu no pacote 259. Isso fica dito na tela
  da fonte. Vale tambem na escolha automatica de
  baixar em lote/proximos e retomar, que ja usava
  a qualidade da fonte.
- Organizacao, primeira fatia: "Trackers extras
  do torrent" saiu do grupo Player interno e foi
  pro grupo proprio Torrent nas Configuracoes do
  Player, junto de onde o resto do torrent vai
  morar. Mesma chave de sempre: o valor que ele
  ja colou continua valendo, nada foi apagado
  nem resetado.

## Fila registrada no roteiro

- Tela Torrent completa: ligar/desligar o motor,
  porta e modo de proxy (Nenhum/Tracker/Peers/
  Completo), conferindo o que o motor embutido
  aceita de verdade antes de prometer.
- Usar arquivos MPV do usuario (pasta mpv-config)
  alem do editor de mpv.conf/input.conf que ja
  existe, com a mesma validacao de seguranca.
- Relations como item do menu dos detalhes,
  levando aos relacionados que ja existem.
- Botoes customizados Lua e editor de script:
  continuam fora por seguranca (codigo livre
  rodando no app); input.conf seguro cobre os
  botoes. So entra com decisao dele sabendo do
  risco.
- Organizacao das configuracoes, resto: mapear
  cada opcao dos dois lados (mangas e animes) e
  mover em fatias, sempre mesma chave e mesmo
  valor.

Sem migracao. Textos novos como recurso de
idioma nos tres idiomas.
"""

CHANGELOG = """
## INKVERSE pacote 298
- Prints de outro app (2027-01-01): servidor
  preferido por fonte na engrenagem da fonte, com
  os servidores que a fonte ja mostrou; a
  preferencia manda no toque direto e na escolha
  automatica, sem preferencia continua a maior
  qualidade (259). Organizacao: trackers extras
  do torrent saem do Player interno pro grupo
  proprio Torrent, mesma chave e mesmo valor.
  Resto dos prints e da organizacao na fila do
  roteiro.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 297" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 297 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, guarda):
    texto = ler(caminho)
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho + ": " + antigo[:60])
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


VIDEOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeVideos.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)
PREFS_FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "extension/details/SourcePreferencesScreen.kt"
)
PLAYER = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

# 1) Servidor preferido por fonte + servidores
# conhecidos + ordem do toque direto com a
# preferencia dele mandando.
trocar(
    VIDEOS,
    "// INKVERSE pacote 164 (item 46 do PDF): qualidade\n",
    "// INKVERSE pacote 298: servidor preferido desta\n"
    "// fonte (engrenagem), igual aos prints de outro\n"
    "// app que ele mandou. Ausente = automatico, maior\n"
    "// qualidade primeiro como ele escolheu no 259.\n"
    "fun servidorPreferidoDaFonte(\n"
    "    context: Context,\n"
    "    pacote: String?,\n"
    "): String? {\n"
    "    if (pacote.isNullOrBlank()) return null\n"
    "    return context\n"
    "        .getSharedPreferences(\"inkverse_anime\", Context.MODE_PRIVATE)\n"
    "        .getString(\"servidor_fonte_\" + pacote, null)\n"
    "        ?.takeIf { it.isNotBlank() }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 298: servidores que esta fonte\n"
    "// ja mostrou num episodio, pra lista da\n"
    "// engrenagem nao inventar nome nenhum.\n"
    "fun servidoresConhecidosDaFonte(\n"
    "    context: Context,\n"
    "    pacote: String?,\n"
    "): List<String> {\n"
    "    if (pacote.isNullOrBlank()) return emptyList()\n"
    "    return context\n"
    "        .getSharedPreferences(\"inkverse_anime\", Context.MODE_PRIVATE)\n"
    "        .getStringSet(\"servidores_fonte_\" + pacote, emptySet())\n"
    "        .orEmpty()\n"
    "        .sorted()\n"
    "}\n"
    "\n"
    "fun registrarServidoresDaFonte(\n"
    "    context: Context,\n"
    "    pacote: String?,\n"
    "    videos: List<VideoEscolhivel>,\n"
    ") {\n"
    "    if (pacote.isNullOrBlank() || videos.isEmpty()) return\n"
    "    val prefs = context.getSharedPreferences(\n"
    "        \"inkverse_anime\",\n"
    "        Context.MODE_PRIVATE,\n"
    "    )\n"
    "    val chave = \"servidores_fonte_\" + pacote\n"
    "    val conhecidos = prefs.getStringSet(chave, emptySet())\n"
    "        .orEmpty()\n"
    "    val novos = (conhecidos + videos.map { it.servidor })\n"
    "        .filter { it.isNotBlank() }\n"
    "        .distinct()\n"
    "        .sorted()\n"
    "        .take(30)\n"
    "    if (novos.toSet() != conhecidos) {\n"
    "        prefs.edit().putStringSet(chave, novos.toSet()).apply()\n"
    "    }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 298: ordem do toque direto.\n"
    "// Sem preferencia na fonte, maior qualidade\n"
    "// primeiro (259). Com servidor e/ou qualidade\n"
    "// preferidos, a escolha dele entra primeiro e o\n"
    "// resto segue na maior qualidade, pra folha HQ\n"
    "// e pra queda quando o preferido falha.\n"
    "fun ordenarVideosPreferenciaFonte(\n"
    "    videos: List<VideoEscolhivel>,\n"
    "    servidorPreferido: String?,\n"
    "    qualidadePreferida: Int?,\n"
    "): List<VideoEscolhivel> {\n"
    "    val ordenados = ordenarVideosMaiorQualidade(videos)\n"
    "    if (servidorPreferido == null &&\n"
    "        qualidadePreferida == null\n"
    "    ) {\n"
    "        return ordenados\n"
    "    }\n"
    "    val escolhido = escolherVideoAutomatico(\n"
    "        videos = ordenados,\n"
    "        servidorPreferido = servidorPreferido,\n"
    "        qualidadePreferida = qualidadePreferida,\n"
    "    ) ?: return ordenados\n"
    "    return listOf(escolhido) +\n"
    "        ordenados.filter { it !== escolhido }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 164 (item 46 do PDF): qualidade\n",
    "fun servidorPreferidoDaFonte",
)

# 2) Toque direto respeita a preferencia da fonte
# e lembra os servidores que ela mostrou.
trocar(
    DETALHES,
    "                    // INKVERSE pacote 259: toque normal\n"
    "                    // entra direto no play, maior\n"
    "                    // qualidade primeiro; trocar e na\n"
    "                    // folha HQ dentro do player.\n"
    "                    val direto = ordenarVideosMaiorQualidade(\n"
    "                        encontrados,\n"
    "                    ).firstOrNull()\n",
    "                    // INKVERSE pacote 259: toque normal\n"
    "                    // entra direto no play, maior\n"
    "                    // qualidade primeiro; trocar e na\n"
    "                    // folha HQ dentro do player.\n"
    "                    // INKVERSE pacote 298: com servidor\n"
    "                    // e/ou qualidade preferidos nesta\n"
    "                    // fonte, a preferencia dele manda;\n"
    "                    // sem preferencia, maior qualidade.\n"
    "                    registrarServidoresDaFonte(\n"
    "                        context,\n"
    "                        atual.pacote,\n"
    "                        encontrados,\n"
    "                    )\n"
    "                    val direto = ordenarVideosPreferenciaFonte(\n"
    "                        encontrados,\n"
    "                        servidorPreferidoDaFonte(\n"
    "                            context,\n"
    "                            atual.pacote,\n"
    "                        ),\n"
    "                        qualidadePreferidaDaFonte(\n"
    "                            context,\n"
    "                            atual.pacote,\n"
    "                        ),\n"
    "                    ).firstOrNull()\n",
    "ordenarVideosPreferenciaFonte",
)

# 3) Escolha automatica (baixar em lote, proximos,
# retomar) tambem usa o servidor preferido da
# fonte, antes do lembrado geral.
trocar(
    DETALHES,
    "    val servidor = prefs.getString(\"download_servidor\", null)\n"
    "        ?: prefs.getString(\"assistir_servidor\", null)\n",
    "    // INKVERSE pacote 298: servidor preferido\n"
    "    // desta fonte manda antes do lembrado geral.\n"
    "    val servidor = servidorPreferidoDaFonte(context, pacoteFonte)\n"
    "        ?: prefs.getString(\"download_servidor\", null)\n"
    "        ?: prefs.getString(\"assistir_servidor\", null)\n",
    "servidorPreferidoDaFonte(context, pacoteFonte)",
)

# 4) Engrenagem da fonte: import, estado e a
# secao do servidor preferido em portugues.
trocar(
    PREFS_FONTE,
    "import eu.kanade.tachiyomi.ui.browse.anime.abrirWebViewFonteAnime\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.abrirWebViewFonteAnime\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.servidoresConhecidosDaFonte\n",
    "servidoresConhecidosDaFonte",
)
trocar(
    PREFS_FONTE,
    "    var qualidade by remember {\n"
    "        mutableIntStateOf(prefs.getInt(chaveQualidade, 0))\n"
    "    }\n",
    "    var qualidade by remember {\n"
    "        mutableIntStateOf(prefs.getInt(chaveQualidade, 0))\n"
    "    }\n"
    "    // INKVERSE pacote 298: servidor preferido\n"
    "    // desta fonte, igual aos prints dele.\n"
    "    val chaveServidor = \"servidor_fonte_\" + (pacote ?: titulo)\n"
    "    var servidorPreferido by remember {\n"
    "        mutableStateOf(prefs.getString(chaveServidor, null))\n"
    "    }\n"
    "    val servidoresConhecidos = remember {\n"
    "        servidoresConhecidosDaFonte(context, pacote ?: titulo)\n"
    "    }\n",
    "chaveServidor",
)
trocar(
    PREFS_FONTE,
    "            text = \"Usada quando o app escolhe a qualidade sozinho \" +\n"
    "                \"nesta fonte, como em baixar próximos e retomar \" +\n"
    "                \"do histórico.\",\n",
    "            text = \"Usada quando o app escolhe a qualidade sozinho \" +\n"
    "                \"nesta fonte: tocar no episódio, baixar próximos \" +\n"
    "                \"e retomar do histórico. Sem escolha, entra a \" +\n"
    "                \"maior qualidade.\",\n",
    "tocar no episódio, baixar próximos",
)
trocar(
    PREFS_FONTE,
    "        // INKVERSE pacote 177: \"Abrir site da fonte\"\n",
    "        // INKVERSE pacote 298: servidor preferido\n"
    "        // desta fonte. A preferencia dele manda no\n"
    "        // toque direto; automatico = maior\n"
    "        // qualidade, como ele escolheu no 259.\n"
    "        Box(modifier = Modifier.padding(horizontal = 16.dp)) {\n"
    "            PreferenceGroupHeader(\n"
    "                title = stringResource(\n"
    "                    MR.strings.ink_servidor_preferido_desta_fonte,\n"
    "                ),\n"
    "            )\n"
    "        }\n"
    "        Text(\n"
    "            text = stringResource(\n"
    "                MR.strings.ink_servidor_preferido_resumo,\n"
    "            ),\n"
    "            style = MaterialTheme.typography.bodySmall,\n"
    "            color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
    "            modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),\n"
    "        )\n"
    "        val opcoesServidor = listOf<String?>(null) +\n"
    "            (servidoresConhecidos + listOfNotNull(servidorPreferido))\n"
    "                .distinct()\n"
    "                .sorted()\n"
    "        for (opcaoServidor in opcoesServidor) {\n"
    "            Row(\n"
    "                modifier = Modifier\n"
    "                    .fillMaxWidth()\n"
    "                    .clickable {\n"
    "                        servidorPreferido = opcaoServidor\n"
    "                        if (opcaoServidor == null) {\n"
    "                            prefs.edit().remove(chaveServidor).apply()\n"
    "                        } else {\n"
    "                            prefs.edit()\n"
    "                                .putString(chaveServidor, opcaoServidor)\n"
    "                                .apply()\n"
    "                        }\n"
    "                    }\n"
    "                    .padding(horizontal = 16.dp, vertical = 4.dp),\n"
    "            ) {\n"
    "                RadioButton(\n"
    "                    selected = servidorPreferido == opcaoServidor,\n"
    "                    onClick = {\n"
    "                        servidorPreferido = opcaoServidor\n"
    "                        if (opcaoServidor == null) {\n"
    "                            prefs.edit().remove(chaveServidor).apply()\n"
    "                        } else {\n"
    "                            prefs.edit()\n"
    "                                .putString(chaveServidor, opcaoServidor)\n"
    "                                .apply()\n"
    "                        }\n"
    "                    },\n"
    "                )\n"
    "                Text(\n"
    "                    text = opcaoServidor ?: stringResource(\n"
    "                        MR.strings\n"
    "                            .ink_servidor_automatico_maior_qualidade,\n"
    "                    ),\n"
    "                    style = MaterialTheme.typography.bodyLarge,\n"
    "                    modifier = Modifier.padding(top = 12.dp),\n"
    "                )\n"
    "            }\n"
    "        }\n"
    "        if (servidoresConhecidos.isEmpty()) {\n"
    "            Text(\n"
    "                text = stringResource(\n"
    "                    MR.strings.ink_servidores_aparecem_apos_episodio,\n"
    "                ),\n"
    "                style = MaterialTheme.typography.bodySmall,\n"
    "                color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
    "                modifier = Modifier.padding(\n"
    "                    horizontal = 16.dp,\n"
    "                    vertical = 4.dp,\n"
    "                ),\n"
    "            )\n"
    "        }\n"
    "        // INKVERSE pacote 177: \"Abrir site da fonte\"\n",
    "ink_servidor_preferido_desta_fonte",
)

# 5) Organizacao: trackers do torrent saem do
# Player interno pro grupo proprio Torrent, mesma
# chave, valor intacto.
trocar(
    PLAYER,
    "                    Preference.PreferenceItem.CustomPreference(\n"
    "                        title = stringResource(MR.strings.ink_trackers_extras_do_torrent),\n"
    "                    ) {\n"
    "                        EditorTextoPlayer(\n"
    "                            titulo = stringResource(MR.strings.ink_trackers_extras),\n"
    "                            chave = \"trackers_torrent\",\n"
    "                            ajuda = stringResource(MR.strings.ink_um_tracker_por_linha_udp_ou_http),\n"
    "                        )\n"
    "                    },\n"
    "                ),\n"
    "            ),\n"
    "            Preference.PreferenceGroup(\n"
    "                title = stringResource(MR.strings.ink_botoes_customizados_e_layout),\n",
    "                ),\n"
    "            ),\n"
    "            // INKVERSE pacote 298: organizacao das\n"
    "            // configuracoes; torrent com torrent. Os\n"
    "            // trackers extras sairam do Player interno\n"
    "            // pro grupo proprio, mesma chave de sempre:\n"
    "            // o valor ja colado continua valendo.\n"
    "            Preference.PreferenceGroup(\n"
    "                title = stringResource(MR.strings.ink_torrent),\n"
    "                preferenceItems = listOf(\n"
    "                    Preference.PreferenceItem.CustomPreference(\n"
    "                        title = stringResource(MR.strings.ink_trackers_extras_do_torrent),\n"
    "                    ) {\n"
    "                        EditorTextoPlayer(\n"
    "                            titulo = stringResource(MR.strings.ink_trackers_extras),\n"
    "                            chave = \"trackers_torrent\",\n"
    "                            ajuda = stringResource(MR.strings.ink_um_tracker_por_linha_udp_ou_http),\n"
    "                        )\n"
    "                    },\n"
    "                ),\n"
    "            ),\n"
    "            Preference.PreferenceGroup(\n"
    "                title = stringResource(MR.strings.ink_botoes_customizados_e_layout),\n",
    "torrent com torrent",
)

# 6) Textos novos nos tres idiomas.
TEXTOS = {
    "base": {
        "ink_servidor_preferido_desta_fonte":
            "Preferred server for this source",
        "ink_servidor_preferido_resumo":
            "Your choice wins when you tap an episode. "
            "Automatic enters the highest quality.",
        "ink_servidor_automatico_maior_qualidade":
            "Automatic (highest quality)",
        "ink_servidores_aparecem_apos_episodio":
            "The servers of this source appear here after "
            "you open an episode from it.",
        "ink_torrent": "Torrent",
    },
    "pt-rBR": {
        "ink_servidor_preferido_desta_fonte":
            "Servidor preferido desta fonte",
        "ink_servidor_preferido_resumo":
            "Sua escolha manda ao tocar no episódio. "
            "Automático entra na maior qualidade.",
        "ink_servidor_automatico_maior_qualidade":
            "Automático (maior qualidade)",
        "ink_servidores_aparecem_apos_episodio":
            "Os servidores desta fonte aparecem aqui "
            "depois que você abrir um episódio dela.",
        "ink_torrent": "Torrent",
    },
    "pt": {
        "ink_servidor_preferido_desta_fonte":
            "Servidor preferido desta fonte",
        "ink_servidor_preferido_resumo":
            "A sua escolha manda ao tocar no episódio. "
            "Automático entra na maior qualidade.",
        "ink_servidor_automatico_maior_qualidade":
            "Automático (maior qualidade)",
        "ink_servidores_aparecem_apos_episodio":
            "Os servidores desta fonte aparecem aqui "
            "depois de abrir um episódio dela.",
        "ink_torrent": "Torrent",
    },
}
for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    texto = ler(caminho)
    if texto.count('name="ink_tentar_de_novo"') != 1:
        print("Ancora nao unica em " + caminho)
        sys.exit(1)
    linhas = texto.splitlines(keepends=True)
    saida = []
    for linha in linhas:
        saida.append(linha)
        if 'name="ink_tentar_de_novo"' in linha:
            for nome, valor in textos.items():
                if 'name="' + nome + '"' not in texto:
                    saida.append(
                        '    <string name="' + nome + '">'
                        + valor
                        + "</string>\n"
                    )
    gravar(caminho, "".join(saida))

# 7) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-SERVIDOR-PREFERIDO-FONTE-298.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 298" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "servidor preferido de cada fonte" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra escolher o servidor preferido de cada fonte na engrenagem dela: tocar no episodio entra no servidor e na qualidade que voce escolheu; sem escolha, continua a maior qualidade. Os trackers do torrent ganharam grupo proprio nas configuracoes do player.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now pick the preferred server for each source in its gear screen: tapping an episode enters the server and quality you chose; with no choice, it stays the highest quality. Torrent trackers got their own group in the player settings.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 298 aplicado.")
