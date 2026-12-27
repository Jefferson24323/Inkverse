// Adaptado do AniZen (https://github.com/salmanbappi/AniZen), Apache 2.0.
package exh.source

/**
 * INKVERSE: substituto minimo do DelegatedHttpSource do AniZen/SY.
 * No AnimeHttpSource o delegate so e guardado via bindDelegate e nunca
 * lido; manter a classe preserva a assinatura publica da API sem trazer
 * a arvore EXH inteira.
 */
open class DelegatedHttpSource
