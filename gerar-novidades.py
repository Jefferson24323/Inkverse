#!/usr/bin/env python3
# INKVERSE: gera o texto de novidades da release sozinho.
# Ordem: 1) texto colado no campo "novidades" do Montar
# (se ele preencher, manda); 2) NOVIDADES.md da raiz, onde
# cada pacote anota o que muda pra quem instala, em
# portugues e ingles; 3) titulos das secoes do CHANGELOG
# depois da ultima versao fechada. Sem bastidor nem numero
# de pacote no texto final.
import argparse
import os
import pathlib
import re
import sys

PADRAO = {"melhorias e correcoes.", "melhorias e correções."}


def bullets(secao):
    itens = []
    atual = None
    for linha in secao.splitlines():
        if linha.startswith("- "):
            if atual:
                itens.append(atual)
            atual = linha[2:].strip()
        elif atual and linha.startswith("  ") and linha.strip():
            atual += " " + linha.strip()
    if atual:
        itens.append(atual)
    return [i for i in itens if i]


def do_arquivo(versao):
    caminho = pathlib.Path("NOVIDADES.md")
    if not caminho.exists():
        return None
    texto = caminho.read_text(encoding="utf-8")
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
    partes = re.split(r"^##\s+", texto, flags=re.M)
    pt, en = [], []
    for parte in partes:
        cabeca, _, resto = parte.partition("\n")
        nome = cabeca.strip().lower()
        if nome.startswith("portugu"):
            pt = bullets(resto)
        elif nome.startswith("english"):
            en = bullets(resto)
    if not pt and not en:
        return None
    linhas = [f"🎌 **INKVERSE {versao} — o que tem de novo**", ""]
    linhas += [f"- {i}" for i in pt] or ["- Melhorias e correções."]
    linhas += ["", "Boa leitura e bom episódio! 🍿", "", "---", ""]
    linhas += [f"🎌 **INKVERSE {versao} — what's new**", ""]
    linhas += [f"- {i}" for i in en] or ["- Improvements and fixes."]
    linhas += ["", "Happy reading and happy watching! 🍿"]
    return "\n".join(linhas)


def do_changelog(versao):
    caminho = pathlib.Path("CHANGELOG.md")
    if not caminho.exists():
        return None
    texto = caminho.read_text(encoding="utf-8")
    fechamentos = list(re.finditer(r"^## INKVERSE \d+\.\d+.*$", texto, re.M))
    if fechamentos:
        texto = texto[fechamentos[-1].end():]
    ate = 0
    pendentes = pathlib.Path("NOVIDADES.md")
    if pendentes.exists():
        marca = re.search(r"ate-pacote:\s*(\d+)", pendentes.read_text(encoding="utf-8"))
        if marca:
            ate = int(marca.group(1))
    titulos = []
    correcoes = 0
    for m in re.finditer(r"^## INKVERSE pacote (\d+) — (.+)$", texto, re.M):
        if int(m.group(1)) <= ate:
            continue
        titulo = re.sub(r"\s*\(item \d+ do PDF\)\s*$", "", m.group(2)).strip()
        if titulo.lower().startswith(("correção", "correcao")):
            correcoes += 1
        elif titulo:
            titulos.append(titulo[0].upper() + titulo[1:])
    if not titulos and not correcoes:
        return None
    linhas = [f"🎌 **INKVERSE {versao} — o que tem de novo**", ""]
    linhas += [f"- {t}" for t in titulos]
    if correcoes:
        linhas.append("- Correções e melhorias de estabilidade.")
    linhas += ["", "Boa leitura e bom episódio! 🍿", "", "---", ""]
    linhas += [f"🎌 **INKVERSE {versao} — what's new**", ""]
    linhas.append("- New features, improvements and fixes in this update.")
    linhas += ["", "Happy reading and happy watching! 🍿"]
    return "\n".join(linhas)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--versao", required=True)
    args = parser.parse_args()
    entrada = os.environ.get("NOTAS_INPUT", "").strip()
    if entrada and entrada.lower() not in PADRAO:
        print(entrada)
        return 0
    texto = do_arquivo(args.versao) or do_changelog(args.versao)
    if not texto:
        texto = "Melhorias e correções.\n\nImprovements and fixes."
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
