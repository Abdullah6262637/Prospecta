package com.example.prospecta.data

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import java.util.UUID
import kotlin.math.abs
import kotlin.random.Random

interface DataRepository {
    val profile: StateFlow<ScoutProfile>
    val players: StateFlow<List<Player>>
    val clubs: StateFlow<List<Club>>
    val reports: StateFlow<List<ScoutReport>>
    val matches: StateFlow<List<UpcomingMatch>>
    val news: StateFlow<List<NewsItem>>
    val messages: StateFlow<List<InboxMessage>>
    val destinations: StateFlow<List<TravelDestination>>
    val currentDate: StateFlow<String>
    val currentDayIndex: StateFlow<Int>
    val currentActiveCountry: StateFlow<String>
    val staff: StateFlow<List<StaffMember>>

    fun travelTo(destination: TravelDestination): Boolean
    fun createDraftReport(player: Player)
    fun updateDraftRatings(reportId: String, tech: Int, phys: Int, mental: Int, comments: String)
    fun submitReport(reportId: String, clubId: String): Boolean
    fun togglePlayerWatchlist(playerId: String)
    fun advanceDay()
    fun setupProfile(name: String, agencyName: String, nationality: String, flagCode: String, specialtyBonus: String, scoutingMode: ScoutingMode)
    fun resetProfile()
    fun cancelReset()
    fun updateBackgroundOpacity(opacity: Float)
    fun updateScoutingMode(mode: ScoutingMode)
    fun hireStaff(staffId: String): Boolean
    fun fireStaff(staffId: String)
    fun initContext(context: android.content.Context)
    fun saveGame(context: android.content.Context)
    fun loadGame(context: android.content.Context)
    fun updateSoundEnabled(enabled: Boolean)
}

class DefaultDataRepository : DataRepository {

    private val _profile = MutableStateFlow(ScoutProfile())
    override val profile: StateFlow<ScoutProfile> = _profile.asStateFlow()

    private val _players = MutableStateFlow<List<Player>>(emptyList())
    override val players: StateFlow<List<Player>> = _players.asStateFlow()

    private val _clubs = MutableStateFlow<List<Club>>(emptyList())
    override val clubs: StateFlow<List<Club>> = _clubs.asStateFlow()

    private val _reports = MutableStateFlow<List<ScoutReport>>(emptyList())
    override val reports: StateFlow<List<ScoutReport>> = _reports.asStateFlow()

    private val _matches = MutableStateFlow<List<UpcomingMatch>>(emptyList())
    override val matches: StateFlow<List<UpcomingMatch>> = _matches.asStateFlow()

    private val _news = MutableStateFlow<List<NewsItem>>(emptyList())
    override val news: StateFlow<List<NewsItem>> = _news.asStateFlow()

    private val _messages = MutableStateFlow<List<InboxMessage>>(emptyList())
    override val messages: StateFlow<List<InboxMessage>> = _messages.asStateFlow()

    private val _destinations = MutableStateFlow<List<TravelDestination>>(emptyList())
    override val destinations: StateFlow<List<TravelDestination>> = _destinations.asStateFlow()

    private val _currentDate = MutableStateFlow("12 Mayıs 2025")
    override val currentDate: StateFlow<String> = _currentDate.asStateFlow()

    private val _currentDayIndex = MutableStateFlow(0)
    override val currentDayIndex: StateFlow<Int> = _currentDayIndex.asStateFlow()

    private val _currentActiveCountry = MutableStateFlow("Brezilya")
    override val currentActiveCountry: StateFlow<String> = _currentActiveCountry.asStateFlow()

    private val _staff = MutableStateFlow<List<StaffMember>>(emptyList())
    override val staff: StateFlow<List<StaffMember>> = _staff.asStateFlow()

    init {
        setupInitialData()
    }

