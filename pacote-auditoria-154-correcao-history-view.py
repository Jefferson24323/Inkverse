#!/usr/bin/env python3
# INKVERSE pacote 154 - correcao do erro
# "no such column: lastPageRead" no Inicio
# (2026-12-30, print do aparelho apos Montar verde).
# Construido sobre o main com pacotes 11-153; nao
# desfaz nada.
# CAUSA: os pacotes 124 (v21) e 126 (v23) mudaram
# a definicao da view historyView em
# historyView.sq (chapter.user_last_page_read AS
# lastPageRead e chapter.user_read AS chapterRead),
# mas sem migracao. Instalacao nova cria a view ja
# com as colunas; banco ja existente no aparelho
# mantem a view antiga, sem lastPageRead/
# chapterRead, e a consulta history (usada pelo
# historico e pelo feed unificado dos pacotes
# 147-148) quebra em tempo de execucao com
# "Error code: 1, message: no such column:
# lastPageRead" na fileira "Continuar lendo e
# assistindo". O Montar compila porque o SQLDelight
# gera a consulta a partir do .sq atual; quem esta
# velha e a view gravada no banco do aparelho.
# CORRECAO: migracao nova 29.sqm (a ultima era a
# 28.sqm, do pacote 94) que apaga e recria a
# historyView com a definicao exata atual do
# historyView.sq. O driver (DatabaseBindings,
# Database.Schema) compara o user_version e roda a
# migracao na primeira abertura apos atualizar;
# instalacao nova ja nasce com a view certa e nem
# passa pela migracao. Nenhuma tabela e tocada e
# nenhum dado e apagado: view nao guarda dado, so
# a consulta.
# VARREDURA: so os pacotes 124 e 126 mexeram em
# arquivo view/*.sq (libraryView e updatesView
# nenhum pacote tocou; o lastPageRead da
# updatesView ja era do Mihon). chapterRead e a
# outra coluna no mesmo estado e entra na mesma
# recriacao. getLatestHistory nao usa a view
# (consulta as tabelas direto) e ja funcionava.
# Secao "correcao 154" no fim do CHANGELOG. Exige
# a etapa 50 (pacote 153) aplicada antes.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e novo print do Inicio
# sao a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'data/src/main/sqldelight/tachiyomi/migrations/29.sqm': '-- INKVERSE correcao 154: recria a view historyView\n-- com as colunas lastPageRead (pacote 124) e\n-- chapterRead (pacote 126). A definicao da view\n-- mudou no historyView.sq sem migracao, entao o\n-- banco ja existente no aparelho ficou com a view\n-- antiga e a consulta history quebrava com\n-- "no such column: lastPageRead". View nao guarda\n-- dado: apagar e recriar nao perde nada.\n\nDROP VIEW IF EXISTS historyView;\n\nCREATE VIEW historyView AS\nSELECT\n    history.id AS id,\n    manga.id AS mangaId,\n    chapter.id AS chapterId,\n    manga.remote_title AS title,\n    manga.remote_cover AS thumbnailUrl,\n    manga.source_id AS sourceId,\n    manga.user_favorite_at IS NOT NULL AS favorite,\n    manga.state_cover_last_modified AS coverLastModified,\n    chapter.remote_number AS chapterNumber,\n    chapter.user_last_page_read AS lastPageRead,\n    chapter.user_read AS chapterRead,\n    history.read_at AS readAt,\n    history.read_duration AS readDuration,\n    max_read.read_at AS maxReadAt,\n    max_read.chapter_id AS maxReadAtChapterId\nFROM manga\nJOIN chapter\nON manga.id = chapter.manga_id\nJOIN history\nON chapter.id = history.chapter_id\nJOIN (\n    SELECT manga_id, chapter_id, MAX(read_at) AS read_at\n    FROM history\n    GROUP BY manga_id\n) AS max_read\nON chapter.manga_id = max_read.manga_id;\n'}

CHANGELOG_SECTION = '\n## INKVERSE correcao 154 — view do historico no banco existente\n\n- O print do aparelho mostrou "no such column: lastPageRead" na fileira "Continuar lendo e assistindo": os pacotes 124 e 126 mudaram a definicao da view `historyView` (colunas `lastPageRead` e `chapterRead`) sem migracao, entao o banco ja instalado ficou com a view antiga. A migracao nova `29.sqm` apaga e recria a view com a definicao atual na primeira abertura apos atualizar, sem tocar em tabela nem apagar dado. Instalacao nova ja nascia certa. Sem mudanca de tela.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 50" not in changelog:
        print("ABORTA: etapa 50 (pacote 153) nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-PREFERENCE-PERSISTENCE-STEP-50.md") is None:
        print("ABORTA: doc da etapa 50 ausente; nada foi escrito.")
        return 1
    # A view atual precisa ser a que a migracao recria;
    # se o historyView.sq mudou, aborta em vez de
    # recriar uma definicao velha por cima.
    view = ler("data/src/main/sqldelight/tachiyomi/view/historyView.sq")
    if view is None or "chapter.user_last_page_read AS lastPageRead" not in view \
            or "chapter.user_read AS chapterRead" not in view:
        print("ABORTA: historyView.sq diferente do esperado; nada foi escrito.")
        return 1
    if ler("data/src/main/sqldelight/tachiyomi/migrations/28.sqm") is None:
        print("ABORTA: migracao 28.sqm ausente; nada foi escrito.")
        return 1
    if ler("data/src/main/sqldelight/tachiyomi/migrations/30.sqm") is not None:
        print("ABORTA: ja existe migracao 30.sqm; nada foi escrito.")
        return 1
    # Confere tudo antes de escrever qualquer coisa.
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    if CHANGELOG_SECTION.strip() in changelog:
        estado_changelog = "aplicado"
    elif "correcao 154" in changelog:
        print("ABORTA: CHANGELOG.md ja tem correcao 154 diferente; nada foi escrito.")
        return 1
    else:
        estado_changelog = "ausente"
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if estado_changelog == "aplicado":
        print("ja aplicado: CHANGELOG.md")
    else:
        texto = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(texto + CHANGELOG_SECTION, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
