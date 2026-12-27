#!/usr/bin/env python3
# INKVERSE - Notas da versao formatadas na tela "Nova versao disponivel".
#
# Causa: o campo "novidades" do workflow Montar INKVERSE e de uma linha
# so, entao ao colar o texto as quebras de linha viram espacos e o corpo
# da release fica gravado achatado (a v3.0 tem zero quebras de linha).
# A tela ja renderiza markdown; faltava o texto chegar com quebras.
#
# Correcao so no app (ReleaseServiceImpl): normaliza as notas antes
# de mostrar. O workflow Montar INKVERSE fica como esta, porque o
# "Aplicar pacote" nao tem permissao para alterar workflows.
#
# Idempotente: rodar de novo nao duplica.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()


def editar(caminho, antigo, novo, marcador):
    arquivo = RAIZ / caminho
    texto = arquivo.read_text(encoding="utf-8")
    if marcador in texto:
        print(f"ja aplicado: {caminho}")
        return
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado em {caminho}")
        sys.exit(1)
    arquivo.write_text(texto.replace(antigo, novo, 1), encoding="utf-8")
    print(f"aplicado: {caminho}")


def corrigir_app():
    caminho = "data/src/main/java/tachiyomi/data/release/ReleaseServiceImpl.kt"
    editar(
        caminho,
        """            info = release.info.substringBeforeLast("<!-->").replace(gitHubUsernameMentionRegex) { mention ->
                "[${mention.value}](https://github.com/${mention.value.substring(1)})"
            },""",
        """            info = formatarNotasVersao(
                release.info.substringBeforeLast("<!-->").replace(gitHubUsernameMentionRegex) { mention ->
                    "[${mention.value}](https://github.com/${mention.value.substring(1)})"
                },
            ),""",
        "info = formatarNotasVersao(",
    )

    # Acrescenta a funcao de normalizacao no fim do arquivo.
    arquivo = RAIZ / caminho
    texto = arquivo.read_text(encoding="utf-8")
    if "private fun formatarNotasVersao" not in texto:
        funcao = '''
/**
 * INKVERSE: as notas coladas no campo de uma linha do workflow de
 * release chegam achatadas (sem quebras de linha, itens separados
 * por "•"). Reconstrói a formatação para a tela de atualização
 * mostrar títulos, itens e respiro entre seções. Notas que já vêm
 * em markdown (títulos com #, listas com -) passam intactas.
 */
private fun formatarNotasVersao(texto: String): String {
    var notas = texto.replace("\\r\\n", "\\n").trim()
    if (!notas.contains('\\n')) {
        // Linhas em branco viraram espaço duplo ao achatar.
        notas = notas.replace(Regex(" {2,}"), "\\n\\n")
    }
    notas = notas
        .replace(Regex("(?m)^\\\\s*•\\\\s+"), "- ")
        .replace(" • ", "\\n- ")

    val linhas = notas.lines().map { it.trim() }
    val resultado = StringBuilder()
    var anterior = ""
    for (linha in linhas) {
        if (linha.isEmpty()) {
            if (anterior.isNotEmpty()) resultado.append("\\n")
            anterior = ""
            continue
        }
        val ehTituloSecao = !linha.startsWith("-") && !linha.startsWith("#") &&
            linha.length <= 80 &&
            (linha.first().isHighSurrogate() || linha.first().code > 0x2500)
        val formatada = if (ehTituloSecao) "## $linha" else linha
        val precisaRespiro = anterior.isNotEmpty() &&
            (ehTituloSecao || (formatada.startsWith("- ") && !anterior.startsWith("- ")))
        if (resultado.isNotEmpty()) {
            resultado.append(if (precisaRespiro) "\\n\\n" else "\\n")
        }
        resultado.append(formatada)
        anterior = formatada
    }
    return resultado.toString()
}
'''
        arquivo.write_text(texto.rstrip() + "\n" + funcao, encoding="utf-8")
        print(f"funcao acrescentada: {caminho}")


def main():
    corrigir_app()
    print("Pacote notas da versao aplicado.")


if __name__ == "__main__":
    main()
