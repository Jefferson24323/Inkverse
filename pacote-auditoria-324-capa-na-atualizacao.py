# Pacote 324 - atualizar a biblioteca carrega
# a capa que falta, nos dois lados.
# Ele mandou print em 2027-01-01 21:43 da
# Biblioteca de animes atualizando, com varios
# cartoes sem capa, so o fundo escuro e o
# titulo, e disse: "Quando atualizar a
# biblioteca pode carregar a capa".
#
# Causa, conferida no codigo: no anime, a
# atualizacao pedia so os episodios
# (fetchDetails = false), entao titulo que
# entrou sem capa ficava sem capa pra sempre,
# mesmo a fonte tendo a imagem nos detalhes.
# No manga, os detalhes ja eram buscados na
# atualizacao, mas a capa que vinha era jogada
# fora quando a opcao de atualizar metadados
# estava desligada.
#
# Correcao, sem pesar a rodada de 94960:
# anime sem capa pede os detalhes junto na
# mesma chamada e grava so a capa, so se ela
# faltava; quem ja tem capa nao busca nada a
# mais. Se buscar detalhes falhar, tenta de
# novo so os episodios, pra capa nao derrubar
# a atualizacao do titulo. Manga sem capa
# aproveita a capa que ja veio nos detalhes,
# sem ligar a atualizacao de metadados
# inteira. Capa personalizada nao e tocada.
# Limite honesto: se a fonte nao tem capa, ou
# devolve endereco quebrado, o cartao continua
# sem imagem; o app nao inventa capa.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 323" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 323 ainda nao aplicado; abortando sem escrever.")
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
ANIME_SQ = "data/src/main/sqldelight/tachiyomi/data/anime.sq"
MANGA_REMOTO = (
    "app/src/main/java/mihon/domain/source/"
    "interactor/UpdateMangaFromRemote.kt"
)

# 1) Anime sem capa pede os detalhes junto e
#    grava a capa que vier, antes de qualquer
#    retorno por episodio igual (323) ou lista
#    vazia. Quem ja tem capa nao muda nada.
editar(
    ATUALIZACOES,
    "        val base = SAnime.create().apply {\n"
    "            url = anime.url\n"
    "            title = anime.titulo\n"
    "            thumbnail_url = anime.capa\n"
    "        }\n"
    "        val resultado = chamarFonte {\n"
    "            withContext(Dispatchers.IO) {\n"
    "                carregada.fonte.getAnimeEpisodeUpdate(\n"
    "                    anime = base,\n"
    "                    episodes = emptyList(),\n"
    "                    fetchDetails = false,\n"
    "                    fetchEpisodes = true,\n"
    "                )\n"
    "            }\n"
    "        }\n",
    "        val base = SAnime.create().apply {\n"
    "            url = anime.url\n"
    "            title = anime.titulo\n"
    "            thumbnail_url = anime.capa\n"
    "        }\n"
    "        // INKVERSE pacote 324: titulo sem capa\n"
    "        // pede os detalhes junto na mesma\n"
    "        // chamada, pra capa vir na atualizacao\n"
    "        // da biblioteca. Quem ja tem capa nao\n"
    "        // busca nada a mais, entao a rodada de\n"
    "        // 94960 nao pesa por causa de capa.\n"
    "        val semCapa = anime.capa.isNullOrBlank()\n"
    "        suspend fun buscar(comDetalhes: Boolean) =\n"
    "            chamarFonte {\n"
    "                withContext(Dispatchers.IO) {\n"
    "                    carregada.fonte.getAnimeEpisodeUpdate(\n"
    "                        anime = base,\n"
    "                        episodes = emptyList(),\n"
    "                        fetchDetails = comDetalhes,\n"
    "                        fetchEpisodes = true,\n"
    "                    )\n"
    "                }\n"
    "            }\n"
    "        val resultado = try {\n"
    "            buscar(semCapa)\n"
    "        } catch (e: CancellationException) {\n"
    "            throw e\n"
    "        } catch (e: Throwable) {\n"
    "            // Detalhes quebrados nao derrubam a\n"
    "            // atualizacao: tenta so os episodios,\n"
    "            // como era antes deste pacote.\n"
    "            if (!semCapa) throw e\n"
    "            buscar(false)\n"
    "        }\n"
    "        if (semCapa) {\n"
    "            val capaNova = resultado.anime\n"
    "                .thumbnail_url?.trim()\n"
    "            if (!capaNova.isNullOrBlank()) {\n"
    "                runCatching {\n"
    "                    AnimeBanco.gravarCapaFaltando(\n"
    "                        context,\n"
    "                        anime.id,\n"
    "                        capaNova,\n"
    "                    )\n"
    "                }\n"
    "            }\n"
    "        }\n",
)

