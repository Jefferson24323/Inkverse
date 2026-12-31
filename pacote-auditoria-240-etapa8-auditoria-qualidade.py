#!/usr/bin/env python3
"""INKVERSE pacote 240 - Etapa 8: auditoria e qualidade.

Primeira fatia da Etapa 8 (integracao, qualidade e
preparacao para lancamento), a partir dos documentos
enviados pelo Jefferson em 2026-12-31. O zip so traz
especificacao e prompt, nenhum codigo.

Esta fatia registra a auditoria objetiva das etapas
anteriores sem presumir implementacao nem teste, e um
checklist QA/release executavel. Nao introduz
funcionalidade nova, nao publica nada, nao mexe em
assinatura, banco, IDs, extensoes, leitor, player ou
navegacao. Conta por ultimo; Etapa 6 dispensada.
Sem NOVIDADES: nada muda pra quem instala.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

AUDITORIA = """# Etapa 8 — Auditoria do estado real (pacote 240)

Data: 2026-12-31. Base: documentos da Etapa 8 enviados
pelo Jefferson, roteiro interno de pacotes e estado do
repositorio apos o pacote 239 aplicado. Classificacao
honesta: aplicar pacote nao e compilar, e compilar nao
e testar no aparelho. Nada aqui afirma teste que nao
aconteceu.

## Etapas anteriores

| Etapa | Estado real | Evidencia / limite |
|---|---|---|
| 1 Premium/navegacao | Implementada; validacao no aparelho pendente | Identidade, layouts, reduzir animacoes e
skeleton entraram; prints de todas as telas ainda nao confirmam tudo. |
| 2 Conta/sincronizacao | Parcial/bloqueada por decisao | So fundacao local e decisao de backend; Jefferson decidiu
deixar a conta por ultimo. Sem login, tabelas ou sync reais. |
| 3 Inkverse AI | Bloqueada | Documento registrado; sem Etapa 2 concluida e sem gateway aprovado, nenhuma chamada real
ou tela falsa. |
| 4 Comunidade | Bloqueada | Documento registrado; depende de conta, backend, autorizacao, privacidade e moderacao.
Nenhum recurso social no app. |
| 5 Play + Extensoes | Implementada; compilacao/aparelho pendentes | Compatibilidade generica
filme/serie/anime/dorama, central de extensoes, busca por categoria, selos e listas locais (226-230). Sem fonte
embutida nem scraping. |
| 6 | Dispensada | Decisao expressa do Jefferson: nao implementar. |
| 7 Personalizacao | Implementada; aparelho pendente | Perfil local, Home configuravel, preferencias de conteudo,
visual fino, recomendacoes controladas e menu inferior (231-236). Sync so com a Etapa 2. |

## Correcoes recentes que afetam o lancamento

- 237 corrigiu o erro de compilacao do Montar vindo do
  pacote 233; o compilador para no primeiro modulo,
  entao erro escondido atras so aparece no Montar novo.
- 238 colocou o numero na sequencia do Jefferson:
  codigo em 0.6.5 com versionCode subindo, instalando
  por cima da 6.1.4 sem desinstalar.
- 239 fez o preto absoluto valer em qualquer layout;
  confirmacao visual depende de print no aparelho.

## Bloqueios e pendencias conhecidos

1. Compilacao real: Gradle nao baixa no ambiente de
   trabalho; a prova e Aplicar pacote verde + Montar
   INKVERSE verde no GitHub do Jefferson.
2. Aparelho: prints/testes das levas 209-239 ainda
   pendentes, incluindo Etapa 5, Etapa 7, preto
   absoluto e numero 0.6.5 instalado por cima.
3. Conta por ultimo bloqueia, por desenho, sync,
   Etapa 3 (IA) e Etapa 4 (Comunidade).
4. Revisar `app/google-services.json` (projeto
   `mihonapp`) antes de publicar builds proprios:
   decisao do Jefferson pendente, nenhuma credencial
   trocada e nenhum valor copiado para este documento.
5. Politica de privacidade ainda e a do Mihon, ate o
   INKVERSE ter a propria.
6. Legendas da internet dependem da chave propria do
   Jefferson no aparelho; trackers dependem dos logins
   e vinculos manuais dele.
7. Miyomi em revisao e convite do Discord pendentes;
   nada foi publicado em loja nem sera sem autorizacao
   explicita dele.

## Fila da Etapa 8

1. Auditoria e checklist (este pacote).
2. Rodada de compilacao: Montar verde ou correcao do
   primeiro erro real, sem empilhar pacote sem verde.
3. Validacao no aparelho pelo checklist QA, com
   backup manual antes e instalacao por cima.
4. Seguranca/privacidade: permissoes, componentes
   exportados, deep links, logs e segredos versionados
   (sem copiar valores), decisao do google-services.
5. Acessibilidade e compatibilidade: fonte ampliada,
   contraste, TalkBack, alvos de toque, telas
   pequenas/grandes e tablet.
6. Desempenho medido antes de otimizar: abertura,
   listas com a biblioteca real, memoria e rede, com
   metodo e ambiente registrados.
7. Release: nome, icone, applicationId `app.inkverse`,
   versao, assinatura existente dele e notas reais.
   Publicacao so com autorizacao explicita.

