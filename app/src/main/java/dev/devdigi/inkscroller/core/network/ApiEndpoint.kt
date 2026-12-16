package dev.devdigi.inkscroller.core.network

import okhttp3.HttpUrl
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull

/** Explicit root origin for API v1.0.1. No cross-environment fallback. */
internal class ApiEndpoint private constructor(val url: HttpUrl) {
    companion object {
        fun parse(raw: String): ApiEndpoint = parseInternal(raw, false)

        // Only JVM fixtures may opt in to cleartext loopback; never used by app DI.
        internal fun loopbackFixture(raw: String): ApiEndpoint = parseInternal(raw, true)

        private fun parseInternal(raw: String, loopback: Boolean): ApiEndpoint {
            val url = raw.trim().toHttpUrlOrNull()
                ?: throw IllegalArgumentException("API endpoint is missing or invalid")
            require(url.username.isEmpty() && url.password.isEmpty() &&
                url.query == null && url.fragment == null && url.encodedPath == "/") {
                "API endpoint must be a root origin without credentials, query or fragment"
            }
            require(if (loopback) url.host in setOf("127.0.0.1", "::1") else url.isHttps) {
                "API endpoint must use HTTPS (loopback fixtures are test-only)"
            }
            return ApiEndpoint(url)
        }
    }
}
