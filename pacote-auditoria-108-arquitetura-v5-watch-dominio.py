#!/usr/bin/env python3
# Pacote 108 - arquitetura v5: fronteira de dominio do Watch.
# Sobre o main com 11-107 aplicados. Adiciona verbatim do zip v5 (sem o
# prefixo inkverse_work/): docs/architecture/WATCH-BOUNDARY-STEP-5.md e
# feature/watch/.../domain/WatchDomain.kt - IDs opacos, WatchAnime/
# WatchEpisode, WatchPlaybackRequest/Progress e interface WatchRepository,
# sem dependencia de app, data ou source-api. E a secao nova no fim do
# CHANGELOG.md. Nao move tela, banco, fontes nem player; a integracao
# concreta implementa WatchRepository sobre as queries existentes, sem
# segundo banco. Arquivo existente e diferente aborta sem sobrescrever.
import base64
import os
import sys

ARQUIVOS = {
    "docs/architecture/WATCH-BOUNDARY-STEP-5.md": (
        "IyBJTktWRVJTRSBXYXRjaCDigJQgZXRhcGEgNTogZnJvbnRlaXJhIGRlIGRvbcOtbmlvCgojIyBPYmpldGl2bwoKRGVmaW5pciBj"
        "b250cmF0b3MgaW5kZXBlbmRlbnRlcyBwYXJhIGEgZXhwZXJpw6puY2lhIGRlIGFuaW1lIHNlbSBtb3ZlciwgZHVwbGljYXIgb3Ug"
        "c3Vic3RpdHVpciBwcmVtYXR1cmFtZW50ZSBhIGltcGxlbWVudGHDp8OjbyBsZWdhZGEgZGUgY2F0w6Fsb2dvLCBiYW5jbyBlIHBs"
        "YXllci4KCiMjIE8gcXVlIGrDoSBleGlzdGUgbmEgYmFzZSBhdWRpdGFkYQoKLSBGb250ZXMgZGUgYW5pbWUgZW0gYHNvdXJjZS1h"
        "cGkvLi4uL2FuaW1lc291cmNlYC4KLSBUZWxhcyBlIGZsdXhvcyBkZSBjYXTDoWxvZ28vYmlibGlvdGVjYSBlbSBgYXBwLy4uLi91"
        "aS9icm93c2UvYW5pbWVgLgotIFBsYXllciBlbSBgYXBwLy4uLi91aS9wbGF5ZXJgLgotIFBlcnNpc3TDqm5jaWEgZGUgYW5pbWUs"
        "IGVwaXPDs2Rpb3MgZSBoaXN0w7NyaWNvIGVtIGBkYXRhLy4uLi9hbmltZS5zcWAuCi0gVGFiZWxhcyBzZXBhcmFkYXMgcGFyYSBj"
        "YXRlZ29yaWFzLCBwYXN0YXMsIGFzc2lzdGlyIGRlcG9pcyBlIG5vdGFzLgoKIyMgQ29udHJhdG9zIGFkaWNpb25hZG9zCgpgZmVh"
        "dHVyZS93YXRjaC8uLi4vZG9tYWluL1dhdGNoRG9tYWluLmt0YCBkZWZpbmUgSURzIG9wYWNvcywgcmVzdW1vcyBkZSBhbmltZSwg"
        "ZXBpc8OzZGlvcywgcGVkaWRvIGRlIHJlcHJvZHXDp8OjbywgcHJvZ3Jlc3NvIGUgYFdhdGNoUmVwb3NpdG9yeWAuCgpPIG3Ds2R1"
        "bG8gYGZlYXR1cmU6d2F0Y2hgIG7Do28gcmVjZWJlIGRlcGVuZMOqbmNpYSBkaXJldGEgZGUgYGFwcGAsIGBkYXRhYCBvdSBgc291"
        "cmNlLWFwaWAuIEEgY2FtYWRhIGRlIGludGVncmHDp8OjbyBkZXZlcsOhIGltcGxlbWVudGFyIGBXYXRjaFJlcG9zaXRvcnlgIHVz"
        "YW5kbyBvcyByZXBvc2l0w7NyaW9zL3F1ZXJpZXMgZXhpc3RlbnRlcyBlIGFkYXB0YXIgYFdhdGNoUGxheWJhY2tSZXF1ZXN0YCBw"
        "YXJhIGEgZW50cmFkYSByZWFsIGRvIHBsYXllci4KCiMjIFJlZ3JhcyBkZSBpbnRlZ3Jhw6fDo28KCjEuIE7Do28gY3JpYXIgdW0g"
        "c2VndW5kbyBiYW5jbyBkZSBhbmltZS4gUmV1dGlsaXphciBhcyB0YWJlbGFzIGBhbmltZWAsIGBhbmltZV9lcGlzb2RlYCBlIGBh"
        "bmltZV9oaXN0b3J5YCBleGlzdGVudGVzLgoyLiBOw6NvIGR1cGxpY2FyIGZvbnRlcy9leHRlbnPDtWVzLiBPIGNhdMOhbG9nbyBk"
        "ZXZlIGNvbnN1bWlyIG8gbWVjYW5pc21vIGRlIGZvbnRlcyBqw6EgZXhpc3RlbnRlLgozLiBOw6NvIHJlaW1wbGVtZW50YXIgbyBw"
        "bGF5ZXIgbmVzdGEgZXRhcGEuIE8gYWRhcHRhZG9yIGRldmUgZW5jYW1pbmhhciBhIHJlcHJvZHXDp8OjbyBwYXJhIGBQbGF5ZXJB"
        "Y3Rpdml0eWAvZmx1eG8gYXR1YWwgYXDDs3MgY29uZmlybWFyIHN1YSBBUEkgcmVhbC4KNC4gUHJvZ3Jlc3NvIGRldmUgc2VyIHBl"
        "cnNpc3RpZG8gcGVsYSBjYW1hZGEgZGUgZGFkb3MsIGNvbSBJRHMgZGUgZXBpc8OzZGlvIGV4aXN0ZW50ZXMuCjUuIEEgZmVhdHVy"
        "ZSBuw6NvIGRldmUgaW1wb3J0YXIgY2xhc3NlcyBgZXUua2FuYWRlLnRhY2hpeW9taWAgZGlyZXRhbWVudGUuCgojIyBMaW1pdGVz"
        "IGRlc3RhIGV0YXBhCgpFc3RhIGVudHJlZ2EgZXN0YWJlbGVjZSBjb250cmF0b3MgZGUgZG9tw61uaW87IG7Do28gbWlncmEgdGVs"
        "YXMsIHBsYXllciwgZG93bmxvYWRzIG5lbSBjb25zdWx0YXMgU1FMLiBUYW1iw6ltIG7Do28gZGVjbGFyYSBjb21waWxhw6fDo28g"
        "b3UgdGVzdGVzIGV4ZWN1dGFkb3MuIEEgaW50ZWdyYcOnw6NvIGNvbmNyZXRhIMOpIGEgcHLDs3hpbWEgdGFyZWZhIGUgcHJlY2lz"
        "YSBzZXIgdmFsaWRhZGEgY29tIEdyYWRsZS9BbmRyb2lkIFNESy4K"
    ),
    "feature/watch/src/main/kotlin/app/inkverse/feature/watch/domain/WatchDomain.kt": (
        "cGFja2FnZSBhcHAuaW5rdmVyc2UuZmVhdHVyZS53YXRjaC5kb21haW4KCi8qKiBTdGFibGUgaWRlbnRpZmllcnMgYXJlIG93bmVk"
        "IGJ5IHRoZSBsZWdhY3kgZGF0YSBsYXllcjsgZmVhdHVyZSBBUElzIGV4cG9zZSBvcGFxdWUgSURzLiAqLwpASnZtSW5saW5lCnB1"
        "YmxpYyB2YWx1ZSBjbGFzcyBXYXRjaEFuaW1lSWQocHVibGljIHZhbCB2YWx1ZTogTG9uZykKCkBKdm1JbmxpbmUKcHVibGljIHZh"
        "bHVlIGNsYXNzIFdhdGNoRXBpc29kZUlkKHB1YmxpYyB2YWwgdmFsdWU6IExvbmcpCgpASnZtSW5saW5lCnB1YmxpYyB2YWx1ZSBj"
        "bGFzcyBXYXRjaFNvdXJjZUlkKHB1YmxpYyB2YWwgdmFsdWU6IExvbmcpCgovKiogUmVhZC1vbmx5IGFuaW1lIHN1bW1hcnkgc3Vp"
        "dGFibGUgZm9yIGNhdGFsb2d1ZSwgbGlicmFyeSBhbmQgY29udGludWUtd2F0Y2hpbmcgVUkuICovCnB1YmxpYyBkYXRhIGNsYXNz"
        "IFdhdGNoQW5pbWUoCiAgICB2YWwgaWQ6IFdhdGNoQW5pbWVJZCwKICAgIHZhbCBzb3VyY2VJZDogV2F0Y2hTb3VyY2VJZCwKICAg"
        "IHZhbCB0aXRsZTogU3RyaW5nLAogICAgdmFsIHRodW1ibmFpbFVybDogU3RyaW5nPywKICAgIHZhbCBkZXNjcmlwdGlvbjogU3Ry"
        "aW5nPywKICAgIHZhbCBnZW5yZXM6IExpc3Q8U3RyaW5nPiwKICAgIHZhbCBpbkxpYnJhcnk6IEJvb2xlYW4sCikKCi8qKiBFcGlz"
        "b2RlIG1ldGFkYXRhIGFuZCBwZXJzaXN0ZWQgcGxheWJhY2sgcHJvZ3Jlc3MuICovCnB1YmxpYyBkYXRhIGNsYXNzIFdhdGNoRXBp"
        "c29kZSgKICAgIHZhbCBpZDogV2F0Y2hFcGlzb2RlSWQsCiAgICB2YWwgYW5pbWVJZDogV2F0Y2hBbmltZUlkLAogICAgdmFsIHRp"
        "dGxlOiBTdHJpbmcsCiAgICB2YWwgbnVtYmVyOiBEb3VibGUsCiAgICB2YWwgaXNXYXRjaGVkOiBCb29sZWFuLAogICAgdmFsIHBv"
        "c2l0aW9uTXM6IExvbmcsCiAgICB2YWwgZHVyYXRpb25NczogTG9uZywKKSB7CiAgICBwdWJsaWMgdmFsIGlzSW5Qcm9ncmVzczog"
        "Qm9vbGVhbgogICAgICAgIGdldCgpID0gIWlzV2F0Y2hlZCAmJiBwb3NpdGlvbk1zID4gMEwgJiYgKGR1cmF0aW9uTXMgPD0gMEwg"
        "fHwgcG9zaXRpb25NcyA8IGR1cmF0aW9uTXMpCn0KCi8qKiBSZXF1ZXN0IHBhc3NlZCBmcm9tIFdhdGNoIFVJIHRvIHRoZSBleGlz"
        "dGluZyBwbGF5YmFjayBpbXBsZW1lbnRhdGlvbi4gKi8KcHVibGljIGRhdGEgY2xhc3MgV2F0Y2hQbGF5YmFja1JlcXVlc3QoCiAg"
        "ICB2YWwgYW5pbWVJZDogV2F0Y2hBbmltZUlkLAogICAgdmFsIGVwaXNvZGVJZDogV2F0Y2hFcGlzb2RlSWQsCiAgICB2YWwgc3Rh"
        "cnRQb3NpdGlvbk1zOiBMb25nID0gMEwsCikgewogICAgaW5pdCB7CiAgICAgICAgcmVxdWlyZShzdGFydFBvc2l0aW9uTXMgPj0g"
        "MEwpIHsgIlBsYXliYWNrIHBvc2l0aW9uIGNhbm5vdCBiZSBuZWdhdGl2ZSIgfQogICAgfQp9CgovKiogUHJvZ3Jlc3MgdXBkYXRl"
        "cyBhcmUgcGVyc2lzdGVkIGJ5IHRoZSBkYXRhIGxheWVyLCBuZXZlciBieSB0aGUgVUkgZmVhdHVyZS4gKi8KcHVibGljIGRhdGEg"
        "Y2xhc3MgV2F0Y2hQbGF5YmFja1Byb2dyZXNzKAogICAgdmFsIGVwaXNvZGVJZDogV2F0Y2hFcGlzb2RlSWQsCiAgICB2YWwgcG9z"
        "aXRpb25NczogTG9uZywKICAgIHZhbCBkdXJhdGlvbk1zOiBMb25nLAogICAgdmFsIHVwZGF0ZWRBdEVwb2NoTXM6IExvbmcsCikg"
        "ewogICAgaW5pdCB7CiAgICAgICAgcmVxdWlyZShwb3NpdGlvbk1zID49IDBMKSB7ICJQbGF5YmFjayBwb3NpdGlvbiBjYW5ub3Qg"
        "YmUgbmVnYXRpdmUiIH0KICAgICAgICByZXF1aXJlKGR1cmF0aW9uTXMgPj0gMEwpIHsgIkR1cmF0aW9uIGNhbm5vdCBiZSBuZWdh"
        "dGl2ZSIgfQogICAgICAgIHJlcXVpcmUodXBkYXRlZEF0RXBvY2hNcyA+PSAwTCkgeyAiVGltZXN0YW1wIGNhbm5vdCBiZSBuZWdh"
        "dGl2ZSIgfQogICAgfQp9CgovKiogRmVhdHVyZS1mYWNpbmcgcmVwb3NpdG9yeSBib3VuZGFyeS4gSW1wbGVtZW50YXRpb25zIGJl"
        "bG9uZyBpbiBhIGRhdGEgaW50ZWdyYXRpb24gbW9kdWxlLiAqLwpwdWJsaWMgaW50ZXJmYWNlIFdhdGNoUmVwb3NpdG9yeSB7CiAg"
        "ICBwdWJsaWMgc3VzcGVuZCBmdW4gZ2V0TGlicmFyeSgpOiBMaXN0PFdhdGNoQW5pbWU+CiAgICBwdWJsaWMgc3VzcGVuZCBmdW4g"
        "Z2V0QW5pbWUoYW5pbWVJZDogV2F0Y2hBbmltZUlkKTogV2F0Y2hBbmltZT8KICAgIHB1YmxpYyBzdXNwZW5kIGZ1biBnZXRFcGlz"
        "b2RlcyhhbmltZUlkOiBXYXRjaEFuaW1lSWQpOiBMaXN0PFdhdGNoRXBpc29kZT4KICAgIHB1YmxpYyBzdXNwZW5kIGZ1biBnZXRD"
        "b250aW51ZVdhdGNoaW5nKGxpbWl0OiBJbnQpOiBMaXN0PFBhaXI8V2F0Y2hBbmltZSwgV2F0Y2hFcGlzb2RlPj4KICAgIHB1Ymxp"
        "YyBzdXNwZW5kIGZ1biBzYXZlUHJvZ3Jlc3MocHJvZ3Jlc3M6IFdhdGNoUGxheWJhY2tQcm9ncmVzcykKICAgIHB1YmxpYyBzdXNw"
        "ZW5kIGZ1biBzZXRXYXRjaGVkKGVwaXNvZGVJZDogV2F0Y2hFcGlzb2RlSWQsIHdhdGNoZWQ6IEJvb2xlYW4pCn0K"
    ),
}

