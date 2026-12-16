package dev.devdigi.inkscroller.core.network

import java.net.InetAddress
import java.net.Proxy
import java.util.concurrent.TimeUnit
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import retrofit2.Call
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import retrofit2.http.GET

class NetworkingCompatibilityTest {

    @Serializable
    data class ProbeResponse(
        val status: String,
    )

    interface ProbeApi {
        @GET("probe")
        fun probe(): Call<ProbeResponse>
    }

    @Test(timeout = 15_000)
    fun retrofitDeserializesResponseFromLocalServer() {
        MockWebServer().use { server ->
            server.start(InetAddress.getByName("127.0.0.1"), 0)

            server.enqueue(
                MockResponse.Builder()
                    .addHeader("Content-Type", "application/json")
                    .body("""{"status":"ok"}""")
                    .build(),
            )

            val client = OkHttpClient.Builder()
                .proxy(Proxy.NO_PROXY)
                .callTimeout(5, TimeUnit.SECONDS)
                .build()

            val api = Retrofit.Builder()
                .baseUrl("http://127.0.0.1:${server.port}/")
                .client(client)
                .addConverterFactory(
                    Json.asConverterFactory(
                        "application/json".toMediaType(),
                    ),
                )
                .build()
                .create(ProbeApi::class.java)

            val response = api.probe().execute()

            assertTrue(response.isSuccessful)
            assertEquals("ok", response.body()?.status)
        }
    }
}
