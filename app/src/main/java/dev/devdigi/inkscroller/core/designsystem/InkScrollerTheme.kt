package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.unit.dp

enum class InkThemeMode { Dark, Light }

private val LocalInkSemanticColors = staticCompositionLocalOf<InkSemanticColors> {
    error("InkSemanticColors is only available inside InkScrollerTheme")
}

val MaterialTheme.inkSemanticColors: InkSemanticColors
    @Composable get() = LocalInkSemanticColors.current

@Composable
fun InkScrollerTheme(
    mode: InkThemeMode = InkThemeMode.Dark,
    content: @Composable () -> Unit,
) {
    val palette = if (mode == InkThemeMode.Dark) DarkInkPalette else LightInkPalette
    CompositionLocalProvider(LocalInkSemanticColors provides palette.semantic) {
        MaterialTheme(
            colorScheme = palette.colorScheme,
            typography = InkTypography,
            shapes = Shapes(
                extraSmall = RoundedCornerShape(InkDimensions.coverRadius.dp),
                small = RoundedCornerShape(InkDimensions.buttonRadius.dp),
                medium = RoundedCornerShape(InkDimensions.cardRadius.dp),
                large = RoundedCornerShape(InkDimensions.heroRadius.dp),
                extraLarge = RoundedCornerShape(InkDimensions.floatingRadius.dp),
            ),
            content = content,
        )
    }
}
