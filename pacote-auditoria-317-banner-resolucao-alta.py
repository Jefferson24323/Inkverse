# Pacote 317 - banner do Inicio em resolucao
# mais alta. Ele mandou o print do Inicio com
# o banner grande circulado e perguntou se da
# pra deixar Full HD ou mais alta resolucao.
#
# De onde vem a imagem: o heroi grande dos
# layouts de streaming usa os animes da
# temporada do AniList, e a consulta pedia so
# coverImage { large }, a capa media, esticada
# numa tela inteira. Agora pede a maior que o
# AniList tem (extraLarge, com large de
# reserva) e tambem a imagem larga
# (bannerImage), usada nos cartoes paisagem.
# O pedido ao Coil vai com tamanho de tela
# cheia e precisao exata, pra nao decodificar
# menor que a fonte. Cache antigo sem a capa
# maior nao vale mais: busca de novo, com o
# antigo de reserva se a rede falhar.
#
# Limite honesto: resolucao nao se inventa.
# Se a fonte so tem imagem pequena, ela
# continua pequena; o corte e o enquadramento
# sao os mesmos, sem esticar alem do que a
# imagem aguenta alem do corte de tela cheia
# que ja existia. No layout INKVERSE, o banner
# Em alta mostra a capa do manga em tamanho
# de cartao e o Coil ja decodifica no tamanho
# da tela; a capa vem da fonte, sem variante
# maior conhecida, entao nao muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 316" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 316 ainda nao aplicado; abortando sem escrever.")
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


TEMPORADA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimesTemporada.kt"
)
LAYOUTS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "inicio/InicioLayouts.kt"
)

# 1) Temporada guarda tambem a imagem larga.
editar(
    TEMPORADA,
    """data class AnimeTemporada(
    val titulo: String,
    val tituloBusca: String,
    val capa: String?,
""",
    """data class AnimeTemporada(
    val titulo: String,
    val tituloBusca: String,
    val capa: String?,
    // INKVERSE pacote 317: imagem larga do
    // AniList pros cartoes paisagem do Inicio.
    val banner: String? = null,
""",
)

# 2) Cache de antes da capa maior nao vale:
#    busca de novo, antigo so de reserva.
editar(
    TEMPORADA,
    """        if (!forcar && guardado != null &&
            System.currentTimeMillis() - quando < VALIDADE_MS
        ) {
""",
    """        if (!forcar && guardado != null &&
            guardado.contains("extraLarge") &&
            System.currentTimeMillis() - quando < VALIDADE_MS
        ) {
""",
)

# 3) Consulta pede a maior capa e a larga.
editar(
    TEMPORADA,
    '"coverImage { large } format episodes " +',
    '"coverImage { extraLarge large } " +\n'
    '            "bannerImage format episodes " +',
)

# 4) Leitura: maior capa primeiro, larga junto.
editar(
    TEMPORADA,
    """                    capa = midia.optJSONObject("coverImage")
                        ?.optString("large")
                        ?.takeIf { it.isNotBlank() },
""",
    """                    capa = midia.optJSONObject("coverImage")
                        ?.let { capas ->
                            capas.optString("extraLarge")
                                .takeIf {
                                    it.isNotBlank() && it != "null"
                                }
                                ?: capas.optString("large")
                                    .takeIf {
                                        it.isNotBlank() &&
                                            it != "null"
                                    }
                        },
                    banner = midia.optString("bannerImage")
                        .takeIf {
                            it.isNotBlank() && it != "null"
                        },
""",
)

# 5) Pedido de imagem do banner com tamanho
#    de tela e precisao exata.
editar(
    LAYOUTS,
    "import coil3.compose.AsyncImage\n",
    "import coil3.compose.AsyncImage\n"
    "import coil3.request.ImageRequest\n"
    "import coil3.size.Precision\n",
)
editar(
    LAYOUTS,
    """@Composable
private fun HeroiStreaming(
""",
    """// INKVERSE pacote 317: pedido da imagem do
// banner com tamanho de tela cheia e precisao
// exata, pra decodificar na maior resolucao
// que a fonte tem, sem reduzir por baixo.
// So o banner pede grande; o resto da tela
// continua no tamanho do cartao, com o cache
// do Coil guardando a imagem ja baixada.
@Composable
private fun lembrarPedidoImagemBanner(
    url: String?,
    largura: Int,
    altura: Int,
): ImageRequest {
    val contexto = LocalContext.current
    return remember(url, largura, altura) {
        ImageRequest.Builder(contexto)
            .data(url)
            .size(largura, altura)
            .precision(Precision.EXACT)
            .build()
    }
}

@Composable
private fun HeroiStreaming(
""",
)

# 6) Heroi grande usa o pedido de tela cheia.
editar(
    LAYOUTS,
    """                    if (!anime.capa.isNullOrBlank()) {
                        AsyncImage(
                            model = anime.capa,
""",
    """                    if (!anime.capa.isNullOrBlank()) {
                        AsyncImage(
                            model = lembrarPedidoImagemBanner(
                                anime.capa,
                                1080,
                                1920,
                            ),
""",
)