# 2) Gravacao da capa no banco do anime: so
#    preenche onde faltava, sem tocar em capa
#    personalizada nem no resto do titulo.
editar(
    BANCO,
    "    /**\n"
    "     * Salva na biblioteca ja atribuindo as categorias escolhidas\n",
    "    // INKVERSE pacote 324: grava a capa que a\n"
    "    // atualizacao da biblioteca achou, so onde\n"
    "    // ela faltava. Capa que ja existe e capa\n"
    "    // personalizada ficam como estao.\n"
    "    suspend fun gravarCapaFaltando(\n"
    "        context: Context,\n"
    "        animeId: Long,\n"
    "        capa: String,\n"
    "    ) {\n"
    "        if (animeId < 0 || capa.isBlank()) return\n"
    "        banco(context).animeQueries\n"
    "            .setAnimeCoverIfMissing(\n"
    "                thumbnailUrl = capa,\n"
    "                id = animeId,\n"
    "            )\n"
    "    }\n"
    "\n"
    "    /**\n"
    "     * Salva na biblioteca ja atribuindo as categorias escolhidas\n",
)

# 3) Consulta nova, sem migracao: so consulta,
#    nenhuma coluna nova. Capa personalizada em
#    branco nao pode esconder a capa achada.
editar(
    ANIME_SQ,
    "getAnimeCustomCover:\n"
    "SELECT custom_thumbnail_url\n"
    "FROM anime\n"
    "WHERE source_id = :sourceId AND url = :url;\n",
    "getAnimeCustomCover:\n"
    "SELECT custom_thumbnail_url\n"
    "FROM anime\n"
    "WHERE source_id = :sourceId AND url = :url;\n"
    "\n"
    "-- INKVERSE pacote 324: capa achada na\n"
    "-- atualizacao da biblioteca, so onde\n"
    "-- faltava. Personalizada em branco vira\n"
    "-- nula pra nao esconder a capa achada;\n"
    "-- personalizada de verdade nao e tocada.\n"
    "setAnimeCoverIfMissing:\n"
    "UPDATE anime\n"
    "SET thumbnail_url = :thumbnailUrl,\n"
    "    custom_thumbnail_url = CASE\n"
    "        WHEN trim(coalesce(custom_thumbnail_url, '')) = ''\n"
    "        THEN NULL\n"
    "        ELSE custom_thumbnail_url\n"
    "    END\n"
    "WHERE id = :id\n"
    "    AND (thumbnail_url IS NULL\n"
    "        OR trim(thumbnail_url) = '');\n",
)

# 4) Manga sem capa aproveita a capa que ja
#    veio nos detalhes da atualizacao, mesmo
#    com a opcao de metadados desligada. So a
#    capa muda; titulo, autor e o resto seguem
#    a opcao dele.
editar(
    MANGA_REMOTO,
    "                val remoteManga = if (updateDetails) {\n"
    "                    fetchedManga\n"
    "                } else {\n"
    "                    manga.toSManga().apply { memo = fetchedManga.memo }\n"
    "                }\n",
    "                val remoteManga = if (updateDetails) {\n"
    "                    fetchedManga\n"
    "                } else {\n"
    "                    manga.toSManga().apply {\n"
    "                        memo = fetchedManga.memo\n"
    "                        // INKVERSE pacote 324: manga sem\n"
    "                        // capa aproveita a capa que ja\n"
    "                        // veio nos detalhes, sem ligar a\n"
    "                        // atualizacao de metadados\n"
    "                        // inteira. Quem ja tem capa nao\n"
    "                        // troca nada.\n"
    "                        if (thumbnail_url.isNullOrBlank() &&\n"
    "                            !fetchedManga.thumbnail_url\n"
    "                                .isNullOrBlank()\n"
    "                        ) {\n"
    "                            thumbnail_url =\n"
    "                                fetchedManga.thumbnail_url\n"
    "                        }\n"
    "                    }\n"
    "                }\n",
)

