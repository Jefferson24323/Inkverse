#!/usr/bin/env python3
# INKVERSE pacote 43b - creditos (correcao do 43):
# O 43 original foi recusado pelo GitHub no push porque
# alterava o arquivo do workflow Montar INKVERSE e o
# "Aplicar pacote" nao tem permissao pra isso. Este
# pacote traz SO os creditos, sem tocar em workflow:
# 1) Sobre ganha o item "Creditos do player e do anime"
#    depois do item de licencas, resumindo MPV e FFmpeg
#    (GPL/LGPL), aniyomi-mpv-lib (MIT), TorrServer, AniZen
#    e Aniyomi (Apache 2.0) e AniSkip (dados da comunidade);
#    tocar abre a secao de creditos do README do repositorio.
# 2) README: paragrafo de creditos atualizado incluindo o
#    AniSkip e o editor mpv.conf (pacote 42), sem apagar
#    credito existente.
# A opcao de APK arm64-v8a ficou fora: ela exige editar o
# workflow, o que so o Jefferson pode fazer manualmente.
# IMPORTANTE: apagar o pacote 43 original da raiz antes
# de subir este, senao os dois rodam e o push quebra de
# novo. Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ABOUT = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/about/AboutScreen.kt"
)
README = "README.md"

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

            // INKVERSE (auditoria 43b): credito do motor de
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
        print("Pacote 43b NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print(
        "Pacote 43b aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