## Criterio de prontidao

O INKVERSE nao deve ser declarado pronto para
lancamento enquanto compilacao, aparelho, privacidade
e google-services nao forem resolvidos ou aceitos
expressamente pelo Jefferson.
"""

CHECKLIST = """# INKVERSE — Checklist QA e release (Etapa 8)

Uso: rodar nesta ordem, marcando so o que foi visto de
verdade. Vermelho em qualquer passo para a rodada e o
log/print volta antes de pacote novo.

## Antes

- [ ] Aplicar pacote verde e raiz sem pacote pendente.
- [ ] Backup manual com Mangas e Animes ligados.
- [ ] Montar INKVERSE com versao e novidades vazios.
- [ ] Instalar por cima, sem desinstalar; biblioteca,
      historico e progresso continuam la.
- [ ] Versao mostrada segue a sequencia 0.6.x.

## Fluxos principais

- [ ] Inicio abre igual ao aprovado, sem repetido no
      Para voce e com banner da leitura atual.
- [ ] Biblioteca de mangas e animes abre com a
      biblioteca real, busca, filtros e continuar.
- [ ] Leitor abre capitulo, retoma pagina e marca lido.
- [ ] Player toca episodio com imagem e legenda,
      retoma posicao, termina marcando assistido e
      Pular abertura aparece na janela certa.
- [ ] Navegar Mangas/Animes, extensoes, WebView e
      busca global/unificada respondem sem travar.
- [ ] Historico Mangas/Animes/Tudo e Atualizacoes.
- [ ] Mais: Minhas listas, perfil editavel e
      Estatisticas sem tempo absurdo.
- [ ] Aparencia: layouts, preto absoluto em layout de
      streaming, Home/menu configuraveis, densidade e
      tamanho de texto, restaurar padrao.
- [ ] Modo anonimo nao grava historico/progresso.
- [ ] Offline: baixado abre; sem rede, erro e claro e
      nao derruba o app.
- [ ] Restaurar backup de teste sem duplicar nem
      regredir assistido/posicao.

## Qualidade

- [ ] Fonte ampliada e densidade alta sem corte grave.
- [ ] TalkBack le os controles principais com nome.
- [ ] Contraste legivel no tema claro, escuro e preto
      absoluto.
- [ ] Tablet/paisagem sem rolagem aninhada nem crash.
- [ ] Abertura e listas fluidas com a biblioteca real;
      anotar aparelho, versao e o que foi medido.

## Release

- [ ] Nome INKVERSE, icone dele, `app.inkverse`.
- [ ] versionName/versionCode sobem na sequencia dele.
- [ ] Assinatura e a existente do Jefferson; nenhuma
      chave criada, alterada ou exposta.
- [ ] Notas de versao em portugues e ingles, so com
      mudanca real pra quem instala.
- [ ] google-services e privacidade decididos.
- [ ] Publicar somente com autorizacao explicita dele.
"""

SECAO_CHANGELOG = """
## INKVERSE pacote 240

Etapa 8, primeira fatia: auditoria objetiva das etapas
anteriores e checklist QA/release, a partir dos
documentos enviados pelo Jefferson em 2026-12-31 (o zip
so traz especificacao e prompt). Classificacao sem
presumir: Etapa 1 implementada com aparelho pendente;
Etapa 2 so fundacao, conta por ultimo por decisao dele;
Etapas 3 e 4 bloqueadas atras da conta; Etapa 5 Play e
Etapa 7 personalizacao implementadas com compilacao e
aparelho pendentes; Etapa 6 dispensada e nao
implementada. Bloqueios registrados: Gradle nao baixa
no ambiente de trabalho, validacao real e Aplicar
pacote verde + Montar + aparelho; revisao do
google-services do projeto mihonapp e politica de
privacidade propria pendentes de decisao dele. Fila da
Etapa 8 registrada no documento de auditoria. Sem
funcionalidade nova, sem publicar nada, sem mexer em
assinatura, banco, IDs ou navegacao. Sem NOVIDADES:
nada muda pra quem instala.
"""

ARQUIVOS_NOVOS = {
    "docs/architecture/ETAPA-8-AUDITORIA-240.md": AUDITORIA,
    "docs/QA-RELEASE-CHECKLIST.md": CHECKLIST,
}


def main():
    changelog = (RAIZ / "CHANGELOG.md").read_text(
        encoding="utf-8"
    )
    if "## INKVERSE pacote 239" not in changelog:
        print(
            "Pacote 240 aguardando: o pacote 239 ainda nao "
            "aplicou. Nada foi escrito."
        )
        return 1

    # Pre-valida tudo antes de escrever qualquer arquivo.
    pendentes = {}
    for caminho, conteudo in ARQUIVOS_NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 240 abortado: arquivo existente "
                    "diferente em " + caminho
                )
                return 1
        else:
            pendentes[caminho] = conteudo

    if "## INKVERSE pacote 240" not in changelog:
        pendentes["CHANGELOG.md"] = (
            changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, conteudo in pendentes.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8")
    print(
        "Pacote 240 aplicado: Etapa 8 auditoria e "
        "checklist QA/release; conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
