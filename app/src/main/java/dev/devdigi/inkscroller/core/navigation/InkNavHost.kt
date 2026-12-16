package dev.devdigi.inkscroller.core.navigation

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import dev.devdigi.inkscroller.feature.shell.presentation.InkPlaceholderScreen

@Composable
internal fun InkNavHost(controller: NavHostController, modifier: Modifier = Modifier) {
    NavHost(navController = controller, startDestination = InkRoute.Home, modifier = modifier) {
        composable<InkRoute.Home> { InkPlaceholderScreen(InkTab.Home) }
        composable<InkRoute.Explore> { InkPlaceholderScreen(InkTab.Explore) }
        composable<InkRoute.Library> { InkPlaceholderScreen(InkTab.Library) }
        composable<InkRoute.Profile> { InkPlaceholderScreen(InkTab.Profile) }
    }
}
