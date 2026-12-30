<div align="center">

<img src="icon.png" alt="Ícone do INKVERSE" width="160"/>

# INKVERSE

**Seu próximo universo começa aqui.**

Leitor de quadrinhos para Android, baseado no [Mihon](https://github.com/mihonapp/mihon).

</div>

## Sobre

O INKVERSE é uma **versão modificada e não oficial do Mihon**. Não tem ligação com a equipe do Mihon nem o apoio dela. O app está em fase de testes.

## O que há de diferente

- Tela **Início** com destaque e a seção "Continue lendo"
- Tema escuro em roxo e azul
- Nome, ícone e identidade próprios

## Recursos herdados do Mihon

- Leitura de arquivos **CBZ e CBR** pela fonte local
- Biblioteca, categorias e histórico
- Vários modos de leitura
- Suporte a extensões
- Backup e restauração

## Instalação

Requer Android 8.0 ou superior.

1. Baixe o APK em [Releases](https://github.com/Jefferson24323/Inkverse/releases).
2. Abra o arquivo no celular e permita a instalação.

## Como ler seus quadrinhos

1. No app, escolha a pasta de armazenamento.
2. Coloque os arquivos em `local/Nome da Série/` dentro dessa pasta.
3. Abra **Navegar → Fontes → Fonte local**.

## Encontrou um problema?

Abra uma [Issue](https://github.com/Jefferson24323/Inkverse/issues) contando o modelo do celular, a versão do Android e o que aconteceu. Não reporte problemas do INKVERSE à equipe do Mihon.

## Aviso

O app não hospeda nem distribui quadrinhos. Use apenas conteúdo que você tem direito de ler.

## Créditos e licença

Baseado no [Mihon](https://github.com/mihonapp/mihon), que continua o trabalho do Tachiyomi. A parte de anime usa o [AniZen](https://github.com/salmanbappi/AniZen) e o formato de extensões do [Aniyomi](https://github.com/aniyomiorg/aniyomi) como referência, inclusive o visual das telas de fontes, extensões, repositórios, da fonte aberta, dos detalhes de anime, da busca global e do feed de buscas salvas, a migração de anime entre fontes, as temporadas e relacionados nos detalhes de anime, as estatísticas de anime, o monitoramento com sincronização AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/Simkl e a API de fontes de anime (`animesource`, adaptada do AniZen), tudo adaptado ao INKVERSE. As opcoes avancadas do player (aparencia da legenda, proporcao da tela, temporizador pra dormir, captura de tela e player externo, capitulos com pulo de abertura/encerramento, decodificador manual, filtros de imagem e editor mpv.conf) seguem o comportamento do AniZen/Aniyomi. O player de video usa o motor [MPV](https://mpv.io) atraves da [aniyomi-mpv-lib](https://github.com/salmanbappi/aniyomi-mpv-lib) (MIT; o MPV e distribuido sob GPL/LGPL), o mesmo motor do AniZen/Aniyomi. Torrent toca em streaming pelo motor [TorrServer](https://github.com/YouROK/TorrServer) embutido via [torrentserver-aniyomi](https://github.com/Diegopyl1209/torrentserver-aniyomi), igual ao AniZen/Aniyomi. A melhora de imagem Anime4K usa os shaders oficiais do [Anime4K](https://github.com/bloc97/Anime4K) (MIT), no padrão do AniZen/Aniyomi. Transmitir pra TV usa o Google Cast (receptor padrão do Google), no padrão do AniZen/Aniyomi. Os tempos de abertura e encerramento usados pelo pulo automático vêm do AniSkip, dados mantidos pela comunidade. Os layouts do app (INKVERSE, Netflix, Crunchyroll, Kototoro, Prime Video e Disney+) sao inspiracao visual generica de cada estilo, sem logo nem marca de outro app; o layout Kototoro segue o visual do [Kototoro](https://github.com/Kototoro-app/Kototoro) (Apache 2.0), adaptado com codigo proprio. Distribuído sob a [Licença Apache 2.0](LICENSE).

## INKVERSE v49 — aprendizagem de preferências

Motor determinístico de preferências com sinais de interação, decaimento por recência e precedência de escolhas explícitas. Consulte `docs/architecture/HOME-PREFERENCE-LEARNING-STEP-49.md` para escopo e limitações.
