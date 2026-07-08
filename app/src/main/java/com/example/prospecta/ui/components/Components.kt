package com.example.prospecta.ui.components

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.animation.core.Animatable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.theme.*
import android.content.Context
import android.content.ContextWrapper
import androidx.compose.ui.platform.LocalContext
import com.example.prospecta.MainActivity
import kotlin.math.cos
import kotlin.math.sin

@Composable
fun GlassCard(
    modifier: Modifier = Modifier,
    cornerRadius: Dp = 16.dp,
    borderWidth: Dp = 1.dp,
    borderColor: Color = CardBorder,
    backgroundColor: Color = SurfaceDark.copy(alpha = 0.85f),
    content: @Composable BoxScope.() -> Unit
) {
    Box(
        modifier = modifier
            .clip(RoundedCornerShape(cornerRadius))
            .background(backgroundColor)
            .border(borderWidth, borderColor, RoundedCornerShape(cornerRadius))
    ) {
        content()
    }
}

@Composable
fun StatusBar(
    progress: Float, // 0f to 1f
    color: Color,
    modifier: Modifier = Modifier,
    height: Dp = 8.dp,
    backgroundColor: Color = ProgressBarBg
) {
    val animatedProgress = animateFloatAsState(
        targetValue = progress.coerceIn(0f, 1f),
        animationSpec = tween(durationMillis = 600),
        label = "progressAnimation"
    )

    Box(
        modifier = modifier
            .fillMaxWidth()
            .height(height)
            .clip(CircleShape)
            .background(backgroundColor)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth(animatedProgress.value)
                .fillMaxHeight()
                .clip(CircleShape)
                .background(color)
        )
    }
}

@Composable
fun CircularCompatChart(
    percentage: Int,
    modifier: Modifier = Modifier,
    size: Dp = 48.dp,
    strokeWidth: Dp = 4.dp
) {
    val progress = percentage.toFloat() / 100f
    val sweepAngle = progress * 360f

    val color = when {
        percentage >= 80 -> AccentYellow
        percentage >= 70 -> MutedGold
        else -> AccentRed
    }

    Box(
        modifier = modifier.size(size),
        contentAlignment = Alignment.Center
    ) {
        Canvas(modifier = Modifier.fillMaxSize()) {
            // Draw background track
            drawCircle(
                color = CardBorder,
                style = Stroke(width = strokeWidth.toPx())
            )
            // Draw glowing compatibility arc
            drawArc(
                color = color,
                startAngle = -90f,
                sweepAngle = sweepAngle,
                useCenter = false,
                style = Stroke(width = strokeWidth.toPx())
            )
        }
        Text(
            text = "$percentage%",
            color = TextPrimary,
            fontSize = 11.sp,
            fontWeight = FontWeight.Bold
        )
    }
}

