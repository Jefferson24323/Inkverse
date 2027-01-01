# Instalar extensao: motivo real da recusa (pacote 257)

Prints do proprietario de 2026-12-31 23:17-23:20: a
permissao "Instalar apps desconhecidos" do INKVERSE ja
esta ligada no Xiaomi dele e mesmo assim instalar
extensao de manga recusa, com o aviso do pacote 255
mandando conferir a permissao. Nao e permissao.

## Conferencia do caminho

- No Xiaomi, `ExtensionInstallerPreference` filtra o
  instalador do sistema quando ha
  `com.miui.packageinstaller` e o padrao e o legado:
  `ACTION_INSTALL_PACKAGE` pela
  `ExtensionInstallActivity`, com o workaround de
  resultado da MIUI ja existente.
- O APK baixa pra `cache/manga-extensions/` (pacote
  255) e o FileProvider expoe so essa subpasta (pacote
  245); o MIME e `application/vnd.android.package-archive`
  e a intent levava `FLAG_GRANT_READ_URI_PERMISSION`,
  mas sem `ClipData` e sem concessao explicita ao
  pacote do instalador. O instalador da MIUI pode
  repassar a abertura pra outro componente e perder a
  leitura da URI.
- Ele tem Keiyoushi e Project Nox Manga com extensoes
  de mesmo nome. Se a ja instalada veio de outra loja
  (assinatura diferente) ou e mais nova que a da loja,
  o Android recusa atualizar por cima - e nada
  distinguia isso da permissao.

## Correcao

- Antes de instalar (fora do instalador privado),
  conferir se o arquivo e o pacote escolhido, se a ja
  instalada tem assinatura que a nova nao cobre
  (outra loja) e se a versao da loja e mais antiga;
  cada caso mostra o motivo real na tela, com a loja
  nomeada no conflito de assinatura.
- Caminho legado com `ClipData` na intent e concessao
  explicita de leitura a cada pacote que pode abrir o
  instalador; `ClipData` tambem no anime (paridade).
- O aviso de recusa do instalador nao manda mais
  conferir a permissao: aponta a outra loja.
- Protecoes dos pacotes 243-247 intactas: APK so por
  https, FileProvider estreito, nenhuma loja
  cadastrada sozinha, nada apagado.
