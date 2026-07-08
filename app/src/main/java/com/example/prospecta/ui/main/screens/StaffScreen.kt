package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Person
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.ScoutProfile
import com.example.prospecta.data.StaffMember
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard
import com.example.prospecta.ui.components.fadeInSlideUp

@Composable
fun StaffScreen(
    staffList: List<StaffMember>,
    profile: ScoutProfile,
    onHireClick: (StaffMember) -> Unit,
    onFireClick: (StaffMember) -> Unit,
    modifier: Modifier = Modifier
) {
    var selectedCategoryTab by remember { mutableStateOf(0) }
    val categories = listOf("Gözlem", "Analiz", "İstihbarat", "Finans")

    val hiredStaff = staffList.filter { it.isHired }
    val totalSalaries = hiredStaff.sumOf { it.salary }

    val filteredStaff = staffList.filter { it.category == categories[selectedCategoryTab] }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        // Title Header
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column {
                Text(
                    text = "EKİP YÖNETİMİ",
                    color = TextPrimary,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Ekibinizi büyüterek oyuncuların gizli yeteneklerini ve transfer piyasasını açın.",
                    color = TextSecondary,
                    fontSize = 12.sp
                )
            }
        }

        // Summary Statistics Card
        GlassCard(
            modifier = Modifier
                .fillMaxWidth()
                .wrapContentHeight(),
            cornerRadius = 12.dp
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(text = "AKTİF UZMANLAR", color = TextSecondary, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    Text(text = "${hiredStaff.size} / 40 Çalışan", color = TextPrimary, fontSize = 16.sp, fontWeight = FontWeight.Bold)
                }

                Divider(
                    color = CardBorder,
                    modifier = Modifier
                        .height(36.dp)
                        .width(1.dp)
                )

                Column(horizontalAlignment = Alignment.End) {
                    Text(text = "GÜNLÜK TOPLAM MAAŞ", color = TextSecondary, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    Text(text = "€${String.format("%,.0f", totalSalaries)} / Gün", color = AccentRed, fontSize = 16.sp, fontWeight = FontWeight.Bold)
                }
            }
        }

        // Categories selector tabs
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            categories.forEachIndexed { index, cat ->
                val isSelected = selectedCategoryTab == index
                Button(
                    onClick = { selectedCategoryTab = index },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = if (isSelected) MutedGold else SurfaceDark,
                        contentColor = if (isSelected) BackgroundDark else TextSecondary
                    ),
                    shape = RoundedCornerShape(8.dp),
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                    modifier = Modifier.height(34.dp)
                ) {
                    Text(text = cat.uppercase(), fontSize = 11.sp, fontWeight = FontWeight.Bold)
                }
            }
        }

        // Staff List Container
        GlassCard(modifier = Modifier.weight(1f).fillMaxWidth()) {
            if (filteredStaff.isEmpty()) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text("Bu kategoride uzman bulunamadı.", color = TextSecondary, fontSize = 12.sp)
                }
            } else {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(12.dp)
                ) {
                    items(filteredStaff) { member ->
                        StaffRow(
                            member = member,
                            scoutLevel = profile.level,
                            onHireClick = { onHireClick(member) },
                            onFireClick = { onFireClick(member) }
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun StaffRow(
    member: StaffMember,
    scoutLevel: Int,
    onHireClick: () -> Unit,
    onFireClick: () -> Unit
) {
    val isLocked = scoutLevel < member.requiredLevel
    val borderColor = if (member.isHired) MutedGold else CardBorder

    Surface(
        color = if (member.isHired) Color.White.copy(alpha = 0.04f) else Color.White.copy(alpha = 0.01f),
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(1.dp, borderColor),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            // Icon
            Box(
                modifier = Modifier
                    .size(36.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = if (isLocked) Icons.Default.Lock else Icons.Default.Person,
                    contentDescription = null,
                    tint = if (member.isHired) MutedGold else if (isLocked) TextSecondary else TextPrimary,
                    modifier = Modifier.size(18.dp)
                )
            }

            Spacer(modifier = Modifier.width(10.dp))

            // Details
            Column(modifier = Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = member.name,
                        color = if (isLocked) TextSecondary else TextPrimary,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Spacer(modifier = Modifier.width(6.dp))
                    // Level badge
                    Badge(
                        containerColor = if (isLocked) CardBorder else MutedGold.copy(alpha = 0.15f),
                        contentColor = if (isLocked) TextSecondary else MutedGold
                    ) {
                        Text(text = "LVL ${member.requiredLevel}", fontSize = 7.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(2.dp))
                    }
                }
                Text(
                    text = member.title,
                    color = if (member.isHired) MutedGold else AccentYellow,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.SemiBold
                )
                Spacer(modifier = Modifier.height(2.dp))
                Text(
                    text = member.description,
                    color = TextSecondary,
                    fontSize = 9.sp,
                    lineHeight = 12.sp
                )
            }

            Spacer(modifier = Modifier.width(8.dp))

            // Cost & Action Column
            Column(
                horizontalAlignment = Alignment.End,
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(
                    text = "€${member.salary.toInt()}/gün",
                    color = TextPrimary,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold
                )

                if (member.isHired) {
                    Button(
                        onClick = onFireClick,
                        colors = ButtonDefaults.buttonColors(containerColor = AccentRed.copy(alpha = 0.8f)),
                        shape = RoundedCornerShape(6.dp),
                        contentPadding = PaddingValues(horizontal = 8.dp),
                        modifier = Modifier.height(24.dp)
                    ) {
                        Icon(imageVector = Icons.Default.Close, contentDescription = null, tint = TextPrimary, modifier = Modifier.size(10.dp))
                        Spacer(modifier = Modifier.width(2.dp))
                        Text(text = "ÇIKAR", color = TextPrimary, fontSize = 8.sp, fontWeight = FontWeight.Bold)
                    }
                } else {
                    Button(
                        onClick = onHireClick,
                        enabled = !isLocked,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MutedGold,
                            disabledContainerColor = Color.White.copy(alpha = 0.05f)
                        ),
                        shape = RoundedCornerShape(6.dp),
                        contentPadding = PaddingValues(horizontal = 8.dp),
                        modifier = Modifier.height(24.dp)
                    ) {
                        if (isLocked) {
                            Icon(imageVector = Icons.Default.Lock, contentDescription = null, tint = TextSecondary, modifier = Modifier.size(10.dp))
                            Spacer(modifier = Modifier.width(2.dp))
                            Text(text = "KİLİTLİ", color = TextSecondary, fontSize = 8.sp, fontWeight = FontWeight.Bold)
                        } else {
                            Icon(imageVector = Icons.Default.Check, contentDescription = null, tint = BackgroundDark, modifier = Modifier.size(10.dp))
                            Spacer(modifier = Modifier.width(2.dp))
                            Text(text = "İŞE AL", color = BackgroundDark, fontSize = 8.sp, fontWeight = FontWeight.Bold)
                        }
                    }
                }
            }
        }
    }
}
