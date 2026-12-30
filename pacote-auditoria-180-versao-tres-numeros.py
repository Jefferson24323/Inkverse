#!/usr/bin/env python3
# INKVERSE pacote 180 - esquema de versao em tres
# numeros com virada. Pedido do Jefferson: "Vai ser
# assim ex: 0.6.1, 0.6.2..... 0.6.9 quando chegar no
# 0.6.9 vai 0.7.0 e no final quando estiver 0.9.9 vai
# pra 1.0.0 assim por diante". A sequencia continua de
# onde esta, no mesmo desenho: o codigo em 6.1 vira
# 6.1.0, depois 6.1.1 ... 6.1.9, vira 6.2.0, e
# 6.9.9 vira 7.0.0. Nao volta pra 0.6.x, que seria
# menor que a release 6.0 ja publicada e confundiria a
# atualizacao do app. Ajusta o escolher-versao.py do
# pacote 179 (incremento com virada, versao antiga de
# dois numeros vale como x.y.0) e o versionName do
# codigo (6.1 -> 6.1.0). Campo "versao" preenchido no
# Montar continua mandando. O workflow aceitar tres
# numeros e edicao manual dele (arquivo completo
# atualizado entregue junto, substituindo o anterior);
# pacote nao altera .github/workflows/.
# Construido sobre o main com 11-179, sem desfazer nada.
# Idempotente e de estado parcial: confere tudo antes
# de escrever; arquivo diferente aborta.
import pathlib
import re
import sys

ROOT = pathlib.Path.cwd()

SECAO = '\n## INKVERSE pacote 180 — versão em três números com virada\n\n- Pedido do Jefferson: o esquema da versão automática\n  passa a ser três números com virada — sobe o último\n  até 9, depois zera e sobe o do meio (exemplo dele:\n  0.6.9 vira 0.7.0); do meio e último em 9, sobe o\n  primeiro e zera os outros (0.9.9 vira 1.0.0). A\n  sequência continua de onde está, no mesmo desenho:\n  o código em 6.1 vira 6.1.0, depois 6.1.1 até 6.1.9,\n  vira 6.2.0, e 6.9.9 vira 7.0.0. Não volta pra\n  0.6.x, que seria menor que a release 6.0 já\n  publicada e confundiria a atualização do app.\n- O escolher-versao.py do pacote 179 passa a\n  incrementar com virada e ler versão antiga de dois\n  números como x.y.0 (release v6.1 conta como 6.1.0,\n  sem repetir). O versionName do código vira 6.1.0;\n  o versionCode não muda neste pacote. Campo "versao"\n  preenchido no Montar continua mandando.\n- O workflow aceitar três números no campo e na\n  comparação é edição manual dele (arquivo completo\n  atualizado entregue junto, substituindo o anterior),\n  porque pacote não altera .github/workflows/.\n'

