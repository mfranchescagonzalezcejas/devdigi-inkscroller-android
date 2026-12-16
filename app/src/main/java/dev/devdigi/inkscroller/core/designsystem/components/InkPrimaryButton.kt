package dev.devdigi.inkscroller.core.designsystem.components

import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.InkDimensions
import dev.devdigi.inkscroller.core.designsystem.inkSemanticColors

/** Text action. Supply the actual opaque surrounding surface for boundary contrast. */
@Composable
fun InkPrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    surroundingColor: Color = MaterialTheme.inkSemanticColors.stage,
) {
    val semantic = MaterialTheme.inkSemanticColors
    val interactions = remember { MutableInteractionSource() }
    val focused = interactions.collectIsFocusedAsState().value
    val pressed = interactions.collectIsPressedAsState().value
    val boundary = if (enabled) {
        buttonBoundary(
            semantic.brandActionFill,
            surroundingColor,
            semantic.interactiveBoundary,
            semantic.functionalOutline,
        )
    } else null

    Button(
        onClick = onClick,
        modifier = modifier
            .heightIn(min = InkDimensions.minimumTouchTarget.dp)
            .inkFocusRing(enabled && focused, semantic.focusIndicator),
        enabled = enabled,
        interactionSource = interactions,
        border = boundary,
        colors = ButtonDefaults.buttonColors(
            containerColor = semantic.brandActionFill,
            contentColor = semantic.brandActionContent,
            disabledContainerColor = semantic.disabledContainer,
            disabledContentColor = semantic.disabledContent,
        ),
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.labelLarge,
            color = when {
                !enabled -> semantic.disabledContent
                pressed -> semantic.brandActionPressedContent
                else -> semantic.brandActionContent
            },
        )
    }
}
