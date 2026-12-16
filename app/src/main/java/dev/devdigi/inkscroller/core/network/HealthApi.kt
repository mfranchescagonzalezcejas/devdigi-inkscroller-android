package dev.devdigi.inkscroller.core.network

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import retrofit2.Response
import retrofit2.http.GET

@Serializable
internal data class PingDto(val ok: Boolean)

@Serializable
internal data class ReadyDto(val ready: Boolean, val database: String)

internal interface HealthApi {
    @GET("ping") suspend fun ping(): Response<PingDto>
    @GET("ready") suspend fun ready(): Response<ReadyDto>
}

internal class HealthClient(private val api: HealthApi, private val json: Json) {
    suspend fun ping(): NetworkResult<PingDto> = networkRequest(json) { api.ping() }
    suspend fun ready(): NetworkResult<ReadyDto> = networkRequest(json) { api.ready() }
}
