# INKVERSE Community — arquitetura (Etapa 4, bloqueada)

Registro documental do pacote 222. Nenhum recurso
social esta habilitado: as pre-condicoes da Etapa 4
(Etapas 1, 2 e 3 integradas e validadas; autenticacao,
backend, autorizacao, privacidade e moderacao
aprovadas) nao estao cumpridas, e o Jefferson adiou a
conta pra por ultimo em 2026-12-31.

## Estado atual auditado

- Sem sessao/identidade comunitaria: so a fundacao da
  conta do pacote 220 (contrato local, sem conectar).
- Sem backend social, API, banco social, upload de
  imagem, denuncia/bloqueio ou feature flag social.
- Navegacao, notificacoes e design system atuais nao
  tem entrada comunitaria — e nenhuma foi criada.

## Desenho proposto pra depois do destrave

- Contratos de dominio independentes de fornecedor
  (perfil, publicacao, comentario, denuncia, bloqueio),
  dados e apresentacao nas convencoes do repositorio,
  sem modulo vazio e sem migracao nos bancos de
  leitura/progresso (armazenamento social isolado).
- Toda autorizacao validada no servidor; ocultar
  botao no cliente nao e controle de seguranca.
  Ferramentas administrativas so no backend, com
  auditoria e menor privilegio; nenhuma credencial de
  moderacao no APK.
- Feed cronologico paginado com estados vazio,
  carregando, offline e erro; texto curto e referencia
  a obra/metadados publicos; anexos so apos avaliacao
  de armazenamento, moderacao e direitos autorais.
  Nunca capitulos, paginas, episodios, links de fontes
  nao autorizadas ou copias integrais de obras.
- Feature flag pra habilitar gradualmente e desligar
  sem afetar leitura, biblioteca, player ou offline.
- Testes exigidos ao implementar: autorizacao,
  bloqueio, denuncia, rate limits, paginacao, falhas
  de rede, cache e exclusao.
