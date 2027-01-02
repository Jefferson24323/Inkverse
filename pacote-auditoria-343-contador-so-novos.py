# Pacote 343 - contador da selecao so com
# os titulos novos.
#
# Print dele de 2027-01-02: fonte de anime
# com 418 selecionados e o botao
# "Adicionar a biblioteca (418)":
# "Tem que corrigir o contador a pessoa
# vai achar que add essa quantidade toda
# sem ter add". Complementos dele:
# "Nao precisa de quantos ja estao salvo"
# e "No anizen nao tem isso".
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la o
# botao de adicionar em lote nao traz
# numero nenhum (so "Add to library") e o
# aviso depois nao conta quantos ja
# estavam salvos; o contador da barra e o
# da selecao. Nao existe contador
# prometendo adicionar o que ja esta na
# biblioteca.
#
# Causa aqui: o botao somava a selecao
# inteira, incluindo titulo ja salvo que
# estava visivel na grade (ocultar
# desligado ou Mostrar), e o aviso depois
# dizia quantos ja estavam. Quem usa lia
# 418 e achava que tinha adicionado 418.
#
# Entrou, do jeito que ele pediu: o
# contador da barra e o do botao mostram
# so quantos vao ser adicionados de
# verdade (selecionado, ja conferido na
# biblioteca e fora dela, reusando a
# consulta do pacote 342), sem dizer
# quantos ja estao salvos em lugar
# nenhum. O aviso depois diz so quantos
# entraram; se nenhum e novo, diz que
# nao ha titulo novo pra adicionar, e o
# botao fica desligado com zero novo. A
# selecao em si nao muda: selecionar
# tudo continua so nos visiveis (342) e
# Categorias continua valendo pra
# selecao inteira. O manga nao tem
# selecao em lote na fonte (toque longo
# adiciona um por vez), entao nao muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 342\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 342 ainda nao aplicado; abortando sem escrever.")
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


FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)
BASE = "i18n/src/commonMain/moko-resources/base/strings.xml"
PTBR = "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml"
PT = "i18n/src/commonMain/moko-resources/pt/strings.xml"

# 1) Import do stringResource com receptor
#    Context, pro aviso dentro da
#    corrotina (licao do 255/256). Convive
#    com o do Compose, igual a outros
#    arquivos da casa.
editar(
    FONTE,
    """import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
""",
    """import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
""",
)

# 2) Contador so dos novos: selecionado,
#    ja conferido e fora da biblioteca.
editar(
    FONTE,
    """    fun alternarSelecao(anime: SAnime) {
""",
    """    // INKVERSE pacote 343: contador so dos
    // novos. Print dele com 418 selecionados
    // e o botao prometendo adicionar os 418,
    // incluindo ja salvo visivel na grade:
    // "a pessoa vai achar que add essa
    // quantidade toda sem ter add". Ele
    // pediu so quantos vao ser adicionados
    // de verdade, sem dizer quantos ja
    // estao salvos, igual ao AniZen, onde
    // esse contador enganando nao existe
    // (Apache 2.0, adaptado com credito).
    // Titulo ainda nao conferido nao entra
    // na conta ate a consulta voltar.
    val novosSelecionados = remember(
        selecionados,
        estadoBiblioteca,
    ) {
        selecionados.count {
            it in estadoBiblioteca.conferidas &&
                it !in urlsBiblioteca
        }
    }

    fun alternarSelecao(anime: SAnime) {
""",
)

# 3) Aviso depois so com quantos
#    entraram, sem contar ja salvos.
editar(
    FONTE,
    """        escopo.launch {
            var novos = 0
            var jaEstavam = 0
            try {
                escolhidos.forEach { anime ->
                    if (AnimeBanco.adicionarBibliotecaComCategorias(
                            context,
                            fonteId,
                            anime,
                            categoriaIds,
                        )
                    ) {
                        novos++
                    } else {
                        jaEstavam++
                    }
                }
                context.toast(
                    when {
                        jaEstavam == 0 ->
                            "$novos anime(s) adicionado(s) à biblioteca."
                        novos == 0 ->
                            "Todos já estavam na biblioteca."
                        else ->
                            "$novos adicionado(s); " +
                                "$jaEstavam já estava(m) na biblioteca."
                    },
                )
""",
    """        escopo.launch {
            var novos = 0
            try {
                escolhidos.forEach { anime ->
                    if (AnimeBanco.adicionarBibliotecaComCategorias(
                            context,
                            fonteId,
                            anime,
                            categoriaIds,
                        )
                    ) {
                        novos++
                    }
                }
                // INKVERSE pacote 343: aviso so
                // com quantos entraram, sem dizer
                // quantos ja estavam salvos, como
                // ele pediu e igual ao AniZen.
                context.toast(
                    when {
                        novos > 0 -> context.stringResource(
                            MR.strings
                                .ink_novos_adicionados_biblioteca,
                            novos,
                        )
                        categoriaIds.isNotEmpty() ->
                            context.stringResource(
                                MR.strings.ink_categorias_salvas,
                            )
                        else -> context.stringResource(
                            MR.strings.ink_nenhum_novo_adicionar,
                        )
                    },
                )
""",
)

# 4) Contador da barra so dos novos.
editar(
    FONTE,
    """                    text = if (modoSelecao) {
                        selecionados.size.toString()
""",
    """                    text = if (modoSelecao) {
                        // INKVERSE pacote 343: so os
                        // novos, nao a selecao inteira.
                        novosSelecionados.toString()
""",
)

