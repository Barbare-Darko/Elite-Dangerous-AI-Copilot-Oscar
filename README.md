[🇫🇷 Version Française](#version-fr) | [🇬🇧 English Version](#version-en)

---

<a id="version-fr"></a>
# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="32" align="absmiddle"> IA_Elite (Oscar) — Copilote Vocal IA pour Elite Dangerous (Odyssey & Horizons)

[![Release v19.1](https://img.shields.io/badge/Release-v19.1%20Autonome-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![100% Autonome](https://img.shields.io/badge/VoiceAttack-Non%20requis%20(100%25%20autonome)-brightgreen.svg)](#%EF%B8%8F-prérequis)
[![DirectInput 8](https://img.shields.io/badge/HOTAS-DirectInput%208%20Natif-blueviolet.svg)](#%E2%9C%A8-points-forts--innovations-v191)
[![Whisper GPU/CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![OpenAI](https://img.shields.io/badge/Brain-Dual%20LLM%20OpenAI-orange.svg)](https://openai.com/)
[![TTS](https://img.shields.io/badge/TTS-Edge--TTS%20Neural-teal.svg)](https://github.com/rany2/edge-tts)
[![Démo YouTube](https://img.shields.io/badge/YouTube-Démo%20en%20vol%20(9%20min)-FF0000.svg?logo=youtube&logoColor=white)](https://youtu.be/dJTXlntZj_0)

**IA_Elite** *(dont le copilote par défaut se prénomme **Oscar**, entièrement renommable et personnalisable)* est un copilote vocal intelligent, sarcastique et **100 % autonome (zéro VoiceAttack !)** conçu pour les commandants d'**Elite Dangerous** (*écran plat + Tobii Eye Tracker 5* ou *VR Meta Quest 3*). Connecté en direct à vos périphériques HOTAS (**DirectInput 8**), à vos fichiers `.binds`, à la télémétrie locale du jeu et aux bases galactiques (**Spansh**, **EDSM**, **EDAstro**), il pilote votre vaisseau, votre VRS et votre combinaison à la voix, vous rappelle vos boutons HOTAS en vol, surveille vos constantes vitales, analyse vos systèmes d'exploration et observe votre écran — le tout **sans aucun droit Administrateur** et sans jamais écraser vos commandes HOTAS.

> 💡 **Budget :** Tous les logiciels sont désormais **100 % gratuits** (projet open-source, installeur Windows, moteur HOTAS & DirectInput natif, Faster-Whisper CUDA/CPU, Edge-TTS, HUD, Atelier Commandes, Fiches Mémo, APIs galactiques — **plus besoin d'acheter VoiceAttack !**). Seul le crédit prépayé **API OpenAI `gpt-4o-mini`** est facturé à l'usage (~0,05 à 0,15 € par heure de jeu actif). **Sans clé OpenAI**, IA_Elite démarre tout de même en **mode local 0 €** (Atelier Commandes, Fiches Mémo, Antisèche vocale & HUD Mode B, HUD Overlay, Mode Photo, Alertes vitales, Navigation proactive et Dictée/Épellation — voir [Section 2.1 de la documentation](DOCUMENTATION_FR.md#21-utiliser-ia_elite-sans-clé-api-openai-mode-local-gratuit)).

---

### 🎬 Vidéo de démonstration en vol (9 min — Chapitrée, sous-titres FR & EN)

<p align="center">
  <a href="https://youtu.be/dJTXlntZj_0" target="_blank">
    <img src="https://img.youtube.com/vi/dJTXlntZj_0/maxresdefault.jpg" alt="Démo en vol OSCAR (IA_Elite v19.1) — Elite Dangerous" width="760">
  </a>
  <br>
  <em>▶️ <a href="https://youtu.be/dJTXlntZj_0">Regarder la démonstration sur YouTube</a> — Commandes vocales, anti-toggle, sécurité 2 temps, HUD & antisèche HOTAS, Exploration/FSS, Flotte & Spansh, Vision IA (« Regarde ! »), Mode Scientifique et Paramétreur 10 onglets.</em>
</p>

---

### 📚 Documentation Complète (Tout-en-un)

Toute la documentation (Présentation, Installation guidée, Guide d'utilisation avec exemples concrets, **Guide complet de l'Atelier Commandes & Binds + Fiches Mémo**, Paramétreur graphique **10 onglets** incluant l'IA évoluée et Tableau complet des commandes) est regroupée dans **un seul manuel illustré** :

- 🇫🇷 **[Documentation Complète en Français (DOCUMENTATION_FR.md)](DOCUMENTATION_FR.md)** — *(version PDF illustrée de 48 pages : **[DOCUMENTATION_FR.pdf](DOCUMENTATION_FR.pdf)**)*

---

## ✨ Points forts & Innovations (v19.1)

- **🧠 Double Cerveau LLM & Mode Scientifique / Conseiller *(Nouveau v19.1)* :** Choisissez un modèle rapide et ultra-économe pour le vol quotidien (**Onglet 2**, ex. `gpt-4o-mini` ~80–100 h / 1 € ou `gpt-4.1-mini` ~30–40 h / 1 €) et un **second modèle plus puissant + prompt dédié** dans le nouvel **Onglet 10 « IA évoluée »** (ex. `gpt-4.1` / `gpt-5`). Dites *« Mode scientifique »* ou *« J'ai besoin de conseils »* pour basculer en mode conversationnel développé (tactique Elite, science, culture libre) puis *« Mode copilote »* pour revenir au style concis (avec **Barge-in PTT < 50 ms**).
- **⚡ Voie Directe 0-Jeton (< 1 ms) & Confort Micro Naturel *(Nouveau v19.1)* :** Tous les ordres cockpit directs (*phares, train, panneaux, outil, ACS/FSS, carte…*) sont exécutés **localement en moins d'1 ms sans appel OpenAI** ; la capture micro intègre désormais un **AGC doux (normalisation auto du gain)** et un **pré-roll PTT de 0,30 s** pour parler à voix normale sans couper la 1re syllabe.
- **🧬 Encyclopédie Exobiologie Locale (Codex) & Mémoire FSS Étendue *(Nouveau v19.1)* :** Demandez la distance minimale de prélèvement ou la valeur Vista Genomics de n'importe quel genre (*Fonticulua = 500 m*, *Stratum Tectonicas = 19 M / 95 M Cr*) et retrouvez vos scans FSS même après plusieurs redémarrages (40+ journaux en 24 ms).

- **🚀 100 % Autonome — Zéro VoiceAttack *(Nouveau v19.0)* :** Plus aucun logiciel tiers payant requis ! IA_Elite écoute directement votre bouton Push-To-Talk sur tout **HOTAS / HOSAS / Joystick / Manette** via **DirectInput 8** (jusqu'à 128 boutons et 4 POV), lit nativement vos profils `.binds` actifs (`StartPreset.4.start`, 1 à 4 fichiers) et exécute vos commandes par scancodes DirectInput matériels (AZERTY/QWERTY, modes Impulsion / Toggle / Hold).
- **⌨️ Atelier Commandes & Binds Complet (5 modes × 2 sous-onglets) *(Nouveau v19.0)* :** Une véritable interface de configuration plus claire que celle du jeu — gérez vos touches joueur **`<Primary>`** (capture directe 1 ou 2 boutons `SHIFT + bouton`, mode Toggle / Hold / Interrupteur ON-OFF) et vos commandes IA **`<Secondary>`** (suggestion auto sans collision, édition des ordres vocaux, détection des conflits clavier/vocaux/`⚠ PTT`), **nommez vos périphériques et boutons HOTAS en langage humain**, et complétez vos touches manquantes en 1 clic *(copie sécurisée `_IA_Elite` + backups automatiques, original jamais touché)*.
- **🗺️ Antisèche Vocale, HUD Mode B & Fiches Mémo HD *(Nouveau v19.0)* :**
  - **À la voix (0 jeton) :** demandez *« C'est quelle touche le boost ? »* ou *« Quelle touche pour la caméra ? »* → Oscar répond avec vos propres noms HOTAS.
  - **En vol (0 jeton) :** dites *« Affiche mes touches [Vaisseau / VRS / À pied / Caméra] »* pour afficher la fiche complète 2–3 colonnes (avec bandeau rappel **SHIFT**) sans voler le focus.
  - **Hors-ligne :** générez en 1 clic vos **5 images PNG HD (1920 px)** + une **page HTML interactive imprimable A4 paysage** (3 colonnes *Commande Elite | Contrôle HOTAS | Ordre vocal*).
- **🛡️ Sécurité Maximale (4 verrous indépendants) *(Renforcé v19.0)* :**
  - **Confirmation vocale en 2 temps (0 jeton, 15 s)** obligatoire pour les commandes **`🔒 Critiques`** (`Passer Mode Furtif`, `Larguer Cargaison`, ou toute commande cochée dans l'Atelier) : *« Confirme »* ou *« Annule »*.
  - **Garde-fou « Elite au premier plan » :** aucune frappe DirectInput envoyée si vous êtes en Alt-Tab (Discord, navigateur).
  - **Protection de contexte réelle (`Status.json`) :** impossible d'exécuter une commande Vaisseau en VRS ou À pied (et inversement).
  - **Anti-toggle généralisé** : Phares, Torche à pied, Vision nocturne, Train, Récupérateur, Mode Furtif et séparation stricte Outils vs Armes.
- **🎙️ PTT HOTAS Natif, Mode Mains Libres Double & Voix Accélérée *(Nouveau v19.0)* :** Bouton PTT HOTAS en mode **Maintien** ou **Bascule**, raccourci clavier de secours, **Mains libres mode double** (*« Oscar »* → *« Oui Commandant ? »* 10 s sans mot de fin « Terminé », OU *« Oscar, sors le train »* direct), **Barge-in instantané (< 50 ms)**, lecture native **WinMM MCI** avec **cache instantané** et **pipelining multi-phrases** (latence réduite de moitié).
- **📦 Installateur Windows Autonome, Lanceur Global & Console de Bord 3 Colonnes :** Installez IA_Elite en quelques clics via **`Install_IA_Elite_v19.1.exe`** (zéro droit Administrateur, vérification Authenticode Python, `.venv` isolé, GPU NVIDIA CUDA ou CPU auto, désinstallation complète sans résidus), puis pilotez tout depuis le **Lanceur unique** et la **Console de bord** (*Vous avez dit / Réponse / Action exécutée* + masquage auto des secrets).
- **🖥️ HUD Overlay Transparent & Déplacement Mono-Écran :** Fenêtre holographique `tkinter` sans bordure, transparente aux clics et sans vol de focus, pilotable à la voix à **0 jeton** (*« Affiche / Enlève / Débloque / Verrouille le HUD »*), positions sauvegardées par vue (`cockpit`, `carte_systeme`, `carte_galactique`, `a_pied`) et retour auto du focus sur Elite après déplacement souris.
- **👁️ Vision Hybride (OpenAI / Ollama) & Mode Photo Automatisé :** Dites *« Regarde ! … »* pour analyser uniquement la fenêtre Elite Dangerous (ATH ultrawide, plantes Odyssey croisées avec votre Codex, nébuleuses par couleur), ou *« Prends une photo »* (0 jeton) pour sauvegarder un PNG natif propre avec masquage/rétablissement automatique de l'ATH caméra via DirectInput natif.
- **🔭 Codex Local, Analyse FSS, Portefeuille, Navigation Proactive & Commerce :** 979 nébuleuses/POIs EDAstro+EDSM, analyse FSS triée par distance SL, portefeuille d'exploration non vendu (bonus ×5), alertes vitales temps réel (`0,4 s`), rattrapage `NavRoute.json`, commerce/équipement **Spansh** (filtré par PAD) et **Modes Dictée / Épellation** gratuits (0 jeton).

---

## 🗺️ Évolutions & Feuille de route

- **✅ v18.0 — Installateur Windows, Console de bord & Paramétreur graphique :** installeur sans droit Administrateur, Lanceur global, Console de bord 3 colonnes, Paramétreur 9 onglets et bascule CPU automatique.
- **✅ v19.1 *(Disponible)* — 100 % Autonome sans VoiceAttack, Atelier Commandes, Double Cerveau LLM & Mode Scientifique :** PTT HOTAS natif DirectInput 8, exécution DirectInput native + **voie directe 0-jeton (< 1 ms)**, Atelier Commandes & Binds 5×2, Fiches Mémo PNG/HTML 2 lignes sans troncature, HUD Mode B dynamique, **Onglet 10 IA évoluée** (double LLM Standard/Scientifique), **Codex Exobiologie local**, confort micro AGC + pré-roll 0,30 s, sécurité 2 temps et TTS WinMM MCI + pipelining.
- **🔊🇬🇧 v20.0 *(Prochaine étape)* — TTS Local Ultra-Rapide (Kokoro / Piper) & Version Anglaise Intégrale :** option de synthèse vocale 100 % locale (< 150 ms, zéro réseau) + internationalisation complète FR / EN (voix, STT, commandes, interface, installateur et documentation).
- **🐧 v21.0 — Portage Linux (Steam / Proton) :** débloqué par la sortie de VoiceAttack en v19, pour permettre aux commandants sous Linux de voler avec IA_Elite.

> [!IMPORTANT]
> 🧪 **Appel aux testeurs — Commandants recherchés !**  
> Vos retours sur cette **v19.0 100 % autonome** sont précieux (HOTAS variés Thrustmaster / Logitech / VKB / Virpil / Winwing, multi-profils `.binds`, GPU NVIDIA ou AMD/Intel CPU, écrans ultrawide ou VR). N'hésitez pas à ouvrir une **Issue** sur ce dépôt GitHub !

---

## 🛠️ Prérequis

1. **Système :** Windows 10 ou Windows 11 (64-bit), en mode utilisateur normal (non-Administrateur).
2. **Logiciel tiers :** **Aucun** *(VoiceAttack n'est plus nécessaire)*.
3. **Python :** Python **3.10+** *(détecté ou installé automatiquement par `Install_IA_Elite_v19.0.exe` avec vérification Authenticode, dans un `.venv` isolé)*.
4. **Carte Graphique :** GPU NVIDIA (GTX 1060 / RTX, 6 Go+ VRAM recommandés avec CUDA pour < 0,2 s) **ou GPU AMD / Intel** *(bascule automatique en mode CPU)*.
5. **Elite Dangerous :** Mode d'affichage **Sans bordure** (*Borderless*) pour le HUD Overlay, l'Antisèche Mode B et la Vision / Mode Photo.
6. **Clé API OpenAI :** Compte prépayé avec accès à `gpt-4o-mini` (cerveau + Vision OpenAI Direct recommandée).
7. **Optionnels :** Clé API **EDSM** (gratuite) ; **Ollama** (Vision 100 % locale optionnelle).

---

## 📦 Installation en bref

Retrouvez la procédure complète illustrée pas-à-pas dans **[DOCUMENTATION_FR.md (Chapitre 1)](DOCUMENTATION_FR.md#chapitre-1--installation--mise-en-service)** :

1. **Téléchargez et lancez `Install_IA_Elite_v19.0.exe`** depuis **[Releases GitHub](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)** *(installation sans droit Administrateur dans `%LOCALAPPDATA%\IA_Elite\app` avec préparation auto Python / CUDA ou CPU)*.
2. **Suivez l'Assistant de première configuration (3 étapes) :**
   - **Étape 1 :** collez et testez votre clé API OpenAI (détection auto des journaux ED, CMDR, GPU/CPU et contrôleurs HOTAS).
   - **Étape 2 :** ouvrez l'**Atelier Commandes & Binds** et cliquez sur **`⚡ Compléter touches`** pour créer votre copie sécurisée `..._IA_Elite.4.2.binds` *(votre profil original n'est jamais modifié)*.
   - **Étape 3 :** capturez directement votre **bouton Push-To-Talk HOTAS** (avec détection de conflit `.binds` et choix Maintien / Bascule).
3. **Dans Elite Dangerous :** passez en **Sans bordure** (*Borderless*) et sélectionnez votre profil `..._IA_Elite` dans les **4 onglets de commandes** (*Général*, *Vaisseau*, *VRS*, *À pied*).
4. **Lancez `IA_Elite`** depuis votre Bureau / Menu Démarrer : choisissez **`> Lancer IA_Elite`**, **`⚙ Paramétrer IA_Elite`** ou **`⌨ Atelier Commandes & Binds`** !

> 💡 *Développeurs / mode portable (clone GitHub) :* installez les dépendances (`pip install -r requirements.txt`) puis lancez `Lanceur_IA_Elite.bat` (ou `py launcher_gui.py`).

---

## 📂 Architecture modulaire du projet (v19.0)

```text
Elite-Dangerous-AI-Copilot-Oscar/
├── launcher_gui.py          # Lanceur global graphique (point d'entrée unique Bureau / Menu Démarrer)
├── console_gui.py           # Console de bord 3 colonnes en direct + arrêt gracieux + tiroir logs masqués
├── config_gui.py            # Paramétreur graphique complet (9 onglets, PTT HOTAS, aperçu HUD, tests)
├── binds_editor_gui.py      # Atelier Commandes & Binds (5 modes x 2 sous-onglets, nommage HOTAS, conflits)
├── setup_wizard.py          # Assistant de première configuration post-installation (3 étapes)
├── IA_Elite.py              # Orchestrateur principal (PTT HOTAS, Mains libres, sécurité 2 temps, HUD, Vision)
├── config_oscar.json        # Paramètres par défaut / personnalisables (gérés via le Paramétreur)
├── secrets.example.json     # Modèle vierge de configuration (vos clés sont dans secrets.json, ignoré par git)
├── requirements.txt         # Dépendances Python nécessaires
├── README.md                # Présentation générale (FR / EN)
├── DOCUMENTATION_FR.md      # Manuel complet illustré tout-en-un en français (+ DOCUMENTATION_FR.pdf)
├── installer/               # Sources Inno Setup 6 (IA_Elite.iss, setup_env.ps1, Lancer_IA_Elite.vbs, icône)
├── tests/                   # Suites de tests automatisés (Lot 1 à Lot 6)
├── data/                    # Référentiels usine, Codex, personnalités et i18n
│   ├── catalogue_ed.json    # Référentiel des 180 balises Elite Dangerous 4.2 (domaines, garde-fous Status)
│   ├── actions_ed.json      # Ordres vocaux actifs, multi-modes, anti-toggle et verrous Critiques
│   ├── personnalites.json   # Catalogue des profils de personnalité
│   ├── i18n/gui_fr.json     # Libellés externalisés de l'interface (préparé pour v20 EN)
│   └── codex_ed.json        # Codex local (979 nébuleuses/POIs EDAstro+EDSM, exobio, géologie)
└── modules/                 # Package Python des 19 moteurs découplés
    ├── config_loader.py     # Chargement dual-mode (installé / portable) et masquage des secrets
    ├── binds_manager.py     # Moteur multi-presets StartPreset.4.start, DeviceMappings.xml, conflits & backups
    ├── ed_executor.py       # Exécuteur DirectInput natif, garde-fou premier plan, contexte & mode Hold
    ├── hotas_input.py       # Lecteur natif DirectInput 8 (128 boutons + 4 POV + GUID) avec fallback WinMM
    ├── ptt_engine.py        # Moteur PTT unifié (HOTAS Hold/Toggle + clavier secours + Mains libres VAD)
    ├── binds_guide.py       # Noms humains HOTAS, antisèche vocale 0-jeton & constructeur de fiches 5 modes
    ├── binds_cards.py       # Générateur des 5 Fiches Mémo PNG HD (1920 px) & HTML imprimable A4
    ├── gui_helpers.py       # Détections auto, tests API/voix, ouverture doc PDF, thème/icône Windows
    ├── gui_popups.py        # Pop-ups sombres centrées du Paramétreur et de l'Atelier
    ├── stt_engine.py        # Reconnaissance vocale Faster-Whisper CUDA + fallback CPU auto
    ├── tts_engine.py        # Synthèse Edge-TTS : WinMM MCI natif, cache court, pipelining & barge-in < 50 ms
    ├── input_engine.py      # Simulation clavier DirectInput scancodes x64 (refcount thread-safe) & presse-papiers
    ├── telemetry_ed.py      # Analyse journaux ED, alertes 0,4 s, équipement à pied & navigation proactive
    ├── api_clients.py       # Requêtes EDSM & Spansh (commerce, modules, PAD, relance auto)
    ├── oscar_brain.py       # Cerveau OpenAI GPT-4o-mini, synonymes, Vision directe & Function Calling
    ├── text_modes.py        # Modes Dictée et Épellation déterministes (0 jeton)
    ├── hud_overlay.py       # HUD Overlay Mode A (déblocage mono-écran) & Antisèche Mode B (bandeau SHIFT)
    ├── vision_engine.py     # Vision hybride OpenAI/Ollama, capture fenêtre ED & Mode Photo natif
    └── codex_ed.py          # Codex local/personnel, analyse FSS & portefeuille exploration
```

---

## 📜 Licence & Droits

Projet open-source partagé pour la communauté des pilotes d'Elite Dangerous.  
Elite Dangerous est une marque déposée de Frontier Developments plc.

---
---

<a id="version-en"></a>
# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="32" align="absmiddle"> IA_Elite (Oscar) — AI Voice Copilot for Elite Dangerous (Odyssey & Horizons)

[![Release v19.0](https://img.shields.io/badge/Release-v19.0%20Standalone-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![100% Standalone](https://img.shields.io/badge/VoiceAttack-Not%20Required%20(100%25%20Standalone)-brightgreen.svg)](#%EF%B8%8F-prerequisites)
[![DirectInput 8](https://img.shields.io/badge/HOTAS-Native%20DirectInput%208-blueviolet.svg)](#%E2%9C%A8-key-features--innovations-v190)
[![Whisper GPU/CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![OpenAI](https://img.shields.io/badge/Brain-GPT--4o--mini-orange.svg)](https://openai.com/)
[![TTS](https://img.shields.io/badge/TTS-Edge--TTS%20Neural-teal.svg)](https://github.com/rany2/edge-tts)
[![YouTube Demo](https://img.shields.io/badge/YouTube-In--Flight%20Demo%20(EN%20Subs)-FF0000.svg?logo=youtube&logoColor=white)](https://youtu.be/dJTXlntZj_0)

**IA_Elite** *(whose default copilot is named **Oscar**, fully renameable and customizable)* is an intelligent, sarcastic, and **100% standalone (zero VoiceAttack!)** AI voice copilot designed for **Elite Dangerous** commanders (*flat screen + Tobii Eye Tracker 5* or *Meta Quest 3 VR*). Connected natively to your HOTAS (**DirectInput 8**), your active `.binds` files, live game telemetry, and community galactic databases (**Spansh**, **EDSM**, **EDAstro**), it pilots your ship, SRV, and Odyssey suit by voice, reminds you of your HOTAS bindings in flight, monitors your vitals, analyzes explored systems, and inspects your screen — **with zero Administrator privileges** and without ever overwriting your original HOTAS bindings.

> 💡 **Budget:** Every software component is now **100% free** (open-source project, Windows installer, native HOTAS & DirectInput engine, Faster-Whisper CUDA/CPU, Edge-TTS, HUD overlay, Commands & Binds Studio, printable cheat sheets, galactic APIs — **no VoiceAttack license required!**). Only pay-as-you-go **OpenAI `gpt-4o-mini` API credits** apply (~$0.05–$0.15 per hour of active play). **Without an OpenAI key**, IA_Elite still launches in **free local mode** (Commands Studio, Printable Cards, Voice & Mode B Cheat Sheet, HUD Overlay, Photo Mode, Vital Alerts, Proactive Navigation, and Dictation/Spelling).

---

> [!NOTE]
> 🚧 **English Version Coming in v20.0!**  
> For now, **only the French version of IA_Elite (voice commands, prompts, GUI, and full documentation) is available**. A complete, native **English version (v20.0)** — alongside a local ultra-fast TTS option (Kokoro / Piper) — is the very next milestone on the roadmap!  
> 🔔 **Want to be notified when it lands?** Click **Watch → Custom → Releases** (and **Star** the repo) at the top of this GitHub page.

### 🎬 In-Flight Demo Video (9 min — French audio with full English subtitles)

<p align="center">
  <a href="https://youtu.be/dJTXlntZj_0" target="_blank">
    <img src="https://img.youtube.com/vi/dJTXlntZj_0/maxresdefault.jpg" alt="OSCAR (IA_Elite v19.1) In-Flight Demo — Elite Dangerous" width="760">
  </a>
  <br>
  <em>▶️ <a href="https://youtu.be/dJTXlntZj_0">Watch the demo on YouTube (turn on CC for English subtitles!)</a> — Voice commands, real-time anti-toggle, critical confirmations, HUD & HOTAS cheat sheet, Exploration/FSS, Fleet & Spansh, Cockpit AI Vision, Scientific Mode, and 10-tab configurator.</em>
</p>

---

### 📚 Complete Documentation (All-in-One)

Everything (Overview, Installer Guide, User Guide, **Full Commands & Binds Studio + Printable Cheat Sheets Guide**, **10-Tab Graphical Configurator** including Advanced AI Scientific Mode, and the complete Command Reference) is bundled into **one illustrated manual** *(currently in French)*:

- 🇫🇷 **[Complete Manual — French only for now (`DOCUMENTATION_FR.md`)](DOCUMENTATION_FR.md)** — *(48-page illustrated PDF: **[DOCUMENTATION_FR.pdf](DOCUMENTATION_FR.pdf)**)*

---

## ✨ Key Features & Innovations (v19.1)

- **🧠 Dual LLM Brain & Scientific / Advisor Mode *(New in v19.1)*:** Pick a fast, budget-friendly model for everyday flying (Tab 2, e.g. `gpt-4o-mini` ~80–100 h / €1 or `gpt-4.1-mini` ~30–40 h / €1) and a **stronger dedicated model + custom prompt** in the new **Tab 10 "IA évoluée"** (e.g. `gpt-4.1` / `gpt-5`) activated on demand by voice with customizable phrases, conversational memory, and `< 50 ms` PTT barge-in.
- **⚡ 0-Token Direct Cockpit Fast-Path (< 1 ms) & Natural Mic AGC *(New in v19.1)*:** Direct cockpit voice orders execute locally in `< 1 ms` with zero API latency/cost, while soft automatic gain control (AGC) + 0.30 s PTT pre-roll eliminate clipped first syllables.
- **🧬 Built-in Exobiology Codex & Multi-Session FSS Memory *(New in v19.1)*:** Ask for exact genetic sampling distances (`Fonticulua = 500 m`, `Osseus = 800 m`) or Vista Genomics payouts (`Stratum Tectonicas = 19M / 95M Cr`) and keep FSS scan memory across 40+ game restarts (24 ms).

- **🚀 100% Standalone — Zero VoiceAttack *(New in v19.0)*:** No paid third-party software required! IA_Elite natively reads Push-To-Talk buttons from any **HOTAS / HOSAS / Joystick / Gamepad** via **DirectInput 8** (up to 128 buttons & 4 POV hats), parses your active `.binds` (`StartPreset.4.start`, 1 to 4 files), and injects hardware DirectInput scancodes directly (AZERTY/QWERTY, Tap / Toggle / Hold).
- **⌨️ Full Commands & Binds Studio (5 Modes × 2 Sub-Tabs) *(New in v19.0)*:** A cleaner, faster binding editor than the in-game menu — edit your player **`<Primary>`** controls (live 1- or 2-button `SHIFT + button` capture, Toggle / Hold / ON-OFF switch support) and your AI **`<Secondary>`** bindings (conflict-free auto-suggest, voice command editor, keyboard/voice/`⚠ PTT` conflict filters), assign **human-friendly names to your HOTAS buttons**, and auto-fill missing secondary keys in one click *(safe `_IA_Elite` copy + automatic rotating backups, original `.binds` never modified)*.
- **🗺️ Voice Cheat Sheet, In-Flight Mode B HUD & HD Printable Cards *(New in v19.0)*:**
  - **By voice (0 tokens):** ask where any binding is → Oscar replies using your custom HOTAS button names.
  - **In-flight Mode B overlay (0 tokens):** display a clean 2–3 column cheat sheet for your current mode (or Ship / SRV / On-Foot / Camera) with an amber **SHIFT modifier banner** and zero focus theft.
  - **Offline HD cards:** generate **5 HD 1920px PNG cards** + an **offline searchable A4 landscape printable HTML reference** (3 columns: *Elite Command | HOTAS Control | Voice Command*).
- **🛡️ Multi-Layer Safety Architecture *(Upgraded in v19.0)*:**
  - **2-step voice confirmation (0 tokens, 15 s TTL)** required for **`🔒 Critical`** commands (`Silent Running`, `Jettison All Cargo`, or any command you flag).
  - **Foreground window guard:** never injects DirectInput game keys if `EliteDangerous64.exe` is not focused (Alt-Tab safe).
  - **Strict live context guard (`Status.json`):** prevents executing Ship-only commands while in SRV or On-Foot (and vice versa).
  - **Generalized anti-toggle:** Lights, On-Foot Flashlight, Night Vision, Landing Gear, Cargo Scoop, Silent Running, and strict Tools vs Weapons separation.
- **🎙️ Native HOTAS PTT, Dual Hands-Free Mode & Faster Neural Voice *(New in v19.0)*:** Hold or Toggle HOTAS PTT, keyboard backup shortcut, **dual hands-free wake word** (*"Oscar"* → *"Oui Commandant ?"* 10 s listening window, OR direct *"Oscar, <command>"*), **instant barge-in (< 50 ms)**, native **Windows WinMM MCI** playback with **short-phrase cache** and **multi-sentence pipelining** (cuts perceived TTS latency in half).
- **📦 Standalone Windows Installer, Global Launcher & 3-Column Live Console:** Install via **`Install_IA_Elite_v19.1.exe`** (zero Admin rights, Authenticode-verified Python bootstrap, isolated `.venv`, automatic NVIDIA CUDA or AMD/Intel CPU mode, clean full uninstaller) and fly with the unified **Launcher** and **3-Column Live Console** (graceful shutdown & automatic secret masking).
- **🖥️ Transparent HUD Overlay & Single-Monitor Mouse Unlock:** Frameless, click-through, non-focus-stealing holographic overlay, voice-controlled at **0 tokens** (including voice unlock/lock for effortless single-monitor dragging with automatic focus return to Elite Dangerous).
- **👁️ Hybrid Vision (OpenAI / Ollama) & Native Automated Photo Mode:** Inspect only the Elite Dangerous window (ultrawide 16:9 cockpit crop, Codex-verified Odyssey plants, color-filtered nebulae), or trigger **Photo Mode** (0 tokens) with native DirectInput camera HUD hiding/restoring.
- **🔭 Local Codex, FSS Analyzer, Exploration Wallet, Proactive Navigation & Trading:** 979 EDAstro+EDSM nebulae/POIs, distance-sorted FSS analyzer, live unsold exploration wallet (×5 first-footfall verified), `0.4 s` survival/ship alerts, `NavRoute.json` recovery, pad-aware **Spansh** trading/outfitting, and free **Dictation / Spelling** modes (0 tokens).

---

## 🗺️ Roadmap & Milestones

- **✅ v18.0 — Standalone Windows Installer, Live Console & 9-Tab Configurator:** non-Admin Windows installer, Global Launcher, 3-Column Live Console, 9-Tab GUI Configurator, and automatic CPU fallback.
- **✅ v19.1 *(Available Now)* — 100% Standalone (Zero VoiceAttack), Commands Studio, Dual LLM & Scientific Mode:** native DirectInput 8 HOTAS PTT, native DirectInput execution + **0-token direct fast-path (< 1 ms)**, 5×2 Commands & Binds Studio, 2-line non-truncated PNG/HTML cards & Mode B HUD, **Tab 10 Advanced AI / Scientific Mode** (dual LLM + custom prompt & voice triggers), local Exobiology Codex, natural mic AGC + 0.30 s pre-roll, 2-step critical confirmation, and WinMM MCI + pipelined TTS.
- **🔊🇬🇧 v20.0 *(Next Up)* — Local Ultra-Fast TTS (Kokoro / Piper) & Full Native English Version:** 100% local offline TTS option (< 150 ms) + end-to-end FR / EN internationalization (voice commands, TTS, STT, AI prompts, GUI, installer, and documentation).
- **🐧 v21.0 — Linux Port (Steam / Proton):** unlocked by removing VoiceAttack in v19, bringing IA_Elite to Linux commanders.

> [!IMPORTANT]
> 🧪 **Call for Beta Testers — Commanders Wanted!**  
> Feedback on this **100% standalone v19.0** across diverse setups (Thrustmaster / Logitech / VKB / Virpil / Winwing HOTAS, multi-profile `.binds`, NVIDIA GPU or AMD/Intel CPU, ultrawide or VR) is very welcome — feel free to open an **Issue** on GitHub!

---

## 🛠️ Prerequisites

1. **OS:** Windows 10 or Windows 11 (64-bit), standard user mode (non-Administrator).
2. **Third-party software:** **None** *(VoiceAttack is no longer required)*.
3. **Python:** Python **3.10+** *(detected or automatically installed by `Install_IA_Elite_v19.0.exe` with Authenticode signature verification inside an isolated `.venv`)*.
4. **Graphics Card:** NVIDIA GPU (GTX 1060 / RTX, 6 GB+ VRAM recommended with CUDA for < 0.2 s STT) **or AMD / Intel GPU** *(automatic CPU fallback)*.
5. **Elite Dangerous:** **Borderless** display mode for the HUD Overlay, Mode B cheat sheet, and Vision / Photo Mode.
6. **OpenAI API Key:** Pay-as-you-go account with access to `gpt-4o-mini` (brain + recommended OpenAI Direct Vision).
7. **Optional:** Free **EDSM** API key; **Ollama** (optional 100% local Vision).

---

## 📦 Quick Installation Overview

See the full illustrated step-by-step guide in **[DOCUMENTATION_FR.md (Chapter 1 — French)](DOCUMENTATION_FR.md#chapitre-1--installation--mise-en-service)**:

1. **Download and run `Install_IA_Elite_v19.0.exe`** from **[GitHub Releases](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)** *(zero Admin rights, installs into `%LOCALAPPDATA%\IA_Elite\app` with automatic Python / CUDA or CPU setup)*.
2. **Complete the 3-step First-Run Setup Wizard:**
   - **Step 1:** paste and test your OpenAI API key (auto-detects ED logs, CMDR name, GPU/CPU, and HOTAS controllers).
   - **Step 2:** open the **Commands & Binds Studio** and click **`⚡ Compléter touches`** to create your safe `..._IA_Elite.4.2.binds` preset *(original `.binds` is never touched)*.
   - **Step 3:** capture your physical **HOTAS Push-To-Talk button** directly (with `.binds` conflict detection and Hold / Toggle mode).
3. **In Elite Dangerous:** set Display mode to **Borderless** and apply your `..._IA_Elite` preset to **all 4 control tabs** (*General*, *Ship*, *SRV*, *On Foot*).
4. **Launch `IA_Elite`** from your Desktop / Start Menu shortcut: pick **`> Lancer IA_Elite`**, **`⚙ Paramétrer IA_Elite`**, or **`⌨ Atelier Commandes & Binds`**!

> 💡 *Developers / portable GitHub clone:* install dependencies (`pip install -r requirements.txt`) and run `Lanceur_IA_Elite.bat` (or `py launcher_gui.py`).

---

## 📂 Modular Project Structure (v19.0)

```text
Elite-Dangerous-AI-Copilot-Oscar/
├── launcher_gui.py          # Global GUI launcher (single Desktop / Start Menu entry point)
├── console_gui.py           # 3-column live flight console + graceful shutdown + secret-masked debug logs
├── config_gui.py            # 9-tab graphical configurator (HOTAS PTT, live HUD preview & API/voice tests)
├── binds_editor_gui.py      # Commands & Binds Studio (5 modes x 2 sub-tabs, HOTAS naming, conflict filters)
├── setup_wizard.py          # 3-step post-install first-run setup wizard
├── IA_Elite.py              # Main orchestrator (HOTAS PTT, hands-free, 2-step safety, HUD, Vision, route)
├── config_oscar.json        # Default / customizable settings (managed through the Configurator)
├── secrets.example.json     # Blank configuration template (your keys live in secrets.json, gitignored)
├── requirements.txt         # Required Python dependencies
├── README.md                # Project overview (FR / EN)
├── DOCUMENTATION_FR.md      # Complete illustrated standalone manual (French + DOCUMENTATION_FR.pdf)
├── installer/               # Inno Setup 6 Windows installer sources (IA_Elite.iss, setup_env.ps1, icon)
├── tests/                   # Automated test suites (Lot 1 through Lot 6)
├── data/                    # Factory reference catalogs, Codex, personalities, and i18n
│   ├── catalogue_ed.json    # Elite Dangerous 4.2 catalog of 180 XML tags (domains, Status.json guards)
│   ├── actions_ed.json      # Active voice commands, multi-mode mapping, anti-toggle & critical locks
│   ├── personnalites.json   # Built-in & custom personality presets
│   ├── i18n/gui_fr.json     # Externalized GUI labels (ready for v20 EN)
│   └── codex_ed.json        # Local Codex (979 EDAstro+EDSM nebulae/POIs, exobio, geology)
└── modules/                 # Decoupled 19-module Python engine package
    ├── config_loader.py     # Dual-mode (installed / portable) config/secrets loader & secret masking
    ├── binds_manager.py     # Multi-preset StartPreset.4.start parser, DeviceMappings.xml, conflicts & backups
    ├── ed_executor.py       # Native DirectInput executor, foreground window guard, context & Hold mode
    ├── hotas_input.py       # Native DirectInput 8 reader (128 buttons + 4 POVs + GUID) with WinMM fallback
    ├── ptt_engine.py        # Unified PTT engine (HOTAS Hold/Toggle + keyboard backup + hands-free VAD)
    ├── binds_guide.py       # Human HOTAS naming, 0-token voice cheat sheet & 5-mode card builder
    ├── binds_cards.py       # 5 HD 1920px PNG cards & offline A4 printable HTML cheat sheet generator
    ├── gui_helpers.py       # Auto-detections, live API/voice tests, PDF doc launcher, Windows icon/theme
    ├── gui_popups.py        # Centered dark-theme modal pop-ups for Configurator and Commands Studio
    ├── stt_engine.py        # Faster-Whisper GPU CUDA speech recognition + auto CPU fallback
    ├── tts_engine.py        # Edge-TTS synthesis: native WinMM MCI, short cache, pipelining & <50 ms barge-in
    ├── input_engine.py      # DirectInput x64 scancode injector (thread-safe refcount) & clipboard safety
    ├── telemetry_ed.py      # ED log parser, 0.4s alerts, on-foot equipment & proactive navigation
    ├── api_clients.py       # EDSM & Spansh queries (trading, modules, pads, auto-retry)
    ├── oscar_brain.py       # OpenAI GPT-4o-mini brain, synonyms, direct Vision & Function Calling
    ├── text_modes.py        # Deterministic Dictation and Spelling modes (0 tokens)
    ├── hud_overlay.py       # Mode A HUD overlay (single-monitor unlock) & Mode B cheat sheet (SHIFT banner)
    ├── vision_engine.py     # Hybrid OpenAI/Ollama vision, ED window capture & native Photo Mode
    └── codex_ed.py          # Local/personal Codex, FSS analyzer & exploration wallet
```

---

## 📜 License & Trademarks

Open-source project shared for the Elite Dangerous commander community.  
Elite Dangerous is a registered trademark of Frontier Developments plc.
