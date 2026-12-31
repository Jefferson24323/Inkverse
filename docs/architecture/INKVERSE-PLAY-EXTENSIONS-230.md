# INKVERSE Play — listas e acompanhamento locais (pacote 230)

Ultima fatia da Etapa 5 (fila do pacote 229), conta
por ultimo: listas e acompanhamento locais por tipo,
sem simular sincronizacao.

## O que ja existia e foi reusado

- Status local do monitoramento (pacote 50):
  assistindo, completado, pausado, planejado e
  abandonado guardados no aparelho, com nota.
- Assistir depois (pacote 91), categorias, pastas,
  biblioteca, historico, downloads e backup do anime.
- Contrato do Play (pacote 226) e selos de tipo dos
  pacotes 227-229. A extensao de anime atual declara
  `LEGACY_ANIME`: so ANIME, sem presumir filme, serie
  ou dorama.

## O que o 230 fez

- Tela Minhas listas (Mais): quero assistir (status
  planejado + assistir depois, sem duplicar),
  assistindo, pausado, concluido e abandonado,
  agrupados com contagem, chips por tipo
  (Todos/Filme/Serie/Anime/Dorama) e menu pra mover
  de lista ou tirar, preservando a nota. Tocar abre
  a ficha existente.
- Regra por tipo pronta no contrato da tela: filme
  so tem quero assistir e assistido; serie, anime e
  dorama tem as cinco listas. Tipo sem fonte que o
  declare mostra o aviso honesto ja existente, sem
  lista inventada.
- `AnimeMonitoramento.todosStatus` enumera o status
  local ja guardado, sem tabela nova nem migracao.

Nenhuma extensao existente substituida, nenhuma fonte
embutida, nenhum scraping, nenhuma tela falsa, nenhum
dado tocado. Sem migracao. Com o 230 fecha a Etapa 5;
conta/sincronizacao segue por ultimo (decisao do
Jefferson em 2026-12-31), e as Etapas 3/4 seguem
bloqueadas atras dela.