    private fun setupInitialData() {
        // Initial Watchlist & Discovered Players
        CoroutineScope(Dispatchers.Default).launch {
            val initialPlayers = generateUnlicensedPlayers()
            _players.value = initialPlayers
            if (initialPlayers.isNotEmpty()) {
                createDraftReport(initialPlayers[0]) // João Pedro draft
            }
        }

        // Clubs
        _clubs.value = listOf(
            Club("c1", "Real Madrid", "La Liga", "İspanya", "€€€€", "Genç Yetenekler", "SAN"),
            Club("c2", "São Paulo", "Brasileirão", "Brezilya", "€€", "Genç Yetenekler", "SLB"),
            Club("c3", "Sporting CP", "Liga Portugal", "Portekiz", "€€", "Genç Yetenekler", "STP"),
            Club("c4", "Ajax", "Eredivisie", "Hollanda", "€€€", "Genç Yetenekler", "SLA"),
            Club("c5", "Galatasaray", "Süper Lig", "Türkiye", "€€", "Fiziksel Oyuncular", "MDO")
        )

        // Matches
        _matches.value = listOf(
            UpcomingMatch("m1", 2, "Palmeiras U20", "Santos U20", "Brasileirão U20"),
            UpcomingMatch("m2", 5, "River Plate U20", "Boca Juniors U20", "Superliga U20"),
            UpcomingMatch("m3", 8, "Sporting CP B", "Benfica B", "Liga Portugal 2"),
            UpcomingMatch("m4", 11, "Ajax U19", "PSV U19", "Eredivisie U19")
        )

        // News Ticker
        _news.value = listOf(
            NewsItem("Real Madrid, genç yetenek avında! Scout departmanı genişletiliyor.", "TRANSFER"),
            NewsItem("Brezilya - São Paulo bölgesinde yetenek havuzu taranıyor.", "BÖLGESEL"),
            NewsItem("Kariyer sezonunun ilk günleri: Scout'lar kıyasıya rekabette.", "GENEL")
        )

        // Travel Destinations
        _destinations.value = listOf(
            TravelDestination("Brezilya", "br", 0.0, 0, 4.5, 7500000.0, true),
            TravelDestination("Arjantin", "ar", 1500.0, 15, 4.2, 5000000.0, false),
            TravelDestination("Türkiye", "tr", 2500.0, 25, 4.0, 4000000.0, false),
            TravelDestination("Portekiz", "pt", 3200.0, 30, 4.1, 5500000.0, false)
        )

        // Inbox Messages
        _messages.value = listOf(
            InboxMessage(
                id = "msg1",
                sender = "Real Madrid Scout Direktörü",
                subject = "U20 Santrafor Talebi",
                body = "Emir Bey merhaba. Kulübümüzün B takımı için 20 yaş altı yetenekli bir Santrafor (SAN) arayışındayız. Elinizde rapor varsa lütfen en kısa zamanda bize yönlendirin.",
                timestamp = "11 Mayıs 2025"
            ),
            InboxMessage(
                id = "msg2",
                sender = "Galatasaray Sportif Direktörlüğü",
                subject = "Defansif Orta Saha Raporu İhtiyacı",
                body = "Brezilya veya Arjantin pazarından genç, yüksek mücadele gücüne sahip MDO (Defensive Midfielder) profilleriyle ilgileniyoruz.",
                timestamp = "10 Mayıs 2025"
            )
        )

        // Initialize master staff list
        _staff.value = generateMasterStaffList()
    }

    override fun travelTo(destination: TravelDestination): Boolean {
        val currentProfile = _profile.value
        val staffList = _staff.value

        // Compute finance discount
        val hiredFinanceStaff = staffList.filter { it.isHired && it.category == "Finans" }
        var discountMultiplier = 1.0
        hiredFinanceStaff.forEach { member ->
            val discount = (member.requiredLevel * 0.05).coerceAtMost(0.50)
            discountMultiplier -= discount
        }
        discountMultiplier = discountMultiplier.coerceAtLeast(0.50) // Max 50% discount

        val costMultiplier = if (currentProfile.scoutingMode == ScoutingMode.FREE_SEARCH) 2.0 else 1.0
        val actualTravelCost = destination.travelCost * costMultiplier * discountMultiplier

        if (currentProfile.balance >= actualTravelCost && currentProfile.energy >= destination.energyCost) {
            // Deduct cost and energy
            _profile.value = currentProfile.copy(
                balance = currentProfile.balance - actualTravelCost,
                energy = currentProfile.energy - destination.energyCost
            )
            // Mark destination visited
            _destinations.value = _destinations.value.map {
                if (it.countryName == destination.countryName) it.copy(isVisited = true) else it
            }
            _currentActiveCountry.value = destination.countryName

            // Generate travel news
            addNewsItem("${destination.countryName} ülkesine yeni scouting turu başladı. Seyahat maliyeti: €${actualTravelCost.toInt()}, Enerji: -${destination.energyCost}", "BÖLGESEL")

            // Automatically discover a subset of 80 players in this country
            var discoveredCount = 0
            _players.value = _players.value.map { player ->
                if (player.nationality == destination.countryName && !player.isDiscovered && discoveredCount < 80) {
                    discoveredCount++
                    player.copy(isDiscovered = true)
                } else player
            }
            triggerAutoSave()
            return true
        }
        return false
    }

    override fun createDraftReport(player: Player) {
        val alreadyExists = _reports.value.any { it.player.id == player.id && it.status == ReportStatus.DRAFT }
        if (!alreadyExists) {
            val newReport = ScoutReport(
                id = UUID.randomUUID().toString(),
                player = player,
                status = ReportStatus.DRAFT,
                evaluatedTechnical = player.technical,
                evaluatedPhysical = player.physical,
                evaluatedMental = player.mental,
                qualityScore = calculateQuality(player.technical, player.physical, player.mental, player)
            )
            _reports.value = listOf(newReport) + _reports.value
            triggerAutoSave()
        }
    }

    override fun updateDraftRatings(reportId: String, tech: Int, phys: Int, mental: Int, comments: String) {
        _reports.value = _reports.value.map { report ->
            if (report.id == reportId && report.status == ReportStatus.DRAFT) {
                val score = calculateQuality(tech, phys, mental, report.player)
                report.copy(
                    evaluatedTechnical = tech,
                    evaluatedPhysical = phys,
                    evaluatedMental = mental,
                    qualityScore = score,
                    comments = comments
                )
            } else report
        }
        triggerAutoSave()
    }

