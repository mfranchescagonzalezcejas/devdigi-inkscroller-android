package dev.devdigi.inkscroller.core.designsystem.components

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape

/** Non-interactive semantic surface; intentionally has no default decorative border. */
@Composable
fun InkSurface(
    modifier: Modifier = Modifier,
    color: Color = MaterialTheme.colorScheme.surface,
    shape: Shape = MaterialTheme.shapes.small,
    content: @Composable () -> Unit,
) {
    Surface(modifier = modifier, color = color, shape = shape, content = content)
}
