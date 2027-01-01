# Instalar extensao de manga (pacote 255)

Relatos do proprietario de 2026-12-31 22:39-22:42:
tentando instalar fonte de manga, "Baixa mas nao
instala" e "Ainda nao ta indo", mesmo liberando
"Instalar apps desconhecidos" pro INKVERSE.

## Causa

O APK de extensao de manga baixava pra raiz do cache
(`cacheDir/extension_<pacote>.apk`) e o instalador
recebe a URI pelo FileProvider (`getUriCompat`). O
pacote 245 estreitou o FileProvider e tirou a raiz
do cache dos caminhos, liberando so `compartilhado/`,
`shared_image/` e `anime-extensions/`. Desde entao
`getUriForFile` lancava "Failed to find configured
root", a excecao caia no catch generico e virava so
`InstallStep.Error` com log: baixava, nao instalava
e nada avisava. Vale pros instaladores legado, do
sistema e Shizuku; so o privado nao passa pela URI.
O lado anime nao quebrou porque o APK dele ja nascia
em `cache/anime-extensions/`.

## Correcao

- O APK de manga nasce em `cache/manga-extensions/` e
  so essa subpasta entra no FileProvider, do mesmo
  jeito estreito da de anime. https continua (244) e
  nenhuma protecao dos pacotes 243-247 afrouxa.
- Falha nao e mais calada: o motivo aparece na tela
  (https recusado, assinatura diferente da chave da
  loja, download que falhou, instalador que recusou).
- Sem a permissao de instalar apps desconhecidos,
  avisa e abre a tela da permissao. Instalador
  privado e Shizuku nao precisam dela.
- Textos novos nos tres idiomas. Nada e apagado:
  APK antigo na raiz do cache so fica orfao e o
  proximo download recria na subpasta.
