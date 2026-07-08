package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.res.painterResource
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard
import com.example.prospecta.ui.components.findActivity
import com.example.prospecta.data.ScoutingMode
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CharacterCreationScreen(
    onStartCareer: (name: String, agency: String, nationality: String, flagCode: String, specialty: String, scoutingMode: ScoutingMode) -> Unit,
    onBackClick: (() -> Unit)? = null,
    modifier: Modifier = Modifier
) {
    var currentStep by remember { mutableStateOf(0) }
    var name by remember { mutableStateOf("") }
    var agency by remember { mutableStateOf("") }
    var selectedNationalityIndex by remember { mutableStateOf(0) }
    var selectedSpecialtyIndex by remember { mutableStateOf(0) }
    var selectedScoutingModeIndex by remember { mutableStateOf(1) } // Default: AGENCY_NETWORK

    val nationalities = listOf(
        Triple("Türkiye", "tr", "🇹🇷"),
        Triple("Brezilya", "br", "🇧🇷"),
        Triple("Arjantin", "ar", "🇦🇷"),
        Triple("Fransa", "fr", "🇫🇷"),
        Triple("İngiltere", "gb", "🇬🇧")
    )

    val specialties = listOf(
        Pair("Teknik Gözlemci", "TEKNİK"),
        Pair("Fiziksel Analist", "FİZİKSEL"),
        Pair("Taktik Dehası", "TAKTİK")
    )

    val scrollState = rememberScrollState()
    val scope = rememberCoroutineScope()
    var isStartingCareer by remember { mutableStateOf(false) }

    val activity = findActivity()
    LaunchedEffect(Unit) {
        activity?.fadeInMusic(2000)
    }

    Box(
        modifier = modifier
            .fillMaxSize()
            .imePadding(),
        contentAlignment = Alignment.Center
    ) {
        if (isStartingCareer) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color.Black),
                contentAlignment = Alignment.Center
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Spinning top bar loader
                    val infiniteTransition = rememberInfiniteTransition(label = "rotation")
                    val rotation by infiniteTransition.animateFloat(
                        initialValue = 0f,
                        targetValue = 360f,
                        animationSpec = infiniteRepeatable(
                            animation = tween(1000, easing = LinearEasing),
                            repeatMode = RepeatMode.Restart
                        ),
                        label = "rotationAngle"
                    )

                    Box(
                        modifier = Modifier
                            .size(48.dp)
                            .graphicsLayer { rotationZ = rotation },
                        contentAlignment = Alignment.Center
                    ) {
                        Canvas(modifier = Modifier.fillMaxSize()) {
                            drawArc(
                                color = MutedGold,
                                startAngle = 0f,
                                sweepAngle = 280f,
                                useCenter = false,
                                style = Stroke(width = 4.dp.toPx())
                            )
                        }
                    }

                    // Pulsing Text
                    val textAlpha by infiniteTransition.animateFloat(
                        initialValue = 0.3f,
                        targetValue = 1.0f,
                        animationSpec = infiniteRepeatable(
                            animation = tween(1000, easing = FastOutSlowInEasing),
                            repeatMode = RepeatMode.Reverse
                        ),
                        label = "textAlpha"
                    )

                    Text(
                        text = "Kariyeriniz Yükleniyor...",
                        color = MutedGold,
                        fontSize = 15.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.graphicsLayer { alpha = textAlpha }
                    )
                }
            }
        } else {
            Image(
                painter = painterResource(id = com.example.prospecta.R.drawable.arka_plan),
                contentDescription = null,
                modifier = Modifier.fillMaxSize(),
                contentScale = androidx.compose.ui.layout.ContentScale.Crop
            )
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color.Black.copy(alpha = 0.50f))
            )
            GlassCard(
                modifier = Modifier
                    .width(420.dp)
                    .wrapContentHeight()
                    .padding(16.dp),
                cornerRadius = 16.dp
            ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(scrollState)
                    .padding(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                // Header with cancel/back arrow on the left, and step title in the center
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    if (onBackClick != null) {
                        IconButton(
                            onClick = onBackClick,
                            modifier = Modifier.size(24.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.ArrowBack,
                                contentDescription = "Geri",
                                tint = TextSecondary,
                                modifier = Modifier.size(16.dp)
                            )
                        }
                    } else {
                        Spacer(modifier = Modifier.width(24.dp))
                    }

                    Text(
                        text = when (currentStep) {
                            0 -> "TEMEL BİLGİLER (1/3)"
                            1 -> "UYRUK SEÇİMİ (2/3)"
                            else -> "UZMANLIK SEÇİMİ (3/3)"
                        },
                        color = MutedGold,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.sp
                    )

                    Spacer(modifier = Modifier.width(24.dp))
                }

                // Step dots indicator
                Row(
                    horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    for (i in 0..2) {
                        Box(
                            modifier = Modifier
                                .size(6.dp)
                                .clip(CircleShape)
                                .background(if (currentStep == i) MutedGold else CardBorder)
                        )
                    }
                }

                // Step content
                AnimatedContent(
                    targetState = currentStep,
                    transitionSpec = {
                        if (targetState > initialState) {
                            (slideInHorizontally { width -> width } + fadeIn(animationSpec = tween(400))) togetherWith
                                    (slideOutHorizontally { width -> -width } + fadeOut(animationSpec = tween(400)))
                        } else {
                            (slideInHorizontally { width -> -width } + fadeIn(animationSpec = tween(400))) togetherWith
                                    (slideOutHorizontally { width -> width } + fadeOut(animationSpec = tween(400)))
                        }.using(
                            SizeTransform(clip = false)
                        )
                    },
                    label = "StepTransition",
                    modifier = Modifier.fillMaxWidth()
                ) { step ->
                    Column(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        when (step) {
                            0 -> {
                        Text(
                            text = "Scout adınızı ve şirket/ajans isminizi girerek kariyerinizi kurun.",
                            color = TextSecondary,
                            fontSize = 11.sp,
                            textAlign = TextAlign.Center
                        )

                        Spacer(modifier = Modifier.height(2.dp))

                        // Scout Name Input
                        OutlinedTextField(
                            value = name,
                            onValueChange = { name = it },
                            placeholder = { Text("Scout Adı Soyadı (örn. Emir Yılmaz)", color = TextSecondary, fontSize = 11.sp) },
                            singleLine = true,
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedTextColor = TextPrimary,
                                unfocusedTextColor = TextPrimary,
                                focusedBorderColor = MutedGold,
                                unfocusedBorderColor = CardBorder,
                                focusedContainerColor = SurfaceDark.copy(alpha = 0.5f),
                                unfocusedContainerColor = SurfaceDark.copy(alpha = 0.5f)
                            ),
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(48.dp)
                        )

                        // Agency Name Input
                        OutlinedTextField(
                            value = agency,
                            onValueChange = { agency = it },
                            placeholder = { Text("Ajans / Şirket Adı (örn. Apex Scouting)", color = TextSecondary, fontSize = 11.sp) },
                            singleLine = true,
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedTextColor = TextPrimary,
                                unfocusedTextColor = TextPrimary,
                                focusedBorderColor = MutedGold,
                                unfocusedBorderColor = CardBorder,
                                focusedContainerColor = SurfaceDark.copy(alpha = 0.5f),
                                unfocusedContainerColor = SurfaceDark.copy(alpha = 0.5f)
                            ),
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(48.dp)
                        )

                        Spacer(modifier = Modifier.height(4.dp))

                        Button(
                            onClick = { currentStep = 1 },
                            colors = ButtonDefaults.buttonColors(containerColor = MutedGold),
                            shape = RoundedCornerShape(6.dp),
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(36.dp)
                        ) {
                            Text(text = "DEVAM ET", color = BackgroundDark, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                        }
                    }

                    1 -> {
                        Text(
                            text = "Scout olarak çalışacağınız uyruğu seçin.",
                            color = TextSecondary,
                            fontSize = 11.sp,
                            textAlign = TextAlign.Center
                        )

                        Spacer(modifier = Modifier.height(4.dp))

                        // Nationality grid
                        Column(
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Row(
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                for (index in 0..2) {
                                    val (nat, _, flag) = nationalities[index]
                                    val isSelected = selectedNationalityIndex == index
                                    Box(
                                        modifier = Modifier
                                            .weight(1f)
                                            .height(34.dp)
                                            .clip(RoundedCornerShape(6.dp))
                                            .background(if (isSelected) MutedGold else SurfaceDark)
                                            .border(1.dp, if (isSelected) MutedGold else CardBorder, RoundedCornerShape(6.dp))
                                            .clickable { selectedNationalityIndex = index },
                                        contentAlignment = Alignment.Center
                                    ) {
                                        Text(
                                            text = "$flag $nat",
                                            color = if (isSelected) BackgroundDark else TextPrimary,
                                            fontSize = 9.sp,
                                            fontWeight = FontWeight.Bold,
                                            maxLines = 1
                                        )
                                    }
                                }
                            }

                            Row(
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                for (index in 3..4) {
                                    val (nat, _, flag) = nationalities[index]
                                    val isSelected = selectedNationalityIndex == index
                                    Box(
                                        modifier = Modifier
                                            .weight(1f)
                                            .height(34.dp)
                                            .clip(RoundedCornerShape(6.dp))
                                            .background(if (isSelected) MutedGold else SurfaceDark)
                                            .border(1.dp, if (isSelected) MutedGold else CardBorder, RoundedCornerShape(6.dp))
                                            .clickable { selectedNationalityIndex = index },
                                        contentAlignment = Alignment.Center
                                    ) {
                                        Text(
                                            text = "$flag $nat",
                                            color = if (isSelected) BackgroundDark else TextPrimary,
                                            fontSize = 9.sp,
                                            fontWeight = FontWeight.Bold,
                                            maxLines = 1
                                        )
                                    }
                                }
                                Spacer(modifier = Modifier.weight(1f))
                            }
                        }

                        Spacer(modifier = Modifier.height(6.dp))

                        Row(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            OutlinedButton(
                                onClick = { currentStep = 0 },
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = TextPrimary),
                                border = BorderStroke(1.dp, CardBorder),
                                shape = RoundedCornerShape(6.dp),
                                modifier = Modifier
                                    .weight(1f)
                                    .height(36.dp)
                            ) {
                                Text(text = "GERİ", fontSize = 11.sp, fontWeight = FontWeight.Bold)
                            }

                            Button(
                                onClick = { currentStep = 2 },
                                colors = ButtonDefaults.buttonColors(containerColor = MutedGold),
                                shape = RoundedCornerShape(6.dp),
                                modifier = Modifier
                                    .weight(1f)
                                    .height(36.dp)
                            ) {
                                Text(text = "DEVAM ET", color = BackgroundDark, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }

                    else -> {
                        Text(
                            text = "Başlangıç uzmanlığınızı belirleyerek kalıcı +1 gözlemci stat puanı kazanın.",
                            color = TextSecondary,
                            fontSize = 11.sp,
                            textAlign = TextAlign.Center
                        )

                        Spacer(modifier = Modifier.height(4.dp))

                        Row(
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            specialties.forEachIndexed { index, (label, _) ->
                                val isSelected = selectedSpecialtyIndex == index
                                Box(
                                    modifier = Modifier
                                        .weight(1f)
                                        .height(38.dp)
                                        .clip(RoundedCornerShape(6.dp))
                                        .background(if (isSelected) MutedGold else SurfaceDark)
                                        .border(1.dp, if (isSelected) MutedGold else CardBorder, RoundedCornerShape(6.dp))
                                        .clickable { selectedSpecialtyIndex = index },
                                    contentAlignment = Alignment.Center
                                ) {
                                    Text(
                                        text = label,
                                        color = if (isSelected) BackgroundDark else TextPrimary,
                                        fontSize = 9.sp,
                                        fontWeight = FontWeight.Bold,
                                        maxLines = 1
                                    )
                                }
                            }
                        }

                        Spacer(modifier = Modifier.height(6.dp))

                        Row(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            OutlinedButton(
                                onClick = { currentStep = 1 },
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = TextPrimary),
                                border = BorderStroke(1.dp, CardBorder),
                                shape = RoundedCornerShape(6.dp),
                                modifier = Modifier
                                    .weight(1f)
                                    .height(36.dp)
                            ) {
                                Text(text = "GERİ", fontSize = 11.sp, fontWeight = FontWeight.Bold)
                            }

                            Button(
                                onClick = {
                                    val finalName = if (name.isNotBlank()) name.trim() else "Emir Yılmaz"
                                    val finalAgency = if (agency.isNotBlank()) agency.trim() else "Serbest Scout"
                                    val nat = nationalities[selectedNationalityIndex]
                                    val spec = specialties[selectedSpecialtyIndex].second
                                    
                                    activity?.fadeOutMusic(1500)
                                    isStartingCareer = true
                                    scope.launch {
                                        delay(2500)
                                        onStartCareer(finalName, finalAgency, nat.first, nat.second, spec, ScoutingMode.FREE_SEARCH)
                                    }
                                },
                                colors = ButtonDefaults.buttonColors(containerColor = AccentYellow),
                                shape = RoundedCornerShape(6.dp),
                                modifier = Modifier
                                    .weight(2f)
                                    .height(36.dp)
                            ) {
                                Text(
                                    text = "KARİYERE BAŞLA",
                                    color = BackgroundDark,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}
        }
    }
}
