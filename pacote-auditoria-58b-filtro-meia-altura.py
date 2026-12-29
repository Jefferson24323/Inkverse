#!/usr/bin/env python3
# INKVERSE - auditoria 58b: filtro em meia-altura com
# rolagem visivel e coracao de favoritar na selecao
# (relatos dele 2026-12-29 01:42, 01:44 e 01:46).
# SUBSTITUI o pacote 58: subir este NO LUGAR do 58,
# depois do 57, sem subir os dois. Se o 58 ja tiver
# sido aplicado, este tambem converge pro mesmo
# resultado (reconhece os dois estados).
# Filtro: ele nao quer a folha abrindo toda. Agora ela
# abre em meia-altura (skipPartiallyExpanded = false),
# com alca, setinha e a dica "Arraste para cima para
# ver todos os filtros"; arrastar pra cima expande,
# pra baixo recolhe/fecha, tocar na alca alterna, e
# as opcoes rolam junto com a folha ate o fim, sem o
# teto de 320dp com rolagem aninhada que parecia
# cortado. Redefinir/salvar/Filtrar fixos no topo.
# Selecao: a grade/lista usava fillMaxSize dentro da
# Column e a barra "Adicionar a biblioteca" era medida
# com altura zero, fora da tela - ele selecionava 24
# e nao tinha onde tocar. Conteudo com weight(1f),
# barra sempre visivel embaixo, coracao de favoritar
# preenchido (igual ao dos detalhes) junto do mesmo
# nome, com a contagem: "Adicionar a biblioteca (24)".
# Salvar ja existia (pacote 14): sem duplicar, com
# aviso em portugues de quantos entraram.
# Aplicar SO DEPOIS do pacote 57, na ordem da leva.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)

