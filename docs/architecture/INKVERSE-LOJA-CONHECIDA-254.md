# Selo "Sem repositorio": cadastrar a loja conhecida (pacote 254)

Prints do proprietario de 2026-12-31 17:10 e 21:21:
AniBunker, Anikyuu e Rede Canais instaladas com o selo
"Sem repositorio", ja depois da 0.6.6 publicada.

## Conferencia

O pacote 249 esta no codigo da 0.6.6 (versionName
conferido no main, raiz limpa) e cobre loja oculta,
loja com falha de leitura e deduplicacao por nome. O
caminho que sobra e a loja de origem nao estar
cadastrada no aparelho: nos prints so aparece o selo
Yu das outras extensoes, nenhuma do Project Nox, que e
a loja das tres. Nesse caso o selo fica de proposito,
mas o dialogo do 249 so mandava pra tela de lojas, sem
dizer qual loja cadastrar nem o endereco dela.

## O que entrou

- Tocando no selo, o app procura a extensao nas lojas
  conhecidas que o proprietario escolheu no comeco
  (Project Nox, Yuzono e SalmanBappi) que ainda nao
  estao cadastradas, fora da thread principal.
- Achando, o dialogo diz em qual loja ela esta e o
  botao vira "Cadastrar loja". So cadastra se ele
  tocar, com a mesma validacao do cadastro manual
  (le o indice antes de salvar). Cadastrada, o
  catalogo recarrega, a instalada casa, o selo some
  e a atualizacao volta.
- Nao achando, ou sem internet, fica o caminho do
  249 pra tela de lojas.
- Nenhuma loja e cadastrada sozinha, nenhum catalogo
  aparece sem cadastro e nada e apagado.
- O selo nao aparece mais durante o carregamento do
  catalogo, quando a instalada ainda nao casou so
  porque a leitura nao terminou.
