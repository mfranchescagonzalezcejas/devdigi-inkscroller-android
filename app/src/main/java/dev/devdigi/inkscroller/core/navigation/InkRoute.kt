package dev.devdigi.inkscroller.core.navigation

import kotlinx.serialization.Serializable

/** Internal navigation keys. External URI contracts and authentication are not enabled here. */
object InkRoute {
    @Serializable data object Home
    @Serializable data object Explore
    @Serializable data object Library
    @Serializable data object Profile
    @Serializable data object Login
    @Serializable data object Register
    @Serializable data object VerifyEmail
    @Serializable data object Settings
    @Serializable data object About
    @Serializable data class MangaDetail(val mangaId: String)
    @Serializable data class Reader(val mangaId: String, val chapterId: String)
}
