# INKVERSE — Inkverse AI: arquitetura (pacote 219)

Documento de arquitetura da Etapa 3, entregue sem
codigo de producao: a pre-condicao do documento da
etapa (Etapa 2 concluida e validada, backend/gateway
aprovado) nao esta cumprida. Nada aqui esta ligado
no aplicativo ainda.

## Auditoria do estado atual (2026-12-31)

- Modulos de feature existentes: `feature/home`,
  `feature/read` e `feature/watch`. Nao existe
  modulo de assistente nem contrato de IA.
- Busca por integracoes de IA (OpenAI, Gemini,
  Anthropic, AssistantRepository, Inkverse AI) no
  codigo do app, dominio, dados e features: nenhuma
  integracao encontrada. Nao ha cliente de provedor
  de modelo nem gateway de IA para reaproveitar.
- Rede: OkHttp centralizado em `core/common`
  (`NetworkHelper`, interceptadores de limite de
  taxa por host). E a camada que um cliente de
  gateway futuro deve usar, sem cliente paralelo.
- Injecao de dependencias: grafo do app
  (`AppGraph`) como composition root, padrao dos
  pacotes da arquitetura SuperApp.
- Metadados publicos ja disponiveis sem expor dado
  pessoal: titulo, sinopse, autor, artista, status
  e generos das fichas de manga e anime, vindos das
  fontes instaladas pelo usuario.
- Recomendacoes atuais sao locais e explicaveis
  (perfil aprendido no aparelho, pacotes 187 e
  212): nao usam modelo remoto nem enviam historico
  para fora. Continuam valendo sem IA.
- Conta/sessao: nao existe (Etapa 2 registrada no
  pacote 218, esperando decisao de backend). Sem
  conta, nao ha identidade para autenticar chamada
  remota nem quota por usuario.
- Segredos: nenhuma chave privada de provedor no
  aplicativo, no BuildConfig, nos recursos ou no
  Git. A chave do OpenSubtitles e do proprio
  usuario e fica so no aparelho (pacote 172); nao e
  modelo para chave de IA, que deve ficar no
  servidor.

## Desenho proposto (somente apos destravar)

- Contrato de dominio independente do fornecedor
  (`AssistantRepository`), sem acoplar dominio a
  OpenAI, Gemini ou outro provedor; implementacao
  em dados falando apenas com o backend/gateway
  aprovado, autenticado pela conta da Etapa 2.
- Modulo `:feature:assistant` pequeno, criado so
  quando houver a primeira experiencia; nada de
  modulo vazio agora.
- Capacidade opcional e desligavel: interruptor
  proprio, nasce desligado, app inteiro funcional
  offline e sem IA. Sem interceptar a navegacao
  atual; entrada acessivel conforme a arquitetura
  aprovada, com TalkBack, escala de fonte,
  contraste e reduzir movimento (pacote 217).
- Estados da tela: inicial com exemplos, loading,
  vazio, offline, limite atingido, erro e resposta
  parcial; aviso de que respostas podem conter
  erros, separando metadado verificado de sugestao
  gerada, com a origem do metadado citada.
- Primeiros casos de uso de baixo risco, nesta
  ordem: perguntas sobre metadados publicos da obra
  selecionada; recomendacoes explicaveis a partir
  de preferencias ditas voluntariamente;
  organizacao de listas como proposta, sempre com
  confirmacao antes de alterar biblioteca ou
  favoritos.
- Limites no cliente e no gateway: tamanho maximo
  de pergunta e contexto, timeout, cancelamento,
  retry apenas quando seguro, limite de taxa e
  tratamento de indisponibilidade sem travar
  leitura, biblioteca ou player.
- Nenhuma acao destrutiva, publicacao, compra,
  alteracao de conta ou de progresso pelo modelo;
  nenhuma ferramenta de execucao arbitraria, shell
  ou acesso irrestrito a rede.
- Testes quando implementar: contratos, estados,
  parsing/validacao da resposta e os casos de
  prompt injection do modelo de ameacas.

## Bloqueio e destrave

Bloqueado em: Etapa 2 nao concluida (sem backend
decidido) e, por consequencia, sem gateway
aprovado para guardar chaves e autenticar
chamadas. Destrava com a decisao de backend do
Jefferson, a Etapa 2 integrada e validada no
aparelho e o gateway aprovado; ai a implementacao
entra em pacotes numerados, um de cada vez.
