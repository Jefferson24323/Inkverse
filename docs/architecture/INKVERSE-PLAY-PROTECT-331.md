# Play Protect e instalacao (331)

Print de Jefferson em 2027-01-01
23:14: Play Protect bloqueando a
v0.7.6, "Este app pode instalar
outros apps potencialmente nocivos
sem a sua permissao".

Causa: o manifesto declarava
UPDATE_PACKAGES_WITHOUT_USER_ACTION
e o PackageInstallerInstaller pedia
USER_ACTION_NOT_REQUIRED pra
atualizar extensao sem confirmacao.

- Permissao fora do manifesto.
- Extensao sempre com confirmacao
  do Android (USER_ACTION_REQUIRED),
  igual ao caminho legado.
- Atualizacao propria pede a
  permissao de instalar apps
  desconhecidos so na hora, com
  aviso em portugues, e abre com
  ClipData (pacote 257).
- Tela da nova versao explica o
  aviso do Play Protect e o caminho
  Mais detalhes > Instalar mesmo
  assim, sem desligar a protecao.

Limite honesto: REQUEST_INSTALL_
PACKAGES continua, senao nao
instala extensao nem atualizacao;
fora da Play Store o aviso pode
continuar, mas o bloqueio pelo
"sem a sua permissao" sai com a
permissao. Versao ja publicada
continua declarando a permissao:
vale a montada depois deste pacote.
