package dev.devdigi.inkscroller.core.network

import java.io.IOException
import java.io.InterruptedIOException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import retrofit2.Response

internal enum class HttpErrorKind {
    Unauthorized, EmailNotVerified, Forbidden, NotFound, Conflict,
    InvalidRequest, RateLimited, Server, Other,
}

internal sealed interface NetworkResult<out T> {
    data class Success<T>(val value: T) : NetworkResult<T>
    data class HttpFailure(val status: Int, val kind: HttpErrorKind) : NetworkResult<Nothing>
    data object Timeout : NetworkResult<Nothing>
    data object Transport : NetworkResult<Nothing>
    data object InvalidResponse : NetworkResult<Nothing>
}

private fun classify(status: Int, code: String?): HttpErrorKind = when {
    status == 401 -> HttpErrorKind.Unauthorized
    status == 403 && code == "email_not_verified" -> HttpErrorKind.EmailNotVerified
    status == 403 -> HttpErrorKind.Forbidden
    status == 404 -> HttpErrorKind.NotFound
    status == 409 -> HttpErrorKind.Conflict
    status == 400 || status == 422 -> HttpErrorKind.InvalidRequest
    status == 429 || (status == 503 && code == "rate_limited") -> HttpErrorKind.RateLimited
    status in 500..599 -> HttpErrorKind.Server
    else -> HttpErrorKind.Other
}

// Retrofit buffers error responses. Limit additional parsing, not transport allocation.
// Do not return or log raw detail fields, which may contain arbitrary server text.
private fun errorCode(response: Response<*>, json: Json): String? = try {
    response.errorBody()?.use { body ->
        val source = body.source()
        if (source.request(8193L)) null
        else {
            val obj = json.parseToJsonElement(source.readUtf8()) as? JsonObject
            (obj?.get("error") as? JsonPrimitive)?.content
        }
    }
} catch (_: SerializationException) {
    null
} catch (_: IOException) {
    null
}

/** For endpoints requiring a non-null JSON body. 204 commands get a separate contract later. */
internal suspend fun <T : Any> networkRequest(
    json: Json,
    request: suspend () -> Response<T>,
): NetworkResult<T> = try {
    val response = request()
    currentCoroutineContext().ensureActive()
    if (response.isSuccessful) {
        response.body()?.let { NetworkResult.Success(it) } ?: NetworkResult.InvalidResponse
    } else {
        NetworkResult.HttpFailure(response.code(), classify(response.code(), errorCode(response, json)))
    }
} catch (e: CancellationException) {
    throw e
} catch (_: SerializationException) {
    currentCoroutineContext().ensureActive()
    NetworkResult.InvalidResponse
} catch (_: InterruptedIOException) {
    currentCoroutineContext().ensureActive()
    NetworkResult.Timeout
} catch (_: IOException) {
    currentCoroutineContext().ensureActive()
    NetworkResult.Transport
}
