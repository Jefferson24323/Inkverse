#!/usr/bin/env python3
"""INKVERSE pacote 214 - plano SuperApp + inventario Watch.

Documento Plano Completo INKVERSE SuperApp conferido
contra o main, o roadmap do pacote 213 e a fila das
fatias: detalha o roadmap em etapas 0 a 8 sem mudar a
direcao. Registra o plano e o mapeamento etapa x estado
(conta/sincronizacao, IA, comunidade e filmes/series
esperando decisao do proprietario, sem comecar) e fecha
a fatia 5 da fila com o inventario das entradas de
anime antes de qualquer aba WATCH dedicada.
Somente documentacao: sem migracao, sem apagar dado,
nenhuma tela ou rota muda. Nunca toca
.github/workflows/. Exige o pacote 213 ja aplicado
(secao dele no CHANGELOG); antes dele, aborta sem
escrever nada. Idempotente e convergente de estado
parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {'docs/architecture/SUPERAPP-PLAN-214.md': '# Plano Completo INKVERSE SuperApp — registro (pacote 214)\n\nDocumento do proprietario recebido em 2026-12-31\n(`Plano_Completo_INKVERSE_SuperApp_2_vtf1.docx`, versao\n1.0), copia datada guardada fora do repo. Este arquivo\nregistra o plano no repositorio e o mapeamento contra o\nestado atual; o documento original manda no detalhe.\nEle detalha o roadmap ja registrado no pacote 213\n(`SUPERAPP-ROADMAP.md`, etapas 0 a 6) e reorganiza em\netapas 0 a 8, sem mudar a direcao: SuperApp completo,\nidentidade premium roxo/ciano, evolucao gradual,\nlocal-first, sem reconstruir o app, sem login obrigatorio\npras funcoes locais e sem hospedar ou facilitar conteudo\nsem autorizacao.\n\n## Etapas do plano x estado atual\n\n| Etapa | Estado |\n|---|---|\n| 0 Auditoria e linha de base | Em andamento continuo: docs de arquitetura, diagnostico/testar fontes, validacao por Montar + aparelho; inventario Watch no pacote 214. Revisar `google-services.json` (projeto `mihonapp`) antes de publicar builds proprios continua pendente. |\n| 1 Design system e navegacao premium | Em grande parte feita: temas, 6 layouts com estrutura, neon, estados. Falta, se o proprietario quiser: reduzir animacoes e skeletons. |\n| 2 Personalizacao avancada | Em parte feita: tema/layout/icone/densidade de grades, ordem lembrada. Falta: ordem/visibilidade das secoes da Home, tamanho de texto global, exportar/importar preferencias e modelo versionado pra futura sincronizacao. |\n| 3 Conta e sincronizacao | **Espera decisao dele**: backend (Firebase/Supabase/proprio), autenticacao e politica de dados. E o backup na nuvem adiado em 2026-12-30 ("Nao precisa"/"Dps"). Nao comecar sem ele retomar. |\n| 4 Inkverse AI | **Espera decisao dele**: provedor, orcamento, gateway e retencao. Nenhuma chave no APK. |\n| 5 Comunidade | **Espera decisao dele**: backend, moderacao, faixa etaria e responsavel por denuncias. Caminho atual e o servidor Discord da comunidade. |\n| 6 Filmes e series | **Espera decisao dele**: API de catalogo licenciada, regioes e modelo de links oficiais. Sem scraping de servico protegido, sem contornar DRM. |\n| 7 Ferramentas uteis | Em parte feita: calendario de lancamentos, diagnostico, armazenamento, notas/listas por anime, estatisticas. Restante (timer, conversor, leitor de arquivos) so com escolha dele do que entra. |\n| 8 Beta e lancamento | Continuo: releases pelo Montar, novidades e versao automaticas, Miyomi/Discord em andamento. |\n\n## Decisoes que o plano lista antes de codificar\n\nBackend; autenticacao; quais dados vao pra nuvem e com\nqual opt-in; provedor/orcamento/limites da IA;\ncomunidade (idade, regras, moderacao); API de\nfilmes/series; ferramentas do primeiro pacote; canais de\nbeta, dominio, politica de privacidade e suporte.\nNenhuma dessas frentes comeca sem a decisao dele.\n\n## Ordem de trabalho sem decisao pendente\n\nA fila das fatias da arquitetura continua valendo pras\nlevas que nao dependem de backend nem de provedor:\ninventario Watch (214), adaptadores em `app` uma secao\nde cada vez, adaptadores de anime pro catalogo\nunificado e UI consumindo `HomePresentation`. Dentro do\nplano, as fatias locais seguintes sao reduzir\nanimacoes/skeletons (etapa 1) e personalizacao local\n(etapa 2), nessa ordem, quando ele pedir.\n', 'docs/architecture/WATCH-INVENTORY-214.md': '# Inventario das entradas de anime — pacote 214\n\nFatia 5 da fila da arquitetura e etapa 0 do Plano\nCompleto SuperApp: mapear onde o anime entra hoje,\nantes de qualquer aba WATCH dedicada. Somente leitura\ndo codigo atual; nenhuma tela, rota ou dado mudou.\n\n## Contrato existente\n\n- `:feature:watch` expoe `WatchContentType`\n  (ANIME/MOVIE/SERIES) e `WatchRoute`\n  (Discover/Library/Details/Player) em\n  `WatchFeatureContract.kt` — contrato, sem UI propria.\n- Navegacao de dominio ja conhece a secao WATCH\n  (`InkverseNavigation`), mas nao ha aba dedicada de\n  proposito: o desenho atual, pedido pelo proprietario,\n  e a divisao Mangas | Animes dentro das telas\n  existentes, com paridade total entre os lados.\n- Dominio Watch em `:domain`\n  (`WatchDomain`, `WatchPlaybackSession`) e dados em\n  `:data` (`WatchRepositoryImpl`) sobre as tabelas\n  `anime*` existentes; player grava pelo\n  `WatchRepository` desde o pacote 213.\n\n## Entradas de anime hoje\n\n| Entrada | Onde mora |\n|---|---|\n| Inicio: continuar assistindo, temporada, recomendados, calendario | Home (`AnimesTemporada`, continuidade unificada) |\n| Biblioteca de Animes (categorias, pastas, filtros, selecao em lote) | `AnimeBiblioteca` |\n| Atualizacoes de anime + notificacao por obra | `AnimeAtualizacoes`, `AnimeAtualizacaoAutomatica` |\n| Historico Animes e aba Tudo | `AnimeHistorico` |\n| Navegar Animes: Fontes, Extensoes, Migrar, lojas, busca global/unificada, Feed | `AnimeBrowseTab`, `AnimeFontesTab`, `AnimeExtensoesTab`, `AnimeMigrarTab`, `AnimeBuscaGlobal`, `AnimeFeed` |\n| Detalhes do anime e episodios | `AnimeDetailsScreen`, `AnimeDetalhesFinos` |\n| Player MPV, Chromecast, controles de midia | `ui/player` (`PlayerActivity`, `ChromecastPlayer`, `ControlesMidiaPlayer`) |\n| Downloads de anime (fila, exportar, baixar novos) | `AnimeDownloads`, `AnimeDownloadsScreen`, `BaixarNovosAutomaticoAnime`, `ExportarEpisodioAnime` |\n| Mais: estatisticas/perfil somando anime, diagnostico, testar fontes, limpar banco | telas de estatisticas, `AnimeDiagnostico`, `AnimeLimparBanco` |\n| Backup/restauracao de anime e do Navegar | `AnimeBackupCreator`, `AnimeRestorer`, `BackupAnime` |\n| Trackers (AniList, MyAnimeList, Kitsu, Shikimori, Bangumi, Simkl) | `AnimeTrackers`, `AnimeMonitoramento` |\n| Widget de proximos episodios, atalhos do icone, deeplink e URL compartilhada | widget, atalhos e resolucao de link (pacote 205) |\n| Configuracoes de player e de anime | `SettingsPlayerScreen`, `PlayerPreferencias`, `BuscaAnimePreferencias` |\n\n## Conclusao e recomendacao\n\nO anime ja entra por todas as telas principais com\nparidade com o manga; uma aba WATCH dedicada hoje\nduplicaria Biblioteca/Historico/Navegar de animes e\nquebraria a divisao Mangas | Animes que o proprietario\npediu. Recomendacao registrada: **nao criar a aba\nagora**. Se um dia ele quiser a aba (ou a navegacao do\nplano, Inicio/Explorar/Biblioteca/Comunidade/Perfil),\nas rotas do contrato Watch ja existem e os adaptadores\nem `app` (proxima fatia) sao o caminho, uma secao de\ncada vez, sem mover as telas de anime de lugar.\n'}

SECAO_CHANGELOG = '\n## INKVERSE pacote 214 — plano SuperApp registrado + inventario Watch\n\nDocumento `Plano_Completo_INKVERSE_SuperApp` recebido\nem 2026-12-31, copia datada guardada fora do repo,\nconferido contra o main, o roadmap do pacote 213 e a\nfila das fatias: ele detalha o roadmap em etapas 0 a 8\nsem mudar a direcao. Registrado em\n`docs/architecture/SUPERAPP-PLAN-214.md` com o\nmapeamento etapa x estado (0/1/2/7/8 em andamento ou em\nparte feitos; 3 conta/sincronizacao, 4 IA, 5 comunidade\ne 6 filmes/series esperando decisao/backend/provedor\ndo proprietario, sem comecar). Fatia 5 da fila:\ninventario das entradas de anime em\n`docs/architecture/WATCH-INVENTORY-214.md` — contrato\nWatch e secao WATCH ja existem, anime entra por todas\nas telas principais com paridade, e a recomendacao\nregistrada e nao criar aba WATCH dedicada agora, pra\nnao duplicar a divisao Mangas | Animes. Somente\ndocumentacao: sem migracao, sem apagar dado, nenhuma\ntela ou rota mudou. NOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- O plano completo do SuperApp ficou registrado por dentro, com cada etapa conferida contra o que o app ja tem: o que ja existe nao vai ser refeito, e conta, IA, comunidade e filmes/series so comecam quando voce decidir. E o mapa de onde o anime entra hoje ficou pronto: ele ja esta em todas as telas principais, entao nao vai ganhar aba separada duplicando a divisao Mangas | Animes.\n'

NOVIDADE_EN = '- The full SuperApp plan is now recorded inside, with each stage checked against what the app already has: what exists will not be redone, and account, AI, community and movies/series only start when you decide. The map of where anime enters today is also done: it is already on every main screen, so it will not get a separate tab duplicating the Manga | Anime split.\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 213" not in texto_changelog:
        print(
            "Pacote 214 aguardando: o pacote 213 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 213."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 214 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    if "## INKVERSE pacote 214" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 214 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 214 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 214 aplicado: plano SuperApp registrado e "
        "inventario Watch pronto."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