    private fun calculateQuality(tech: Int, phys: Int, mental: Int, player: Player): Int {
        // Calculate difference from actual stats (lower difference means more accurate report)
        val diff = abs(tech - player.technical) + abs(phys - player.physical) + abs(mental - player.mental)
        // Max diff is 20 * 3 = 60. Accuracy percentage:
        val accuracy = 100 - (diff * 1.5).toInt()
        return accuracy.coerceIn(40, 100)
    }

    override fun submitReport(reportId: String, clubId: String): Boolean {
        val report = _reports.value.find { it.id == reportId && it.status == ReportStatus.DRAFT } ?: return false
        val club = _clubs.value.find { it.id == clubId } ?: return false

        _reports.value = _reports.value.map { r ->
            if (r.id == reportId) {
                r.copy(status = ReportStatus.SUBMITTED, targetClubId = clubId, submittedAt = _currentDate.value)
            } else r
        }

        // Travel news and logs
        addNewsItem("${club.name} kulübüne ${report.player.name} için hazırlanan scout raporu gönderildi.", "TRANSFER")
        triggerAutoSave()
        return true
    }

    override fun togglePlayerWatchlist(playerId: String) {
        _players.value = _players.value.map { player ->
            if (player.id == playerId) {
                val newWatchlist = !player.isWatchlisted
                val statusText = if (newWatchlist) "takip listesine eklendi" else "takip listesinden çıkarıldı"
                addNewsItem("TAKİP LİSTESİ: ${player.name} $statusText.", "GÖZLEM")
                player.copy(isWatchlisted = newWatchlist)
            } else player
        }
        triggerAutoSave()
    }

    override fun advanceDay() {
        val profileVal = _profile.value
        if (profileVal.isBankrupt) {
            addNewsItem("HATA: İflas durumundasınız! Gün ilerletemezsiniz. Lütfen kariyerinizi sıfırlayın.", "KARİYER")
            return
        }

        // Increase calendar
        val days = listOf(
            "12 Mayıs 2025", "13 Mayıs 2025", "14 Mayıs 2025", "15 Mayıs 2025",
            "16 Mayıs 2025", "17 Mayıs 2025", "18 Mayıs 2025", "19 Mayıs 2025"
        )
        val nextDayIndex = (_currentDayIndex.value + 1) % days.size
        _currentDayIndex.value = nextDayIndex
        _currentDate.value = days[nextDayIndex]

        // Advance matches: simulate match hours reducing
        _matches.value = _matches.value.map { match ->
            val newHours = match.hoursRemaining - 24
            match.copy(hoursRemaining = newHours)
        }.filter { match ->
            if (match.hoursRemaining <= 0) {
                // Generate simulated match score news
                val homeScore = Random.nextInt(0, 4)
                val awayScore = Random.nextInt(0, 4)
                addNewsItem("CANLI MAÇ SONUCU: ${match.homeTeam} $homeScore - $awayScore ${match.awayTeam} (${match.leagueName})", "MAÇ SONUCU")
                false // remove match
            } else true
        }

        // If no matches, generate new ones
        if (_matches.value.isEmpty()) {
            _matches.value = listOf(
                UpcomingMatch("m_new1", 12, "Sporting CP B", "Porto B", "Liga Portugal 2"),
                UpcomingMatch("m_new2", 18, "Galatasaray U21", "Fenerbahçe U21", "U21 Süper Lig"),
                UpcomingMatch("m_new3", 30, "Boca Juniors B", "River Plate U20", "Superliga U20")
            )
        }

        // Profile updates: Daily fee €250 + hired staff salaries deducted
        val staffList = _staff.value
        val hiredStaff = staffList.filter { it.isHired }
        val dailyStaffSalaries = hiredStaff.sumOf { it.salary }
        val totalDeduction = 250.0 + dailyStaffSalaries
        val newBalance = (profileVal.balance - totalDeduction).coerceAtLeast(0.0)
        val newEnergy = profileVal.maxEnergy

        if (dailyStaffSalaries > 0.0) {
            addNewsItem("MAAŞ ÖDEMESİ: Ekibinizdeki ${hiredStaff.size} çalışana toplam €${dailyStaffSalaries.toInt()} günlük maaş ödendi.", "KARİYER")
        }
        
        // Evaluate submitted reports
        var xpGain = 0
        var reputationGain = 0
        var bonusMoney = 0.0

        val updatedReports = _reports.value.map { report ->
            if (report.status == ReportStatus.SUBMITTED) {
                val targetClub = _clubs.value.find { it.id == report.targetClubId }
                // Accept criteria: if report quality is good (>75) and matches club needed position
                val posMatches = targetClub?.neededPosition == report.player.position
                val qualityIsGood = report.qualityScore >= 75
                
                if (posMatches && qualityIsGood) {
                    xpGain += 800
                    reputationGain += 5
                    bonusMoney += 15000.0
                    
                    // Add inbox message
                    addInboxMessage(
                        sender = targetClub.name,
                        subject = "Rapor Kabul Edildi: ${report.player.name}",
                        body = "Tebrikler! ${report.player.name} için hazırladığınız rapor teknik heyetimiz tarafından incelendi ve transfer girişimlerine başlama kararı aldık. Ödemeniz hesabınıza aktarılmıştır.",
                        timestamp = _currentDate.value
                    )
                    report.copy(status = ReportStatus.ACCEPTED)
                } else {
                    reputationGain -= 2
                    addInboxMessage(
                        sender = targetClub?.name ?: "Kulüp",
                        subject = "Rapor Reddedildi: ${report.player.name}",
                        body = "Maalesef, gönderdiğiniz rapor kadro planlamamızla uyuşmamaktadır veya oyuncunun potansiyeli kulüp kriterlerimizin altında kalmıştır.",
                        timestamp = _currentDate.value
                    )
                    report.copy(status = ReportStatus.REJECTED)
                }
            } else report
        }

        _reports.value = updatedReports

        // Process XP level up
        var currentXp = profileVal.xp + xpGain
        var currentLevel = profileVal.level
        var maxXp = profileVal.maxXp
        if (currentXp >= maxXp) {
            currentLevel += 1
            currentXp -= maxXp
            maxXp = (maxXp * 1.2).toInt() // increase xp bracket
            addNewsItem("KUTLAMA: ${profileVal.name} seviye atladı! Yeni Seviye: $currentLevel", "KARİYER")
        }

        val finalBalance = newBalance + bonusMoney
        val isBankrupt = finalBalance <= 0.0

        _profile.value = profileVal.copy(
            balance = finalBalance,
            energy = newEnergy,
            xp = currentXp,
            level = currentLevel,
            maxXp = maxXp,
            reputation = (profileVal.reputation + reputationGain).coerceIn(0, 100),
            reputationChange = reputationGain,
            isBankrupt = isBankrupt
        )

        if (isBankrupt) {
            addNewsItem("İFLAS: Bütçeniz tamamen tükendi ve ajansınız iflas etti! Lütfen yeni kariyere başlayın.", "KARİYER")
        }

        // Occasionally generate new messages/opportunities
        if (Random.nextDouble() < 0.4) {
            generateOpportunityMessage()
        }
        triggerAutoSave()
    }

