package com.example.prospecta.data

import kotlinx.serialization.Serializable

@Serializable
enum class ScoutingMode {
    FREE_SEARCH, AGENCY_NETWORK
}

@Serializable
data class ScoutProfile(
    val name: String = "",
    val title: String = "Amatör Scout",
    val level: Int = 1,
    val xp: Int = 0,
    val maxXp: Int = 1000,
    val energy: Int = 100,
    val maxEnergy: Int = 100,
    val balance: Double = 50000.0,
    val reputation: Int = 10,
    val reputationChange: Int = 0,
    val agencyName: String = "",
    val nationality: String = "Türkiye",
    val flagCode: String = "tr",
    val isSetup: Boolean = false,
    val scoutingMode: ScoutingMode = ScoutingMode.FREE_SEARCH,
    val backgroundOpacity: Float = 0.5f,
    val hiredStaffIds: List<String> = emptyList(),
    val soundEnabled: Boolean = true,
    val isBankrupt: Boolean = false
)

@Serializable
data class Player(
    val id: String,
    val name: String,
    val age: Int,
    val position: String,
    val nationality: String,
    val flagCode: String,
    val currentClub: String,
    val leagueName: String,
    val marketValue: Double, // in Euros
    val overallRating: Int, // 1 to 99
    val potentialRating: Int, // 1 to 99
    val compatibility: Int, // 1 to 100 %
    val isDiscovered: Boolean = false,
    val technical: Int, // 1-20
    val physical: Int, // 1-20
    val mental: Int, // 1-20
    val riskScore: Int, // 1-100 %
    val imageIndex: Int, // Helper for displaying simulated player face
    val managingAgency: String = "Serbest Temsilci",
    val watchingClubs: List<String> = emptyList(),
    val isWatchlisted: Boolean = false
)

@Serializable
data class Club(
    val id: String,
    val name: String,
    val league: String,
    val country: String,
    val budgetLevel: String, // €, €€, €€€, €€€€
    val preferredStyle: String, // e.g. "Genç Yetenekler", "Tecrübeli Yıldızlar"
    val neededPosition: String // e.g. "SLB" (Sol Bek), "SAN" (Santrafor)
)

@Serializable
enum class ReportStatus {
    DRAFT, SUBMITTED, ACCEPTED, REJECTED
}

@Serializable
data class ScoutReport(
    val id: String,
    val player: Player,
    val status: ReportStatus = ReportStatus.DRAFT,
    val evaluatedTechnical: Int = 10,
    val evaluatedPhysical: Int = 10,
    val evaluatedMental: Int = 10,
    val qualityScore: Int = 0, // 0 to 100%
    val comments: String = "",
    val targetClubId: String? = null,
    val submittedAt: String? = null
)

@Serializable
data class UpcomingMatch(
    val id: String,
    val hoursRemaining: Int,
    val homeTeam: String,
    val awayTeam: String,
    val leagueName: String
)

@Serializable
data class NewsItem(
    val text: String,
    val category: String = "GENEL"
)

@Serializable
data class InboxMessage(
    val id: String,
    val sender: String,
    val subject: String,
    val body: String,
    val isRead: Boolean = false,
    val timestamp: String
)

@Serializable
data class TravelDestination(
    val countryName: String,
    val flagCode: String,
    val travelCost: Double,
    val energyCost: Int,
    val avgPotential: Double,
    val avgValue: Double,
    val isVisited: Boolean = false
)

@Serializable
data class StaffMember(
    val id: String,
    val name: String,
    val category: String, // "Gözlem", "Analiz", "İstihbarat", "Finans"
    val title: String,
    val description: String,
    val requiredLevel: Int,
    val salary: Double,
    val specialty: String, // "STATS" (locks stats), "OVR" (locks exact OVR/POT), "AGENCY" (locks agency/clubs info), "FINANCE" (reduces costs)
    val isHired: Boolean = false
)
