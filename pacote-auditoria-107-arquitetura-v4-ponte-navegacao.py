#!/usr/bin/env python3
# Pacote 107 - arquitetura v4: ponte de navegacao legada + testes.
# Sobre o main com 11-106 aplicados. Adiciona verbatim do zip v4 (sem o
# prefixo inkverse_work/): docs/architecture/INTEGRATION-STEP-4.md,
# InkverseLegacySectionMapping.kt (abas atuais -> secoes HOME/READ/
# DISCOVER/PROFILE; WATCH ainda sem aba propria, de proposito) e os
# testes do reducer e do mapeamento. Edita feature/home/build.gradle.kts
# (testImplementation bundles.test + junit launcher) e o CHANGELOG.md
# (secao nova no fim). Nao troca tela, aba, leitor nem player.
# Arquivo existente e diferente aborta sem sobrescrever nada.
import base64
import os
import sys

ARQUIVOS = {
    "docs/architecture/INTEGRATION-STEP-4.md": (
        "IyBJbnRlZ3JhdGlvbiBzdGVwIDQg4oCUIGxlZ2FjeSBuYXZpZ2F0aW9uIGJyaWRnZQoKIyMgUHVycG9zZQoKQ29ubmVjdCB0aGUg"
        "bmV3IElOS1ZFUlNFIHNlY3Rpb24gdm9jYWJ1bGFyeSB0byB0aGUgY3VycmVudCBuYXZpZ2F0aW9uIG1vZGVsIHdpdGhvdXQgcmVw"
        "bGFjaW5nIGV4aXN0aW5nIHNjcmVlbnMgcHJlbWF0dXJlbHkuCgojIyBNYXBwaW5nCgp8IEV4aXN0aW5nIHRvcC1sZXZlbCByb3V0"
        "ZSB8IElOS1ZFUlNFIHNlY3Rpb24gfCBOb3RlcyB8CnwgLS0tIHwgLS0tIHwgLS0tIHwKfCBJbmljaW8gfCBIT01FIHwgRXhpc3Rp"
        "bmcgY3VzdG9tIGhvbWUgZGFzaGJvYXJkIHwKfCBMaWJyYXJ5IHwgUkVBRCB8IEV4aXN0aW5nIG1hbmdhL2NvbWljcyBsaWJyYXJ5"
        "LCBjdXJyZW50bHkgYWxzbyBob3N0cyBhbmltZSBsaWJyYXJ5IFVJIHwKfCBVcGRhdGVzIHwgRElTQ09WRVIgfCBFeGlzdGluZyB1"
        "cGRhdGVzIGZlZWQgfAp8IEhpc3RvcnkgfCBSRUFEIHwgRXhpc3RpbmcgcmVhZGluZyBoaXN0b3J5OyBhbmltZSBoaXN0b3J5IHJl"
        "bWFpbnMgYXZhaWxhYmxlIGluIGl0cyBjdXJyZW50IGZsb3cgfAp8IEJyb3dzZSB8IERJU0NPVkVSIHwgRXhpc3Rpbmcgc291cmNl"
        "IGFuZCBleHRlbnNpb24gZGlzY292ZXJ5LCBpbmNsdWRpbmcgYW5pbWUgc291cmNlcyB8CnwgTW9yZSB8IFBST0ZJTEUgfCBFeGlz"
        "dGluZyBzZXR0aW5ncyBhbmQgdXRpbGl0eSBhcmVhOyBub3QgeWV0IGEgdXNlci1wcm9maWxlIGltcGxlbWVudGF0aW9uIHwKCiMj"
        "IEltcG9ydGFudCBsaW1pdGF0aW9uCgpUaGVyZSBpcyBub3QgeWV0IGEgZGVkaWNhdGVkIGBXQVRDSGAgdG9wLWxldmVsIGRlc3Rp"
        "bmF0aW9uLiBBbmltZSBmdW5jdGlvbmFsaXR5IGlzIHN0aWxsIHJlYWNoYWJsZSB0aHJvdWdoIGV4aXN0aW5nIGhvbWUsIGxpYnJh"
        "cnksIGJyb3dzZSwgaGlzdG9yeSwgYW5kIHBsYXllciBmbG93cy4gVGhlIGJyaWRnZSBkZWxpYmVyYXRlbHkgZG9lcyBub3QgY2xh"
        "c3NpZnkgdGhlIGdlbmVyaWMgYEJyb3dzZWAgdGFiIGFzIGBXQVRDSGAsIGJlY2F1c2UgdGhhdCB0YWIgYWxzbyBjb250YWlucyBt"
        "YW5nYS9zb3VyY2UgZGlzY292ZXJ5LgoKIyMgVGVzdHMKCi0gTmF2aWdhdGlvbiByZWR1Y2VyIHRyYW5zaXRpb25zOiBzZWxlY3Qg"
        "c2VjdGlvbiwgb3BlbiBkZXN0aW5hdGlvbiwgYmFjayB3aXRoaW4gYSBzdGFjaywgYW5kIGJhY2sgZnJvbSBhIHJvb3QgZGVzdGlu"
        "YXRpb24uCi0gTGVnYWN5IHJvdXRlIG1hcHBpbmc6IGFsbCBjdXJyZW50IHRvcC1sZXZlbCByb3V0ZXMgbWFwIHRvIHRoZSBpbnRl"
        "bmRlZCB0cmFuc2l0aW9uYWwgSU5LVkVSU0Ugc2VjdGlvbi4KCiMjIE5leHQgaW50ZWdyYXRpb24gZ2F0ZQoKQmVmb3JlIGFkZGlu"
        "ZyBhIGRlZGljYXRlZCBXQVRDSCB0YWIsIGludmVudG9yeSBldmVyeSBhbmltZSBlbnRyeSBwb2ludCBhbmQgcGxheWVyIHJvdXRl"
        "LCB0aGVuIGRlY2lkZSB3aGljaCBleGlzdGluZyByb3V0ZSBvd25zIGVhY2ggZmVhdHVyZS4gS2VlcCB0aGUgY3VycmVudCBgTmF2"
        "aWdhdG9yYCBhbmQgcmVzdWx0LWV2ZW50IGZsb3dzIGludGFjdCB1bnRpbCBlcXVpdmFsZW50IGJlaGF2aW9yIGlzIGNvdmVyZWQg"
        "YnkgdGVzdHMuCg=="
    ),
    "app/src/main/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMapping.kt": (
        "cGFja2FnZSBldS5rYW5hZGUudGFjaGl5b21pLnVpLmhvbWUKCmltcG9ydCBhcHAuaW5rdmVyc2UuZmVhdHVyZS5ob21lLm5hdmln"
        "YXRpb24uSW5rdmVyc2VTZWN0aW9uCgovKioKICogVHJhbnNpdGlvbmFsIG1hcHBpbmcgYmV0d2VlbiB0aGUgY3VycmVudCBNaWhv"
        "bi1kZXJpdmVkIHRhYnMgYW5kIElOS1ZFUlNFIGFyZWFzLgogKiBXQVRDSCByZW1haW5zIHJlYWNoYWJsZSB0aHJvdWdoIHRoZSBl"
        "eGlzdGluZyBhbmltZSBmbG93cyB1bnRpbCBpdHMgZGVkaWNhdGVkIHRhYgogKiBpcyBpbnRlZ3JhdGVkOyBpdCBpcyBpbnRlbnRp"
        "b25hbGx5IG5vdCBpbmZlcnJlZCBmcm9tIHRoZSBnZW5lcmljIEJyb3dzZSB0YWIuCiAqLwppbnRlcm5hbCBmdW4gVG9wTGV2ZWxS"
        "b3V0ZS50b0lua3ZlcnNlU2VjdGlvbigpOiBJbmt2ZXJzZVNlY3Rpb24gPSB3aGVuICh0aGlzKSB7CiAgICBUb3BMZXZlbFJvdXRl"
        "LkluaWNpbyAtPiBJbmt2ZXJzZVNlY3Rpb24uSE9NRQogICAgVG9wTGV2ZWxSb3V0ZS5MaWJyYXJ5IC0+IElua3ZlcnNlU2VjdGlv"
        "bi5SRUFECiAgICBUb3BMZXZlbFJvdXRlLlVwZGF0ZXMgLT4gSW5rdmVyc2VTZWN0aW9uLkRJU0NPVkVSCiAgICBUb3BMZXZlbFJv"
        "dXRlLkhpc3RvcnkgLT4gSW5rdmVyc2VTZWN0aW9uLlJFQUQKICAgIFRvcExldmVsUm91dGUuQnJvd3NlIC0+IElua3ZlcnNlU2Vj"
        "dGlvbi5ESVNDT1ZFUgogICAgVG9wTGV2ZWxSb3V0ZS5Nb3JlIC0+IElua3ZlcnNlU2VjdGlvbi5QUk9GSUxFCn0K"
    ),
    "app/src/test/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMappingTest.kt": (
        "cGFja2FnZSBldS5rYW5hZGUudGFjaGl5b21pLnVpLmhvbWUKCmltcG9ydCBhcHAuaW5rdmVyc2UuZmVhdHVyZS5ob21lLm5hdmln"
        "YXRpb24uSW5rdmVyc2VTZWN0aW9uCmltcG9ydCBpby5rb3Rlc3QubWF0Y2hlcnMuc2hvdWxkQmUKaW1wb3J0IG9yZy5qdW5pdC5q"
        "dXBpdGVyLmFwaS5UZXN0CgpjbGFzcyBJbmt2ZXJzZUxlZ2FjeVNlY3Rpb25NYXBwaW5nVGVzdCB7CgogICAgQFRlc3QKICAgIGZ1"
        "biBgbGVnYWN5IGhvbWUgbWFwcyB0byBob21lYCgpIHsKICAgICAgICBUb3BMZXZlbFJvdXRlLkluaWNpby50b0lua3ZlcnNlU2Vj"
        "dGlvbigpIHNob3VsZEJlIElua3ZlcnNlU2VjdGlvbi5IT01FCiAgICB9CgogICAgQFRlc3QKICAgIGZ1biBgbGlicmFyeSBhbmQg"
        "aGlzdG9yeSBtYXAgdG8gcmVhZGAoKSB7CiAgICAgICAgVG9wTGV2ZWxSb3V0ZS5MaWJyYXJ5LnRvSW5rdmVyc2VTZWN0aW9uKCkg"
        "c2hvdWxkQmUgSW5rdmVyc2VTZWN0aW9uLlJFQUQKICAgICAgICBUb3BMZXZlbFJvdXRlLkhpc3RvcnkudG9Jbmt2ZXJzZVNlY3Rp"
        "b24oKSBzaG91bGRCZSBJbmt2ZXJzZVNlY3Rpb24uUkVBRAogICAgfQoKICAgIEBUZXN0CiAgICBmdW4gYHVwZGF0ZXMgYW5kIGJy"
        "b3dzZSBtYXAgdG8gZGlzY292ZXJgKCkgewogICAgICAgIFRvcExldmVsUm91dGUuVXBkYXRlcy50b0lua3ZlcnNlU2VjdGlvbigp"
        "IHNob3VsZEJlIElua3ZlcnNlU2VjdGlvbi5ESVNDT1ZFUgogICAgICAgIFRvcExldmVsUm91dGUuQnJvd3NlLnRvSW5rdmVyc2VT"
        "ZWN0aW9uKCkgc2hvdWxkQmUgSW5rdmVyc2VTZWN0aW9uLkRJU0NPVkVSCiAgICB9CgogICAgQFRlc3QKICAgIGZ1biBgbW9yZSBt"
        "YXBzIHRvIHByb2ZpbGVgKCkgewogICAgICAgIFRvcExldmVsUm91dGUuTW9yZS50b0lua3ZlcnNlU2VjdGlvbigpIHNob3VsZEJl"
        "IElua3ZlcnNlU2VjdGlvbi5QUk9GSUxFCiAgICB9Cn0K"
    ),
    "feature/home/src/test/kotlin/app/inkverse/feature/home/navigation/InkverseNavigationTest.kt": (
        "cGFja2FnZSBhcHAuaW5rdmVyc2UuZmVhdHVyZS5ob21lLm5hdmlnYXRpb24KCmltcG9ydCBpby5rb3Rlc3QubWF0Y2hlcnMuc2hv"
        "dWxkQmUKaW1wb3J0IG9yZy5qdW5pdC5qdXBpdGVyLmFwaS5UZXN0CgpjbGFzcyBJbmt2ZXJzZU5hdmlnYXRpb25UZXN0IHsKCiAg"
        "ICBAVGVzdAogICAgZnVuIGBzZWxlY3RpbmcgYSBzZWN0aW9uIGNoYW5nZXMgdGhlIHNlbGVjdGVkIHNlY3Rpb25gKCkgewogICAg"
        "ICAgIHZhbCBpbml0aWFsID0gSW5rdmVyc2VOYXZpZ2F0aW9uU3RhdGUoKQoKICAgICAgICB2YWwgcmVzdWx0ID0gcmVkdWNlSW5r"
        "dmVyc2VOYXZpZ2F0aW9uKAogICAgICAgICAgICBpbml0aWFsLAogICAgICAgICAgICBJbmt2ZXJzZU5hdmlnYXRpb25FdmVudC5T"
        "ZWxlY3RTZWN0aW9uKElua3ZlcnNlU2VjdGlvbi5SRUFEKSwKICAgICAgICApCgogICAgICAgIHJlc3VsdC5zZWxlY3RlZFNlY3Rp"
        "b24gc2hvdWxkQmUgSW5rdmVyc2VTZWN0aW9uLlJFQUQKICAgICAgICByZXN1bHQuYmFja1N0YWNrIHNob3VsZEJlIGVtcHR5TGlz"
        "dCgpCiAgICB9CgogICAgQFRlc3QKICAgIGZ1biBgb3BlbmluZyBhIGRlc3RpbmF0aW9uIHNlbGVjdHMgaXRzIHNlY3Rpb24gYW5k"
        "IGFwcGVuZHMgaXQgdG8gdGhlIHN0YWNrYCgpIHsKICAgICAgICB2YWwgZGVzdGluYXRpb24gPSBJbmt2ZXJzZURlc3RpbmF0aW9u"
        "KAogICAgICAgICAgICBzZWN0aW9uID0gSW5rdmVyc2VTZWN0aW9uLldBVENILAogICAgICAgICAgICBrZXkgPSAiYW5pbWUtZGV0"
        "YWlscyIsCiAgICAgICAgICAgIGNvbnRlbnRJZCA9ICJhbmltZS00MiIsCiAgICAgICAgKQoKICAgICAgICB2YWwgcmVzdWx0ID0g"
        "cmVkdWNlSW5rdmVyc2VOYXZpZ2F0aW9uKAogICAgICAgICAgICBJbmt2ZXJzZU5hdmlnYXRpb25TdGF0ZSgpLAogICAgICAgICAg"
        "ICBJbmt2ZXJzZU5hdmlnYXRpb25FdmVudC5PcGVuKGRlc3RpbmF0aW9uKSwKICAgICAgICApCgogICAgICAgIHJlc3VsdC5zZWxl"
        "Y3RlZFNlY3Rpb24gc2hvdWxkQmUgSW5rdmVyc2VTZWN0aW9uLldBVENICiAgICAgICAgcmVzdWx0LmN1cnJlbnREZXN0aW5hdGlv"
        "biBzaG91bGRCZSBkZXN0aW5hdGlvbgogICAgfQoKICAgIEBUZXN0CiAgICBmdW4gYGJhY2sgcmV0dXJucyB0byB0aGUgcHJldmlv"
        "dXMgZGVzdGluYXRpb25gKCkgewogICAgICAgIHZhbCBmaXJzdCA9IElua3ZlcnNlRGVzdGluYXRpb24oSW5rdmVyc2VTZWN0aW9u"
        "LlJFQUQsICJsaWJyYXJ5IikKICAgICAgICB2YWwgc2Vjb25kID0gSW5rdmVyc2VEZXN0aW5hdGlvbihJbmt2ZXJzZVNlY3Rpb24u"
        "UkVBRCwgInJlYWRlciIsICJjaGFwdGVyLTciKQogICAgICAgIHZhbCBzdGF0ZSA9IElua3ZlcnNlTmF2aWdhdGlvblN0YXRlKAog"
        "ICAgICAgICAgICBzZWxlY3RlZFNlY3Rpb24gPSBJbmt2ZXJzZVNlY3Rpb24uUkVBRCwKICAgICAgICAgICAgYmFja1N0YWNrID0g"
        "bGlzdE9mKGZpcnN0LCBzZWNvbmQpLAogICAgICAgICkKCiAgICAgICAgdmFsIHJlc3VsdCA9IHJlZHVjZUlua3ZlcnNlTmF2aWdh"
        "dGlvbihzdGF0ZSwgSW5rdmVyc2VOYXZpZ2F0aW9uRXZlbnQuQmFjaykKCiAgICAgICAgcmVzdWx0LmJhY2tTdGFjayBzaG91bGRC"
        "ZSBsaXN0T2YoZmlyc3QpCiAgICAgICAgcmVzdWx0LmN1cnJlbnREZXN0aW5hdGlvbiBzaG91bGRCZSBmaXJzdAogICAgICAgIHJl"
        "c3VsdC5zZWxlY3RlZFNlY3Rpb24gc2hvdWxkQmUgSW5rdmVyc2VTZWN0aW9uLlJFQUQKICAgIH0KCiAgICBAVGVzdAogICAgZnVu"
        "IGBiYWNrIGZyb20gYSByb290IGRlc3RpbmF0aW9uIHJldHVybnMgdG8gaG9tZWAoKSB7CiAgICAgICAgdmFsIHN0YXRlID0gSW5r"
        "dmVyc2VOYXZpZ2F0aW9uU3RhdGUoCiAgICAgICAgICAgIHNlbGVjdGVkU2VjdGlvbiA9IElua3ZlcnNlU2VjdGlvbi5XQVRDSCwK"
        "ICAgICAgICAgICAgYmFja1N0YWNrID0gbGlzdE9mKElua3ZlcnNlRGVzdGluYXRpb24oSW5rdmVyc2VTZWN0aW9uLldBVENILCAi"
        "Y2F0YWxvZ3VlIikpLAogICAgICAgICkKCiAgICAgICAgdmFsIHJlc3VsdCA9IHJlZHVjZUlua3ZlcnNlTmF2aWdhdGlvbihzdGF0"
        "ZSwgSW5rdmVyc2VOYXZpZ2F0aW9uRXZlbnQuQmFjaykKCiAgICAgICAgcmVzdWx0LmJhY2tTdGFjayBzaG91bGRCZSBlbXB0eUxp"
        "c3QoKQogICAgICAgIHJlc3VsdC5zZWxlY3RlZFNlY3Rpb24gc2hvdWxkQmUgSW5rdmVyc2VTZWN0aW9uLkhPTUUKICAgIH0KfQo="
    ),
}

