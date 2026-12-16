package dev.devdigi.inkscroller.core.designsystem.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.InkDimensions
import dev.devdigi.inkscroller.core.designsystem.InkSpacing

/** Non-interactive content container. Interactive cards need a separate explicit contract. */
@Composable
fun InkCard(
    modifier: Modifier = Modifier,
    color: Color = MaterialTheme.colorScheme.surfaceContainerHigh,
    content: @Composable ColumnScope.() -> Unit,
) {
    InkSurface(modifier = modifier, color = color, shape = MaterialTheme.shapes.medium) {
        Column(
            modifier = Modifier.padding(InkDimensions.cardPadding.dp),
            verticalArrangement = Arrangement.spacedBy(InkSpacing.sm.dp),
            content = content,
        )
    }
}
