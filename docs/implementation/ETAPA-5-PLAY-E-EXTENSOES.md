# INKVERSE — Etapa 5: Play + Extensions

## Objetivo
Evoluir o sistema de entretenimento do INKVERSE sem substituir nem quebrar o
sistema atual de extensões. A entrega combina:
1. INKVERSE Play: experiência unificada para filmes, séries, animes e dramas/doramas.
2. INKVERSE Extensions: evolução compatível da infraestrutura de extensões/fontes.

## Regra fundamental: auditar antes de alterar
O repositório já utiliza extensões/fontes, incluindo contratos relacionados a anime
em `:source-api` (conforme auditoria anterior). Antes de programar:
- mapear os contratos, loaders, instalação, atualização, habilitação/desabilitação,
  armazenamento, permissões, catálogo de extensões e tratamento de erros existentes;
- identificar quais fontes atuais atendem anime e leitura;
- identificar se já há fontes de vídeo, player, MPV, TorrServer ou integração equivalente;
- não presumir que extensões de leitura/anime sejam compatíveis com vídeo;
- não substituir IDs, formatos, APIs, banco, backups ou assinaturas sem plano de migração;
- manter compatibilidade retroativa com extensões atuais.

## Categorias do INKVERSE Play
- Filmes
- Séries
- Animes
- Dramas asiáticos (doramas)

Cada categoria deve ser independente nos filtros, detalhes e acompanhamento, mas
usar uma experiência visual e arquitetura comuns sempre que apropriado.

## Arquitetura de extensões
Criar ou adaptar contratos por capacidade/tipo de fonte, sem forçar todas as extensões
a implementar tudo:
- catálogo e descoberta de metadados;
- pesquisa;
- detalhes e temporadas/episódios;
- links de reprodução ou handoff para player, apenas quando a fonte e os direitos
  permitirem;
- acompanhamento/listas, preferencialmente no domínio local do INKVERSE.

Uma extensão pode declarar capacidades suportadas (por exemplo: manga/leitura,
anime, filme, série, drama, metadados, reprodução). O sistema deve validar capacidades
antes de chamar métodos específicos. Evitar interfaces monolíticas com métodos
obrigatórios irrelevantes para cada tipo.

## Central de extensões
Criar/estender a tela de gestão para:
- listar fontes instaladas e disponíveis;
- mostrar nome, versão, autor, descrição, categorias/capacidades e origem;
- instalar, atualizar, ativar, desativar e remover, conforme suporte atual;
- apresentar falhas de compatibilidade e mensagens acionáveis;
- pesquisar e filtrar extensões por categoria/capacidade;
- indicar permissões e origem da extensão;
- não instalar silenciosamente nem executar código não confiável sem controles.

Não inventar um repositório público de extensões. Reutilizar os repositórios já
configurados e documentar qualquer nova origem proposta. Não adicionar fontes
desconhecidas sem análise de confiança, licença e segurança.

## Pesquisa unificada
A pesquisa pode consultar as fontes habilitadas e compatíveis com a categoria escolhida.
Deve permitir:
- pesquisar em todas as categorias ou selecionar uma;
- filtrar por fonte;
- cancelar pesquisas e tratar timeout;
- deduplicar resultados com critérios explícitos, preservando IDs da fonte;
- mostrar de qual extensão veio cada resultado;
- lidar com fontes indisponíveis sem bloquear resultados de outras fontes.

Não executar chamadas simultâneas ilimitadas. Usar concorrência limitada, timeout,
paginação e cancelamento.

## Catálogo, detalhes e player
- Home Play com destaques e lançamentos quando as fontes fornecerem esses dados.
- Explorar com filtros por categoria, gênero, ano, país e status, conforme metadados.
- Detalhes com sinopse, capa, fonte e informações disponíveis.
- Séries/animes/doramas podem apresentar temporadas e episódios se fornecidos.
- Filmes podem ser marcados como quero assistir/assistido.
- Player deve reutilizar o player já existente e só receber fontes/streams autorizados.
- Se não houver suporte de reprodução, oferecer metadados e links oficiais legítimos.
- Não contornar DRM, paywall, autenticação ou restrições geográficas.
- Não hospedar, transmitir ou redistribuir conteúdo sem autorização.
- Não fazer scraping proibido nem ocultar a origem do conteúdo.

## Minha lista e acompanhamento
Estados para obras episódicas:
- quero assistir;
- assistindo;
- pausado;
- concluído;
- abandonado.

Filmes: quero assistir e assistido.
Permitir favoritos e listas personalizadas. Persistir localmente e integrar sincronização
somente se a infraestrutura da Etapa 2 estiver realmente pronta. Nunca simular sync.

## Segurança e confiança
- Validar metadados e entradas das extensões.
- Não expor tokens, cookies, credenciais ou dados privados em logs.
- Segredos não podem ser incluídos no APK nem no Git.
- Restringir permissões e documentar o que cada extensão pode acessar.
- Tratar extensões como componentes potencialmente não confiáveis.
- Não executar código remoto arbitrário sem sandbox e revisão de segurança.
- Validar URLs e esquemas antes de abrir ou entregar ao player.
- Respeitar licenças, termos, atribuição e limites de API.

