# INKVERSE pacote 368 - IPTV por lista cadastrada na Play

Fila das referencias/Hikari: IPTV por lista
cadastrada na aba Play. Comportamento
inspirado no Hikari (GPLv3: so comportamento,
codigo proprio; o player Media3 dele nao
entra, o MPV fica).

## Como ficou

- Secao IPTV na tela da Play (Minhas listas),
  com adicionar lista pelo nome e endereco
  que a pessoa cola. Nenhuma lista vem
  embutida e nada e raspado de site
  especifico.
- A lista M3U e lida na hora de abrir:
  nome, logo e grupo de cada canal, busca
  por nome ou grupo e contagem de canais.
  Teto de tamanho da lista e de canais, e
  canal com endereco que nao e http/https
  fica de fora.
- Tocar num canal abre no player de sempre
  (MPV), com o nome do canal no titulo.
- Listas cadastradas ficam so no aparelho,
  da pra atualizar a leitura e remover a
  lista. Erro de leitura mostra o motivo.

## Fila depois

Fonte por regras JSON coladas pela pessoa e
compartilhar logs/diagnostico num toque
(Hikari), filas das outras referencias e
Windows W1.
