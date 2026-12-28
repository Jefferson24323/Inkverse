#!/usr/bin/env python3
# INKVERSE pacote 43 - qualidade do projeto:
# 1) Sobre ganha o item "Creditos do player e do anime"
#    depois do item de licencas, resumindo MPV e FFmpeg
#    (GPL/LGPL), aniyomi-mpv-lib (MIT), TorrServer, AniZen
#    e Aniyomi (Apache 2.0) e AniSkip (dados da comunidade);
#    tocar abre a secao de creditos do README do repositorio.
# 2) README: paragrafo de creditos atualizado incluindo o
#    AniSkip e o editor mpv.conf (pacote 42), sem apagar
#    credito existente.
# 3) Montar INKVERSE ganha a opcao "arquitetura" (choice
#    universal/arm64-v8a, padrao universal): o artifact
#    passa a incluir tambem o APK arm64-v8a (os splits ja
#    geram os dois) e o arquivo da release continua se
#    chamando INKVERSE-<versao>.apk, mas vem do APK
#    escolhido. Universal e o comportamento atual identico;
#    arm64-v8a e menor e so instala em aparelho arm64.
#    Assinatura, secrets e versao nao mudam.
# Idempotente e de estado parcialmente aplicado: edicao ja
# aplicada e reconhecida e pulada; ancora faltando sem a
# edicao aplicada aborta sem escrever nada. Construido
# sobre o pacote 42.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ABOUT = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/about/AboutScreen.kt"
)
README = "README.md"
WORKFLOW = ".github/workflows/montar-inkverse.yml"

EDICOES = []


def edicao(arquivo, marcador, antigo, novo):
    EDICOES.append((arquivo, marcador, antigo, novo))


# --- AboutScreen: creditos depois das licencas ---
edicao(
    ABOUT,
    "Créditos do player e do anime",
    """            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.licenses),
                    onPreferenceClick = { navigator.push(OpenSourceLicensesRoute) },
                )
            }
""",
    """            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.licenses),
                    onPreferenceClick = { navigator.push(OpenSourceLicensesRoute) },
                )
            }

            // INKVERSE (auditoria 43): credito do motor de
            // video/anime visivel no app, nao so no README.
            // Tocar abre a secao de creditos do repositorio.
            item {
                TextPreferenceWidget(
                    title = "Créditos do player e do anime",
                    subtitle = "MPV e FFmpeg (GPL/LGPL), " +
                        "aniyomi-mpv-lib (MIT), TorrServer, " +
                        "AniZen e Aniyomi (Apache 2.0) e " +
                        "AniSkip (dados da comunidade)",
                    onPreferenceClick = {
                        uriHandler.openUri(
                            "https://github.com/Jefferson24323/" +
                                "Inkverse#créditos-e-licença",
                        )
                    },
                )
            }
""",
)

# --- README: AniSkip e editor mpv.conf nos creditos ---
edicao(
    README,
    "editor mpv.conf) seguem",
    "decodificador manual e filtros de imagem) seguem o comportamento do ",
    "decodificador manual, filtros de imagem e editor mpv.conf) "
    "seguem o comportamento do ",
)
edicao(
    README,
    "AniSkip, dados mantidos pela comunidade",
    "igual ao AniZen/Aniyomi. Distribuído sob a ",
    "igual ao AniZen/Aniyomi. Os tempos de abertura e encerramento "
    "usados pelo pulo automático vêm do AniSkip, dados mantidos "
    "pela comunidade. Distribuído sob a ",
)

# --- Montar INKVERSE: opcao de arquitetura ---
edicao(
    WORKFLOW,
    "arquitetura:",
    """      novidades:
        description: "O que mudou"
        required: true
        default: "Melhorias e correcoes."
""",
    """      novidades:
        description: "O que mudou"
        required: true
        default: "Melhorias e correcoes."
      arquitetura:
        description: "APK da release: universal (qualquer aparelho) ou arm64-v8a (menor)"
        required: true
        default: universal
        type: choice
        options:
          - universal
          - arm64-v8a
""",
)
edicao(
    WORKFLOW,
    "*arm64-v8a*.apk",
    """          name: inkverse-app
          path: app/build/outputs/apk/release/*universal*.apk
""",
    """          name: inkverse-app
          path: |
            app/build/outputs/apk/release/*universal*.apk
            app/build/outputs/apk/release/*arm64-v8a*.apk
""",
)
edicao(
    WORKFLOW,
    "ARQ: ${{ inputs.arquitetura }}",
    """      - name: Publicar a release
        env:
          V: ${{ inputs.versao }}
""",
    """      - name: Publicar a release
        env:
          V: ${{ inputs.versao }}
          ARQ: ${{ inputs.arquitetura }}
""",
)
edicao(
    WORKFLOW,
    'if [ "$ARQ" = "arm64-v8a" ]',
    """        run: |
          cp app/build/outputs/apk/release/*universal*.apk "INKVERSE-$V.apk"
""",
    """        run: |
          if [ "$ARQ" = "arm64-v8a" ]; then
            cp app/build/outputs/apk/release/*arm64-v8a*.apk "INKVERSE-$V.apk"
          else
            cp app/build/outputs/apk/release/*universal*.apk "INKVERSE-$V.apk"
          fi
""",
)


def main():
    textos = {}
    erros = []
    aplicadas = 0
    ja = 0
    for arquivo, marcador, antigo, novo in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                erros.append("arquivo nao encontrado: " + arquivo)
                textos[arquivo] = None
                continue
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if texto is None:
            continue
        if marcador in texto:
            ja += 1
            continue
        if antigo not in texto:
            erros.append(
                "ancora nao encontrada em " + arquivo + ": " + marcador
            )
            continue
        textos[arquivo] = texto.replace(antigo, novo, 1)
        aplicadas += 1
    if erros:
        print("Pacote 43 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print(
        "Pacote 43 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
