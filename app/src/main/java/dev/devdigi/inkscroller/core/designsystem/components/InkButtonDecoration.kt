package dev.devdigi.inkscroller.core.designsystem.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.unit.dp

internal fun contrastRatio(first: Color, second: Color): Float {
    val a = first.luminance()
    val b = second.luminance()
    return (maxOf(a, b) + 0.05f) / (minOf(a, b) + 0.05f)
}

// The caller supplies the actual opaque surface (composite translucent surfaces first).
internal fun buttonBoundary(
    fill: Color,
    surrounding: Color,
    preferred: Color,
    fallback: Color,
): BorderStroke? {
    if (contrastRatio(fill, surrounding) >= 3f) return null
    val color = if (preferred.alpha == 1f && contrastRatio(preferred, surrounding) >= 3f) {
        preferred
    } else {
        fallback
    }
    return BorderStroke(2.dp, color)
}

// Draw on the surrounding surface, not on the brand fill. The caller must leave
// at least 4dp of unclipped space around the button. Normal layout is unchanged.
internal fun Modifier.inkFocusRing(focused: Boolean, color: Color): Modifier =
    drawWithContent {
        drawContent()
        if (focused && size.width > 0f && size.height > 0f) {
            val gap = 3.dp.toPx()
            val stroke = 2.dp.toPx()
            drawRoundRect(
                color = color,
                topLeft = Offset(-gap, -gap),
                size = Size(size.width + gap * 2, size.height + gap * 2),
                cornerRadius = CornerRadius(size.height / 2 + gap),
                style = Stroke(stroke),
            )
        }
    }
