# Adaptador player ↔ WatchRepository — pacote 213

## Objetivo

Fechar a fatia 4 da fila da arquitetura: o player (MPV e
Chromecast) grava posição, assistido e histórico de anime
pelo `WatchRepository` do domínio, em vez de escrever
direto nas tabelas pelo `AnimeBanco.salvarProgresso`.

## Fluxo

1. `salvarPosicao` (MPV) e `salvarPosicaoValores`
   (Chromecast) leem posição/duração e chamam o adaptador
   em `Dispatchers.IO`, fora da thread da tela, como antes.
2. `AdaptadorPlayerWatch` confere modo anônimo global e
   por extensão, lê o ponto de marcar como visto
   configurável e monta o `WatchPlaybackSnapshot`.
3. `WatchRepository.saveProgress` grava episódio e
   histórico; terminou (ponto configurado ou últimos 5s)
   marca assistido e zera a posição.
4. Terminou também sincroniza os trackers vinculados,
   pelo mesmo caminho de antes.

## Garantias e limites

- Anônimo (global ou da extensão) não grava nada.
- Avanço automático de episódio e apagar download depois
  de assistir continuam em quem chama, sem mudar.
- Sem migração e sem apagar dado, biblioteca, histórico
  ou progresso; o `AnimeBanco.salvarProgresso` antigo
  ficou sem chamador no player.
- O roadmap SuperApp que veio no zip foi registrado em
  `SUPERAPP-ROADMAP.md`; as etapas dele estão mapeadas no
  roteiro do projeto (o que já existe, o que espera
  decisão/backend e o que ele adiou).
