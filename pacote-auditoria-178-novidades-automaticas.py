#!/usr/bin/env python3
# INKVERSE pacote 178 - novidades automaticas na release.
# Pedido do Jefferson: "pode colocar automaticamente cada
# atualizacao oque tem de novo, oq melhorou etc quando for
# montar o apk". Hoje o Montar tem campo "novidades" que
# ele cola (foi assim na 6.0). Agora: NOVIDADES.md na raiz
# guarda as pendencias pra quem instala (portugues+ingles,
# semeado com 175-177, pos-6.0) e gerar-novidades.py monta
# o texto: campo preenchido manda; vazio usa o NOVIDADES;
# sem pendencia, titulos do CHANGELOG pos-ultima versao.
# O Montar usar o gerador e limpar a lista apos publicar
# e edicao manual dele no workflow (arquivo completo
# entregue junto); pacote nao altera .github/workflows/.
# Construido sobre o main com 11-177, sem desfazer nada.
# Idempotente e de estado parcial: confere tudo antes de
# escrever; arquivo novo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()


SECAO = '\n## INKVERSE pacote 178 — novidades automáticas na release\n\n- Pedido do Jefferson: cada atualização já sai dizendo o\n  que tem de novo e o que melhorou, sem ele colar texto\n  ao montar o APK. Entram dois arquivos na raiz:\n  NOVIDADES.md, onde cada pacote anota o que muda pra\n  quem instala em português e inglês (semeado com os\n  pacotes 175 a 177, que entraram depois da 6.0), e\n  gerar-novidades.py, que monta o texto final: texto\n  colado no campo do Montar manda; campo vazio usa o\n  NOVIDADES.md; sem pendência, usa os títulos das\n  seções do CHANGELOG depois da última versão fechada.\n- O Montar passa a usar o gerador e limpa a lista de\n  pendências depois de publicar: isso é edição manual\n  dele no workflow (arquivo completo entregue junto),\n  porque pacote não altera .github/workflows/.\n'

