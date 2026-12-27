#!/usr/bin/env python3
# INKVERSE - Correcao 2 da fase 2b (fontes de anime incompativeis).
#
# Sobe este arquivo sozinho na raiz do repositorio (nenhum outro
# pacote*.py junto): o workflow "Aplicar pacote" roda, aplica, formata
# e commita, sem compilar. Depois rode o "Montar INKVERSE" de novo.
#
# Causa: as extensoes de anime informam a classe da fonte com nome
# RELATIVO no metadata (ex.: ".ExtensionGenerated", conferido no APK
# real do Anime Fire do repositorio yuzono). O loader de mangas e o do
# AniZen prefixam o pacote nesses casos; o loader de anime nao fazia
# isso, entao Class.forName(".ExtensionGenerated") falhava com
# ClassNotFoundException em TODA extensao, e a tela mostrava o texto
# generico de incompatibilidade.
#
# O que corrige, sem desfazer a 2b e sem tocar no fluxo de manga:
# 1. Nome de classe relativo ganha o pacote da extensao na frente,
#    igual ao loader de mangas e ao do AniZen.
# 2. Delegacao do classloader alinhada ao AniZen: a API compartilhada
#    (animesource, source, network, util, exh.source) vem do app,
#    com volta pra extensao se o app nao tiver a classe.
# 3. Se o carregamento filho-primeiro falhar com LinkageError, tenta
#    de novo com PathClassLoader comum (pai-primeiro), como o AniZen.
# 4. A mensagem de erro mostra a causa real (classe do erro e
#    mensagem), em vez de so o texto generico de incompatibilidade.
# Idempotente: rodar de novo nao duplica nem trava.
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
CAMINHO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeExtensionLoader.kt"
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


