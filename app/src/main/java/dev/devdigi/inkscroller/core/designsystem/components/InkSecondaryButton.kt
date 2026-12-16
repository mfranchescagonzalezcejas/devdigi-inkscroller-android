package dev.devdigi.inkscroller.core.designsystem.components

import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.InkDimensions
import dev.devdigi.inkscroller.core.designsystem.inkSemanticColors

/** Labelled tonal action. Opt into a visible boundary when its shape is essential. */
@Composable
fun InkSecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    surroundingColor: Color = MaterialTheme.inkSemanticColors.stage,
    requireVisibleBoundary: Boolean = false,
) {
    val semantic = MaterialTheme.inkSemanticColors
    val interactions = remember { MutableInteractionSource() }
    val focused = interactions.collectIsFocusedAsState().value
    val boundary = if (enabled && requireVisibleBoundary) {
        buttonBoundary(
            MaterialTheme.colorScheme.secondaryContainer,
            surroundingColor,
            semantic.interactiveBoundary,
            semantic.functionalOutline,
        )
    } else null

    FilledTonalButton(
        onClick = onClick,
        modifier = modifier
            .heightIn(min = InkDimensions.minimumTouchTarget.dp)
            .inkFocusRing(enabled && focused, semantic.focusIndicator),
        enabled = enabled,
        interactionSource = interactions,
        border = boundary,
    ) {
        Text(text, style = MaterialTheme.typography.labelLarge)
    }
}
