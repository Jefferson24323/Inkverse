#!/usr/bin/env python3
# INKVERSE pacote 124 - arquitetura v21: posicao da pagina no
# historico de leitura (historyView expoe chapter.user_last_page_read,
# HistoryWithRelations/HistoryMapper transportam, HistoryItem mostra
# Pagina N). Construido sobre o main com pacotes 11-123; nao desfaz
# nada. Conferido no main: coluna user_last_page_read existe
# (chapter.sq, INTEGER AS Int NOT NULL); todos os construtores de
# HistoryWithRelations atualizados (mapper + 2 providers de preview,
# campo novo sem default) e chamadores do mapper sao as consultas
# history/getLatestHistory, atualizadas na mesma ordem de colunas.
# AJUSTE vs zip: user_last_page_read e indice base 0 (o leitor grava
# pageIndex normalizado em ReaderViewModel.updateChapterProgress;
# etapa 19: +1 pra exibir) e o zip exibia o valor cru - aqui exibe
# lastPageRead + 1, mantendo mostrar so quando > 0. Texto Pagina N
# fixo em portugues (limite do pacote 75). Linhas Kotlin <=120 sem
# quebrar sintaxe (licao 113). Secao do CHANGELOG no fim, padrao das
# etapas. Exige etapa 20 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente aborta sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-HISTORY-INTEGRATION-STEP-21.md'

