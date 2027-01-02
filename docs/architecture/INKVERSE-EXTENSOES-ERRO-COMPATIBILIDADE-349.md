# INKVERSE pacote 349 - Erro ao instalar extensao

Prints dele de 2027-01-02: duas copias da mesma
extensao, de lojas diferentes, as duas Pendente
e o aviso cortado de que o arquivo baixado nao
era a extensao escolhida; depois o dialogo de
extensao nao compativel numa extensao que no
Mihon dele le certinho.

Causas: a identidade da instalacao era so o
pacote nos dois lados, entao copias de lojas
diferentes dividiam estado, arquivo temporario
e id do instalador; o motivo saia num toast que
corta o texto e nao tem tentar de novo, com
arquivo ilegivel e assinatura errada na mesma
frase e pacote diferente sem dizer esperado nem
achado; no anime nao havia conferencia do APK
antes do instalador. E a biblioteca de
extensoes de manga tinha herdado o corte do
Mihon atual, so lib 1.6, recusando a lib 1.4
que o Mihon dele ainda le.

Entrou: identidade por loja + pacote no manga
e loja + pacote + endereco no anime, com
arquivo temporario proprio de cada copia;
conferencia do APK baixado nos dois lados
separando arquivo invalido, pacote diferente
com esperado e achado, nao ser extensao, lib
incompativel, assinatura da loja, outra loja
ja instalada e versao antiga, alem de HTTP com
codigo, rede e https recusado; erro inteiro em
dialogo com nome, loja, versao, motivo, Tentar
de novo da mesma loja e Fechar, inclusive na
recusa que volta do instalador do Android e na
instalacao privada; lib de manga 1.4 e 1.6 de
volta, com leitura robusta do metadata e do
catalogo, e lib de anime 12 a 17 conferida
tambem na instalacao. AniZen conferido
(Apache 2.0, credito): la o erro e so o icone
de tentar de novo, sem motivo. Https,
assinatura, FileProvider e confirmacao do
Android continuam como estavam.
