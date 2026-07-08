package com.example.prospecta.data

import junit.framework.TestCase.assertEquals
import junit.framework.TestCase.assertTrue
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.delay
import org.junit.Test

class DataRepositoryTest {

    @Test
    fun testInitialState() = runTest {
        val repository = DefaultDataRepository()
        val profile = repository.profile.first()
        
        assertEquals("", profile.name)
        assertEquals(100, profile.energy)
        assertEquals(50000.0, profile.balance)
        assertEquals(false, profile.isSetup)
    }

    @Test
    fun testTravelToDestination() = runTest {
        val repository = DefaultDataRepository()
        while (repository.players.value.isEmpty()) delay(10)
        repository.setupProfile("EMİR YILMAZ", "Serbest Scout", "Türkiye", "tr", "TEKNİK", ScoutingMode.AGENCY_NETWORK)
        val initialProfile = repository.profile.first()
        
        // Find Argentina destination
        val argentina = repository.destinations.first().first { it.countryName == "Arjantin" }
        
        val success = repository.travelTo(argentina)
        assertTrue(success)
        
        val updatedProfile = repository.profile.first()
        assertEquals(initialProfile.balance - argentina.travelCost, updatedProfile.balance)
        assertEquals(initialProfile.maxEnergy - argentina.energyCost, updatedProfile.energy)
        assertEquals("Arjantin", repository.currentActiveCountry.first())
        
        // Discovered players should now contain Argentina players
        val argPlayers = repository.players.first().filter { it.nationality == "Arjantin" }
        assertTrue(argPlayers.isNotEmpty())
        assertTrue(argPlayers.any { it.isDiscovered })
    }

    @Test
    fun testAdvanceDayTick() = runTest {
        val repository = DefaultDataRepository()
        while (repository.players.value.isEmpty()) delay(10)
        repository.setupProfile("EMİR YILMAZ", "Serbest Scout", "Türkiye", "tr", "TEKNİK", ScoutingMode.AGENCY_NETWORK)
        val initialProfile = repository.profile.first()
        val initialDate = repository.currentDate.first()
        
        repository.advanceDay()
        
        val updatedProfile = repository.profile.first()
        // €250 daily cost deducted
        assertEquals(initialProfile.balance - 250.0, updatedProfile.balance)
        // Energy remains 100
        assertEquals(100, updatedProfile.energy)
        // Date changed
        assertTrue(initialDate != repository.currentDate.first())
    }

    @Test
    fun testHireAndFireStaff() = runTest {
        val repository = DefaultDataRepository()
        while (repository.players.value.isEmpty()) delay(10)
        repository.setupProfile("EMİR YILMAZ", "Serbest Scout", "Türkiye", "tr", "TEKNİK", ScoutingMode.FREE_SEARCH)
        
        val staffList = repository.staff.first()
        val affordableStaff = staffList.first { it.requiredLevel <= 1 }
        
        // Hire staff
        val hireSuccess = repository.hireStaff(affordableStaff.id)
        assertTrue(hireSuccess)
        
        val profileAfterHire = repository.profile.first()
        assertTrue(profileAfterHire.hiredStaffIds.contains(affordableStaff.id))
        
        // Advance day should deduct €250 daily fee + staff daily salary
        val expectedBalance = profileAfterHire.balance - 250.0 - affordableStaff.salary
        repository.advanceDay()
        
        val profileAfterAdvance = repository.profile.first()
        assertEquals(expectedBalance, profileAfterAdvance.balance)
        
        // Fire staff
        repository.fireStaff(affordableStaff.id)
        val profileAfterFire = repository.profile.first()
        assertTrue(!profileAfterFire.hiredStaffIds.contains(affordableStaff.id))
    }
}
