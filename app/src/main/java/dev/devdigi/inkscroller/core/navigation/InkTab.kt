package dev.devdigi.inkscroller.core.navigation

import androidx.annotation.DrawableRes
import androidx.annotation.StringRes
import androidx.navigation.NavDestination
import androidx.navigation.NavDestination.Companion.hasRoute
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavHostController
import androidx.navigation.navOptions
import dev.devdigi.inkscroller.R

enum class InkTab(@StringRes val label: Int, @DrawableRes val icon: Int, val key: String) {
    Home(R.string.nav_home, R.drawable.ic_nav_home, "home"),
    Explore(R.string.nav_explore, R.drawable.ic_nav_explore, "explore"),
    Library(R.string.nav_library, R.drawable.ic_nav_library, "library"),
    Profile(R.string.nav_profile, R.drawable.ic_nav_profile, "profile"),
}

internal fun NavDestination?.inkTab(): InkTab? = when {
    this?.hasRoute<InkRoute.Home>() == true -> InkTab.Home
    this?.hasRoute<InkRoute.Explore>() == true -> InkTab.Explore
    this?.hasRoute<InkRoute.Library>() == true -> InkTab.Library
    this?.hasRoute<InkRoute.Profile>() == true -> InkTab.Profile
    else -> null
}

internal fun NavHostController.selectInkTab(tab: InkTab) {
    // All four current destinations are roots. Reselection is a no-op at a root.
    // When child graphs are introduced, define reselection-to-root explicitly.
    if (currentDestination.inkTab() == tab) return
    val options = navOptions {
        popUpTo(graph.findStartDestination().id) { saveState = true }
        launchSingleTop = true
        restoreState = true
    }
    when (tab) {
        InkTab.Home -> navigate(InkRoute.Home, options)
        InkTab.Explore -> navigate(InkRoute.Explore, options)
        InkTab.Library -> navigate(InkRoute.Library, options)
        InkTab.Profile -> navigate(InkRoute.Profile, options)
    }
}
