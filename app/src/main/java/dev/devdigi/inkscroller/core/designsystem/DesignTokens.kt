package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.ui.graphics.Color

/** Source-derived InkScroller tokens. Values follow Flutter commit baa6e304. */
object InkColors {
    val void = Color(0xFF080F10)
    val stage = Color(0xFF0D1516)
    val glass = Color(0xFF111416)
    val card = Color(0xFF1A2122)
    val cardHigh = Color(0xFF242B2C)
    val cardHighest = Color(0xFF2F3637)
    val floating = Color(0xFF333A3C)
    val surfaceHighest = Color(0xFF181B1E)

    val voidLight = Color(0xFFF8FBFA)
    val stageLight = Color(0xFFDDEBE8)
    val glassLight = Color(0xFFCFE0DC)
    val cardLight = Color(0xFFFFFFFF)
    val cardHighLight = Color(0xFFC1D7D2)
    val outlineLight = Color(0xFF7F918E)

    // Owner-approved active Light palette; source-derived values above remain historical tokens.
    val activeLightVoid = Color(0xFFFAFAF8)
    val activeLightStage = Color(0xFFF5F6F4)
    val activeLightGlass = Color(0xFFEEF1EF)
    val activeLightCard = Color(0xFFFFFFFF)
    val activeLightCardHigh = Color(0xFFE8EDE9)
    val activeLightCardHighest = Color(0xFFDFE6E2)
    val activeLightFloating = Color(0xFFE3E9E5)
    val activeLightPrimaryText = Color(0xFF102324)
    val activeLightSecondaryText = Color(0xFF425254)
    val activeLightActionForeground = Color(0xFF087366)
    val activeLightPrimaryButtonFill = Color(0xFF279C91)
    val activeLightErrorForeground = Color(0xFFC02A38)
    val activeLightRatingForeground = Color(0xFF995400)
    val activeLightFunctionalOutline = Color(0xFF566C69)
    val activeLightDisabledContainer = Color(0xFFE5E9E6)
    val activeLightDisabledContent = Color(0xFF89948F)

    val primary = Color(0xFF80D5CB)
    val secondary = Color(0xFF4DDCC6)
    val accent = Color(0xFF5EEAD4)
    val primaryLight = Color(0xFF2FAFA3)
    val primaryDeepLight = Color(0xFF0F766E)
    val danger = Color(0xFFFF5A6A)
    val dangerLight = Color(0xFFD94A5B)
    val scoreGold = Color(0xFFFFC107)
    val editorialEmberGold = Color(0xFFF4C95D)
    val editorialEmberGoldLight = Color(0xFFC99A2E)

    val textPrimary = Color(0xFFE2E4E6)
    val textSecondary = Color(0xFF888D93)
    val darkTextSecondaryAccessible = Color(0xFFB0B7BD)
    val outline = Color(0xFF4A4F55)
    val outlineVariant = Color(0xFF3E4947)
    val textPrimaryLight = Color(0xFF061314)
    val textSecondaryLight = Color(0xFF5B6769)
    val lightTextSecondaryAccessible = Color(0xFF425254)

    // Functional foregrounds are separate from the brighter brand fills above.
    val darkErrorForeground = Color(0xFFFF8994)
    val darkFunctionalOutline = Color(0xFF899395)
    val lightActionForeground = Color(0xFF095B54)
    val lightErrorForeground = Color(0xFF8E2336)
    val lightScoreForeground = Color(0xFF735000)
    val lightFunctionalOutline = Color(0xFF566C69)
    val lightActionFillContent = Color(0xFF061314)

    // Historical implemented gradient endpoints are retained as source tokens.
    val legacyGradientStart = Color(0xFF0F766E)
    val legacyGradientEnd = Color(0xFF1E40AF)
    // DESIGN.md editorial brand gradient; neither definition implies button use.
    val brandGradientStart = Color(0xFF80D5CB)
    val brandGradientEnd = Color(0xFF5DA9E9)
    const val glassOpacity = 0.75f
}

