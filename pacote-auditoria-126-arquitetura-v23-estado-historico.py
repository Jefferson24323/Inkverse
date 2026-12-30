#!/usr/bin/env python3
# INKVERSE pacote 126 - arquitetura v23: estado de leitura no
# historico (historyView expoe chapter.user_read como chapterRead,
# HistoryWithRelations/HistoryMapper transportam, HistoryItem mostra
# Concluido/Em andamento/Acessado e a pagina so em nao concluido).
# Construido sobre o main com pacotes 11-125; nao desfaz nada.
# Conferido: chapter.user_read existe e e INTEGER AS Boolean NOT NULL
# no chapter.sq; todos os construtores de HistoryWithRelations
# atualizados (mapper + 2 providers de preview, 4 construtores, campo
# novo sem default) e chamadores do mapper sao history/
# getLatestHistory, atualizadas na mesma ordem de colunas (chapterRead
# logo depois de lastPageRead). Ancora do HistoryItem e a pos-124/125
# (comentario do limite de idioma + ReadHistoryPolicy); textos de
# estado fixos em portugues (limite do pacote 75). Linhas Kotlin
# <=120 sem quebrar sintaxe (licao 113). Secao do CHANGELOG no fim,
# padrao das etapas. Exige etapa 22 aplicada antes. Rodar de novo nao
# duplica; arquivo diferente aborta sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-HISTORY-INTEGRATION-STEP-23.md'

DOC = '# INKVERSE — Etapa 23: estado de leitura no histórico\n\n## Objetivo\n\nDistinguir o estado do capítulo no histórico sem inferir conclusão apenas pela posição da página.\n\n## Implementação\n\n- A view SQL `historyView` expõe `chapter.user_read` como `chapterRead`.\n- A consulta `getLatestHistory` também retorna o mesmo campo para manter compatibilidade com o mapper compartilhado.\n- `HistoryWithRelations` e `HistoryMapper` transportam o estado persistido até a interface.\n- `HistoryItem` apresenta `Concluído`, `Em andamento` ou `Acessado`.\n- A página salva aparece apenas para capítulos não concluídos com índice positivo.\n\n## Regras\n\n- `chapterRead == true`: Concluído.\n- `chapterRead == false` e `lastPageRead > 0`: Em andamento.\n- `chapterRead == false` e `lastPageRead == 0`: Acessado.\n\nO terceiro estado não é chamado de “Não iniciado”, pois a posição zero também pode representar uma sessão iniciada na primeira página.\n\n## Validação\n\nA estrutura do ZIP é validada após o empacotamento. A compilação Android e a geração SQLDelight dependem do ambiente Gradle e devem ser executadas em ambiente com dependências disponíveis.\n'
EDITS = {'data/src/main/sqldelight/tachiyomi/view/historyView.sq': [('    chapter.user_last_page_read AS lastPageRead,\n    history.read_at AS readAt,', '    chapter.user_last_page_read AS lastPageRead,\n    chapter.user_read AS chapterRead,\n    history.read_at AS readAt,', 1), ('lastPageRead,\nreadAt,', 'lastPageRead,\nchapterRead,\nreadAt,', 1), ('chapter.user_last_page_read AS lastPageRead,\nhistory.read_at AS readAt,', 'chapter.user_last_page_read AS lastPageRead,\nchapter.user_read AS chapterRead,\nhistory.read_at AS readAt,', 1)], 'data/src/main/java/tachiyomi/data/history/HistoryMapper.kt': [('        lastPageRead: Int,\n        readAt: Instant?,', '        lastPageRead: Int,\n        chapterRead: Boolean,\n        readAt: Instant?,', 1), ('        lastPageRead = lastPageRead,\n        readAt = readAt,', '        lastPageRead = lastPageRead,\n        chapterRead = chapterRead,\n        readAt = readAt,', 1)], 'domain/src/main/java/tachiyomi/domain/history/model/HistoryWithRelations.kt': [('    val lastPageRead: Int,\n    val readAt: Instant?,', '    val lastPageRead: Int,\n    val chapterRead: Boolean,\n    val readAt: Instant?,', 1)], 'app/src/main/java/eu/kanade/presentation/history/components/HistoryWithRelationsProvider.kt': [('        chapterNumber = 10.2,\n        lastPageRead = 0,\n        readAt =', '        chapterNumber = 10.2,\n        lastPageRead = 0,\n        chapterRead = false,\n        readAt =', 2), ('        chapterNumber = -2.0,\n        lastPageRead = 0,\n        readAt =', '        chapterNumber = -2.0,\n        lastPageRead = 0,\n        chapterRead = false,\n        readAt =', 1)], 'app/src/main/java/eu/kanade/presentation/history/HistoryviewModelStateProvider.kt': [('                        lastPageRead = 0,\n                        readAt =', '                        lastPageRead = 0,\n                        chapterRead = false,\n                        readAt =', 1)], 'app/src/main/java/eu/kanade/presentation/history/components/HistoryItem.kt': [('            if (history.lastPageRead > 0) {\n                // Texto fixo em portugues (limite do pacote 75).\n                Text(\n                    text = "Página ${ReadHistoryPolicy.toVisiblePageNumber(history.lastPageRead)}",\n', '            // Textos fixos em portugues (limite do pacote 75).\n            val readingStatus = when {\n                history.chapterRead -> "Concluído"\n                history.lastPageRead > 0 -> "Em andamento"\n                else -> "Acessado"\n            }\n            Text(\n                text = readingStatus,\n                modifier = Modifier.padding(top = 2.dp),\n                style = MaterialTheme.typography.labelSmall,\n                color = MaterialTheme.colorScheme.primary,\n            )\n            if (history.lastPageRead > 0 && !history.chapterRead) {\n                Text(\n                    text = "Página ${ReadHistoryPolicy.toVisiblePageNumber(history.lastPageRead)}",\n', 1)]}
CHANGELOG = '\n## INKVERSE etapa 23 — estado de leitura no histórico\n\n- O histórico passa a transportar o estado persistido do capítulo (`chapter.user_read`) até a tela, sem inferir conclusão apenas pela posição da página.\n- Itens do histórico exibem `Concluído`, `Em andamento` ou `Acessado`; a página salva aparece apenas em capítulo não concluído com progresso positivo.\n- Consultas SQL, modelo de domínio, mapper e dados de preview atualizados na mesma ordem de colunas.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 22" not in changelog:
        print("ABORTA: etapa 22 nao aplicada (pacote 125); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-HISTORY-INTEGRATION-STEP-22.md") is None:
        print("ABORTA: doc da etapa 22 nao existe (pacote 125); nada foi escrito.")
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
    if "etapa 23" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 23)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 23)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
