# INKVERSE — Integração do histórico à biblioteca (Etapa 20)

## Implementado

- A ação existente **Continuar lendo** agora consulta os capítulos da obra antes de abrir o leitor.
- Um capítulo não concluído com `lastPageRead > 0` tem prioridade, para que o `ReaderActivity` existente retome a página persistida.
- Se não existir capítulo parcialmente lido, a ação mantém o comportamento legado e abre o próximo capítulo não lido.
- Não foi criado armazenamento duplicado: a posição continua vindo do campo `Chapter.lastPageRead` já persistido pelo repositório existente.

## Limite conhecido

O modelo `Chapter` não possui um timestamp de última abertura por capítulo. Quando há mais de um capítulo parcialmente lido, o adaptador escolhe deterministicamente pelo maior `sourceOrder`; isso não prova qual foi aberto por último. O campo `LibraryManga.lastRead` oferece data no nível da obra, não identifica o capítulo correspondente.

## Validação

O ZIP foi verificado com `unzip -t`. A compilação e os testes automatizados não foram executados neste ambiente.
