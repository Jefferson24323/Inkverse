# INKVERSE — Busca global igual ao manga
# (pacote 276)

Prints anotados do Jefferson em 2027-01-01:
"Quando abrir a lupa unica pra ir ser assim o
formato" sobre a busca de manga aberta (campo
Pesquisar no topo, chips Fixado / Todas / Ha
resultados) e "Quando apertar em pesquisa,
fique assim" sobre a busca rodando (progresso
11/30, lista por fonte com idioma e seta,
carregando, "Nenhum resultado encontrado" e
um erro cru em ingles de uma fonte).

## O que ja existia (nao refeito)

- Busca global de anime (163) e busca unica
  manga+anime (171), agrupadas por fonte com
  carregando/erro por fonte sem derrubar as
  outras, prazo por fonte (269) e pagina toda
  oculta carregando a proxima (265).
- Chips Fixado/Todas com escolha guardada e
  Ha resultados na mesma preferencia do manga
  (201), filtro dublado/legendado (103),
  categorias do Play (228) e ocultar o que ja
  esta na biblioteca (192).
- Erro do lado anime ja em portugues pela
  mensagemErroFonte.

## O que faltava e entrou

- Formato: titulo + subtitulo, campo em
  pilula com botao Buscar e tres fileiras de
  chips antes dos chips do manga. Agora o
  topo reusa a mesma barra de pesquisa do
  manga (voltar, Pesquisar..., X; Enter
  busca), com linha de progresso
  prontas/total e Cancelar, chips Fixado /
  Todas / Ha resultados logo abaixo e
  divisor. Chips proprios do anime e da
  busca unica continuam abaixo do divisor:
  sao funcoes sem equivalente no print.
- Grupo da fonte: seta pra abrir a fonte no
  lugar do texto "Abrir fonte", carregando
  no centro e erro com icone.
- Erro cru: o lado manga da busca unica
  mostrava a mensagem tecnica da fonte direto
  na tela (o erro em ingles do print). Agora
  passa pela mesma traducao do lado anime:
  mensagem clara em portugues, sem esconder
  que a fonte falhou.
- Estado ao voltar: busca, filtros,
  resultados e posicao moravam em remember
  local e sumiam ao abrir um anime e voltar.
  Agora moram em estado segurado pelo
  ViewModel da entrada de navegacao, padrao
  do pacote 266 e do manga; a busca continua
  rodando enquanto a pessoa olha os detalhes
  e so cancela ao sair da tela de vez ou no
  Cancelar. Fecha o item da fila do plano
  2027 "busca global de anime e busca unica
  mantendo busca/filtros/posicao".