def corrigir_loader():
    arquivo, texto = ler()

    texto = trocar(
        texto,
        "import dalvik.system.DexClassLoader\n",
        "import dalvik.system.DexClassLoader\n"
        "import dalvik.system.PathClassLoader\n",
        "import do PathClassLoader (fallback)",
    )

    # 1. Classe relativa (".ExtensionGenerated") ganha o pacote.
    texto = trocar(
        texto,
        """            val classes = meta?.getString("tachiyomi.animeextension.class")
                ?.split(";")
                ?.map { it.trim() }
                ?.filter { it.isNotEmpty() }
                .orEmpty()""",
        """            val classes = meta?.getString("tachiyomi.animeextension.class")
                ?.split(";")
                ?.map { it.trim() }
                ?.filter { it.isNotEmpty() }
                // O metadata costuma vir relativo (".ExtensionGenerated");
                // sem o pacote na frente, nenhuma classe e encontrada.
                ?.map { if (it.startsWith(".")) pacote.packageName + it else it }
                .orEmpty()""",
        "classe relativa ganha o pacote da extensao",
    )

    # 3. Fallback pai-primeiro se o filho-primeiro der LinkageError.
    texto = trocar(
        texto,
        """    private fun instanciar(context: Context, pacote: PacoteAnime): List<FonteAnimeCarregada> {
        val carregador = CarregadorFilhoPrimeiro(
            dexPath = pacote.apk,
            librarySearchPath = pacote.bibliotecaNativa,
            parent = AnimeFontes::class.java.classLoader,
        )""",
        """    private fun instanciar(context: Context, pacote: PacoteAnime): List<FonteAnimeCarregada> {
        val pai = AnimeFontes::class.java.classLoader
        return try {
            instanciarCom(
                pacote,
                CarregadorFilhoPrimeiro(
                    dexPath = pacote.apk,
                    librarySearchPath = pacote.bibliotecaNativa,
                    parent = pai,
                ),
            )
        } catch (e: LinkageError) {
            // Como no AniZen: se o filho-primeiro quebrar a ligacao de
            // tipos, tenta com o carregador comum (pai-primeiro).
            instanciarCom(pacote, PathClassLoader(pacote.apk, pacote.bibliotecaNativa, pai))
        }
    }

    private fun instanciarCom(
        pacote: PacoteAnime,
        carregador: ClassLoader,
    ): List<FonteAnimeCarregada> {""",
        "fallback PathClassLoader em LinkageError",
    )

    # 4. Motivo com a causa real (troca a funcao inteira, em qualquer formatacao).
    if "val raiz = generateSequence" not in texto:
        novo = """    private fun motivoLegivel(e: Throwable): String {
        // Causa raiz: o construtor da fonte vem embrulhado em
        // InvocationTargetException, e e ela que diz o que quebrou.
        val raiz = generateSequence(e) { it.cause }.last()
        val detalhe = raiz.javaClass.simpleName +
            (raiz.message?.takeIf { it.isNotBlank() }?.let { ": $it" } ?: "")
        val base = when (raiz) {
            is ClassNotFoundException ->
                "Não consegui encontrar a classe da fonte desta extensão. " +
                    "Tente atualizar a extensão na aba Extensões."
            is LinkageError ->
                "Esta extensão não é compatível com esta versão do INKVERSE. " +
                    "Tente atualizar a extensão na aba Extensões."
            else ->
                "Não consegui abrir esta extensão. Tente atualizar ou reinstalar " +
                    "na aba Extensões."
        }
        return "$base ($detalhe)"
    }"""
        padrao = re.compile(r"    private fun motivoLegivel\(.*?(?=\n}\n)", re.S)
        texto, achou = padrao.subn(lambda _: novo, texto, count=1)
        if not achou:
            print("ERRO: trecho nao encontrado (motivo do erro)")
            sys.exit(1)
        print("aplicando: motivo do erro com a causa real")

    # 2. Delegacao alinhada ao AniZen, com volta pra extensao.
    texto = trocar(
        texto,
        """/**
 * Classloader filho-primeiro, como no AniZen: o código da extensão vence,
 * menos a API de anime (`animesource`), que tem que ser a do app pra os
 * tipos baterem. A API de mangá (`source`) NÃO é delegada de propósito:
 * aqui ela é outra API, e extensão de anime não deve referenciá-la.
 */""",
        """/**
 * Classloader filho-primeiro, como no AniZen: o código da extensão vence,
 * menos a API compartilhada (`animesource`, `source`, `network`, `util`,
 * `exh.source`), que tem que ser a do app pra os tipos baterem com os
 * das assinaturas que a fonte implementa. Se o app não tiver a classe,
 * volta pra cópia da extensão.
 */""",
        "comentario da delegacao",
    )
    texto = trocar(
        texto,
        """            val doPai = name.startsWith("eu.kanade.tachiyomi.animesource.") ||
                name.startsWith("java.") ||
                name.startsWith("android.") ||
                name.startsWith("androidx.") ||
                name.startsWith("kotlin.") ||
                name.startsWith("kotlinx.")
            if (doPai) {
                return super.loadClass(name, resolve)
            }""",
        """            val doPai = name.startsWith("eu.kanade.tachiyomi.animesource.") ||
                name.startsWith("eu.kanade.tachiyomi.source.") ||
                name.startsWith("eu.kanade.tachiyomi.network.") ||
                name.startsWith("eu.kanade.tachiyomi.util.") ||
                name.startsWith("exh.source.") ||
                name.startsWith("java.") ||
                name.startsWith("android.") ||
                name.startsWith("androidx.") ||
                name.startsWith("kotlin.") ||
                name.startsWith("kotlinx.")
            if (doPai) {
                try {
                    return super.loadClass(name, resolve)
                } catch (e: ClassNotFoundException) {
                    // O app nao tem essa classe: tenta a copia da extensao.
                }
            }""",
        "API compartilhada vem do app, com volta pra extensao",
    )

    arquivo.write_text(texto, encoding="utf-8")


def main():
    corrigir_loader()
    print(
        "Correcao 2 da fase 2b aplicada: classe relativa, delegacao, "
        "fallback e erro detalhado."
    )


if __name__ == "__main__":
    main()