    private fun generateOpportunityMessage() {
        val senders = listOf("Galatasaray Scout Departmanı", "Ajax Futbol Akademisi", "Sporting CP B")
        val sender = senders.random()
        val subjects = listOf("Gözlem Talebi", "Genç Yetenek Önerisi", "Kadromuz İçin Oyuncu")
        val subject = subjects.random()
        val bodies = listOf(
            "Merhaba, kadromuza genç bir takviye yapmak istiyoruz. Bize Arjantin pazarından önerebileceğiniz yüksek potansiyelli MDO veya SAN oyuncusu var mıdır?",
            "Akademimiz için yeni oyuncular tarıyoruz. Raporlarınızı bekliyoruz.",
            "Sol bek pozisyonuna acil takviye ihtiyacımız var. U20 yaş grubundaki oyuncuları değerlendirmek üzere raporlarınızı beklemekteyiz."
        )
        val body = bodies.random()

        addInboxMessage(sender, subject, body, _currentDate.value)
        addNewsItem("YENİ GÖREV: Kulüplerden yeni bir scout talebi ulaştı.", "GÖREV")
    }

    private fun addNewsItem(text: String, category: String) {
        _news.value = listOf(NewsItem(text, category)) + _news.value.take(15) // Keep last 15 items
    }

    private fun addInboxMessage(sender: String, subject: String, body: String, timestamp: String) {
        val newMsg = InboxMessage(UUID.randomUUID().toString(), sender, subject, body, false, timestamp)
        _messages.value = listOf(newMsg) + _messages.value
    }

    override fun setupProfile(name: String, agencyName: String, nationality: String, flagCode: String, specialtyBonus: String, scoutingMode: ScoutingMode) {
        val title = when (specialtyBonus) {
            "TEKNİK" -> "Teknik Gözlemci"
            "FİZİKSEL" -> "Fiziksel Analist"
            else -> "Taktik Dehası"
        }
        val bonusBalance = when (specialtyBonus) {
            "TEKNİK" -> 60000.0
            "FİZİKSEL" -> 55000.0
            else -> 50000.0
        }
        val bonusRep = when (specialtyBonus) {
            "TEKNİK" -> 15
            "TAKTİK" -> 20
            else -> 10
        }
        val bonusEnergy = when (specialtyBonus) {
            "FİZİKSEL" -> 120
            else -> 100
        }
        _profile.value = ScoutProfile(
            name = name,
            title = title,
            agencyName = agencyName,
            nationality = nationality,
            flagCode = flagCode,
            isSetup = true,
            level = 1,
            xp = 0,
            maxXp = 1000,
            energy = bonusEnergy,
            maxEnergy = bonusEnergy,
            balance = bonusBalance,
            reputation = bonusRep,
            reputationChange = 0,
            scoutingMode = scoutingMode,
            backgroundOpacity = 0.5f
        )
        triggerAutoSave()
    }

    override fun resetProfile() {
        _profile.value = ScoutProfile()
        _reports.value = emptyList()
        _currentDate.value = "12 Mayıs 2025"
        _currentDayIndex.value = 0
        _currentActiveCountry.value = "Brezilya"
        setupInitialData()
        triggerAutoSave()
    }

