[🇫🇷 Version Française](#ia_elite-oscar--copilote-vocal-ia-pour-elite-dangerous-odyssey--horizons) | [🇬🇧 English Version](#ia_elite-oscar--ai-voice-copilot-for-elite-dangerous-odyssey--horizons)

---

# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="32" align="absmiddle"> IA_Elite (Oscar) — Copilote Vocal IA pour Elite Dangerous (Odyssey & Horizons)

[![Release v18.0](https://img.shields.io/badge/Release-v18.0-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![VoiceAttack](https://img.shields.io/badge/VoiceAttack-Compatible-purple.svg)](https://voiceattack.com/)
[![Whisper GPU/CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![OpenAI](https://img.shields.io/badge/Brain-GPT--4o--mini-orange.svg)](https://openai.com/)
[![TTS](https://img.shields.io/badge/TTS-Edge--TTS%20Neural-teal.svg)](https://github.com/rany2/edge-tts)

**IA_Elite** *(dont le copilote par défaut se prénomme **Oscar**, entièrement renommable et personnalisable)* est un copilote vocal intelligent, autonome et sarcastique conçu pour les commandants d'**Elite Dangerous** (*écran plat + Tobii Eye Tracker 5* ou *VR Meta Quest 3*). Connecté en direct à la télémétrie locale du jeu et aux bases galactiques (**Spansh**, **EDSM**, **EDAstro**), il pilote votre vaisseau, votre VRS et votre combinaison à la voix, surveille vos constantes vitales, analyse vos systèmes d'exploration, observe votre écran et vous assiste en temps réel — le tout **sans aucun droit Administrateur** et sans toucher à vos commandes HOTAS.

> 💡 **Budget :** Tous les composants sont **100 % gratuits** (projet open-source, installeur Windows, Faster-Whisper CUDA/CPU, Edge-TTS, HUD, APIs galactiques), à l'exception de **VoiceAttack** (~10–12 € en achat unique) et du crédit prépayé **API OpenAI `gpt-4o-mini`** (~0,05 à 0,15 € par heure de jeu actif).

---

### 📚 Documentation Complète (Tout-en-un)

Toute la documentation (Présentation, Installation guidée par l'installeur, Guide d'utilisation avec exemples concrets, Paramétreur graphique 9 onglets et Tableau complet des 110 actions) est regroupée dans **un seul manuel autonome illustré** :

- 🇫🇷 **[Documentation Complète en Français (DOCUMENTATION_FR.md)](DOCUMENTATION_FR.md)** — *(version PDF illustrée de 43 pages : **[DOCUMENTATION_FR.pdf](DOCUMENTATION_FR.pdf)**)*

---

## ✨ Points forts & Innovations (v18.0)

- **📦 Installateur Windows autonome, Lanceur global & Console de bord 3 colonnes *(Nouveau v18.0)* :** Installez IA_Elite en quelques clics via **`Install_IA_Elite_v18.0.exe`** (zéro droit Administrateur, environnement Python `.venv` isolé, détection auto NVIDIA CUDA ou mode CPU AMD/Intel), configurez l'essentiel grâce à l'**Assistant 3 étapes**, puis pilotez tout depuis le **Lanceur unique `IA_Elite`** et sa **Console de bord en direct** (3 colonnes *Vous avez dit / Réponse / Action exécutée* + tiroir repliable logs bruts).
- **⚙️ Paramétreur Graphique Complet (9 onglets) & `sync_binds` Graphique *(Nouveau v18.0)* :** Personnalisez absolument tout sans jamais éditer de `.json` : clés API testables en direct, profils de personnalités, voix Edge-TTS avec aperçu vocal, HUD Overlay avec test réel 10 s, Vision IA & Mode Photo, navigation proactive, synonymes/Dictée/Épellation, catalogue vaisseaux/VRS (détection 1 clic depuis vos journaux), verrous de sécurité et contrôle `.vap` en lecture seule — accompagné d'un assistant **`sync_binds`** graphique avec détection des collisions de touches par domaine (`_IA_Elite`).
- **🧠 Cerveau Naturel GPT-4o-mini & Sécurité Absolue :** Compréhension fluide de vos phrases en langage naturel grâce aux familles de verbes synonymes (y compris conjugués), distinction stricte *Question vs Commande*, déclenchement automatique d'outils temps réel (analyse FSS, portefeuille d'exploration, commerce, flotte, distances) et **verrous de sécurité configurables** bloquant les actions critiques (`Passer Mode Furtif`, `Larguer Cargaison`) sans ordre explicite.
- **⚡ Reconnaissance Vocale Locale GPU CUDA / CPU Auto (Faster-Whisper) :** Exécutée localement sur votre carte NVIDIA (`large-v3-turbo`, < 0,2 s) avec **bascule automatique en mode CPU** (`small` / `int8`) sur les PC sans GPU NVIDIA (AMD / Intel), vocabulaire Elite Dangerous intégré, marge de fin PTT anti-coupure et filtre anti-hallucination (0 jeton en cas de bruit ambiant).
- **🗣️ Voix Neurale Gratuite & *Barge-in* Instantané (Edge-TTS) :** Voix naturelle Microsoft Neural (`fr-FR-HenriNeural` ou toute autre voix francophone FR/CA/BE/CH) avec **interruption vocale instantanée (< 50 ms)** dès que vous appuyez sur votre bouton PTT (*Push-To-Talk*).
- **🥾 Mode À Pied (Odyssey) Complet & Sécurisé :** Suivi temps réel de l'équipement tenu en main, séparation stricte **Outils vs Armes** (protection anti-toggle, cycle *Outil suivant* limité aux 3 outils de combinaison), bascule sans superposition des **3 roues radiales** (*Inventaire*, *Émoticônes*, *Insight*), *Cellule d'énergie* adaptative (batterie à pied ↔ bouclier en vaisseau) et **alertes de survie autonomes** (Oxygène ≤ 30 % / ≤ 15 %, Santé ≤ 40 %).
- **🖥️ HUD Overlay Transparent (Mode *Sans bordure*) :** Fenêtre holographique `tkinter` sans bordure, transparente aux clics et sans vol de focus (`25 car. × 10 lignes`), pilotable à la voix à **0 jeton** (*« Affiche / Enlève le HUD »*), séparation stricte `HUD` (copilote) vs `ATH` (jeu), voyant micro rouge/vert, effet inclinaison cockpit 3D optionnel et positions mémorisées indépendamment par vue (`cockpit`, `carte_systeme`, `carte_galactique`, `a_pied`).
- **👁️ Vision Hybride (OpenAI / Ollama) & Mode Photo Automatisé :** Dites *« Regarde ! … »* pour faire analyser uniquement la fenêtre d'Elite Dangerous (instruments cockpit avec recadrage ultrawide, plantes Odyssey vérifiées contre votre Codex personnel, nébuleuses filtrées par couleur), ou *« Prends une photo »* (0 jeton) pour sauvegarder un PNG natif propre (`IA_ELITE_AAAA-MM-JJ_HHhMM.png`) en masquant puis rétablissant automatiquement le HUD et l'ATH caméra.
- **🔭 Codex Local, Analyse FSS & Portefeuille Exploration :** Base locale `data/codex_ed.json` (979 nébuleuses/POIs EDAstro+EDSM synchronisés automatiquement, 15 genres exobiologiques, géologie), historique personnel `data/codex_cmdr.json`, analyse FSS triée par pertinence et distance en secondes-lumière (fourchettes Vista Genomics réalistes, matériaux rares, anneaux) et calcul en direct du portefeuille d'exploration non vendu à bord (bonus ×5 vérifié planète par planète).
- **🧭 Navigation Proactive & Rattrapage d'Itinéraire (0 jeton) :** Surveillance temps réel (`0,4 s`) des journaux Elite Dangerous : alertes vocales (boucliers, surchauffe, interdiction, carburant, coque, modules), accueil spontané au retour dans votre système maison, annonces de 1re découverte / EDSM et de Honk sur les nouveaux systèmes, et **rattrapage automatique `NavRoute.json`** via la Carte Galactique quand Odyssey oublie votre route après un débarquement.
- **🎙️ Modes Texte Gratuits (0 jeton consommé) :**
  - **Mode Dictée :** Idéal pour envoyer un message dans le chat en jeu ou sur Discord sans lâcher votre HOTAS (en terminant par *« Envoi »*, avec préservation du presse-papiers Windows).
  - **Mode Épellation :** Pour saisir des noms de systèmes complexes dans la Carte Galactique (lettres normales ou alphabet OTAN/français, gestion explicite du tiret `-`).
- **📊 Commerce, Équipement (Spansh) & Flotte :** Recherche marchande et d'équipement filtrée par taille de PAD avec relance automatique sans limite de distance et copie du système cible dans le presse-papiers ; consultation complète de votre flotte et de ses configurations (`Chantier Naval` + `Loadout`).
- **🔒 Zéro Droit Administrateur & Respect Strict du HOTAS :** Fonctionne intégralement en mode utilisateur normal ; `sync_binds` injecte les touches d'IA_Elite uniquement dans la colonne **Secondaire (`<Secondary>`)** d'une copie dédiée `_IA_Elite` de votre profil `.binds`.

---

## 🗺️ Évolutions & Feuille de route

Le projet évolue activement par grandes étapes structurées :

- **✅ v18.0 *(Disponible)* — Installateur Windows autonome, Console de bord & Paramétreur graphique :** installeur unique sans droit Administrateur (`Install_IA_Elite_v18.0.exe`), assistant de première configuration, Lanceur global, Console de bord 3 colonnes, Paramétreur graphique 9 onglets, `sync_binds` graphique avec détection des collisions par domaine et bascule CPU automatique.
- **🔓 v19.0 *(Prochaine étape)* — Suppression complète de VoiceAttack :** IA_Elite 100 % autonome (zéro logiciel tiers payant), détection directe de votre bouton PTT HOTAS en Python, lecture automatique de votre fichier `.binds` actif et envoi DirectInput natif.
- **🇬🇧 v20.0 — Version anglaise intégrale :** internationalisation complète du copilote (voix, reconnaissance vocale, commandes, prompts, interface déjà préparée i18n, installateur et documentation bilingue FR/EN).
- **🐧 v21.0 — Portage Linux (Steam / Proton) :** rendu possible par la sortie de VoiceAttack en v19, pour permettre aux commandants sous Linux de voler avec IA_Elite.

> [!IMPORTANT]
> 🧪 **Appel aux testeurs — Commandants recherchés !**  
> Nous sommes activement à la recherche de **pilotes volontaires (bêta-testeurs)** pour tester la nouvelle **v18.0** sur différentes configurations matérielles et logicielles (GPU NVIDIA ou AMD/Intel en mode CPU, multi-profils `.binds`, écrans ultrawide ou VR) ainsi que les prochaines étapes (mode sans VoiceAttack v19, version anglaise v20 et portage Linux v21).  
> Si vous souhaitez participer, faire des retours ou signaler un souci, n'hésitez pas à ouvrir une **Issue** sur ce dépôt GitHub !

---

## 🛠️ Prérequis

1. **Système :** Windows 10 ou Windows 11 (64-bit), en mode utilisateur normal (non-Administrateur).
2. **VoiceAttack *(requis en v18)* :** v1.16+ (Steam ou Standalone, licence complète recommandée, **mode Non-Administrateur obligatoire** — vérifié par l'installeur).
3. **Python :** Python **3.10+** *(détecté ou installé automatiquement par `Install_IA_Elite_v18.0.exe` dans un environnement virtuel isolé `.venv`)*.
4. **Carte Graphique :** GPU NVIDIA (GTX 1060 / RTX, 6 Go+ VRAM recommandés avec CUDA pour une transcription < 0,2 s) **ou GPU AMD / Intel** *(bascule automatique en mode CPU)*.
5. **Elite Dangerous :** Mode d'affichage **Sans bordure** (*Borderless*) pour le HUD Overlay et la Vision / Mode Photo.
6. **Clé API OpenAI :** Compte prépayé avec accès à `gpt-4o-mini` (cerveau + Vision OpenAI Direct recommandée).
7. **Optionnels :** Clé API **EDSM** (gratuite) ; **Ollama** (à installer manuellement uniquement si vous souhaitez tester la Vision 100 % locale, *performances visuelles nettement inférieures à OpenAI*).

---

## 📦 Installation en bref

Retrouvez la procédure complète illustrée pas-à-pas et le dépannage dans **[DOCUMENTATION_FR.md (Chapitre 1)](DOCUMENTATION_FR.md#chapitre-1--installation--mise-en-service)** :

1. **Téléchargez et lancez `Install_IA_Elite_v18.0.exe`** depuis la page **[Releases GitHub](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)** *(installation sans droit Administrateur dans `%LOCALAPPDATA%\IA_Elite\app` avec préparation automatique de Python/CUDA ou CPU)*.
2. **Suivez l'Assistant de première configuration (3 étapes) :**
   - **Étape 1 :** collez et testez votre clé API OpenAI (détection auto des journaux ED, VoiceAttack et nom CMDR).
   - **Étape 2 :** lancez **`sync_binds`** pour générer votre copie sécurisée `..._IA_Elite.4.2.binds` *(sans jamais modifier votre profil original)*.
   - **Étape 3 :** dans **VoiceAttack** (en mode **Non-Administrateur**), importez le profil `.vap` fourni et affectez votre bouton physique PTT sur `COM_IA_ON` / `COM_IA_OFF`.
3. **Dans Elite Dangerous :** passez l'affichage en **Sans bordure** (*Borderless*) et sélectionnez votre profil `..._IA_Elite` dans les **4 onglets de commandes** (*Général*, *Vaisseau*, *VRS*, *À pied*).
4. **Lancez `IA_Elite`** depuis le raccourci Bureau / Menu Démarrer : choisissez **`> Lancer IA_Elite`** (ouvre la Console de bord + VoiceAttack) ou **`⚙ Paramétrer IA_Elite`** pour tout personnaliser !

> 💡 *Développeurs / mode portable (clone GitHub) :* installez les dépendances (`pip install -r requirements.txt`) puis lancez `Lanceur_IA_Elite.bat` (ou `py launcher_gui.py`).

---

## 📂 Architecture modulaire du projet (v18.0)

```text
Elite-Dangerous-AI-Copilot-Oscar/
├── launcher_gui.py          # Lanceur global graphique (point d'entrée unique Bureau / Menu Démarrer)
├── console_gui.py           # Console de bord graphique en direct (3 colonnes + tiroir logs bruts)
├── config_gui.py            # Paramétreur graphique complet (9 onglets, aperçu HUD, tests en direct)
├── setup_wizard.py          # Assistant de première configuration post-installation (3 étapes)
├── sync_binds_gui.py        # Interface graphique sync_binds (simulation, filtres & collisions)
├── sync_binds.py            # Moteur non destructif de synchronisation des touches .binds
├── IA_Elite.py              # Orchestrateur principal (boucle PTT, Barge-in, HUD, Vision, sécurité, itinéraire)
├── config_oscar.json        # Paramètres par défaut / personnalisables (gérés via le Paramétreur)
├── secrets.example.json     # Modèle vierge de configuration (vos clés sont dans secrets.json, ignoré par git)
├── requirements.txt         # Dépendances Python nécessaires
├── README.md                # Présentation générale (FR / EN)
├── DOCUMENTATION_FR.md      # Manuel complet illustré tout-en-un en français (+ DOCUMENTATION_FR.pdf)
├── installer/               # Sources de l'installeur Windows Inno Setup (IA_Elite.iss, setup_env.ps1, icône)
├── data/                    # Données persistantes, Codex, personnalités, i18n et profils de référence
│   ├── commandes_vaisseau.txt           # Liste blanche des macros VoiceAttack autorisées
│   ├── personnalites.json               # Catalogue des profils de personnalité
│   ├── i18n/gui_fr.json                 # Libellés externalisés de l'interface (préparé pour v20 EN)
│   ├── codex_ed.json                    # Codex local (979 nébuleuses/POIs EDAstro+EDSM, exobio, géologie)
│   ├── Barbare Darko-Profile.vap        # Profil VoiceAttack complet (121 macros + 4 commandes PTT)
│   └── HOTAS TOUS MODES.4.2.binds       # Profil de touches de référence multi-contextes
└── modules/                 # Package Python des moteurs découplés
    ├── config_loader.py     # Chargement dual-mode (installé / portable) des configurations et secrets
    ├── gui_helpers.py       # Détections auto, tests API/voix, lecture .vap, icône/thème Windows
    ├── gui_popups.py        # Fenêtres pop-up spécialisées du Paramétreur (HUD, Vision, Dictée, .vap)
    ├── stt_engine.py        # Reconnaissance vocale Faster-Whisper CUDA + fallback CPU auto
    ├── tts_engine.py        # Synthèse vocale Edge-TTS interruptible (Barge-in < 50 ms)
    ├── input_engine.py      # Simulation clavier DirectX SendInput x64 et préservation presse-papiers
    ├── telemetry_ed.py      # Analyse journaux ED, alertes 0,4 s, équipement à pied & navigation proactive
    ├── api_clients.py       # Requêtes EDSM & Spansh (commerce, modules, PAD, relance auto)
    ├── oscar_brain.py       # Cerveau OpenAI GPT-4o-mini, synonymes, Vision directe & Function Calling
    ├── text_modes.py        # Modes Dictée et Épellation déterministes (0 jeton)
    ├── hud_overlay.py       # HUD Overlay transparent tkinter (sans vol de focus, inclinaison 3D)
    ├── vision_engine.py     # Vision hybride OpenAI/Ollama, capture fenêtre ED & Mode Photo
    └── codex_ed.py          # Codex local/personnel, analyse FSS & portefeuille exploration
```

---

## 📜 Licence & Droits

Projet open-source partagé pour la communauté des pilotes d'Elite Dangerous.  
Elite Dangerous est une marque déposée de Frontier Developments plc.  
VoiceAttack est un logiciel édité par VoiceAttack LLC.

---
---

# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="32" align="absmiddle"> IA_Elite (Oscar) — AI Voice Copilot for Elite Dangerous (Odyssey & Horizons)

[![Release v18.0](https://img.shields.io/badge/Release-v18.0-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![VoiceAttack](https://img.shields.io/badge/VoiceAttack-Compatible-purple.svg)](https://voiceattack.com/)
[![Whisper GPU/CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![OpenAI](https://img.shields.io/badge/Brain-GPT--4o--mini-orange.svg)](https://openai.com/)
[![TTS](https://img.shields.io/badge/TTS-Edge--TTS%20Neural-teal.svg)](https://github.com/rany2/edge-tts)

**IA_Elite** *(whose default copilot is named **Oscar**, fully renameable and customizable)* is an intelligent, autonomous, and sarcastic AI voice copilot designed for **Elite Dangerous** commanders (*flat screen + Tobii Eye Tracker 5* or *Meta Quest 3 VR*). Connected live to your local game telemetry and community galactic databases (**Spansh**, **EDSM**, **EDAstro**), it pilots your ship, SRV, and Odyssey suit by voice, watches your vitals, analyzes explored systems, inspects your screen, and assists you in real time — **with zero Administrator privileges** and without ever touching your primary HOTAS bindings.

> 💡 **Budget:** Almost every component is **100% free** (open-source project, Windows installer, Faster-Whisper CUDA/CPU, Edge-TTS, HUD overlay, galactic APIs), except **VoiceAttack** (~$10–12 one-time) and pay-as-you-go **OpenAI `gpt-4o-mini` API credits** (~$0.05–$0.15 per hour of active play).

---

> [!NOTE]
> 🚧 **English Version Under Development!**  
> For now, **only the French version of IA_Elite (voice commands, prompts, GUI, and full documentation) is available**. A complete, native **English version (v20.0)** — covering voice commands, neural voice, STT, UI (already i18n-ready), installer, and full English documentation — is actively planned on the roadmap!  
> 🔔 **Want to be notified when it lands?** Click **Watch → Custom → Releases** (and **Star** the repo) at the top of this GitHub page to receive an automatic alert on new releases.

### 📚 Complete Documentation (All-in-One)

Everything (Overview, Installer Guide, User Guide with real voice examples, 9-Tab Graphical Configurator, and the full 110-Action Command Matrix) is bundled into **one complete illustrated manual** *(currently in French)*:

- 🇫🇷 **[Complete Manual — French only for now (`DOCUMENTATION_FR.md`)](DOCUMENTATION_FR.md)** — *(43-page illustrated PDF: **[DOCUMENTATION_FR.pdf](DOCUMENTATION_FR.pdf)**)*

---

## ✨ Key Features & Innovations (v18.0)

- **📦 Standalone Windows Installer, Global Launcher & 3-Column Live Console *(New in v18.0)*:** Install in a few clicks with **`Install_IA_Elite_v18.0.exe`** (zero Admin rights, isolated `.venv`, automatic NVIDIA CUDA or AMD/Intel CPU mode), complete the **3-step First-Run Setup Wizard**, and fly with the unified **`IA_Elite` Launcher** and **3-Column Live Flight Console** (*What you said / Copilot reply / Executed action* + collapsible raw debug logs).
- **⚙️ 9-Tab Graphical Configurator & Visual `sync_binds` *(New in v18.0)*:** Customize every setting without ever editing JSON files (live API key tests, custom personality profiles, Edge-TTS voice preview, live HUD overlay 10 s test, Vision & Photo Mode, proactive navigation, synonyms/Dictation/Spelling, ships & SRVs auto-detector, safety locks, read-only `.vap` audit/import), plus a modern **`sync_binds` GUI** with cross-domain key collision detection (`_IA_Elite`).
- **🧠 Natural GPT-4o-mini Brain & Configurable Safety Locks:** Natural command phrasing powered by verb synonym families, strict *Question vs Command* separation, live tool calling (FSS analyzer, exploration wallet, trading, fleet, 3D distances), and **configurable safety locks** blocking dangerous commands (`Passer Mode Furtif`, `Larguer Cargaison`) unless explicitly spoken.
- **⚡ Local GPU CUDA / Auto-CPU STT (Faster-Whisper):** Runs locally on your NVIDIA GPU (`large-v3-turbo`, < 0.2 s) with **automatic CPU fallback** (`small` / `int8`) on AMD/Intel systems, Elite Dangerous vocabulary prompting, PTT end-buffer protection, and anti-hallucination filtering (0 tokens on background noise).
- **🗣️ Free Neural Voice & Instant Barge-In (Edge-TTS):** High-fidelity Microsoft Neural voice (`fr-FR-HenriNeural` or any French FR/CA/BE/CH voice) with **instant speech interruption (< 50 ms)** whenever you press your PTT button.
- **🥾 Full & Safe Odyssey On-Foot Mode:** Live active-equipment tracking, strict **Tools vs Weapons** separation (anti-toggle protection, safe *Next Tool* cycle restricted to your 3 suit tools), conflict-free switching across all **3 radial wheels** (*Item*, *Emote*, *Insight*), adaptive *Energy Cell* (Suit Battery on foot ↔ Shield Cell Bank in ship), and **autonomous survival alerts** (Oxygen ≤ 30% / ≤ 15%, Health ≤ 40%).
- **🖥️ Transparent HUD Overlay (*Borderless* Mode):** Frameless, click-through, non-focus-stealing holographic `tkinter` overlay (`25 chars × 10 lines`), voice-toggled at **0 tokens**, strict separation between copilot HUD and the game's Free Camera UI, optional 3D cockpit tilt, and independently saved positions per view (`cockpit`, `carte_systeme`, `carte_galactique`, `a_pied`).
- **👁️ Hybrid Vision (OpenAI / Ollama) & Automated Photo Mode:** Ask your copilot to inspect only the Elite Dangerous window (cockpit gauges with ultrawide 16:9 crop, Odyssey plants checked against your personal Codex, nebulae filtered by color), or trigger **Photo Mode** (0 tokens) to capture a clean native PNG (`IA_ELITE_AAAA-MM-JJ_HHhMM.png`) while automatically hiding and restoring both HUDs.
- **🔭 Local Codex, FSS Analyzer & Exploration Wallet:** Local `data/codex_ed.json` (979 EDAstro+EDSM nebulae/POIs auto-synced, 15 exobiology genera, geology), personal `data/codex_cmdr.json`, FSS profitability analyzer sorted by relevance and light-seconds distance, and live unsold exploration wallet tracking (per-body verified ×5 first-footfall bonus).
- **🧭 Proactive Navigation & Route Recovery (0 Tokens):** High-frequency (`0.4 s`) journal watcher with autonomous alerts (shields, heat, interdiction, fuel, hull, modules), spontaneous home-system welcome, new-system first-discovery / EDSM & Honk briefings, and **automatic `NavRoute.json` recovery** via the Galaxy Map when Odyssey forgets your active route after disembarking.
- **🎙️ Free Text Input Modes (0 Tokens Consumed):**
  - **Dictation Mode:** Send messages directly into in-game chat or Discord without letting go of your HOTAS (preserving your Windows clipboard).
  - **Spelling Mode:** Type complex star system names in the Galaxy Map (plain letters or NATO/French phonetic alphabets, deterministic hyphen handling).
- **📊 Pad-Aware Trading, Outfitting (Spansh) & Fleet:** Commodity and module lookups honoring your ship's landing pad size, automatic distance-cap fallback, clipboard copy of the target system, and full fleet/loadout tracking (`Shipyard` + `Loadout`).
- **🔒 Zero Administrator Rights & Strict HOTAS Safety:** Runs completely in standard user mode; `sync_binds` only writes keys into empty **Secondary (`<Secondary>`)** slots on a dedicated `_IA_Elite` copy of your `.binds` file.

---

## 🗺️ Roadmap & Milestones

The project is actively evolving across major planned milestones:

- **✅ v18.0 *(Available Now)* — Standalone Windows Installer, Live Console & Graphical Configurator:** non-Admin Windows installer (`Install_IA_Elite_v18.0.exe`), 3-step Setup Wizard, Global Launcher, 3-Column Live Console, 9-Tab GUI Configurator, visual `sync_binds` with domain collision detection, and automatic CPU fallback.
- **🔓 v19.0 *(Next Up)* — Complete Removal of VoiceAttack:** 100% standalone IA_Elite (zero paid third-party software), native Python HOTAS Push-To-Talk detection, live reading of your active `.binds` file, and native DirectInput keystrokes.
- **🇬🇧 v20.0 — Full Native English Version:** End-to-end internationalization (English voice commands, TTS, STT, AI prompts, GUI, installer, and full FR/EN documentation).
- **🐧 v21.0 — Linux Port (Steam / Proton):** Unlocked by removing VoiceAttack in v19, bringing IA_Elite to Linux commanders.

> [!IMPORTANT]
> 🧪 **Call for Beta Testers — Commanders Wanted!**  
> We are actively looking for **volunteer commanders / beta testers** to test **v18.0** across diverse setups (NVIDIA GPU or AMD/Intel CPU mode, multi-profile `.binds`, ultrawide or VR) as well as upcoming releases (v19 standalone mode without VoiceAttack, v20 English version, and v21 Linux port).  
> Want to help test or share feedback? Feel free to open an **Issue** on this GitHub repository!

---

## 🛠️ Prerequisites

1. **OS:** Windows 10 or Windows 11 (64-bit), running in standard user mode (non-Administrator).
2. **VoiceAttack *(required in v18)*:** v1.16+ (Steam or Standalone, full version recommended, **Non-Administrator mode mandatory** — checked by the installer).
3. **Python:** Python **3.10+** *(detected or automatically installed by `Install_IA_Elite_v18.0.exe` inside an isolated `.venv`)*.
4. **Graphics Card:** NVIDIA GPU (GTX 1060 / RTX, 6 GB+ VRAM recommended with CUDA for < 0.2 s transcription) **or AMD / Intel GPU** *(automatic CPU fallback)*.
5. **Elite Dangerous:** **Borderless** display mode for the HUD Overlay and Vision / Photo Mode capture.
6. **OpenAI API Key:** Pay-as-you-go account with access to `gpt-4o-mini` (brain + recommended OpenAI Direct Vision).
7. **Optional:** Free **EDSM** API key; **Ollama** (manual install only if you want to experiment with 100% local Vision, *visual accuracy is significantly lower than OpenAI*).

---

## 📦 Quick Installation Overview

See the full illustrated step-by-step guide and troubleshooting in **[DOCUMENTATION_FR.md (Chapter 1 — French)](DOCUMENTATION_FR.md#chapitre-1--installation--mise-en-service)**:

1. **Download and run `Install_IA_Elite_v18.0.exe`** from **[GitHub Releases](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)** *(zero Admin rights, installs into `%LOCALAPPDATA%\IA_Elite\app` with automatic Python/CUDA or CPU setup)*.
2. **Complete the 3-step First-Run Setup Wizard:**
   - **Step 1:** paste and test your OpenAI API key (auto-detects ED logs, VoiceAttack, and CMDR name).
   - **Step 2:** run **`sync_binds`** to create your safe `..._IA_Elite.4.2.binds` preset *(original `.binds` is never touched)*.
   - **Step 3:** in **VoiceAttack** (**Non-Administrator** mode), import the bundled `.vap` profile and assign your physical PTT button to `COM_IA_ON` / `COM_IA_OFF`.
3. **In Elite Dangerous:** set Display mode to **Borderless** and apply your `..._IA_Elite` preset to **all 4 control tabs** (*General*, *Ship*, *SRV*, *On Foot*).
4. **Launch `IA_Elite`** from your Desktop / Start Menu shortcut: click **`> Lancer IA_Elite`** (Live Console + VoiceAttack) or **`⚙ Paramétrer IA_Elite`** (9-tab GUI configurator)!

> 💡 *Developers / portable GitHub clone:* install dependencies (`pip install -r requirements.txt`) and run `Lanceur_IA_Elite.bat` (or `py launcher_gui.py`).

---

## 📂 Modular Project Structure (v18.0)

```text
Elite-Dangerous-AI-Copilot-Oscar/
├── launcher_gui.py          # Global GUI launcher (single Desktop / Start Menu entry point)
├── console_gui.py           # 3-column live flight console + collapsible raw debug logs
├── config_gui.py            # 9-tab graphical configurator (live HUD preview & API/voice tests)
├── setup_wizard.py          # 3-step post-install first-run setup wizard
├── sync_binds_gui.py        # Visual sync_binds assistant (simulation, filters & collisions)
├── sync_binds.py            # Non-destructive .binds secondary key synchronization engine
├── IA_Elite.py              # Main orchestrator (PTT loop, Barge-in, HUD, Vision, safety, route recovery)
├── config_oscar.json        # Default / customizable settings (managed through the Configurator)
├── secrets.example.json     # Blank configuration template (your keys live in secrets.json, gitignored)
├── requirements.txt         # Required Python dependencies
├── README.md                # Project overview (FR / EN)
├── DOCUMENTATION_FR.md      # Complete illustrated standalone manual (French + DOCUMENTATION_FR.pdf)
├── installer/               # Inno Setup 6 Windows installer sources (IA_Elite.iss, setup_env.ps1, icon)
├── data/                    # Persistent data, Codex, personalities, i18n, and reference profiles
│   ├── commandes_vaisseau.txt           # Whitelist of allowed VoiceAttack macros
│   ├── personnalites.json               # Built-in & custom personality presets
│   ├── i18n/gui_fr.json                 # Externalized GUI labels (ready for v20 EN)
│   ├── codex_ed.json                    # Local Codex (979 EDAstro+EDSM nebulae/POIs, exobio, geology)
│   ├── Barbare Darko-Profile.vap        # Full VoiceAttack profile (121 macros + 4 PTT commands)
│   └── HOTAS TOUS MODES.4.2.binds       # Multi-context reference keybindings
└── modules/                 # Decoupled Python engine package
    ├── config_loader.py     # Dual-mode (installed / portable) config and secrets loader
    ├── gui_helpers.py       # Auto-detections, live API/voice tests, .vap reader, Windows icon/theme
    ├── gui_popups.py        # Configurator pop-up dialogs (HUD, Vision, Dictation, .vap audit)
    ├── stt_engine.py        # Faster-Whisper GPU CUDA speech recognition + auto CPU fallback
    ├── tts_engine.py        # Interruptible Edge-TTS neural synthesis (Barge-in < 50 ms)
    ├── input_engine.py      # DirectX x64 SendInput keyboard simulation & clipboard preservation
    ├── telemetry_ed.py      # ED log parser, 0.4s alerts, on-foot equipment & proactive navigation
    ├── api_clients.py       # EDSM & Spansh queries (trading, modules, pads, auto-retry)
    ├── oscar_brain.py       # OpenAI GPT-4o-mini brain, synonyms, direct Vision & Function Calling
    ├── text_modes.py        # Deterministic Dictation and Spelling modes (0 tokens)
    ├── hud_overlay.py       # Transparent tkinter HUD overlay (non-focus, optional 3D tilt)
    ├── vision_engine.py     # Hybrid OpenAI/Ollama vision, ED window capture & Photo Mode
    └── codex_ed.py          # Local/personal Codex, FSS analyzer & exploration wallet
```

---

## 📜 License & Trademarks

Open-source project shared for the Elite Dangerous commander community.  
Elite Dangerous is a registered trademark of Frontier Developments plc.  
VoiceAttack is a software product by VoiceAttack LLC.
