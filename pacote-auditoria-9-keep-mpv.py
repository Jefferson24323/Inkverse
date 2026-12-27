#!/usr/bin/env python3
# INKVERSE - auditoria 9: proteger os callbacks JNI do MPV do R8.
# O AAR aniyomi-mpv-lib nao traz regras de consumidor, e o codigo
# nativo (libplayer.so) chama pelo nome metodos da classe
# is.xyz.mpv.MPV que o Kotlin nao chama: eventProperty (todas as
# sobrecargas), event e logMessage, alem do campo nativeHandle e
# das classes MPVNode. Sem keep, o R8 da release remove esses
# metodos e o app fecha sozinho ao dar play (NoSuchMethodError
# eventProperty, runtime aborting, sem tela de crash).
# Regra igual a do AniZen, que usa a mesma lib.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

REGRA = "-keep class is.xyz.mpv.** { *; }"

BLOCO = (
    "\n"
    "# INKVERSE (auditoria 9): callbacks JNI do MPV chamados pelo\n"
    "# codigo nativo pelo nome (eventProperty, event, logMessage,\n"
    "# nativeHandle, MPVNode). O AAR nao traz regras de consumidor;\n"
    "# sem este keep o R8 remove os metodos e o app fecha ao dar\n"
    "# play. Igual ao AniZen, que usa a mesma lib.\n"
    + REGRA
    + "\n"
)


def proguard():
    caminho = RAIZ / "app" / "proguard-rules.pro"
    texto = caminho.read_text(encoding="utf-8")
    if REGRA in texto:
        print("ja aplicado: keep is.xyz.mpv")
        return
    if not texto.endswith("\n"):
        texto += "\n"
    # Estado parcial: comentario ja entrou, falta so a regra.
    if "auditoria 9" in texto:
        texto += REGRA + "\n"
    else:
        texto += BLOCO
    caminho.write_text(texto, encoding="utf-8")
    print("aplicado: keep is.xyz.mpv")


def main():
    proguard()
    print("pacote-auditoria-9 concluido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