# 5) Botao so com os novos, desligado
#    quando nenhum e novo.
editar(
    FONTE,
    """                        modifier = Modifier
                            .weight(1f)
                            .clickable(enabled = !salvandoSelecao) {
                                salvarSelecionados()
                            }
                            .padding(vertical = 10.dp),
""",
    """                        modifier = Modifier
                            .weight(1f)
                            .clickable(
                                enabled = !salvandoSelecao &&
                                    novosSelecionados > 0,
                            ) {
                                salvarSelecionados()
                            }
                            .padding(vertical = 10.dp),
""",
)

editar(
    FONTE,
    """                        Text(
                            text = "Adicionar à biblioteca (" +
                                selecionados.size + ")",
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary,
                        )
""",
    """                        Text(
                            // INKVERSE pacote 343: so
                            // quantos vao entrar de
                            // verdade, sem contar ja
                            // salvo.
                            text = stringResource(
                                MR.strings
                                    .ink_adicionar_novos_biblioteca,
                                novosSelecionados,
                            ),
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary,
                        )
""",
)

# 6) Textos novos nos tres idiomas.
editar(
    BASE,
    """    <string name="ink_adicionar_a_biblioteca">Add to library</string>
""",
    """    <string name="ink_adicionar_a_biblioteca">Add to library</string>
    <string name="ink_adicionar_novos_biblioteca">Add to library (%1$d new)</string>
    <string name="ink_novos_adicionados_biblioteca">%1$d anime added to your library.</string>
    <string name="ink_nenhum_novo_adicionar">No new titles to add.</string>
    <string name="ink_categorias_salvas">Categories saved.</string>
""",
)

for caminho in (PTBR, PT):
    editar(
        caminho,
        """    <string name="ink_adicionar_a_biblioteca">Adicionar à biblioteca</string>
""",
        """    <string name="ink_adicionar_a_biblioteca">Adicionar à biblioteca</string>
    <string name="ink_adicionar_novos_biblioteca">Adicionar à biblioteca (%1$d novo(s))</string>
    <string name="ink_novos_adicionados_biblioteca">%1$d anime(s) adicionado(s) à biblioteca.</string>
    <string name="ink_nenhum_novo_adicionar">Nenhum título novo pra adicionar.</string>
    <string name="ink_categorias_salvas">Categorias salvas.</string>
""",
    )

# 7) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-CONTADOR-NOVOS-343.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Contador da selecao so com os novos (343)\n"
        "\n"
        "Print dele de 2027-01-02: 418\n"
        "selecionados e o botao Adicionar a\n"
        "biblioteca (418). Ele: a pessoa vai\n"
        "achar que adicionou essa quantidade\n"
        "toda sem ter adicionado; nao precisa\n"
        "de quantos ja estao salvos; no\n"
        "AniZen nao tem isso. AniZen conferido\n"
        "no repositorio (Apache 2.0, adaptar\n"
        "com credito): o botao de adicionar\n"
        "em lote nao traz numero e o aviso\n"
        "depois nao conta ja salvos.\n"
        "\n"
        "Causa: o botao somava a selecao\n"
        "inteira, incluindo ja salvo visivel\n"
        "na grade, e o aviso dizia quantos ja\n"
        "estavam. Agora o contador da barra e\n"
        "o do botao mostram so quantos vao\n"
        "ser adicionados de verdade\n"
        "(selecionado, conferido e fora da\n"
        "biblioteca, consulta do pacote 342),\n"
        "sem dizer quantos ja estao salvos em\n"
        "lugar nenhum. O aviso diz so quantos\n"
        "entraram; nenhum novo diz que nao ha\n"
        "titulo novo pra adicionar e o botao\n"
        "fica desligado com zero novo.\n"
        "Categorias continua valendo pra\n"
        "selecao inteira. Manga nao tem\n"
        "selecao em lote na fonte e nao muda.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 343" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 343\n"
        "- Contador da selecao so com os novos,\n"
        "  print dele de 2027-01-02 com 418\n"
        "  selecionados e o botao prometendo\n"
        "  adicionar os 418: a pessoa vai\n"
        "  achar que adicionou tudo sem ter\n"
        "  adicionado. Ele pediu so quantos\n"
        "  vao ser adicionados de verdade, sem\n"
        "  dizer quantos ja estao salvos, e\n"
        "  lembrou que no AniZen nao tem isso\n"
        "  (conferido: botao sem numero e aviso\n"
        "  sem contar ja salvos, Apache 2.0\n"
        "  com credito). Contador da barra e\n"
        "  do botao so com selecionado\n"
        "  conferido e fora da biblioteca\n"
        "  (consulta do 342), botao desligado\n"
        "  com zero novo, aviso so com quantos\n"
        "  entraram. Textos novos nos tres\n"
        "  idiomas. Manga sem selecao em lote\n"
        "  na fonte, nao muda.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O contador de adicionar em lote agora mostra só os títulos novos"
if guarda not in texto:
    item = (
        "- " + guarda + " que vão entrar de verdade na "
        "biblioteca, sem contar os que você já tinha salvo: "
        "selecionar muitos títulos não promete mais adicionar "
        "todos de uma vez.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The batch-add counter now shows only the new titles" not in texto:
    item = (
        "- The batch-add counter now shows only the new titles "
        "that will really enter your library, without counting "
        "the ones you had already saved: selecting many titles "
        "no longer promises to add them all at once.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 343 aplicado.")
