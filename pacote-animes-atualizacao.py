#!/usr/bin/env python3
# INKVERSE - Correcao da atualizacao fantasma nas extensoes de anime.
#
# Sobe este arquivo sozinho na raiz do repositorio (nenhum outro
# pacote*.py junto): o workflow "Aplicar pacote" roda, aplica, formata
# e commita, sem compilar. Depois rode o "Montar INKVERSE" de novo.
#
# Relato: depois de atualizar uma extensao de anime, ela continuava
# indicando atualizacao. Causas no AnimeBrowseTab.kt:
# 1. "temAtualizacao" era comparacao de texto (instalada != catalogo):
#    qualquer diferenca de formato, ou instalada MAIS NOVA que a do
#    catalogo, virava "atualizacao" pra sempre - atualizar reinstalava
#    a mesma (ou uma mais velha) e nunca limpava.
# 2. O check de instalada era um botao que REINSTALAVA a mesma versao:
#    tocar nele mostrava "O app foi atualizado" do Android e o check
#    continuava la, parecendo atualizacao pendente.
# 3. A dedup entre repositorios escolhia so pelo campo "code", que e
#    de cada repositorio; a entrada exibida/baixada tem que ser a de
#    maior VERSAO (ex.: Anime Fire 16.12 no yuzono x 16.16 no
#    ProjectNox - exibe e baixa a 16.16 do Nox, atualiza uma vez e
#    resolve). Repositorio oculto ja ficava fora do catalogo e
#    continua fora: nao gera atualizacao fantasma.
#
# O que corrige, sem desfazer a 2b e sem tocar no fluxo de manga:
# - Comparacao de versao por segmentos numericos (16.9 < 16.12 <
#   16.16), usada na dedup e na deteccao de atualizacao.
# - Atualizacao so quando a do catalogo e realmente mais nova que a
#   instalada; instalada igual ou mais nova mostra so o check.
# - Check de instalada nao e mais botao: nao reinstala ao tocar.
# Idempotente: rodar de novo nao duplica nem trava.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
CAMINHO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBrowseTab.kt"
)


def ler():
    arquivo = RAIZ / CAMINHO
    if not arquivo.exists():
        print(f"ERRO: nao achei {CAMINHO} - a fase 2b esta aplicada?")
        sys.exit(1)
    return arquivo, arquivo.read_text(encoding="utf-8")


def trocar(texto, antes, depois, rotulo):
    if depois in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    if antes not in texto:
        print(f"ERRO: trecho nao encontrado ({rotulo})")
        sys.exit(1)
    print(f"aplicando: {rotulo}")
    return texto.replace(antes, depois, 1)


def corrigir():
    arquivo, texto = ler()

    # 1. Comparacao de versao por segmentos numericos.
    texto = trocar(
        texto,
        """private fun rotuloIdioma(idioma: String): String = when (idioma) {""",
        """/**
 * Compara versoes por segmentos numericos (16.9 < 16.12 < 16.16).
 * Comparar como texto ou decimal quebra: "16.9" > "16.12" no texto e
 * 16.12 == 16.120 no decimal. Segmento nao numerico conta como 0.
 */
private fun compararVersoes(a: String, b: String): Int {
    val partesA = a.split('.', '-', '_').map { it.toIntOrNull() ?: 0 }
    val partesB = b.split('.', '-', '_').map { it.toIntOrNull() ?: 0 }
    for (i in 0 until maxOf(partesA.size, partesB.size)) {
        val diferenca = partesA.getOrElse(i) { 0 }
            .compareTo(partesB.getOrElse(i) { 0 })
        if (diferenca != 0) return diferenca
    }
    return 0
}

private fun rotuloIdioma(idioma: String): String = when (idioma) {""",
        "comparacao de versao por segmentos",
    )

    # 2. Dedup entre repositorios: fica a maior VERSAO (o "code" so
    # desempata), e e essa entrada - com o selo e o APK do
    # repositorio dela - que aparece e baixa. Repositorio oculto ja
    # nao entra na lista, entao nao gera atualizacao fantasma.
    texto = trocar(
        texto,
        """            // A mesma extensão pode estar em mais de um repositório:
            // fica só a versão de maior código.
            extensoes = todas
                .groupBy { it.pacote }
                .values
                .map { versoes -> versoes.maxByOrNull { it.codigo } ?: versoes.first() }""",
        """            // A mesma extensão pode estar em mais de um repositório:
            // fica só a de maior versão (o código só desempata), com
            // o selo e o APK do repositório dela. Atualizar baixa
            // essa e resolve de uma vez.
            extensoes = todas
                .groupBy { it.pacote }
                .values
                .map { versoes ->
                    versoes.maxWithOrNull { x, y ->
                        val porVersao = compararVersoes(x.versao, y.versao)
                        if (porVersao != 0) porVersao else x.codigo.compareTo(y.codigo)
                    } ?: versoes.first()
                }""",
        "dedup pela maior versao entre repositorios",
    )

    # 3. Atualizacao so quando a do catalogo e mais nova de verdade.
    texto = trocar(
        texto,
        """    val temAtualizacao = versaoInstalada != null && versaoInstalada != extensao.versao""",
        """    val temAtualizacao = versaoInstalada != null &&
        compararVersoes(extensao.versao, versaoInstalada) > 0""",
        "atualizacao so se o catalogo for mais novo",
    )

    # 4. Check de instalada nao reinstala ao tocar.
    texto = trocar(
        texto,
        """            versaoInstalada != null && !temAtualizacao -> {
                IconButton(onClick = { estado.instalar(context, escopo, extensao) }) {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                        contentDescription = "Instalada. Toque para reinstalar",
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }""",
        """            versaoInstalada != null && !temAtualizacao -> {
                Box(
                    modifier = Modifier.size(48.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                        contentDescription = "Instalada",
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }""",
        "check de instalada sem reinstalar",
    )

    arquivo.write_text(texto, encoding="utf-8")
    print("Pacote de atualizacao de anime aplicado.")


if __name__ == "__main__":
    corrigir()
