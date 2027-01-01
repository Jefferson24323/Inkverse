<!-- Novidades pendentes da proxima release.
     Cada pacote anota aqui, em linguagem simples pra quem
     instala, o que tem de novo e o que melhorou, em
     portugues e ingles. Ao montar o APK com o campo
     "novidades" vazio, o Montar usa este arquivo sozinho
     e limpa a lista depois de publicar a release. -->











<!-- ate-pacote: 236 -->

## Português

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
