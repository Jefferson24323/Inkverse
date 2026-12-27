#!/usr/bin/env python3
"""INKVERSE auditoria 7: correcao do KDoc solto do pacote 6.

O pacote-auditoria-6-proximo-episodio.py gera o AnimeVideos.kt com
um KDoc de cabecalho (/** ... */) depois dos imports, sem nenhuma
declaracao ligada a ele. O ktlint (standard:kdoc) nao aceita KDoc
solto no nivel superior: o spotlessApply falhou com "A dangling
toplevel KDoc is not allowed" no AnimeVideos.kt linha 16 e nada
foi commitado.

Este pacote roda DEPOIS do 6 (o nome ordena depois na raiz; nao
apagar o 6) e troca o cabecalho por comentarios de linha (//),
sem tocar em codigo. Idempotente e de estado parcialmente
aplicado: se ja estiver corrigido, nao muda nada; se o arquivo
ainda nao existir, avisa e sai sem erro.
"""

from pathlib import Path

VIDEOS = Path(
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeVideos.kt"
)

QUEBRADO = """/**
 * INKVERSE: resolucao de servidores/qualidades de um episodio,
 * compartilhada entre detalhes, historico e o proximo episodio do
 * player (auditoria 6), no padrao AniZen/Aniyomi. So dados das
 * fontes dos repositorios que o usuario cadastrou: nenhum site
 * especifico e nenhuma fonte embutida.
 */"""

CORRIGIDO = """// INKVERSE: resolucao de servidores/qualidades de um episodio,
// compartilhada entre detalhes, historico e o proximo episodio do
// player (auditoria 6), no padrao AniZen/Aniyomi. So dados das
// fontes dos repositorios que o usuario cadastrou: nenhum site
// especifico e nenhuma fonte embutida."""


def main() -> None:
    if not VIDEOS.exists():
        print("  AnimeVideos.kt ainda nao existe: nada a corrigir")
        return
    texto = VIDEOS.read_text(encoding="utf-8")
    if CORRIGIDO in texto:
        print("  ja aplicado: cabecalho do AnimeVideos.kt")
        return
    if QUEBRADO in texto:
        VIDEOS.write_text(
            texto.replace(QUEBRADO, CORRIGIDO, 1), encoding="utf-8"
        )
        print("  aplicando: cabecalho do AnimeVideos.kt (KDoc solto)")
        return
    print("  cabecalho nao encontrado: nada a corrigir")


if __name__ == "__main__":
    main()
