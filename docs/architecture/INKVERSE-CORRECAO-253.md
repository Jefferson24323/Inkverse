# INKVERSE pacote 253 - correcao da fila 251/252

Logs do Aplicar pacote de 2026-12-31 20:50 e
21:01 UTC: os dois param no mesmo ponto, rodando o
pacote 251:

    Ancora nao unica ou ausente em NOVIDADES.md:
    '## Portugues\n\n- Extensao de anime instalada'

Nao e rede (sem 429), nao e lint e nao e push
recusado: e ancora de pacote. O 251 foi montado com
o 250 ainda na raiz e ancorou as notas dele no
primeiro item do NOVIDADES.md de entao (item do
249). O 250 aplicou antes e pos o item dele no topo,
entao a ancora sumiu nos dois idiomas. Como o
workflow roda os pacotes em ordem alfabetica com
bash -e, o exit 1 do 251 impede o 252 de rodar.

## Correcao

Este pacote roda antes do 251 (nome 250z) e move o
item do 250 pra depois do item do 249 no
NOVIDADES.md, nos dois idiomas, restaurando a
ancora que o 251 espera. Nenhum item se perde e
nenhum pacote e apagado: em seguida o 251 e o 252
rodam na ordem e poem os itens deles no topo.

Licao: ancora de NOVIDADES.md/CHANGELOG.md nao pode
depender de qual item esta no topo, porque pacote
pendente na raiz aplica antes e muda o topo. Usar
ancora no cabecalho do idioma ("## Portugues") ou
guarda pelo texto do proprio item, como o 252 fez.

## Validacao

Verde do Aplicar pacote rodando 250z -> 251 -> 252,
depois Montar + aparelho (torrent comecando mais
rapido e video vertical em pe). Nao compilado neste
ambiente.
