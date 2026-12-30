#!/usr/bin/env python3
# INKVERSE pacote 125 - arquitetura v22: numeracao correta da pagina
# no historico. HistoryItem passa a usar
# ReadHistoryPolicy.toVisiblePageNumber (etapa 19) em vez do +1 direto
# que o pacote 124 ja tinha aplicado - converge desse estado, sem
# duplicar +1: indice salvo 7 exibe Pagina 8, e zero continua oculto
# (nao distingue nao iniciado de primeira pagina). Construido sobre o
# main com pacotes 11-124; nao desfaz nada. Conferido no clone do main
# a82c09b com 119-124 aplicados antes: ancora pos-124 real (comentario
# + "Pagina ${history.lastPageRead + 1}"), import app.inkverse depois
# de androidx e antes de eu.kanade (ordem spotless, igual ao zip v22),
# toVisiblePageNumber existe em ReadHistory.kt (coerceAtLeast(0) + 1).
# Texto Pagina N fixo em portugues (limite do pacote 75). Linhas
# Kotlin <=120 sem quebrar sintaxe (licao 113). Secao do CHANGELOG no
# fim, padrao das etapas. Exige etapa 21 aplicada antes. Rodar de
# novo nao duplica; arquivo diferente aborta sem escrever (confere
# tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-HISTORY-INTEGRATION-STEP-22.md'

DOC = '# INKVERSE — Etapa 22: numeração correta da página no histórico\n\n## Objetivo\n\nAlinhar a página exibida na tela de histórico com a posição usada pelo leitor.\n\n## Implementação\n\n- A coluna `chapter.user_last_page_read` é um índice de página baseado em zero, conforme o estado persistido consumido pelo leitor.\n- O histórico já ocultava a indicação quando o valor era zero, pois esse valor também representa capítulo sem progresso distinguível.\n- Para valores positivos, `HistoryItem` agora usa `ReadHistoryPolicy.toVisiblePageNumber`, convertendo o índice salvo para numeração humana baseada em um.\n- Exemplo: índice salvo `7` passa a ser exibido como `Página 8`.\n- A regra de conversão existente é reutilizada; não foi criada uma segunda implementação.\n\n## Retomada\n\nO clique no item do histórico continua usando `GetNextChapters`: se o capítulo histórico ainda não está marcado como concluído, ele é o primeiro candidato; o `ReaderActivity` restaura `lastPageRead` persistido. Se estiver concluído, o fluxo segue para o próximo capítulo disponível.\n\n## Limitações\n\nO valor zero não permite distinguir, por si só, entre capítulo ainda não iniciado e leitura salva na primeira página. Por isso, a indicação visual continua omitida nesse caso. Esta etapa não altera a persistência nem a lógica de seleção do capítulo.\n\n## Validação\n\nA regra de conversão possui teste unitário existente em `ReadHistoryTest` cobrindo índices negativos, zero e positivos. A compilação Android depende de acesso às distribuições e dependências Gradle e deve ser executada em ambiente com rede/dependências disponíveis.\n'
EDITS = {'app/src/main/java/eu/kanade/presentation/history/components/HistoryItem.kt': [('import androidx.compose.ui.unit.dp\nimport eu.kanade.presentation.manga.components.MangaCover\n', 'import androidx.compose.ui.unit.dp\nimport app.inkverse.feature.read.domain.ReadHistoryPolicy\nimport eu.kanade.presentation.manga.components.MangaCover\n', 1), ('                // lastPageRead e indice base 0 gravado pelo leitor; exibir pagina base 1.\n                // Texto fixo em portugues (limite do pacote 75).\n                Text(\n                    text = "Página ${history.lastPageRead + 1}",\n', '                // Texto fixo em portugues (limite do pacote 75).\n                Text(\n                    text = "Página ${ReadHistoryPolicy.toVisiblePageNumber(history.lastPageRead)}",\n', 1)]}
CHANGELOG = '\n## INKVERSE etapa 22 — numeração correta da página no histórico\n\n- A página exibida no histórico passa a usar `ReadHistoryPolicy.toVisiblePageNumber` (regra da etapa 19), convertendo o índice base 0 salvo pelo leitor para numeração base 1, sem segunda implementação da conversão.\n- Índice salvo 7 exibe `Página 8`; valor zero continua oculto, pois não distingue capítulo não iniciado de leitura salva na primeira página.\n- Persistência e seleção do capítulo de retomada inalteradas.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 21" not in changelog:
        print("ABORTA: etapa 21 nao aplicada (pacote 124); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-HISTORY-INTEGRATION-STEP-21.md") is None:
        print("ABORTA: doc da etapa 21 nao existe (pacote 124); nada foi escrito.")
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
    if "etapa 22" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 22)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 22)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