CHANGELOG = "CHANGELOG.md"
SECAO_ANTERIOR = "## INKVERSE architecture v4"
SECAO = """## INKVERSE arquitetura — etapa 5

- Adicionados contratos de domínio independentes para Watch: IDs, anime, episódios, pedido de reprodução, progresso e repositório.
- Documentado o inventário real da implementação legada e as regras para integrar catálogo, persistência e player sem duplicar sistemas.
- Nenhuma tela, tabela ou implementação de player foi movida nesta etapa.
- Compilação e testes permanecem pendentes de execução em ambiente com Gradle/Android SDK disponíveis.
"""


def ler(caminho):
    if not os.path.exists(caminho):
        return None
    with open(caminho, "rb") as f:
        return f.read()


def main():
    # Confere tudo antes de escrever qualquer coisa.
    pendentes = []
    for caminho, b64 in ARQUIVOS.items():
        conteudo = base64.b64decode(b64)
        atual = ler(caminho)
        if atual is None:
            pendentes.append((caminho, conteudo))
        elif atual == conteudo:
            print(f"ja aplicado: {caminho}")
        else:
            print(f"ERRO: {caminho} ja existe e esta diferente; nada foi alterado.")
            return 1

    changelog_atual = ler(CHANGELOG)
    if changelog_atual is None:
        print(f"ERRO: {CHANGELOG} nao existe; nada foi alterado.")
        return 1
    changelog_texto = changelog_atual.decode("utf-8")
    if "## INKVERSE arquitetura \u2014 etapa 5" in changelog_texto:
        print(f"ja aplicado: {CHANGELOG}")
        changelog_novo = None
    elif changelog_texto.count(SECAO_ANTERIOR) != 1:
        print(f"ERRO: secao da v4 nao encontrada em {CHANGELOG} (pacote 107 ainda nao aplicou?); nada foi alterado.")
        return 1
    else:
        changelog_novo = changelog_texto.rstrip("\n") + "\n\n" + SECAO

    for caminho, conteudo in pendentes:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "wb") as f:
            f.write(conteudo)
        print(f"aplicado: {caminho}")
    if changelog_novo is not None:
        with open(CHANGELOG, "w", encoding="utf-8") as f:
            f.write(changelog_novo)
        print(f"aplicado: {CHANGELOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
