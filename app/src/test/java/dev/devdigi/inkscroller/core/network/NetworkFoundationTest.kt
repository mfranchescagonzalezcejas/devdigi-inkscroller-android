package dev.devdigi.inkscroller.core.network

import java.net.InetAddress
import java.net.Proxy
import java.io.IOException
import java.net.SocketTimeoutException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runBlocking
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import org.junit.Assert.*
import org.junit.Test
import org.koin.dsl.koinApplication

class NetworkFoundationTest {
    @Test fun endpointRequiresExplicitHttpsOrigin() {
        assertEquals("https://example.invalid/", ApiEndpoint.parse("https://example.invalid").url.toString())
        listOf("", "http://example.invalid/", "http://127.0.0.1/", "https://u:p@example.invalid/",
            "https://example.invalid/a", "https://example.invalid/?q=1", "https://example.invalid/#x").forEach {
            try {
                ApiEndpoint.parse(it)
                fail("Invalid endpoint accepted")
            } catch (_: IllegalArgumentException) { }
        }
    }

    @Test fun clientHasBoundedPolicy() {
        val c = networkClient()
        assertEquals(10_000, c.connectTimeoutMillis)
        assertEquals(20_000, c.readTimeoutMillis)
        assertEquals(20_000, c.writeTimeoutMillis)
        assertEquals(25_000, c.callTimeoutMillis)
        assertFalse(c.followRedirects)
        assertFalse(c.followSslRedirects)
        assertFalse(c.retryOnConnectionFailure)
    }

    @Test fun koinGraphResolvesLazily() {
        val app = koinApplication { modules(networkModule("https://example.invalid/")) }
        try {
            assertSame(app.koin.get<HealthClient>(), app.koin.get<HealthClient>())
        } finally { app.close() }
    }

    @Test fun unconfiguredGraphCanStartWithoutRequest() {
        val app = koinApplication { modules(networkModule("")) }
        try {
            assertNotNull(app.koin.get<okhttp3.OkHttpClient>())
            try {
                app.koin.get<HealthClient>()
                fail("Missing endpoint must not resolve")
            } catch (e: org.koin.core.error.InstanceCreationException) {
                assertNotNull(e.cause)
            }
        } finally { app.close() }
    }

    private fun withServer(block: suspend (MockWebServer, HealthClient) -> Unit) {
        MockWebServer().use { server ->
            server.start(InetAddress.getByName("127.0.0.1"), 0)
            val json = networkJson()
            val client = networkClient().newBuilder().proxy(Proxy.NO_PROXY).build()
            val retrofit = networkRetrofit(ApiEndpoint.loopbackFixture("http://127.0.0.1:${server.port}/"), client, json)
            runBlocking { block(server, HealthClient(retrofit.create(HealthApi::class.java), json)) }
        }
    }

    private fun MockWebServer.reply(status: Int, json: String) {
        enqueue(MockResponse.Builder().code(status).addHeader("Content-Type", "application/json").body(json).build())
    }

    @Test(timeout = 15_000) fun healthContractsDecodeAndIgnoreUnknownFields() = withServer { server, api ->
        server.reply(200, """{"ok":true,"future":"ignored"}""")
        server.reply(200, """{"ready":true,"database":"ok"}""")
        assertEquals(NetworkResult.Success(PingDto(true)), api.ping())
        assertEquals(NetworkResult.Success(ReadyDto(true, "ok")), api.ready())
        val pingRequest = server.takeRequest()
        val readyRequest = server.takeRequest()
        assertEquals("/ping", pingRequest.url.encodedPath)
        assertEquals("/ready", readyRequest.url.encodedPath)
        assertNull(pingRequest.headers["Authorization"])
        assertNull(readyRequest.headers["Authorization"])
    }

    @Test(timeout = 15_000) fun backendErrorsKeepStatusAndSafeClassification() = withServer { server, api ->
        val cases = listOf(
            Triple(401, """{"error":"auth_error","detail":"private"}""", HttpErrorKind.Unauthorized),
            Triple(403, """{"error":"email_not_verified"}""", HttpErrorKind.EmailNotVerified),
            Triple(403, """{"detail":"Forbidden"}""", HttpErrorKind.Forbidden),
            Triple(404, """{"error":"not_found"}""", HttpErrorKind.NotFound),
            Triple(409, """{"error":"profile_conflict"}""", HttpErrorKind.Conflict),
            Triple(422, """{"detail":[{"msg":"invalid"}]}""", HttpErrorKind.InvalidRequest),
            Triple(429, "{}", HttpErrorKind.RateLimited),
            Triple(503, """{"error":"rate_limited"}""", HttpErrorKind.RateLimited),
            Triple(503, """{"ready":false,"database":"timeout"}""", HttpErrorKind.Server),
            Triple(504, """{"detail":"Gateway Timeout"}""", HttpErrorKind.Server),
            Triple(502, "<html>bad gateway</html>", HttpErrorKind.Server),
        )
        for ((status, body, kind) in cases) {
            server.reply(status, body)
            assertEquals(NetworkResult.HttpFailure(status, kind), api.ping())
        }
    }

    @Test(timeout = 15_000) fun invalidJsonAndMissingBodyAreNotSuccess() = withServer { server, api ->
        server.reply(200, "{}")
        assertEquals(NetworkResult.InvalidResponse, api.ping())
        server.reply(204, "")
        assertEquals(NetworkResult.InvalidResponse, api.ping())
    }

    @Test(timeout = 15_000) fun redirectIsNotFollowed() = withServer { server, api ->
        server.enqueue(MockResponse.Builder().code(302).addHeader("Location", "/another").build())
        server.reply(200, """{"ok":true}""")
        assertEquals(NetworkResult.HttpFailure(302, HttpErrorKind.Other), api.ping())
        assertEquals(1, server.requestCount)
    }

    @Test fun cancellationPropagates() = runBlocking {
        val expected = CancellationException("test")
        try {
            networkRequest<PingDto>(networkJson()) { throw expected }
            fail("Cancellation was swallowed")
        } catch (actual: CancellationException) {
            assertSame(expected, actual)
        }
    }

    @Test fun transportAndTimeoutAreDifferent() = runBlocking {
        assertEquals(NetworkResult.Timeout, networkRequest<PingDto>(networkJson()) { throw SocketTimeoutException() })
        assertEquals(NetworkResult.Transport, networkRequest<PingDto>(networkJson()) { throw IOException() })
    }
}