# 7) Cartao paisagem usa a imagem larga, com
#    pedido no tamanho do cartao em tela
#    cheia de largura; retrato usa a capa
#    maior que a temporada ja traz.
editar(
    LAYOUTS,
    """                        if (!anime.capa.isNullOrBlank()) {
                            AsyncImage(
                                model = anime.capa,
""",
    """                        val imagemCartao = if (paisagem) {
                            anime.banner ?: anime.capa
                        } else {
                            anime.capa
                        }
                        if (!imagemCartao.isNullOrBlank()) {
                            AsyncImage(
                                model = lembrarPedidoImagemBanner(
                                    imagemCartao,
                                    if (paisagem) 1280 else 720,
                                    if (paisagem) 720 else 1080,
                                ),
""",
)

# 8) Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-BANNER-RESOLUCAO-317.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# INKVERSE - banner em resolucao alta (pacote 317)\n"
        "\n"
        "Ele mandou o print do Inicio com o banner\n"
        "grande circulado em 2027-01-01 20:21 e\n"
        "perguntou se da pra deixar Full HD ou\n"
        "mais alta resolucao.\n"
        "\n"
        "De onde vem a imagem: o heroi grande dos\n"
        "layouts de streaming usa os animes da\n"
        "temporada do AniList (pacote 98), e a\n"
        "consulta pedia so coverImage { large },\n"
        "a capa media, esticada em tela cheia.\n"
        "\n"
        "O que mudou:\n"
        "\n"
        "- A consulta pede coverImage\n"
        "  { extraLarge large } e bannerImage.\n"
        "  A capa guardada e a maior, com a media\n"
        "  de reserva; a imagem larga fica\n"
        "  guardada junto.\n"
        "- Cache de antes, sem a capa maior, nao\n"
        "  vale mais: busca de novo na abertura,\n"
        "  com o cache antigo de reserva se a\n"
        "  rede falhar.\n"
        "- O heroi pede a imagem ao Coil com\n"
        "  tamanho 1080x1920 e precisao exata,\n"
        "  pra decodificar na maior resolucao\n"
        "  que a fonte tem. Cartao paisagem usa\n"
        "  a imagem larga em 1280x720; retrato,\n"
        "  a capa maior em 720x1080. So o banner\n"
        "  pede grande, com o cache do Coil;\n"
        "  o resto da tela nao pesa mais.\n"
        "\n"
        "Limite honesto: resolucao nao se inventa.\n"
        "A maior capa do AniList ainda e menor\n"
        "que a tela cheia do aparelho, entao o\n"
        "heroi melhora muito mas nao vira Full HD\n"
        "de verdade; fonte que so tem imagem\n"
        "pequena continua pequena, com o mesmo\n"
        "corte e enquadramento de antes. No\n"
        "layout INKVERSE, o banner Em alta mostra\n"
        "a capa do manga em tamanho de cartao e\n"
        "o Coil ja decodifica no tamanho da\n"
        "tela; a capa vem da fonte, sem variante\n"
        "maior conhecida, entao nao muda.\n",
        encoding="utf-8",
    )

# 9) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O banner grande do Início ficou mais nítido"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": agora ele usa a maior "
        "imagem que a fonte tem, em vez da média "
        "esticada na tela cheia. Onde a fonte só "
        "tem imagem pequena, continua pequena, "
        "sem inventar resolução.\n",
        1,
    )
if "The big Home banner got sharper" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The big Home banner got sharper: it "
        "now uses the largest image the source "
        "has, instead of the medium one stretched "
        "full screen. Where the source only has "
        "a small image, it stays small, with no "
        "invented resolution.\n",
        1,
    )
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 317" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 317\n"
        "- Banner do Inicio em resolucao mais alta:\n"
        "  a temporada do AniList pedia so a capa\n"
        "  media (large) pro heroi de tela cheia\n"
        "  dos layouts de streaming. Agora pede a\n"
        "  maior (extraLarge, large de reserva) e\n"
        "  a imagem larga (bannerImage), usada\n"
        "  nos cartoes paisagem; cache antigo sem\n"
        "  a capa maior busca de novo, com o\n"
        "  antigo de reserva. Heroi e cartoes\n"
        "  pedem ao Coil com tamanho de tela e\n"
        "  precisao exata, so o banner pede\n"
        "  grande, com cache. Limite honesto: a\n"
        "  maior capa do AniList ainda e menor\n"
        "  que a tela cheia, melhora sem virar\n"
        "  Full HD de verdade; fonte pequena\n"
        "  continua pequena. Banner Em alta do\n"
        "  layout INKVERSE ja decodifica no\n"
        "  tamanho do cartao e nao muda.\n",
        encoding="utf-8",
    )

print("Pacote 317 aplicado.")
