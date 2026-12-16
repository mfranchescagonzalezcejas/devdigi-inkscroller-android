package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import dev.devdigi.inkscroller.R

val InkFontFamily = FontFamily(
    Font(R.font.plus_jakarta_sans_regular, FontWeight.Normal),
    Font(R.font.plus_jakarta_sans_medium, FontWeight.Medium),
    Font(R.font.plus_jakarta_sans_semibold, FontWeight.SemiBold),
    Font(R.font.plus_jakarta_sans_bold, FontWeight.Bold),
)

private fun inkText(size: Int, weight: FontWeight, lineHeightMultiplier: Float) = TextStyle(
    fontFamily = InkFontFamily,
    fontSize = size.sp,
    fontWeight = weight,
    lineHeight = (size * lineHeightMultiplier).sp,
)

object InkTextStyles {
    val display = inkText(32, FontWeight.Bold, 1.2f)
    val displayMedium = inkText(28, FontWeight.Bold, 1.2f)
    val displaySmall = inkText(24, FontWeight.Bold, 1.25f)
    val headlineLarge = inkText(28, FontWeight.Bold, 1.25f)
    val headlineMedium = inkText(24, FontWeight.Bold, 1.3f)
    val headlineSmall = inkText(20, FontWeight.Bold, 1.3f)
    val titleLarge = inkText(22, FontWeight.Bold, 1.3f)
    val titleMedium = inkText(18, FontWeight.SemiBold, 1.4f)
    val titleSmall = inkText(16, FontWeight.SemiBold, 1.4f)
    val body = inkText(14, FontWeight.Normal, 1.5f)
    val bodyLarge = inkText(16, FontWeight.Normal, 1.5f)
    val bodySmall = inkText(13, FontWeight.Normal, 1.5f)
    val label = inkText(11, FontWeight.Medium, 1.4f)
    val labelMedium = inkText(12, FontWeight.Medium, 1.4f)
    val compactLabel = inkText(10, FontWeight.Medium, 1.4f)
    val button = inkText(14, FontWeight.SemiBold, 1.4f)
}

val InkTypography = Typography(
    displayLarge = InkTextStyles.display,
    displayMedium = InkTextStyles.displayMedium,
    displaySmall = InkTextStyles.displaySmall,
    headlineLarge = InkTextStyles.headlineLarge,
    headlineMedium = InkTextStyles.headlineMedium,
    headlineSmall = InkTextStyles.headlineSmall,
    titleLarge = InkTextStyles.titleLarge,
    titleMedium = InkTextStyles.titleMedium,
    titleSmall = InkTextStyles.titleSmall,
    bodyLarge = InkTextStyles.bodyLarge,
    bodyMedium = InkTextStyles.body,
    bodySmall = InkTextStyles.bodySmall,
    labelLarge = InkTextStyles.button,
    labelMedium = InkTextStyles.labelMedium,
    labelSmall = InkTextStyles.label,
)