ESCOLHER_ANTIGO = '#!/usr/bin/env python3\n# INKVERSE: escolhe a proxima versao do Montar sozinho.\n# Regra: se a versao do codigo ainda nao virou release,\n# ela mesma e a proxima (nada pula numero). Se ja virou\n# release, sobe o segundo numero da maior release que\n# existe (depois da 6.0 sai 6.1; depois da 6.9, 6.10).\n# Nunca repete nem volta. Campo "versao" preenchido no\n# Montar continua mandando; este script so roda com o\n# campo vazio.\nimport argparse\nimport os\nimport pathlib\nimport re\nimport sys\n\n\ndef ler(texto):\n    m = re.fullmatch(r"v?(\\d+)\\.(\\d+)", (texto or "").strip())\n    return (int(m.group(1)), int(m.group(2))) if m else None\n\n\ndef proxima(atual, releases):\n    existentes = [r for r in (ler(x) for x in releases) if r]\n    if not existentes or atual > max(existentes):\n        return atual\n    maior = max(existentes)\n    return (maior[0], maior[1] + 1)\n\n\ndef versao_do_codigo():\n    texto = pathlib.Path("app/build.gradle.kts").read_text(encoding="utf-8")\n    m = re.search(r\'versionName = "(\\d+\\.\\d+)"\', texto)\n    if not m:\n        raise SystemExit("versionName nao encontrado em app/build.gradle.kts")\n    return ler(m.group(1))\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument("--atual", default="")\n    parser.add_argument("--releases", default="")\n    args = parser.parse_args()\n    atual = ler(args.atual) if args.atual else versao_do_codigo()\n    if not atual:\n        raise SystemExit("versao atual invalida: " + args.atual)\n    bruto = args.releases or os.environ.get("RELEASES", "")\n    releases = re.split(r"[\\s,;]+", bruto.strip()) if bruto.strip() else []\n    escolhida = proxima(atual, releases)\n    print(f"{escolhida[0]}.{escolhida[1]}")\n    return 0\n\n\nif __name__ == "__main__":\n    sys.exit(main())\n'
ESCOLHER_NOVO = '#!/usr/bin/env python3\n# INKVERSE: escolhe a proxima versao do Montar sozinho.\n# Esquema de tres numeros com virada, como o Jefferson\n# definiu: sobe o ultimo ate 9, depois zera e sobe o do\n# meio (6.1.9 -> 6.2.0); do meio e ultimo em 9, sobe o\n# primeiro e zera os outros (6.9.9 -> 7.0.0, igual ao\n# 0.9.9 -> 1.0.0 do exemplo dele). A sequencia continua\n# de onde esta: codigo em 6.1 vira 6.1.0, sem voltar pra\n# 0.6.x, que seria menor que a release 6.0 ja publicada.\n# Regra: se a versao do codigo ainda nao virou release,\n# ela mesma e a proxima (nada pula numero). Se ja virou\n# release, incrementa a maior release que existe, com\n# virada. Versao antiga de dois numeros vale como x.y.0.\n# Nunca repete nem volta. Campo "versao" preenchido no\n# Montar continua mandando; este script so roda com o\n# campo vazio.\nimport argparse\nimport os\nimport pathlib\nimport re\nimport sys\n\n\ndef ler(texto):\n    m = re.fullmatch(r"v?(\\d+)\\.(\\d+)(?:\\.(\\d+))?", (texto or "").strip())\n    if not m:\n        return None\n    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))\n\n\ndef incrementa(versao):\n    maior, meio, ultimo = versao\n    if ultimo < 9:\n        return (maior, meio, ultimo + 1)\n    if meio < 9:\n        return (maior, meio + 1, 0)\n    return (maior + 1, 0, 0)\n\n\ndef proxima(atual, releases):\n    existentes = [r for r in (ler(x) for x in releases) if r]\n    if not existentes or atual > max(existentes):\n        return atual\n    return incrementa(max(existentes))\n\n\ndef versao_do_codigo():\n    texto = pathlib.Path("app/build.gradle.kts").read_text(encoding="utf-8")\n    m = re.search(r\'versionName = "(\\d+\\.\\d+(?:\\.\\d+)?)"\', texto)\n    if not m:\n        raise SystemExit("versionName nao encontrado em app/build.gradle.kts")\n    return ler(m.group(1))\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument("--atual", default="")\n    parser.add_argument("--releases", default="")\n    args = parser.parse_args()\n    atual = ler(args.atual) if args.atual else versao_do_codigo()\n    if not atual:\n        raise SystemExit("versao atual invalida: " + args.atual)\n    bruto = args.releases or os.environ.get("RELEASES", "")\n    releases = re.split(r"[\\s,;]+", bruto.strip()) if bruto.strip() else []\n    escolhida = proxima(atual, releases)\n    print(f"{escolhida[0]}.{escolhida[1]}.{escolhida[2]}")\n    return 0\n\n\nif __name__ == "__main__":\n    sys.exit(main())\n'

BULLET_PT = '- Número da versão em três partes: as próximas versões seguem 6.1.0, 6.1.1 até 6.1.9, depois 6.2.0, e assim por diante.'
BULLET_EN = '- Three-part version number: upcoming versions go 6.1.0, 6.1.1 up to 6.1.9, then 6.2.0, and so on.'


def main() -> int:
    changelog = ROOT / "CHANGELOG.md"
    novidades = ROOT / "NOVIDADES.md"
    escolher = ROOT / "escolher-versao.py"
    gradle = ROOT / "app" / "build.gradle.kts"
    for caminho in (changelog, novidades, escolher, gradle):
        if not caminho.exists():
            print(str(caminho) + " nao encontrado; abortando.")
            return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 179" not in texto_changelog:
        print("Pacote 179 ainda nao aplicado; abortando sem escrever.")
        return 1
    texto_novidades = novidades.read_text(encoding="utf-8")
    if "## English" not in texto_novidades:
        print("NOVIDADES.md sem a secao English; abortando sem escrever.")
        return 1
    texto_escolher = escolher.read_text(encoding="utf-8")
    if texto_escolher not in (ESCOLHER_ANTIGO, ESCOLHER_NOVO):
        print("escolher-versao.py ja existe diferente; abortando.")
        return 1
    texto_gradle = gradle.read_text(encoding="utf-8")
    achados = re.findall(r'versionName = "(\d+\.\d+(?:\.\d+)?)"', texto_gradle)
    if len(achados) != 1:
        print("versionName nao encontrado uma unica vez; abortando.")
        return 1
    # Confere tudo antes de escrever qualquer arquivo.
    if texto_escolher == ESCOLHER_ANTIGO:
        escolher.write_text(ESCOLHER_NOVO, encoding="utf-8")
    atual = achados[0]
    if atual.count(".") == 1:
        texto_gradle = texto_gradle.replace(
            'versionName = "' + atual + '"',
            'versionName = "' + atual + '.0"',
            1,
        )
        gradle.write_text(texto_gradle, encoding="utf-8")
    if BULLET_PT not in texto_novidades:
        texto_novidades = texto_novidades.replace(
            "\n## English", "\n" + BULLET_PT + "\n\n## English", 1
        )
    if BULLET_EN not in texto_novidades:
        texto_novidades = texto_novidades.rstrip("\n") + "\n" + BULLET_EN + "\n"
    novidades.write_text(texto_novidades, encoding="utf-8")
    if "pacote 180" not in texto_changelog:
        changelog.write_text(
            texto_changelog.rstrip("\n") + "\n" + SECAO, encoding="utf-8"
        )
    print("Pacote 180 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