NOVOS = {
    "gerar-novidades.py": '#!/usr/bin/env python3\n# INKVERSE: gera o texto de novidades da release sozinho.\n# Ordem: 1) texto colado no campo "novidades" do Montar\n# (se ele preencher, manda); 2) NOVIDADES.md da raiz, onde\n# cada pacote anota o que muda pra quem instala, em\n# portugues e ingles; 3) titulos das secoes do CHANGELOG\n# depois da ultima versao fechada. Sem bastidor nem numero\n# de pacote no texto final.\nimport argparse\nimport os\nimport pathlib\nimport re\nimport sys\n\nPADRAO = {"melhorias e correcoes.", "melhorias e correções."}\n\n\ndef bullets(secao):\n    itens = []\n    atual = None\n    for linha in secao.splitlines():\n        if linha.startswith("- "):\n            if atual:\n                itens.append(atual)\n            atual = linha[2:].strip()\n        elif atual and linha.startswith("  ") and linha.strip():\n            atual += " " + linha.strip()\n    if atual:\n        itens.append(atual)\n    return [i for i in itens if i]\n\n\ndef do_arquivo(versao):\n    caminho = pathlib.Path("NOVIDADES.md")\n    if not caminho.exists():\n        return None\n    texto = caminho.read_text(encoding="utf-8")\n    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)\n    partes = re.split(r"^##\\s+", texto, flags=re.M)\n    pt, en = [], []\n    for parte in partes:\n        cabeca, _, resto = parte.partition("\\n")\n        nome = cabeca.strip().lower()\n        if nome.startswith("portugu"):\n            pt = bullets(resto)\n        elif nome.startswith("english"):\n            en = bullets(resto)\n    if not pt and not en:\n        return None\n    linhas = [f"🎌 **INKVERSE {versao} — o que tem de novo**", ""]\n    linhas += [f"- {i}" for i in pt] or ["- Melhorias e correções."]\n    linhas += ["", "Boa leitura e bom episódio! 🍿", "", "---", ""]\n    linhas += [f"🎌 **INKVERSE {versao} — what\'s new**", ""]\n    linhas += [f"- {i}" for i in en] or ["- Improvements and fixes."]\n    linhas += ["", "Happy reading and happy watching! 🍿"]\n    return "\\n".join(linhas)\n\n\ndef do_changelog(versao):\n    caminho = pathlib.Path("CHANGELOG.md")\n    if not caminho.exists():\n        return None\n    texto = caminho.read_text(encoding="utf-8")\n    fechamentos = list(re.finditer(r"^## INKVERSE \\d+\\.\\d+.*$", texto, re.M))\n    if fechamentos:\n        texto = texto[fechamentos[-1].end():]\n    ate = 0\n    pendentes = pathlib.Path("NOVIDADES.md")\n    if pendentes.exists():\n        marca = re.search(r"ate-pacote:\\s*(\\d+)", pendentes.read_text(encoding="utf-8"))\n        if marca:\n            ate = int(marca.group(1))\n    titulos = []\n    correcoes = 0\n    for m in re.finditer(r"^## INKVERSE pacote (\\d+) — (.+)$", texto, re.M):\n        if int(m.group(1)) <= ate:\n            continue\n        titulo = re.sub(r"\\s*\\(item \\d+ do PDF\\)\\s*$", "", m.group(2)).strip()\n        if titulo.lower().startswith(("correção", "correcao")):\n            correcoes += 1\n        elif titulo:\n            titulos.append(titulo[0].upper() + titulo[1:])\n    if not titulos and not correcoes:\n        return None\n    linhas = [f"🎌 **INKVERSE {versao} — o que tem de novo**", ""]\n    linhas += [f"- {t}" for t in titulos]\n    if correcoes:\n        linhas.append("- Correções e melhorias de estabilidade.")\n    linhas += ["", "Boa leitura e bom episódio! 🍿", "", "---", ""]\n    linhas += [f"🎌 **INKVERSE {versao} — what\'s new**", ""]\n    linhas.append("- New features, improvements and fixes in this update.")\n    linhas += ["", "Happy reading and happy watching! 🍿"]\n    return "\\n".join(linhas)\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument("--versao", required=True)\n    args = parser.parse_args()\n    entrada = os.environ.get("NOTAS_INPUT", "").strip()\n    if entrada and entrada.lower() not in PADRAO:\n        print(entrada)\n        return 0\n    texto = do_arquivo(args.versao) or do_changelog(args.versao)\n    if not texto:\n        texto = "Melhorias e correções.\\n\\nImprovements and fixes."\n    print(texto)\n    return 0\n\n\nif __name__ == "__main__":\n    sys.exit(main())\n',
    "NOVIDADES.md": '<!-- Novidades pendentes da proxima release.\n     Cada pacote anota aqui, em linguagem simples pra quem\n     instala, o que tem de novo e o que melhorou, em\n     portugues e ingles. Ao montar o APK com o campo\n     "novidades" vazio, o Montar usa este arquivo sozinho\n     e limpa a lista depois de publicar a release. -->\n\n## Português\n\n- Layouts com estrutura própria: cada layout escolhido muda o Início e a barra de baixo de verdade, com herói grande, sinopse, botão de assistir e fileiras no formato de cada app.\n- Extensões todas visíveis: a lista de extensões de anime mostra tudo direto, sem aviso de extensões ocultas nem botão pra mostrar.\n- WebView nas extensões de anime: o globo abre o site da fonte dentro do app, igual ao lado mangá.\n\n## English\n\n- Layouts with their own structure: each chosen layout truly changes Home and the bottom bar, with a large hero, synopsis, watch button and rows in each app\'s format.\n- All extensions visible: the anime extensions list shows everything right away, with no hidden-extensions notice or show button.\n- WebView in anime extensions: the globe opens the source website inside the app, just like on the manga side.\n',
}


def main() -> int:
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("CHANGELOG.md nao encontrado; abortando.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 177" not in texto_changelog:
        print("Pacote 177 ainda nao aplicado; abortando sem escrever.")
        return 1
    for caminho, conteudo in NOVOS.items():
        arquivo = ROOT / caminho
        if arquivo.exists() and arquivo.read_text(encoding="utf-8") != conteudo:
            print("Arquivo ja existe diferente: " + caminho)
            return 1
    for caminho, conteudo in NOVOS.items():
        arquivo = ROOT / caminho
        if not arquivo.exists():
            arquivo.write_text(conteudo, encoding="utf-8")
    if "pacote 178" not in texto_changelog:
        changelog.write_text(
            texto_changelog.rstrip("\n") + "\n" + SECAO, encoding="utf-8"
        )
    print("Pacote 178 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
