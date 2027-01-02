# INKVERSE Desktop (Windows)

Versão própria do INKVERSE pra Windows, pedida em
2027-01-02. O plano completo, com o limite das
extensões APK, a tecnologia escolhida e as fatias
W0 a W7, está em
`docs/architecture/INKVERSE-WINDOWS-PLANO-361.md`.

Esta pasta fica fora do `settings.gradle.kts` de
propósito: o build Android não enxerga nada daqui
e não pode regredir por causa dela. O build
próprio do desktop entra na fatia W1, junto do
passo a passo do workflow manual que gera o
programa Windows no GitHub.