/** Non-Material roles remain explicit rather than being overloaded into ColorScheme. */
data class InkSemanticColors(
    val void: Color,
    val stage: Color,
    val glass: Color,
    val cardHigh: Color,
    val cardHighest: Color,
    val floating: Color,
    val surfaceHighest: Color,
    val accent: Color,
    val scoreGoldFill: Color,
    val editorialGoldFill: Color,
    val decorativeOutlineVariant: Color,
    val decorativeMutedOutline: Color,
    val primaryText: Color,
    val secondaryText: Color,
    val primaryActionForeground: Color,
    val brandActionFill: Color,
    val brandActionContent: Color,
    val brandActionPressedContent: Color,
    val secondaryActionForeground: Color,
    val secondaryBrandFill: Color,
    val secondaryBrandContent: Color,
    val errorForeground: Color,
    val errorFillContent: Color,
    val errorBrandFill: Color,
    val errorBrandContent: Color,
    val scoreForeground: Color,
    val scoreFillContent: Color,
    val editorialGoldForeground: Color,
    val editorialGoldFillContent: Color,
    val functionalOutline: Color,
    val focusIndicator: Color,
    val successForeground: Color,
    val disabledContainer: Color,
    val disabledContent: Color,
    val interactiveBoundary: Color,
    val glassOpacity: Float = InkColors.glassOpacity,
)

data class InkPalette(val colorScheme: androidx.compose.material3.ColorScheme, val semantic: InkSemanticColors)

val DarkInkPalette = InkPalette(
    colorScheme = androidx.compose.material3.darkColorScheme(
        primary = InkColors.primary,
        onPrimary = InkColors.void,
        primaryContainer = InkColors.cardHigh,
        onPrimaryContainer = InkColors.textPrimary,
        inversePrimary = InkColors.lightActionForeground,
        secondary = InkColors.secondary,
        onSecondary = InkColors.void,
        secondaryContainer = InkColors.cardHigh,
        onSecondaryContainer = InkColors.textPrimary,
        tertiary = InkColors.scoreGold,
        onTertiary = InkColors.void,
        tertiaryContainer = InkColors.cardHigh,
        onTertiaryContainer = InkColors.scoreGold,
        error = InkColors.darkErrorForeground,
        onError = InkColors.void,
        errorContainer = InkColors.cardHigh,
        onErrorContainer = InkColors.darkErrorForeground,
        background = InkColors.stage,
        onBackground = InkColors.textPrimary,
        surface = InkColors.card,
        onSurface = InkColors.textPrimary,
        surfaceVariant = InkColors.glass,
        onSurfaceVariant = InkColors.darkTextSecondaryAccessible,
        surfaceTint = Color.Transparent,
        inverseSurface = InkColors.voidLight,
        inverseOnSurface = InkColors.textPrimaryLight,
        scrim = InkColors.void,
        surfaceBright = InkColors.floating,
        surfaceDim = InkColors.void,
        outline = InkColors.darkFunctionalOutline,
        outlineVariant = InkColors.darkFunctionalOutline,
        surfaceContainerLowest = InkColors.void,
        surfaceContainerLow = InkColors.glass,
        surfaceContainer = InkColors.card,
        surfaceContainerHigh = InkColors.cardHigh,
        surfaceContainerHighest = InkColors.cardHighest,
    ),
    semantic = InkSemanticColors(
        void = InkColors.void, stage = InkColors.stage, glass = InkColors.glass,
        cardHigh = InkColors.cardHigh, cardHighest = InkColors.cardHighest,
        floating = InkColors.floating, surfaceHighest = InkColors.surfaceHighest,
        accent = InkColors.accent, scoreGoldFill = InkColors.scoreGold,
        editorialGoldFill = InkColors.editorialEmberGold,
        decorativeOutlineVariant = InkColors.outlineVariant, decorativeMutedOutline = InkColors.outline,
        primaryText = InkColors.textPrimary,
        secondaryText = InkColors.darkTextSecondaryAccessible,
        primaryActionForeground = InkColors.primary,
        brandActionFill = InkColors.primary,
        brandActionContent = InkColors.void,
        brandActionPressedContent = InkColors.void,
        secondaryActionForeground = InkColors.secondary,
        secondaryBrandFill = InkColors.secondary,
        secondaryBrandContent = InkColors.void,
        errorForeground = InkColors.darkErrorForeground,
        errorFillContent = InkColors.void,
        errorBrandFill = InkColors.danger,
        errorBrandContent = InkColors.void,
        scoreForeground = InkColors.scoreGold,
        scoreFillContent = InkColors.void,
        editorialGoldForeground = InkColors.editorialEmberGold,
        editorialGoldFillContent = InkColors.void,
        functionalOutline = InkColors.darkFunctionalOutline,
        focusIndicator = InkColors.darkFunctionalOutline,
        successForeground = InkColors.primary,
        disabledContainer = InkColors.textPrimary.copy(alpha = 0.12f),
        disabledContent = InkColors.textPrimary.copy(alpha = 0.38f),
        interactiveBoundary = Color.Transparent,
    ),
)

