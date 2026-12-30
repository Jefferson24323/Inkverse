# INKVERSE v50 — persistência das interações de recomendação

## Entrega

- `HomePreferenceInteractionStore` define operações para listar, acrescentar, remover por item e limpar eventos.
- `PersistentHomePreferenceInteractionStore` persiste os eventos em uma chave do `PreferenceStore` já utilizado pelo aplicativo.
- IDs e gêneros são codificados em hexadecimal para que caracteres separadores não corrompam o formato.
- O armazenamento mantém uma janela limitada de eventos, com padrão de 500 entradas.

## Regras

- Eventos são ordenados pelo timestamp ao gravar.
- Um evento com mesmo item, tipo e timestamp é substituído em vez de duplicado.
- Linhas inválidas ou incompatíveis são ignoradas durante a leitura, evitando que um registro corrompido invalide todo o histórico.
- `remove` apaga todas as interações associadas ao ID de catálogo informado.

## Limites

A implementação é um adaptador de persistência local. Ela não inventa IDs de catálogo nem intercepta automaticamente eventos do leitor/player. A próxima etapa deve ligar os eventos reais a este armazenamento, mantendo o mapeamento de IDs explícito.
