package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.MailOutline
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.*
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard

@Composable
fun ReportsListScreen(
    reports: List<ScoutReport>,
    onReportClick: (ScoutReport) -> Unit,
    modifier: Modifier = Modifier
) {
    var selectedTab by remember { mutableStateOf(0) }
    val tabs = listOf("TASLAKLAR", "GÖNDERİLENLER", "SONUÇLAR")

    val filteredReports = reports.filter { report ->
        when (selectedTab) {
            0 -> report.status == ReportStatus.DRAFT
            1 -> report.status == ReportStatus.SUBMITTED
            else -> report.status == ReportStatus.ACCEPTED || report.status == ReportStatus.REJECTED
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Column {
            Text(
                text = "GÖZLEM RAPORLARIM",
                color = TextPrimary,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = "Kendi hazırladığınız gözlem raporlarını inceleyin veya düzenleyin.",
                color = TextSecondary,
                fontSize = 12.sp
            )
        }

        Spacer(modifier = Modifier.height(12.dp))

        // Custom Navigation Tabs
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            tabs.forEachIndexed { index, title ->
                val isSelected = selectedTab == index
                Button(
                    onClick = { selectedTab = index },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = if (isSelected) MutedGold else SurfaceDark,
                        contentColor = if (isSelected) BackgroundDark else TextSecondary
                    ),
                    shape = RoundedCornerShape(8.dp),
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                    modifier = Modifier.height(36.dp)
                ) {
                    Text(text = title, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                }
            }
        }

        Spacer(modifier = Modifier.height(12.dp))

        // Reports list
        GlassCard(modifier = Modifier.weight(1f).fillMaxWidth()) {
            if (filteredReports.isEmpty()) {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    val emptyText = when (selectedTab) {
                        0 -> "Taslak rapor bulunmuyor. Oyuncu İzleme sekmesinden taslak oluşturabilirsiniz."
                        1 -> "Gönderilen ve onay bekleyen aktif rapor bulunmuyor."
                        else -> "Sonuçlanmış (kabul/red) raporunuz bulunmuyor."
                    }
                    Text(
                        text = emptyText,
                        color = TextSecondary,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Medium,
                        modifier = Modifier.padding(horizontal = 32.dp)
                    )
                }
            } else {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                    modifier = Modifier.fillMaxSize().padding(12.dp)
                ) {
                    items(filteredReports) { report ->
                        ReportRow(
                            report = report,
                            onClick = { onReportClick(report) }
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun ReportRow(
    report: ScoutReport,
    onClick: () -> Unit
) {
    val player = report.player
    val flagEmoji = if (player.flagCode == "br") "🇧🇷" else if (player.flagCode == "ar") "🇦🇷" else if (player.flagCode == "fr") "🇫🇷" else "🇷🇸"

    Surface(
        onClick = onClick,
        color = Color.White.copy(alpha = 0.02f),
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(1.dp, CardBorder),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(10.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    modifier = Modifier
                        .size(36.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .background(Color.White.copy(alpha = 0.05f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = if (report.status == ReportStatus.DRAFT) Icons.Default.Edit else Icons.Default.Info,
                        contentDescription = null,
                        tint = MutedGold,
                        modifier = Modifier.size(18.dp)
                    )
                }

                Spacer(modifier = Modifier.width(10.dp))

                Column {
                    Text(
                        text = player.name,
                        color = TextPrimary,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = "${player.position} | ${player.age} Yaş | $flagEmoji ${player.nationality}",
                        color = TextSecondary,
                        fontSize = 11.sp
                    )
                }
            }

            // Quality & Status Indicators
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Column(horizontalAlignment = Alignment.End) {
                    Text(text = "RAPOR KALİTESİ", color = TextSecondary, fontSize = 9.sp)
                    Text(
                        text = "%${report.qualityScore}",
                        color = if (report.qualityScore >= 75) AccentYellow else MutedGold,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold
                    )
                }

                val badgeColors = when (report.status) {
                    ReportStatus.DRAFT -> Triple(Color.White.copy(alpha = 0.1f), TextPrimary, "TASLAK")
                    ReportStatus.SUBMITTED -> Triple(MutedGold.copy(alpha = 0.15f), MutedGold, "GÖNDERİLDİ")
                    ReportStatus.ACCEPTED -> Triple(AccentYellow.copy(alpha = 0.15f), AccentYellow, "KABUL EDİLDİ")
                    ReportStatus.REJECTED -> Triple(AccentRed.copy(alpha = 0.15f), AccentRed, "REDDEDİLDİ")
                }

                Badge(
                    containerColor = badgeColors.first,
                    contentColor = badgeColors.second
                ) {
                    Text(
                        text = badgeColors.third,
                        fontSize = 9.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(4.dp)
                    )
                }
            }
        }
    }
}
