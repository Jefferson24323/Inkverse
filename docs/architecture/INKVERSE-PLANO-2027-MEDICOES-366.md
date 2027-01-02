# Plano 2027: medicoes antes/depois (pacote 366)

Item 5 do plano 2027 dele: medir antes de
otimizar, guardando o antes pra comparar
depois. Ele escolheu emendar a fila em
2027-01-02 12:10 enquanto testa a versao
nova. O Diagnostico ja existia (81/82,
exportar limpo no 352), mas nada media tempo.

## O que mede

- Toque no episodio (abrirEpisodio) ate a
  duracao chegar no player, primeiro sinal
  de video; inclui resolver servidor.
- Primeira abertura de cada aba principal
  na sessao, da composicao ao primeiro
  quadro desenhado.
- Duracao da rodada de atualizacao da
  biblioteca, manual ou automatica, nos
  dois lados.

## Como guarda

Registro local leve (MedicoesDesempenho),
so duracoes, sem titulo, sem link e sem
rede. Ultimas 20 amostras por chave; a
primeira vira o antes congelado e a mediana
das ultimas e o agora. O Diagnostico mostra
antes, agora, ultima e amostras, o mesmo
vai no relatorio copiado/compartilhado/
exportado, e apagar comeca um antes novo.
Nada liga trabalho sozinho: quem mede e o
uso normal dele.

## Limites honestos

- Aba mede a primeira abertura na sessao;
  voltar pra aba ja aberta nao remede.
- Play mede pelo caminho dos detalhes;
  continuar/historico/downloads abrem o
  player sem marcar o toque.
- Rodada cancelada tambem registra a
  duracao ate cancelar.

Fila depois: validacao no aparelho pelo
checklist do plano 2027, referencias/Hikari
e Windows W1.
