# INKVERSE — Etapa 7: personalizar menu inferior (pacote 236)

Material novo do Jefferson em 2026-12-31
(INKVERSE-Etapa7-Personalizacao-Menu), diferenciado
do zip anterior da Etapa 7: o requisito novo e o
item 4, personalizar o menu inferior. Perfil,
aparencia, Home configuravel e preferencias de
conteudo ja entraram nos pacotes 231-235 e nao
foram refeitos. A Etapa 6 foi dispensada por ele e
nao deve ser implementada. Conta por ultimo: tudo
guardado so neste aparelho, sem sincronizacao
simulada; sincronizar so com a Etapa 2 concluida.

## O que entrou

- Configuracoes > Aparencia > Personalizar menu
  inferior: lista dos destinos que realmente
  existem (Inicio, Biblioteca, Historico, Navegar,
  Atualizacoes e Mais), mostrar/ocultar com
  interruptor e reordenar com subir/descer.
- Pre-visualizacao da barra antes de salvar, com
  botoes Salvar, Cancelar e Restaurar padrao. Nada
  muda na barra ate salvar.
- Essenciais travados: Inicio, Biblioteca e Mais
  nunca saem da barra (Mais guarda as
  configuracoes). Minimo de 3 e maximo de 5 itens
  visiveis, limite do componente atual da barra.
- Padrao identico ao visual aprovado nos prints:
  Inicio, Biblioteca, Historico, Navegar e Mais.
  Atualizacoes entra na barra se ele mostrar, no
  lugar de outro item nao essencial.
- Destino oculto continua acessivel: Historico
  pelo atalho no Inicio, Navegar pela busca
  global do Inicio e Atualizacoes pela secao de
  novidades e pelas notificacoes. Rotas, deep
  links e back stack nao mudam: e a mesma
  navegacao, so muda o que a barra mostra.
- Vale no layout principal INKVERSE (barra
  flutuante e trilho de tablet). Os outros layouts
  mantem a estrutura propria do pacote 175.
- Icones alternativos nao entraram: os icones
  atuais sao animados e nao ha um conjunto
  alternativo consistente no app; inventar um
  quebraria a identidade. Fica como evolucao se um
  conjunto suportado existir.
- Valor ausente ou corrompido volta ao padrao com
  seguranca. Sem migracao, sem apagar dado.
