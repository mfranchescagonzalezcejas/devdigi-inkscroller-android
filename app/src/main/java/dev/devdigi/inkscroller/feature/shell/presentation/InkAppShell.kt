package dev.devdigi.inkscroller.feature.shell.presentation

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.RectangleShape
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.R
import dev.devdigi.inkscroller.core.designsystem.InkDimensions
import dev.devdigi.inkscroller.core.designsystem.InkSpacing
import dev.devdigi.inkscroller.core.designsystem.components.InkSurface
import dev.devdigi.inkscroller.core.designsystem.inkSemanticColors
import dev.devdigi.inkscroller.core.navigation.InkTab

/** First shell candidate. Navigation state is owned by the caller, not by the chrome. */
@Composable
internal fun InkAppShell(
    selectedTab: InkTab,
    onTabSelected: (InkTab) -> Unit,
    content: @Composable () -> Unit,
) {
    val colors = MaterialTheme.inkSemanticColors
    InkSurface(Modifier.fillMaxSize(), color = colors.stage, shape = RectangleShape) {
        BoxWithConstraints(Modifier.fillMaxSize().safeDrawingPadding()) {
            // Measure available space after safe insets. Keep one content host in either layout.
            val rail = maxWidth >= 600.dp && maxHeight >= 240.dp
            Row(Modifier.fillMaxSize()) {
                if (rail) {
                    InkSurface(
                        modifier = Modifier.fillMaxHeight().padding(InkSpacing.lg.dp).width(104.dp),
                        color = colors.floating,
                        shape = RoundedCornerShape(InkDimensions.floatingRadius.dp),
                    ) {
                        Column(
                            Modifier.fillMaxSize().verticalScroll(rememberScrollState())
                                .padding(InkSpacing.xs.dp).selectableGroup(),
                            verticalArrangement = Arrangement.Center,
                        ) {
                            InkTab.entries.forEach { tab ->
                                InkNavItem(tab, tab == selectedTab, { onTabSelected(tab) }, Modifier.fillMaxWidth())
                            }
                        }
                    }
                }
                Column(Modifier.weight(1f).fillMaxHeight()) {
                    Text(
                        stringResource(R.string.app_name),
                        Modifier.padding(horizontal = InkSpacing.lg.dp, vertical = InkSpacing.sm.dp),
                        style = MaterialTheme.typography.titleLarge,
                        color = colors.primaryText,
                    )
                    Box(Modifier.weight(1f).fillMaxWidth()) { content() }
                    if (!rail) {
                        InkSurface(
                            Modifier.fillMaxWidth().padding(horizontal = InkDimensions.bottomBarMargin.dp)
                                .padding(bottom = InkSpacing.md.dp),
                            color = colors.floating,
                            shape = RoundedCornerShape(InkDimensions.floatingRadius.dp),
                        ) {
                            Row(Modifier.fillMaxWidth().padding(InkSpacing.xs.dp).selectableGroup()) {
                                InkTab.entries.forEach { tab ->
                                    InkNavItem(tab, tab == selectedTab, { onTabSelected(tab) }, Modifier.weight(1f))
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun InkNavItem(tab: InkTab, selected: Boolean, onClick: () -> Unit, modifier: Modifier) {
    val colors = MaterialTheme.inkSemanticColors
    val tint = if (selected) colors.primaryActionForeground else colors.secondaryText
    Column(
        modifier = modifier.heightIn(min = InkDimensions.minimumTouchTarget.dp)
            .testTag("ink-tab-${tab.key}")
            .selectable(selected = selected, onClick = onClick, role = Role.Tab)
            .padding(horizontal = InkSpacing.xs.dp, vertical = InkSpacing.sm.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(InkSpacing.xs.dp, Alignment.CenterVertically),
    ) {
        Icon(painterResource(tab.icon), contentDescription = null, modifier = Modifier.size(24.dp), tint = tint)
        Text(
            stringResource(tab.label),
            style = MaterialTheme.typography.labelMedium,
            fontWeight = if (selected) FontWeight.Bold else FontWeight.Medium,
            color = tint,
            textAlign = TextAlign.Center,
        )
    }
}