# Cada edicao: arquivo, nome, lista de trechos de antes
# aceitos (estado original ou ja com o pacote 58) e o
# trecho de depois.
EDICOES = [
    (
        FONTE,
        "import da alca da folha",
        [
            """import androidx.compose.material3.Button
""",
        ],
        """import androidx.compose.material3.BottomSheetDefaults
import androidx.compose.material3.Button
""",
    ),
    (
        FONTE,
        "import do estado da folha (valor)",
        [
            """import androidx.compose.material3.RadioButton
import androidx.compose.material3.Surface
""",
        ],
        """import androidx.compose.material3.RadioButton
import androidx.compose.material3.SheetValue
import androidx.compose.material3.Surface
""",
    ),
    (
        FONTE,
        "import do estado da folha",
        [
            """import androidx.compose.material3.TriStateCheckbox
""",
        ],
        """import androidx.compose.material3.TriStateCheckbox
import androidx.compose.material3.rememberModalBottomSheetState
""",
    ),
    (
        FONTE,
        "import heightIn sem uso",
        [
            """import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
""",
        ],
        """import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
""",
    ),
    (
        FONTE,
        "carregando com peso na coluna",
        [
            """            carregando && animes.isEmpty() -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
""",
        ],
        """            carregando && animes.isEmpty() -> {
                // INKVERSE (auditoria 58): weight(1f) em vez
                // de fillMaxSize, senao o conteudo consome a
                // altura toda da Column e a barra de selecao
                // e medida com altura zero, fora da tela.
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth(),
                    contentAlignment = Alignment.Center,
                ) {
""",
    ),
    (
        FONTE,
        "erro com peso na coluna",
        [
            """                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(24.dp),
""",
        ],
        """                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .padding(24.dp),
""",
    ),
    (
        FONTE,
        "vazio com peso na coluna",
        [
            """            animes.isEmpty() -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
""",
        ],
        """            animes.isEmpty() -> {
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth(),
                    contentAlignment = Alignment.Center,
                ) {
""",
    ),
    (
        FONTE,
        "lista com peso na coluna",
        [
            """                        verticalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier.fillMaxSize(),
""",
        ],
        """                        verticalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth(),
""",
    ),
    (
        FONTE,
        "grade com peso na coluna",
        [
            """                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxSize(),
""",
        ],
        """                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth(),
""",
    ),
    (
        FONTE,
        "coracao de favoritar preenchido na barra",
        [
            """                            Icon(
                                imageVector = MaterialSymbols.Rounded.Favorite,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.primary,
                            )
""",
        ],
        """                            // INKVERSE (auditoria 58b): coracao
                            // de favoritar preenchido, igual ao
                            // dos detalhes, junto do nome.
                            Icon(
                                imageVector = MaterialSymbols
                                    .RoundedFilled.Favorite,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.primary,
                            )
""",
    ),
    (
        FONTE,
        "rotulo da barra com contagem",
        [
            """                        Text(
                            text = "Adicionar à biblioteca",
""",
        ],
        """                        Text(
                            text = "Adicionar à biblioteca (" +
                                selecionados.size + ")",
""",
    ),
    (
        FONTE,
        "folha de filtros em meia-altura arrastavel",
        [
            """    if (mostrarFiltros) {
        ModalBottomSheet(
            onDismissRequest = {
""",
            """    if (mostrarFiltros) {
        // INKVERSE (auditoria 58): sem isto a folha abre
        // so ate a metade da tela (estado padrao de
        // meia-expansao) e o filtro parece cortado.
        val estadoFolhaFiltros = rememberModalBottomSheetState(
            skipPartiallyExpanded = true,
        )
        ModalBottomSheet(
            sheetState = estadoFolhaFiltros,
            onDismissRequest = {
""",
        ],
        """    if (mostrarFiltros) {
        // INKVERSE (auditoria 58b): folha em meia-altura,
        // como ele pediu - nao abre toda. Arrastar a alca
        // pra cima expande, pra baixo recolhe ou fecha, e
        // a setinha com a dica mostra que tem mais filtro
        // rolando embaixo. Tocar na alca alterna tambem.
        val estadoFolhaFiltros = rememberModalBottomSheetState(
            skipPartiallyExpanded = false,
        )
        val escopoFolhaFiltros = rememberCoroutineScope()
        ModalBottomSheet(
            sheetState = estadoFolhaFiltros,
            dragHandle = {
                val expandida =
                    estadoFolhaFiltros.currentValue == SheetValue.Expanded
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            escopoFolhaFiltros.launch {
                                if (expandida) {
                                    estadoFolhaFiltros.partialExpand()
                                } else {
                                    estadoFolhaFiltros.expand()
                                }
                            }
                        }
                        .padding(bottom = 4.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    BottomSheetDefaults.DragHandle()
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = if (expandida) {
                                MaterialSymbols.Rounded.KeyboardArrowDown
                            } else {
                                MaterialSymbols.Rounded.KeyboardArrowUp
                            },
                            contentDescription = null,
                            modifier = Modifier.size(16.dp),
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Text(
                            text = if (expandida) {
                                "Arraste para baixo para recolher"
                            } else {
                                "Arraste para cima para ver todos os filtros"
                            },
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            },
            onDismissRequest = {
""",
    ),
    (
        FONTE,
        "folha de filtros sem encostar na barra de navegacao",
        [
            """            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .fillMaxHeight(0.9f)
                    .padding(horizontal = 16.dp),
            ) {
""",
        ],
        """            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .fillMaxHeight(0.9f)
                    .padding(horizontal = 16.dp)
                    .navigationBarsPadding(),
            ) {
""",
    ),
    (
        FONTE,
        "opcoes do filtro sem teto nem rolagem aninhada",
        [
            """            Column(
                modifier = Modifier
                    .heightIn(max = 320.dp)
                    .verticalScroll(rememberScrollState()),
            ) {
                opcoes.forEachIndexed { indice, opcao ->
""",
        ],
        """            // INKVERSE (auditoria 58): sem teto de altura
            // nem rolagem propria - as opcoes rolam junto
            // com a folha, ate o fim. Antes parava em
            // 320dp com rolagem aninhada e parecia cortado
            // na metade.
            Column(modifier = Modifier.fillMaxWidth()) {
                opcoes.forEachIndexed { indice, opcao ->
""",
    ),
]


def main() -> int:
    for arquivo, nome, antes_lista, depois in EDICOES:
        destino = RAIZ / arquivo
        if not destino.exists():
            print("ERRO: arquivo nao encontrado:", arquivo)
            return 1
        texto = destino.read_text(encoding="utf-8")
        if depois in texto:
            print("ja aplicado, pulando:", nome)
            continue
        aplicado = False
        for antes in antes_lista:
            if antes in texto:
                destino.write_text(
                    texto.replace(antes, depois, 1),
                    encoding="utf-8",
                )
                print("aplicado:", nome)
                aplicado = True
                break
        if not aplicado:
            print("ERRO: ancora nao encontrada em", arquivo, ":", nome)
            return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
