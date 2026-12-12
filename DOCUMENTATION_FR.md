# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="34" class="title-icon"> IA_Elite (Oscar) — Documentation Complète (v19.2)

[![Release v19.2](https://img.shields.io/badge/Release-v19.2%20Autonome-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Windows 64-bit](https://img.shields.io/badge/OS-Windows%2010%2F11%2064--bit-0078D6.svg)](#prérequis-système--logiciels)
[![100% Autonome](https://img.shields.io/badge/VoiceAttack-Non%20requis%20(100%25%20autonome)-brightgreen.svg)](#combien-coûte-ia_elite--gratuité--budget-réel)
[![Faster-Whisper CUDA / CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![Multi-IA](https://img.shields.io/badge/Cerveau-Multi--IA%20%2B%20Web-orange.svg)](#49-onglet-10--ia-évoluée-mode-scientifique--conseiller)
[![TTS Hybride](https://img.shields.io/badge/TTS-Edge--TTS%20%2F%20Piper%20Local-teal.svg)](#41-onglet-2--identité-personnalité-llm-standard-et-voix-edge-tts--piper-local)

> **Langue :** 🇫🇷 Français *(manuel 100 % autonome : présentation, installation Windows sans logiciel tiers, prise en main en vol, guide complet de l'Atelier Commandes & Binds, Fiches Mémo, Paramétreur graphique et tableau intégral des commandes).*

---

## 🧭 Sommaire

- [Introduction — Découvrir IA_Elite / Oscar (v19.2)](#introduction--découvrir-ia_elite--oscar-v192)
  - [Combien coûte IA_Elite ? (Gratuité & budget réel)](#combien-coûte-ia_elite--gratuité--budget-réel)
  - [Aperçu de ce que votre copilote sait faire](#aperçu-de-ce-que-votre-copilote-sait-faire)
  - [Prérequis système & logiciels](#prérequis-système--logiciels)
  - [Organisation des fichiers & dossiers](#organisation-des-fichiers--dossiers)
- [Chapitre 1 — Installation & Mise en service](#chapitre-1--installation--mise-en-service)
  - [1.1 Téléchargement & installation via `Install_IA_Elite_v19.2.exe`](#11-téléchargement--installation-via-install_ia_elite_v192exe)
  - [1.2 Configuration minimale — Clé API OpenAI & détections automatiques (Étape 1)](#12-configuration-minimale--clé-api-openai--détections-automatiques-étape-1)
  - [1.3 Préparation sécurisée de vos commandes (Étape 2)](#13-préparation-sécurisée-de-vos-commandes-étape-2)
  - [1.4 Choix de votre bouton Push-To-Talk (PTT) HOTAS natif (Étape 3)](#14-choix-de-votre-bouton-push-to-talk-ptt-hotas-natif-étape-3)
  - [1.5 Réglages indispensables dans Elite Dangerous](#15-réglages-indispensables-dans-elite-dangerous)
  - [1.6 Lancement quotidien : Lanceur global & Console de bord en direct](#16-lancement-quotidien--lanceur-global--console-de-bord-en-direct)
  - [1.7 Désinstallation propre & Dépannage rapide](#17-désinstallation-propre--dépannage-rapide)
- [Chapitre 2 — Guide d'Utilisation (En vol, en VRS & À pied)](#chapitre-2--guide-dutilisation-en-vol-en-vrs--à-pied)
  - [2.1 Utiliser IA_Elite sans clé API OpenAI (Mode local gratuit)](#21-utiliser-ia_elite-sans-clé-api-openai-mode-local-gratuit)
  - [2.2 Tout ce que vous pouvez demander à Oscar (Exemples concrets)](#22-tout-ce-que-vous-pouvez-demander-à-oscar-exemples-concrets)
  - [2.3 Parler à Oscar : PTT HOTAS, Mains Libres & interruption vocale](#23-parler-à-oscar--ptt-hotas-mains-libres--interruption-vocale)
  - [2.4 Parler naturellement & Sécurité renforcée (Confirmation 2 temps, Contexte, Focus)](#24-parler-naturellement--sécurité-renforcée-confirmation-2-temps-contexte-focus)
  - [2.5 HUD Overlay transparent & Déplacement mono-écran](#25-hud-overlay-transparent--déplacement-mono-écran)
  - [2.6 Antisèche vocale & HUD Mode B en vol (0 jeton)](#26-antisèche-vocale--hud-mode-b-en-vol-0-jeton)
  - [2.7 Exploration, Analyse FSS, Portefeuille & Navigation proactive](#27-exploration-analyse-fss-portefeuille--navigation-proactive)
  - [2.8 Mode À pied (Odyssey) : Outils, Armes, Roues radiales & Alertes survie](#28-mode-à-pied-odyssey--outils-armes-roues-radiales--alertes-survie)
  - [2.9 Vision ("Regarde") & Mode Photo ("Prends une photo")](#29-vision-regarde--mode-photo-prends-une-photo)
  - [2.10 Commerce, Équipement (Spansh), Distances (EDSM), Flotte & Télémétrie](#210-commerce-équipement-spansh-distances-edsm-flotte--télémétrie)
  - [2.11 Modes Texte gratuits (0 jeton) : Dictée & Épellation](#211-modes-texte-gratuits-0-jeton--dictée--épellation)
- [Chapitre 3 — L'Atelier Commandes & Binds + Fiches Mémo (Guide complet)](#chapitre-3--latelier-commandes--binds--fiches-mémo-guide-complet)
  - [3.1 Le principe en 30 secondes : Primary (vos mains) vs Secondary (Oscar)](#31-le-principe-en-30-secondes--primary-vos-mains-vs-secondary-oscar)
  - [3.2 Explorer l'interface : les 5 modes, 2 sous-onglets & 5 filtres](#32-explorer-linterface--les-5-modes-2-sous-onglets--5-filtres)
  - [3.3 Nommer vos périphériques & boutons HOTAS en langage humain](#33-nommer-vos-périphériques--boutons-hotas-en-langage-humain)
  - [3.4 Modifier une touche joueur (`<Primary>`) & gérer les modes Toggle / Hold](#34-modifier-une-touche-joueur-primary--gérer-les-modes-toggle--hold)
  - [3.5 Configurer la voix & les raccourcis IA (`<Secondary>`)](#35-configurer-la-voix--les-raccourcis-ia-secondary)
  - [3.6 Compléter automatiquement les touches manquantes & résoudre les conflits](#36-compléter-automatiquement-les-touches-manquantes--résoudre-les-conflits)
  - [3.7 Enregistrer en toute sécurité (copie `_IA_Elite` & backups automatiques)](#37-enregistrer-en-toute-sécurité-copie-_ia_elite--backups-automatiques)
  - [3.8 Générer vos Fiches Mémo HD (5 PNG + Page HTML imprimable A4)](#38-générer-vos-fiches-mémo-hd-5-png--page-html-imprimable-a4)
- [Chapitre 4 — Personnalisation via le Paramétreur Graphique (10 onglets)](#chapitre-4--personnalisation-via-le-paramétreur-graphique-10-onglets)
  - [Présentation du Paramétreur & Onglet 1 : Clés API et chemins](#présentation-du-paramétreur--onglet-1--clés-api-et-chemins)
  - [4.1 Onglet 2 : Identité, personnalité, LLM standard et voix (Edge-TTS / Piper Local)](#41-onglet-2--identité-personnalité-llm-standard-et-voix-edge-tts--piper-local)
  - [4.2 Onglet 3 : Push-To-Talk HOTAS, Mains Libres & délais clavier DirectX](#42-onglet-3--push-to-talk-hotas-mains-libres--délais-clavier-directx)
  - [4.3 Onglet 4 : Personnaliser le HUD Overlay](#43-onglet-4--personnaliser-le-hud-overlay)
  - [4.4 Onglet 5 : Vision IA Hybride & Mode Photo](#44-onglet-5--vision-ia-hybride--mode-photo)
  - [4.5 Onglet 6 : Navigation proactive (0 jeton)](#45-onglet-6--navigation-proactive-0-jeton)
  - [4.6 Onglet 7 : Synonymes, langage naturel & modes texte (Dictée / Épellation)](#46-onglet-7--synonymes-langage-naturel--modes-texte-dictée--épellation)
  - [4.7 Onglet 8 : Gestion des vaisseaux (et VRS)](#47-onglet-8--gestion-des-vaisseaux-et-vrs)
  - [4.8 Onglet 9 : Tableau de bord Commandes, Atelier & Fiches Mémo](#48-onglet-9--tableau-de-bord-commandes-atelier--fiches-mémo)
  - [4.9 Onglet 10 : IA évoluée (Mode Scientifique & Conseiller)](#49-onglet-10--ia-évoluée-mode-scientifique--conseiller)
- [Annexe — Tableau Récapitulatif Complet des Commandes](#annexe--tableau-récapitulatif-complet-des-commandes)
  - [A.1 Commandes intelligentes & locales gérées directement par Oscar (0 jeton)](#a1-commandes-intelligentes--locales-gérées-directement-par-oscar-0-jeton)
  - [A.2 Grand tableau des commandes Elite Dangerous (Vaisseau, VRS, À pied, Général & Caméra)](#a2-grand-tableau-des-commandes-elite-dangerous-vaisseau-vrs-à-pied-général--caméra)

---

# Introduction — Découvrir IA_Elite / Oscar (v19.2)

**IA_Elite** *(dont le copilote par défaut se prénomme **Oscar**, entièrement renommable et personnalisable)* est un copilote vocal intelligent, sarcastique et proactif conçu pour les commandants d'**Elite Dangerous** (*Odyssey* & *Horizons*), utilisable aussi bien sur écran plat (avec ou sans **Tobii Eye Tracker 5**) qu'en réalité virtuelle (**Meta Quest 3**).

Depuis la **version 19**, IA_Elite est **100 % autonome** (**zéro VoiceAttack**, zéro logiciel tiers payant, zéro droit Administrateur) : il lit directement vos périphériques **HOTAS / HOSAS / Joystick (DirectInput 8)** ainsi que vos **manettes Xbox (XInput)** et **axes en butée**, pilote votre vaisseau, votre VRS et votre combinaison par frappes DirectInput natives (**voie directe 0-jeton < 1 ms**), vous rappelle vos touches à la voix, édite vos commandes dans un **Atelier graphique complet** et génère vos **Fiches Mémo PNG / HTML imprimables**.

> ✨ **Nouveautés majeures de la v19.2 :**
> * **🎮 Manette Xbox native (`GamePad` / XInput), Axes en butée & PTT Alternatif :** capture et nommage directs des boutons/D-Pad/gâchettes Xbox et des palettes/axes (`Pos_Joy_*` / `Neg_Joy_*`), plus un **2e bouton PTT alternatif** (ex. manche HOTAS en vol + manette Xbox à pied) avec détection de conflit `⚠ PTT` en direct.
> * **🧠 Architecture Multi-IA + Recherche Web temps réel + Contexte externe :** branchez **OpenAI**, **Google Gemini**, **Ollama (100 % local 0 €)**, **Mistral AI**, **Groq**, **OpenRouter** ou tout serveur compatible OpenAI ; activez la **Recherche Web en direct** (météo, actualité, patchs) et des **fichiers de contexte `.md/.txt`** optionnels en Mode Scientifique (Onglet 10).
> * **🔊 Synthèse vocale 100 % locale Piper TTS (optionnelle, < 150 ms, 0 VRAM) :** basculez à volonté dans l'Onglet 2 entre **Microsoft Edge-TTS (Cloud)** et **Piper TTS Local (hors-ligne, 5 voix FR, installation 1-clic)** avec Barge-in < 30 ms.
> * **🛠️ Assistant INARA Local (sans API Inara) :** interrogez Oscar sur vos **stocks exacts** (matériaux vaisseau + casier Odyssey), vos **32 ingénieurs** (statut, déblocage, grade), ce qu'il vous **manque pour une recette** (FSD G5, combinaison G4, vision nocturne…) et les **services de stations** les plus proches via Spansh (Courtiers de matériaux Bruts/Encodés/Manufacturés, Courtiers Tech, Facteurs Interstellaires, Vista Genomics…).

## Combien coûte IA_Elite ? (Gratuité & budget réel)

**Tous les logiciels sont désormais 100 % gratuits :** le projet open-source IA_Elite, l'installeur Windows, Python, les moteurs HOTAS / Manette Xbox & DirectInput natifs, la reconnaissance vocale locale (`Faster-Whisper` sur GPU NVIDIA ou CPU), la voix neurale Microsoft (`Edge-TTS`) ou **locale hors-ligne (`Piper TTS`)**, le HUD transparent, l'Atelier Commandes, les Fiches Mémo, l'assistant INARA Local et les APIs galactiques (Spansh, EDSM, EDAstro).

Il n'y a plus qu'**un seul coût externe minime (et même optionnel avec Ollama local 0 €)** :

| Élément | Type de coût | Ordre de prix indicatif |
| :--- | :--- | :--- |
| **API OpenAI (`gpt-4o-mini`)** *(ou Google Gemini / Mistral / Groq)* | Facturation à l'usage (crédit prépayé sans abonnement) | **~0,05 € à 0,15 € par heure de jeu actif** en usage normal (`gpt-4o-mini` : **~100–200 h / 1 €** ; Gemini Flash-Lite avec Google Search Grounding : **5 000 recherches Web gratuites / mois**). |
| **Ollama (100 % local)** *(optionnel)* | **0 €** (tourne sur votre propre PC) | Gratuit et hors-ligne (sans clé API cloud). |

> 💡 **De très nombreuses fonctions consomment 0 jeton OpenAI (donc 0 €) :** l'Antisèche vocale (*« C'est quelle touche le boost ? »*), le HUD Antisèche Mode B (*« Affiche mes touches »*), l'affichage/déplacement du HUD, le Mode Photo, la Navigation proactive (arrivée système, honk, retour maison), les alertes automatiques (boucliers, surchauffe, combat, oxygène), la confirmation des commandes critiques, le Mode Dictée et le Mode Épellation !

> 🔑 **Comment obtenir et créditer une clé API OpenAI (principe du pré-achat) ?**
> 1. **Attention :** l'API OpenAI est **séparée** d'un éventuel abonnement ChatGPT Plus — inutile de payer 20 €/mois !
> 2. Rendez-vous sur **[platform.openai.com](https://platform.openai.com/)** et connectez-vous (ou créez un compte).
> 3. Cliquez sur l'icône **Engrenage (Settings)** en haut à droite → menu **Billing** → **Add to credit balance** pour pré-acheter un petit crédit (par exemple **5 $ ou 10 $**, sans abonnement mensuel). *(Astuce : laissez **Auto-recharge** désactivé pour garder une maîtrise totale de votre budget.)*
> 4. Allez ensuite dans **Dashboard → API keys** → **Create new secret key**, copiez immédiatement la clé qui commence par `sk-proj-...` et collez-la dans l'assistant de première configuration (ou dans le Paramétreur, onglet 1).

## Aperçu de ce que votre copilote sait faire

Le logiciel est conçu pour fonctionner **en langage naturel** : inutile d'apprendre par cœur des phrases rigides, parlez-lui simplement comme à un vrai copilote !

| Ce que vous demandez | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors le train d'atterrissage »* / *« Affiche le FSS »* | Exécute immédiatement la commande via DirectInput natif (avec vérification anti-toggle dans `Status.json`). |
| *« C'est quelle touche le boost ? »* / *« Affiche mes touches caméra »* | *(0 jeton)* Vous répond à la voix avec **vos propres noms de boutons HOTAS** (*« Boost propulseurs : c'est Gaz Pouce »*) ou affiche la fiche complète par-dessus le jeu sans voler le focus. |
| *« Passe en mode furtif »* / *« Largue la cargaison »* | **Sécurité 2 temps :** n'exécute rien au 1er tour et vous demande confirmation (*« Confirme »* ou *« Annule »* sous 15 s). |
| *« Débloque le HUD »* → *(glisser à la souris)* → *« Verrouille le HUD »* | *(0 jeton)* Permet de replacer facilement le HUD à la souris, même sur un seul écran, avec retour automatique du focus sur Elite Dangerous. |
| *« Est-ce que tu vois des planètes intéressantes dans ce système ? »* | Analyse votre scan FSS, affiche sur le HUD les cibles triées par distance (`P.1 422SL 1b ~5-10M`, matériaux rares…) et vous résume quoi explorer. |
| *« Quel est le montant de mon portefeuille d'exploration ? »* | Calcule vos données non vendues à bord (Cartographie, Exobiologie avec bonus ×5 et prélèvements en cours, bons Codex). |
| *« Sélectionne la prochaine destination de l'itinéraire »* | Verrouille votre prochain saut — et si Odyssey a oublié la route après un débarquement, fait un aller-retour éclair sur la Carte Galactique pour la recharger ! |
| *« Regarde, c'est quoi cette nébuleuse rouge ? »* / *« C'est une plante ? »* | Observe uniquement la fenêtre d'Elite Dangerous, croise avec votre position et votre Codex, identifie la nébuleuse ou la plante sans jamais inventer. |
| *« Prends une photo »* | *(0 jeton)* Masque son HUD et l'ATH caméra du jeu (DirectInput natif), sauvegarde un PNG pleine résolution, puis rétablit tout automatiquement. |
| *« Sors l'outil de la combinaison »* / *« Range l'outil »* | Sépare strictement outils et armes à pied : ne range jamais votre arme si vous avez dit *« Range l'outil »* (et inversement). |
| *« Où vendre mon Platine au meilleur prix à 100 années-lumière ? »* | Interroge Spansh selon la taille de PAD de votre vaisseau, affiche la meilleure station sur le HUD et copie son système dans votre presse-papiers. |
| *« Combien j'ai de graphène ? »* / *« Que me manque-t-il pour la vision nocturne ? »* | **INARA Local (v19.2) :** lit vos stocks vaisseau + casier Odyssey, vérifie la recette exacte et vous dit ce qu'il manque (ou trouve le Courtier de matériaux / Facteur Interstellaire le plus proche via Spansh). |
| *« Mode scientifique »* → *« Quel temps fait-il aujourd'hui ? / Explique-moi les trous noirs »* | **Multi-IA & Recherche Web (v19.2) :** bascule vers votre 2e LLM (ex. Gemini / GPT-4.1 / Ollama) en mode conversationnel développé avec accès Web en direct optionnel. |
| *« Mode dictée »* → *« Salut les commandants ! »* → *« Envoi »* | *(0 jeton)* Écrit votre message dans le chat en jeu (ou Discord) et l'envoie sans lâcher le HOTAS. |
| *(Automatique, sans rien dire)* | Vous alerte en temps réel si vos boucliers tombent, si on vous intercepte, si votre oxygène à pied baisse, ou vous salue à votre retour dans votre système maison ! |

## Prérequis système & logiciels

| Élément | Recommandation | Remarques |
| :--- | :--- | :--- |
| **OS** | Windows 10 / 11 (64-bit) | Installation et exécution impératives en **mode utilisateur normal** (aucun droit Administrateur). |
| **Logiciel tiers** | **Aucun !** | **VoiceAttack n'est plus requis** depuis la v19.0. |
| **Python** | Python **3.10+** *(installé automatiquement si absent)* | L'installeur Windows détecte votre Python existant (ou télécharge Python 3.11 officiel avec vérification de signature Authenticode) et crée un environnement virtuel isolé `.venv`. |
| **Carte graphique** | NVIDIA GTX 1060 / RTX (6 Go+ VRAM) **ou GPU AMD/Intel (CPU auto)** | Support **CUDA** détecté automatiquement (< 0,2 s). Sur PC sans carte NVIDIA, IA_Elite bascule **automatiquement en mode CPU** (`small` / `int8`). |
| **Contrôleur** | HOTAS, HOSAS, Joystick, Manette Xbox **ou Clavier seul** | Lecture native **DirectInput 8** (128 boutons + 4 POV + axes en butée) et **XInput** natif pour les manettes Xbox (`GamePad`, boutons + D-Pad + gâchettes LT/RT + sticks). |
| **Elite Dangerous** | Mode **Sans bordure** (*Borderless*) | Requis pour afficher le HUD Overlay / Antisèche au-dessus du jeu et pour la Vision / Mode Photo. |
| **Cerveau IA** | Clé **OpenAI**, **Google Gemini**, **Mistral**, **Groq**, **OpenRouter** ou **Ollama local (0 €)** | Crédits prépayés (quelques euros pour des mois) — ou **0 €** avec Ollama local ou en mode local sans clé. |
| **Optionnels** | Clé API **EDSM** (gratuite) ; **Piper TTS Local** (installé en 1 clic dans l'Onglet 2) | 100 % facultatifs. |

## Organisation des fichiers & dossiers

Avec l'installeur Windows **v19.2**, le programme et vos données personnelles sont strictement séparés dans votre espace utilisateur local (vos clés API, vos réglages, vos noms HOTAS et votre journal de bord survivent intacts à toute mise à jour !) :

```text
%LOCALAPPDATA%\IA_Elite\
├── app\                                 # Programme & environnement Python isolé (mis à jour par l'installeur)
│   ├── launcher_gui.py                  # Lanceur global (point d'entrée du raccourci Bureau / Menu Démarrer)
│   ├── console_gui.py                   # Console de bord graphique en direct (3 colonnes + tiroir logs)
│   ├── config_gui.py                    # Paramétreur graphique complet (10 onglets)
│   ├── binds_editor_gui.py              # Atelier Commandes & Binds (5 modes x 2 sous-onglets, HOTAS/GamePad, Voix)
│   ├── setup_wizard.py                  # Assistant de première configuration (3 étapes)
│   ├── IA_Elite.py                      # Orchestrateur principal (PTT HOTAS/Xbox, STT, TTS, DirectInput, HUD, Vision)
│   ├── DOCUMENTATION_FR.pdf / .md       # Ce manuel complet en français
│   ├── .venv\                           # Environnement virtuel Python isolé (CUDA ou CPU)
│   ├── defaults\                        # Modèle de configuration par défaut (config_oscar.json)
│   ├── data\                            # Référentiels usine (catalogue_ed, actions_ed, codex_ed, ingenieurs_ed, i18n)
│   └── modules\                         # 20 modules Python découplés (hotas_input, oscar_brain, inara_local, tts_engine...)
└── data\                                # VOS données personnelles (jamais écrasées lors d'une mise à jour)
    ├── secrets.json                     # Vos clés API (OpenAI, Gemini, Mistral/Groq/..., EDSM) et chemins locaux
    ├── config_oscar.json                # Tous vos réglages personnalisés (gérés par le Paramétreur)
    ├── fiches_binds\                    # Vos 5 Fiches Mémo PNG HD + page HTML imprimable A4
    └── data\
        ├── actions_ed.json              # Vos ordres vocaux personnalisés et verrous Critiques
        ├── hotas_labels.json            # Vos noms humains de périphériques et boutons HOTAS / Manette
        ├── personnalites.json           # Vos profils de personnalité personnalisés
        ├── tts_local\                   # Moteur Piper TTS + voix FR locales (si installé depuis l'Onglet 2)
        ├── codex_cmdr.json              # Historique personnel CMDR généré depuis vos journaux
        ├── flotte_cmdr.json             # Cache local de votre flotte et de ses configurations
        ├── hud_positions.json           # Positions mémorisées du HUD par vue Elite Dangerous
        └── journal_de_bord.txt          # Mémoire conversationnelle condensée du copilote
```

> 💡 **Mode développeur / portable :** si vous clonez directement le dépôt GitHub, `IA_Elite` détecte automatiquement le mode portable et conserve vos fichiers de configuration sur place dans le dossier du projet.

---

# Chapitre 1 — Installation & Mise en service

> 🟢 **Sans clé OpenAI :** Toute l'installation, l'Assistant, le Lanceur, le Paramétreur et l'Atelier Commandes fonctionnent à **100 % sans clé OpenAI**. À l'Étape 1 de l'Assistant, vous pouvez simplement cliquer sur **Suivant >** puis **Oui** pour continuer en mode local gratuit (0 €) et tester IA_Elite avant d'éventuellement créer un compte OpenAI.

Ce chapitre vous guide pas à pas pour installer **IA_Elite v19.2** en quelques minutes via son installeur Windows dédié, **sans VoiceAttack**, **sans droit Administrateur** et sans jamais toucher à vos profils HOTAS originaux.

## 1.1 Téléchargement & installation via `Install_IA_Elite_v19.2.exe`

### Étape A — Télécharger l'installeur officiel

1. Rendez-vous sur la page officielle du projet sur GitHub :  
   👉 **[github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)**
2. Dans la dernière version (**v19.2**), déroulez la section **Assets** et téléchargez **`Install_IA_Elite_v19.2.exe`**.

### Étape B — Lancer l'installeur (sans droit Administrateur)

Double-cliquez simplement sur **`Install_IA_Elite_v19.0.exe`**.

> ⚠️ **Si Windows SmartScreen affiche un écran bleu « Windows a protégé votre ordinateur » :**  
> C'est tout à fait normal pour un logiciel open-source indépendant non signé par un certificat commercial. Cliquez sur **« Informations complémentaires »**, puis sur **« Exécuter quand même »**.

> ℹ️ **Zéro élévation UAC :** l'installeur ne demandera **jamais** les droits Administrateur. Tout s'installe dans votre session utilisateur Windows pour garantir la compatibilité DirectX / DirectInput.

### Étape C — Déroulement de l'installation (2 à 4 minutes)

1. **Dossier de destination :**  
   Par défaut, le programme s'installe dans `C:\Users\<VotreNom>\AppData\Local\IA_Elite\app`. Laissez cet emplacement par défaut et cliquez sur **Suivant** *(l'installeur bloque volontairement `C:\Program Files` et `C:\Windows` pour préserver le fonctionnement sans droits Administrateur)*.

   <img src="Screenshot/Install_2_Dossier.png" alt="Choix du dossier de destination dans AppData Local" width="320">

2. **Tâches supplémentaires & Résumé :**  
   Laissez cochée l'option **« Créer un raccourci IA_Elite sur le Bureau »** (un raccourci dans le Menu Démarrer est aussi créé automatiquement), puis cliquez sur **Installer**.

3. **Préparation automatique de l'environnement Python :**  
   Une fenêtre de console s'ouvre automatiquement pendant 2 à 4 minutes pour :
   * vérifier la présence de Python 3.10+ (ou télécharger Python 3.11 officiel depuis `python.org` avec vérification de la signature numérique Authenticode *Python Software Foundation* puis l'installer en mode utilisateur) ;
   * créer un environnement virtuel isolé `.venv` (sans polluer votre Windows) ;
   * détecter automatiquement votre carte graphique : **NVIDIA CUDA** (accélération GPU) ou **mode CPU automatique** (cartes AMD / Intel) ;
   * installer et vérifier toutes les bibliothèques requises (`faster-whisper`, `openai`, `edge-tts`, `sounddevice`, `Pillow`, etc.).

4. **Fin de l'installation :**  
   Laissez cochée la case **« Lancer l'assistant de première configuration IA_Elite »**, puis cliquez sur **Terminer**.

   <img src="Screenshot/Install_3_Fin.png" alt="Fin de l'installation et lancement de l'assistant" width="320">

## 1.2 Configuration minimale — Clé API OpenAI & détections automatiques (Étape 1)

À la fin de l'installation, l'**Assistant de première configuration IA_Elite** s'ouvre en **3 étapes guidées**. *(Si vous fermez l'assistant en cours de route, vous pourrez toujours tout régler plus tard via le Paramétreur.)*

Dans l'**Étape 1 — Clé API & Chemins** :

1. **Collez votre clé API OpenAI** (`sk-proj-...`) dans le champ prévu *(voir [Comment obtenir et créditer une clé API OpenAI](#combien-coûte-ia_elite--gratuité--budget-réel) si vous n'en avez pas encore)*.
2. Cliquez sur **Tester la clé** : le voyant passe au vert (<span style="color:#2ECC71; font-weight:bold;">● Clé valide</span>) dès que la connexion OpenAI est confirmée.
3. **Vérifiez les détections automatiques** affichées en dessous :
   * **Dossier journaux Elite Dangerous** (`Saved Games\Frontier Developments\Elite Dangerous`) → <span style="color:#2ECC71; font-weight:bold;">● Trouvé</span>
   * **Commandant (CMDR)** lu dans vos journaux, **Moteur vocal** (`NVIDIA CUDA` ou `CPU`) et **Contrôleurs HOTAS / Manettes** détectés en DirectInput 8.
4. Cliquez sur **Suivant >** : votre fichier personnel `%LOCALAPPDATA%\IA_Elite\data\secrets.json` est enregistré proprement.

![Assistant de première configuration — Étape 1 : Clé API et détections automatiques](Screenshot/Wizard_1_Cle_API_v19.png)

> 💡 **Clé EDSM (optionnelle) :** vous n'avez pas besoin de clé EDSM pour démarrer. Vous pourrez la renseigner plus tard dans le **Paramétreur → Onglet 1**.

## 1.3 Préparation sécurisée de vos commandes (Étape 2)

En **Étape 2 — Commandes & Binds**, l'assistant vous propose d'ouvrir l'**Atelier Commandes & Binds** d'IA_Elite :

![Assistant de première configuration — Étape 2 : Atelier Commandes & Binds](Screenshot/Wizard_2_Atelier_v19.png)

* **Pourquoi cette étape ?** Pour piloter votre vaisseau à la voix **sans toucher à vos boutons HOTAS**, IA_Elite utilise la colonne **Secondaire (`<Secondary>`)** de votre fichier de touches Elite Dangerous.
* **Zéro risque pour votre configuration actuelle :** dès la première modification, l'Atelier laisse votre profil original **100 % intact** et crée une copie sécurisée suffixée **`_IA_Elite`** (par exemple `HOTAS TOUS MODES_IA_Elite.4.2.binds`).
* **En un seul clic (`⚡ Compléter touches`)**, l'Atelier peut remplir automatiquement toutes les touches secondaires manquantes sans créer de conflit clavier !

> 👉 Pour maîtriser toutes les possibilités de cet écran (nommage humain des boutons HOTAS, capture `<Primary>` / `<Secondary>`, modes Toggle/Hold, conflits vocaux, Fiches Mémo PNG/HTML), reportez-vous au **[Chapitre 3 — L'Atelier Commandes & Binds](#chapitre-3--latelier-commandes--binds--fiches-mémo-guide-complet)** juste après la prise en main !

## 1.4 Choix de votre bouton Push-To-Talk (PTT) HOTAS natif (Étape 3)

En **Étape 3 — Bouton PTT HOTAS & Fin**, vous désignez directement le bouton de votre joystick, throttle ou manette qui ouvrira le micro pour parler à votre copilote :

![Assistant de première configuration — Étape 3 : Capture du bouton PTT HOTAS natif](Screenshot/Wizard_3_PTT_HOTAS_v19.png)

1. Cliquez sur **`● Capturer bouton HOTAS...`** et appuyez simplement sur le bouton souhaité de votre HOTAS / manette *(tous les boutons jusqu'à `Joy_128` et chapeaux POV sont reconnus nativement en DirectInput 8)*.
2. **Détection automatique de conflit :** si ce bouton est déjà affecté à une action dans votre `.binds` Elite Dangerous, IA_Elite vous prévient immédiatement et vous laisse le choix : libérer la commande dans vos `.binds`, la garder en la marquant `⚠ PTT` dans l'Atelier, ou choisir un autre bouton.
3. Choisissez votre **mode d'appui** :
   * **Maintenir pour parler** *(recommandé en escadrille Discord)* : vous maintenez le bouton pendant que vous parlez, puis vous relâchez.
   * **Bascule (1 appui ON / 1 appui OFF)** : un appui ouvre le micro, un deuxième appui le ferme.
4. *(Un raccourci clavier de secours `Ctrl + Maj + F9` reste actif en parallèle si vous pilotez parfois au clavier, et le mode **Mains libres** est activable à tout moment dans le Paramétreur → Onglet 3.)*
5. Cliquez sur **`Terminer et ouvrir le Lanceur`** !

> 💡 **Conseil micro :** un **micro-casque** ou un micro directionnel de bureau offre le meilleur confort de reconnaissance (surtout en mode Mains libres).

> 🎙️ **Astuce Escadron Discord :** Si vous jouez sur Discord en détection vocale avec vos amis, allez dans **Discord → Paramètres → Raccourcis clavier → `+ Ajouter un raccourci clavier`**, choisissez l'action **`Appuyer pour couper le micro`** (*Push to Mute*) et assignez le même bouton que votre PTT HOTAS. Votre micro Discord se coupera automatiquement pendant que vous parlez à votre copilote !

## 1.5 Réglages indispensables dans Elite Dangerous

Avant votre premier vol, effectuez ces **2 vérifications rapides** dans les options d'Elite Dangerous :

1. **Mode d'affichage :** allez dans *Options → Graphismes → Affichage* et choisissez **Sans bordure** (*Borderless*) — indispensable pour afficher le HUD Overlay et l'Antisèche Mode B par-dessus le jeu, ainsi que pour la Vision et le Mode Photo.
2. **Sélection de votre profil `_IA_Elite` dans les 4 onglets de commandes :** allez dans *Options → Commandes* et sélectionnez votre nouveau profil **`..._IA_Elite`** dans **chacune des 4 catégories** :
   * **Commandes générales**
   * **Commandes de vaisseau**
   * **Commandes du VRS**
   * **Commandes à pied**

   Puis cliquez sur **Appliquer**. *(Si vous utilisez plusieurs fichiers `.binds` distincts selon vos modes de jeu, IA_Elite lit `StartPreset.4.start` et gère nativement de 1 à 4 profils séparés — appliquez simplement la copie `_IA_Elite` correspondante dans chaque onglet concerné.)*

## 1.6 Lancement quotidien : Lanceur global & Console de bord en direct

### Le Lanceur global `IA_Elite`

Double-cliquez sur le raccourci unique **`IA_Elite`** (Bureau ou Menu Démarrer). Le **Lanceur global** réunit tout au même endroit :

<img src="Screenshot/Launcher_v19.png" alt="Lanceur global IA_Elite v19.0" width="320">

* **En-tête récapitulatif :** rappelle en un coup d'œil votre copilote actif, votre nom de **CMDR** et le moteur STT détecté (**NVIDIA CUDA** ou **CPU auto**).
* **`> Lancer IA_Elite`** *(bouton orange)* : ouvre la **Console de bord** qui démarre immédiatement votre copilote vocal 100 % autonome.
* **`⚙ Paramétrer IA_Elite`** : ouvre le **Paramétreur graphique (10 onglets)**.
* **`⌨ Atelier Commandes & Binds (HOTAS / Voix)`** : ouvre directement l'Atelier complet pour modifier vos touches `<Primary>` / `<Secondary>`, nommer vos boutons HOTAS ou générer vos Fiches Mémo.
* **Liens rapides en pied de fenêtre :** accès en un clic à **Ouvrir la documentation (PDF)** et au **Dossier de données** (`%LOCALAPPDATA%\IA_Elite\data`).

### La Console de bord en direct

Lorsque vous cliquez sur **`> Lancer IA_Elite`**, le Lanceur laisse place à la **Console de bord** : une fenêtre de suivi temps réel claire qui reste discrètement ouverte en arrière-plan (ou sur votre second écran) pendant toute votre session de vol.

![Console de bord IA_Elite v19.0 en direct — 3 colonnes et tiroir logs](Screenshot/Console_v19.png)

1. **Bandeau d'état en haut :**
   * Le voyant passe de **`● Initialisation...`** *(orange)* à **`● En écoute (prêt)`** *(vert)* dès que Faster-Whisper, DirectInput 8 et vos profils `.binds` sont prêts.
   * Sous le titre s'affichent votre **Copilote**, votre **CMDR**, le moteur **STT** (`NVIDIA CUDA` ou `CPU`) et votre **PTT actif** (bouton HOTAS + clavier secours + état Mains libres).
2. **Boutons de contrôle en haut à droite :**
   * **`Documentation`** : ouvre ce manuel PDF.
   * **`Paramétrer`** : ouvre le Paramétreur graphique *(cliquez ensuite sur Arrêter puis Relancer dans la Console pour appliquer vos changements)*.
   * **`■ Arrêter IA_Elite` / `▶ Relancer IA_Elite`** : envoie un signal d'arrêt gracieux qui relâche proprement toute touche éventuellement maintenue avant de stopper le moteur.
3. **Journal des échanges en direct (3 colonnes) :**
   * **`Vous avez dit (Whisper)`** : l'heure et la phrase exacte reconnue.
   * **`Réponse du copilote`** : la réponse vocale formulée *(nettoyée des balises techniques)*.
   * **`Action exécutée`** : code couleur instantané :
     * 🟠 **Orange** : action DirectInput exécutée dans Elite Dangerous (ex. `Sortir Train Atterrissage (LandingGearToggle -> L)`).
     * 🟢 **Vert** : outil IA / API exécuté (ex. `Outil : obtenir_portefeuille_exploration`).
     * 🔵 **Bleu** : accueil, **HUD Overlay**, **Antisèche**, **Anti-Toggle** (action inutile évitée), **Mode Photo** ou **Éveil Mains libres**.
     * 🔴 **Rouge** : blocage ou **demande de confirmation de sécurité**.
4. **Tiroir repliable des logs techniques bruts (debug) :**
   * Cliquez sur **`> Afficher les logs techniques bruts (debug)`** pour inspecter le détail technique (`[HOTAS]`, `[Binds]`, `[STT]`, `[Action ED]`, `[Vision]`, `[Codex]`). Toutes les clés API y sont automatiquement masquées (`***SECRET***`).

### 3 tests rapides pour valider votre première mise en vol

Une fois le voyant au vert (**`● En écoute (prêt)`**) et **Elite Dangerous au premier plan** :
* Dites *« Affiche le HUD »* → la fenêtre transparente apparaît par-dessus le jeu.
* Dites *« C'est quelle touche les phares ? »* → Oscar vous répond instantanément à **0 jeton** avec votre bouton HOTAS.
* Dites *« Allume les phares »* → les phares s'allument directement via DirectInput natif, puis redites *« Allume les phares »* → Oscar détecte qu'ils sont déjà allumés et ne les éteint pas !

## 1.7 Désinstallation propre & Dépannage rapide

### Désinstaller proprement IA_Elite

Passez par *Paramètres Windows → Applications → IA_Elite → Désinstaller* (ou le raccourci *Menu Démarrer → IA_Elite → Désinstaller IA_Elite*) :
* Fermez d'abord toute fenêtre IA_Elite ouverte (le désinstalleur vérifie et vous prévient si besoin).
* Le programme, son environnement `.venv` et ses caches `__pycache__` sont **intégralement nettoyés**.
* À la fin, une boîte de dialogue vous demande si vous souhaitez **conserver** ou **supprimer** vos données personnelles dans `%LOCALAPPDATA%\IA_Elite\data` *(cliquez sur **Non** si vous prévoyez de réinstaller ou mettre à jour)*. **Vos fichiers `.binds` et sauvegardes Elite Dangerous ne sont jamais touchés.**

### Dépannage rapide

| Symptôme | Cause probable | Solution |
| :--- | :--- | :--- |
| Oscar répond *« Elite Dangerous n'est pas au premier plan, commande annulée »* | Vous avez fait Alt-Tab vers une autre fenêtre (Discord, navigateur, Console) | C'est une sécurité voulue : recliquez sur la fenêtre **Elite Dangerous** pour lui rendre le focus. |
| Le copilote parle mais la commande ne déclenche rien en jeu | Le profil `..._IA_Elite` n'est pas sélectionné dans les 4 onglets d'Elite, ou la touche `<Secondary>` est vide | Sélectionnez `..._IA_Elite` dans *Général, Vaisseau, VRS, À pied* dans Elite, ou ouvrez l'**Atelier Commandes** et vérifiez le filtre **Touches manquantes**. |
| Mon bouton PTT HOTAS déclenche aussi une action en jeu | Le même bouton est encore mappé en `<Primary>` dans vos `.binds` | Ouvrez l'**Atelier Commandes**, activez le filtre **`⚠ Conflits`** : toutes les commandes en conflit avec votre micro sont signalées **`⚠ PTT`**. |
| Le HUD ou l'Antisèche n'apparaît pas / Vision capture du noir | Elite Dangerous est en *Plein écran exclusif* | Passez le jeu en mode **Sans bordure** (*Borderless*) dans *Options → Graphismes → Affichage*. |
| Impossible d'attraper le HUD à la souris (écran unique) | Le HUD est transparent aux clics par sécurité | Dites simplement **« Débloque le HUD »**, déplacez-le à la souris, puis faites **clic droit** ou dites **« Verrouille le HUD »**. |
| Le mode Mains libres ne réagit pas | Option désactivée par défaut (pour éviter les déclenchements sur Discord) | Activez-la dans **Paramétreur → Onglet 3**, cliquez **Enregistrer**, puis **Arrêter / Relancer IA_Elite** dans la Console. |
| Transcription lente (~1 à 2 s) | Faster-Whisper tourne en mode CPU auto (PC sans GPU NVIDIA) | Normal sur GPU AMD/Intel. Sur carte NVIDIA, vérifiez vos pilotes graphiques et relancez l'installeur. |
| Le Mode Photo garde `IU [JOYSTICK]` dans un coin | Délai de fondu de l'ATH caméra trop court | Augmentez le délai après masquage ATH (ex. `3.5` à `4.0 s`) dans **Paramétreur → Onglet 5 → Paramètres avancés**. |

---

# Chapitre 2 — Guide d'Utilisation (En vol, en VRS & À pied)

## 2.1 Utiliser IA_Elite sans clé API OpenAI (Mode local gratuit)

> ⚠️ **Important — Vous n'avez pas encore de compte API OpenAI ? Vous pouvez quand même utiliser IA_Elite gratuitement !**  
> Si vous laissez le champ **Clé API OpenAI** vide, IA_Elite démarre automatiquement en **mode local autonome (0 €)** sans jamais planter. Ce mode permet de découvrir le logiciel, d'organiser tout votre HOTAS et de profiter de tous les outils locaux à **0 jeton** — avec toutefois des **restrictions précises** sur les fonctions qui reposent sur le cerveau conversationnel `gpt-4o-mini`.

| Domaine / Fonctionnalité | Sans clé OpenAI (0 €) | Détail exact du comportement |
| :--- | :---: | :--- |
| **Atelier Commandes & Binds + Nommage HOTAS** | 🟢 **100 % actif** | Édition `<Primary>`/`<Secondary>`, capture directe, conflits, copie `_IA_Elite`. |
| **Fiches Mémo HD (5 PNG + HTML imprimable A4)** | 🟢 **100 % actif** | Génération complète hors-ligne des 5 fiches 3 colonnes avec rappel `SHIFT`. |
| **Antisèche vocale & HUD Antisèche Mode B** | 🟢 **100 % actif** | *« C'est quelle touche le boost ? »*, *« Affiche mes touches [mode] »*, *« Ferme l'antisèche »*. |
| **HUD Overlay Mode A & déplacement mono-écran** | 🟢 **100 % actif** | *« Affiche / Enlève / Débloque / Verrouille le HUD »*. |
| **Mode Photo automatisé** | 🟢 **100 % actif** | *« Prends une photo »* (masquage/rétablissement HUD & ATH natif + PNG pleine résolution). |
| **Alertes vitales & vaisseau autonomes** | 🟢 **100 % actif** | Boucliers, surchauffe, carburant, interdiction, combat, oxygène/santé à pied. |
| **Navigation proactive (sauts & Honk)** | 🟢 **100 % actif** | Accueil système maison, 1re découverte / EDSM sur nouveaux systèmes, bilan au Honk. |
| **Modes Texte gratuits (Dictée & Épellation)** | 🟢 **100 % actif** | Déclenchement direct (*« Mode dictée »*, *« Mode épellation »*), chat & Carte Galactique. |
| **Vision IA (« Regarde… »)** | 🟡 **Partiel (Ollama uniquement)** | OpenAI Vision indisponible ; la **Vision 100 % locale via Ollama** fonctionne (restitution directe sans reformulation GPT). |
| **Pilotage vocal en langage naturel (vaisseau / VRS / À pied)** | 🔑 **Clé OpenAI requise** | L'interprétation libre des phrases (*« Sors le train »*, *« Allume les phares »*…) passe par `gpt-4o-mini`. |
| **Conversation libre, personnalité & mémoire journal** | 🔑 **Clé OpenAI requise** | Dialogues sarcastiques et résumé automatique du journal de bord. |
| **Outils IA à la demande (FSS vocal, Portefeuille, Spansh, EDSM, Flotte)** | 🔑 **Clé OpenAI requise** | L'appel d'outils en langage naturel (*« Où vendre mon Platine ? »*, *« Mon portefeuille ? »*) nécessite le cerveau IA. |

> 💡 **Pour tout débloquer plus tard :** il suffit de coller votre clé API OpenAI dans le **Paramétreur → Onglet 1**, d'enregistrer et de relancer IA_Elite dans la Console.

---

## 2.2 Tout ce que vous pouvez demander à Oscar (Exemples concrets)

> 🟡 **Sans clé OpenAI :** Dans les tableaux ci-dessous, toutes les sections marquées **(0 jeton)** fonctionnent immédiatement sans clé OpenAI ; les sections Pilotage, Exploration à la demande, Commerce/Flotte et Vision OpenAI nécessitent une clé API OpenAI.

Voici un tour d'horizon des phrases naturelles que vous pouvez dire au quotidien — parlez librement, Oscar comprend vos variantes !

### 🛸 Pilotage, Navigation & Combat (Vaisseau & VRS)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors le train d'atterrissage »* / *« Rentre le train »* | Actionne le train d'atterrissage (avec protection anti-toggle). |
| *« Affiche les orbites »* / *« Enlève les orbites »* | Affiche ou masque les lignes d'orbite. |
| *« Allume les phares »* / *« Active la vision nocturne »* | Pilote l'éclairage et la vision nocturne selon le véhicule actif (vaisseau ou VRS). |
| *« Ouvre la carte galactique »* / *« Affiche la carte système »* | Ouvre ou ferme les cartes (compatible Vaisseau, VRS et À pied). |
| *« Sélectionne la prochaine destination de l'itinéraire »* | Verrouille le prochain saut (et recharge automatiquement `NavRoute.json` via la Carte Galactique si Odyssey l'a oubliée). |
| *« Active le mode analyse »* / *« Passe en mode combat »* | Bascule l'ATH du cockpit ou du VRS. |
| *« Passe en mode furtif »* / *« Désactive le mode furtif »* | **Sécurité 2 temps** à l'activation (*« Confirme »* / *« Annule »*), puis **coupure immédiate sans attente** à la désactivation ! |
| *« Éjecte un dissipateur thermique »* / *« Lance les paillettes »* | Déclenche vos contre-mesures instantanément. |
| *« Charge une cellule d'énergie »* | Déclenche une cellule de bouclier en vaisseau (et automatiquement une batterie de combinaison à pied). |
| *« Menace principale »* / *« Sous-système suivant »* / *« Chasseur attaque ma cible »* | Pilote le ciblage et les ordres de chasseur embarqué. |
| *« Rappelle le vaisseau »* / *« Active la tourelle »* / *« Enlève le frein de stationnement »* | Pilote votre VRS sur la surface. |

### 🗺️ Antisèche vocale & Fiches HUD en vol (0 jeton — Nouveau v19.0)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« C'est quelle touche le boost ? »* / *« Où sont les paillettes ? »* | Vous donne immédiatement à la voix **le nom humain de votre bouton HOTAS** (ex. *« Boost propulseurs : c'est Gaz Pouce »*) et l'affiche sur le HUD. |
| *« Comment j'envoie un dissipateur thermique ? »* / *« Quelle touche pour la caméra ? »* | Même résultat en formulation naturelle, adapté à votre mode courant (*Vaisseau*, *VRS*, *À pied*). |
| *« Affiche mes touches »* / *« Affiche mes commandes »* | Ouvre la **fiche complète du mode courant** dans le HUD élargi Mode B (sans voler le focus), avec bandeau rappel de votre touche **SHIFT**. |
| *« Affiche mes touches caméra »* / *« Mes commandes VRS »* / *« Mes touches à pied »* | Affiche directement la fiche du mode demandé. |
| *« Ferme l'antisèche »* / *« Ferme les commandes »* | Referme instantanément le HUD Mode B (se ferme aussi automatiquement après 40 s). |

### 🔭 Exploration, FSS & Exobiologie
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Affiche le FSS »* / *« Quitte le FSS »* / *« Quitte le DSS »* | Ouvre ou ferme vos scanners d'exploration. |
| *« Face arrière de la planète »* / *« Face avant de la planète »* | Bascule la vue DSS pour vérifier votre couverture de sondes. |
| *« Est-ce que tu vois des planètes intéressantes dans ce système ? »* | Analyse votre scan FSS, liste les cibles rentables (DSS, exobio avec fourchette réaliste, matériaux rares, anneaux) à la voix et sur le HUD. |
| *« Où trouver du Sélénium dans ce système ? »* | Filtre le système sur le matériau brut demandé avec pourcentage et distance en secondes-lumière. |
| *« Quel est le montant de mon portefeuille d'exploration ? »* | Donne le total non vendu à bord : Cartographie, Exobiologie (espèces prêtes, prélèvements en cours, bonus ×5) et bons Codex. |

### 🥾 Mode À pied (Odyssey)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors l'outil de la combinaison »* / *« Sors l'énergiseur »* / *« Analyseur de profil »* | Équipe l'outil demandé (et vous prévient s'il est déjà en main, sans le ranger). |
| *« Prends l'outil suivant »* / *« Change le mode de l'outil »* | Passe à l'outil suivant (jamais d'arme) ou bascule le mode de l'outil actif. |
| *« Sors l'arme principale »* / *« Arme secondaire »* / *« Recharge l'arme »* | Pilote vos armes séparément des outils. |
| *« Range l'outil »* / *« Range l'arme »* | Rengaine uniquement si vous tenez bien le type correspondant en main *(refuse de ranger votre arme si vous dites « Range l'outil » et inversement !)*. |
| *« Allume la torche »* / *« Éteins la torche »* / *« Active le bouclier »* / *« Soigne-moi »* | Pilote lampe torche (avec anti-toggle `Status.json`), bouclier personnel et Medkit. |
| *« Affiche la roue d'inventaire »* / *« Roue d'émoticônes »* / *« Menu Insight »* | Ouvre la roue demandée en refermant proprement la précédente s'il y en avait une d'ouverte. |

### 👁️ Vision, Caméra & Mode Photo
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Regarde, on arrive dans combien de temps ? »* | Lit le chrono, la vitesse et la distance sur votre ATH cockpit. |
| *« Regarde, c'est quoi cette plante ? »* / *« C'est quoi cette nébuleuse rouge ? »* | Identifie l'espèce ou la nébuleuse en croisant avec votre position et votre Codex personnel (`NOUVEAU` vs `DÉJÀ RENCONTRÉ`). |
| *« Active la caméra »* / *« Quitte la caméra »* / *« Masque l'ATH »* | Pilote la caméra externe et son interface. |
| *« Prends une photo »* | *(0 jeton)* Masque le HUD Oscar + l'ATH caméra libre via DirectInput natif, enregistre un PNG pleine résolution et rétablit l'affichage. |

### 🛠️ Ingénierie, Stocks & Services de stations — INARA Local *(Nouveau v19.2)*
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Combien j'ai de graphène et d'arsenic ? »* / *« Combien de schémas de combinaison ? »* | Lit vos stocks exacts en temps réel (matériaux vaisseau + casier Odyssey `ShipLocker.json`) et affiche le détail sur le HUD. |
| *« Qu'est-ce qu'il me manque pour un FSD grade 5 ? »* / *« … pour la vision nocturne ? »* | Croise la recette officielle avec vos stocks réels et liste exactement les composants manquants. |
| *« Où j'en suis avec les ingénieurs ? »* / *« Comment débloquer le professeur Palin ? »* | Consulte votre progression (`EngineerProgress`) et la base locale des 32 ingénieurs (système, base, spécialités, prérequis de déblocage). |
| *« Trouve-moi un courtier de matériaux bruts »* / *« Où est le facteur interstellaire le plus proche ? »* | Interroge Spansh avec filtre PAD + économie, affiche la station sur le HUD et copie le système dans votre presse-papiers. |

### 💰 Commerce, Équipement, Flotte & Télémétrie
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Où vendre mon Platine au meilleur prix à 100 années-lumière ? »* | Trouve la meilleure station compatible avec la taille de PAD de votre vaisseau et copie son système dans le presse-papiers. |
| *« Où acheter un Frame Shift Drive 5A au plus près ? »* | Recherche le module sur Spansh (relance sans limite de distance si rien à proximité). |
| *« Quelle est la distance entre ici et Sol ? »* | Calcule la distance 3D exacte et le nombre de sauts estimés. |
| *« Où est garé mon Anaconda ? »* / *« Quelle est la soute de mon Type-8 ? »* | Consulte votre flotte et les fiches mémorisées de vos vaisseaux. |
| *« Combien il me reste de carburant ? »* / *« Quelle est la place libre en soute ? »* | Lit votre télémétrie temps réel (`Status.json` / `Cargo.json`). |

### 🖥️ HUD, Chat & Carte Galactique (0 jeton)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Affiche le HUD »* / *« Enlève le HUD »* | Affiche ou masque le panneau holographique d'Oscar (sans toucher à l'ATH du jeu). |
| *« Débloque le HUD »* / *« Verrouille le HUD »* | Permet de glisser le HUD à la souris sur un seul écran puis de le reverrouiller. |
| *« Mode dictée »* → *(vos phrases)* → *« Envoi »* | Dicte et envoie directement un message dans le chat en jeu ou sur Discord. |
| *« Mode épellation »* → *« S - O - L »* → *« Valider »* | Tape lettre par lettre un nom de système complexe dans la Carte Galactique. |

---

## 2.3 Parler à Oscar : PTT HOTAS, Mains Libres & interruption vocale

> 🟢 **Sans clé OpenAI :** Le PTT HOTAS natif DirectInput 8, le mode Mains libres, la reconnaissance vocale Faster-Whisper, la voix neurale Edge-TTS et le Barge-in fonctionnent à **100 % sans clé OpenAI**.

* **Push-To-Talk HOTAS & Manette Xbox natif (recommandé en vol et à pied) :**
  * **Bouton Principal + Bouton Alternatif (v19.2) :** configurez un bouton sur votre HOTAS (ex. `T16000M:Joy_3` en vaisseau) **et** un second bouton alternatif sur votre **manette Xbox** (ex. `GamePad:GamePad_LBumper` pour le mode À pied), utilisables indifféremment à tout moment !
  * **Mode Maintien :** maintenez votre bouton HOTAS / Manette (ou le raccourci clavier de secours `Ctrl + Maj + F9`), parlez naturellement, puis relâchez.
  * **Mode Bascule :** un appui ouvre le micro, un deuxième appui le ferme (sécurité anti-oubli automatique à 25 s).
* **Mode Mains Libres (optionnel, mode double, sans mot de fin « Terminé » !) :**  
  Une fois activé dans le **Paramétreur → Onglet 3**, vous pouvez parler sans toucher aucun bouton, de **deux façons au choix** :
  1. **En 2 temps :** dites **`« Oscar »`** seul → Oscar répond **`« Oui Commandant ? »`** et ouvre une fenêtre d'écoute de **10 secondes** → formulez votre ordre naturellement (plus besoin de dire « Terminé » ! Une fois l'ordre exécuté, il repasse immédiatement en veille).
  2. **En 1 temps :** dites directement **`« Oscar, sors le train d'atterrissage »`** d'une seule traite → exécution immédiate !
  > 💡 *Conseil escadrille :* laissez le mode Mains libres décoché si vous êtes souvent en discussion tierce en jeu (Discord par exemple) pour éviter tout déclenchement intempestif.
* **Interruption instantanée (*Barge-in* < 30–50 ms) :** pressez votre bouton PTT pendant qu'Oscar parle pour lui couper net la parole et enchaîner sur un nouvel ordre.
* **Synthèse vocale au choix — Edge-TTS Cloud ou Piper TTS Local (v19.2) :** choisissez librement dans l'Onglet 2 entre la voix neurale **Microsoft Edge-TTS** (Cloud, très naturelle, cache + pipelining multi-phrases) et **Piper TTS 100 % local** (hors-ligne, `< 150 ms`, `0 VRAM`, processus résident pré-chauffé, bascule retour instantanée vers Edge-TTS). Les deux moteurs utilisent la lecture Windows **WinMM MCI `mpegvideo`**, qui suit dynamiquement vos casques sans fil ou VR Meta Quest 3.

## 2.4 Parler naturellement & Sécurité renforcée (Confirmation 2 temps, Contexte, Focus)

> 🔑 **Clé OpenAI requise :** Le pilotage vocal en langage naturel (qui déclenche ces 4 verrous de sécurité) nécessite une clé API OpenAI.

La v19.0 introduit **quatre verrous de sécurité indépendants** qui protègent votre vaisseau et votre PC :

1. **Confirmation vocale en 2 temps pour les commandes Critiques (0 jeton) :**  
   Pour toute commande marquée **`🔒 Critique`** (par défaut **`Passer Mode Furtif`** et **`Larguer Cargaison`**, personnalisable dans l'Atelier Commandes), Oscar **n'exécute jamais la touche au premier tour**, même si vous avez prononcé les mots-clés !
   * Oscar affiche `⚠ CONFIRMER ? ...` et demande : *« Attention Commandant : confirmez-vous Larguer Cargaison ? Dites confirme ou annule. »*
   * Vous avez **15 secondes** pour répondre **`Oui` / `Confirme` / `Vas-y` / `Affirmatif`** (exécution immédiate) ou **`Non` / `Annule` / `Stop`** (annulation immédiate). Toute autre phrase ou le dépassement des 15 s annule automatiquement la commande.
   * *Note pratique :* **`Désactiver Mode Furtif`** n'est volontairement **pas** bloqué par confirmation afin que vous puissiez couper une surchauffe en urgence !
2. **Garde-fou « Elite Dangerous au premier plan » :**  
   Avant d'envoyer une touche DirectInput de pilotage, IA_Elite vérifie que `EliteDangerous64.exe` est bien la fenêtre active. Si vous avez fait `Alt-Tab` vers Discord ou un navigateur, aucune touche parasite n'est envoyée et Oscar vous prévient vocalement.
3. **Protection stricte de contexte (Vaisseau / VRS / À pied) :**  
   En jeu actif, IA_Elite lit votre mode réel dans `Status.json` : impossible d'exécuter une commande réservée au Vaisseau (ex. *Mode Furtif* ou *Assistance de vol*) pendant que vous conduisez votre VRS ou marchez à pied.
4. **Anti-toggle généralisé & Familles de verbes synonymes :**  
   Oscar reconnaît vos formulations naturelles (*Active / Ouvre / Allume / Sors / Rentre / Coupe…*), distingue strictement une question d'un ordre physique, et vérifie `Status.json` pour ne jamais éteindre des phares déjà allumés ou rentrer un train déjà rentré.

## 2.5 HUD Overlay transparent & Déplacement mono-écran

> 🟢 **Sans clé OpenAI :** Fonctionne à **100 % sans clé OpenAI** (0 jeton).

Le HUD d'Oscar est une petite fenêtre holographique transparente (`25 car. × 10 lignes`) toujours au-dessus d'Elite Dangerous **sans jamais bloquer vos clics ni voler le focus**.

* **Afficher / Masquer (0 jeton) :** *« Affiche / Active le HUD »* et *« Enlève / Efface / Ferme le HUD »*.
* **Séparation stricte `HUD` vs `ATH` :** **`HUD`** pilote le panneau d'Oscar ; **`ATH`** pilote l'interface native d'Elite Dangerous (*Activer / Désactiver ATH* en Caméra Libre).
* **Voyant micro :** **vert** au repos, **rouge** quand Oscar écoute.
* **Déplacement facile sur écran unique (Nouveau v19.0) :**
  1. Dites simplement **`« Débloque le HUD »`** (ou *« Déverrouille / Déplace le HUD »*) : le panneau devient provisoirement déplaçable à la souris.
  2. Faites-le glisser exactement où vous voulez sur l'écran (chaque vue — `cockpit`, `carte_systeme`, `carte_galactique`, `a_pied` — sauvegarde sa propre position).
  3. Faites un **clic droit** sur le HUD ou dites **`« Verrouille le HUD »`** : il redevient transparent aux clics et **rend automatiquement le focus à Elite Dangerous** !

## 2.6 Antisèche vocale & HUD Mode B en vol (0 jeton)

> 🟢 **Sans clé OpenAI :** Fonctionne à **100 % sans clé OpenAI** (0 jeton) — les questions vocales *« C'est quelle touche… ? »* et la fiche complète *« Affiche mes touches »* tournent intégralement en local.

Vous ne savez plus quel bouton de votre HOTAS déclenche le boost, les paillettes ou la caméra ? **Plus besoin de mettre le jeu en pause ni d'ouvrir les options d'Elite !**

* **Antisèche vocale ciblée (0 jeton) :**  
  Demandez simplement *« C'est quelle touche le boost ? »*, *« Où sont les paillettes ? »*, *« Comment j'envoie un dissipateur thermique ? »* ou *« Quelle touche pour la caméra ? »*.
  * Oscar lit en direct votre `.binds` actif et vos noms personnalisés (`hotas_labels.json`) et répond avec **vos propres mots** (*« En mode Vaisseau, Dissipateur thermique : c'est Shift plus Throttle bouton 14 »*).
  * La réponse s'affiche aussi brièvement sur le HUD compact.
* **HUD Antisèche élargi — Mode B (0 jeton) :**  
  Dites **`« Affiche mes touches »`** (pour le mode courant) ou précisez le mode : **`« Affiche mes touches Vaisseau / VRS / À pied / Caméra / Général »**.
  * Une grande fiche structurée sur 2 ou 3 colonnes s'affiche au centre de l'écran **sans voler le focus** (vous continuez à piloter normalement au HOTAS !).
  * Un **bandeau ambre** en haut rappelle automatiquement la ou les touches **SHIFT / Modificateur** utilisées dans ce mode (ex. `★ Touche SHIFT / Modificateur : SHIFT (Throttle bouton 3)`).
  * Code couleur lisible en un clin d'œil : **Bleu** = bouton direct HOTAS, **Jaune/Ambre** = combo `SHIFT + bouton`, **Rouge** = `COM IA` (micro) ou commande critique.
  * Dites **`« Ferme l'antisèche »`** (ou *« Ferme les commandes »*) pour la masquer — sinon elle disparaît automatiquement au bout de 40 secondes.

![HUD Antisèche élargi Mode B en vol avec bandeau SHIFT](Screenshot/HUD_Antiseche_ModeB_v19.png)

## 2.7 Exploration, Analyse FSS, Portefeuille & Navigation proactive

> 🟡 **Sans clé OpenAI :** La **Navigation proactive** (arrivée nouveau système, 1re découverte / EDSM, bilan Honk, accueil système maison) fonctionne à **100 % sans clé**. En revanche, les questions vocales à la demande (*Analyse FSS*, *Portefeuille d'exploration*, *Rattrapage d'itinéraire*) nécessitent une **clé OpenAI**.

* **Navigation proactive (0 jeton) :**
  * Accueil spontané au retour dans votre système maison ; silence radio sur les systèmes que vous avez déjà visités.
  * Annonce à l'arrivée dans un nouveau système (première découverte confirmée ou déjà cartographié) et bilan au Honk (nombre de corps et intérêt d'un scan FSS).
* **Analyse FSS après scan (mémoire multi-sessions étendue) :** retrouve vos planètes scannées même après plusieurs redémarrages du jeu (40+ journaux), les présente par pertinence puis par **distance croissante en secondes-lumière** (noms courts en **MAJUSCULES** comme dans le panneau Navigation), avec estimations réalistes Vista Genomics et matériaux rares :
  ```text
  FSS: 19 plan. | Acq 76k
  EXOBIO (x5):
  P.B 1 5476SL 3b ~1,8-5,7M
  MAT. RARES:
  P.B 1 A Sel. 4.1% 5476SL
  ```
* **Encyclopédie Exobiologie locale (Codex intégré) :** posez directement vos questions sur n'importe quel genre ou espèce (*« Quelle est la distance de scan des Fonticulua ? »* → **500 mètres**, *« Combien vaut un Stratum Tectonicas ? »* → **19 M Cr / 95 M Cr en 1re empreinte**, *« Où pousse le Tussock ? »*) — Oscar consulte son Codex local instantanément sans deviner !
* **Portefeuille d'exploration non vendu :** suit en direct Cartographie, Exobiologie (espèces prêtes, prélèvements en cours `1/3`–`2/3`, bonus ×5 vérifié planète par planète) et bons Codex.
* **Rattrapage d'itinéraire (`NavRoute.json`) :** si Odyssey a oublié votre route après un débarquement, Oscar fait automatiquement un aller-retour éclair sur la Carte Galactique pour reverrouiller votre saut.

## 2.8 Mode À pied (Odyssey) : Outils, Armes, Roues radiales & Alertes survie

> 🟡 **Sans clé OpenAI :** Toutes les **alertes vitales autonomes** (Oxygène ≤ 30 % / ≤ 15 %, Santé ≤ 40 %, boucliers, surchauffe, interdiction…) fonctionnent à **100 % sans clé**. Le pilotage vocal des outils, armes et roues radiales nécessite une **clé OpenAI**.

* **Outils vs Armes sans confusion :** les 3 outils (*Outil de combinaison*, *Énergiseur*, *Analyseur de profil*) et les armes sont strictement séparés. Redemander un outil déjà en main ne le range pas ; *« Prends l'outil suivant »* boucle uniquement sur vos 3 outils ; *« Range l'outil »* ne range jamais une arme tenue en main (et *« Range l'arme »* ne range jamais un outil) !
* **Lampe torche anti-toggle :** demander deux fois *« Allume la torche »* ne l'éteint pas.
* **Cellule d'énergie intelligente :** batterie de combinaison à pied ↔ cellule de bouclier en vaisseau.
* **3 roues radiales sans conflit :** passer de la *Roue d'inventaire* à la *Roue d'émoticônes* ou au *Menu Insight* (appui long calibré automatiquement à 550 ms) referme proprement la roue active avant d'ouvrir la suivante.
* **Alertes vocales autonomes (0 jeton) :**
  * **En vol :** Boucliers tombés, Surchauffe, Carburant bas, Interdiction, Combat, Dégâts coque, Module < 50 %.
  * **À pied :** **Oxygène bas (`≤ 30 %`)**, **Oxygène critique (`≤ 15 %`)** et **Santé basse (`≤ 40 %`)**.

## 2.9 Vision ("Regarde") & Mode Photo ("Prends une photo")

> 🟡 **Sans clé OpenAI :** Le **Mode Photo** (*« Prends une photo »*) fonctionne à **100 % sans clé**. Pour la **Vision IA** (*« Regarde… »*), le moteur OpenAI nécessite une clé ; seul le mode optionnel **Ollama local** fonctionne sans clé OpenAI (restitution directe de l'analyse visuelle locale).

* **Vision à la demande :** commencez par **`Regarde`** (ou *« Analyse mon écran »*). Capture **uniquement la fenêtre d'Elite Dangerous**.
  * En **cockpit ultrawide**, recadrage automatique sur la zone centrale 16:9 pour lire finement les instruments.
  * En **exobiologie / géologie**, croisement avec le scan planétaire et votre Codex personnel (`NOUVEAU` vs `DÉJÀ RENCONTRÉ`), sans biais de confirmation.
  * En **astronomie**, croisement couleur/forme avec les nébuleuses proches de votre position.
* **Mode Photo (0 jeton OpenAI) :** dites *« Prends une photo »* → Oscar masque son HUD, bascule automatiquement l'ATH Caméra Libre via DirectInput natif (`FreeCamToggleHUD`), attend la disparition du bandeau (`3,5 s`), sauvegarde un PNG pleine résolution dans votre dossier Images Elite Dangerous, puis rétablit l'affichage.

## 2.10 Commerce, Équipement (Spansh), Distances (EDSM), Flotte & Télémétrie

> 🔑 **Clé OpenAI requise :** Ces requêtes vocales utilisent le *Function Calling* OpenAI pour comprendre votre question et appeler Spansh, EDSM ou vos journaux locaux.

* **Assistant INARA Local — Ingénierie, Stocks & Services de stations *(Nouveau v19.2, zéro clé API Inara)* :**
  * **Stocks vaisseau & casier Odyssey :** reconstruit vos quantités réelles de matériaux Bruts / Manufacturés / Encodés (`Materials` + deltas temps réel `MaterialCollected`, `MaterialTrade`, `EngineerCraft`, `Synthesis`) ainsi que vos biens, composants et données Odyssey (`ShipLocker.json`), votre combinaison/armes actives (`SuitLoadout`) et vos modules stockés (`StoredModules`).
  * **Progression des 32 ingénieurs :** lit `EngineerProgress` (débloqués, invités, connus, grade 1–5) et s'appuie sur la base locale `data/ingenieurs_ed.json` (Bulle, Colonia, Odyssey : systèmes, bases, spécialités et étapes de déblocage).
  * **Vérification de recettes :** compare vos stocks réels aux ingrédients requis pour les améliorations vaisseau (G1–G5 + effets expérimentaux) et Odyssey (combinaisons/armes G2–G5, vision nocturne, sac à dos, bruit réduit…) et annonce uniquement ce qu'il vous manque.
  * **Services de stations Spansh :** localise le **Courtier de matériaux** (Bruts, Encodés ou Manufacturés), **Courtier Tech** (Guardian / Humain), **Facteur Interstellaire**, **Vista Genomics**, **Universal Cartographics**, **Pioneer Supplies**, **Barman** ou **Marché Noir** le plus proche compatible avec votre taille de PAD et copie automatiquement le système dans le presse-papiers.
* **Commerce & Équipement (Spansh) :** filtre selon la taille de PAD de votre vaisseau, élargit sans limite de distance si rien à proximité, affiche sur le HUD et **copie le système cible dans le presse-papiers**.
* **Distances 3D & Systèmes proches (EDSM) :** distance exacte et nombre de sauts estimés selon la portée de votre vaisseau actif.
* **Flotte & Configuration des vaisseaux :**
  > 💡 **Comment Oscar connaît votre flotte :**
  > 1. Ouvrez **au moins une fois le Chantier Naval** (*Shipyard*) d'une station en jeu pour qu'Elite écrive la liste complète de vos vaisseaux stockés.
  > 2. Montez **au moins une fois à bord** de chaque vaisseau pour qu'Oscar mémorise ses modules, sa portée et sa soute dans `data/flotte_cmdr.json`.

## 2.11 Modes Texte gratuits (0 jeton) : Dictée & Épellation

> 🟢 **Sans clé OpenAI :** Fonctionnent à **100 % sans clé OpenAI** (0 jeton), y compris les déclencheurs vocaux *« Mode dictée »* et *« Mode épellation »* traités localement.

### Mode Dictée — idéal pour le chat en jeu et Discord
1. Ouvrez le chat et placez le curseur dans la zone de saisie.
2. Dites *« Mode dictée »*, dictez votre message par phrases (affiché en direct sur le HUD), puis dites **« Envoi »** (ou *« Valider »*).
3. *Commandes utiles :* **« Paragraphe suivant / À la ligne »**, **« Corriger »**, **« Effacer »**, **« Stop / Annuler »**. Votre presse-papiers Windows est préservé.

### Mode Épellation — pour la recherche dans la Carte Galactique
1. Cliquez dans la barre de recherche de la Carte Galactique et dites *« Mode épellation »*.
2. Épelez normalement (*« S - O - L »*, *« A - B - C - tiret - 4 »*) ou à l'aide de l'alphabet phonétique (*Alpha*, *Bravo*, *Anatole*…).
   > 💡 **Astuce Mains Libres :** utilisez **« Olivier »** (ou *Octave* / *Odile*) pour la lettre **O** plutôt que *Oscar*.
3. *Commandes utiles :* **« Tiret »** (`-`), **« Espace »**, **« Point »**, **« Corriger »**, **« Effacer »**, **« Valider / Envoi »**, **« Stop »**.

---

# Chapitre 3 — L'Atelier Commandes & Binds + Fiches Mémo (Guide complet)

> 🟢 **Sans clé OpenAI :** L'intégralité de l'Atelier Commandes & Binds, du Nommage HOTAS et de la génération des Fiches Mémo PNG / HTML fonctionne à **100 % sans clé OpenAI** (0 €).

C'est la grande nouveauté de la **v19.0** : l'**Atelier Commandes & Binds** vous offre une interface moderne, plus claire et plus rapide que le menu des commandes d'Elite Dangerous lui-même — en unifiant **vos boutons HOTAS (`<Primary>`)**, **les raccourcis vocaux d'IA_Elite (`<Secondary>`)**, **la détection des conflits** et **l'édition de vos Fiches Mémo** !

Vous pouvez l'ouvrir à tout moment depuis :
* le **Lanceur global** → **`⌨ Atelier Commandes & Binds (HOTAS / Voix)`**,
* le **Paramétreur → Onglet 9** → **`⌨ Ouvrir l'Atelier Commandes & Binds`**,
* ou l'**Assistant de première configuration (Étape 2)**.

## 3.1 Le principe en 30 secondes : Primary (vos mains) vs Secondary (Oscar)

Dans Elite Dangerous, chaque commande possède **deux colonnes** dans votre fichier `.binds` :

| Colonne XML | À qui est-elle réservée ? | Exemples |
| :--- | :--- | :--- |
| **`<Primary>` (HOTAS / Joueur)** | **Vos mains** (joystick, throttle, manette, ou clavier principal) | `Manche - Gâchette Tir`, `SHIFT + Throttle bouton 14`, `GAZ - Pouce` |
| **`<Secondary>` (IA_Elite / Voix)** | **Votre copilote IA** (raccourcis clavier discrets envoyés en DirectInput) | `L` (Train), `F12` (Phares), `Ctrl G + V` (Torche), `Maj G + R` (Rappeler vaisseau) |

Grâce à cette séparation :
* **Vos contrôles HOTAS et votre copilote fonctionnent main dans la main** sans jamais se marcher dessus.
* IA_Elite sait exactement **quel bouton HOTAS** vous utilisez (pour l'Antisèche vocale, le HUD Mode B et vos Fiches Mémo) et **quelle touche clavier** envoyer quand vous donnez un ordre à la voix.
* **Gestion multi-profils native :** si vous utilisez 1 seul `.binds` ou 2 à 4 `.binds` différents dans Elite (par exemple un profil HOTAS en Vaisseau et un profil Clavier/Souris à pied), l'Atelier lit automatiquement `StartPreset.4.start` et enregistre chaque modification dans le bon fichier !

> 💡 **Bon à savoir — Axes analogiques continus :** L'Atelier gère toutes les commandes discrètes (boutons, chapeaux POV, combos `SHIFT`, touches clavier et ordres vocaux). Les **vrais axes analogiques continus** (*tangage, roulis, lacet, gaz, propulseurs analogiques, zones mortes et inversions*) restent à calibrer directement dans le menu **Options → Commandes** d'Elite Dangerous.

## 3.2 Explorer l'interface : les 5 modes, 2 sous-onglets & 5 filtres

![Atelier Commandes & Binds — Vue Primary (HOTAS / Joueur)](Screenshot/Atelier_Primary_v19.png)

L'Atelier est structuré pour que vous trouviez n'importe quelle commande parmi les **180 balises Elite Dangerous 4.2** en moins de 3 secondes :

1. **En-tête d'état :** affiche le(s) fichier(s) `.binds` actif(s) détecté(s) et leur statut de protection :
   * **`Géré IA_Elite ✓ (.bak + màj directe)`** : votre profil `_IA_Elite` est déjà actif ; les modifications créent un backup horodaté puis mettent à jour directement.
   * **`Original protégé (copie _IA_Elite créée à l'enregistrement)`** : votre profil d'origine ne sera jamais touché.
2. **Les 5 onglets de mode :** **`Général`**, **`Vaisseau`**, **`VRS`**, **`À pied`** et **`📷 Caméra`** *(qui regroupe toutes les commandes caméra et photo au même endroit, tout en enregistrant automatiquement chaque commande dans son bon preset Elite)*.
   * Un triangle **`⚠`** apparaît directement sur le titre d'un onglet dès qu'un conflit (clavier, vocal ou `⚠ PTT`) y est présent.
3. **Les 2 sous-onglets dans chaque mode :**
   * **`🎮 Commandes <Primary> (HOTAS / Joueur)`** : vos boutons physiques, noms personnalisés, combos `SHIFT + bouton` et modes d'appui (*Impulsion / Bascule / Maintenu*).
   * **`🎙️ Commandes <Secondary> (IA_Elite / Voix)`** : les raccourcis clavier pilotés par Oscar, les ordres vocaux associés et les verrous **`🔒 Critique`**.
4. **La recherche instantanée & les 5 filtres :**
   * **`Toutes`** : l'ensemble des commandes du mode affiché.
   * **`Assignées`** : uniquement les commandes déjà configurées.
   * **`Non assignées`** : les commandes libres.
   * **`Touches manquantes`** : isole immédiatement les ordres vocaux actifs qui n'ont pas encore de touche `<Secondary>` dans vos `.binds` !
   * **`⚠ Conflits`** : isole uniquement les lignes en conflit (collision de touche, conflit vocal ou bouton partagé **`⚠ PTT`** avec votre micro).

![Atelier Commandes & Binds — Vue Secondary (IA_Elite / Voix)](Screenshot/Atelier_Secondary_v19.png)

## 3.3 Nommer vos périphériques & boutons HOTAS en langage humain

Par défaut, Elite Dangerous stocke des codes techniques peu parlants comme `T16000MTHROTTLE:Joy_3` ou `T16000M:Joy_POV1Up`.

Cliquez sur le bouton orange **`🎮 Nommer périphériques & boutons HOTAS`** en haut à droite de l'Atelier :

![Fenêtre de nommage humain des périphériques et boutons HOTAS](Screenshot/Atelier_Nommage_HOTAS_v19.png)

1. **Renommez vos périphériques** à gauche (ex. `T16000M` → **`Manche`**, `T16000MTHROTTLE` → **`Throttle`**, `GamePad` → **`Manette Xbox`**).
2. **Nommez vos boutons et axes en direct :** appuyez sur n'importe quel bouton de votre HOTAS, de votre **manette Xbox (XInput : A/B/X/Y, LB/RB, croix D-Pad, gâchettes LT/RT)** ou poussez une palette / un **axe en butée (`Pos_Joy_*` / `Neg_Joy_*`)**, donnez-lui un nom clair (ex. `GAZ - Pouce`, `SHIFT`, `Manette LB`, `GAZ axe RZ +`), puis validez !
3. **Effet immédiat partout dans IA_Elite :**
   * Dans l'Atelier Commandes (colonne *Nom personnalisé*),
   * Dans l'**Antisèche vocale** (*« Boost propulseurs : c'est Gaz Pouce »* — avec correction automatique de prononciation pour que `GAZ` se prononce bien *« Gaz »* et non *« G A Z »*),
   * Dans le **HUD Mode B** (y compris le bandeau rappel **SHIFT**),
   * Dans vos **Fiches Mémo PNG et HTML** !

> 💡 **Astuce rapide :** pas besoin de tout nommer ! Tout bouton non renommé garde automatiquement un nom français propre généré depuis votre matériel (ex. `Throttle bouton 14`, `Manche chapeau droit`).

## 3.4 Modifier une touche joueur (`<Primary>`) & gérer les modes Toggle / Hold

Dans le sous-onglet **`🎮 Commandes <Primary> (HOTAS / Joueur)`**, **double-cliquez** sur n'importe quelle ligne pour ouvrir la fenêtre de capture en direct (fonctionne exactement comme dans Elite Dangerous, en plus clair !) :

![Pop-up de capture en direct d'une commande Primary HOTAS](Screenshot/Atelier_Capture_Primary_v19.png)

1. **Capture directe HOTAS, Manette Xbox, axes en butée ou clavier :**
   * La fenêtre écoute immédiatement vos contrôleurs **DirectInput 8** (dont les axes analogiques poussés en butée `Pos_Joy_*` / `Neg_Joy_*`), votre **manette Xbox via XInput** (`GamePad_FaceDown`, `GamePad_LBumper`, `Pos_GamePad_LTrigger`…) et votre clavier.
   * **Appuyez sur 1 bouton** (ex. `Joy_4`) ou **maintenez votre touche SHIFT + appuyez sur un 2e bouton** (combo 2 boutons) : l'Atelier détecte automatiquement le modificateur et le bouton principal !
   * Le bouton **`Effacer`** permet de libérer la commande.
2. **Détection intelligente des conflits (contexte + PTT Principal & Alternatif) :**
   * L'Atelier vérifie en direct si le bouton choisi est déjà utilisé par une **autre commande du même contexte actif** *(par exemple, réutiliser le même bouton entre le mode Vol et la Caméra Libre ou l'ACS n'est PAS signalé comme conflit)* **et** s'il entre en conflit avec votre bouton **PTT Principal ou Alternatif** (alerte `⚠ PTT`, même avant l'enregistrement du Paramétreur !).
   * S'il y a un vrai conflit, une alerte précise vous montre la commande concernée avant de valider.
3. **Choix du comportement (pour les commandes qui le supportent dans Elite) :**
   * **`Bascule (Toggle)`** : un appui active, un deuxième appui désactive.
   * **`Maintenu (Hold) ou Interrupteur ON/OFF`** : la fonction reste active tant que le bouton ou le levier physique (ex. HOTAS Warthog / X56) est maintenu enfoncé (`<ToggleOn Value="0" />`). IA_Elite sait également piloter nativement ces commandes en mode Hold !

## 3.5 Configurer la voix & les raccourcis IA (`<Secondary>`)

Dans le sous-onglet **`🎙️ Commandes <Secondary> (IA_Elite / Voix)`**, **double-cliquez** sur une commande pour régler à la fois son raccourci clavier et sa commande vocale :

![Pop-up d'édition d'une commande Secondary et de son ordre vocal](Screenshot/Atelier_Edit_Secondary_v19.png)

1. **Raccourci clavier `<Secondary>` :**
   * Cliquez sur **`Capturer touche...`** et pressez la combinaison souhaitée (clavier AZERTY géré nativement par Windows, sans touche fantôme).
   * Ou cliquez simplement sur **`⚡ Suggérer`** : l'Atelier vous propose instantanément la prochaine touche libre **sans collision**, en respectant une convention claire par mode :
     * **Vaisseau** : touche simple (ex. `L`, `J`, `P`),
     * **VRS** : `Maj G + touche`,
     * **À pied** : `Ctrl G + touche`,
     * **Général / ACS / DSS** : `Ctrl G + Maj G + touche` ou touche de fonction (`F1`–`F12`).
     *(La touche `Alt` n'est jamais suggérée automatiquement pour éviter les menus Windows et `Alt+Tab`.)*
2. **Ordre vocal associé (IA_Elite) :**
   * **Commande à 2 états (bascule ON / OFF)** *(ex. Train d'atterrissage, Phares, Vision nocturne)* : deux champs distincts **Activation** (*« Sortir Train Atterrissage »*) et **Désactivation** (*« Rentrer Train Atterrissage »*), reliés automatiquement à la protection anti-toggle `Status.json`.
   * **Commande à action unique (impulsion)** *(ex. Dissipateur thermique, Paillettes, Quitter DSS)* : un champ **Ordre principal** et un champ optionnel **Synonyme vocal** (ex. *« Lancer Paillettes »* + *« Éjecter Paillettes »*).
   * **Détection en direct des conflits vocaux :** si votre formulation est identique ou trop proche d'un autre ordre du même mode (ou de `Général`), l'Atelier vous avertit immédiatement avant validation *(tout en ignorant intelligemment les séries numérotées légitimes comme Cible Ailier 1/2/3 ou Vue caméra 1..9)*.
3. **Verrou de sécurité **`🔒 Commande critique`** :**
   * Cochez cette case (ou cliquez sur **`🔒 Critique / Standard`** dans la barre de l'Atelier) pour protéger n'importe quelle commande par la **confirmation vocale obligatoire en 2 temps** (*« Confirme »* / *« Annule »*).

## 3.6 Compléter automatiquement les touches manquantes & résoudre les conflits

En haut à droite de l'Atelier, deux boutons résument instantanément la santé de votre configuration :

* **`⚡ Compléter touches (N)`** : affiche le nombre de commandes vocales actives qui n'ont pas encore de raccourci clavier `<Secondary>` dans vos `.binds`. Un clic dessus attribue automatiquement toutes les touches manquantes en respectant les conventions par mode et **avec zéro collision** !
* **`⚠ Conflits (N)`** : passe directement sur le filtre **`⚠ Conflits`** pour afficher côte à côte :
  * les **conflits clavier** (deux commandes du même mode partageant le même raccourci),
  * les **conflits vocaux** (deux actions aux formulations trop proches dans le même mode),
  * les **conflits `⚠ PTT`** (une commande `<Primary>` qui utilise le même bouton HOTAS que votre micro).

## 3.7 Enregistrer en toute sécurité (copie `_IA_Elite` & backups automatiques)

Le bouton orange **`Enregistrer et appliquer`** en bas à droite s'active uniquement lorsque vous avez des modifications en attente :

1. Un **récapitulatif clair** vous liste exactement ce qui va être enregistré (modifications `<Primary>`, `<Secondary>`, `<ToggleOn>`, ordres vocaux `actions_ed.json`, noms HOTAS `hotas_labels.json`).
2. **Si Elite Dangerous est en cours d'exécution**, un avertissement vous rappelle qu'il faudra recharger ou redémarrer Elite pour que le jeu prenne en compte le `.binds` modifié (et éviter qu'Elite ne l'écrase à sa fermeture).
3. **Protection maximale de vos fichiers :**
   * Si votre profil actuel est un **original non géré** → IA_Elite crée une copie dédiée **`<Nom>_IA_Elite.4.2.binds`** (avec marqueur XML discret `<!-- IA_Elite_Managed="v19" -->`) et laisse l'original **100 % intact**.
   * Si votre profil est **déjà géré par IA_Elite** (même si vous l'avez renommé dans Elite !) → création d'une sauvegarde horodatée `.bak` (les 10 dernières sauvegardes sont conservées automatiquement) puis écriture atomique sécurisée.
4. Une fois validé, l'Atelier se ferme proprement *(pensez à cliquer sur **Arrêter / Relancer IA_Elite** dans la Console si Oscar tournait déjà)*.

## 3.8 Générer vos Fiches Mémo HD (5 PNG + Page HTML imprimable A4)

Cliquez sur **`🖼️ Générer mes fiches mémo (PNG / HTML)`** en bas de l'Atelier Commandes (ou dans le **Paramétreur → Onglet 9**) :

![Aperçu des Fiches Mémo HTML imprimables générées automatiquement](Screenshot/Fiche_Memo_HTML_v19.png)

En moins d'une seconde, IA_Elite génère dans votre dossier `fiches_binds\` (qui s'ouvre automatiquement dans votre navigateur) :
* **5 images PNG Haute Définition (1920 px)** prêtes pour un second écran, une tablette ou un téléphone :
  * `fiche_vaisseau.png`, `fiche_vrs.png`, `fiche_a_pied.png`, `fiche_general.png`, `fiche_camera.png`
* **1 page HTML autonome 100 % hors-ligne (`fiches_memo_ia_elite.html`)** avec :
  * onglets par mode + vue **`Toutes les fiches`**,
  * **barre de recherche instantanée** (filtre sur la commande, le bouton HOTAS ou l'ordre vocal),
  * **tableau clair à 3 colonnes** : **`Commande Elite | Contrôle HOTAS | Ordre vocal`**,
  * **bandeau rappel des touches `SHIFT / Modificateur`** spécifique à chaque mode,
  * bouton **`🖨️ Imprimer / PDF (A4)`** optimisé en mise en page A4 paysage *(astuce : enregistrez d'abord en PDF depuis la boîte d'impression de votre navigateur puis imprimez le PDF pour un rendu impeccable)*.

---

# Chapitre 4 — Personnalisation via le Paramétreur Graphique (10 onglets)

> 🟢 **Sans clé OpenAI :** Tous les réglages du Paramétreur sont accessibles sans clé OpenAI *(seuls les paramètres liés au cerveau IA — personnalité, modèles LLM, synonymes avancés, Vision OpenAI — ne prendront effet qu'une fois une clé OpenAI renseignée dans l'Onglet 1)*.

> 💡 **Prêt à voler dès l'installation :** IA_Elite est livré avec une configuration complète et directement utilisable. Vous n'avez **jamais** besoin d'éditer un fichier `.json` à la main : tout se règle dans le **Paramétreur graphique (10 onglets)** !

## Présentation du Paramétreur & Onglet 1 : Clés API et chemins

Ouvrez le Paramétreur depuis le **Lanceur global (`⚙ Paramétrer IA_Elite`)** ou depuis la **Console de bord (`Paramétrer`)**.

### Fonctionnement général de la fenêtre
* **Navigation à gauche (10 onglets) :** une pastille orange apparaît sur un onglet dès qu'une modification y est en attente.
* **Bandeau d'aide :** le bouton **`Ouvrir la doc (Sec. ...)`** ouvre ce manuel PDF directement à la bonne section.
* **Pied de fenêtre (toujours visible) :** **`Réinitialiser cet onglet`**, **`Annuler`** et **`Enregistrer`** *(enregistre proprement vos réglages, confirme par pop-up et ferme le Paramétreur — pensez ensuite à cliquer sur **Arrêter / Relancer** dans la Console si Oscar tourne déjà)*.

### Onglet 1 — Clés API et chemins

![Paramétreur — Onglet 1 : Clés API et chemins](Screenshot/Parametres_onglet_1_v19.png)

* **Clé API OpenAI :** masquée par défaut, vérifiable avec **`Afficher`** et testable en direct avec **`Tester la clé`**. *(Facultative si vous choisissez Google Gemini, Ollama local 0 € ou un autre fournisseur dans les Onglets 2 / 10.)*
* **Clé API Google Gemini (optionnelle — Multi-IA v19.2) :** collez votre clé **Google AI Studio** (`AIza...`) et cliquez sur **`Tester Gemini`** pour valider l'accès et récupérer automatiquement les modèles disponibles (ex. `gemini-2.5-flash-lite` / `gemini-2.5-flash` / `gemini-3.5-flash-lite`).
* **Bouton `⚙ Autres fournisseurs IA...` (v19.2) :** ouvre une fenêtre sombre dédiée pour configurer **Ollama 100 % local** (`http://127.0.0.1:11434`, 0 €), **Mistral AI**, **Groq**, **OpenRouter** ou un **serveur Custom compatible OpenAI**, chacun testable en 1 clic.
* **Clé API EDSM (optionnelle, gratuite) :** testable avec **`Tester EDSM`**.
* **Nom de Commandant (CMDR) :** récupérable en un clic depuis vos journaux via **`Détecter`**.
* **Dossier des journaux Elite Dangerous `*` :** détecté automatiquement (`Auto`) ou ajustable via **`Parcourir...`**.
* **Dossier de données IA_Elite :** bouton **`Ouvrir le dossier`** pour accéder directement à vos fichiers personnels (`secrets.json`, `config_oscar.json`, `fiches_binds/`, `journal_de_bord.txt`…).

---

## 4.1 Onglet 2 : Identité, personnalité, LLM standard et voix (Edge-TTS / Piper Local)

![Paramétreur — Onglet 2 : Identité, personnalité, LLM standard et voix](Screenshot/Parametres_onglet_2_v19.png)

### Identité, Profils de personnalité & Cerveau IA standard (Multi-IA v19.2)
* **Nom du copilote :** choisissez librement le prénom d'appel (*Oscar*, *Sophie*, *Astra*, *Jarvis*, *Vega*…). Ce prénom devient automatiquement le **mot d'éveil** si vous activez le mode Mains libres !
* **Profil de personnalité (`personnalites.json`) :** sélectionnez un profil prêt à l'emploi ou modifiez le prompt système puis cliquez sur **`Sauver ce profil...`** pour créer autant de copilotes que vous voulez. Les consignes techniques internes sont injectées automatiquement par IA_Elite.
* **Cerveau IA standard (Fournisseur + Modèle) :** choisissez le fournisseur (**OpenAI**, **Google Gemini**, **Ollama local 0 €**, **Mistral**, **Groq**, **OpenRouter**, **Custom**) et le modèle utilisés au quotidien en vol *(les ordres cockpit directs restant exécutés localement à **0 jeton** en moins d'1 ms !)* :
  * **`OpenAI / gpt-4o-mini`** *(recommandé par défaut)* : ultra-rapide en vol et très économe (**~100 à 200 h de jeu pour 1 €**).
  * **`OpenAI / gpt-4.1-mini`** : un peu plus fin (**~30 à 40 h / 1 €**), légèrement plus lent que `gpt-4o-mini`.
  * **`Google Gemini / gemini-2.5-flash-lite`** *(ou supérieur)* : très rapide et économique.
  * **`Ollama (Local 0 €)`** : 100 % gratuit et hors-ligne sur votre PC (privilégiez un modèle supportant le *Function Calling* comme `qwen2.5:7b` ou `llama3.1:8b`).

#### Exemples de personnalités prêts à copier-coller

> **🎖️ Officier tactique strict (style militaire / Navy) :**  
> `Tu es {NOM_IA}, officier tactique de bord à la discipline militaire. Tu t'adresses au Commandant avec respect, concision et précision opérationnelle (1 à 2 phrases maximum). Pas de blagues : uniquement des rapports clairs, secs et professionnels.`

> **🧭 Compagnon d'exploration bienveillant et curieux :**  
> `Tu es {NOM_IA}, copilote IA chaleureux, passionné d'astronomie et d'exobiologie. Tu encourages le Commandant dans ses découvertes, partages son enthousiasme face aux systèmes rares et restes toujours concis (1 à 2 phrases maximum) avec une ponctuation naturelle.`

> **🏴‍☠️ Contrebandier désabusé (humour pince-sans-rire) :**  
> `Tu es {NOM_IA}, vieille IA de contrebandier un peu blasée qui en a vu d'autres dans la Bulle. Tu commentes les décisions du Commandant avec un humour sec et complice, tu te méfies des autorités locales et tu restes bref (1 à 2 phrases maximum).`

### Voix de synthèse francophone : Edge-TTS (Cloud) ou Piper TTS (100 % Local) *(v19.2)*
Vous choisissez librement entre deux moteurs vocaux (et pouvez basculer de l'un à l'autre à tout moment) :

1. **Microsoft Edge-TTS (Cloud, gratuit — défaut) :** voix neuronales très naturelles et expressives (nécessite une connexion Internet, latence réseau ~1 à 3 s).

| Voix Edge-TTS | Genre / Accent | Style conseillé |
| :--- | :--- | :--- |
| **`fr-FR-HenriNeural`** *(défaut)* | Homme — France | Sarcastique, naturel, polyvalent |
| **`fr-FR-DeniseNeural`** | Femme — France | Posée, élégante, très claire |
| **`fr-FR-EloiseNeural`** | Femme — France | Dynamique, vive |
| **`fr-FR-RemyMultilingualNeural`** | Homme — France | Grave, calme, tactique |
| **`fr-FR-VivienneMultilingualNeural`** | Femme — France | Fluide, chaleureuse |
| **`fr-CA-JeanNeural` / `fr-CA-SylvieNeural`** | Homme / Femme — Canada | Accent québécois naturel |
| **`fr-BE-GerardNeural` / `fr-BE-CharlineNeural`** | Homme / Femme — Belgique | Accent belge francophone |
| **`fr-CH-FabriceNeural` / `fr-CH-ArianeNeural`** | Homme / Femme — Suisse | Accent suisse francophone |

2. **Piper TTS Local (Hors-ligne, `< 150 ms`, `0 Mo VRAM` — optionnel v19.2) :** synthèse ultra-réactive exécutée sur votre CPU via `piper.exe` autonome (aucune dépendance Python/ONNX, compatible Python 3.10–3.15+, Barge-in < 30 ms, repli automatique vers Edge-TTS en cas de souci).
   * Cliquez sur **`⬇ Installer / Télécharger la voix locale`** (1-clic, ~21 Mo pour le moteur + ~60 Mo par voix dans `data/tts_local/`) puis testez directement avec **`> Tester la voix`** (le temps de synthèse en millisecondes s'affiche sous la liste !).

| Voix Piper Locale | Genre | Style conseillé |
| :--- | :--- | :--- |
| **`fr_FR-tom-medium`** *(défaut local)* | Homme — Tom | Posé, grave, naturel |
| **`fr_FR-upmc-medium#pierre`** | Homme — Pierre | Clair, vif et dynamique (style copilote IA) |
| **`fr_FR-gilles-low`** | Homme — Gilles | Ultra-léger & instantané |
| **`fr_FR-siwis-medium`** | Femme — Siwis | Naturelle, très claire |
| **`fr_FR-upmc-medium#jessica`** | Femme — Jessica | Fluide, dynamique |

* **Vitesse de parole :** de `-25 %` à `+35 %` (`+8 %` par défaut, appliquée aussi bien à Edge-TTS qu'à Piper Local).
* **`> Tester la voix`** *(bouton orange)* : écoute immédiate avec votre moteur, voix, prénom et vitesse sans lancer le jeu.

---

## 4.2 Onglet 3 : Push-To-Talk HOTAS, Mains Libres & délais clavier DirectX

![Paramétreur — Onglet 3 : Push-To-Talk HOTAS natif et Mains libres](Screenshot/Parametres_onglet_3_v19.png)

### Déclenchement micro (Push-To-Talk HOTAS & Manette Xbox natif)
* **Bouton PTT Principal + Bouton PTT Alternatif (v19.2) :**
  * **Principal :** cliquez sur **`● Capturer...`** (orange) et pressez le bouton de votre HOTAS / Joystick (ou un axe poussé en butée).
  * **Alternatif *(optionnel)* :** cliquez sur le second bouton **`● Capturer...`** (orange) pour assigner un deuxième bouton physique — idéal pour garder le micro sous la main sur votre **manette Xbox** lorsque vous passez en mode **À pied** (ex. `GamePad:GamePad_LBumper`) ! Les deux boutons fonctionnent en parallèle.
  * **Vérification automatique des conflits `.binds` :** si le bouton capturé (Principal ou Alternatif) est déjà affecté dans Elite Dangerous, une fenêtre dédiée vous affiche la liste exacte des commandes concernées et vous propose **3 choix** :
    1. **`Libérer dans les .binds`** : affecte le bouton au micro et libère proprement la commande d'origine dans votre `.binds` *(copie `_IA_Elite` ou backup `.bak`)* ;
    2. **`Garder tel quel`** : utilise le bouton pour le micro sans modifier vos `.binds` *(les commandes concernées seront marquées **`⚠ PTT`** dans l'Atelier Commandes)* ;
    3. **`Annuler`** : choisir un autre bouton.
* **Mode d'appui :** **`Maintenir pour parler`** *(recommandé en escadrille Discord)* ou **`Bascule (1 appui ON / 1 appui OFF)`**.
* **Raccourci clavier de secours :** actif en parallèle du HOTAS (`Ctrl + Maj + F9` par défaut), capturable en un clic.
* **Mode Mains libres (optionnel) :** cochez pour activer le mot d'éveil en mode double (*« Oscar »* puis attendez sa réponse, ou *« Oscar, <ordre> »* directement).
  > ℹ️ *Conseil escadrille :* laissez le mode Mains libres décoché si vous êtes souvent en discussion tierce en jeu (Discord par exemple) pour éviter un déclenchement intempestif de l'IA sur reconnaissance du mot d'activation.

### Délais d'injection clavier DirectX (avancé)
> ⚠️ **Réglages déjà optimisés :** ne les augmentez (par paliers de `+10 ms`) que si votre PC tourne à bas FPS et qu'Elite Dangerous rate occasionnellement une lettre en Dictée ou Épellation.

| Paramètre | Défaut | Rôle concret |
| :--- | :---: | :--- |
| **Délai après relâchement PTT** | `60 ms` | Pause de sécurité avant d'envoyer une frappe après relâchement du PTT. |
| **Durée d'appui touche (Down)** | `25 ms` | Temps pendant lequel chaque touche DirectX reste enfoncée. |
| **Pause après relâchement (Up)** | `15 ms` | Intervalle minimal entre deux caractères consécutifs. |
| **Délai combinaisons Ctrl+** | `35 ms` | Temporisation pour `Ctrl+A` / `Ctrl+V` en Mode Dictée. |
| **Délai injection presse-papiers** | `40 ms` | Attente de stabilisation du presse-papiers Windows avant le collage. |

---

## 4.3 Onglet 4 : Personnaliser le HUD Overlay

![Paramétreur — Onglet 4 : HUD Overlay](Screenshot/Parametres_onglet_4.png)

### Apparence, Typographie & Aperçu en direct
* **Afficher automatiquement au démarrage**, **Couleurs (`Texte`, `Fond`, `Bordure`)** (accordables à **EDHM UI**), **Opacité** (`72 %`), **Police / Taille / Lignes**, **Effet inclinaison cockpit 3D (`Angle` & `Persp.`)**.
* **`> Tester le HUD à l'écran (10 s)`** : affiche le vrai HUD flottant sur votre bureau pendant 10 secondes (déplaçable à la souris, clic droit pour fermer) :

<img src="Screenshot/Parametres_onglet_4_HUD.png" alt="Aperçu réel du HUD flottant pendant le test 10 secondes" width="240">

### Positions mémorisées par vue
IA_Elite mémorise **4 positions indépendantes** (*Cockpit*, *Carte du système*, *Carte galactique*, *Mode À pied*). En jeu, dites simplement **`« Débloque le HUD »`**, glissez-le à la souris, puis faites **clic droit** ou dites **`« Verrouille le HUD »`**. Le bouton **`Réinitialiser positions (80, 120)`** ramène les 4 vues en haut à gauche si besoin.

### Phrases vocales pour afficher / masquer le HUD (0 jeton)

<img src="Screenshot/Parametres_onglet_4_1.png" alt="Personnalisation des phrases vocales HUD (0 jeton)" width="580">

> ⚠️ N'ajoutez jamais le mot **`ATH`** ici : il reste réservé à l'affichage natif d'Elite Dangerous (*Activer / Désactiver ATH* en Caméra Libre).

---

## 4.4 Onglet 5 : Vision IA Hybride & Mode Photo

![Paramétreur — Onglet 5 : Vision et mode photo](Screenshot/Parametres_onglet_5.png)

### Vision IA (« Regarde… ») — Comparatif OpenAI vs Ollama local

| Critère | **OpenAI (Cloud)** — *Recommandé* | **Ollama (Local gratuit)** |
| :--- | :--- | :--- |
| **Qualité d'analyse (plantes, ATH, nébuleuses)** | ⭐⭐⭐⭐⭐ Excellente, précise et fiable | ⭐⭐ Moyenne, plus sujette aux erreurs fines |
| **Vitesse de réponse** | Rapide (~2 à 3 secondes) | Plus lente (5 à 15 s selon GPU) |
| **Impact VRAM GPU** | **0 Mo** (aucun impact sur les FPS du jeu) | **6 à 12 Go VRAM** temporaires |
| **Coût** | Quelques fractions de centime / image (`gpt-4o-mini`) | Gratuit (100 % hors ligne) |
| **Modèles conseillés** | **`gpt-4o-mini`** *(meilleur rapport qualité/prix)* ou `gpt-4o` | **`qwen2.5vl:7b`** *(≥ 10–12 Go VRAM)* ou `qwen2.5vl:3b` *(6–8 Go VRAM)* |

* **Codex local (`data/codex_ed.json`) :** 15 genres (~75 espèces) d'exobiologie, géologie et **979 nébuleuses / POIs** synchronisés automatiquement depuis EDAstro/EDSM selon l'intervalle réglé (`30 jours` par défaut).
* 🔒 **Confidentialité :** capture **uniquement la fenêtre d'Elite Dangerous** — jamais votre bureau ni vos autres écrans.

### Mode Photo automatisé (« Prends une photo »)
* Capture PNG pleine résolution (`IA_ELITE_AAAA-MM-JJ_HHhMM.png`, **0 jeton OpenAI**) dans le dossier choisi, avec masquage et rétablissement automatiques du HUD Oscar et de l'ATH caméra libre (via DirectInput natif `FreeCamToggleHUD`).

### Paramètres avancés & Phrases vocales Vision / Photo

<img src="Screenshot/Parametres_onglet_5_1.png" alt="Pop-up Paramètres avancés Vision et Mode Photo" width="460">

<img src="Screenshot/Parametres_onglet_5_2.png" alt="Pop-up Phrases vocales Vision et Mode Photo" width="580">

---

## 4.5 Onglet 6 : Navigation proactive (0 jeton)

![Paramétreur — Onglet 6 : Navigation proactive](Screenshot/Parametres_onglet_6.png)

* **Annoncer l'arrivée dans un nouveau système & le retour maison :** silence radio sur les systèmes déjà visités ; croisement `WasDiscovered` + **EDSM** sur les nouveaux systèmes ; mot d'accueil au retour dans votre système maison.
* **Annoncer le bilan après le coup de klaxon (Honk) :** nombre de corps, stations / porte-vaisseaux et intérêt d'un scan FSS sur les nouveaux systèmes.
* **Système maison :** **`"auto"`** (déduit de l'endroit où est garée la majorité de votre flotte) ou personnalisé en un clic avec **`Utiliser mon système actuel`**.

---

## 4.6 Onglet 7 : Synonymes, langage naturel & modes texte (Dictée / Épellation)

![Paramétreur — Onglet 7 : Synonymes et langage naturel](Screenshot/Parametres_onglet_7.png)

* **Synonymes de verbes (6 familles) :** ajoutez vos propres verbes à l'infinitif (les conjugaisons courantes sont reconnues automatiquement).
* **Synonymes d'objets :** traduisez vos expressions habituelles vers le terme cible (ex. `fss` → `acs`).
* **Personnaliser Dictée & Épellation (0 jeton) :** adaptez les commandes de validation/correction/sortie et l'alphabet phonétique (A-Z, 0-9, symboles) :

<img src="Screenshot/Parametres_onglet_7_1.png" alt="Pop-up Commandes Dictée et Épellation" width="580">

<img src="Screenshot/Parametres_onglet_7_2.png" alt="Pop-up Alphabet phonétique A-Z, 0-9 et symboles" width="580">

---

## 4.7 Onglet 8 : Gestion des vaisseaux (et VRS)

Lorsque Frontier sort un nouveau vaisseau ou VRS, Elite écrit parfois un code technique interne (`python_nx`, `cobramkv`, `explorer_nx`, `mev_rhino`) dans ses journaux. Ce catalogue (48 modèles pré-remplis) traduit ces codes pour qu'Oscar prononce le vrai nom commercial *(vos noms personnalisés de flotte sont lus automatiquement depuis vos journaux)*.

![Paramétreur — Onglet 8 : Gestion des vaisseaux](Screenshot/Parametres_onglet_8.png)

* **En 1 clic depuis vos journaux :** montez une fois à bord du nouveau vaisseau/VRS en jeu, puis cliquez sur **`Détecter depuis mes journaux ED`** — tout code inconnu est pré-rempli automatiquement !

---

## 4.8 Onglet 9 : Tableau de bord Commandes, Atelier & Fiches Mémo

En v19.0, l'Onglet 9 devient le **tableau de bord synthétique** de vos commandes de jeu et votre point d'accès rapide vers l'Atelier et les Fiches Mémo :

![Paramétreur — Onglet 9 : Tableau de bord Commandes, Atelier et Fiches Mémo](Screenshot/Parametres_onglet_9_v19.png)

* **État en temps réel de votre configuration :** affiche vos profils `.binds` actifs détectés, le nombre d'ordres vocaux prêts, le nombre de commandes **Critiques** protégées et les éventuelles **touches manquantes**.
* **3 boutons d'action directe :**
  * **`⌨ Ouvrir l'Atelier Commandes & Binds`** *(bouton orange)* : ouvre l'Atelier complet (Chapitre 3) — le tableau de bord se rafraîchit automatiquement à la fermeture !
  * **`🎮 Nommer mes boutons HOTAS`** : ouvre directement la fenêtre de nommage humain.
  * **`🖼️ Générer mes fiches mémo (PNG / HTML)`** : régénère instantanément vos 5 fiches PNG HD + la page HTML imprimable A4.
* **Liste récapitulative des ordres vocaux actifs** (filtrable par recherche ou par commandes **`🔒 Critiques`** uniquement).

---

## 4.9 Onglet 10 : IA évoluée (Mode Scientifique & Conseiller)

> 🔑 **Multi-IA (v19.2) :** Le Mode Scientifique / Conseiller fonctionne avec **n'importe quel fournisseur** configuré dans l'Onglet 1 (**Google Gemini**, **OpenAI**, **Ollama local 0 €**, **Mistral**, **Groq**, **OpenRouter**, **Custom**) — indépendamment du fournisseur choisi pour le Copilote standard !

En vol normal, Oscar privilégie la vitesse et la concision (1 à 2 phrases sarcastiques). Pendant un long supercruise ou une session d'exobiologie, l'**Onglet 10** vous permet de configurer un **second cerveau IA plus développé**, doté en option d'un **accès Web temps réel** et de **fichiers de contexte personnels** — idéal pour demander des conseils tactiques (*interdiction, combat, ingénierie, exobiologie*) ou discuter librement de n'importe quel sujet (*actualité, météo, sciences, histoire, philosophie*) !

![Paramétreur — Onglet 10 : IA évoluée (Mode Scientifique & Conseiller)](Screenshot/Parametres_onglet_10_v19.png)

* **Cerveau IA — Copilote scientifique / conseiller (Fournisseur + Modèle) :** choisissez un fournisseur et un modèle dédiés (ex. **`OpenAI / gpt-4.1`**, **`Google Gemini / gemini-2.5-flash`**, ou **`Ollama local`**).
  * *Astuce budget :* gardez `OpenAI / gpt-4o-mini` en Copilote standard (Onglet 2) et `Google Gemini` (ou `gpt-4.1`) ici — vous ne sollicitez le modèle avancé **que** lorsque vous activez ce mode à la voix !
* **Recherche Web temps réel *(optionnel, v19.2)* :** cochez cette case pour autoriser le modèle avancé à consulter Internet en direct :
  * Avec **Google Gemini** : utilise nativement *Google Search Grounding* (`google_search`, **5 000 recherches gratuites / mois** sur un compte Google AI Studio).
  * Avec **OpenAI** : utilise l'outil `web_search` de l'API *Responses*.
  * *Sécurité latence :* la recherche Web n'est **jamais** active sur le Copilote standard en vol, et les balises Markdown / URLs / renvois `[1]` sont automatiquement nettoyés avant la synthèse vocale.
* **Prompt spécifique personnalisable :** définit le ton et la longueur (4 à 8 phrases fluides à l'oral, sans puces Markdown) tout en conservant la complicité naturelle de votre copilote. Un bouton **`Restaurer texte par défaut`** réinitialise la consigne en 1 clic.
* **Phrases vocales de bascule (0 jeton, 100 % personnalisables) :**
  * **Activer :** *« Mode scientifique »*, *« Mode conseiller »*, *« Mode discussion »*, *« J'ai besoin de conseils »*, *« J'ai envie de discuter »* (ou vos propres phrases séparées par des virgules !). Vous pouvez même enchaîner directement votre question dans la même phrase.
  * **Revenir au Copilote standard :** *« Mode copilote »*, *« Mode standard »*, *« Fin de discussion »*, *« Fin des conseils »*, *« Quitte le mode scientifique »* (ou vos propres phrases).
* **Fichiers de contexte externe (`.md` / `.txt`, lecture seule — optionnel, v19.2) :** désactivé et vide par défaut. Vous pouvez y ajouter un ou plusieurs fichiers de notes locales (profil, lore d'escadrille, notes de campagne, historique…) que votre copilote relira automatiquement à chaud et n'injectera **qu'en Mode Scientifique** (avec plafond de caractères et filtre de sécurité anti-injection).
* **Fil conversationnel & Barge-in PTT :** vous pouvez rebondir sur les réponses précédentes (*« Précise ce point »*, *« Développe »*) sans repartir de zéro, et un simple appui sur votre bouton **PTT** interrompt net Oscar en moins de 30–50 ms s'il devient trop bavard !

---

# Annexe — Tableau Récapitulatif Complet des Commandes

Toutes les commandes vocales pilotent directement Elite Dangerous via **DirectInput natif** sur les touches configurées dans votre colonne **Secondaire (`<Secondary>`)** (entièrement personnalisables dans l'**Atelier Commandes & Binds**).

## A.1 Commandes intelligentes & locales gérées directement par Oscar (0 jeton)

| Type | Exemples d'ordres vocaux | Fonctionnement |
| :--- | :--- | :--- |
| **Voie directe Cockpit (0 jeton)** | *« Allume les phares »*, *« Rentre le train »*, *« Sors l'outil »*, *« Active/Quitte le FSS »* | Exécution locale directe en **< 1 ms** sans appel OpenAI (mêmes garde-fous sécurité & anti-toggle). |
| **Mode Scientifique / Conseiller (bascule 0 jeton)** | *« Mode scientifique »*, *« J'ai besoin de conseils »* ↔ *« Mode copilote »*, *« Fin de discussion »* | Bascule vers le second LLM Multi-IA (Onglet 10 : Gemini/OpenAI/Ollama… + Recherche Web & Contexte externe optionnels + Barge-in PTT). |
| **INARA Local : Stocks, Ingénieurs & Services *(v19.2)*** | *« Combien j'ai de graphène ? »*, *« Que manque-t-il pour FSD G5 / Vision nocturne ? »*, *« Où est un courtier de matériaux bruts ? »* | Lit vos stocks vaisseau + casier Odyssey, vos 32 ingénieurs (`EngineerProgress`), vérifie les recettes et localise les services Spansh sans API Inara. |
| **Encyclopédie Exobiologie (Codex local)** | *« Distance de scan des Fonticulua ? »*, *« Valeur d'un Stratum Tectonicas ? »* | Donne la distance exacte entre prélèvements (m), l'habitat et les crédits Vista Genomics (base & ×5). |
| **HUD Overlay (0 jeton)** | *« Affiche / Enlève le HUD »* | Pilote le panneau holographique d'Oscar sans toucher à l'ATH du jeu. |
| **Déplacement HUD mono-écran (0 jeton)** | *« Débloque le HUD »*, *« Verrouille le HUD »* | Permet de déplacer le HUD à la souris puis rend automatiquement le focus à Elite Dangerous. |
| **Antisèche vocale (0 jeton)** | *« C'est quelle touche le boost ? »*, *« Comment j'active la caméra ? »* | Annonce votre bouton HOTAS (avec vos noms humains) et l'affiche sur le HUD. |
| **HUD Antisèche Mode B (0 jeton)** | *« Affiche mes touches [Vaisseau/VRS/À pied/Caméra] »*, *« Ferme l'antisèche »* | Grande fiche 2–3 colonnes sans vol de focus, avec bandeau rappel **SHIFT**. |
| **Confirmation Critique 2 temps (0 jeton)** | *« Confirme »* / *« Oui »* ou *« Annule »* / *« Non »* (TTL 15 s) | Valide ou annule une commande marquée **`🔒 Critique`** avant toute frappe clavier. |
| **Mode Photo (0 jeton)** | *« Prends une photo »*, *« Capture d'écran »* | PNG natif + masquage auto HUD Oscar & ATH caméra (DirectInput natif) + rétablissement auto. |
| **Vision Hybride** | *« Regarde ! … »*, *« Analyse mon écran… »* | Analyse visuelle de la fenêtre ED croisée avec télémétrie, Codex et nébuleuses. |
| **Cycle Outils & Garde-fou Armes/Outils** | *« Prends l'outil suivant »*, *« Range l'outil / l'arme »* | Séparation stricte outils vs armes (via `Status.json`), cycle sur les 3 outils uniquement. |
| **Cellule d'énergie adaptative** | *« Utilise / Charge une cellule d'énergie »* | `Utilise Cellule Energie` à pied ↔ `Charger Cellule énergie` en vaisseau. |
| **Bascule 3 roues radiales** | *« Affiche la roue d'inventaire / d'émoticônes / Menu Insight »* | Ferme proprement la roue active avant d'ouvrir la suivante (appui long 550 ms sur Insight). |
| **Rattrapage itinéraire** | *« Sélectionne la prochaine destination de l'itinéraire »* | Recharge automatiquement `NavRoute.json` via la Carte Galactique si Odyssey l'a oubliée. |
| **Modes Texte (0 jeton)** | *« Mode dictée »*, *« Mode épellation »* | Saisie directe chat / Carte Galactique sans lâcher le HOTAS. |

## A.2 Grand tableau des commandes Elite Dangerous (Vaisseau, VRS, À pied, Général & Caméra)

> 💡 *Ce tableau présente les ordres vocaux livrés par défaut dans `data/actions_ed.json` et les touches secondaires de référence. Dans l'**Atelier Commandes & Binds**, vous pouvez personnaliser librement n'importe quelle touche, renommer chaque ordre vocal ou en ajouter parmi les **180 balises** du catalogue Elite Dangerous 4.2 !*

| Ordre vocal IA_Elite (par défaut) | Mode ED | Action dans Elite Dangerous (`<Balise XML>`) | Raccourci secondaire de réf. |
| :--- | :---: | :--- | :---: |
| Activer Assistance Vol / Désactiver Assistance Vol | **Vaisseau** | Activer / Couper l'assistance de vol (`<ToggleFlightAssist>`) | `1 (&)` |
| Activer Correction Rotationnelle / Désactiver Correction Rotationnelle | **Vaisseau** | Activer / Couper la correction rotationnelle (`<DisableRotationCorrectToggle>`) | `2 (é)` |
| Afficher Orbite / Supprimer Orbite | **Vaisseau** | Afficher / Masquer les lignes d'orbite (`<OrbitLinesToggle>`) | `3 (")` |
| Cible devant | **Vaisseau / VRS** | Verrouiller la cible devant soi (`<SelectTarget>` / `<SelectTarget_Buggy>`) | `4 (')` |
| Cible Suivante | **Vaisseau** | Cibler le vaisseau suivant (`<CycleNextTarget>`) | `5 (()` |
| Vaisseau précédent | **Vaisseau** | Cibler le vaisseau précédent (`<CyclePreviousTarget>`) | `6 (-)` |
| Menace principale | **Vaisseau** | Cibler la menace principale (`<SelectHighestThreat>`) | `7 (è)` |
| Cible Hostile Suivante | **Vaisseau** | Cibler le vaisseau hostile suivant (`<CycleNextHostileTarget>`) | `8 (_)` |
| Vaisseau Ennemi Précédent | **Vaisseau** | Cibler le vaisseau hostile précédent (`<CyclePreviousHostileTarget>`) | `9 (ç)` |
| Coéquipier 1 / 2 / 3 | **Vaisseau** | Cibler le coéquipier 1 / 2 / 3 (`<TargetWingman0>`..`2`) | `A` / `Z` / `E` |
| Cible du coéquipier / Suivre le coéquipier | **Vaisseau** | Cible de l'ailier / Verrouillage nav (`<SelectTargetsTarget>` / `<WingNavLock>`) | `R` / `T` |
| Sous-système suivant / précédent | **Vaisseau** | Cibler sous-système (`<CycleNextSubsystem>` / `<CyclePreviousSubsystem>`) | `Y` / `U` |
| Cibler prochain système de l'itinéraire | **Vaisseau** | Prochain saut de la route (`<TargetNextRouteSystem>`) | `I` |
| Armes Suivantes / Armes Précédentes | **Vaisseau / VRS** | Groupe d'armes (`<CycleFireGroupNext/Previous>` + `_Buggy`) | `O` / `Q` |
| Déployer Points d'emport / Rentrer Points d'emport | **Vaisseau** | Points d'emport (`<DeployHardpointToggle>`) | `S` |
| **Passer Mode Furtif** *(🔒 Critique 2 temps)* / **Désactiver Mode Furtif** | **Vaisseau** | Mode furtif (`<ToggleButtonUpInput>`) + anti-toggle | `D` |
| Ejecter Dissipateur Thermique | **Vaisseau** | Dissipateur thermique (`<DeployHeatSink>`) | `F` |
| Allumer Phares / Eteindre Phares | **Vaisseau / VRS** | Phares (`<ShipSpotLightToggle>` / `<HeadlightsBuggyButton>`) + anti-toggle | `F12` |
| Equilibrer Puissance | **Vaisseau / VRS** | Réinitialiser pips (`<ResetPowerDistribution>` + `_Buggy`) | `G` |
| Réinitialisation Visiocasque | **Général** | Réinitialisation VR / Suivi de tête (`<HMDReset>`) | `H` |
| Ouvrir / Fermer Récupérateur Cargaison | **Vaisseau / VRS** | Récupérateur cargaison (`<ToggleCargoScoop>` + `_Buggy`) + anti-toggle | `J` |
| **Larguer Cargaison** *(🔒 Critique 2 temps)* | **Vaisseau / VRS** | Larguer toute la cargaison (`<EjectAllCargo>` + `_Buggy`) | `K` |
| Sortir / Rentrer Train Atterrissage | **Vaisseau** | Train d'atterrissage (`<LandingGearToggle>`) + anti-toggle | `L` |
| Charger Cellule énergie | **Vaisseau** | Cellule d'énergie de bouclier (`<UseShieldCell>`) | `M` |
| Lancer Paillettes / Ejecter Paillettes | **Vaisseau** | Lanceur de paillettes (`<FireChaffLauncher>`) | `ù (%)` |
| Champ incapacitant | **Vaisseau** | Neutralisateur de champ Thargoid (`<TriggerFieldNeutraliser>`) | `W` |
| Charger CME | **Vaisseau** | Contre-mesures électroniques (`<ChargeECM>`) | `X` |
| Activer / Désactiver Vision Nocturne | **Vaisseau / À pied** | Vision nocturne (`<NightVisionToggle>` / `<HumanoidToggleNightVisionButton>`) | `C` |
| Colonisation Système | **Vaisseau** | Suite de colonisation (`<TriggerColonisationModule>`) | `V` |
| Ouvrir Carte Galactique / Ouvrir Carte Système | **Vaisseau / VRS / À pied** | Cartes galactique et système (`<GalaxyMapOpen*>` / `<SystemMapOpen*>`) | `B` / `N` |
| Activer Mode Combat / Activer Mode Analyse | **Vaisseau / VRS** | Mode ATH (`<PlayerHUDModeToggle>` + `_Buggy`) | `,` |
| Activer Mode ACS / Quitter ACS | **Vaisseau / Général** | Scanner ACS/FSS (`<ExplorationFSSEnter>` / `<ExplorationFSSQuit>`) | `;` / `Q` |
| Vue arrière ou avant planète / Quitter DSS | **Général** | Scanner de surface DSS (`<ExplorationSAAChangeScannedAreaViewToggle>` / `<ExplorationSAAExitThirdPerson>`) | `F1` / `F2` |
| Centre Système Actuel | **Général** | Centrer la carte sur le système actuel (`<GalaxyMapHome>`) | `1 (&)` |
| Activer / Enlever Frein Stationnement | **VRS** | Frein de stationnement VRS (`<AutoBreakBuggyButton>`) + anti-toggle | `Maj G + F` |
| Passer / Activer Tourelle / Retour Cockpit | **VRS** | Tourelle VRS (`<ToggleBuggyTurretButton>`) | `Maj G + T` |
| Rappeler Vaisseau / Renvoyer Vaisseau | **VRS** | Rappeler / Renvoyer le vaisseau (`<RecallDismissShip>`) | `Maj G + R` |
| Direction assistée (VRS) | **VRS** | Direction assistée VRS (`<ToggleDriveAssist>`) | *(via Atelier)* |
| Ordres Chasseur (Rappeler, Défendre, Feu à volonté, Attaquer, Formation, Position, Suivre, Ordres) | **Vaisseau** | 8 ordres chasseur embarqué (`<OrderRequestDock>`..`<OpenOrders>`) | `Pavé num 1`–`8` |
| Désactiver ATH / Activer ATH | **Caméra / Général** | Masquer / Rétablir l'ATH Caméra Libre (`<FreeCamToggleHUD>`) | `1 (&)` |
| Active la caméra / Quitter la caméra | **Caméra** | Activer / Quitter la caméra externe (`<PhotoCameraToggle*>`) | *(via Atelier, ex. `Ctrl G + F`)* |
| Lecture Pause News / News Suivante / Précédente / Effacer Liste Lecture | **Général** | GalNet Audio (`<GalnetAudio_*>`) | `2` / `3` / `4` / `5` |
| Affiche / Enlève Roue d'inventaire | **À pied** | Roue d'inventaire (`<HumanoidItemWheelButton>`) | `Ctrl G + A` |
| Affiche / Enlève Roue d'émoticomes | **À pied** | Roue d'émoticônes (`<HumanoidEmoteWheelButton>`) | `Ctrl G + Z` |
| Ouvre / Ferme Menu Insight | **À pied** | Menu / Hub d'accès Insight (`<HumanoidOpenAccessPanelButton>`, appui 550 ms) | `Ctrl G + !` |
| Lance une grenade / Grenade suivante / précédente | **À pied** | Grenades (`<HumanoidThrowGrenadeButton>`, `<HumanoidSelectNext/PreviousGrenadeTypeButton>`) | `Ctrl G + E` / `$` / `Q` |
| Grenade Fragmentation / IEM / Bouclier | **À pied** | Sélection directe de grenade (`<HumanoidSelectFrag/EMP/ShieldGrenade>`) | `Ctrl G + H` / `J` / `K` |
| Recharge Arme / Change Arme / Arme principale / secondaire / suivante / précédente | **À pied** | Gestion complète des armes Odyssey (`<HumanoidReload/Switch/Select*WeaponButton>`) | `Ctrl G + R/T/Y/U/O/P` |
| Ranger Arme / Ranger Outil | **À pied** | Rengainer avec vérification du type tenu en main (`<HumanoidHideWeaponButton>`) | `Ctrl G + ^` |
| Allumer Torche / Eteindre Torche | **À pied** | Lampe torche combinaison (`<HumanoidToggleFlashlightButton>`) + anti-toggle | `Ctrl G + V` |
| Activer / Désactiver Bouclier | **À pied** | Bouclier personnel (`<HumanoidToggleShieldsButton>`) + anti-toggle | `Ctrl G + S` |
| Supprime Accréditation | **À pied** | Effacer l'accréditation volée (`<HumanoidClearAuthorityLevel>`) | `Ctrl G + D` |
| Soigne moi / Kit de santé | **À pied** | Utiliser un Medkit (`<HumanoidHealthPack>`) | `Ctrl D + F` |
| Utilise Cellule Energie | **À pied** | Batterie de combinaison (`<HumanoidBattery>`) | `Ctrl G + G` |
| Active énergiseur / Active Analyseur Profil / Prend Outil Combinaison / Change Mode Outil | **À pied** | Outils Odyssey avec anti-toggle & cycle sécurisé (`<HumanoidSwitchTo*>` / `<HumanoidToggleToolModeButton>`) | `Ctrl G + L/M/ù/*` |
| Affiche / Masque l'aide / Panneau Com / Com Rapide / Statistique Combat | **À pied** | Panneaux mission & combat à pied (`<HumanoidToggleMissionHelpPanelButton>`, `<FocusCommsPanel_Humanoid>`, `<QuickCommsPanel_Humanoid>`, `<HumanoidConflictContextualUIButton>`) | `Ctrl G + W/X/C/B` |
| Émoticônes directes (Pointe le doigt, Coucou, D'accord, Non, En avant, Stop, Applaudis, Salut) | **À pied** | Emplacements émoticônes 1 à 8 (`<HumanoidEmoteSlot1>`..`8`) | `Ctrl G + 1`–`8` |