# 5) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-CAPA-ATUALIZACAO-324.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Capa na atualizacao da biblioteca (324)\n"
        "\n"
        "Ele mandou a Biblioteca de animes\n"
        "atualizando com varios cartoes sem capa,\n"
        "so o fundo escuro e o titulo, e pediu:\n"
        "\"Quando atualizar a biblioteca pode\n"
        "carregar a capa\".\n"
        "\n"
        "Causa: no anime, a atualizacao pedia so\n"
        "os episodios (fetchDetails = false),\n"
        "entao titulo que entrou sem capa ficava\n"
        "sem capa pra sempre. No manga, os\n"
        "detalhes ja eram buscados, mas a capa\n"
        "era descartada quando a opcao de\n"
        "atualizar metadados estava desligada.\n"
        "\n"
        "Correcao: anime sem capa pede os\n"
        "detalhes junto na mesma chamada e grava\n"
        "so a capa, so onde faltava, antes de\n"
        "qualquer retorno por lista igual ou\n"
        "vazia; se os detalhes falharem, tenta de\n"
        "novo so os episodios. Manga sem capa\n"
        "aproveita a capa que ja veio, sem mudar\n"
        "titulo nem metadados. Quem ja tem capa\n"
        "nao busca nada a mais nos dois lados, e\n"
        "capa personalizada nao e tocada. Sem\n"
        "migracao: a consulta nova so grava.\n"
        "\n"
        "Limite honesto: fonte sem capa, ou com\n"
        "endereco de capa quebrado, continua sem\n"
        "imagem no cartao. O app nao inventa\n"
        "capa, e conferir imagem por imagem de\n"
        "94960 titulos pesaria a rodada inteira.\n",
        encoding="utf-8",
    )

# 6) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Atualizar a biblioteca agora carrega a capa que falta"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ", em mangás e animes: "
        "título sem capa busca a capa na fonte "
        "durante a atualização, e quem já tem "
        "capa não muda nada.\n",
        1,
    )
if "Updating the library now loads the missing cover" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Updating the library now loads the "
        "missing cover, for manga and anime: a "
        "title without a cover fetches it from "
        "the source during the update, and titles "
        "that already have one do not change.\n",
        1,
    )
texto = texto.replace("nada.\n\n\n", "nada.\n\n")
texto = texto.replace("change.\n\n\n", "change.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 324" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 324\n"
        "- Capa na atualizacao da biblioteca:\n"
        "  print dele com cartoes sem capa na\n"
        "  Biblioteca de animes atualizando. No\n"
        "  anime a atualizacao pedia so episodios\n"
        "  (fetchDetails = false) e titulo sem\n"
        "  capa ficava sem capa pra sempre; no\n"
        "  manga os detalhes ja vinham, mas a\n"
        "  capa era descartada com a opcao de\n"
        "  metadados desligada. Agora anime sem\n"
        "  capa pede os detalhes junto e grava so\n"
        "  a capa onde faltava, com nova tentativa\n"
        "  so de episodios se os detalhes\n"
        "  falharem, e manga sem capa aproveita a\n"
        "  capa que ja veio. Quem ja tem capa nao\n"
        "  busca nada a mais; capa personalizada\n"
        "  nao e tocada. Consulta nova sem\n"
        "  migracao.\n",
        encoding="utf-8",
    )

print("Pacote 324 aplicado.")