GRADLE = "feature/home/build.gradle.kts"
GRADLE_ANTES = """dependencies {
    implementation(projects.core.common)
}
"""
GRADLE_DEPOIS = """dependencies {
    implementation(projects.core.common)
}

dependencies {
    testImplementation(libs.bundles.test)
    testRuntimeOnly(libs.junit.platform.launcher)
}
"""

CHANGELOG = "CHANGELOG.md"
SECAO = """## INKVERSE architecture v4

- Added unit tests for the framework-independent INKVERSE navigation reducer.
- Added a transitional mapping from existing Mihon-derived top-level tabs to INKVERSE sections.
- Added unit tests documenting the legacy-tab mapping.
- No existing tab labels, destinations, anime flows, reader screens, or player behavior were replaced in this step.
- Gradle tests could not be executed in the build environment because the Gradle 9.9.4 distribution could not be downloaded (`services.gradle.org` DNS/network unavailable).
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

    gradle_atual = ler(GRADLE)
    if gradle_atual is None:
        print(f"ERRO: {GRADLE} nao existe (pacote 105 ainda nao aplicou?); nada foi alterado.")
        return 1
    gradle_texto = gradle_atual.decode("utf-8")
    if GRADLE_DEPOIS in gradle_texto:
        print(f"ja aplicado: {GRADLE}")
        gradle_novo = None
    elif gradle_texto.count(GRADLE_ANTES) == 1 and gradle_texto.rstrip().endswith(GRADLE_ANTES.rstrip()):
        gradle_novo = gradle_texto.replace(GRADLE_ANTES, GRADLE_DEPOIS)
    else:
        print(f"ERRO: ancora unica nao encontrada em {GRADLE}; nada foi alterado.")
        return 1

    changelog_atual = ler(CHANGELOG)
    if changelog_atual is None:
        print(f"ERRO: {CHANGELOG} nao existe; nada foi alterado.")
        return 1
    changelog_texto = changelog_atual.decode("utf-8")
    if "## INKVERSE architecture v4" in changelog_texto:
        print(f"ja aplicado: {CHANGELOG}")
        changelog_novo = None
    else:
        changelog_novo = changelog_texto.rstrip("\n") + "\n\n" + SECAO

    for caminho, conteudo in pendentes:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "wb") as f:
            f.write(conteudo)
        print(f"aplicado: {caminho}")
    if gradle_novo is not None:
        with open(GRADLE, "w", encoding="utf-8") as f:
            f.write(gradle_novo)
        print(f"aplicado: {GRADLE}")
    if changelog_novo is not None:
        with open(CHANGELOG, "w", encoding="utf-8") as f:
            f.write(changelog_novo)
        print(f"aplicado: {CHANGELOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
