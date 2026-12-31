# Plano Completo INKVERSE SuperApp — registro (pacote 214)

Documento do proprietario recebido em 2026-12-31
(`Plano_Completo_INKVERSE_SuperApp_2_vtf1.docx`, versao
1.0), copia datada guardada fora do repo. Este arquivo
registra o plano no repositorio e o mapeamento contra o
estado atual; o documento original manda no detalhe.
Ele detalha o roadmap ja registrado no pacote 213
(`SUPERAPP-ROADMAP.md`, etapas 0 a 6) e reorganiza em
etapas 0 a 8, sem mudar a direcao: SuperApp completo,
identidade premium roxo/ciano, evolucao gradual,
local-first, sem reconstruir o app, sem login obrigatorio
pras funcoes locais e sem hospedar ou facilitar conteudo
sem autorizacao.

## Etapas do plano x estado atual

| Etapa | Estado |
|---|---|
| 0 Auditoria e linha de base | Em andamento continuo: docs de arquitetura, diagnostico/testar fontes, validacao por Montar + aparelho; inventario Watch no pacote 214. Revisar `google-services.json` (projeto `mihonapp`) antes de publicar builds proprios continua pendente. |
| 1 Design system e navegacao premium | Em grande parte feita: temas, 6 layouts com estrutura, neon, estados. Falta, se o proprietario quiser: reduzir animacoes e skeletons. |
| 2 Personalizacao avancada | Em parte feita: tema/layout/icone/densidade de grades, ordem lembrada. Falta: ordem/visibilidade das secoes da Home, tamanho de texto global, exportar/importar preferencias e modelo versionado pra futura sincronizacao. |
| 3 Conta e sincronizacao | **Espera decisao dele**: backend (Firebase/Supabase/proprio), autenticacao e politica de dados. E o backup na nuvem adiado em 2026-12-30 ("Nao precisa"/"Dps"). Nao comecar sem ele retomar. |
| 4 Inkverse AI | **Espera decisao dele**: provedor, orcamento, gateway e retencao. Nenhuma chave no APK. |
| 5 Comunidade | **Espera decisao dele**: backend, moderacao, faixa etaria e responsavel por denuncias. Caminho atual e o servidor Discord da comunidade. |
| 6 Filmes e series | **Espera decisao dele**: API de catalogo licenciada, regioes e modelo de links oficiais. Sem scraping de servico protegido, sem contornar DRM. |
| 7 Ferramentas uteis | Em parte feita: calendario de lancamentos, diagnostico, armazenamento, notas/listas por anime, estatisticas. Restante (timer, conversor, leitor de arquivos) so com escolha dele do que entra. |
| 8 Beta e lancamento | Continuo: releases pelo Montar, novidades e versao automaticas, Miyomi/Discord em andamento. |

## Decisoes que o plano lista antes de codificar

Backend; autenticacao; quais dados vao pra nuvem e com
qual opt-in; provedor/orcamento/limites da IA;
comunidade (idade, regras, moderacao); API de
filmes/series; ferramentas do primeiro pacote; canais de
beta, dominio, politica de privacidade e suporte.
Nenhuma dessas frentes comeca sem a decisao dele.

## Ordem de trabalho sem decisao pendente

A fila das fatias da arquitetura continua valendo pras
levas que nao dependem de backend nem de provedor:
inventario Watch (214), adaptadores em `app` uma secao
de cada vez, adaptadores de anime pro catalogo
unificado e UI consumindo `HomePresentation`. Dentro do
plano, as fatias locais seguintes sao reduzir
animacoes/skeletons (etapa 1) e personalizacao local
(etapa 2), nessa ordem, quando ele pedir.
