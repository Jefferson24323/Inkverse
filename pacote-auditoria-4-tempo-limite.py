# INKVERSE - auditoria 4: corrige o limite de tempo das fontes de anime.
# Rodar DEPOIS da auditoria 1. Idempotente.
#
# withTimeout lanca um tipo de CancellationException, que as telas tratam como
# "a pessoa saiu": sem mensagem de erro, e um servidor lento derrubava a busca
# de videos inteira.
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime"
loader = BASE / "AnimeExtensionLoader.kt"
detalhes = BASE / "AnimeDetailsScreen.kt"


def trocar(texto, padrao, novo, feito, rotulo):
    if feito in texto:
        return texto
    texto, n = re.subn(padrao, lambda _: novo, texto, count=1)
    if not n:
        sys.exit("ERRO: trecho nao encontrado (" + rotulo + "). A auditoria 1 foi aplicada?")
    return texto


a = loader.read_text(encoding="utf-8")
a = trocar(
    a,
    r"suspend fun <T> chamarFonte\(bloco: suspend \(\) -> T\): T =\s*withTimeout\(60_000\) \{\s*bloco\(\)\s*\}\n",
    "suspend fun <T> chamarFonte(bloco: suspend () -> T): T {\n"
    "    return try {\n"
    "        withTimeout(60_000) { bloco() }\n"
    "    } catch (e: kotlinx.coroutines.TimeoutCancellationException) {\n"
    '        throw java.util.concurrent.TimeoutException("Passou de 60 segundos")\n'
    "    }\n"
    "}\n",
    "throw java.util.concurrent.TimeoutException",
    "chamarFonte",
)
a = trocar(
    a,
    r"is kotlinx\.coroutines\.TimeoutCancellationException ->",
    "is java.util.concurrent.TimeoutException ->",
    "is java.util.concurrent.TimeoutException ->",
    "mensagem de demora",
)

d = detalhes.read_text(encoding="utf-8")
# O limite passa a valer por chamada, nao para a busca de videos inteira.
d = trocar(
    d,
    r"val encontrados = chamarFonte \{",
    "val encontrados = run {",
    "val encontrados = run {",
    "busca de videos",
)
d = trocar(
    d,
    r"fonte\.getHosterList\(animeAtual, episodio\)",
    "chamarFonte { fonte.getHosterList(animeAtual, episodio) }",
    "chamarFonte { fonte.getHosterList(animeAtual, episodio) }",
    "lista de servidores",
)
d = trocar(
    d,
    r"videoList = fonte\.getVideoList\(episodio\)",
    "videoList = chamarFonte { fonte.getVideoList(episodio) }",
    "videoList = chamarFonte { fonte.getVideoList(episodio) }",
    "videos do episodio",
)

loader.write_text(a, encoding="utf-8")
detalhes.write_text(d, encoding="utf-8")
print("Limite de tempo das fontes corrigido.")