    override fun cancelReset() {
        _profile.value = _profile.value.copy(isSetup = true)
    }

    override fun updateBackgroundOpacity(opacity: Float) {
        _profile.value = _profile.value.copy(backgroundOpacity = opacity)
        triggerAutoSave()
    }

    override fun updateScoutingMode(mode: ScoutingMode) {
        _profile.value = _profile.value.copy(scoutingMode = mode)
        triggerAutoSave()
    }

    override fun updateSoundEnabled(enabled: Boolean) {
        _profile.value = _profile.value.copy(soundEnabled = enabled)
        triggerAutoSave()
    }

    override fun hireStaff(staffId: String): Boolean {
        val currentProfile = _profile.value
        val staffList = _staff.value
        val staffMember = staffList.find { it.id == staffId } ?: return false

        if (currentProfile.level >= staffMember.requiredLevel && !currentProfile.hiredStaffIds.contains(staffId)) {
            val updatedHired = currentProfile.hiredStaffIds + staffId
            _profile.value = currentProfile.copy(hiredStaffIds = updatedHired)
            _staff.value = staffList.map {
                if (it.id == staffId) it.copy(isHired = true) else it
            }
            addNewsItem("EKİP GÜNCELLEMESİ: ${staffMember.title} ${staffMember.name} işe alındı.", "KARİYER")
            triggerAutoSave()
            return true
        }
        return false
    }

    override fun fireStaff(staffId: String) {
        val currentProfile = _profile.value
        val staffList = _staff.value
        val staffMember = staffList.find { it.id == staffId } ?: return

        if (currentProfile.hiredStaffIds.contains(staffId)) {
            val updatedHired = currentProfile.hiredStaffIds - staffId
            _profile.value = currentProfile.copy(hiredStaffIds = updatedHired)
            _staff.value = staffList.map {
                if (it.id == staffId) it.copy(isHired = false) else it
            }
            addNewsItem("EKİP GÜNCELLEMESİ: ${staffMember.title} ${staffMember.name} işten çıkarıldı.", "KARİYER")
            triggerAutoSave()
        }
    }

