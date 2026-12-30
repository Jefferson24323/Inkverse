# INKVERSE v49 — aprendizagem de preferências

- Adicionado `HomePreferenceInteraction`, um evento de interação com ID qualificado de catálogo, formato, gêneros, tipo e timestamp.
- Adicionada política pura `HomePreferenceLearning` para agregar sinais de abertura, progresso, conclusão e dispensa.
- A influência diminui em buckets de 30 dias; o instante atual é injetado pelo chamador para manter o cálculo determinístico e testável.
- Preferências explícitas substituem os pesos inferidos para o mesmo gênero; exclusões são normalizadas e preservadas.
- Eventos `DISMISS` reduzem a afinidade, sem criar pesos positivos por si sós.
- Adicionados testes unitários para recência, precedência de preferências explícitas e dispensa.
- Limite: esta etapa fornece o motor de aprendizagem em memória; persistência dos eventos e conexão automática aos repositórios de histórico ainda dependem de adaptadores com IDs de catálogo resolvidos.