val LightInkPalette = InkPalette(
    colorScheme = androidx.compose.material3.lightColorScheme(
        primary = InkColors.activeLightActionForeground,
        onPrimary = Color.White,
        primaryContainer = InkColors.activeLightCardHigh,
        onPrimaryContainer = InkColors.activeLightPrimaryText,
        inversePrimary = InkColors.primary,
        secondary = InkColors.activeLightActionForeground,
        onSecondary = Color.White,
        secondaryContainer = InkColors.activeLightCardHigh,
        onSecondaryContainer = InkColors.activeLightPrimaryText,
        tertiary = InkColors.activeLightRatingForeground,
        onTertiary = Color.White,
        tertiaryContainer = InkColors.activeLightCardHigh,
        onTertiaryContainer = InkColors.activeLightRatingForeground,
        error = InkColors.activeLightErrorForeground,
        onError = Color.White,
        errorContainer = InkColors.activeLightCardHigh,
        onErrorContainer = InkColors.activeLightErrorForeground,
        background = InkColors.activeLightStage,
        onBackground = InkColors.activeLightPrimaryText,
        surface = InkColors.activeLightCard,
        onSurface = InkColors.activeLightPrimaryText,
        surfaceVariant = InkColors.activeLightGlass,
        onSurfaceVariant = InkColors.lightTextSecondaryAccessible,
        surfaceTint = Color.Transparent,
        inverseSurface = InkColors.card,
        inverseOnSurface = InkColors.textPrimary,
        scrim = InkColors.void,
        surfaceBright = InkColors.activeLightCard,
        surfaceDim = InkColors.activeLightStage,
        outline = InkColors.activeLightFunctionalOutline,
        outlineVariant = InkColors.activeLightFunctionalOutline,
        surfaceContainerLowest = InkColors.activeLightVoid,
        surfaceContainerLow = InkColors.activeLightGlass,
        surfaceContainer = InkColors.activeLightCard,
        surfaceContainerHigh = InkColors.activeLightCardHigh,
        surfaceContainerHighest = InkColors.activeLightCardHighest,
    ),
    semantic = InkSemanticColors(
        void = InkColors.activeLightVoid, stage = InkColors.activeLightStage, glass = InkColors.activeLightGlass,
        cardHigh = InkColors.activeLightCardHigh, cardHighest = InkColors.activeLightCardHighest,
        floating = InkColors.activeLightFloating, surfaceHighest = InkColors.activeLightCardHighest,
        accent = InkColors.activeLightActionForeground, scoreGoldFill = InkColors.scoreGold,
        editorialGoldFill = InkColors.editorialEmberGoldLight,
        decorativeOutlineVariant = InkColors.outlineLight, decorativeMutedOutline = InkColors.outlineLight,
        primaryText = InkColors.activeLightPrimaryText,
        secondaryText = InkColors.activeLightSecondaryText,
        primaryActionForeground = InkColors.activeLightActionForeground,
        brandActionFill = InkColors.activeLightPrimaryButtonFill,
        brandActionContent = InkColors.activeLightPrimaryText,
        brandActionPressedContent = InkColors.textPrimaryLight,
        secondaryActionForeground = InkColors.activeLightActionForeground,
        secondaryBrandFill = InkColors.secondary,
        secondaryBrandContent = InkColors.activeLightPrimaryText,
        errorForeground = InkColors.activeLightErrorForeground,
        errorFillContent = Color.White,
        errorBrandFill = InkColors.activeLightErrorForeground,
        errorBrandContent = Color.White,
        scoreForeground = InkColors.activeLightRatingForeground,
        scoreFillContent = InkColors.activeLightPrimaryText,
        editorialGoldForeground = InkColors.lightScoreForeground,
        editorialGoldFillContent = InkColors.activeLightPrimaryText,
        functionalOutline = InkColors.activeLightFunctionalOutline,
        focusIndicator = InkColors.activeLightFunctionalOutline,
        successForeground = InkColors.activeLightActionForeground,
        disabledContainer = InkColors.activeLightDisabledContainer,
        disabledContent = InkColors.activeLightDisabledContent,
        interactiveBoundary = InkColors.activeLightPrimaryText,
    ),
)

object InkSpacing {
    const val xs = 4f
    const val sm = 8f
    const val md = 12f
    const val lg = 16f
    const val xl = 24f
    const val xxl = 32f
    const val xxxl = 48f
    const val editorial = 40f
}

object InkDimensions {
    const val minimumTouchTarget = 48f
    const val cardPadding = 16f
    const val cardRadius = 16f
    const val buttonRadius = 12f
    const val fieldRadius = 16f
    const val heroRadius = 20f
    const val floatingRadius = 28f
    const val coverRadius = 4f
    const val smallCoverWidth = 50f
    const val smallCoverHeight = 70f
    const val bottomBarHeightReference = 72f
    const val bottomBarMargin = 16f
}
