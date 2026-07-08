# Prospecta - Football Scouting Simulator

Prospecta is a next-generation, immersive football scouting simulation built entirely with Kotlin and Jetpack Compose. In Prospecta, you step away from the traditional coach or manager perspective and dive deep into the professional world of talent identification. As a professional scout, you travel across regions, analyze rising talents ("wonderkids"), manage your agency network, write detailed rating reports, and trade your insights with elite client clubs to build a scouting empire.

---

## Table of Contents
1. [Core Gameplay Features](#core-gameplay-features)
2. [Technical Architecture](#technical-architecture)
3. [Interface & Layout Design](#interface--layout-design)
4. [Animations & Audio Engine](#animations--audio-engine)
5. [Prerequisites & Build Instructions](#prerequisites--build-instructions)
6. [Project Structure](#project-structure)
7. [Gitignore & License](#gitignore--license)

---

## Core Gameplay Features

### 1. Character & Agency Setup
When you begin a new career, the setup flow walks you through creating your scout profile:
* **Identity**: Define your scout name and your scouting agency/company.
* **Nationality**: Choose from nations such as Turkey, Brazil, Argentina, France, and England.
* **Specialization**: Select a core specialty to gain permanent status boosts:
  - **Technical Scout**: Specializes in technical attributes and ratings.
  - **Physical Analyst**: Specializes in physical conditioning and risk scores.
  - **Tactical Genius**: Specializes in tactical integration and compatibility ratings.
* **Input Comfort**: Fully optimized with IME soft-keyboard padding (`imePadding`) preventing layout overlaps in landscape orientation.

### 2. World Map & Global Travel
Explore the world map to search for young prospects:
* Travel to scouting zones (e.g. Turkey, Brazil, Argentina, France, England).
* Manage your travel budget and level limitations.
* Toggling between regional searches triggers news stories and scouts new players into your database.

### 3. Comprehensive Player Database
* **Filtering & Searching**: Search players by name or filter via key playing positions (`HEPSİ`, `SAN` - Striker, `MDO` - Defensive Midfielder, `STP` - Center Back, `SLA` - Left Wing, `OOS` - Attacking Midfielder).
* **Responsive Detail Card**: Inspect players inside a fully scrollable, responsive panel featuring:
  - Technical, physical, and mental rating grids (0-20 scale).
  - Exact or estimated rating spans (e.g., OVR: 68-76 or precise OVR: 72) based on hired staff.
  - Value estimates, agent details, and a mini-radar chart visualizing player capacity.
  - Historic season-by-season statistics (matches, goals, assists) from previous seasons.

### 4. Staff Management System
Hire expert staff members to unlock premium statistics and data fields on players:
* **OVR Scout**: Unlocks exact Player Overall (OVR) and Potential (POT) ratings.
* **Stats Analyst**: Unlocks technical/physical/mental attributes and details the radar chart.
* **Agency Network Representative**: Unlocks agency/contract representation info and competitor interest.

### 5. Report Editor & Club Trade
* Build draft reports on monitored players.
* Adjust ratings, provide detailed summary comments, and select a partner club to submit.
* Earning recommendations increases scout XP and provides agency revenue.

---

## Technical Architecture

* **UI Framework**: Jetpack Compose using Material 3 layouts.
* **Architecture Pattern**: MVVM (Model-View-ViewModel) with `StateFlow` bindings ensuring reactive UI updates when the date changes or budgets are updated.
* **Navigation**: Modern declarative structure using Compose Navigation3 (`rememberNavBackStack`, `NavDisplay`).
* **Design System**: Fully themed under `ProspectaTheme` utilizing CSS-like state flows:
  - `DeepPitchGray` (`#16181E`): Primary surface color theme.
  - `MutedGold` (`#C9A24B`): Elite secondary branding details.
  - `AccentYellow` (`#FFFFD23F`): Modern, high-visibility action color replacing previous green tones.
  - `SidebarGradientStart` & `SidebarGradientEnd`: Dark slate gray tones establishing visual sidebar depth.

---

## Interface & Layout Design

The interface is custom-tailored for mobile screen landscape ratios:
* **Left Sidebar Navigation**: Compact sidebar featuring key shortcuts (Home, Map, Scouting, Staff, Reports, Clubs, Inbox, Settings) with badges for unread mail.
* **Top Header Info Bar**: Tracks level badges, current scout XP progression bar, energy, balance (financial assets), reputation, unread alerts, and settings.
* **Mobile-Responsive Detail Screens**: Scrollable components preventing layout cropping. If a layout exceeds the screen height, it scroll-stacks naturally.

---

## Animations & Audio Engine

* **Cinematic Splash Screen**: Features an elegant, slow fade-in (1800ms) of the logo, a 1200ms delay, followed by a slow fade-out (1500ms).
* **Step Sliding Transitions**: Step changes inside character creation use `AnimatedContent` executing slide-and-fade animations based on navigation direction (left/right sliding).
* **Career Loading Transition**: When starting a career, the music fades out, and a loading overlay displays a custom, rotating gold progress arc (`rememberInfiniteTransition`) paired with pulsing text.
* **Audio Interpolation**: Smoothly fades background tracks in and out over custom durations (e.g. 1500ms to 2000ms) to ensure volume changes are pleasant and professional.

---

## Prerequisites & Build Instructions

### Prerequisites
* Android SDK (API Level 24+)
* Java Development Kit (JDK 17)
* Gradle Wrapper (pre-packaged)

### Building the Debug APK
To build the debug APK using the local JDK:
```bash
# On Windows PowerShell
$env:JAVA_HOME=".\jdk17\jdk-17.0.19+10"; .\gradlew assembleDebug
```
The compiled APK will be generated at:
`.\app\build\outputs\apk\debug\app-debug.apk`

---

## Project Structure
```
Prospecta/
├── app/
│   ├── src/
│   │   └── main/
│   │       ├── AndroidManifest.xml
│   │       ├── java/com/example/prospecta/
│   │       │   ├── MainActivity.kt         # Handles Audio Engine, Lifecycle & Window Insets
│   │       │   ├── Navigation.kt           # Nav3 Stack Setup
│   │       │   ├── NavigationKeys.kt       # Navigation Dest Keys
│   │       │   ├── theme/                  # Design Tokens & Color Palettes
│   │       │   │   ├── Color.kt
│   │       │   │   ├── Theme.kt
│   │       │   │   └── Type.kt
│   │       │   └── ui/
│   │       │       ├── components/         # Custom Controls (Pills, Charts, Progress Indicators)
│   │       │       │   └── Components.kt
│   │       │       └── main/
│   │       │           ├── MainScreen.kt   # Core Frame (Sidebar, Header, Section Swapper)
│   │       │           └── screens/        # Modular Game Screens (Scouting, Map, Home, Settings...)
│   │       └── res/                        # Audio Raw Tracks & Image Assets
└── build.gradle.kts                        # Gradle configurations
```

---

## Gitignore & License

### Gitignore Configuration
This repository includes a pre-configured `.gitignore` file that filters out build artifacts, IntelliJ/Android Studio project configurations, Gradle caches, local settings, and operating system junk files (such as `.DS_Store`).

### License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
