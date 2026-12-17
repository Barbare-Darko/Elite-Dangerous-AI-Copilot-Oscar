# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="34" class="title-icon"> IA_Elite (Oscar) — Complete User Guide (v20.0)

[![Release v20.0](https://img.shields.io/badge/Release-v20.0%20Standalone-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Windows 64-bit](https://img.shields.io/badge/OS-Windows%2010%2F11%2064--bit-0078D6.svg)](#system-and-software-requirements)
[![100% Standalone](https://img.shields.io/badge/VoiceAttack-Not%20Required%20(100%25%20Standalone)-brightgreen.svg)](#how-much-does-ia_elite-cost-free-features-and-real-budget)
[![Faster-Whisper CUDA / CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![Streaming Multi-AI](https://img.shields.io/badge/Brain-Dual--AI%20Crew%20%2B%20Streaming-orange.svg)](#49-tab-10--science-officer-setup-dual-ai-crew)
[![Hybrid TTS](https://img.shields.io/badge/TTS-Edge--TTS%20%2F%20Piper%20Local-teal.svg)](#41-tab-2--co-pilot-setup-identity-llm-and-edge-tts--piper-local-voice)

> **Language:** 🇬🇧 English *(100% standalone v20.0 user manual: overview, Windows installation with no third-party software, in-flight usage guide, complete Bindings & Commands Workshop + Voice Macros guide, Cheat Sheet cards, 10-tab Settings window, and full command reference).*
>
> *Community Note: This English edition was carefully localized and verified with automated tests across every module, voice command, macro, and cheat sheet, though it has not yet been field-tested orally by native English speakers. Feedback on GitHub is warmly welcome!*

---

## 🧭 Table of Contents

- [Introduction — Discover IA_Elite / Oscar (v20.0)](#introduction--discover-ia_elite--oscar-v200)
  - [How Much Does IA_Elite Cost? (Free Features & Real Budget)](#how-much-does-ia_elite-cost-free-features-and-real-budget)
  - [Overview of What Your Copilot Can Do](#overview-of-what-your-copilot-can-do)
  - [System & Software Requirements](#system-and-software-requirements)
  - [Where Are Your Settings & Files Stored?](#where-are-your-settings-and-files-stored)
- [Chapter 1 — Installation & First-Time Setup](#chapter-1--installation-and-first-time-setup)
  - [1.1 Downloading & Installing via `Install_IA_Elite_v20.0.exe`](#11-downloading-and-installing-via-install_ia_elite_v200exe)
  - [1.2 Minimal Setup — Multi-AI, Voice & Auto-Detections (Step 1)](#12-minimal-setup--multi-ai-voice-and-auto-detections-step-1)
  - [1.3 Safe Preparation of Your Controls (Step 2)](#13-safe-preparation-of-your-controls-step-2)
  - [1.4 Choosing Your Push-To-Talk (PTT) HOTAS Button (Step 3)](#14-choosing-your-push-to-talk-ptt-hotas-button-step-3)
  - [1.5 Essential Settings Inside Elite Dangerous](#15-essential-settings-inside-elite-dangerous)
  - [1.6 Daily Launch: Global Launcher & Live Flight Console](#16-daily-launch-global-launcher-and-live-flight-console)
  - [1.7 Clean Uninstallation & Quick Troubleshooting](#17-clean-uninstallation-and-quick-troubleshooting)
- [Chapter 2 — In-Flight User Guide (Ship, SRV & On Foot)](#chapter-2--in-flight-user-guide-ship-srv-and-on-foot)
  - [2.1 Using IA_Elite Without an API Key (Free Local Mode)](#21-using-ia_elite-without-an-api-key-free-local-mode)
  - [2.2 Everything You Can Ask Oscar (Concrete Examples)](#22-everything-you-can-ask-oscar-concrete-examples)
  - [2.3 Talking to Oscar: HOTAS PTT, Hands-Free & Voice Interruption](#23-talking-to-oscar-hotas-ptt-hands-free-and-voice-interruption)
  - [2.4 Natural Speech & Enhanced Safety (2-Step Confirmation, Context, Focus)](#24-natural-speech-and-enhanced-safety-2-step-confirmation-context-focus)
  - [2.5 Transparent HUD Overlay & Single-Screen Repositioning](#25-transparent-hud-overlay-and-single-screen-repositioning)
  - [2.6 Voice Cheat Sheet & In-Flight Controls Overlay](#26-voice-cheat-sheet-and-in-flight-controls-overlay)
  - [2.7 Exploration, FSS Analysis, Exploration Wallet & Proactive Navigation](#27-exploration-fss-analysis-exploration-wallet-and-proactive-navigation)
  - [2.8 On Foot (Odyssey): Tools, Weapons, Radial Wheels & Survival Alerts](#28-on-foot-odyssey-tools-weapons-radial-wheels-and-survival-alerts)
  - [2.9 AI Vision ("Look at...") & Automated Photo Mode ("Take a photo")](#29-ai-vision-look-at-and-automated-photo-mode-take-a-photo)
  - [2.10 Trade, Outfitting (Spansh), Distances (EDSM), Fleet & Telemetry](#210-trade-outfitting-spansh-distances-edsm-fleet-and-telemetry)
  - [2.11 Text Modes: Dictation & NATO Spelling](#211-text-modes-dictation-and-nato-spelling)
- [Chapter 3 — Bindings & Commands Workshop + Cheat Sheets (Complete Guide)](#chapter-3--bindings-and-commands-workshop-cheat-sheets-complete-guide)
  - [3.1 The Principle in 30 Seconds: Primary (Your Hands) vs Secondary (Oscar)](#31-the-principle-in-30-seconds-primary-your-hands-vs-secondary-oscar)
  - [3.2 Exploring the Interface: 6 Tabs, 2 Sub-Tabs & 5 Filters](#32-exploring-the-interface-6-tabs-2-sub-tabs-and-5-filters)
  - [3.3 Naming Your HOTAS & Gamepad Buttons in Plain English](#33-naming-your-hotas-and-gamepad-buttons-in-plain-english)
  - [3.4 Editing a Player Control (`<Primary>`) & Toggle / Hold Modes](#34-editing-a-player-control-primary-and-toggle-hold-modes)
  - [3.5 Configuring Voice Commands & AI Shortcuts (`<Secondary>`)](#35-configuring-voice-commands-and-ai-shortcuts-secondary)
  - [3.6 Auto-Completing Missing Keys & Resolving Conflicts](#36-auto-completing-missing-keys-and-resolving-conflicts)
  - [3.7 Saving Safely (`_IA_Elite` Copy & Automatic Backups)](#37-saving-safely-_ia_elite-copy-and-automatic-backups)
  - [3.8 Generating HD Cheat Sheet Cards (5 PNGs + Printable A4 HTML Page)](#38-generating-hd-cheat-sheet-cards-5-pngs-printable-a4-html-page)
  - [3.9 Tab ⚡ Macros: PIP Profiles & Multi-Step Sequences (v20.0)](#39-tab--macros-pip-profiles-and-multi-step-sequences-v200)
- [Chapter 4 — Customization via the Settings Window (10 Tabs)](#chapter-4--customization-via-the-settings-window-10-tabs)
  - [Overview of Settings & Tab 1: Account & Paths](#overview-of-settings-and-tab-1-account-and-paths)
  - [4.1 Tab 2: Co-Pilot Setup (Identity, LLM & Edge-TTS / Piper Local Voice)](#41-tab-2--co-pilot-setup-identity-llm-and-edge-tts--piper-local-voice)
  - [4.2 Tab 3: Push-To-Talk HOTAS, Hands-Free & Keyboard Timings](#42-tab-3--push-to-talk-hotas-hands-free-and-keyboard-timings)
  - [4.3 Tab 4: HUD Overlay (Auto Cockpit Perspective)](#43-tab-4--hud-overlay-auto-cockpit-perspective)
  - [4.4 Tab 5: Hybrid AI Vision & Photo Mode](#44-tab-5--hybrid-ai-vision-and-photo-mode)
  - [4.5 Tab 6: Proactive Navigation](#45-tab-6--proactive-navigation)
  - [4.6 Tab 7: Synonyms, Natural Language & Text Modes (Dictation / Spelling)](#46-tab-7--synonyms-natural-language-and-text-modes-dictation--spelling)
  - [4.7 Tab 8: Ship Catalogue (and SRVs)](#47-tab-8--ship-catalogue-and-srvs)
  - [4.8 Tab 9: Ship Commands Dashboard, Workshop & Cheat Sheets](#48-tab-9--ship-commands-dashboard-workshop-and-cheat-sheets)
  - [4.9 Tab 10: Science Officer Setup (Dual-AI Crew)](#49-tab-10--science-officer-setup-dual-ai-crew)
- [Appendix — Complete Command Reference](#appendix--complete-command-reference)
  - [A.1 Smart & Local Commands Handled Directly by Oscar](#a1-smart-and-local-commands-handled-directly-by-oscar)
  - [A.2 Complete Elite Dangerous Controls Table (Ship, SRV, On Foot, General & Camera)](#a2-complete-elite-dangerous-controls-table-ship-srv-on-foot-general-and-camera)

---

# Introduction — Discover IA_Elite / Oscar (v20.0)

**IA_Elite** *(whose default copilot is named **Oscar** — fully renameable and customizable)* is an intelligent, proactive voice copilot designed for **Elite Dangerous** commanders (*Odyssey* & *Horizons*), usable on both flat screens (with or without **Tobii Eye Tracker 5**) and in virtual reality (**Meta Quest 3**, etc.).

Since **version 19**, IA_Elite is **100% standalone** *(no paid third-party software, no Windows Administrator rights required)*: it reads your **HOTAS / HOSAS / Joystick** and **Xbox Gamepad** directly, and sends commands to your ship, SRV, and on-foot character via native keyboard shortcuts. It can also remind you of any forgotten button or keybinding by voice. A full visual **Bindings & Commands Workshop** lets you edit your controls (keyboard, joystick, voice) and **multi-step macros**, and generates printable **PNG / HTML Cheat Sheet cards**.

> 🚀 **Major Highlights of v20.0:**
> * **⚡ Real-Time Voice Streaming:** Oscar starts speaking as soon as the **first sentence** is received from the AI. On longer answers, perceived latency is cut by 2× to 3× on Edge-TTS and voice startup becomes near-instant on **Piper Local**!
> * **👥 Independent Dual-AI Crew (Copilot + Science Officer):** Fly with both a copilot (e.g., *Oscar*) and a science officer (e.g., *Jarvis*), each with their own name and personality. Pick one of the **4 built-in scientific profiles** (or write your own), assign each crew member their own voice (**Edge-TTS** or **Piper Local** + dedicated speech speed) and their own AI brain, then switch naturally (*"Put Jarvis on"* ↔ *"Back to Oscar"*) with custom or AI-generated handoff replies.
> * **⚡ Voice Macros (PIP Profiles & Multi-Step Sequences):** A new **`⚡ Macros`** tab in the Bindings Workshop lets you build and edit cockpit sequences visually. Ships with **7 ready-to-use macros** (4 PIP profiles, *Landing Prep*, *Request Docking*, *Auto-Docking ON/OFF*) controllable in natural language.
> * **📐 Auto 3D Cockpit Perspective for the HUD:** The transparent HUD now tilts automatically in 3D based on its position on your screen.
> * **🛡️ Mining Combat Alert Fix:** The *"under enemy fire"* alert no longer triggers falsely while laser/seismic mining asteroids.
> * **✨ Polish & Ergonomics:** **Multi-AI** First-Time Setup Wizard, redesigned **2-line Flight Console header** displaying your real custom HOTAS/Gamepad button names, and live `<Primary>` duplicate conflict detection in the Workshop.

## How Much Does IA_Elite Cost? (Free Features & Real Budget)

**All software is 100% free:** IA_Elite (open-source), its Windows installer, local speech recognition on your PC, **Microsoft Edge-TTS** neural voices or **offline local voices (Piper TTS)**, the transparent HUD, the Bindings Workshop, Cheat Sheet cards, the **Local INARA** assistant, and galactic services (Spansh, EDSM, EDAstro).

The only optional external cost depends on the AI brain you pick — and it is completely **optional** thanks to **Ollama (100% local & free)**:

| Item | Cost Type | Typical Budget |
| :--- | :--- | :--- |
| **OpenAI API (`gpt-4o-mini`)** *(or Google Gemini / Mistral / Groq)* | Pay-as-you-go (prepaid credit, no subscription) | **~$0.05 to $0.15 per active flight hour** (`gpt-4o-mini`: **~100–200 h / $1**; Google Gemini with Live Web Search: **5,000 free searches / month**). |
| **Ollama (100% Local)** *(optional — see [setup guide right below](#how-to-install-ollama-100-free-local-ai))* | **$0** (runs on your own PC) | Free and offline (no cloud API key needed). |

> 💡 **Good to Know — 100% Free Features (No AI Credit Used):** direct cockpit commands, short macros, Voice Cheat Sheet (*"What key is boost?"*), In-Flight Controls Overlay (*"Show my bindings"*), HUD showing/repositioning, Photo Mode, Proactive Navigation (system arrival, honk, return home), autonomous ship/survival alerts (shields, overheat, combat, oxygen), critical command confirmation, Dictation Mode, and NATO Spelling Mode all run **100% locally at zero cost**!

> 🔑 **How to Get and Top Up an AI API Key (Prepaid Credit — No Subscription):**
> 1. **Note for OpenAI:** the OpenAI API is **separate** from a ChatGPT Plus subscription — you do NOT need to pay $20/month!
> 2. Go to **[platform.openai.com](https://platform.openai.com/)** and sign in (or create an account).
> 3. Click the **Gear icon (Settings)** at top right → **Billing** → **Add to credit balance** to add a small prepaid credit (e.g. **$5 or $10**, no monthly subscription). *(Tip: leave **Auto-recharge** disabled to stay 100% in control of your budget.)*
> 4. Then go to **Dashboard → API keys** → **Create new secret key**, copy the key starting with `sk-proj-...`, and paste it into the Setup Wizard (or Settings → Tab 2 / Tab 10).
>
> **If you prefer other AI providers**, you can generate an API key on these platforms:
> * **Google Gemini:** **[aistudio.google.com/apikey](https://aistudio.google.com/apikey)** *(very fast, low cost, includes 5,000 free Google Web Searches/month)*
> * **Mistral AI:** **[console.mistral.ai](https://console.mistral.ai/)**
> * **Groq:** **[console.groq.com/keys](https://console.groq.com/keys)** *(ultra-fast inference, generous free tier)*
> * **OpenRouter:** **[openrouter.ai/keys](https://openrouter.ai/keys)** *(unified access to dozens of AI models)*

### How to Install Ollama (100% Free Local AI)?

If you prefer to run your copilot's AI brain **directly on your PC** (no cloud account or API key), install **Ollama** in 2 minutes:
1. Download and install Ollama from **[ollama.com/download](https://ollama.com/download)** (Windows).
2. Open a Windows command prompt and download a model suited for piloting (with good tool-calling support), for example:  
   `ollama pull qwen2.5:7b` *(recommended, ~4.7 GB)* or `ollama pull llama3.1:8b` *(~4.9 GB)*.
3. In the Setup Wizard or **Settings (Tab 2 or Tab 10)**, select **Ollama (Local $0)** and pick your model from the list: IA_Elite automatically detects Ollama as soon as it is installed!

> 💡 **Hardware Tip for Ollama:** a graphics card with **8 GB VRAM or more** is recommended for snappy in-flight replies (otherwise pick an ultra-cheap cloud provider like `gpt-4o-mini` or Google Gemini, which uses **0%** of your graphics card).

## Overview of What Your Copilot Can Do

IA_Elite is built for **natural speech**: no need to memorize rigid scripts — just talk to Oscar like a real copilot!

| What You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Deploy landing gear"* / *"Open FSS"* | Immediately sends the keybinding while checking the current state *(never retracts landing gear if it is already deployed)*. |
| *"Combat mode"* / *"Max defense"* / *"Landing prep"* | **Voice Macros:** automatically sets exact PIP profiles (`2-0-4`, `2-4-0`, `4-2-0`, `2-2-2`) or runs multi-step checklists (throttle 0% + landing gear + PIPs). |
| *"What key is boost?"* / *"Show my camera bindings"* | Answers by voice with **your own custom HOTAS button names** (*"Boost: Throttle Thumb"*) or opens the full Controls Overlay over the game without stealing focus. |
| *"Silent running"* / *"Jettison all cargo"* | **2-Step Safety Lock:** executes nothing on the first pass and asks for spoken confirmation (*"Confirm"* or *"Cancel"* within 15 s). |
| *"Unlock overlay"* → *(drag with mouse)* → *"Lock overlay"* | Lets you reposition the HUD with your mouse even on a single screen, with automatic 3D cockpit tilt and automatic focus return to the game. |
| *"Anything interesting in this system?"* | Analyzes your FSS scan, displays prioritized targets sorted by distance on the HUD (`P.1 422LS 1b ~5-10M`, rare materials…), and summarizes what's worth mapping. |
| *"How much is my exploration data worth?"* | Calculates your unsold onboard data (Cartography, Exobiology with 5× First Footfall bonus & in-progress samples, Codex vouchers). |
| *"Target next system in route"* | Locks your next jump — and if Odyssey forgot your route after disembarking, automatically pops the Galaxy Map open and closed to reload it! |
| *"Look, what is that red nebula?"* / *"What plant is this?"* | Captures only the Elite Dangerous window, cross-checks your position and personal Codex, and identifies the nebula or species without guessing. |
| *"Take a photo"* | Hides Oscar's overlay and the in-game camera HUD, saves a full-resolution PNG screenshot, then restores everything automatically. |
| *"Draw suit tool"* / *"Stow tool"* | Strictly separates on-foot tools from weapons: never holsters your weapon if you said *"Stow tool"* (and vice versa). |
| *"Where can I sell Platinum within 100 light-years?"* | Queries Spansh filtered by your ship's landing pad size (PAD), displays the best station on the HUD, and copies the system name to your clipboard. |
| *"How much graphene do I have?"* / *"What am I missing for night vision?"* | **Local INARA:** reads your ship & Odyssey locker stocks, checks the exact blueprint, and tells you what is missing (or locates the nearest Material Trader / Interstellar Factors via Spansh). |
| *"Put Jarvis on"* → *"What's the weather today? / Explain black holes"* | **Dual-AI Crew & Streaming:** hands comms over to your Science Officer (dedicated name, voice, speed & AI brain + optional Live Web Search) speaking from the very first sentence. |
| *"Dictation mode"* → *"o7 Commanders!"* → *"Send"* | Types and sends your message in in-game chat (or Discord) without taking your hands off the HOTAS. |
| *(Automatic, hands-free)* | Alerts you in real time if shields drop, you come under attack (no false alerts while mining), suit oxygen runs low, or welcomes you home when jumping back to your home system! |

## System & Software Requirements

| Component | Recommendation | Notes |
| :--- | :--- | :--- |
| **Operating System** | Windows 10 / 11 (64-bit) | Installed and run in **standard user mode** (zero Administrator rights needed). |
| **Python** | Installed automatically if missing | The Windows installer detects Python automatically (or downloads and installs it for you) with nothing to configure. |
| **Graphics Card** | NVIDIA GTX 1060 / RTX (recommended) **or AMD / Intel** | On NVIDIA cards, speech recognition is GPU-accelerated automatically (< 0.2 s). On PCs without an NVIDIA GPU, IA_Elite **automatically falls back to CPU** (slightly slower, ~1 s). |
| **Controllers** | HOTAS, HOSAS, Joystick, Xbox Gamepad **or Keyboard only** | All joysticks, throttles, POV hats, paddles, and Xbox controllers are detected natively. |
| **Elite Dangerous** | **Borderless** display mode | Required to display the HUD Overlay / Controls Cheat Sheet over the game and for AI Vision / Photo Mode. |
| **AI Brain** | **OpenAI**, **Google Gemini**, **Mistral**, **Groq**, **OpenRouter** key or **Local Ollama ($0)** | Prepaid credit (a few dollars lasts months) — or **$0** with Local Ollama or Local Mode without an API key. |
| **Optional** | **EDSM** API key (free); **Piper Local TTS** (1-click install in Tab 2) | 100% optional. |

## Where Are Your Settings & Files Stored?

With the Windows installer, the application and your personal data are kept in two separate folders — **your API keys, settings, macros, HOTAS button names, and flight log survive every update intact!**

* **Application folder:** `%LOCALAPPDATA%\IA_Elite\app` *(updated automatically by the installer)*
* **Personal data folder:** `%LOCALAPPDATA%\IA_Elite\data` *(1-click access from the Launcher → "Data folder" or Settings → Tab 1)* — stores your **PNG / HTML Cheat Sheets** (`fiches_binds\`), settings, macros, and local Piper voices.

> 💡 **Good to Know:** your original Elite Dangerous binding files are **never** overwritten. On your first save in the Workshop, IA_Elite creates a dedicated `_IA_Elite` copy and automatically keeps your last 10 timestamped backups.

---

# Chapter 1 — Installation & First-Time Setup

> 🟢 **No AI API Key Yet?** The entire installation, Setup Wizard, Launcher, Settings window, and Bindings Workshop work **100% without an API key**. On Step 1 of the Wizard, simply choose **Local Mode $0 without API key** (or **Local Ollama**) to explore IA_Elite first.

This chapter walks you step by step through installing **IA_Elite v20.0** in just a few minutes using its dedicated Windows installer — **no VoiceAttack**, **no Administrator rights**, and zero risk to your existing HOTAS profiles.

## 1.1 Downloading & Installing via `Install_IA_Elite_v20.0.exe`

### Step A — Download the Official Installer
1. Go to the official GitHub Releases page:  
   👉 **[github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)**
2. Under the latest release (**v20.0**), expand **Assets** and download **`Install_IA_Elite_v20.0.exe`**.

### Step B — Run the Installer (No Admin Rights)
Simply double-click **`Install_IA_Elite_v20.0.exe`**.

> ⚠️ **If Windows SmartScreen or Windows Defender shows a warning:**  
> This is completely normal for an independent open-source project without a paid commercial signing certificate.  
> • **Blue SmartScreen prompt** ("Windows protected your PC"): click **"More info"**, then **"Run anyway"**.  
> • **Windows Defender heuristic alert** (e.g., `Trojan:Win32/Bearfoos.B!ml`): this is a **known false positive** affecting unsigned Inno Setup installers (confirmed clean on VirusTotal). You can allow the file in *Windows Security → Virus & threat protection → Protection history* — the full source code is 100% open and auditable on GitHub.

> ℹ️ **Zero Admin Rights:** the installer will never ask for Administrator elevation. Everything installs cleanly inside your Windows user account so keystrokes are delivered reliably to Elite Dangerous.

### Step C — Installation Flow (2 to 4 Minutes)
1. **Language Selection:**  
   Select **English** (or **Français**) on the very first screen — IA_Elite automatically configures all menus, voice commands, macros, voices, and documentation for your chosen language.
2. **Destination Folder:**  
   Defaults to your user folder (`AppData\Local\IA_Elite\app`). Keep the default path and click **Next**.

   <img src="Screenshot/Install_2_Dossier.png" alt="Destination folder selection" width="320">

3. **Additional Tasks & Summary:**  
   Leave **"Create an IA_Elite Desktop shortcut"** checked (a Start Menu shortcut is also created automatically), then click **Install**.
4. **Automatic Environment Setup (2 to 4 minutes):**  
   A console window opens briefly to install Python if needed, detect your graphics card (NVIDIA acceleration or automatic CPU mode), and prepare all IA_Elite components — sit back and let it finish!
5. **Finish Installation:**  
   Leave **"Launch IA_Elite First-Time Setup Wizard"** checked and click **Finish**.

   <img src="Screenshot/Install_3_Fin.png" alt="Finish installation" width="320">

## 1.2 Minimal Setup — Multi-AI, Voice & Auto-Detections (Step 1)

At the end of installation, the **First-Time Setup Wizard** opens in **3 guided steps**. *(If you close it early, everything can be configured anytime later in Settings.)*

On **Step 1 — Choose your AI, Voice & Check Auto-Detections**:

1. **Choose your AI provider & model:**
   * **OpenAI**, **Google Gemini**, **Ollama (100% local, $0)**, **Mistral AI**, **Groq**, **OpenRouter**, **Custom Server**, or **Local Mode $0 without API key**.
   * Paste your **AI API key** if you picked a cloud provider, then click **`Test`**: the indicator turns green (<span style="color:#2ECC71; font-weight:bold;">● Connection valid</span>) and the available models list refreshes.
   * If you selected **Ollama**, a red warning appears automatically if Ollama is not yet installed on your PC.
2. **Choose your speech synthesis engine:** **Microsoft Edge-TTS (Cloud — natural)** or **Piper Local (Offline, near-instant, 0 VRAM)**.
3. **Check the auto-detections** below:
   * **Elite Dangerous Journals Folder** → <span style="color:#2ECC71; font-weight:bold;">● Detected</span>
   * **HOTAS / Gamepad Controllers** *(make sure your controllers are plugged into USB before opening the wizard)*, **Commander (CMDR)** read from your saves, and **Hardware / STT** (`NVIDIA CUDA` or `CPU`).
4. Click **`Next >`** to save and continue.

![First-Time Setup Wizard — Step 1: Multi-AI, Voice and Auto-Detections](Screenshot/Wizard_1_v20_en.png)

> 💡 **EDSM Key (Optional):** you do not need an EDSM key to start. You can add it later in **Settings → Tab 1 (`1. Account & Paths`)**.

## 1.3 Safe Preparation of Your Controls (Step 2)

On **Step 2 — Commands & Bindings**, the wizard offers to open the **Bindings & Commands Workshop**:

* **Why this step?** To control your ship by voice **without touching your HOTAS buttons**, IA_Elite uses the **Secondary (`<Secondary>`)** column of your Elite Dangerous bindings file.
* **Zero risk to your current setup:** on first save, the Workshop leaves your original profile **100% untouched** and creates a dedicated copy suffixed **`_IA_Elite`** (for example `MyHOTAS_IA_Elite.4.2.binds`).
* **In one click (`⚡ Complete Keys`)**, the Workshop can automatically fill in all missing secondary keyboard keys with zero collisions!

> 👉 To master every feature of the Workshop (human-friendly HOTAS button names, `<Primary>` / `<Secondary>` capture, Toggle/Hold modes, voice conflicts, PNG/HTML Cheat Sheets, and Macros), see **[Chapter 3 — Bindings & Commands Workshop](#chapter-3--bindings-and-commands-workshop-cheat-sheets-complete-guide)**!

## 1.4 Choosing Your Push-To-Talk (PTT) HOTAS Button (Step 3)

On **Step 3 — PTT Button & Finish**, pick the button on your joystick, throttle, gamepad, or keyboard that opens the mic to talk to your copilot:

![First-Time Setup Wizard — Step 3: PTT Button Capture](Screenshot/Wizard_3_v20_en.png)

1. **HOTAS / Xbox Gamepad Button:** click **`● Capture button...`** and press your preferred button *(all buttons and POV hats are detected natively)*.
2. **Automatic Conflict Detection:** if the button is already used as a `SHIFT` modifier or bound to an action in Elite Dangerous, IA_Elite warns you immediately and lets you choose: clear it in your `.binds`, keep it as-is (flagged `⚠ PTT` in the Workshop), or pick another button.
3. **Keyboard PTT Key (Keyboard/Mouse players or backup key):** click **`⌨ Capture key...`** to bind any single key (`Space`, `Alt`, `Ctrl`, `F9`…) or shortcut (`Ctrl+Shift+F9` by default).
4. *(Hold vs Toggle mode, an optional **2nd Alternate PTT button**, and **Hands-Free** mode can be adjusted anytime in Settings → Tab 3.)*
5. Click **`Finish & Open Launcher`**!

> 💡 **Mic Tip:** a **headset mic** or directional desk mic gives the cleanest recognition (especially in Hands-Free mode).

> 🎙️ **Discord Wing Tip:** If you use voice activity on Discord with friends, go to **Discord → Settings → Keybinds → Add a Keybind**, choose **`Push to Mute`**, and assign the exact same button as your HOTAS PTT. Your Discord mic will mute automatically whenever you talk to Oscar!

## 1.5 Essential Settings Inside Elite Dangerous

Before your first flight, make these **2 quick checks** inside Elite Dangerous:

1. **Display Mode:** go to *Options → Graphics → Display* and select **Borderless** — required to display the HUD Overlay and **Controls Cheat Sheet** over the game, as well as for AI Vision and Photo Mode.
2. **Select your `_IA_Elite` profile in all 4 control categories:** go to *Options → Controls* and pick your new **`..._IA_Elite`** profile in **each of the 4 categories**:
   * **General Controls**
   * **Ship Controls**
   * **SRV Controls**
   * **On Foot Controls**

   Then click **Apply**. *(If you use separate binding files per mode, IA_Elite manages 1 to 4 separate profiles automatically — simply select the matching `_IA_Elite` copy in each tab.)*

## 1.6 Daily Launch: Global Launcher & Live Flight Console

### The Global Launcher `IA_Elite`

Double-click the single **`IA_Elite`** shortcut (Desktop or Start Menu). The **Global Launcher** puts everything in one place:

<img src="Screenshot/Launcher_v20_en.png" alt="IA_Elite v20.0 Global Launcher" width="360">

* **Summary Header:** shows your active copilot, **CMDR** name, and detected STT engine (**NVIDIA CUDA** or **CPU auto**).
* **`> Launch IA_Elite`** *(orange button)*: opens the **Flight Console** and starts your 100% standalone voice copilot immediately.
* **`⚙ Configure IA_Elite`**: opens the **10-tab Settings window**.
* **`⌨ Bindings & Commands Workshop (HOTAS / Voice)`**: opens the full Workshop to edit `<Primary>` / `<Secondary>` bindings, rename HOTAS buttons, edit macros, or generate Cheat Sheet cards.
* **Quick Footer Links:** 1-click access to **Open Documentation (PDF)** and **Data folder** (`%LOCALAPPDATA%\IA_Elite\data`).

### The Live Flight Console

When you click **`> Launch IA_Elite`**, the Launcher hands over to the **Flight Console** — a clean live dashboard that stays quietly in the background (or on a second screen) throughout your flight session.

![IA_Elite v20.0 Live Flight Console](Screenshot/Console_v20_en.png)

1. **Top Status Header (2 clean lines):**
   * The status pill transitions from **`● Initializing...`** *(orange)* to **`● Listening (Ready)`** *(green)* once speech recognition, controllers, and bindings are ready.
   * **Line 1:** summarizes your **Crew** (e.g., `Oscar + Jarvis`), **CMDR**, speech engine (`NVIDIA CUDA` / `CPU`), voice engine (`Edge-TTS` / `Piper`), and active AI models.
   * **Line 2:** shows your **Primary PTT** and **Alternate PTT** using your **custom HOTAS / Gamepad names**, plus your backup keyboard shortcut and Hands-Free status.
2. **Top-Right Control Buttons:**
   * **`Documentation`**: opens this PDF manual.
   * **`Settings`**: opens the 10-tab Settings window *(click Stop then Restart in the Console afterward to apply changes)*.
   * **`■ Stop IA_Elite` / `▶ Restart IA_Elite`**: cleanly shuts down your copilot and releases any held keys.
3. **Live Communications Log (3 columns):**
   * **`You said (Whisper)`**: timestamp and exact recognized phrase.
   * **`Copilot response`**: spoken reply generated.
   * **`Action executed`**: instant color coding:
     * 🟠 **Orange**: control executed in Elite Dangerous (e.g., `Deploy Landing Gear`).
     * 🟢 **Green**: lookup or calculation completed (Wallet, Spansh, EDSM, Local INARA…).
     * 🔵 **Blue**: greeting, **HUD Overlay**, **Cheat Sheet**, **Anti-Toggle** (redundant press avoided), **Photo Mode**, or **Hands-Free wake**.
     * 🔴 **Red**: safety block or **2-step confirmation prompt**.
4. **Collapsible Raw Technical Logs Drawer:**
   * Click **`> Show raw technical logs (debug)`** to inspect or copy logs if you ever need support (API keys are automatically redacted).

### 3 Quick Tests for Your First Flight

Once the indicator is green (**`● Listening (Ready)`**) and **Elite Dangerous is in the foreground**:
* Say *"Show overlay"* → the transparent overlay appears over the game.
* Say *"What key is ship lights?"* → Oscar answers immediately with your HOTAS button name.
* Say *"Lights on"* → ship lights turn on, then say *"Lights on"* again → Oscar sees they are already on and doesn't toggle them back off!

## 1.7 Clean Uninstallation & Quick Troubleshooting

### Cleanly Uninstalling IA_Elite
Use *Windows Settings → Apps → IA_Elite → Uninstall* (or *Start Menu → IA_Elite → Uninstall IA_Elite*):
* Close any open IA_Elite window first.
* The application and its temporary files are **completely removed**.
* At the end, a dialog asks whether you want to **keep** or **delete** your personal data *(click **No** if you plan to reinstall or upgrade)*. **Your Elite Dangerous bindings and save journals are never touched.**

### Quick Troubleshooting

| Symptom | Likely Cause | Solution |
| :--- | :--- | :--- |
| Oscar says *"Elite Dangerous is not in the foreground, command cancelled"* | You Alt-Tabbed to another window (Discord, browser, Console) | Intentional safety guard: click back inside **Elite Dangerous** to restore focus. |
| Copilot speaks, but nothing happens in game | Your `..._IA_Elite` profile isn't selected in all 4 Elite tabs, or the `<Secondary>` key is empty | Select `..._IA_Elite` in *General, Ship, SRV, On Foot* inside Elite, or open the **Workshop** and check the **Missing Keys** filter. |
| My HOTAS PTT button also triggers an in-game action | That button is still bound in `<Primary>` in your `.binds` | Open the **Workshop** and select the **`⚠ Conflicts`** filter: all controls sharing your mic button are flagged **`⚠ PTT`**. |
| Overlay / Cheat Sheet doesn't show up, or Vision captures black | Elite Dangerous is in *Fullscreen* exclusive mode | Switch the game to **Borderless** in *Options → Graphics → Display*. |
| Can't grab the HUD with the mouse (single screen) | The HUD is click-through by design | Simply say **"Unlock overlay"**, drag it with your mouse, then **right-click** or say **"Lock overlay"**. |
| Hands-Free mode doesn't respond | Disabled by default (to avoid accidental triggers on Discord) | Enable it in **Settings → Tab 3**, click **Save**, then **Stop / Restart IA_Elite** in the Console. |
| Slow transcription (~1 to 2 s) | Faster-Whisper is running in automatic CPU mode (no NVIDIA GPU) | Normal on AMD/Intel GPUs. On NVIDIA cards, update your GPU drivers and re-run the installer. |
| Photo Mode leaves `UI [JOYSTICK]` in a corner | Camera HUD fade-out delay is too short | Increase the post-HUD-hide delay (e.g., `3.5` to `4.0 s`) in **Settings → Tab 5 → Advanced Settings**. |

---

# Chapter 2 — In-Flight User Guide (Ship, SRV & On Foot)

## 2.1 Using IA_Elite Without an API Key (Free Local Mode)

> 💡 **Don't have an API key yet (and haven't installed Ollama)? You can still use IA_Elite for free!**  
> By selecting **Local Mode $0 without API key**, IA_Elite starts cleanly and lets you organize your entire HOTAS, generate Cheat Sheet cards, and use every local feature — only open-ended conversation, flexible long-sentence interpretation, and on-demand AI lookups require an AI brain (cloud API key or local Ollama).

| Area / Feature | Without API Key | What Works |
| :--- | :---: | :--- |
| **Bindings Workshop + HOTAS Naming + Macros** | 🟢 **100% active** | Edit your bindings, live capture, conflict checks, short-phrase macros. |
| **HD Cheat Sheet Cards (5 PNGs + Printable A4 HTML)** | 🟢 **100% active** | Full offline generation of all 5 cards with `SHIFT` reminder banner. |
| **Voice Cheat Sheet & In-Flight Controls Overlay** | 🟢 **100% active** | *"What key is boost?"*, *"Show my SRV bindings"*, *"Close cheat sheet"*. |
| **HUD Overlay & Single-Screen Repositioning** | 🟢 **100% active** | *"Show / Hide / Unlock / Lock overlay"*. |
| **Automated Photo Mode** | 🟢 **100% active** | *"Take a photo"* (auto hide/restore HUD & camera UI + full-res PNG). |
| **Autonomous Ship & Survival Alerts** | 🟢 **100% active** | Shields down, overheat, low fuel, interdiction, enemy attack, on-foot oxygen/health. |
| **Proactive Navigation (Jumps & Honk)** | 🟢 **100% active** | Home system welcome, first discovery / EDSM on new systems, Discovery Scanner summary. |
| **Text Modes (Dictation & NATO Spelling)** | 🟢 **100% active** | *"Dictation mode"* and *"Spelling mode"* for chat and Galaxy Map search. |
| **Direct Cockpit Orders & Short Macros** | 🟢 **100% active** | *"Lights on"*, *"Retract landing gear"*, *"Combat mode"*… |
| **AI Vision ("Look at…")** | 🟡 **AI API Key and/or Ollama** | Works free locally with Ollama (no API key), or via any Vision-capable cloud AI key (OpenAI, Gemini, Mistral…). |
| **Open Conversation, Personality & Complex Queries (Spansh, Local INARA, Wallet…)** | 🔑 **AI Brain Required** | Requires an API key (OpenAI, Gemini, Mistral, Groq…) or **free local Ollama**. |

> 💡 **To unlock everything later:** enter an API key (or choose Ollama) in **Settings → Tab 2**, click Save, and restart IA_Elite in the Console.

---

## 2.2 Everything You Can Ask Oscar (Concrete Examples)

Here is an overview of natural everyday phrases — speak freely, Oscar understands your phrasing!

### 🛸 Flight, Navigation & Combat (Ship & SRV)
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Deploy landing gear"* / *"Retract landing gear"* | Operates landing gear while checking its real state *(never retracts it if already deployed)*. |
| *"Show orbit lines"* / *"Hide orbit lines"* | Toggles orbit lines on or off. |
| *"Lights on"* / *"Night vision on"* | Controls lights and night vision for your active vehicle (ship or SRV). |
| *"Open galaxy map"* / *"Open system map"* | Opens or closes maps (works in Ship, SRV, and On Foot). |
| *"Target next system in route"* | Locks the next jump (and automatically reloads your route via the Galaxy Map if Odyssey forgot it). |
| *"Analysis mode"* / *"Combat mode"* | Switches your ship or SRV HUD mode safely. |
| *"Silent running"* / *"Disable silent running"* | **2-Step Confirmation** on activation (*"Confirm"* / *"Cancel"*), then **instant shutdown** on deactivation! |
| *"Deploy heat sink"* / *"Fire chaff"* | Fires countermeasures immediately. |
| *"Use shield cell bank"* | Fires a shield cell bank in your ship (and automatically uses a suit energy cell when on foot). |
| *"Target highest threat"* / *"Next subsystem"* / *"Fighter attack target"* | Controls targeting and ship-launched fighter orders. |
| *"Recall ship"* / *"Toggle turret"* / *"Release handbrake"* | Operates your SRV on planetary surfaces. |

### 🗺️ Voice Cheat Sheet & In-Flight Controls Overlay
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"What key is boost?"* / *"Where is chaff?"* | Tells you immediately by voice **your custom HOTAS button name** (e.g. *"Engine Boost is bound to Throttle Thumb"*) and flashes it on the overlay. |
| *"How do I deploy a heat sink?"* / *"Which button is camera?"* | Same instant lookup in natural phrasing, tailored to your current mode (*Ship*, *SRV*, *On Foot*). |
| *"Show my bindings"* / *"Show my controls"* | Opens the **Controls Cheat Sheet Overlay** for your current mode over the game (zero focus steal), with your **SHIFT** modifier banner at top. |
| *"Show my camera bindings"* / *"Show SRV controls"* / *"Show on foot bindings"* | Opens the cheat sheet for the exact requested mode. |
| *"Close bindings"* / *"Hide cheat sheet"* | Closes the Controls Overlay instantly (also auto-hides after 40 s). |

### 🔭 Exploration, FSS & Exobiology
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Open FSS"* / *"Exit FSS"* / *"Exit DSS"* | Opens or closes your exploration scanners. |
| *"Planet back view"* / *"Planet front view"* | Flips the DSS planet view to check probe coverage. |
| *"Anything interesting in this system?"* | Analyzes your FSS scan and lists profitable targets (DSS terraformables, exobiology with realistic Vista Genomics ranges, rare materials, rings) by voice and on the HUD. |
| *"Where can I find Selenium in this system?"* | Filters the system for the requested raw material with surface percentage and distance in light-seconds. |
| *"How much is my exploration data worth?"* | Totals your unsold onboard data: Cartography, Exobiology (ready species, in-progress samples, 5× First Footfall bonus), and Codex vouchers. |

### 🥾 On Foot (Odyssey)
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Suit tool"* / *"Energy link"* / *"Profile analyser"* | Equips the requested tool (warns if already in hand without stowing it). |
| *"Next tool"* / *"Switch tool mode"* | Cycles strictly between your 3 tools (never draws a weapon) or switches tool mode. |
| *"Primary weapon"* / *"Secondary weapon"* / *"Reload weapon"* | Manages your weapons separately from your tools. |
| *"Stow tool"* / *"Holster weapon"* | Stows only if you are holding the matching type *(refuses to holster your weapon if you said "Stow tool" and vice versa!)*. |
| *"Flashlight on"* / *"Flashlight off"* / *"Shield on"* / *"Use medkit"* | Controls suit flashlight (anti-toggle), personal shield, and Medkit. |
| *"Item wheel"* / *"Emote wheel"* / *"Insight hub"* | Opens the requested radial wheel while cleanly closing any previously open wheel. |

### 👁️ AI Vision, Camera & Photo Mode
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Look, how long until arrival?"* | Reads the ETA timer, speed, and distance directly off your cockpit HUD. |
| *"Look, what plant is this?"* / *"What is that red nebula?"* | Identifies the species or nebula by cross-checking your position and personal Codex (`NEW` vs `ALREADY SEEN`). |
| *"Toggle camera suite"* / *"Exit camera"* / *"Hide camera HUD"* | Controls the external camera suite and its HUD. |
| *"Take a photo"* | Hides Oscar's overlay and the in-game camera HUD, saves a full-resolution PNG screenshot, and restores everything automatically. |

### 🛠️ Engineering, Material Stocks & Station Services — Local INARA
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"How much graphene and arsenic do I have?"* / *"How many suit schematics?"* | Reads your live exact stocks (ship materials + Odyssey locker) and shows details on the HUD. |
| *"What am I missing for FSD grade 5?"* / *"… for night vision?"* | Compares the official blueprint against your real stocks and lists only the missing items. |
| *"What's my engineer progress?"* / *"How do I unlock Professor Palin?"* | Checks your progress and the 32-engineer database (system, base, specialties, unlock requirements). |
| *"Find me a raw material trader"* / *"Where is the nearest Interstellar Factors?"* | Queries Spansh filtered by your ship's landing pad size, displays the station on the HUD, and copies the system to your clipboard. |

### 💰 Trade, Outfitting, Fleet & Telemetry
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Where can I sell Platinum within 100 light-years?"* | Finds the best station matching your ship's pad size and copies its system to the clipboard. |
| *"Where can I buy a 5A Frame Shift Drive nearby?"* | Searches Spansh for the module (automatically widens search if nothing is nearby). |
| *"How far is Sol from here?"* | Calculates the exact 3D distance and estimated jump count. |
| *"Where is my Anaconda parked?"* / *"What's the cargo capacity of my Type-8?"* | Checks your fleet and stored ship loadouts. |
| *"How much fuel do I have left?"* / *"How much free cargo space?"* | Reads your active ship's live telemetry. |

### 🖥️ Overlay, Chat & Galaxy Map
| You Say | What Oscar Does / Replies |
| :--- | :--- |
| *"Show overlay"* / *"Hide overlay"* | Shows or hides Oscar's holographic overlay (without touching the game HUD). |
| *"Unlock overlay"* / *"Lock overlay"* | Lets you drag the overlay with your mouse on a single screen and lock it back (3D perspective adapts live!). |
| *"Dictation mode"* → *(your sentences)* → *"Send"* | Dictates and sends messages directly into in-game chat or Discord. |
| *"Spelling mode"* → *"S - O - L"* → *"Confirm"* | Spells complex system names letter-by-letter into the Galaxy Map search box. |

### ⚡ Voice Macros (PIP Profiles & Sequences) & Dual-AI Crew
| You Say | What IA_Elite Does / Replies |
| :--- | :--- |
| *"Combat mode"* / *"Full power to weapons"* / *"Max weapons"* | Automatically sets PIPs to **`2-0-4`**. |
| *"Max engines"* / *"Max defense"* / *"Balanced power"* | Instantly applies **`2-4-0`**, **`4-2-0`**, or **`2-2-2`**. |
| *"Landing prep"* / *"Prepare for landing"* | Chains throttle 0% + deploy landing gear *(without retracting if already down)* + PIP **`4-2-0`**. |
| *"Request docking"* / *"Toggle auto docking"* | Navigates ship panels to request docking or toggle auto-dock *(if keyboard UI navigation keys are bound)*. |
| *"Put Jarvis on"* ↔ *"Back to Oscar"* | Hands comms over to your **Science Officer** (dedicated name, voice, speed & AI brain) and switches back to your main Copilot. |

---

## 2.3 Talking to Oscar: HOTAS PTT, Hands-Free & Voice Interruption

* **HOTAS & Xbox Gamepad Push-To-Talk (recommended for ship & on foot):**
  * **Primary Button + Alternate Button:** bind one button on your HOTAS (for flying) **and** a second alternate button on your **Xbox Gamepad** (for on foot) — both work seamlessly anytime!
  * **Hold Mode:** hold your HOTAS/Gamepad button (or backup keyboard shortcut `Ctrl+Shift+F9`), speak naturally, and release.
  * **Toggle Mode:** press once to open the mic, press again to close it (with automatic 25 s safety timeout).
* **Hands-Free Mode (optional):**  
  Once enabled in **Settings → Tab 3**, talk without pressing any button in **two ways**:
  1. **2-Step:** say **`"<Copilot_Name>"`** alone → your copilot replies **`"Yes Commander?"`** and opens a **10-second** listening window → give your order naturally.
  2. **1-Step:** say **`"<Copilot_Name>, deploy landing gear"`** in one breath → instant execution!
  > 💡 *Wing Tip:* leave Hands-Free unchecked if you talk frequently on Discord to prevent accidental wake-word triggers.
* **Instant Barge-In:** press your PTT button while Oscar is talking to cut him off immediately and issue a new order.
* **Real-Time Voice Streaming:** IA_Elite starts speaking on the **very first sentence** generated by the AI, even during long explanations or live Web searches. Response latency stays low on Edge-TTS and becomes near-instant on **Piper Local**.
* **Your Choice of Voice — Edge-TTS (Cloud) or Piper TTS (100% Local):** choose freely in Tab 2 (and independently in Tab 10 for your Science Officer) between **Microsoft Edge-TTS** (very natural neural voices with a slight network delay) and **Piper Local TTS** (offline, near-instant, zero GPU impact, slightly more synthetic tone). Audio follows your wireless headsets (except USB dongle headsets) and Meta Quest 3 VR headset automatically.

## 2.4 Natural Speech & Enhanced Safety (2-Step Confirmation, Context, Focus)

Four independent safety guards protect your ship and PC at all times:

1. **2-Step Spoken Confirmation for Critical Commands:**  
   For any control marked **`🔒 Critical`** (by default **`Silent Running`** and **`Jettison All Cargo`**, customizable in the Workshop), Oscar **never executes it on the first pass**.
   * He displays `⚠ CONFIRM? ...` and asks for confirmation: you have **15 seconds** to say **`Yes` / `Confirm` / `Proceed`** (immediate execution) or **`No` / `Cancel` / `Abort`** (cancelled).
   * *Practical Note:* **`Disable Silent Running`** always executes **immediately** without confirmation so you can stop overheating in an emergency!
2. **"Elite Dangerous in Foreground" Guard:**  
   Before sending any flight keystroke, IA_Elite checks that Elite Dangerous is the active foreground window. If you Alt-Tabbed to Discord or a browser, no stray keystrokes are sent and Oscar lets you know.
3. **Strict Context Protection (Ship / SRV / On Foot):**  
   In active gameplay, it is impossible to accidentally trigger a Ship-only control (e.g., *Silent Running* or *Flight Assist*) while driving your SRV or walking on foot.
4. **Smart Anti-Toggle & Natural Language:**  
   Oscar understands natural phrasing (*Activate / Open / Turn on / Deploy / Retract / Shut down…*), distinguishes questions from physical orders, and checks your ship's real state so he never turns off lights that are already on or retracts gear that is already deployed.

## 2.5 Transparent HUD Overlay & Single-Screen Repositioning

Oscar's overlay is a compact transparent holographic window (`25 chars × 10 lines`) floating above Elite Dangerous **without ever blocking your clicks or stealing focus**.

* **Show / Hide:** *"Show overlay"* / *"Hide overlay"* (or *"Show / Hide Oscar HUD"*).
* **Strict Separation `Overlay` vs `Camera HUD`:** **`Overlay`** controls Oscar's panel; **`Camera HUD`** controls Elite Dangerous's native camera UI (*Toggle Camera HUD*).
* **Mic LED:** **green** at rest, **red** while Oscar is listening.
* **Easy Single-Screen Repositioning & Auto 3D Cockpit Perspective:**
  1. Simply say **`"Unlock overlay"`**: the panel temporarily becomes draggable with your mouse.
  2. Drag it wherever you like on screen: with **Auto 3D Perspective** enabled (Tab 4), the panel's 3D tilt adapts **in real time** to its screen position (angled inward on the sides, nearly flat in the center — just like real cockpit panels!). Each view (*Cockpit*, *System Map*, *Galaxy Map*, *On Foot*) saves its own position.
  3. **Right-click** the overlay or say **`"Lock overlay"`**: it becomes click-through again and **automatically returns focus to Elite Dangerous**!

## 2.6 Voice Cheat Sheet & In-Flight Controls Overlay

Forgot which HOTAS button triggers boost, chaff, or the camera? **No need to pause the game or dig into Elite's options!**

* **Targeted Voice Cheat Sheet:**  
  Just ask *"What key is boost?"*, *"Where is chaff?"*, *"How do I deploy a heat sink?"*, or *"Which button is camera?"*.
  * Oscar replies using **your own custom button names** (*"In Ship mode, Deploy Heat Sink is bound to Shift plus Throttle button 14"*) and flashes a short reminder on the overlay.
* **In-Flight Controls Cheat Sheet Overlay:**  
  Say **`"Show my bindings"`** (for your current mode) or specify a mode: **`"Show my Ship / SRV / On Foot / Camera / General bindings"`**.
  * A clean 2- or 3-column sheet opens in the center of your screen **without stealing focus** (keep flying normally on your HOTAS!).
  * An **amber banner** at the top automatically reminds you of your **SHIFT / Modifier** button for that mode.
  * Instant color coding: **Blue** = direct HOTAS button, **Yellow/Amber** = `SHIFT + button` combo, **Red** = `AI COMMS` (mic) or critical control.
  * Say **`"Close bindings"`** (or *"Hide cheat sheet"*) to dismiss it — otherwise it fades out automatically after 40 seconds.

![In-Flight Controls Cheat Sheet Overlay with SHIFT banner](Screenshot/HUD_Antiseche_ModeB_v19.png)

## 2.7 Exploration, FSS Analysis, Exploration Wallet & Proactive Navigation

* **Proactive Navigation:**
  * Spontaneous welcome when returning to your home system; radio silence on systems you've already visited.
  * Arrival callout in new systems (first discovery confirmed vs already mapped) and Discovery Scanner (Honk) summary (body count and whether an FSS scan is worthwhile).
* **FSS System Analysis (multi-session memory):** ask *"Anything interesting in this system?"* and Oscar retrieves your scanned bodies (even across game restarts), presents them by priority and **ascending distance in light-seconds**, with realistic Vista Genomics estimates and rare materials, while displaying a concise summary on the overlay (short names in **UPPERCASE** matching the Navigation panel):
  ```text
  FSS: 19 bodies | Acq 76k
  EXOBIO (x5):
  P.B 1 5476LS 3b ~1.8-5.7M
  RARE MATS:
  P.B 1 A Sel. 4.1% 5476LS
  ```
* **Built-In Exobiology Codex:** ask about any genus or species (*"What's the sampling distance for Fonticulua?"* → **500 meters**, *"How much is Stratum Tectonicas worth?"* → **19M Cr / 95M Cr First Footfall**, *"Where does Tussock grow?"*) — instant, accurate answers without guessing!
* **Unsold Exploration Wallet:** tracks Cartography, Exobiology (completed species, in-progress `1/3`–`2/3` samples, per-planet 5× bonus), and Codex vouchers live.
* **Route Recovery:** if Odyssey drops your plotted route after disembarking, Oscar automatically opens and closes the Galaxy Map to re-lock your next jump.

## 2.8 On Foot (Odyssey): Tools, Weapons, Radial Wheels & Survival Alerts

* **Zero Tool/Weapon Confusion:** your 3 tools (*Suit Tool*, *Energy Link*, *Profile Analyser*) and weapons are strictly separated. Requesting a tool already in hand won't stow it; *"Next tool"* cycles only through your 3 tools; *"Stow tool"* never holsters a drawn weapon (and *"Holster weapon"* never stows a tool)!
* **Anti-Toggle Flashlight:** saying *"Flashlight on"* twice never turns it off.
* **Smart Energy Cell:** uses a suit battery on foot ↔ fires a shield cell bank in your ship.
* **Conflict-Free Radial Wheels:** switching between the *Item Wheel*, *Emote Wheel*, and *Insight Hub* cleanly closes the active wheel before opening the next one.
* **Autonomous Voice Alerts:**
  * **In Flight:** Shields down, Overheating, Low fuel, Interdiction, Under enemy fire *(no false alarms while mining!)*, Hull damage, Module < 50%.
  * **On Foot:** **Low oxygen (`≤ 30%`)**, **Critical oxygen (`≤ 15%`)**, and **Low health (`≤ 40%`)**.

## 2.9 AI Vision ("Look at...") & Automated Photo Mode ("Take a photo")

* **On-Demand AI Vision:** start with **`Look`** (or *"Analyze my screen"*). IA_Elite captures **only the Elite Dangerous window**.
  * On **ultrawide cockpits**, automatically focuses on the center instrument area for crisp reading.
  * In **exobiology / geology**, cross-checks planetary scans and your personal Codex (`NEW` vs `ALREADY SEEN`).
  * In **astronomy**, matches colors and shapes against nearby nebulae from your current coordinates.
* **Photo Mode:** say *"Take a photo"* → Oscar hides his overlay and the game's free-camera HUD, waits for the fade-out (`3.5 s`), saves a full-resolution PNG in your Elite Dangerous Pictures folder, and restores everything automatically.

## 2.10 Trade, Outfitting (Spansh), Distances (EDSM), Fleet & Telemetry

* **Local INARA Assistant — Engineering, Stocks & Station Services *(no Inara API key needed)*:**
  * **Ship & Odyssey Locker Stocks:** live tracking of Raw, Manufactured, and Encoded materials, Odyssey Goods/Assets/Data, on-foot loadouts, and stored modules.
  * **32 Engineers Progress:** tracks your unlock status (unlocked, invited, known, grades 1–5) plus systems, bases, specialties, and unlock requirements for all 32 engineers (Bubble, Colonia & Odyssey).
  * **Blueprint Checking:** compares your real stocks against ship upgrades (G1–G5 + experimental effects) and Odyssey upgrades (suits/weapons G2–G5, night vision, backpack, noise suppressor…) and tells you only what you are missing.
  * **Spansh Station Services:** locates the nearest **Material Trader** (Raw, Encoded, Manufactured), **Tech Broker** (Guardian / Human), **Interstellar Factors**, **Vista Genomics**, **Universal Cartographics**, **Pioneer Supplies**, **Bartender**, or **Black Market** matching your ship's landing pad size, and copies the system name to your clipboard.
* **Trade & Outfitting (Spansh):** filters by your ship's pad size, expands distance automatically if nothing is nearby, displays results on the HUD, and **copies the target system to your clipboard**.
* **3D Distances & Nearby Systems (EDSM):** exact distance and estimated jump count based on your active ship's jump range.
* **Fleet & Ship Loadouts:**
  > 💡 **How Oscar learns your fleet:**
  > 1. Open any station **Shipyard** at least once in game so Elite logs your complete list of stored ships.
  > 2. Board each ship **at least once** so Oscar records its modules, jump range, and cargo capacity.

## 2.11 Text Modes: Dictation & NATO Spelling

### Dictation Mode — Ideal for In-Game Chat & Discord
1. Open the chat box and place your cursor in the text field.
2. Say *"Dictation mode"*, dictate your message sentence by sentence (previewed live on the HUD), then say **"Send"** (or *"Confirm"*).
3. *Useful Commands:* **"New paragraph / New line"**, **"Correct"**, **"Clear"**, **"Stop / Cancel"**.

### NATO Spelling Mode — For Galaxy Map Search
1. Click inside the Galaxy Map search box and say *"Spelling mode"*.
2. Spell normally (*"S - O - L"*, *"A - B - C - dash - 4"*) or using the NATO phonetic alphabet (*Alpha, Bravo, Charlie…*).
   > 💡 **Hands-Free Tip:** use **"Oliver"** (or *"Omega"*) for the letter **O** instead of *"Oscar"* so you don't trigger the wake word.
3. *Useful Commands:* **"Dash"** (`-`), **"Space"**, **"Dot"**, **"Correct"**, **"Clear"**, **"Confirm / Send"**, **"Stop"**.

---

# Chapter 3 — Bindings & Commands Workshop + Cheat Sheets (Complete Guide)

The **Bindings & Commands Workshop** gives you a modern, clear, fast interface bringing together **your HOTAS / Gamepad buttons (`<Primary>`)**, **IA_Elite's voice keyboard shortcuts (`<Secondary>`)**, **context-aware conflict detection**, **your voice macros**, and **Cheat Sheet card generation**!

You can open it anytime from:
* the **Global Launcher** → **`⌨ Bindings & Commands Workshop (HOTAS / Voice)`**,
* **Settings → Tab 9** → **`⌨ Open Bindings Workshop`**,
* or the **First-Time Setup Wizard (Step 2)**.

## 3.1 The Principle in 30 Seconds: Primary (Your Hands) vs Secondary (Oscar)

In Elite Dangerous, every control has **two columns** in your `.binds` file:

| Column | Reserved For | Examples |
| :--- | :--- | :--- |
| **`<Primary>` (HOTAS / Player)** | **Your hands** (joystick, throttle, gamepad, or main keyboard) | `Stick Trigger`, `SHIFT + Throttle button 14`, `Throttle Thumb` |
| **`<Secondary>` (IA_Elite / Voice)** | **Your AI copilot** (discreet keyboard shortcuts sent to the game) | `L` (Landing Gear), `F12` (Lights), `LCtrl + V` (Flashlight), `LShift + R` (Recall Ship) |

Thanks to this separation:
* **Your HOTAS controls and your copilot work hand in hand** without ever getting in each other's way.
* IA_Elite knows both **which HOTAS button** you use (for the Voice Cheat Sheet, Controls Overlay, and printed cards) and **which keyboard key** to press when you issue a voice command.
* **Automatic Multi-Profile Support:** whether you use 1 unified profile or 2 to 4 separate profiles in Elite (e.g., HOTAS for Ship and Gamepad or Keyboard/Mouse On Foot), the Workshop detects your active profiles automatically and writes every change to the right file!

> 💡 **Good to Know — Continuous Analog Axes:** The Workshop manages all discrete controls (buttons, POV hats, `SHIFT` combos, keyboard shortcuts, and voice commands). **True continuous analog axes** (*pitch, roll, yaw, throttle, analog thrusters, deadzones, and inversions*) remain calibrated directly inside Elite Dangerous → **Options → Controls**.

## 3.2 Exploring the Interface: 6 Tabs, 2 Sub-Tabs & 5 Filters

![Bindings & Commands Workshop — Primary View (HOTAS / Player)](Screenshot/Atelier_Primary_v20_en.jpg)

The Workshop is designed so you can find any of the **180 Elite Dangerous controls** in under 3 seconds:

1. **Status Header:** displays your active `.binds` file(s) and their protection status:
   * **`Managed by IA_Elite ✓ (.bak + direct update)`:** your `_IA_Elite` profile is already active; edits create a timestamped backup first and then update the active profile directly.
   * **`Original Elite (an _IA_Elite copy will be created)`:** you haven't applied an `_IA_Elite` profile yet. Your original profile is never touched: IA_Elite creates a copy with the new controls added, and your original remains active until you select the `_IA_Elite` copy in Elite Dangerous (*Options → Controls*).
2. **The 6 Workshop Tabs:** **`General`**, **`Ship`**, **`SRV`**, **`On Foot`**, **`📷 Camera`** *(groups all camera and photo controls in one place while automatically saving each control into its proper Elite preset)*, and **`⚡ Macros`** *(visual editor for multi-step sequences — see [Section 3.9](#39-tab--macros-pip-profiles-and-multi-step-sequences-v200))*.
   * A **`⚠`** warning triangle appears directly on a tab's title whenever a conflict (`<Primary>`, `<Secondary>` keyboard, voice, or `⚠ PTT`) exists inside it.
3. **The 2 Sub-Tabs in Each Mode:**
   * **`🎮 <Primary> Controls (HOTAS / Player)`**: your physical buttons, custom names, `SHIFT + button` combos, and press modes (*Momentary / Toggle / Hold*).
   * **`🎙️ <Secondary> Controls (IA_Elite / Voice)`**: the keyboard shortcuts driven by Oscar, linked voice commands, and **`🔒 Critical`** locks.
4. **Instant Search & 5 Filters:**
   * **`All`**: every control in the selected mode.
   * **`Bound`**: only configured controls.
   * **`Unbound`**: free controls.
   * **`Missing Keys`**: immediately isolates active voice commands that don't have a `<Secondary>` keyboard key yet!
   * **`⚠ Conflicts`**: isolates only conflicting rows (key collisions, voice conflicts, or buttons shared **`⚠ PTT`** with your mic).

![Bindings & Commands Workshop — Secondary View (IA_Elite / Voice)](Screenshot/Atelier_Secondary_v20_en.jpg)

## 3.3 Naming Your HOTAS & Gamepad Buttons in Plain English

By default, Elite Dangerous stores cryptic hardware codes like `T16000MTHROTTLE:Joy_3` or `T16000M:Joy_POV1Up`.

Click the orange **`🎮 Rename HOTAS & Gamepad Buttons`** button at the top right of the Workshop:

![Rename HOTAS & Gamepad Devices & Buttons on the Fly](Screenshot/Atelier_Nommage_HOTAS_v20_en.png)

1. **Rename your controllers** at top (e.g., `T16000M` → **`Stick`**, `T16000MTHROTTLE` → **`Throttle`**, `GamePad` → **`Xbox Pad`**).
2. **Name your buttons and paddles live:** press any button on your HOTAS, **Xbox Gamepad** (buttons, D-Pad, triggers), or push a paddle to its stop, type a clear name (e.g., `Throttle Thumb`, `Pinky SHIFT`, `Pad LB`), and press Enter!
3. **Instant effect everywhere in IA_Elite:**
   * In the Bindings Workshop (*Custom Name* column),
   * In the **Voice Cheat Sheet** (*"Engine Boost is bound to Throttle Thumb"*),
   * In the **In-Flight Controls Overlay** (including the **SHIFT** reminder banner),
   * On your **PNG and HTML Cheat Sheet cards**!

> 💡 **Quick Tip:** no need to name everything! Any unnamed button automatically displays a clean English hardware label (e.g., `Throttle button 14`, `Stick hat right`).

## 3.4 Editing a Player Control (`<Primary>`) & Toggle / Hold Modes

In the **`🎮 <Primary> Controls (HOTAS / Player)`** sub-tab, **double-click** any row to open the live capture popup (works just like in Elite Dangerous):

![Live Primary HOTAS Capture Popup](Screenshot/Atelier_Capture_Primary_v20.png)

1. **Direct HOTAS, Xbox Gamepad, Paddle, or Keyboard Capture:**
   * The popup listens immediately to your joysticks, throttles, paddles, Xbox gamepads, and keyboard.
   * **Press 1 button** or **hold your SHIFT button + press a 2nd button** (2-button combo): the Workshop automatically detects both modifier and main button!
   * Click **`Clear`** to unbind the control.
2. **Smart Conflict Detection (Context + PTT Mic):**
   * Checks live whether the button is already used by **another control in the same active context** *(for instance, reusing a flight button inside Free Camera or FSS is NOT flagged as a conflict)* **and** whether it collides with your **Primary or Alternate PTT** mic button (`⚠ PTT` alert).
   * If a real conflict exists, a clear alert names the conflicting control before you confirm.
3. **Behavior Mode (for controls that support it in Elite):**
   * **`Toggle`**: one press turns on, second press turns off.
   * **`Hold` or ON/OFF Switch**: stays active while the physical button or switch (e.g., Warthog / X56) is held down.

## 3.5 Configuring Voice Commands & AI Shortcuts (`<Secondary>`)

In the **`🎙️ <Secondary> Controls (IA_Elite / Voice)`** sub-tab, **double-click** any control to configure both its keyboard shortcut and its voice command:

![Configure Secondary Key and Voice Command Popup](Screenshot/Atelier_Edit_Secondary_v20_en.png)

1. **`<Secondary>` Keyboard Shortcut:**
   * Click **`⌨ Capture Key`** and press your desired key combo (QWERTY labels displayed cleanly).
   * Or simply click **`⚡ Auto-Suggest`**: the Workshop immediately suggests the next **collision-free** key following a clean per-mode convention:
     * **Ship**: single key (e.g., `L`, `J`, `P`),
     * **SRV**: `LShift + key`,
     * **On Foot**: `LCtrl + key`,
     * **General / FSS / DSS**: `LCtrl + LShift + key` or Function keys (`F1`–`F12`).
     *(The `Alt` key is never auto-suggested to avoid Windows menus and `Alt+Tab`.)*
2. **Voice Command (IA_Elite):**
   * **2-State Toggle Control** *(e.g., Landing Gear, Lights, Night Vision)*: separate **Activation** (*"Deploy Landing Gear"*) and **Deactivation** (*"Retract Landing Gear"*) fields, with automatic in-game state protection.
   * **Single-Action Control** *(e.g., Heat Sink, Chaff, Exit DSS)*: one **Voice command** field and an optional **Voice synonym** field (e.g., *"Fire Chaff"* + *"Deploy Chaff"*).
   * **Live Voice Conflict Detection:** warns you immediately if your wording is identical or too close to another command in the same mode (or `General`), while intelligently ignoring valid numbered series like Wingman 1/2/3 or Camera Preset 1–9.
3. **`🔒 CRITICAL Command` Safety Lock:**
   * Check this box (or click **`🔒 Critical / Standard`** in the Workshop toolbar) to protect any command with **mandatory 2-step spoken confirmation** (*"Confirm"* / *"Cancel"*).

## 3.6 Auto-Completing Missing Keys & Resolving Conflicts

At the top right of the Workshop toolbar, two buttons summarize your setup's health at a glance:

* **`⚡ Complete Keys (N)`**: shows how many active voice commands still lack a `<Secondary>` keyboard key in your `.binds`. One click assigns all missing keys following the per-mode conventions with **zero collisions**!
* **`⚠ Conflicts (N)`**: jumps straight to the **`⚠ Conflicts`** filter to show side by side:
  * **`<Primary>` HOTAS / Gamepad duplicates** (two controls in the same active context sharing a physical button, while ignoring mutually exclusive sub-modes like Free Camera, FSS, or DSS),
  * **`<Secondary>` keyboard conflicts** (two controls in the same mode sharing a shortcut),
  * **Voice conflicts** (two actions with overly similar phrases in the same mode),
  * **`⚠ PTT` conflicts** (a `<Primary>` control sharing your HOTAS or Gamepad mic button).

## 3.7 Saving Safely (`_IA_Elite` Copy & Automatic Backups)

The orange **`💾 Save & Apply`** button at bottom right enables whenever you have unsaved edits:

1. A **clear summary** lists everything about to be saved (HOTAS controls, keyboard shortcuts, voice orders, HOTAS names, and **voice macros** — everything saves in one click).
2. **If Elite Dangerous is currently running**, a reminder notes that you should reload controls or restart Elite so the game picks up your new bindings.
3. **Maximum File Safety:**
   * If your current profile is an **original** → IA_Elite creates a dedicated **`<Name>_IA_Elite`** copy and leaves the original **100% untouched**.
   * If your profile is **already managed by IA_Elite** → creates a timestamped backup automatically (keeping the last 10 backups) and updates the active file directly.
4. Once confirmed, the Workshop closes cleanly *(remember to click **Stop / Restart IA_Elite** in the Console if Oscar was already running)*.

## 3.8 Generating HD Cheat Sheet Cards (5 PNGs + Printable A4 HTML Page)

Click **`🖼️ Generate Cheat Sheet Cards`** at the top right of the Workshop (or in **Settings → Tab 9**). In under a second, IA_Elite generates 5 PNG images and 1 HTML page inside your `fiches_binds\` folder. The confirmation popup lets you open the folder or HTML page directly:

![Cheat Sheet Cards Generated Confirmation Popup](Screenshot/Fiche_Memo_Popup_v20_en.png)

* **5 High-Definition PNG Images (1920 px)** ready for a second monitor, tablet, or phone:
  * `fiche_vaisseau.png` (Ship), `fiche_vrs.png` (SRV), `fiche_a_pied.png` (On Foot), `fiche_general.png` (General), `fiche_camera.png` (Camera)
* **1 Standalone 100% Offline HTML Page (`fiches_memo_ia_elite.html`)** featuring:
  * mode tabs + **All Cards** view,
  * **instant search bar** (filters by Elite control, HOTAS button, or voice command),
  * **clean 3-column table**: **`Elite Control | HOTAS / Key | Voice Command`**,
  * **per-mode `SHIFT / Modifier` reminder banner**,
  * **`🖨️ Print / PDF (A4)`** button tuned for A4 landscape *(tip: print to PDF from your browser first for crisp formatting)*.

![Printable HTML Cheat Sheets Preview](Screenshot/Fiche_Memo_HTML_v19.png)

## 3.9 Tab ⚡ Macros: PIP Profiles & Multi-Step Sequences (v20.0)

The 6th tab **`⚡ Macros`** in the Workshop lets you trigger **complete multi-step cockpit sequences** by voice (PIP power profiles, landing checklists, Exploration Mode switch, emergency escape, etc.) without taking your hands off the HOTAS.

### 7 Built-In Ready-to-Use Macros
* **4 Exact PIP Profiles:**
  * **`Combat Mode (PIP 2-0-4)`** — *"combat mode"*, *"full power to weapons"*, *"max weapons"*
  * **`Max Engines (PIP 2-4-0)`** — *"full power to engines"*, *"escape mode"*, *"max engines"*
  * **`Max Defense (PIP 4-2-0)`** — *"max defense"*, *"full shields"*, *"all power to shields"*
  * **`Balanced Power (PIP 2-2-2)`** — *"balanced power"*, *"balance pips"*, *"reset power"*
* **3 Practical Checklists:**
  * **`Landing Prep`** — Throttle 0% → Pause → Deploy Landing Gear *(never retracts if already down)* → Pause → PIP `4-2-0`.
  * **`Request Docking`** — Left Panel → Contacts → Request Docking *(if keyboard UI navigation keys are free)*.
  * **`Auto-Docking Toggle (ON/OFF)`** — Right Panel → Ship → Toggle Auto-Dock *(same)*.

### Creating or Customizing Your Own Macros in 3 Blocks

![Bindings Workshop — Voice Macros Tab](Screenshot/Atelier_Macros_v20_en.jpg)

The visual editor lets you compose macros of **1 to 15 steps** (saved via the Workshop's single **`💾 Save & Apply`** button):
1. **`+ PIP Profile`**: pick `(SYS, ENG, WEP)` directly (sum = 6) — IA_Elite automatically resets and applies the shortest exact keypress sequence.
2. **`+ Elite Command`**: opens an **instant-search command picker** (type `fss`, `analysis`, `lights`, `boost`, `gear`… with green `✓` key-ready or orange `⚠` missing-key indicators). For the **15 two-state toggle controls** (HUD Analysis/Combat Mode, Landing Gear, Hardpoints, Lights, Night Vision, Cargo Scoop, Silent Running, Flight Assist, SRV, Flashlight), explicitly choose between **Toggle** or a **guaranteed state** (e.g., *Analysis Mode* vs *Combat Mode*).

![Instant-Search Elite Command Picker](Screenshot/Atelier_Macros_Commande_v20.png)

3. **`+ Pause`**: inserts a timed pause between `50 ms` and `3 seconds`.

### Color Status, `⚡ Complete Keys` & Safety
* **Left List:** green `✓` = macro ready and enabled; grey `○` = ready but disabled; red `⚠` = missing keyboard key(s) (*Enabled* checkbox stays locked until keys are bound).
* **Context-Aware `⚡ Complete Keys (N)` Button:** appears only when keys are missing **for the currently selected macro**; lists only those controls and suggests free keyboard shortcuts **without ever overwriting your HOTAS or Gamepad**. *(Tip: if you use both a HOTAS and an Xbox Gamepad simultaneously, some UI panel navigation keys may already occupy both Elite slots — prefer direct-command macros that don't open panels!)*
* **Natural Language & Safety:** Oscar understands macros both in **natural speech** (*"Give me full engines"*, *"Switch to combat mode"*) and short phrases. Any macro containing a critical step (e.g., Silent Running, Jettison All Cargo) automatically inherits **2-step spoken confirmation**.

---

# Chapter 4 — Customization via the Settings Window (10 Tabs)

> 💡 **Ready to Fly Out of the Box:** IA_Elite ships with a complete, ready-to-use configuration. Everything can be fine-tuned visually inside the **10-tab Settings window**!

## Overview of Settings & Tab 1: Account & Paths

Open Settings from the **Global Launcher (`⚙ Configure IA_Elite`)** or the **Flight Console (`Settings`)**.

### General Window Layout
* **Left Navigation (10 tabs):** an orange dot marks any tab with unsaved changes.
* **Help Banner:** **`Open Manual (Sec. ...)`** opens this PDF manual directly at the matching section.
* **Always-Visible Footer:** **`Reset this tab`**, **`Cancel`**, and **`Save`** *(saves cleanly, confirms via popup, and closes Settings — click **Stop / Restart** in the Console if Oscar is already running)*.

### 4.0 Tab 1 — Account & Paths

![Settings — Tab 1: Account & Paths](Screenshot/Parametres_onglet_1_v20_en.jpg)

* **Commander Name (CMDR):** auto-detected in one click from your game saves via **`Detect`**.
* **EDSM API Key (optional, free):** testable live with **`Test EDSM`**.
* **Elite Dangerous Journals Folder `*`:** auto-detected (`Auto`) or adjustable via **`Browse...`**.
* **IA_Elite Data Folder:** **`Open Folder`** jumps straight to your settings, macros, and Cheat Sheet cards.

---

## 4.1 Tab 2 — Co-Pilot Setup (Identity, LLM & Edge-TTS / Piper Local Voice)

![Settings — Tab 2: Co-Pilot Setup](Screenshot/Parametres_onglet_2_v20_en.jpg)

### Identity, Personality Profiles & Standard AI Brain
* **Copilot Name:** pick any name (*Oscar*, *Nova*, *Astra*, *Vega*…). This name automatically becomes your **wake word** if you enable Hands-Free mode!
* **Personality Profile:** select a built-in profile or edit the personality prompt and click **`Save this profile...`** to create as many copilots as you want.
* **Standard AI Brain (Provider + Model + Inline API Key):** pick your provider (**OpenAI**, **Google Gemini**, **Local Ollama $0**, **Mistral**, **Groq**, **OpenRouter**, **Custom**) and daily flight model, then enter and test your **API key / URL right underneath** (`Show` + `Test`). If you select **Ollama** when it isn't installed yet, the URL field and status turn **red** automatically to warn you!
  * **`OpenAI / gpt-4o-mini`** *(recommended default)*: ultra-fast in flight and super cheap (**~100 to 200 flight hours per $1**).
  * **`OpenAI / gpt-4.1-mini`**: slightly sharper (**~30 to 40 h / $1**), marginally slower than `gpt-4o-mini`.
  * **`Google Gemini / gemini-2.5-flash-lite`** *(or higher)*: very fast and low cost.
  * **`Ollama (Local $0)`**: 100% free and offline on your PC (prefer `qwen2.5:7b` or `llama3.1:8b`).

#### Ready-to-Use Personality Prompt Examples

> **🎖️ Strict Tactical Officer (Navy Style):**  
> `You are {NOM_IA}, a disciplined naval tactical officer. Address the Commander with respect, brevity, and operational precision (1 to 2 sentences max). No jokes — clear, crisp, professional status reports only.`

> **🧭 Enthusiastic Exploration Companion:**  
> `You are {NOM_IA}, a warm, curious AI copilot passionate about astronomy and exobiology. Encourage the Commander on every discovery, share excitement over rare systems, and stay concise (1 to 2 sentences max) with natural punctuation.`

> **🏴‍☠️ Dry-Witted Veteran Smuggler:**  
> `You are {NOM_IA}, a seasoned smuggler's ship AI who has seen too much across the Bubble. Comment on the Commander's choices with dry, complicit wit, distrust local authorities, and keep replies brief (1 to 2 sentences max).`

### Speech Synthesis Voice: Edge-TTS (Cloud) or Piper TTS (100% Local)
Switch freely between two speech engines anytime:

**1. Microsoft Edge-TTS (Cloud, free — default):** ultra-natural, expressive British, US, and Australian neural voices (requires internet, slight response delay: ~1 to 3 s).

| Edge-TTS Voice | Gender / Accent | Recommended Style |
| :--- | :--- | :--- |
| **`en-GB-RyanNeural`** *(default)* | Male — British | Witty, crisp, versatile |
| **`en-GB-SoniaNeural`** | Female — British | Calm, elegant, crystal clear |
| **`en-GB-GeorgeNeural`** | Male — British | Calm, authoritative (great for Science Officer) |
| **`en-GB-LibbyNeural`** | Female — British | Bright, lively |
| **`en-US-GuyNeural`** | Male — US | Steady, natural |
| **`en-US-JennyNeural`** | Female — US | Warm, clear |
| **`en-US-ChristopherNeural`** | Male — US | Deep, tactical |
| **`en-US-AriaNeural`** | Female — US | Expressive, dynamic |
| **`en-AU-WilliamNeural` / `en-AU-NatashaNeural`** | Male / Female — Australian | Natural Australian accent |

**2. Piper Local TTS (Offline, near-instant, zero GPU impact):** ultra-responsive local speech running on your PC, with automatic fallback to Edge-TTS if anything fails. Slightly more synthetic tone than Edge-TTS.
   * Click **`⬇ Install local voice`** (1-click) and preview immediately with **`> Test Voice`**!

| Piper Local Voice | Gender / Accent | Recommended Style |
| :--- | :--- | :--- |
| **`en_GB-alan-medium`** *(local default)* | Male — British | Natural, crisp, balanced |
| **`en_GB-northern_english_male-medium`** | Male — Northern UK | Distinctive, grounded |
| **`en_US-ryan-medium`** | Male — US | Clear, lively AI copilot style |
| **`en_US-lessac-medium`** | Female — US | Clean, natural |

* **Speech Speed:** from `-25%` to `+35%` (`+5%` default in EN, applied to both Edge-TTS and Piper Local).
* **`> Test Voice`** *(orange button)*: hear an immediate sample with your engine, voice, name, and speed without launching the game.

---

## 4.2 Tab 3 — Push-To-Talk HOTAS, Hands-Free & Keyboard Timings

![Settings — Tab 3: Push-To-Talk & Keyboard](Screenshot/Parametres_onglet_3_v20_en.jpg)

### Microphone Trigger (HOTAS & Xbox Gamepad Push-To-Talk)
* **Primary PTT Button + Alternate PTT Button:**
  * **Primary:** click **`● Capture...`** (orange) and press your HOTAS / Joystick button.
  * **Alternate *(optional)*:** click the second **`● Capture...`** button to assign a second physical button — ideal for keeping PTT handy on your **Xbox Gamepad** when walking **On Foot**! Both work simultaneously.
  * **Automatic Conflict Check:** if the captured button is already bound in Elite Dangerous, a dialog offers **3 choices**:
    1. **`Clear in .binds`**: assigns the button to PTT and cleanly clears the original binding;
    2. **`Keep as-is`**: uses the button for PTT without editing your `.binds` *(affected controls are flagged **`⚠ PTT`** in the Workshop)*;
    3. **`Cancel`**: pick another button.
* **Press Mode:** **`Hold to talk`** *(recommended when on Discord)* or **`Toggle (1 press ON / 1 press OFF)`**.
* **Backup Keyboard Shortcut:** active alongside your HOTAS (`Ctrl+Shift+F9` by default), capturable in one click (accepts single keys like `Space`, `Alt`, `Ctrl`, or `F9`).
* **Hands-Free Mode (optional):** check to enable the wake word (*"`<Copilot_Name>`"* then wait for reply, or *"`<Copilot_Name>, <command>`"* directly).
  > ℹ️ *Wing Tip:* leave Hands-Free unchecked if you talk on Discord to avoid accidental wake-word triggers.

### Keyboard Injection Timings (Advanced)
> ⚠️ **Already Optimized:** only raise these values (in `+10 ms` steps) if your PC runs at low FPS and Elite Dangerous occasionally drops a character during Dictation or Spelling.

| Parameter | Default | Concrete Role |
| :--- | :---: | :--- |
| **Delay after PTT release** | `60 ms` | Safety pause before typing after releasing PTT. |
| **Key Press Duration (Down)** | `25 ms` | How long each key stays pressed. |
| **Pause after key release (Up)** | `15 ms` | Minimum gap between consecutive keystrokes. |
| **Ctrl+ combo delay** | `35 ms` | Timing for `Ctrl+A` / `Ctrl+V` in Dictation Mode. |
| **Clipboard paste delay** | `40 ms` | Stabilization wait before pasting in Dictation Mode. |

---

## 4.3 Tab 4 — HUD Overlay (Auto Cockpit Perspective)

![Settings — Tab 4: HUD Overlay](Screenshot/Parametres_onglet_4_v20_en.jpg)

### Appearance, Typography, Auto Cockpit Perspective (v20.0) & Live Preview
* **Show automatically at startup**, **Colors (`Text`, `Background`, `Border`)** (easy to match with **EDHM UI**), **Opacity** (`72%`), **Font / Size / Lines**.
* **Auto 3D Cockpit Perspective (New in v20.0):** check **`Auto by screen position (x, y)`** so the HUD's 3D tilt adapts **automatically and live** to wherever you place it on screen (including while dragging!). Uncheck it if you prefer manual **`Angle`** and **`Persp.`** values *(or `0` for a flat panel)*.
* **`> Test HUD On Screen (10 s)`**: displays the real floating HUD on your desktop for 10 seconds (draggable live to preview the cockpit perspective effect, right-click to close):

<img src="Screenshot/Parametres_onglet_4_HUD_v20_en.png" alt="Live HUD preview during 10-second test" width="240">

### Saved Positions by View
IA_Elite remembers **4 independent positions** (*Cockpit*, *System Map*, *Galaxy Map*, *On Foot*). In game, say **`"Unlock overlay"`**, drag it with your mouse, then **right-click** or say **`"Lock overlay"`**. Click **`Reset positions (80, 120)`** to reset all 4 views to top-left.

### HUD Show / Hide Voice Phrases

<img src="Screenshot/Parametres_onglet_4_1.png" alt="HUD Show / Hide Voice Phrases" width="580">

> ⚠️ Never add **`Camera HUD`** here: keep it separate so Elite's native camera UI doesn't collide with Oscar's overlay.

---

## 4.4 Tab 5 — Hybrid AI Vision & Photo Mode

![Settings — Tab 5: Vision & Photo Mode](Screenshot/Parametres_onglet_5_v20_en.jpg)

### AI Vision ("Look at…") — Cloud AI (Multi-AI) vs Local Ollama Comparison

| Criterion | **Cloud AI (OpenAI, Gemini, Mistral…)** — *Recommended* | **Ollama (Free Local)** |
| :--- | :--- | :--- |
| **Analysis Quality (plants, HUD, nebulae)** | ⭐⭐⭐⭐⭐ Excellent, sharp & reliable | ⭐⭐ Moderate, more prone to fine errors |
| **Response Speed** | Fast (~2 to 3 seconds) | Slower (5 to 15 s depending on GPU) |
| **GPU VRAM Impact** | **0 MB** (zero impact on game FPS) | **6 to 12 GB VRAM** temporarily |
| **Cost** | Fractions of a cent per image | Free (100% offline) |
| **Recommended Models** | **`gpt-4o-mini`**, **`gemini-2.5-flash`**, **`pixtral-12b`**… *(reuses your Tab 2 / 10 keys)* | **`qwen2.5vl:7b`** *(≥ 10–12 GB VRAM)* or **`qwen2.5vl:3b`** *(6–8 GB VRAM)* |

* **Built-In Codex:** 15 genera (~75 species) of exobiology, geology, and **979 nebulae / POIs** auto-updated on your chosen interval (`30 days` default).
* 🔒 **Privacy:** captures **only the Elite Dangerous window** — never your Windows desktop or other monitors.

### Automated Photo Mode ("Take a photo")
* Full-resolution PNG capture (`IA_ELITE_YYYY-MM-DD_HHhMM.png`) in your chosen folder, with automatic hiding and restoration of Oscar's overlay and the game's free-camera HUD.

### Advanced Settings & Vision / Photo Voice Phrases

<img src="Screenshot/Parametres_onglet_5_1.png" alt="Vision and Photo Advanced Settings" width="460">

<img src="Screenshot/Parametres_onglet_5_2.png" alt="Vision and Photo Voice Phrases" width="580">

---

## 4.5 Tab 6 — Proactive Navigation

![Settings — Tab 6: Proactive Navigation](Screenshot/Parametres_onglet_6_v20_en.jpg)

* **Announce arrival in a new system & return home:** stays silent on previously visited systems; checks first-discovery status on new systems; welcomes you back when returning to your home system.
* **Announce summary after Discovery Scanner (Honk):** body count, stations / fleet carriers, and whether an FSS scan is worthwhile on new systems.
* **Home System:** **`"auto"`** (inferred from where most of your fleet is parked) or set manually in one click with **`Use my current system`**.

---

## 4.6 Tab 7 — Synonyms, Natural Language & Text Modes (Dictation / Spelling)

![Settings — Tab 7: Synonyms & Natural Language](Screenshot/Parametres_onglet_7_v20_en.jpg)

* **Verb Synonyms (6 families):** add your own verbs freely.
* **Object Synonyms:** map your habitual phrasing to the target term.
* **Customize Dictation & Spelling:** tailor validation/correction/stop commands and the NATO phonetic alphabet (`A-Z`, `0-9`, symbols):

<img src="Screenshot/Parametres_onglet_7_1_v20_en.png" alt="Dictation and Spelling Commands Popup" width="580">

<img src="Screenshot/Parametres_onglet_7_2_v20_en.png" alt="NATO Phonetic Alphabet Popup" width="580">

---

## 4.7 Tab 8 — Ship Catalogue (and SRVs)

Whenever Frontier releases a new ship or SRV, Elite sometimes logs an internal code (`python_nx`, `cobramkv`, `explorer_nx`, `mev_rhino`). This catalogue (48 pre-filled models) maps those codes to real commercial names *(your custom ship names are read automatically from your journals)*.

![Settings — Tab 8: Ship Catalogue](Screenshot/Parametres_onglet_8_v20_en.png)

* **1-Click Journal Detection:** board a new ship/SRV once in game, then click **`Detect from ED Journals`** — any unknown code is pre-filled automatically!

---

## 4.8 Tab 9 — Ship Commands Dashboard, Workshop & Cheat Sheets

Tab 9 is the **control dashboard** for your game bindings and your quick launchpad to the Workshop and Cheat Sheets:

![Settings — Tab 9: Ship Commands Dashboard](Screenshot/Parametres_onglet_9_v20_en.jpg)

* **Live Configuration Status:** shows your active `.binds` files, voice command count, protected **Critical** commands, and any **missing keys**.
* **3 Direct Action Buttons:**
  * **`⌨ Open Bindings Workshop`** *(orange button)*: opens the full Workshop (Chapter 3) — the dashboard refreshes automatically when you close it!
  * **`🎮 Rename HOTAS & Gamepad Buttons`**: jumps directly to the human-friendly button naming window.
  * **`🖼️ Generate Cheat Sheet Cards`**: immediately regenerates your 5 HD PNG cards + printable A4 HTML page.

---

## 4.9 Tab 10 — Science Officer Setup (Dual-AI Crew)

> 👥 **Independent Dual-AI Crew:** Tab 10 is structured identically to Tab 2! You get a **true second crew member** (e.g., **Jarvis**, **Spock**, **Vega**…) with their own name, personality profile, AI brain (+ inline API key), **dedicated voice & speech speed**, Live Web Search, and optional read-only external notes!

During normal flight, your main copilot (e.g., Oscar) favors speed and punchy 1–2 sentence wit. During a long supercruise or exobiology session, call your **Science Officer** (*"Put Jarvis on"*) for detailed answers, tactical advice (*interdictions, combat, engineering, exobiology*), or open discussion on any topic (*news, weather, movies, science, history*)!

![Settings — Tab 10: Science Officer Setup](Screenshot/Parametres_onglet_10_v20_en.jpg)

1. **Identity, Personality & AI Brain (Provider + Model + Inline API Key):**
   * **Officer Name:** defaults to *Jarvis* (displayed `[Jarvis]` in the Console and used for natural handoffs like *"Put Jarvis on"*).
   * **4 Built-In Scientific Profiles:** *Calm Science Officer (default)*, *Astrophysics Educator*, *Fleet Tactical Strategist*, *Friendly Encyclopedic Advisor* — all freely editable.
   * **AI Brain + Inline API Key:** choose any provider (**Google Gemini**, **OpenAI**, **Local Ollama $0**, **Mistral**, **Groq**, **OpenRouter**, **Custom**) independently of Tab 2, with API key / URL + `Show` + `Test` right underneath.
   * **Live Web Search *(optional)*:** check to let your Science Officer search the live Web (*Google Search Grounding* on Gemini — 5,000 free searches/month — or `web_search` on OpenAI).
2. **Dedicated Voice & Speech Speed:**
   * Choose **`Same voice as copilot`**, **`Microsoft Edge-TTS (Cloud)`** (e.g., `en-GB-GeorgeNeural` or `en-GB-SoniaNeural`), or **`Piper Local TTS`**, with its own **speed slider** and **`> Test Voice`** button!
3. **Customize Call Phrases & Handoff Confirmations:**
   * **Call Officer:** *"put jarvis on"*, *"switch to jarvis"*, *"science mode"*, *"advisor mode"*… (comma-separated).
   * **Handoff Confirmation (Officer / Copilot):** enter a fixed phrase for an instant reply, or **leave blank** so the incoming AI improvises a short in-character handoff!
   * **Call Copilot:** *"back to oscar"*, *"copilot mode"*, *"end discussion"*…

![Customize Call Phrases & Confirmations — Tab 10](Screenshot/Parametres_onglet_10_appels_v20_en.png)

4. **Read-Only External Context (`.md` / `.txt` notes — optional):**
   * Disabled and empty by default. Add one or more personal note files (commander profile, squadron lore, campaign notes, history…) read automatically and used **only** by the Science Officer — handy to share directives with another personal AI.

![Read-Only External Context — Tab 10](Screenshot/Parametres_onglet_10_contexte_v20_en.png)

5. **Conversation Thread & PTT Interruption:** follow up naturally (*"Tell me more"*, *"Elaborate"*), and press your **PTT** button anytime to cut speech short!

---

# Appendix — Complete Command Reference

All voice commands control Elite Dangerous through the shortcuts configured in your **Secondary (`<Secondary>`)** column (100% customizable in the **Bindings & Commands Workshop**).

## A.1 Smart & Local Commands Handled Directly by Oscar

| Category | Example Voice Commands | Behavior |
| :--- | :--- | :--- |
| **Fast Cockpit Orders** | *"Lights on"*, *"Retract landing gear"*, *"Suit tool"*, *"Open / Exit FSS"* | Near-instant local execution with full safety and anti-toggle guards. |
| **Voice Macros (PIPs & Sequences)** | *"Combat mode"*, *"Max engines"*, *"Max defense"*, *"Balanced power"*, *"Landing prep"* | Multi-step sequences (PIP profiles, guaranteed-state toggles, pauses), editable in Workshop → `⚡ Macros`, understood in both short phrases and natural speech. |
| **Dual-AI Crew — Science Officer** | *"Put Jarvis on"*, *"Science mode"* ↔ *"Back to Oscar"*, *"Copilot mode"* | Hands comms to your 2nd AI crew member (dedicated name, voice + speed, independent AI brain, optional Live Web Search & external notes + streaming + PTT barge-in). |
| **Local INARA: Stocks, Engineers & Services** | *"How much graphene do I have?"*, *"What am I missing for FSD G5 / Night Vision?"*, *"Nearest raw material trader?"* | Reads your ship + Odyssey locker stocks, 32 engineers, checks blueprints, and locates Spansh station services with no Inara account. |
| **Exobiology Codex** | *"Sampling distance for Fonticulua?"*, *"Value of Stratum Tectonicas?"* | Gives exact sampling distance (m), habitat, and Vista Genomics payout (base & 5×). |
| **HUD Overlay** | *"Show / Hide overlay"* | Controls Oscar's holographic overlay without touching the game HUD. |
| **Single-Screen HUD Repositioning** | *"Unlock overlay"*, *"Lock overlay"* | Lets you drag the overlay with your mouse (live auto 3D perspective) and returns focus to Elite Dangerous. |
| **Voice Cheat Sheet** | *"What key is boost?"*, *"How do I open the camera?"* | Speaks your HOTAS button (using your custom names) and flashes it on the overlay. |
| **In-Flight Controls Overlay** | *"Show my [Ship/SRV/On Foot/Camera] bindings"*, *"Close bindings"* | Large 2–3 column sheet with zero focus steal and **SHIFT** reminder banner. |
| **2-Step Critical Confirmation** | *"Confirm"* / *"Yes"* or *"Cancel"* / *"No"* (15 s window) | Confirms or cancels any command marked **`🔒 Critical`** before execution. |
| **Photo Mode** | *"Take a photo"*, *"Screenshot"* | Full-res PNG capture + automatic hide/restore of Oscar's overlay and game camera HUD. |
| **Hybrid AI Vision** | *"Look! …"*, *"Analyze my screen…"* | Visual analysis of the Elite Dangerous window cross-checked with flight telemetry, Codex, and nearby nebulae. |
| **Tool Cycle & Weapon/Tool Guard** | *"Next tool"*, *"Stow tool"*, *"Holster weapon"* | Strict tool vs weapon separation; cycles only through your 3 suit tools. |
| **Adaptive Energy Cell** | *"Use energy cell"* / *"Use shield cell bank"* | Suit battery on foot ↔ shield cell bank in ship. |
| **3-Wheel Switcher** | *"Item wheel"*, *"Emote wheel"*, *"Insight hub"* | Cleanly closes any active radial wheel before opening the next. |
| **Route Recovery** | *"Target next system in route"* | Automatically reloads your route via the Galaxy Map if Odyssey dropped it. |
| **Text Modes** | *"Dictation mode"*, *"Spelling mode"* | Direct voice typing into chat or Galaxy Map search without leaving the HOTAS. |

## A.2 Complete Elite Dangerous Controls Table (Ship, SRV, On Foot, General & Camera)

> 💡 *This table lists the default English voice commands and reference secondary keys. In the **Bindings & Commands Workshop**, you can customize any key, rename any voice command, or enable any of the **180 controls** in the Elite Dangerous catalogue!*

| Default IA_Elite Voice Command | ED Mode | Action in Elite Dangerous | Ref. Secondary Key |
| :--- | :---: | :--- | :---: |
| Enable Flight Assist / Disable Flight Assist | **Ship** | Toggle Flight Assist ON / OFF | `1` |
| Enable Rotational Correction / Disable Rotational Correction | **Ship** | Toggle Rotational Correction ON / OFF | `2` |
| Show Orbit Lines / Hide Orbit Lines | **Ship** | Show / Hide orbit lines | `3` |
| Throttle Zero / Full Throttle / Throttle 75 Percent | **Ship** | Quick throttle presets (0%, 75%, 100%) | *(via Workshop)* |
| Target Ahead | **Ship / SRV** | Select target ahead | `4` |
| Next Target / Previous Target | **Ship** | Cycle next / previous ship | `5` / `6` |
| Target Highest Threat | **Ship** | Lock highest threat | `7` |
| Next Hostile / Previous Hostile | **Ship** | Cycle hostile targets | `8` / `9` |
| Target Wingman 1 / 2 / 3 | **Ship** | Target wingman 1 / 2 / 3 | `Q` / `W` / `E` |
| Target Wingman's Target / Wingman Nav-Lock | **Ship** | Wingman target / Nav-Lock | `R` / `T` |
| Next Subsystem / Previous Subsystem | **Ship** | Cycle target subsystems | `Y` / `U` |
| Target Next System in Route | **Ship** | Select next jump in plotted route | `I` |
| Next Fire Group / Previous Fire Group | **Ship / SRV** | Switch fire group | `O` / `A` |
| Deploy Hardpoints / Retract Hardpoints | **Ship** | Deploy / Retract weapons (state-checked) | `S` |
| **Silent Running** *(🔒 Critical 2-step)* / **Disable Silent Running** | **Ship** | Toggle Silent Running (state-checked) | `D` |
| Deploy Heat Sink | **Ship** | Launch a heat sink | `F` |
| Lights On / Lights Off | **Ship / SRV** | Ship / SRV headlights (state-checked) | `F12` |
| Balance Power | **Ship / SRV** | Reset power distributor (PIP 2-2-2) | `G` |
| Reset HMD Orientation | **General** | Recenter VR headset / Head tracker | `H` |
| Open Cargo Scoop / Close Cargo Scoop | **Ship / SRV** | Open / Close cargo scoop (state-checked) | `J` |
| **Jettison All Cargo** *(🔒 Critical 2-step)* | **Ship / SRV** | Jettison all cargo | `K` |
| Deploy Landing Gear / Retract Landing Gear | **Ship** | Deploy / Retract landing gear (state-checked) | `L` |
| Use Shield Cell Bank | **Ship** | Fire a shield cell bank | `M` |
| Fire Chaff / Deploy Chaff | **Ship** | Fire chaff launcher | `'` |
| Shutdown Field Neutraliser | **Ship** | Thargoid shutdown field neutraliser | `Z` |
| Charge ECM | **Ship** | Electronic Countermeasure | `X` |
| Night Vision On / Night Vision Off | **Ship / On Foot** | Toggle Night Vision (state-checked) | `C` |
| System Colonisation | **Ship** | Open Colonisation Suite | `V` |
| Open Galaxy Map / Open System Map | **Ship / SRV / On Foot** | Open / Close Galaxy or System Map | `B` / `N` |
| Combat Mode / Analysis Mode | **Ship / SRV** | Switch HUD between Combat & Analysis | `,` |
| Open FSS / Exit FSS | **Ship / General** | Enter / Leave Full Spectrum System Scanner | `;` / `A` |
| Planet Back View / Exit DSS | **General** | Flip DSS view or exit Detailed Surface Scanner | `F1` / `F2` |
| Center Current System | **General** | Center map on current system | `1` |
| SRV Handbrake On / SRV Handbrake Off | **SRV** | Engage / Release SRV handbrake | `LShift + F` |
| SRV Turret Mode / SRV Cockpit View | **SRV** | Switch between turret and cockpit view | `LShift + T` |
| Recall Ship / Dismiss Ship | **SRV** | Recall or dismiss your ship | `LShift + R` |
| Toggle Drive Assist | **SRV** | Toggle SRV Drive Assist | *(via Workshop)* |
| Fighter Orders (Recall, Defend, Engage at Will, Attack Target, Maintain Formation, Hold Position, Follow Me, Orders) | **Ship** | 8 tactical fighter orders | `Numpad 1`–`8` |
| Hide Camera HUD / Show Camera HUD | **Camera / General** | Hide / Restore Free Camera UI | `1` |
| Toggle Camera Suite / Exit Camera / Free Camera / Next / Previous / Preset Views | **Camera** | Control external camera suite & angles | *(via Workshop)* |
| GalNet Play Pause / Next / Previous / Clear Playlist | **General** | Control GalNet audio player | `2` / `3` / `4` / `5` |
| Open Item Wheel / Close Item Wheel | **On Foot** | Open / Close radial Item Wheel | `LCtrl + Q` |
| Open Emote Wheel / Close Emote Wheel | **On Foot** | Open / Close radial Emote Wheel | `LCtrl + W` |
| Open Insight Hub / Close Insight Hub | **On Foot** | Open / Close Insight Hub | `LCtrl + /` |
| Throw Grenade / Next Grenade / Previous Grenade | **On Foot** | Throw or cycle grenade type | `LCtrl + E` / `]` / `A` |
| Frag Grenade / EMP Grenade / Shield Disruptor | **On Foot** | Direct grenade selection | `LCtrl + H` / `J` / `K` |
| Reload Weapon / Switch Weapon / Primary / Secondary / Next / Previous Weapon | **On Foot** | Complete on-foot weapon management | `LCtrl + R/T/Y/U/O/P` |
| Holster Weapon / Stow Tool | **On Foot** | Stow with strict held-item verification | `LCtrl + [` |
| Flashlight On / Flashlight Off | **On Foot** | Suit flashlight (state-checked) | `LCtrl + V` |
| Shield On / Shield Off | **On Foot** | Personal suit shield (state-checked) | `LCtrl + S` |
| Clear Stolen Profile | **On Foot** | Wipe cloned security profile | `LCtrl + D` |
| Use Medkit / Heal Me | **On Foot** | Use a Medkit | `RCtrl + F` |
| Use Energy Cell | **On Foot** | Recharge suit battery | `LCtrl + G` |
| Energy Link / Profile Analyser / Suit Tool / Switch Tool Mode | **On Foot** | Odyssey tools with state guard & safe cycling | `LCtrl + L/M/'/\` |
| Toggle Mission Help / Comms Panel / Quick Comms / Conflict Stats | **On Foot** | On-foot mission, comms & combat panels | `LCtrl + Z/X/C/B` |
| Direct Emotes (Point, Wave, Agree, Disagree, Go, Stop, Applaud, Salute) | **On Foot** | Emote slots 1 to 8 | `LCtrl + 1`–`8` |