    private fun generateUnlicensedPlayers(): List<Player> {
        val random = java.util.Random(42)
        val playersList = mutableListOf<Player>()

        val predefined = listOf(
            Player(
                id = "p1", name = "João Pedro", age = 19, position = "SAN",
                nationality = "Brezilya", flagCode = "br", currentClub = "São Paulo FC", leagueName = "Brasileirão",
                marketValue = 8500000.0, overallRating = 74, potentialRating = 87, compatibility = 85,
                isDiscovered = true, technical = 16, physical = 14, mental = 13, riskScore = 15, imageIndex = 1,
                managingAgency = "Mendes Sports", watchingClubs = listOf("Real Madrid", "Arsenal")
            ),
            Player(
                id = "p2", name = "Andrés Gómez", age = 17, position = "MDO",
                nationality = "Arjantin", flagCode = "ar", currentClub = "River Plate B", leagueName = "Superliga",
                marketValue = 4200000.0, overallRating = 68, potentialRating = 82, compatibility = 72,
                isDiscovered = true, technical = 14, physical = 13, mental = 15, riskScore = 28, imageIndex = 2,
                managingAgency = "Ligtas Agency", watchingClubs = listOf("Marseille", "Ajax")
            ),
            Player(
                id = "p3", name = "Samuel Ntoto", age = 18, position = "STP",
                nationality = "Fransa", flagCode = "fr", currentClub = "Marseille Olymp", leagueName = "Ligue 1",
                marketValue = 6800000.0, overallRating = 71, potentialRating = 84, compatibility = 68,
                isDiscovered = true, technical = 11, physical = 17, mental = 14, riskScore = 32, imageIndex = 3,
                managingAgency = "First Star Management", watchingClubs = listOf("Manchester Blue", "Lyon")
            )
        )
        playersList.addAll(predefined)

        val firstNames = mapOf(
            "tr" to listOf("Emir", "Kerem", "Arda", "Yusuf", "Semih", "Cengiz", "Merih", "Çağlar", "Uğurcan", "Altay", "Ferdi", "Orkun", "Enes", "Kenan", "Barış", "İrfan", "Okay", "Salih", "Kaan", "Can"),
            "br" to listOf("João", "Victor", "Gabriel", "Lucas", "Matheus", "Pedro", "Felipe", "Marcos", "Bruno", "Rodrigo", "Vinicius", "Neymaro", "Ronaldo", "Ronaldinho", "Kakinho", "Alissom", "Edersom", "Casemiro", "Rodryqo", "Martinelli"),
            "ar" to listOf("Lionel", "Angel", "Lautaro", "Enzo", "Julian", "Rodrigo", "Alexis", "Cristian", "Nahuel", "Emiliano", "Lisandro", "Nicolas", "Leandro", "Guido", "Exequiel", "Thiago", "Giovani", "Lucas", "Alejandro", "Mauro"),
            "fr" to listOf("Kylian", "Antoine", "Olivier", "Ousmane", "Kingsley", "Marcus", "Adrien", "Aurelien", "Eduardo", "Theo", "Lucas", "Benjamin", "Dayot", "Ibrahima", "William", "Jules", "Mike", "Brice", "Alphonse", "N'Golo"),
            "gb" to listOf("Harry", "Jude", "Bukayo", "Phil", "Marcus", "Declan", "Jordan", "Jack", "Kieran", "John", "Kyle", "Aaron", "Conor", "Trent", "Reece", "Mason", "James", "Bellingem", "Kaneo", "Fodeno")
        )

        val lastNames = mapOf(
            "tr" to listOf("Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Yıldız", "Öztürk", "Aydın", "Özdemir", "Arslan", "Doğan", "Kılıç", "Aslan", "Çetin", "Kara", "Koç", "Kurt", "Özkan", "Şen", "Acar"),
            "br" to listOf("Silva", "Santos", "Souza", "Oliveira", "Pereira", "Lima", "Carvalho", "Ferreira", "Rodrigues", "Almeida", "Costa", "Gomes", "Martins", "Araujo", "Alves", "Barbosa", "Melo", "Cardoso", "Teixeira", "Ribeiro"),
            "ar" to listOf("Gonzalez", "Rodriguez", "Gomez", "Fernandez", "Lopez", "Diaz", "Martinez", "Perez", "Romero", "Sanchez", "Alvarez", "Torres", "Ruiz", "Ramirez", "Flores", "Acosta", "Benitez", "Medina", "Scaloni", "Dybala"),
            "fr" to listOf("Martin", "Bernard", "Thomas", "Petit", "Robert", "Richard", "Durand", "Dubois", "Moreau", "Laurent", "Simon", "Michel", "Leroy", "Roux", "David", "Bertrand", "Garnier", "Faure", "Lefevre", "Griezmann"),
            "gb" to listOf("Smith", "Jones", "Taylor", "Brown", "Williams", "Wilson", "Johnson", "Davies", "Robinson", "Wright", "Thompson", "Evans", "Walker", "White", "Roberts", "Green", "Hall", "Wood", "Harris", "Bellingem")
        )

        val nationalities = listOf(
            Pair("Türkiye", "tr"),
            Pair("Brezilya", "br"),
            Pair("Arjantin", "ar"),
            Pair("Fransa", "fr"),
            Pair("İngiltere", "gb")
        )

        val leagues = listOf(
            Triple("Süper Lig", "Türkiye", listOf("Galata Sarayı", "Fener Bahçesi", "Beşik Taş", "Trabzon Spor", "Başak Şehir", "Kasım Paşa", "Sivas Spor", "Antalya Spor")),
            Triple("Brasileirão", "Brezilya", listOf("Flamenqo", "Palmeiras B", "São Paulo FC", "Corintians", "Gremio Porto", "Fluminense RJ", "Santos FC", "Cruzeiro")),
            Triple("Superliga", "Arjantin", listOf("Boca Juniors B", "River Plate B", "Racing Club", "Independiente", "San Lorenzo", "Estudiantes LP")),
            Triple("Ligue 1", "Fransa", listOf("Paris SG B", "Marseille Olymp", "Monaco ASM", "Lyon Olymp", "Lille OSC", "Nice OGC")),
            Triple("Premier League", "İngiltere", listOf("Manchester Red", "Manchester Blue", "London Cannons", "Merseyside Red", "London Lilywhites", "Chelsea Blues"))
        )

        val positions = listOf("SAN", "SLA", "SLB", "OOS", "MDO", "MC", "STP", "SLK", "SĞK", "KL")

        val agencies = listOf("Mendes Sports", "Elite Player Group", "TR Talent", "Universal Football", "Pini Arena", "Base Soccer", "Gol International", "Stellar Group")
        val possibleWatchingClubs = listOf("Real Madrid", "Arsenal", "Galatasaray", "Fenerbahçe", "Beşiktaş", "Manchester Red", "Manchester Blue", "Chelsea Blues", "Paris SG B", "Monaco ASM", "Boca Juniors B", "River Plate B", "Ajax")

        for (i in 4..15200) {
            val nat = nationalities[random.nextInt(nationalities.size)]
            val country = nat.first
            val code = nat.second

            val fns = firstNames[code]!!
            val lns = lastNames[code]!!
            var pName = fns[random.nextInt(fns.size)] + " " + lns[random.nextInt(lns.size)]

            if (i % 100 == 0) {
                pName = when (code) {
                    "br" -> listOf("Rolando", "Neymaro", "Ronaldinho", "Kakinho")[random.nextInt(4)]
                    "ar" -> listOf("Mesi", "Di Maria", "Maradona")[random.nextInt(3)]
                    "fr" -> listOf("Mbaape", "Benzemo")[random.nextInt(2)]
                    "gb" -> listOf("Kaneo", "Bellingem", "Fodeno")[random.nextInt(3)]
                    else -> pName
                }
            }

            val pos = positions[random.nextInt(positions.size)]
            val age = 16 + random.nextInt(8)

            val league = leagues[random.nextInt(leagues.size)]
            val club = league.third[random.nextInt(league.third.size)]

            val technical = 8 + random.nextInt(13)
            val physical = 8 + random.nextInt(13)
            val mental = 8 + random.nextInt(13)

            // Generate OVR and POT ratings
            val overallRating = 55 + random.nextInt(26) // 55 to 80
            val potentialRating = overallRating + random.nextInt(16) // OVR to OVR+15

            val valBase = (potentialRating * 3.5) + (technical + physical + mental) / 3.0
            val marketValue = Math.round(Math.pow(valBase, 2.2) * 1500) * 10.0

            val compatibility = 40 + random.nextInt(56)
            val riskScore = 5 + random.nextInt(46)

            // Select 1 to 3 random watching clubs
            val watchingCount = random.nextInt(4) // 0 to 3 clubs
            val watching = mutableListOf<String>()
            for (j in 0 until watchingCount) {
                val c = possibleWatchingClubs[random.nextInt(possibleWatchingClubs.size)]
                if (!watching.contains(c)) watching.add(c)
            }

            val agency = agencies[random.nextInt(agencies.size)]

            playersList.add(
                Player(
                    id = "p$i",
                    name = pName,
                    age = age,
                    position = pos,
                    nationality = country,
                    flagCode = code,
                    currentClub = club,
                    leagueName = league.first,
                    marketValue = marketValue,
                    overallRating = overallRating,
                    potentialRating = potentialRating,
                    compatibility = compatibility,
                    isDiscovered = false,
                    technical = technical,
                    physical = physical,
                    mental = mental,
                    riskScore = riskScore,
                    imageIndex = 1 + random.nextInt(10),
                    managingAgency = agency,
                    watchingClubs = watching
                )
            )
        }
        return playersList
    }

