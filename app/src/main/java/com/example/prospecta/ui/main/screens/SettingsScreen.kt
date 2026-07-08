package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard
import com.example.prospecta.data.ScoutProfile
import com.example.prospecta.data.ScoutingMode

@Composable
fun SettingsScreen(
    profile: ScoutProfile,
    onUpdateBackgroundOpacity: (Float) -> Unit,
    onUpdateScoutingMode: (ScoutingMode) -> Unit,
    onResetCareer: () -> Unit,
    modifier: Modifier = Modifier
) {
    var notificationsEnabled by remember { mutableStateOf(true) }
    var soundEnabled by remember { mutableStateOf(true) }
    var isEnglish by remember { mutableStateOf(false) }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Column {
            Text(
                text = "AYARLAR",
                color = TextPrimary,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = "Oyun içi ayarları yapılandırın.",
                color = TextSecondary,
                fontSize = 12.sp
            )
        }

        Spacer(modifier = Modifier.height(16.dp))

        GlassCard(modifier = Modifier.fillMaxWidth().weight(1f)) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                // Toggles
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column {
                        Text("Anlık Bildirimler", color = TextPrimary, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                        Text("Yeni oyuncu keşiflerini ve teklifleri kaçırma.", color = TextSecondary, fontSize = 11.sp)
                    }
                    Switch(
                        checked = notificationsEnabled,
                        onCheckedChange = { notificationsEnabled = it },
                        colors = SwitchDefaults.colors(
                            checkedThumbColor = BackgroundDark,
                            checkedTrackColor = MutedGold,
                            uncheckedThumbColor = TextSecondary,
                            uncheckedTrackColor = CardBorder
                        )
                    )
                }

                Divider(color = CardBorder)

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column {
                        Text("Oyun İçi Sesler", color = TextPrimary, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                        Text("Tıklama ve seviye atlama ses efektleri.", color = TextSecondary, fontSize = 11.sp)
                    }
                    Switch(
                        checked = soundEnabled,
                        onCheckedChange = { soundEnabled = it },
                        colors = SwitchDefaults.colors(
                            checkedThumbColor = BackgroundDark,
                            checkedTrackColor = MutedGold,
                            uncheckedThumbColor = TextSecondary,
                            uncheckedTrackColor = CardBorder
                        )
                    )
                }

                Divider(color = CardBorder)

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column {
                        Text("Uygulama Dili / Language", color = TextPrimary, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                        Text(if (isEnglish) "Current language: English" else "Aktif dil: Türkçe", color = TextSecondary, fontSize = 11.sp)
                    }
                    Button(
                        onClick = { isEnglish = !isEnglish },
                        colors = ButtonDefaults.buttonColors(containerColor = SurfaceDark),
                        shape = RoundedCornerShape(8.dp),
                        modifier = Modifier.height(32.dp)
                    ) {
                        Text(
                            text = if (isEnglish) "ENGLISH" else "TÜRKÇE",
                            color = MutedGold,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }

                Divider(color = CardBorder)

                // Background Opacity Setting Row
                Column(modifier = Modifier.fillMaxWidth()) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("Arka Plan Filtre Karanlığı", color = TextPrimary, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                        Text("${(profile.backgroundOpacity * 100).toInt()}%", color = MutedGold, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    }
                    Text("Değer arttıkça arka plan daha karanlık olur ve yazılar daha kolay okunur.", color = TextSecondary, fontSize = 11.sp)
                    Spacer(modifier = Modifier.height(4.dp))
                    Slider(
                        value = profile.backgroundOpacity,
                        onValueChange = onUpdateBackgroundOpacity,
                        valueRange = 0.15f..0.95f,
                        colors = SliderDefaults.colors(
                            thumbColor = MutedGold,
                            activeTrackColor = MutedGold,
                            inactiveTrackColor = CardBorder
                        )
                    )
                }

                Divider(color = CardBorder)

                // Info Section
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.Default.Info,
                        contentDescription = null,
                        tint = TextSecondary,
                        modifier = Modifier.size(16.dp)
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = "Prospecta Scouting Simulator v1.0.0. AAA Premium Mobile Game Architecture.",
                        color = TextSecondary,
                        fontSize = 11.sp
                    )
                }

                Spacer(modifier = Modifier.weight(1f))

                // Reset button
                Button(
                    onClick = onResetCareer,
                    colors = ButtonDefaults.buttonColors(containerColor = AccentRed),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(40.dp)
                ) {
                    Icon(imageVector = Icons.Default.Refresh, contentDescription = null, tint = TextPrimary)
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("KARİYERİ SIFIRLA VE YENİDEN BAŞLA", color = TextPrimary, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                }
            }
        }
    }
}
