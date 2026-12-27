#!/usr/bin/env python3
# INKVERSE - auditoria 8: bibliotecas do FFmpeg que o MPV precisa.
# O AAR aniyomi-mpv-lib traz libmpv/libplayer/libxml2/libc++_shared,
# mas o libmpv depende de libavcodec/libavformat/etc., que vem do
# ffmpeg-kit-next (igual ao AniZen/Aniyomi). Sem ele: crash ao dar
# play (UnsatisfiedLinkError libavcodec.so not found).
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


def gravar(caminho, texto):
    caminho.write_text(texto, encoding="utf-8")


def trocar(texto, antigo, novo, rotulo):
    if novo in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"AVISO: trecho nao encontrado: {rotulo}")
        return texto
    print(f"aplicado: {rotulo}")
    return texto.replace(antigo, novo, 1)


def catalogo():
    caminho = RAIZ / "gradle" / "libs.versions.toml"
    texto = ler(caminho)
    antigo = (
        "# INKVERSE: motor MPV do player, igual ao AniZen/Aniyomi\n"
        'aniyomi-mpv = { module = "com.github.salmanbappi:aniyomi-mpv-lib", version = "v0.2.3" }\n'
    )
    novo = antigo + (
        "# INKVERSE: FFmpeg que o libmpv precisa (libavcodec e cia.),\n"
        "# igual ao AniZen/Aniyomi; sem ele o player crasha ao dar play\n"
        'ffmpeg-kit = { module = "io.github.animiruorg:ffmpeg-kit-next", version = "1.0.0" }\n'
        'arthenica-smartexceptions = { module = "com.arthenica:smart-exception-java", version = "0.2.1" }\n'
    )
    texto = trocar(texto, antigo, novo, "catalogo ffmpeg-kit")
    gravar(caminho, texto)


def build_app():
    caminho = RAIZ / "app" / "build.gradle.kts"
    texto = ler(caminho)
    antigo = (
        "    // INKVERSE: motor MPV do player (AniZen/Aniyomi)\n"
        "    implementation(libs.aniyomi.mpv)\n"
    )
    novo = antigo + (
        "    // INKVERSE: bibliotecas do FFmpeg que o libmpv carrega\n"
        "    // (libavcodec, libavformat, libavutil e cia.)\n"
        "    implementation(libs.ffmpeg.kit)\n"
        "    implementation(libs.arthenica.smartexceptions)\n"
    )
    texto = trocar(texto, antigo, novo, "dependencias ffmpeg-kit")

    antigo_pack = (
        "    packaging {\n"
        "        jniLibs {\n"
        "            keepDebugSymbols += listOf(\n"
    )
    novo_pack = (
        "    packaging {\n"
        "        jniLibs {\n"
        "            // INKVERSE: MPV e FFmpeg trazem libc++_shared;\n"
        "            // fica uma copia so, igual ao AniZen\n"
        "            pickFirsts += listOf(\n"
        '                "**/libc++_shared.so",\n'
        "            )\n"
        "            keepDebugSymbols += listOf(\n"
    )
    texto = trocar(texto, antigo_pack, novo_pack, "pickFirst libc++_shared")

    antigo_simbolos = '                "libsqlite3x",\n'
    novo_simbolos = antigo_simbolos + (
        '                "libavcodec",\n'
        '                "libavdevice",\n'
        '                "libavfilter",\n'
        '                "libavformat",\n'
        '                "libavutil",\n'
        '                "libc++_shared",\n'
        '                "libffmpegkit",\n'
        '                "libffmpegkit_abidetect",\n'
        '                "libmpv",\n'
        '                "libplayer",\n'
        '                "libswresample",\n'
        '                "libswscale",\n'
        '                "libxml2",\n'
    )
    texto = trocar(texto, antigo_simbolos, novo_simbolos, "keepDebugSymbols mpv/ffmpeg")
    gravar(caminho, texto)


def protecao_player():
    caminho = (
        RAIZ
        / "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
    )
    texto = ler(caminho)
    antigo = "    val estadoAtual = estado\n"
    novo = (
        "    val estadoAtual = estado\n"
        "\n"
        "    // INKVERSE (auditoria 8): se alguma biblioteca nativa do\n"
        "    // MPV/FFmpeg faltar no APK, mostra erro em portugues em\n"
        "    // vez de fechar o app ao dar play.\n"
        "    val motorDisponivel = remember {\n"
        "        runCatching {\n"
        '            System.loadLibrary("avcodec")\n'
        '            System.loadLibrary("mpv")\n'
        "            true\n"
        "        }.getOrDefault(false)\n"
        "    }\n"
        "    if (!motorDisponivel) {\n"
        "        Column(\n"
        "            modifier = Modifier\n"
        "                .fillMaxSize()\n"
        "                .background(Color(0xFF090B12))\n"
        "                .padding(24.dp),\n"
        "            verticalArrangement = Arrangement.Center,\n"
        "            horizontalAlignment = Alignment.CenterHorizontally,\n"
        "        ) {\n"
        "            Text(\n"
        '                text = "O motor de vídeo não carregou neste " +\n'
        '                    "aparelho. Atualize o INKVERSE para a " +\n'
        '                    "versão mais recente e tente de novo.",\n'
        "                color = Color.White,\n"
        "                style = MaterialTheme.typography.bodyLarge,\n"
        "            )\n"
        "            Spacer(Modifier.height(16.dp))\n"
        "            Button(onClick = onVoltar) {\n"
        '                Text("Voltar")\n'
        "            }\n"
        "        }\n"
        "        return\n"
        "    }\n"
    )
    texto = trocar(texto, antigo, novo, "protecao motor MPV")
    gravar(caminho, texto)


def main():
    catalogo()
    build_app()
    protecao_player()
    print("pacote-auditoria-8 concluido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