    private fun generateMasterStaffList(): List<StaffMember> {
        val categories = listOf("Gözlem", "Analiz", "İstihbarat", "Finans")
        val specialties = listOf("STATS", "OVR", "AGENCY", "FINANCE")
        
        val names = listOf(
            "Ahmet Yılmaz", "Can Demir", "Mehmet Kaya", "Ali Çelik", "Mustafa Şahin",
            "Bülent Özkan", "Burak Aslan", "Cem Yıldız", "Deniz Aydın", "Efe Şen",
            "Fatih Kurt", "Hakan Koç", "İbrahim Öztürk", "Murat Arslan", "Onur Kılıç",
            "Serkan Doğan", "Umut Acar", "Volkan Kara", "Yiğit Köse", "Alperen Avcı",
            "Carlos Silva", "Gabriel Santos", "Lucas Souza", "Matheus Lima", "Bruno Gomes",
            "Lionel Gomez", "Enzo Fernandez", "Kylian Martin", "Adrien Leroy", "Jude Smith",
            "Harry Walker", "Phil Davies", "Jack Wright", "Bukayo Taylor", "Mason Green",
            "Selim Çetin", "Engin Aksoy", "Oktay Bulut", "Eren Güler", "Mert Yalçın"
        )

        val titles = mapOf(
            "Gözlem" to listOf(
                "Stajyer Gözlemci", "Gençlik Gözlemcisi", "Bölgesel Tarayıcı", 
                "Kıdemli Scout", "Uluslararası Gözlemci", "Yetenek Avcısı", 
                "Scout Müdürü", "Transfer Danışmanı", "Gözlem Şefi", "Baş Scout"
            ),
            "Analiz" to listOf(
                "Veri Giriş Elemanı", "İstatistik Asistanı", "Performans Analisti", 
                "Veri Analisti", "Kıdemli Analist", "Maç Analiz Uzmanı", 
                "Taktik Analisti", "Baş Analist", "Yapay Zeka Analiz Şefi", "Analiz Direktörü"
            ),
            "İstihbarat" to listOf(
                "Haber Takipçisi", "Ajan Temsilcisi", "Transfer Casusu", 
                "Medya Analisti", "Kulüp Casusu", "İlişkiler Sorumlusu", 
                "Gizli İstihbarat Sorumlusu", "İstihbarat Şefi", "Müzakere Danışmanı", "İstihbarat Direktörü"
            ),
            "Finans" to listOf(
                "Muhasebe Stajyeri", "Bütçe Asistanı", "Gider Denetçisi", 
                "Finansal Planlamacı", "Maliyet Uzmanı", "Sözleşme Analisti", 
                "Kıdemli Muhasebeci", "Bütçe Yöneticisi", "Finans Şefi", "Finans Direktörü"
            )
        )

        val descriptions = mapOf(
            "Gözlem" to listOf(
                "Temel oyuncu teknik statlarının bir kısmını görmenizi sağlar.",
                "Oyuncunun teknik ve fiziksel özelliklerini açar.",
                "Oyuncu teknik, fiziksel ve mental statlarını gösterir.",
                "Teknik, fiziksel ve mental özelliklerdeki belirsizliği giderir.",
                "Yetenek statlarının tamamını net bir şekilde açar."
            ),
            "Analiz" to listOf(
                "OVR/POT reytinglerindeki belirsizliği azaltır (+/- 4 aralık).",
                "OVR/POT reytinglerindeki belirsizliği azaltır (+/- 3 aralık).",
                "OVR/POT reytinglerindeki belirsizliği azaltır (+/- 2 aralık).",
                "OVR/POT reytinglerindeki belirsizliği azaltır (+/- 1 aralık).",
                "Oyuncuların tam OVR ve POT reytinglerini doğrudan açar."
            ),
            "İstihbarat" to listOf(
                "Oyuncunun temsilci ajans bilgisini görmenizi sağlar.",
                "Oyuncuyu izleyen diğer kulüplerin bir kısmını görmenizi sağlar.",
                "Oyuncuyu izleyen tüm kulüpleri ve temsilci ajansı açar.",
                "Rakip kulüplerin oyuncu için yapacağı olası teklifleri fısıldar.",
                "Tüm temsilci, ajans ve rakip kulüp istihbaratını eksiksiz açar."
            ),
            "Finans" to listOf(
                "Seyahat maliyetlerini %10 oranında azaltır.",
                "Seyahat maliyetlerini %20 oranında azaltır.",
                "Seyahat maliyetlerini %30 oranında azaltır.",
                "Seyahat maliyetlerini %40 oranında azaltır.",
                "Seyahat maliyetlerini %50 oranında azaltır."
            )
        )

        val list = mutableListOf<StaffMember>()
        for (i in 0 until 40) {
            val catIndex = i % 4
            val category = categories[catIndex]
            val specialty = specialties[catIndex]
            
            val titleIdx = (i / 4) % 10
            val title = titles[category]?.get(titleIdx) ?: "Eleman"

            val requiredLevel = (i / 4) + 1
            
            val salary = 100.0 + (requiredLevel * 80.0)

            val descIdx = ((requiredLevel - 1) / 2).coerceIn(0, 4)
            val description = descriptions[category]?.get(descIdx) ?: "Ekip üyesi."

            list.add(
                StaffMember(
                    id = "staff_$i",
                    name = names[i % names.size],
                    category = category,
                    title = title,
                    description = description,
                    requiredLevel = requiredLevel,
                    salary = salary,
                    specialty = specialty,
                    isHired = false
                )
            )
        }
        return list
    }