## Arquitetura e compatibilidade
- Trabalhar na branch mais recente do GitHub.
- Confirmar o estado real das Etapas 1–4.
- Reutilizar módulos, contratos, DI, navegação, banco, player e design system existentes.
- Não criar módulo duplicado se já houver equivalente.
- Preservar extensões atuais de leitura e anime.
- Se for necessária mudança de contrato, criar versão/adaptador de compatibilidade.
- Migrações devem ser incrementais e testadas; não apagar dados nem IDs.
- Não fazer refatoração ampla fora do escopo.

## Testes obrigatórios
- Testes de compatibilidade de extensões antigas.
- Testes de capacidades declaradas e chamadas não suportadas.
- Instalação/atualização/ativação/desativação/remoção conforme arquitetura atual.
- Erros de extensão, timeout, cancelamento e fonte offline.
- Pesquisa em múltiplas fontes, deduplicação e paginação.
- Filtros por filme/série/anime/drama.
- Favoritos, listas e progresso.
- Segurança de URLs, permissões e dados de extensão.
- Build dos módulos afetados e do app.
- Testes de regressão de leitura, biblioteca, histórico e player.

## Critérios de aceite
- Extensões atuais continuam funcionando.
- O Play distingue filmes, séries, animes e doramas.
- A tela de extensões mostra capacidades e categorias.
- Pesquisa usa apenas extensões habilitadas e compatíveis.
- Falha de uma fonte não derruba a pesquisa inteira.
- Resultados identificam sua fonte.
- A reprodução só ocorre por meios autorizados.
- Não há segredos no cliente nem no repositório.
- Builds e testes são reportados com evidências reais.

## Processo de entrega
1. Auditar e registrar arquitetura atual.
2. Criar plano de arquivos e contratos antes de alterar.
3. Implementar compatibilidade primeiro.
4. Implementar Play e pesquisa por categoria.
5. Implementar listas/acompanhamento.
6. Testar regressões e documentar limitações.
7. Criar branch e Pull Request; não fazer merge automático.

## Relatório do PR
Incluir contratos e módulos alterados, estratégia de compatibilidade, extensões
testadas, provedores e termos consultados, testes/builds e resultados, riscos,
limitações e screenshots.


---

## Conferencia do pacote 226 (2026-12-31)

Zip recebido do Jefferson, copia datada guardada fora do
repo, diferenciado do snapshot da Etapa 4: unico conteudo
novo sao este documento, o prompt que o acompanha e o
README do pacote; nenhum codigo do zip subiu.

### Auditoria da arquitetura atual

- Leitura: extensoes Mihon/Keiyoushi existentes, intactas.
- Anime: API propria em `:source-api`
  (`eu.kanade.tachiyomi.animesource`, lib 12-17), loader
  validando a feature `tachiyomi.animeextension`, classe
  (inclusive nome relativo), fonte unica e fabrica;
  repositorios cadastrados pelo usuario (indice
  `index.min.json`/`index.pb`/`repo.json`), instalar,
  atualizar mesma assinatura, ativar/desativar, detalhes
  com WebView/cookies e anônimo por extensao.
- Player MPV existente (com Chromecast, downloads,
  historico, biblioteca, categorias, pastas, assistir
  depois, anotacoes e backup), reaproveitavel por
  qualquer tipo de video que uma fonte autorizada
  entregar; TorrServer e servidor local ja integrados.
- Contrato `WatchContentType` ja tinha ANIME, MOVIE e
  SERIES; faltava DRAMA (doramas).
- Busca global/unificada, descoberta do Inicio com
  anime, ocultar na biblioteca, 18+ e concorrencia
  limitada ja existem no lado anime.

### Estado das Etapas 1-4

Etapa 1 integrada (pacote 217) e compilada no Montar
(release apos o pacote 225); Etapa 2 (conta/
sincronizacao, Supabase) so fundacao (pacote 220) e por
decisao do Jefferson em 2026-12-31 fica por ultimo;
Etapas 3 (IA) e 4 (Comunidade) registradas e bloqueadas
atras da conta. Logo, sincronizacao de listas do Play
nao entra agora e nada e simulado: acompanhamento segue
local, como ja e no anime.

### Fatia do pacote 226 (compatibilidade primeiro)

- `WatchContentType` ganhou DRAMA, completando filmes,
  series, animes e doramas sem mudar os valores atuais.
- Contratos por capacidade em `:feature:watch`
  (`PlayCapability`, `PlaySourceCapabilities`): a fonte
  declara tipos e capacidades e quem chama valida antes;
  extensao de anime atual vale como `LEGACY_ANIME`
  (catalogo, busca, detalhes, episodios e reproducao so
  de ANIME), sem presumir que serve pra filme/serie/
  dorama. Testes das capacidades e da compatibilidade.
- Nenhuma extensao existente substituida, nenhuma fonte
  embutida, nenhum scraping de site, nenhuma tela falsa
  do Play, nenhum dado/ID/backup tocado.

### Proximas fatias, na ordem do documento

Central de extensoes mostrando capacidades/categorias;
pesquisa unificada filtrando por tipo/capacidade usando
so fontes habilitadas compativeis; catalogo/detalhes do
Play reusando biblioteca, historico, downloads e player
do anime; listas/acompanhamento locais por tipo. Cada
uma em pacote numerado, validando no aparelho.
