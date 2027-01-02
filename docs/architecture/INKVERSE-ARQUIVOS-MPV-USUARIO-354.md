# Arquivos MPV do usuario (354)

Fatia registrada da fila depois do 353: arquivos
MPV do usuario na pasta mpv-config, com validacao
de seguranca. Botoes customizados Lua e editor de
script continuam fora, so com decisao dele sabendo
do risco.

Ja existia e nao foi refeito: editor mpv.conf (42)
e input.conf (49) dentro do app, validados pelo
MpvConf (bloqueia chave que carrega codigo/arquivo
ou quebra o player) e pelo InputConf (so comando
seguro: seek, cycle, add).

Entrou:

- Pasta mpv-config na pasta do app
  (getExternalFilesDir), criada ao abrir a tela.
  So mpv.conf e input.conf valem; outro nome e
  ignorado.
- Travas: arquivo comum com pai canonico igual a
  pasta (atalho pra fora nao vale), teto de
  64 KB no mpv.conf e 16 KB no input.conf, texto
  UTF-8 sem binario, e a mesma validacao dos
  editores. Nada de script, comando externo ou
  caminho fora da pasta do app.
- Arquivo invalido e ignorado inteiro: nao quebra
  o player, nao apaga a configuracao do editor e
  o motivo aparece em Configuracoes -> Player ->
  Avancado (mpv.conf), junto do estado de cada
  arquivo e do caminho da pasta.
- Importar pela tela (seletor de arquivo) valida
  antes de gravar: invalido nao grava e mantem o
  arquivo que ja estava la; a troca e por arquivo
  temporario. Remover apaga os dois.
- Na abertura do episodio, as opcoes do mpv.conf
  do arquivo valem depois do editor (e antes do
  Anime4K interno, como o editor ja era). Os
  botoes do input.conf do arquivo somam aos do
  editor, sem repetir, no teto de 30.

Fila registrada que ainda falta: Relations no
menu dos detalhes; resto da organizacao das
configuracoes dos dois lados em fatias; itens do
plano 2027 e filas das referencias/Hikari.
