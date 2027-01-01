# INKVERSE pacote 259 - play direto na maior qualidade

Pedido do Jefferson (2027-01-01, prints da folha de
servidores, do player com seta no HQ e da folha
Qualities): tocar no episodio entra direto no play,
sem a folha "Escolha o servidor e a qualidade", ja
na maior qualidade; dentro do player a pessoa troca
servidor/qualidade pelo botao HQ.

## O que ja existia

- Folha de servidores nos detalhes (tocar e baixar).
- Escolha automatica lembrando servidor/qualidade,
  qualidade preferida da fonte e padrao.
- Qualidade automatica pela internet (pacote 164,
  desligada por padrao).
- Troca de servidor ao trocar de episodio.

## O que mudou

- Toque normal nos detalhes busca os servidores e
  entra direto no player na maior qualidade
  (resolucao, depois bitrate, depois recomendado).
- A folha dos detalhes continua pro baixar e como
  caminho manual se nenhum servidor devolver video.
- As alternativas do episodio vao junto pro player;
  sem elas (Historico, Continuar, troca de episodio)
  a folha HQ busca na fonte na hora.
- Botao HQ no topo do player abre a folha de
  qualidades/servidores, maior primeiro, com
  resolucao e bitrate quando a fonte da e a atual
  destacada; trocar mantem a posicao do episodio.
- Se o servidor/qualidade atual falhar ao tocar, o
  player cai pra proxima alternativa sem travar na
  tela de erro, sem repetir as ja tentadas. Sem
  alternativa nova, o erro continua como antes.

Sem migracao, nada apagado. Textos novos nos tres
idiomas. Validacao: Aplicar pacote verde + Montar +
aparelho (toque direto na maior, folha HQ trocando
mantendo a posicao, servidor que falha caindo pro
proximo).
