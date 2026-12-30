#!/usr/bin/env python3
# INKVERSE pacote 143 - correcao do Montar vermelho
# (2026-12-30): WatchRepositoryImpl.kt:120, erro do
# pacote 109 (arquitetura v6) que so apareceu no
# Montar, pois o Aplicar pacote nao compila.
# Construido sobre o main com pacotes 11-142; nao
# desfaz nada. Nao muda tela nem comportamento.
# CAUSA: getAnimeIdByEpisode (anime.sq) seleciona uma
# coluna so (anime_id), entao o SQLDelight gera
# fun getAnimeIdByEpisode(id: Long): Query<Long>, sem
# overload com mapper. A chamada passava { it } a
# mais: "Too many arguments" + "Unresolved reference
# 'it'" em :data:compileReleaseKotlin. Uso correto ja
# existia no AnimeBanco.kt: getAnimeIdByEpisode(id)
# .awaitAsOneOrNull(). Correcao: remover o { it }.
# VARREDURA: demais chamadas do arquivo conferidas
# contra o anime.sq (getWatchLibrary 6 colunas/6 do
# mapper; getWatchAnimeById 7/7; getWatchEpisodes 7/7;
# getAnimeContinueWatching 13/13; update/upsert/mark
# com parametros nomeados existentes; tipos do
# WatchDomain batem: number Double = episode_number
# REAL, favorite/seen Long). Arquivos da arquitetura
# 105-142: so o WatchRepositoryImpl chama Queries
# direto; nenhum outro { it } nem mapper a mais/menos;
# simbolos feature importados existem; historyView
# chapterRead Boolean = user_read AS Boolean. No log
# do Montar, feature:watch/read/home, core:navigation
# e domain ja compilaram; parou no :data, o app ainda
# nao foi alcancado - Montar verde e a validacao.
# Secao de correcao no fim do CHANGELOG. Exige etapa
# 39 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente ou ancora nao unica aborta sem
# escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {}
EDITS = [('data/src/main/java/tachiyomi/data/watch/WatchRepositoryImpl.kt', '            .getAnimeIdByEpisode(progress.episodeId.value) { it }\n            .awaitAsOneOrNull() ?: return\n', '            .getAnimeIdByEpisode(progress.episodeId.value)\n            .awaitAsOneOrNull() ?: return\n')]
CHANGELOG = '\n## INKVERSE correcao 143 — WatchRepositoryImpl compilando\n\n- O Montar INKVERSE deu vermelho em `:data:compileReleaseKotlin`: `getAnimeIdByEpisode` seleciona uma coluna só, então o SQLDelight gera a consulta sem overload com mapper, e a chamada do pacote 109 passava `{ it }` a mais ("Too many arguments" / "Unresolved reference \'it\'"). Removido o lambda, igual ao uso já existente no `AnimeBanco`. Sem mudança de tela nem de comportamento.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 39" not in changelog:
        print("ABORTA: etapa 39 nao aplicada (pacote 142); nada foi escrito.")
        return 1
    if ler("docs/architecture/DISCOVERY-READER-HANDOFF-STEP-39.md") is None:
        print("ABORTA: doc da etapa 39 nao existe (pacote 142); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    novos = {}
    for rel, antigo, novo in EDITS:
        atual = novos.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            novos[rel] = atual
            continue
        if atual.count(antigo) != 1:
            print(f"ABORTA: ancora nao unica em {rel}: {antigo[:60]!r}; nada foi escrito.")
            return 1
        novos[rel] = atual.replace(antigo, novo)
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in novos.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(conteudo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "correcao 143" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 143")
    return 0


if __name__ == "__main__":
    sys.exit(main())