    private var appContext: android.content.Context? = null

    override fun initContext(context: android.content.Context) {
        appContext = context.applicationContext
        loadGame(context)
    }

    private fun triggerAutoSave() {
        appContext?.let { saveGame(it) }
    }

    override fun saveGame(context: android.content.Context) {
        try {
            val file = java.io.File(context.filesDir, "save_career.json")
            val pList = _players.value
            val data = SaveGameData(
                profile = _profile.value,
                reports = _reports.value,
                messages = _messages.value,
                news = _news.value,
                currentDate = _currentDate.value,
                currentDayIndex = _currentDayIndex.value,
                currentActiveCountry = _currentActiveCountry.value,
                discoveredPlayerIds = pList.filter { it.isDiscovered }.map { it.id },
                watchlistedPlayerIds = pList.filter { it.isWatchlisted }.map { it.id },
                hiredStaffIds = _profile.value.hiredStaffIds,
                visitedDestinationNames = _destinations.value.filter { it.isVisited }.map { it.countryName },
                matches = _matches.value
            )
            val jsonString = kotlinx.serialization.json.Json.encodeToString(data)
            file.writeText(jsonString)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    override fun loadGame(context: android.content.Context) {
        CoroutineScope(Dispatchers.Default).launch {
            while (_players.value.isEmpty()) {
                kotlinx.coroutines.delay(10)
            }
            try {
                val file = java.io.File(context.filesDir, "save_career.json")
                if (file.exists()) {
                    val jsonString = file.readText()
                    val data = kotlinx.serialization.json.Json.decodeFromString<SaveGameData>(jsonString)
                    
                    _profile.value = data.profile
                    _reports.value = data.reports
                    _messages.value = data.messages
                    _news.value = data.news
                    _currentDate.value = data.currentDate
                    _currentDayIndex.value = data.currentDayIndex
                    _currentActiveCountry.value = data.currentActiveCountry
                    _matches.value = data.matches

                    _destinations.value = _destinations.value.map { dest ->
                        dest.copy(isVisited = data.visitedDestinationNames.contains(dest.countryName))
                    }

                    _staff.value = _staff.value.map { staff ->
                        staff.copy(isHired = data.hiredStaffIds.contains(staff.id))
                    }

                    _players.value = _players.value.map { player ->
                        player.copy(
                            isDiscovered = data.discoveredPlayerIds.contains(player.id),
                            isWatchlisted = data.watchlistedPlayerIds.contains(player.id)
                        )
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }
}

@Serializable
data class SaveGameData(
    val profile: ScoutProfile,
    val reports: List<ScoutReport>,
    val messages: List<InboxMessage>,
    val news: List<NewsItem>,
    val currentDate: String,
    val currentDayIndex: Int,
    val currentActiveCountry: String,
    val discoveredPlayerIds: List<String>,
    val watchlistedPlayerIds: List<String>,
    val hiredStaffIds: List<String>,
    val visitedDestinationNames: List<String>,
    val matches: List<UpcomingMatch>
)
