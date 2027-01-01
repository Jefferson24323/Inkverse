<!-- Novidades pendentes da proxima release.
     Cada pacote anota aqui, em linguagem simples pra quem
     instala, o que tem de novo e o que melhorou, em
     portugues e ingles. Ao montar o APK com o campo
     "novidades" vazio, o Montar usa este arquivo sozinho
     e limpa a lista depois de publicar a release. -->











<!-- ate-pacote: 236 -->

## Português

- Pular no episodio nao trava mais o player:
  a posicao anda na hora, aparece carregando
  se o ponto novo demorar, e se ele nao
  carregar o episodio volta pra onde estava,
  com aviso, em vez de congelar.

- Algumas fontes ficavam carregando
  infinitamente. Agora todo carregamento de
  fonte tem prazo: se a fonte nao responder,
  aparece o aviso de que demorou demais, com
  tentar de novo, em vez de girar sem parar.

- A tela da conta agora aceita a chave
  Publishable nova do Supabase, a que começa
  com sb_publishable_, além da anon antiga.
  Se o OK ficar cinza, a tela diz o motivo, e
  a chave Secret continua recusada.

## English

- Skipping in the episode no longer freezes
  the player: the position moves right away,
  loading shows if the new point takes a
  while, and if it does not load the episode
  returns to where it was, with a notice,
  instead of freezing.

- Some sources kept loading forever. Now
  every source load has a deadline: if the
  source does not answer, you get the took-too-
  long message with try again, instead of
  spinning forever.

- The account screen now accepts the new
  Supabase Publishable key, the one starting
  with sb_publishable_, besides the old anon
  key. If OK stays grey, the screen says why,
  and the Secret key is still refused.
