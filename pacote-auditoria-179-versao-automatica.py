#!/usr/bin/env python3
# INKVERSE pacote 179 - versao automatica no Montar.
# Pedido do Jefferson: "A versao tambem automatica no
# Montar", junto das novidades automaticas do 178.
# Campo "versao" vazio = proximo numero sozinho, pelo
# escolher-versao.py novo na raiz: versao do codigo que
# ainda nao virou release sai ela mesma (nada pula
# numero); ja lancada, sobe o segundo numero da maior
# release (depois da 6.0 sai 6.1). Campo preenchido
# continua mandando (ex.: 7.0). O Montar usar o script
# e edicao manual dele no workflow (arquivo completo
# final entregue junto, substituindo o do 178); pacote
# nao altera .github/workflows/.
# Construido sobre o main com 11-178, sem desfazer nada.
# Idempotente e de estado parcial: confere tudo antes
# de escrever; arquivo novo diferente aborta.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

SECAO = '\n## INKVERSE pacote 179 — versão automática no Montar\n\n- Pedido do Jefferson: a versão também automática ao\n  montar o APK, junto das novidades automáticas do\n  pacote 178. Campo "versao" vazio = próximo número\n  sozinho, pelo script novo escolher-versao.py na raiz:\n  se a versão do código ainda não virou release, ela\n  mesma sai (nada pula número, nem se uma montagem\n  falhar no meio); se já virou, sobe o segundo número\n  da maior release existente (depois da 6.0 sai 6.1).\n  O versionCode acompanha como já fazia. Campo\n  preenchido continua mandando, pra fechar versão\n  grande quando ele quiser (ex.: 7.0), com as recusas\n  de sempre pra número menor ou release repetida. O\n  texto automático de novidades usa a versão gerada\n  no título.\n- O Montar usar o escolher-versao.py é edição manual\n  dele no workflow (arquivo completo final entregue\n  junto, novidades + versão automáticas num colar só,\n  substituindo o do pacote 178), porque pacote não\n  altera .github/workflows/.\n'

NOVOS = {"escolher-versao.py": '#!/usr/bin/env python3\n# INKVERSE: escolhe a proxima versao do Montar sozinho.\n# Regra: se a versao do codigo ainda nao virou release,\n# ela mesma e a proxima (nada pula numero). Se ja virou\n# release, sobe o segundo numero da maior release que\n# existe (depois da 6.0 sai 6.1; depois da 6.9, 6.10).\n# Nunca repete nem volta. Campo "versao" preenchido no\n# Montar continua mandando; este script so roda com o\n# campo vazio.\nimport argparse\nimport os\nimport pathlib\nimport re\nimport sys\n\n\ndef ler(texto):\n    m = re.fullmatch(r"v?(\\d+)\\.(\\d+)", (texto or "").strip())\n    return (int(m.group(1)), int(m.group(2))) if m else None\n\n\ndef proxima(atual, releases):\n    existentes = [r for r in (ler(x) for x in releases) if r]\n    if not existentes or atual > max(existentes):\n        return atual\n    maior = max(existentes)\n    return (maior[0], maior[1] + 1)\n\n\ndef versao_do_codigo():\n    texto = pathlib.Path("app/build.gradle.kts").read_text(encoding="utf-8")\n    m = re.search(r\'versionName = "(\\d+\\.\\d+)"\', texto)\n    if not m:\n        raise SystemExit("versionName nao encontrado em app/build.gradle.kts")\n    return ler(m.group(1))\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument("--atual", default="")\n    parser.add_argument("--releases", default="")\n    args = parser.parse_args()\n    atual = ler(args.atual) if args.atual else versao_do_codigo()\n    if not atual:\n        raise SystemExit("versao atual invalida: " + args.atual)\n    bruto = args.releases or os.environ.get("RELEASES", "")\n    releases = re.split(r"[\\s,;]+", bruto.strip()) if bruto.strip() else []\n    escolhida = proxima(atual, releases)\n    print(f"{escolhida[0]}.{escolhida[1]}")\n    return 0\n\n\nif __name__ == "__main__":\n    sys.exit(main())\n'}

BULLET_PT = '- Atualização mais fácil: cada nova versão já sai com o número e o texto de novidades gerados sozinhos ao montar o app.'
BULLET_EN = "- Easier updates: each new version now comes out with its number and what's-new text generated automatically when the app is built."


def main() -> int:
    changelog = ROOT / "CHANGELOG.md"
    novidades = ROOT / "NOVIDADES.md"
    if not changelog.exists() or not novidades.exists():
        print("CHANGELOG.md ou NOVIDADES.md nao encontrado; abortando.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 178" not in texto_changelog:
        print("Pacote 178 ainda nao aplicado; abortando sem escrever.")
        return 1
    texto_novidades = novidades.read_text(encoding="utf-8")
    if "## English" not in texto_novidades:
        print("NOVIDADES.md sem a secao English; abortando sem escrever.")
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
    if BULLET_PT not in texto_novidades:
        texto_novidades = texto_novidades.replace(
            "\n## English", "\n" + BULLET_PT + "\n\n## English", 1
        )
    if BULLET_EN not in texto_novidades:
        texto_novidades = texto_novidades.rstrip("\n") + "\n" + BULLET_EN + "\n"
    novidades.write_text(texto_novidades, encoding="utf-8")
    if "pacote 179" not in texto_changelog:
        changelog.write_text(
            texto_changelog.rstrip("\n") + "\n" + SECAO, encoding="utf-8"
        )
    print("Pacote 179 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
