#!/usr/bin/env python3
# INKVERSE - auditoria 30b: correcao de compilacao dos
# pacotes 29/30 (download de anime). Erros reais do
# :app:compileDebugKotlin, os dois em AnimeDownloads.kt:
# 1. Linha 837: urlAudio nascia de audio.uri, que e String?
#    (pode ser nulo), e buscarTexto espera String. A guarda
#    "audio?.uri == null" logo acima nao basta pro compilador
#    porque uri e propriedade, sem smart cast. Correcao:
#    declarar String e sair com a playlist de video se vier
#    nulo (mesmo comportamento da guarda).
# 2. Linha 1323: NotificationManagerCompat nao tem
#    createNotificationChannelCompat (singular). O metodo
#    real e createNotificationChannelsCompat (plural),
#    recebendo uma lista de canais, igual ao que o app ja
#    usa em Notifications.kt.
# Roda sozinho sobre o main atual (29 e 30 ja aplicados).
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeDownloads.kt"
)

QUEBRADO_1 = "            var urlAudio = audio.uri\n"
CORRETO_1 = (
    "            var urlAudio: String = audio.uri\n"
    "                ?: return playlistVideo\n"
)

QUEBRADO_2 = (
    "            NotificationManagerCompat.from(context)\n"
    "                .createNotificationChannelCompat(\n"
    "                    buildNotificationChannel(\n"
    "                        CANAL_ID,\n"
    "                        NotificationManagerCompat.IMPORTANCE_LOW,\n"
    "                    ) {\n"
    "                        setName(\"Downloads de anime\")\n"
    "                        setShowBadge(false)\n"
    "                    },\n"
    "                )\n"
)
CORRETO_2 = (
    "            NotificationManagerCompat.from(context)\n"
    "                .createNotificationChannelsCompat(\n"
    "                    listOf(\n"
    "                        buildNotificationChannel(\n"
    "                            CANAL_ID,\n"
    "                            NotificationManagerCompat.IMPORTANCE_LOW,\n"
    "                        ) {\n"
    "                            setName(\"Downloads de anime\")\n"
    "                            setShowBadge(false)\n"
    "                        },\n"
    "                    ),\n"
    "                )\n"
)


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: AnimeDownloads.kt nao encontrado",
              file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")

    if CORRETO_1 in texto:
        print("ja aplicado: urlAudio como String")
    elif QUEBRADO_1 in texto:
        texto = texto.replace(QUEBRADO_1, CORRETO_1, 1)
        print("corrigido: urlAudio como String")
    else:
        print("aviso: trecho urlAudio nao encontrado",
              file=sys.stderr)

    if CORRETO_2 in texto:
        print("ja aplicado: createNotificationChannelsCompat")
    elif QUEBRADO_2 in texto:
        texto = texto.replace(QUEBRADO_2, CORRETO_2, 1)
        print("corrigido: createNotificationChannelsCompat")
    else:
        print("aviso: trecho do canal nao encontrado",
              file=sys.stderr)

    ARQUIVO.write_text(texto, encoding="utf-8")
    print("pacote 30b ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
