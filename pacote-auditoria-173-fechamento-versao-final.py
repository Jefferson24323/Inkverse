#!/usr/bin/env python3
# INKVERSE pacote 173 - fechamento da versao final 6.0.
# Sem funcao nova: sobe a versao do app (5.4 -> 6.0,
# versionCode 82 -> 83) e fecha o CHANGELOG com a secao
# da versao final. Construido sobre o main com 11-172,
# sem desfazer nada. Nao toca em .github/workflows/: no
# Montar INKVERSE ele informa a versao 6.0 e cola o
# texto de novidades. Idempotente e de estado parcial:
# confere tudo antes de escrever; ancora ausente ou
# repetida aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

SECAO = """
## INKVERSE 6.0 — versão final

- Fecha a leva completa: anime inteiro no app (fontes de anime
  cadastradas por repositório, biblioteca, histórico, categorias,
  pastas, downloads offline com fila e limites, migração entre
  fontes, busca global e busca única mangá+anime, histórico único,
  monitoramento AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/Simkl,
  calendário, temporada, trailer, ordem pra assistir, personagens,
  sinopse traduzida e retrospectiva do ano), player MPV estilo
  Netflix com pular abertura inteligente, miniatura ao arrastar,
  Anime4K, Chromecast, gestos configuráveis, legenda de arquivo e
  legenda da internet pelo OpenSubtitles com a chave do dono,
  layouts do app inteiro pra escolher (INKVERSE, Netflix,
  Crunchyroll, Kototoro, Prime Video e Disney+), temas, opções de
  ícone, idioma seguindo o sistema, Início organizado com
  Descobrir conteúdo e Continuar lendo e assistindo, biblioteca de
  leitura com abas de formato e classificação, tela de boas-vindas
  pra instalação nova e layout pra tablet. Backup na nuvem,
  Android TV e abrir o mangá do ponto do anime ficam pra depois,
  a pedido do Jefferson.
"""

EDITS = [
    (
        "app/build.gradle.kts",
        '        versionCode = 82\n        versionName = "5.4"\n',
        '        versionCode = 83\n        versionName = "6.0"\n',
        1,
    ),
]


def main() -> int:
    # O pacote 172 precisa ter aplicado antes (os dois
    # rodam em ordem alfabetica na mesma rodada).
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("CHANGELOG.md nao encontrado; abortando.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 172" not in texto_changelog:
        print("Pacote 172 ainda nao aplicado; abortando sem escrever.")
        return 1

    # Confere tudo antes de escrever qualquer coisa.
    plano = []
    for caminho, antigo, novo, esperado in EDITS:
        arquivo = ROOT / caminho
        if not arquivo.exists():
            print("Arquivo nao encontrado: " + caminho)
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        if texto.count(novo) == esperado:
            plano.append((arquivo, texto, texto))
            continue
        if texto.count(antigo) != esperado:
            print("Ancora ausente ou repetida em " + caminho)
            return 1
        plano.append((arquivo, texto, texto.replace(antigo, novo)))

    if "## INKVERSE 6.0" in texto_changelog:
        if texto_changelog.count("## INKVERSE 6.0") != 1:
            print("Secao 6.0 repetida no CHANGELOG; abortando.")
            return 1
        plano.append((changelog, texto_changelog, texto_changelog))
    else:
        depois = texto_changelog.rstrip("\n") + "\n" + SECAO
        plano.append((changelog, texto_changelog, depois))

    mudou = 0
    for arquivo, antes, depois in plano:
        if antes != depois:
            arquivo.write_text(depois, encoding="utf-8")
            mudou += 1
            print("Atualizado: " + str(arquivo.relative_to(ROOT)))
        else:
            print("Ja aplicado: " + str(arquivo.relative_to(ROOT)))
    print("Pacote 173 concluido, %d arquivo(s) alterado(s)." % mudou)
    return 0


if __name__ == "__main__":
    sys.exit(main())
