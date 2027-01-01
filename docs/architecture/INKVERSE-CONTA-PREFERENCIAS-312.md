# INKVERSE pacote 312 - conta: preferencias
# sincronizando de verdade (Etapa 2)

Jefferson confirmou no aparelho em
2027-01-01 19:18 e 19:19: conta conectada,
Sincronizacao na tela e perfil sincronizado
com a conta - a fatia das tabelas (308)
funcionou com o SQL rodado no painel. Ele
autorizou as proximas fatias. Ordem do
desenho (ACCOUNT-SYNC-DESIGN): preferencias,
listas/favoritos e progresso; conflito pelo
instante maior por registro; login opcional;
midia fora.

Esta fatia sincroniza as preferencias de
aparencia e personalizacao na tabela
ink_preferencias que ja existe do 308, sem
SQL novo e sem passo no painel: modo e cor
do tema, preto absoluto, layout do app,
forma da capa, reduzir animacoes, densidade
e tamanho de texto, ordem e ocultos do
Inicio e do menu inferior, preferencias de
conteudo e recomendacoes personalizadas.
Lista fechada no codigo: URL do projeto,
chave publica, sessao, login de tracker e
segredo nunca sobem; nada da biblioteca
sobe nesta fatia. So a linha dele, com a
sessao dele e a Publishable key ja salva;
Secret/service_role nunca no app.

Conflito: a foto da ultima sincronizacao
fica so neste aparelho e diz o que mudou
aqui. Mudou aqui, este aparelho manda com
instante novo; nao mudou aqui e a conta tem
mais novo, a conta manda. Na primeira
sincronizacao de um aparelho, o que ja esta
na conta vence o padrao daqui, pra aparelho
novo nao apagar a escolha. Valor que nao
existe mais nesta versao e ignorado. O lote
que muda sobe num pedido so. Sem conta,
nada roda e o app segue local inteiro.

Proximas fatias: listas/favoritos, progresso
em lotes pequenos so do que mudou (nunca a
biblioteca inteira de uma vez), perfil
editavel e so entao a Comunidade (Etapa 4),
com denuncia, bloqueio e moderacao antes de
abrir pra outras pessoas.
