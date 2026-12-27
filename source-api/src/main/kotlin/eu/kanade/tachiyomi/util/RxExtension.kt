// Adaptado do AniZen (https://github.com/salmanbappi/AniZen), Apache 2.0.
package eu.kanade.tachiyomi.util

import rx.Observable
import tachiyomi.core.common.util.lang.awaitSingle as awaitSingleCore

// INKVERSE: ponte Rx -> coroutines usada pela API de anime (adaptado do AniZen).
suspend fun <T> Observable<T>.awaitSingle(): T = awaitSingleCore()