DOC = '# INKVERSE — Etapa 21: posição da página no histórico\n\n## Objetivo\n\nExibir no histórico de leitura a última página persistida para cada capítulo registrado, sem criar uma segunda fonte de dados.\n\n## Implementação\n\n- A view SQL `historyView` agora expõe `chapter.user_last_page_read` como `lastPageRead`.\n- As consultas `history` e `getLatestHistory` retornam esse campo.\n- `HistoryWithRelations` e `HistoryMapper` transportam a posição até a camada de apresentação.\n- `HistoryItem` mostra `Página N` quando a posição persistida é maior que zero.\n- Os dados de preview foram atualizados.\n\n## Regras e limites\n\n- O valor exibido é o campo persistido `user_last_page_read` do capítulo, não uma contagem estimada de páginas.\n- A tela não informa total de páginas nem percentual, pois a fonte consultada não fornece um total confiável para esse histórico.\n- Entradas sem progresso salvo continuam exibindo apenas obra, capítulo e data.\n- A data continua sendo `history.read_at`; esta etapa não inventa timestamp de abertura de página.\n\n## Validação\n\nA integridade do ZIP de origem foi verificada antes da edição. A compilação e os testes automatizados precisam ser executados em ambiente com dependências Gradle disponíveis; não foram considerados aprovados nesta etapa.\n'
EDITS = {'data/src/main/sqldelight/tachiyomi/view/historyView.sq': [('    chapter.remote_number AS chapterNumber,\n    history.read_at AS readAt,', '    chapter.remote_number AS chapterNumber,\n    chapter.user_last_page_read AS lastPageRead,\n    history.read_at AS readAt,', 1), ('chapterNumber,\nreadAt,', 'chapterNumber,\nlastPageRead,\nreadAt,', 1), ('chapter.remote_number AS chapterNumber,\nhistory.read_at AS readAt,', 'chapter.remote_number AS chapterNumber,\nchapter.user_last_page_read AS lastPageRead,\nhistory.read_at AS readAt,', 1)], 'data/src/main/java/tachiyomi/data/history/HistoryMapper.kt': [('        chapterNumber: String?,\n        readAt: Instant?,', '        chapterNumber: String?,\n        lastPageRead: Int,\n        readAt: Instant?,', 1), ('        chapterNumber = chapterNumber.toChapterNumber(),\n        readAt = readAt,', '        chapterNumber = chapterNumber.toChapterNumber(),\n        lastPageRead = lastPageRead,\n        readAt = readAt,', 1)], 'domain/src/main/java/tachiyomi/domain/history/model/HistoryWithRelations.kt': [('    val chapterNumber: Double,\n    val readAt: Instant?,', '    val chapterNumber: Double,\n    val lastPageRead: Int,\n    val readAt: Instant?,', 1)], 'app/src/main/java/eu/kanade/presentation/history/components/HistoryWithRelationsProvider.kt': [('        chapterNumber = 10.2,\n        readAt =', '        chapterNumber = 10.2,\n        lastPageRead = 0,\n        readAt =', 2), ('        chapterNumber = -2.0,\n        readAt =', '        chapterNumber = -2.0,\n        lastPageRead = 0,\n        readAt =', 1)], 'app/src/main/java/eu/kanade/presentation/history/HistoryviewModelStateProvider.kt': [('                        chapterNumber = Random.nextDouble(),\n                        readAt =', '                        chapterNumber = Random.nextDouble(),\n                        lastPageRead = 0,\n                        readAt =', 1)], 'app/src/main/java/eu/kanade/presentation/history/components/HistoryItem.kt': [('            Text(\n                text = if (history.chapterNumber > -1) {\n                    stringResource(\n                        MR.strings.recent_manga_time,\n                        formatChapterNumber(history.chapterNumber),\n                        readAt,\n                    )\n                } else {\n                    readAt\n                },\n                modifier = Modifier.padding(top = 4.dp),\n                style = textStyle,\n            )\n', '            val chapterAndDate = if (history.chapterNumber > -1) {\n                stringResource(\n                    MR.strings.recent_manga_time,\n                    formatChapterNumber(history.chapterNumber),\n                    readAt,\n                )\n            } else {\n                readAt\n            }\n            Text(\n                text = chapterAndDate,\n                modifier = Modifier.padding(top = 4.dp),\n                style = textStyle,\n            )\n            if (history.lastPageRead > 0) {\n                // lastPageRead e indice base 0 gravado pelo leitor; exibir pagina base 1.\n                // Texto fixo em portugues (limite do pacote 75).\n                Text(\n                    text = "Página ${history.lastPageRead + 1}",\n                    modifier = Modifier.padding(top = 2.dp),\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n', 1)]}
CHANGELOG = '\n## INKVERSE etapa 21 — posição da página no histórico\n\n- O histórico de leitura passa a transportar a última página persistida do capítulo (`chapter.user_last_page_read`) até a tela.\n- Itens do histórico com posição salva exibem `Página N` (índice base 0 gravado pelo leitor, exibido base 1), sem total nem percentual.\n- Consultas SQL, modelo de domínio, mapper e dados de preview atualizados; sem segunda fonte de dados.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 20" not in changelog:
        print("ABORTA: etapa 20 nao aplicada (pacote 123); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-HISTORY-INTEGRATION-STEP-20.md") is None:
        print("ABORTA: doc da etapa 20 nao existe (pacote 123); nada foi escrito.")
        return 1

    doc_atual = ler(DOC_REL)
    if doc_atual is not None and doc_atual != DOC:
        print(f"ABORTA: {DOC_REL} ja existe e esta diferente; nada foi escrito.")
        return 1

    novos = {}
    for rel, trocas in EDITS.items():
        atual = ler(rel)
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        texto = atual
        for velho, novo, qtd in trocas:
            if novo in texto:
                if texto.count(novo) != qtd or velho in texto:
                    print(f"ABORTA: {rel} em estado inesperado; nada foi escrito.")
                    return 1
            elif texto.count(velho) == qtd:
                texto = texto.replace(velho, novo)
            else:
                print(f"ABORTA: ancora em {rel} nao confere ({texto.count(velho)}x); nada foi escrito.")
                return 1
        if texto != atual:
            novos[rel] = texto

    if doc_atual == DOC:
        print(f"ja aplicado: {DOC_REL}")
    else:
        p = ROOT / DOC_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {DOC_REL}")
    for rel in EDITS:
        if rel in novos:
            (ROOT / rel).write_text(novos[rel], encoding="utf-8")
            print(f"atualizado: {rel}")
        else:
            print(f"ja aplicado: {rel}")
    if "etapa 21" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 21)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 21)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