@Composable
fun MiniRadarChart(
    technical: Int, // 1-20
    physical: Int,  // 1-20
    mental: Int,    // 1-20
    modifier: Modifier = Modifier,
    size: Dp = 80.dp
) {
    Canvas(modifier = modifier.size(size)) {
        val centerX = size.toPx() / 2f
        val centerY = size.toPx() / 2f
        val maxRadius = size.toPx() / 2f * 0.85f

        // Draw 3 axes (Technical, Physical, Mental) at 0, 120, 240 degrees
        // 0 degrees is straight UP (-90f angle offset)
        val angles = listOf(-90f, 30f, 150f)
        val labels = listOf("Teknik", "Fiziksel", "Mental")

        // Draw grid concentric triangles
        val gridLevels = listOf(0.4f, 0.7f, 1.0f)
        gridLevels.forEach { level ->
            val path = Path()
            for (i in 0..2) {
                val rad = Math.toRadians(angles[i].toDouble())
                val r = maxRadius * level
                val px = (centerX + r * cos(rad)).toFloat()
                val py = (centerY + r * sin(rad)).toFloat()
                if (i == 0) path.moveTo(px, py) else path.lineTo(px, py)
            }
            path.close()
            drawPath(path, color = CardBorder, style = Stroke(width = 1f))
        }

        // Draw axes lines
        angles.forEach { angle ->
            val rad = Math.toRadians(angle.toDouble())
            val px = (centerX + maxRadius * cos(rad)).toFloat()
            val py = (centerY + maxRadius * sin(rad)).toFloat()
            drawLine(
                color = CardBorder,
                start = Offset(centerX, centerY),
                end = Offset(px, py),
                strokeWidth = 1f
            )
        }

        // Draw data shape
        val techVal = technical.toFloat() / 20f
        val physVal = physical.toFloat() / 20f
        val mentVal = mental.toFloat() / 20f
        val values = listOf(techVal, physVal, mentVal)

        val dataPath = Path()
        for (i in 0..2) {
            val rad = Math.toRadians(angles[i].toDouble())
            val r = maxRadius * values[i]
            val px = (centerX + r * cos(rad)).toFloat()
            val py = (centerY + r * sin(rad)).toFloat()
            if (i == 0) dataPath.moveTo(px, py) else dataPath.lineTo(px, py)
        }
        dataPath.close()

        // Fill data shape with semi-transparent green/gold gradient
        drawPath(
            path = dataPath,
            brush = Brush.radialGradient(
                colors = listOf(AccentYellow.copy(alpha = 0.6f), MutedGold.copy(alpha = 0.2f)),
                center = Offset(centerX, centerY),
                radius = maxRadius
            )
        )
        // Outline data shape
        drawPath(
            path = dataPath,
            color = MutedGold,
            style = Stroke(width = 2f)
        )
    }
}

@Composable
fun StatusPill(
    value: String,
    icon: @Composable () -> Unit,
    modifier: Modifier = Modifier,
    reputationChange: Int? = null,
    onAddClick: (() -> Unit)? = null
) {
    Surface(
        color = SurfaceDark.copy(alpha = 0.85f),
        border = BorderStroke(1.dp, CardBorder),
        shape = RoundedCornerShape(999.dp),
        modifier = modifier.height(32.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxHeight()
                .padding(horizontal = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            icon()
            Spacer(modifier = Modifier.width(6.dp))
            Text(
                text = value,
                color = TextPrimary,
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold
            )
            if (reputationChange != null && reputationChange != 0) {
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = if (reputationChange > 0) "+$reputationChange" else "$reputationChange",
                    color = if (reputationChange > 0) AccentYellow else AccentRed,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold
                )
            }
            if (onAddClick != null) {
                Spacer(modifier = Modifier.width(8.dp))
                Box(
                    modifier = Modifier
                        .size(16.dp)
                        .clip(CircleShape)
                        .background(Color.White.copy(alpha = 0.08f))
                        .clickable(onClick = onAddClick),
                    contentAlignment = Alignment.Center
                ) {
                    Text(
                        text = "+",
                        color = TextPrimary,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
        }
    }
}

@Composable
fun Modifier.fadeInSlideUp(delayMs: Int = 0): Modifier {
    val alpha = remember { Animatable(0f) }
    val offsetY = remember { Animatable(30f) }

    LaunchedEffect(Unit) {
        if (delayMs > 0) {
            kotlinx.coroutines.delay(delayMs.toLong())
        }
        alpha.animateTo(1f, animationSpec = tween(durationMillis = 400))
    }
    LaunchedEffect(Unit) {
        if (delayMs > 0) {
            kotlinx.coroutines.delay(delayMs.toLong())
        }
        offsetY.animateTo(0f, animationSpec = tween(durationMillis = 400))
    }

    return this.then(
        Modifier.graphicsLayer(
            alpha = alpha.value,
            translationY = offsetY.value
        )
    )
}

@Composable
fun findActivity(): MainActivity? {
    var context = LocalContext.current
    while (context is ContextWrapper) {
        if (context is MainActivity) return context
        context = context.baseContext
    }
    return null
}
