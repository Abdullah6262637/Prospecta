package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.MailOutline
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.*
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.CircularCompatChart
import com.example.prospecta.ui.components.GlassCard

@Composable
fun ReportEditorScreen(
    report: ScoutReport,
    clubs: List<Club>,
    onUpdateRatings: (Int, Int, Int, String) -> Unit,
    onSubmitReport: (String) -> Unit,
    onClose: () -> Unit,
    modifier: Modifier = Modifier
) {
    var tech by remember { mutableStateOf(report.evaluatedTechnical.toFloat()) }
    var phys by remember { mutableStateOf(report.evaluatedPhysical.toFloat()) }
    var mental by remember { mutableStateOf(report.evaluatedMental.toFloat()) }
    var comments by remember { mutableStateOf(report.comments) }
    var selectedClubId by remember { mutableStateOf<String?>(null) }

    val player = report.player

    Row(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
        horizontalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        // Left Panel: Attribute Rating Sliders
        Column(
            modifier = Modifier
                .weight(0.6f)
                .fillMaxHeight()
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "RAPOR EDİTÖRÜ",
                        color = TextPrimary,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = "Gözlemlediğiniz oyuncunun yetenek puanlarını girip notlarınızı ekleyin.",
                        color = TextSecondary,
                        fontSize = 12.sp
                    )
                }
                IconButton(onClick = onClose, modifier = Modifier.size(32.dp)) {
                    Icon(imageVector = Icons.Default.Close, contentDescription = null, tint = TextSecondary)
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            GlassCard(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Text(
                        text = "${player.name} (${player.position}) - Scout Değerlendirmesi",
                        color = TextPrimary,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Bold
                    )

                    // Sliders
                    SliderRatingRow(
                        label = "TEKNİK BECERİLER",
                        value = tech,
                        onValueChange = {
                            tech = it
                            onUpdateRatings(tech.toInt(), phys.toInt(), mental.toInt(), comments)
                        }
                    )
                    SliderRatingRow(
                        label = "FİZİKSEL GÜÇ VE TEMPO",
                        value = phys,
                        onValueChange = {
                            phys = it
                            onUpdateRatings(tech.toInt(), phys.toInt(), mental.toInt(), comments)
                        }
                    )
                    SliderRatingRow(
                        label = "MENTAL VE ZEKASAL",
                        value = mental,
                        onValueChange = {
                            mental = it
                            onUpdateRatings(tech.toInt(), phys.toInt(), mental.toInt(), comments)
                        }
                    )

                    // Notes/Comments
                    Column(modifier = Modifier.weight(1f).fillMaxWidth()) {
                        Text(
                            text = "GÖZLEM NOTLARI",
                            color = TextSecondary,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(bottom = 4.dp)
                        )
                        OutlinedTextField(
                            value = comments,
                            onValueChange = {
                                comments = it
                                onUpdateRatings(tech.toInt(), phys.toInt(), mental.toInt(), comments)
                            },
                            placeholder = { Text("Oyuncunun öne çıkan güçlü/zayıf yanlarını, taktiksel uyumunu ve potansiyel gelişimini buraya not edin...", color = TextSecondary, fontSize = 12.sp) },
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedTextColor = TextPrimary,
                                unfocusedTextColor = TextPrimary,
                                focusedBorderColor = MutedGold,
                                unfocusedBorderColor = CardBorder,
                                focusedContainerColor = Color.White.copy(alpha = 0.01f),
                                unfocusedContainerColor = Color.White.copy(alpha = 0.01f)
                            ),
                            modifier = Modifier.fillMaxSize()
                        )
                    }
                }
            }
        }

        // Right Panel: Quality & Target Club Submission
        Column(
            modifier = Modifier
                .weight(0.4f)
                .fillMaxHeight(),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Quality Card
            GlassCard(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(130.dp)
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = "RAPOR KALİTE SKORU",
                            color = MutedGold,
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Bold,
                            letterSpacing = 0.5.sp
                        )
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = "Değerlendirmelerinizin oyuncunun gerçek potansiyeliyle uyumluluğu ve tutarlılığı.",
                            color = TextSecondary,
                            fontSize = 10.sp
                        )
                    }
                    Spacer(modifier = Modifier.width(10.dp))
                    CircularCompatChart(
                        percentage = report.qualityScore,
                        size = 64.dp,
                        strokeWidth = 6.dp
                    )
                }
            }

            // Submit Card
            GlassCard(modifier = Modifier.weight(1f).fillMaxWidth()) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(14.dp),
                    verticalArrangement = Arrangement.SpaceBetween
                ) {
                    Column {
                        Text(
                            text = "ALICI KULÜPLER",
                            color = TextPrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            letterSpacing = 0.5.sp
                        )
                        Text(
                            text = "Oyuncuyu önermek istediğiniz kulübü seçin.",
                            color = TextSecondary,
                            fontSize = 10.sp
                        )
                        Spacer(modifier = Modifier.height(10.dp))

                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                            modifier = Modifier.height(160.dp)
                        ) {
                            items(clubs) { club ->
                                val isSelected = selectedClubId == club.id
                                val isPositionMatch = club.neededPosition == player.position
                                val flagEmoji = if (club.country == "Brezilya") "🇧🇷" else if (club.country == "Türkiye") "🇹🇷" else if (club.country == "Hollanda") "🇳🇱" else if (club.country == "Portekiz") "🇵🇹" else "🇪🇸"

                                Surface(
                                    onClick = { selectedClubId = club.id },
                                    color = if (isSelected) Color.White.copy(alpha = 0.05f) else Color.White.copy(alpha = 0.02f),
                                    shape = RoundedCornerShape(8.dp),
                                    border = BorderStroke(1.dp, if (isSelected) MutedGold else CardBorder),
                                    modifier = Modifier.fillMaxWidth()
                                ) {
                                    Row(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .padding(8.dp),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Column {
                                            Text(
                                                text = "${club.name} ($flagEmoji)",
                                                color = TextPrimary,
                                                fontSize = 12.sp,
                                                fontWeight = FontWeight.Bold
                                            )
                                            Text(
                                                text = "İhtiyaç: ${club.neededPosition} | Bütçe: ${club.budgetLevel}",
                                                color = TextSecondary,
                                                fontSize = 10.sp
                                            )
                                        }

                                        if (isPositionMatch) {
                                            Badge(
                                                containerColor = AccentYellow.copy(alpha = 0.15f),
                                                contentColor = AccentYellow
                                            ) {
                                                Text(
                                                    text = "UYUMLU",
                                                    fontSize = 8.sp,
                                                    fontWeight = FontWeight.Bold,
                                                    modifier = Modifier.padding(2.dp)
                                                )
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // Action buttons
                    Button(
                        onClick = { selectedClubId?.let { onSubmitReport(it) } },
                        enabled = selectedClubId != null,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = AccentYellow,
                            disabledContainerColor = Color.White.copy(alpha = 0.05f)
                        ),
                        shape = RoundedCornerShape(8.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(40.dp)
                    ) {
                        Icon(
                            imageVector = Icons.Default.MailOutline,
                            contentDescription = null,
                            tint = if (selectedClubId != null) BackgroundDark else TextSecondary,
                            modifier = Modifier.size(16.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = "RAPORU KULÜBE GÖNDER",
                            color = if (selectedClubId != null) BackgroundDark else TextSecondary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun SliderRatingRow(
    label: String,
    value: Float,
    onValueChange: (Float) -> Unit
) {
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(text = label, color = TextSecondary, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            Text(
                text = "${value.toInt()}/20",
                color = MutedGold,
                fontSize = 14.sp,
                fontWeight = FontWeight.Bold
            )
        }
        Slider(
            value = value,
            onValueChange = onValueChange,
            valueRange = 1f..20f,
            steps = 18,
            colors = SliderDefaults.colors(
                thumbColor = MutedGold,
                activeTrackColor = MutedGold,
                inactiveTrackColor = CardBorder
            ),
            modifier = Modifier.fillMaxWidth()
        )
    }
}
