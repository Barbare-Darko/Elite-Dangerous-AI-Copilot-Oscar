# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="34" class="title-icon"> IA_Elite (Oscar) — Documentation Complète (v18.0)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Windows 64-bit](https://img.shields.io/badge/OS-Windows%2010%2F11%2064--bit-0078D6.svg)](#prérequis-système--logiciels)
[![VoiceAttack](https://img.shields.io/badge/VoiceAttack-v1.16+-purple.svg)](https://voiceattack.com/)
[![Faster-Whisper CUDA / CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![OpenAI GPT-4o-mini](https://img.shields.io/badge/Cerveau-GPT--4o--mini-orange.svg)](https://openai.com/)
[![Edge-TTS](https://img.shields.io/badge/TTS-Edge--TTS%20Neural-teal.svg)](https://github.com/rany2/edge-tts)

> **Langue :** 🇫🇷 Français *(manuel 100 % autonome : présentation, installation via l'installeur Windows, configuration guidée, utilisation quotidienne via le Lanceur et la Console de bord, personnalisation graphique et tableau intégral des commandes).*

---

## 🧭 Sommaire

- [Introduction — Découvrir IA_Elite / Oscar (v18.0)](#introduction--découvrir-ia_elite--oscar-v180)
  - [Combien coûte IA_Elite ? (Gratuité & budget réel)](#combien-coûte-ia_elite--gratuité--budget-réel)
  - [Aperçu de ce que votre copilote sait faire](#aperçu-de-ce-que-votre-copilote-sait-faire)
  - [Prérequis système & logiciels](#prérequis-système--logiciels)
  - [Organisation des fichiers & dossiers](#organisation-des-fichiers--dossiers)
- [Chapitre 1 — Installation & Mise en service](#chapitre-1--installation--mise-en-service)
  - [1.1 Téléchargement & installation via `Install_IA_Elite_v18.0.exe`](#11-téléchargement--installation-via-install_ia_elite_v180exe)
  - [1.2 Configuration minimale — Clé API OpenAI & détections automatiques (Étape 1)](#12-configuration-minimale--clé-api-openai--détections-automatiques-étape-1)
  - [1.3 Synchronisation sécurisée des touches (`sync_binds`) (Étape 2)](#13-synchronisation-sécurisée-des-touches-sync_binds-étape-2)
  - [1.4 Configuration de VoiceAttack — Règle Non-Admin & bouton PTT (Étape 3)](#14-configuration-de-voiceattack--règle-non-admin--bouton-ptt-étape-3)
  - [1.5 Réglages indispensables dans Elite Dangerous](#15-réglages-indispensables-dans-elite-dangerous)
  - [1.6 Lancement quotidien : Lanceur global & Console de bord en direct](#16-lancement-quotidien--lanceur-global--console-de-bord-en-direct)
  - [1.7 Dépannage rapide](#17-dépannage-rapide)
- [Chapitre 2 — Guide d'Utilisation (En vol, en VRS & À pied)](#chapitre-2--guide-dutilisation-en-vol-en-vrs--à-pied)
  - [2.1 Tout ce que vous pouvez demander à Oscar (Exemples concrets)](#21-tout-ce-que-vous-pouvez-demander-à-oscar-exemples-concrets)
  - [2.2 Parler à Oscar : PTT, Mains Libres & interruption vocale](#22-parler-à-oscar--ptt-mains-libres--interruption-vocale)
  - [2.3 Parler naturellement : synonymes de verbes & sécurité](#23-parler-naturellement--synonymes-de-verbes--sécurité)
  - [2.4 HUD Overlay transparent (séparation stricte HUD vs ATH)](#24-hud-overlay-transparent-séparation-stricte-hud-vs-ath)
  - [2.5 Exploration, Analyse FSS, Portefeuille & Navigation proactive](#25-exploration-analyse-fss-portefeuille--navigation-proactive)
  - [2.6 Mode À pied (Odyssey) : Outils, Armes, Roues radiales & Alertes survie](#26-mode-à-pied-odyssey--outils-armes-roues-radiales--alertes-survie)
  - [2.7 Vision ("Regarde") & Mode Photo ("Prends une photo")](#27-vision-regarde--mode-photo-prends-une-photo)
  - [2.8 Commerce, Équipement (Spansh), Distances (EDSM), Flotte & Télémétrie](#28-commerce-équipement-spansh-distances-edsm-flotte--télémétrie)
  - [2.9 Modes Texte gratuits (0 jeton) : Dictée & Épellation](#29-modes-texte-gratuits-0-jeton--dictée--épellation)
- [Chapitre 3 — Personnalisation via le Paramétreur Graphique & Maintenance](#chapitre-3--personnalisation-via-le-paramétreur-graphique--maintenance)
  - [Présentation du Paramétreur & Onglet 1 : Clés API et chemins programmes](#présentation-du-paramétreur--onglet-1--clés-api-et-chemins-programmes)
  - [3.1 Onglet 2 : Identité, personnalité et voix neurale (Edge-TTS)](#31-onglet-2--identité-personnalité-et-voix-neurale-edge-tts)
  - [3.2 Onglet 3 : Push-To-Talk (PTT) & délais clavier DirectX](#32-onglet-3--push-to-talk-ptt--délais-clavier-directx)
  - [3.3 Onglet 4 : Personnaliser le HUD Overlay](#33-onglet-4--personnaliser-le-hud-overlay)
  - [3.4 Onglet 5 : Vision IA Hybride & Mode Photo](#34-onglet-5--vision-ia-hybride--mode-photo)
  - [3.5 Onglet 6 : Navigation proactive (0 jeton)](#35-onglet-6--navigation-proactive-0-jeton)
  - [3.6 Onglet 7 : Synonymes, langage naturel & modes texte (Dictée / Épellation)](#36-onglet-7--synonymes-langage-naturel--modes-texte-dictée--épellation)
  - [3.7 Onglet 8 : Gestion des vaisseaux (et VRS)](#37-onglet-8--gestion-des-vaisseaux-et-vrs)
  - [3.8 Onglet 9 : Commandes vaisseaux, verrous de sécurité & contrôle `.vap`](#38-onglet-9--commandes-vaisseaux-verrous-de-sécurité--contrôle-vap)
- [Annexe — Tableau Récapitulatif Complet des Commandes](#annexe--tableau-récapitulatif-complet-des-commandes)
  - [A.1 Commandes intelligentes & locales gérées directement par Oscar](#a1-commandes-intelligentes--locales-gérées-directement-par-oscar)
  - [A.2 Grand tableau des 110 actions (Vaisseau, VRS, À pied & Général)](#a2-grand-tableau-des-110-actions-vaisseau-vrs-à-pied--général)
  - [A.3 Les 4 commandes système VoiceAttack](#a3-les-4-commandes-système-voiceattack)

---

# Introduction — Découvrir IA_Elite / Oscar (v18.0)

**IA_Elite** *(dont le copilote par défaut se prénomme **Oscar**, entièrement renommable et personnalisable)* est un copilote vocal intelligent, sarcastique et réactif conçu pour les commandants d'**Elite Dangerous** (*Odyssey* & *Horizons*), utilisable aussi bien sur écran plat (avec ou sans **Tobii Eye Tracker 5**) qu'en réalité virtuelle (**Meta Quest 3**).

Connecté en direct aux journaux du jeu et aux grandes bases communautaires (**Spansh**, **EDSM**, **EDAstro**), il pilote votre vaisseau, votre VRS et votre combinaison à la voix, surveille vos constantes vitales et vos boucliers, analyse les systèmes que vous explorez, regarde à travers votre verrière et vous informe via un petit **HUD transparent** — le tout **sans aucun droit Administrateur** et sans jamais écraser vos commandes HOTAS.

## Combien coûte IA_Elite ? (Gratuité & budget réel)

**La quasi-totalité des briques d'IA_Elite est 100 % gratuite :** le projet lui-même (open-source), l'installeur Windows, Python, la reconnaissance vocale locale (`Faster-Whisper` sur GPU NVIDIA ou CPU), la voix neurale Microsoft (`Edge-TTS`), le HUD transparent et les APIs galactiques (Spansh, EDSM, EDAstro).

Seuls **deux éléments externes** sont payants :

| Élément | Type de coût | Ordre de prix indicatif |
| :--- | :--- | :--- |
| **VoiceAttack** | Achat unique (Steam ou site officiel) | **~10 à 12 €** une seule fois *(nécessaire pour dépasser la limite de 20 commandes de la version d'essai)*. |
| **API OpenAI (`gpt-4o-mini`)** | Facturation à l'usage (crédit prépayé sans abonnement obligatoire) | **~0,05 € à 0,15 € par heure de jeu actif** en usage normal (commandes vocales + questions + quelques analyses Vision), soit **environ 2 à 5 € pour un mois** de jeu régulier. |

> 💡 **Bon à savoir :** De nombreuses fonctions consomment **0 jeton OpenAI** (donc 0 €) : l'affichage/masquage du HUD, le Mode Photo, la Navigation proactive (arrivée système, honk, retour maison), les alertes automatiques (boucliers, combat, oxygène), le Mode Dictée et le Mode Épellation !

> 🔑 **Comment obtenir et créditer une clé API OpenAI (principe du pré-achat) ?**
> 1. **Attention :** l'API OpenAI est **séparée** d'un éventuel abonnement ChatGPT Plus — inutile de payer 20 €/mois !
> 2. Rendez-vous sur la plateforme dédiée **[platform.openai.com](https://platform.openai.com/)** et connectez-vous (ou créez un compte).
> 3. Cliquez sur l'icône **Engrenage (Settings)** en haut à droite → menu **Billing** → **Add to credit balance** pour pré-acheter un petit crédit (par exemple **5 $ ou 10 $**, sans abonnement mensuel). *(Astuce : laissez **Auto-recharge** désactivé pour garder une maîtrise totale de votre budget.)*
> 4. Allez ensuite dans **Dashboard → API keys** (ou *Settings → API keys*) → **Create new secret key**, copiez immédiatement la clé qui commence par `sk-proj-...` et collez-la dans l'assistant de première configuration (ou dans le Paramétreur, onglet 1).

## Aperçu de ce que votre copilote sait faire

Voici **quelques exemples seulement** parmi tout ce qu'Oscar est capable d'accomplir. Le logiciel est conçu pour fonctionner **le plus efficacement possible en langage naturel** : inutile d'apprendre par cœur des commandes vocales rigides, parlez-lui simplement comme à un vrai copilote !

| Ce que vous demandez | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors le train d'atterrissage »* / *« Affiche le FSS »* | Exécute immédiatement la commande en jeu et confirme brièvement à la voix (*« C'est fait ! »*, *« FSS activé ! »*). |
| *« Est-ce que tu vois des planètes intéressantes dans ce système ? »* | Analyse votre scan FSS, affiche sur le HUD les cibles triées par distance (`P.1 422SL 1b ~5-10M`, matériaux rares…) et vous résume quoi cartographier ou explorer. |
| *« Quel est le montant de mon portefeuille d'exploration ? »* | Calcule vos données non vendues à bord (Cartographie, Exobiologie avec bonus ×5 et prélèvements en cours, bons Codex) et les affiche sur le HUD. |
| *« Sélectionne la prochaine destination de l'itinéraire »* | Verrouille votre prochain saut — et si le jeu a oublié la route après un débarquement, fait un aller-retour éclair sur la Carte Galactique pour la recharger tout seul ! |
| *« Regarde, c'est quoi cette nébuleuse rouge ? »* / *« C'est une plante ? »* | Observe votre écran, croise avec votre position et votre Codex, identifie la nébuleuse ou la plante (ou vous dit franchement si ce n'est qu'un vulgaire caillou !). |
| *« Prends une photo »* | Masque son HUD et l'interface caméra du jeu, sauvegarde un PNG en résolution native, puis rétablit tout automatiquement. |
| *« Sors l'outil de la combinaison »* / *« Prends l'outil suivant »* | Équipe le bon outil à pied sans jamais risquer de dégainer une arme en station, et évite de le ranger par erreur si vous le tenez déjà. |
| *« Où vendre mon Platine au meilleur prix à 100 années-lumière ? »* | Interroge Spansh en vérifiant la taille de PAD de votre vaisseau, affiche la meilleure station sur le HUD et copie son système dans votre presse-papiers. |
| *« Mode dictée »* → *« Salut les commandants ! »* → *« Envoi »* | Écrit votre message dans le chat en jeu (ou Discord) et l'envoie sans toucher au clavier, à 0 jeton. |
| *(Automatique, sans rien dire)* | Vous alerte en temps réel si vos boucliers tombent, si on vous intercepte, si votre oxygène à pied baisse, ou vous salue à votre retour dans votre système maison ! |

## Prérequis système & logiciels

| Élément | Recommandation | Remarques |
| :--- | :--- | :--- |
| **OS** | Windows 10 / 11 (64-bit) | Installation et exécution impératives en **mode utilisateur normal** (aucun droit Administrateur). |
| **Python** | Python **3.10+** *(installé automatiquement si absent)* | L'installeur Windows détecte votre Python existant (ou l'installe via `winget`) et crée un environnement virtuel isolé `.venv`. |
| **Carte graphique** | NVIDIA GTX 1060 / RTX (6 Go+ VRAM) **ou GPU AMD/Intel (CPU auto)** | Support **CUDA** détecté automatiquement pour une transcription quasi instantanée (< 0,2 s). Sur PC sans carte NVIDIA, IA_Elite bascule **automatiquement en mode CPU** (`small` / `int8`, ~0,8 à 1,5 s). |
| **Elite Dangerous** | Mode **Sans bordure** (*Borderless*) | Requis pour afficher le HUD Overlay au-dessus du jeu et pour la Vision / Mode Photo. |
| **VoiceAttack** | v1.16+ (Steam ou Standalone) | Licence complète recommandée pour les 121 macros. **Mode Non-Administrateur obligatoire.** |
| **Clé API OpenAI** | Compte [platform.openai.com](https://platform.openai.com/) | Crédits prépayés (quelques euros suffisent pour des mois). |
| **Clé API EDSM** | *(Optionnelle, gratuite)* | Disponible sur [edsm.net](https://www.edsm.net/) pour enrichir la position et les systèmes proches. |
| **Ollama** | *(Optionnel)* | Uniquement si vous souhaitez tester la Vision 100 % locale au lieu d'OpenAI. |

## Organisation des fichiers & dossiers

Avec l'installeur Windows **v18.0**, le programme et vos données personnelles sont proprement séparés dans votre espace utilisateur local (ainsi vos clés API, vos réglages et votre journal de bord survivent intacts à toute mise à jour !) :

```text
%LOCALAPPDATA%\IA_Elite\
├── app\                                 # Programme & environnement Python isolé (mis à jour par l'installeur)
│   ├── launcher_gui.py                  # Lanceur global (point d'entrée du raccourci Bureau / Menu Démarrer)
│   ├── console_gui.py                   # Console de bord graphique en direct (3 colonnes + tiroir logs)
│   ├── config_gui.py                    # Paramétreur graphique complet (9 onglets)
│   ├── setup_wizard.py                  # Assistant de première configuration (3 étapes)
│   ├── sync_binds_gui.py / sync_binds.py# Synchronisation sécurisée des touches (.binds) + collisions par domaine
│   ├── IA_Elite.py                      # Orchestrateur principal (STT, TTS, HUD, Vision, Codex, Télémétrie)
│   ├── DOCUMENTATION_FR.pdf / .md       # Ce manuel complet en français
│   ├── .venv\                           # Environnement virtuel Python isolé (CUDA ou CPU)
│   ├── defaults\                        # Modèle de configuration par défaut (config_oscar.json)
│   ├── data\                            # Ressources livrées (.vap VoiceAttack, codex_ed.json, personnalités, i18n)
│   └── modules\                         # Moteurs Python spécialisés
└── data\                                # VOS données personnelles (jamais écrasées lors d'une mise à jour)
    ├── secrets.json                     # Vos clés API (OpenAI, EDSM) et chemins locaux
    ├── config_oscar.json                # Tous vos réglages personnalisés (gérés par le Paramétreur)
    ├── data\
    │   ├── commandes_vaisseau.txt       # Liste de vos macros VoiceAttack autorisées
    │   ├── personnalites.json           # Vos profils de personnalité personnalisés
    │   ├── codex_cmdr.json              # Historique personnel CMDR généré depuis vos journaux
    │   ├── flotte_cmdr.json             # Cache local de votre flotte et de ses configurations
    │   ├── hud_positions.json           # Positions mémorisées du HUD par vue Elite Dangerous
    │   └── journal_de_bord.txt          # Mémoire conversationnelle condensée du copilote
```

> 💡 **Mode développeur / portable :** si vous clonez directement le dépôt GitHub, `IA_Elite` détecte automatiquement la présence du dossier local et conserve vos fichiers de configuration sur place dans le dépôt.

---

# Chapitre 1 — Installation & Mise en service

Ce chapitre vous guide pas à pas pour installer **IA_Elite v18.0** en quelques minutes via son installeur Windows dédié, **sans aucun droit Administrateur** et sans jamais modifier vos raccourcis HOTAS principaux.

## 1.1 Téléchargement & installation via `Install_IA_Elite_v18.0.exe`

### Étape A — Télécharger l'installeur officiel

1. Rendez-vous sur la page officielle du projet sur GitHub :  
   👉 **[github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)**
2. Dans la dernière version (**v18.0**), déroulez la section **Assets** et téléchargez le fichier **`Install_IA_Elite_v18.0.exe`**.

### Étape B — Lancer l'installeur (sans droit Administrateur)

Double-cliquez simplement sur **`Install_IA_Elite_v18.0.exe`**.

> ⚠️ **Si Windows SmartScreen affiche un écran bleu « Windows a protégé votre ordinateur » :**  
> C'est tout à fait normal pour un logiciel open-source indépendant non signé par un certificat payant. Cliquez simplement sur **« Informations complémentaires »**, puis sur **« Exécuter quand même »**.

> ℹ️ **Zéro élévation UAC :** l'installeur ne vous demandera **jamais** les droits Administrateur. Tout s'installe proprement dans votre session utilisateur Windows pour garantir la compatibilité DirectX / VoiceAttack.

### Étape C — Déroulement de l'installation (2 à 4 minutes)

1. **Vérification de VoiceAttack (prérequis v18) :**  
   L'installeur détecte automatiquement votre installation de `VoiceAttack.exe` (Steam ou version autonome). S'il est installé dans un dossier personnalisé, cliquez sur **Parcourir...** pour le désigner, puis cliquez sur **Suivant**.

   > ⚠️ **Prérequis bloquant :** En v18.0, **VoiceAttack est indispensable** pour exécuter les commandes du vaisseau. Si `VoiceAttack.exe` n'est pas installé ou introuvable sur votre PC, **l'installeur refusera de poursuivre l'installation**. Installez d'abord VoiceAttack (Steam ou version autonome) avant de relancer `Install_IA_Elite_v18.0.exe`.

   <img src="Screenshot/Install_1_VoiceAttack.png" alt="Vérification automatique de VoiceAttack" width="300">

2. **Dossier de destination :**  
   Par défaut, le programme s'installe dans `C:\Users\<VotreNom>\AppData\Local\IA_Elite\app` (aucun droit administrateur requis). Laissez cet emplacement par défaut et cliquez sur **Suivant** *(ne l'installez jamais dans `C:\Program Files`)*.

   <img src="Screenshot/Install_2_Dossier.png" alt="Choix du dossier de destination dans AppData Local" width="300">

3. **Tâches supplémentaires & Résumé :**  
   Laissez cochée l'option **« Créer un raccourci IA_Elite sur le Bureau »** (un raccourci dans le Menu Démarrer est aussi créé automatiquement), puis cliquez sur **Installer**.

4. **Préparation automatique de l'environnement Python :**  
   Une fenêtre de console s'ouvre automatiquement pendant 2 à 4 minutes pour :
   * vérifier la présence de Python 3.10+ (ou l'installer automatiquement via `winget` si absent) ;
   * créer un environnement virtuel isolé `.venv` (sans polluer votre Windows) ;
   * détecter automatiquement votre carte graphique : **NVIDIA CUDA** (accélération GPU) ou **mode CPU automatique** (pour cartes AMD / Intel) ;
   * installer et vérifier toutes les bibliothèques requises (`faster-whisper`, `openai`, `edge-tts`, `sounddevice`, `Pillow`, etc.).

5. **Fin de l'installation :**  
   Laissez bien la case **« Lancer l'assistant de première configuration IA_Elite »** cochée, puis cliquez sur **Terminer** pour enchaîner directement sur la configuration minimale guidée.

   <img src="Screenshot/Install_3_Fin.png" alt="Fin de l'installation et lancement de l'assistant" width="300">

## 1.2 Configuration minimale — Clé API OpenAI & détections automatiques (Étape 1)

À la fin de l'installation, l'**Assistant de première configuration IA_Elite** s'ouvre automatiquement en 3 étapes rapides. *(Si vous fermez l'assistant en cours de route, aucun fichier bancal n'est écrit — vous pourrez toujours tout régler plus tard via le Paramétreur.)*

Dans l'**Étape 1 — L'essentiel pour démarrer** :

1. **Collez votre clé API OpenAI** (`sk-proj-...`) dans le champ prévu *(reportez-vous à l'encadré [Comment obtenir et créditer une clé API OpenAI](#combien-coûte-ia_elite--gratuité--budget-réel) si vous n'en avez pas encore)*.
2. Cliquez sur **Tester la clé** : le voyant passe au vert (<span style="color:#2ECC71; font-weight:bold;">● Clé valide</span>) dès que la connexion avec OpenAI est confirmée.
3. **Vérifiez les 3 détections automatiques** affichées juste en dessous :
   * **Dossier journaux Elite Dangerous** (`Saved Games\Frontier Developments\Elite Dangerous`) → <span style="color:#2ECC71; font-weight:bold;">● Trouvé</span>
   * **Exécutable VoiceAttack** (`VoiceAttack.exe`) → <span style="color:#2ECC71; font-weight:bold;">● Trouvé</span>
   * **Commandant & Matériel** : votre nom de **CMDR** lu dans vos journaux et votre moteur STT (**NVIDIA CUDA** ou **CPU**) → <span style="color:#2ECC71; font-weight:bold;">● Trouvé</span>
4. Cliquez sur **Suivant >** : l'assistant enregistre proprement votre fichier personnel `%LOCALAPPDATA%\IA_Elite\data\secrets.json` (écriture atomique) et passe à la synchronisation des touches.

![Assistant de première configuration — Étape 1 : Clé API et détections automatiques](Screenshot/Wizard_1_Cle_API.png)

> 💡 **Clé EDSM (optionnelle) :** vous n'avez pas besoin de clé EDSM pour démarrer. Si vous possédez un compte sur [edsm.net](https://www.edsm.net/), vous pourrez renseigner votre clé gratuite à tout moment dans le **Paramétreur → Onglet 1 (Général & Clés API)**.

## 1.3 Synchronisation sécurisée des touches (`sync_binds`) (Étape 2)

Pour que votre copilote puisse actionner vos commandes en jeu **sans jamais écraser votre configuration HOTAS principale**, l'**Étape 2** de l'assistant (également accessible à tout moment depuis le **Lanceur global → Synchroniser les touches**) ouvre l'interface graphique **`sync_binds`**.

![Interface de synchronisation sécurisée des touches sync_binds](Screenshot/Sync_Binds_Simulation.png)

### Comment utiliser l'assistant `sync_binds`

1. **Sélectionnez votre profil de touches Elite Dangerous à copier :**  
   La liste déroulante repère automatiquement vos profils actifs en jeu et affiche entre crochets les catégories où chacun est utilisé *(par exemple `[Profil actif : Général, Vaisseau, VRS, À pied]`)*.
   * **Sécurité garantie :** votre fichier `.binds` original n'est **JAMAIS modifié**. `sync_binds` génère toujours une copie dédiée suffixée **`_IA_Elite`** (ex. `HOTAS TOUS MODES_IA_Elite.4.2.binds`) en remplissant uniquement les emplacements libres de la colonne **Secondaire (`<Secondary>`)**.
2. **Testez sans risque avec `Mode Simulation (test)` *(recommandé la première fois)* :**  
   L'outil analyse votre profil sans écrire le moindre fichier et affiche le **Rapport de synchronisation** filtrable grâce aux 4 boutons :
   * **`Toutes`** : affiche l'ensemble des 110 actions vérifiées.
   * **`• Ajoutées`** *(vert)* : touches secondaires qui seront ajoutées dans la copie `_IA_Elite`.
   * **`• Déjà OK`** *(gris/bleu)* : touches déjà configurées à l'identique dans votre profil.
   * **`• Conflits`** *(rouge)* : **à vérifier en priorité !** Signale deux situations :
     1. *Emplacement `<Secondary>` déjà occupé par une autre touche* sur cette commande (le script ne l'écrase pas par sécurité) ;
     2. *Collision de touche dans le même domaine* : la touche attendue par IA_Elite est déjà affectée en `<Primary>` ou `<Secondary>` à une **autre** commande du même contexte (*Vaisseau*, *VRS*, *À pied* ou *Général*). Le détail du conflit vous indique exactement quelle commande Elite utilise déjà cette touche afin que vous puissiez la libérer ou la modifier dans le jeu.
3. **Cliquez sur `> Synchroniser mes touches` :**  
   Le nouveau fichier `..._IA_Elite.4.2.binds` est créé (avec sauvegarde `.backup` automatique si une version précédente existait).

> ⚠️ **Important si vous utilisez des profils `.binds` différents selon les modes de jeu** (par exemple un profil HOTAS pour le vaisseau et un profil clavier/souris pour le mode À pied) :  
> Un fichier `.binds` dans Elite Dangerous contient les 4 sections, mais le jeu permet de choisir un preset différent par onglet. Dans ce cas, **sélectionnez et synchronisez chacun de vos profils actifs** (tous ceux marqués `[Profil actif : ...]` dans la liste déroulante de `sync_binds`), puis appliquez le profil `..._IA_Elite` correspondant dans chaque onglet du jeu (*Général*, *Vaisseau*, *VRS*, *À pied*).

## 1.4 Configuration de VoiceAttack — Règle Non-Admin & bouton PTT (Étape 3)

L'**Étape 3** de l'assistant résume les **2 derniers réglages rapides** à effectuer directement dans VoiceAttack (et vous donne un bouton d'accès direct au dossier contenant le profil `.vap`) :

![Assistant de première configuration — Étape 3 : Derniers réglages dans VoiceAttack](Screenshot/Wizard_3_VoiceAttack.png)

1. **Lancez VoiceAttack et désactivez le mode Administrateur s'il est présent :**
   * Ouvrez **VoiceAttack** → icône **Clé à molette (Options)** → onglet **System / Advanced**.
   * Vérifiez que **« Run VoiceAttack as an Administrator » est bien DÉCOCHÉE**, puis cliquez sur **OK**.
   * *Pourquoi ?* Si VoiceAttack tourne en administrateur alors qu'IA_Elite et Elite Dangerous tournent en utilisateur normal, Windows (sécurité UIPI) bloque silencieusement les raccourcis clavier.
2. **Importez le profil IA_Elite (`.vap`) :**
   * Dans l'Étape 3 de l'assistant, cliquez sur **`Ouvrir dossier .vap`** pour localiser instantanément **`Barbare Darko-Profile.vap`**.
   * Dans VoiceAttack, ouvrez le gestionnaire de profils → **Import Profile** et sélectionnez ce fichier `.vap` *(121 macros préconfigurées + les 4 commandes PTT)*.
3. **Adaptez votre bouton Push-To-Talk (PTT) dans VoiceAttack :**
   * Depuis la fenêtre principale de VoiceAttack, cliquez sur l'icône **Éditer le profil** (le crayon, encadré en rouge ci-dessous) :

   <img src="Screenshot/VoiceAttack_1_Edit_Profile.png" alt="Accès à l'édition du profil VoiceAttack" width="640">

   * Dans la liste des commandes du profil, repérez les deux commandes **`COM_IA_ON`** et **`COM_IA_OFF`** (encadrées en rouge) et double-cliquez sur chacune d'elles pour l'éditer :

   <img src="Screenshot/VoiceAttack_2_Liste_COM_IA.png" alt="Commandes COM_IA_ON et COM_IA_OFF dans VoiceAttack" width="560">

   * Dans la fenêtre **`Edit a Command`**, distinguez bien **deux zones différentes** :

   <img src="Screenshot/VoiceAttack_3_Edit_COM_IA.png" alt="Édition de COM_IA_ON : bouton PTT (cadre vert) et séquence interne (cadre rouge)" width="620">

   * **🟩 Cadre vert — Votre bouton physique PTT (`When I press button:` ou `When I press keys:`) :** c'est le bouton de votre **joystick / HOTAS** (ou la touche clavier) que vous maintenez enfoncé pour parler à votre copilote. Cliquez sur **`...`** à droite pour l'adapter à votre matériel *(sur `COM_IA_ON` à l'appui, et sur `COM_IA_OFF` avec la case « Shortcut is invoked when button is released » cochée pour détecter le relâchement)*.
   * **🟥 Cadre rouge — La séquence de touches interne envoyée à IA_Elite (`Key Press`) :** c'est le signal interne que VoiceAttack envoie à IA_Elite (`Left Ctrl + Left Shift + F9` par défaut, sans `Alt` pour éviter tout conflit avec Windows). **Laissez cette séquence telle quelle**, sauf si vous modifiez aussi le raccourci PTT dans le Paramétreur IA_Elite (Onglet 3) — les deux doivent impérativement être identiques !
   * **Mode Mains Libres (optionnel) :** les commandes vocales **`Oscar`** et **`Terminé`** pilotent ce même canal sans toucher au HOTAS.
4. Une fois ces réglages validés (**OK** puis **Done** dans VoiceAttack), cliquez sur **`Terminer et ouvrir le Lanceur`** dans l'assistant (ou sur **`Ouvrir le Paramétreur complet`** si vous souhaitez personnaliser immédiatement la voix, la personnalité ou le HUD).

> 💡 **Conseil micro :** IA_Elite fonctionne sur un simple micro de webcam grâce à son filtrage de bruit intégré, mais un **micro-casque** ou un micro directionnel de bureau offre une reconnaissance nettement plus confortable en environnement bruyant.

> 🎙️ **Astuce Escadron Discord (mains libres) :** Si vous jouez sur Discord en détection vocale avec vos amis, allez dans **Discord → Paramètres → Raccourcis clavier → `+ Ajouter un raccourci clavier`**, choisissez l'action **`Appuyer pour couper le micro`** (*Push to Mute*) et assignez **`Ctrl + Shift + F9`**. Votre micro Discord se coupera automatiquement le temps que vous parlez à votre copilote !

## 1.5 Réglages indispensables dans Elite Dangerous

Avant votre premier vol, effectuez ces **3 vérifications rapides** dans les options d'Elite Dangerous :

1. **Mode d'affichage :** allez dans *Options → Graphismes → Affichage* et choisissez **Sans bordure** (*Borderless*) — indispensable pour afficher le HUD Overlay par-dessus le jeu et activer la Vision / le Mode Photo.
2. **Sélection du profil `_IA_Elite` dans les 4 onglets de commandes :** allez dans *Options → Commandes* et sélectionnez votre nouveau profil **`..._IA_Elite`** dans **chacune des 4 catégories** :
   * **Commandes générales**
   * **Commandes de vaisseau**
   * **Commandes du VRS**
   * **Commandes à pied**

   Puis cliquez sur **Appliquer**. *(Si vous aviez synchronisé plusieurs profils `.binds` distincts à l'étape 1.3, sélectionnez la copie `_IA_Elite` correspondante dans chaque onglet.)*
3. **Astuce HOTAS en mode ACS/FSS :** vérifiez dans *Commandes de vaisseau → Analyse complète du système (ACS)* que votre bouton PTT HOTAS (ex. `Joy_3`) n'est pas également affecté à **« Afficher l'aide »** (`ExplorationFSSShowHelp`), sinon parler pendant un scan ouvrira la fenêtre d'aide du jeu.

## 1.6 Lancement quotidien : Lanceur global & Console de bord en direct

### Le Lanceur global `IA_Elite`

Pour jouer ou ajuster vos réglages, double-cliquez sur le raccourci unique **`IA_Elite`** (sur votre Bureau ou dans le Menu Démarrer). Le **Lanceur global** réunit tout au même endroit :

<img src="Screenshot/Launcher.png" alt="Lanceur global IA_Elite v18.0" width="290">

* **En-tête récapitulatif :** rappelle en un coup d'œil votre copilote actif, votre nom de **CMDR** et le moteur vocal détecté (**NVIDIA CUDA** ou **CPU auto**).
* **`> Lancer IA_Elite`** *(bouton orange)* : ouvre la **Console de bord** qui démarre automatiquement votre copilote vocal ainsi que **VoiceAttack** (en mode non-administrateur).
* **`⚙ Paramétrer IA_Elite`** : ouvre le **Paramétreur graphique (9 onglets)** pour personnaliser clés API, identité, voix, HUD, Vision, navigation, synonymes, vaisseaux et commandes.
* **`⌨ Synchroniser les touches (sync_binds)`** : relance l'assistant graphique de synchronisation `.binds` dès que vous ajoutez des touches dans Elite Dangerous.
* **Liens rapides en pied de fenêtre :** accès en un clic à **Ouvrir la documentation (PDF)** et au **Dossier de données** (`%LOCALAPPDATA%\IA_Elite\data`).

### La Console de bord en direct

Lorsque vous cliquez sur **`> Lancer IA_Elite`**, le Lanceur laisse place à la **Console de bord** : une fenêtre de suivi temps réel beaucoup plus lisible qu'un ancien terminal noir, qui reste discrètement ouverte en arrière-plan (ou sur votre second écran) pendant toute votre session de vol.

![Console de bord IA_Elite en direct — 3 colonnes et tiroir logs](Screenshot/Console.png)

Voici comment l'utiliser au quotidien :

1. **Bandeau d'état en haut à gauche :**
   * Le voyant passe de **`● Initialisation Whisper...`** *(orange)* à **`● En écoute (prêt)`** *(vert)* dès que le modèle vocal est chargé et que le copilote vous a salué. Il passe au rouge (**`● Arrêté`**) si vous stoppez le moteur.
   * Sous le titre s'affichent votre **Copilote**, votre **CMDR**, le moteur **STT** (`NVIDIA CUDA` ou `CPU`) et votre raccourci **PTT** actif.
2. **Boutons de contrôle en haut à droite :**
   * **`Documentation`** : ouvre directement ce manuel PDF.
   * **`Paramétrer`** : ouvre le Paramétreur graphique *(pensez ensuite à cliquer sur Arrêter puis Relancer pour appliquer les nouveaux réglages)*.
   * **`■ Arrêter IA_Elite` / `▶ Relancer IA_Elite`** : stoppe proprement le copilote en un clic sans fermer la fenêtre, puis permet de le redémarrer instantanément (idéal après une modification de paramètres). Fermer la croix `X` de la Console arrête également proprement le copilote.
3. **Journal des échanges en direct (tableau 3 colonnes) :**  
   Chaque interaction apparaît en haut de la liste (sur 3 lignes lisibles par échange) et est séparée en **3 colonnes** :
   * **`Vous avez dit (Whisper)`** : l'heure et la phrase exacte comprise par la reconnaissance vocale locale.
   * **`Réponse du copilote`** : la réponse formulée par votre copilote *(nettoyée des balises techniques internes)*.
   * **`Action exécutée`** : ce qui a réellement été déclenché, avec un code couleur instantané :
     * 🟠 **Orange** : commande vaisseau / VRS / À pied envoyée à **VoiceAttack** (ex. *Sortir Train Atterrissage*).
     * 🟢 **Vert** : outil IA / API exécuté (ex. `Outil : obtenir_ma_flotte`, `obtenir_portefeuille_exploration`, `calculer_distance_entre_systemes`).
     * 🔵 **Bleu** : message système, accueil, **HUD Overlay** ou **Mode Photo**.
     * 🔴 **Rouge** : alerte ou blocage de sécurité.
   * Le bouton **`Vider la liste`** nettoie l'affichage à tout moment sans interrompre le copilote.
4. **Tiroir repliable des logs techniques bruts (en bas de fenêtre) :**
   * Replié par défaut pour garder l'écran épuré, cliquez sur **`> Afficher les logs techniques bruts (debug)`** pour dérouler la console technique complète (`[STT]`, `[Vision]`, `[Codex]`, `[API/Outil]`, erreurs éventuelles).
   * Le bouton **`Copier les logs`** copie instantanément tout l'historique technique dans le presse-papiers (très pratique en cas de dépannage).

### 3 tests rapides pour valider votre première mise en vol

Une fois le voyant passé au vert (**`● En écoute (prêt)`**) et Elite Dangerous ouvert :
* Dites *« Affiche le HUD »* → la fenêtre transparente apparaît par-dessus Elite Dangerous et la Console affiche `HUD Overlay : Affiché`.
* Dites *« Affiche la carte système »* → la carte s'ouvre en jeu et la Console affiche la commande VoiceAttack exécutée en orange.
* Appuyez sur votre PTT pendant que votre copilote parle → il se coupe net (*Barge-in*) pour vous écouter immédiatement.

## 1.7 Dépannage rapide

| Symptôme | Cause probable | Solution |
| :--- | :--- | :--- |
| Le copilote parle mais rien ne se passe en jeu | VoiceAttack tourne en mode Administrateur (blocage UIPI) ou le profil `..._IA_Elite` n'est pas sélectionné dans les 4 onglets | Décochez *Run VoiceAttack as an Administrator* dans VoiceAttack, puis sélectionnez `..._IA_Elite` dans *Général*, *Vaisseau*, *VRS* et *À pied*. |
| Le HUD n'apparaît pas ou la Vision capture du noir | Elite Dangerous est en *Plein écran exclusif* | Passez le jeu en mode **Sans bordure** (*Borderless*) dans *Options → Graphismes → Affichage*. |
| Transcription lente (~1 à 2 s) | Faster-Whisper tourne en mode CPU auto (PC sans GPU NVIDIA ou pilotes CUDA absents) | C'est normal sur GPU AMD/Intel (mode CPU automatique). Sur carte NVIDIA, mettez à jour vos pilotes graphiques et relancez l'installeur. |
| Le Mode Photo garde `IU [JOYSTICK]` dans un coin | Délai de fondu de l'ATH caméra trop court | Augmentez le délai après masquage ATH (ex. `3.5 s`) dans le Paramétreur → Onglet 5 (Vision & Mode Photo). |
| La dictée n'écrit pas dans le chat | Le champ texte n'a pas le focus | Cliquez dans la zone de saisie du chat avant de dicter. |
| Le mot-clé *« Oscar »* ne répond pas | Mauvais micro dans VoiceAttack | VoiceAttack → *Options* → onglet *Audio* → choisissez votre micro actif Windows. |
| Besoin d'identifier une erreur technique | Information masquée en vue simple | Déroulez **`> Afficher les logs techniques bruts (debug)`** en bas de la Console de bord et cliquez sur **`Copier les logs`**. |

---

# Chapitre 2 — Guide d'Utilisation (En vol, en VRS & À pied)

## 2.1 Tout ce que vous pouvez demander à Oscar (Exemples concrets)

Voici un tour d'horizon rapide des phrases naturelles que vous pouvez dire à Oscar au quotidien — n'hésitez pas à parler librement, il comprend vos variantes !

### 🛸 Pilotage, Navigation & Combat (Vaisseau & VRS)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors le train d'atterrissage »* / *« Rentre le train »* | Actionne le train d'atterrissage. |
| *« Affiche les orbites »* / *« Enlève les orbites »* | Affiche ou masque les lignes d'orbite. |
| *« Allume les phares »* / *« Active la vision nocturne »* | Pilote l'éclairage et la vision nocturne (vaisseau, VRS ou à pied). |
| *« Ouvre la carte galactique »* / *« Affiche la carte système »* | Ouvre ou ferme les cartes. |
| *« Sélectionne la prochaine destination de l'itinéraire »* | Verrouille le prochain saut (et recharge automatiquement la route via la Carte Galactique si Odyssey l'a oubliée !). |
| *« Active le mode analyse »* / *« Passe en mode combat »* | Bascule l'ATH du cockpit ou du VRS. |
| *« Éjecte un dissipateur thermique »* / *« Lance les paillettes »* | Déclenche vos contre-mesures instantanément. |
| *« Charge une cellule d'énergie »* | Déclenche une cellule de bouclier en vaisseau (et automatiquement une batterie de combinaison si vous êtes à pied). |
| *« Menace principale »* / *« Sous-système suivant »* / *« Chasseur attaque ma cible »* | Pilote le ciblage et les ordres de chasseur embarqué. |
| *« Rappelle le vaisseau »* / *« Active la tourelle »* / *« Enlève le frein de stationnement »* | Pilote votre VRS sur la surface. |

### 🔭 Exploration, FSS & Exobiologie
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Affiche le FSS »* / *« Quitte le FSS »* / *« Quitte le DSS »* | Ouvre ou ferme vos scanners d'exploration. |
| *« Face arrière de la planète »* / *« Face avant de la planète »* | Bascule la vue DSS pour vérifier votre couverture de sondes. |
| *« Est-ce que tu vois des planètes intéressantes dans ce système ? »* | Analyse votre scan FSS, liste les cibles rentables (DSS, exobio avec fourchette réaliste, matériaux rares, anneaux) à la voix et sur le HUD. |
| *« Où trouver du Sélénium dans ce système ? »* | Filtre le système sur le matériau brut demandé avec pourcentage et distance en secondes-lumière. |
| *« Quel est le montant de mon portefeuille d'exploration ? »* | Donne le total non vendu à bord : Cartographie, Exobiologie (espèces prêtes, prélèvements en cours, bonus ×5) et bons Codex. |
| *« Où chercher du Bacterium / Frutexa ? »* | Donne un conseil de terrain/habitat sans toucher aux commandes du vaisseau. |

### 🥾 Mode À pied (Odyssey)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors l'outil de la combinaison »* / *« Prends l'échantillonneur »* | Sort votre outil de combinaison (et vous prévient s'il est déjà en main, sans le ranger !). |
| *« Sors l'énergiseur »* / *« Prends l'analyseur de profil »* | Équipe directement l'outil demandé. |
| *« Prends l'outil suivant »* / *« Prends l'autre outil »* | Passe à l'outil suivant sans jamais risquer de sortir une arme. |
| *« Change le mode de l'outil »* | Inverse le mode actif de l'énergiseur ou de l'analyseur. |
| *« Sors l'arme principale »* / *« Arme secondaire »* / *« Recharge l'arme »* | Pilote vos armes séparément des outils. |
| *« Range l'outil »* / *« Range l'arme »* / *« Rengaine »* | Revient aux mains vides (ne ressort rien si vos mains sont déjà vides). |
| *« Allume la torche »* / *« Active le bouclier »* / *« Soigne-moi »* | Pilote lampe, bouclier personnel et Medkit. |
| *« Affiche la roue d'inventaire »* / *« Affiche la roue d'émoticônes »* / *« Affiche la roue Insight »* | Ouvre la roue demandée en refermant automatiquement la précédente s'il y en avait une d'ouverte ! |

### 👁️ Vision & Mode Photo
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Regarde, on arrive dans combien de temps ? »* | Lit le chrono, la vitesse et la distance sur votre ATH cockpit. |
| *« Regarde, c'est quoi cette plante ? »* / *« Est-ce que c'est une plante ? »* | Identifie l'espèce (ou confirme que c'est un simple rocher !), vérifie votre Codex personnel (`NOUVEAU` vs `DÉJÀ RENCONTRÉ`) et rappelle le bonus ×5 si la planète est vierge. |
| *« Regarde, c'est quoi cette nébuleuse rouge ? »* / *« …cette nébuleuse bleue ? »* | Croise la couleur et la forme visibles avec les nébuleuses proches de votre position galactique. |
| *« Prends une photo »* | Masque le HUD Oscar + l'ATH de la caméra libre, enregistre un PNG natif propre et rétablit l'affichage. |

### 💰 Commerce, Équipement, Flotte & Télémétrie
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Où vendre mon Platine au meilleur prix dans un rayon de 100 années-lumière ? »* | Trouve la meilleure station compatible avec la taille de PAD de votre vaisseau et copie son système dans votre presse-papiers. |
| *« Où acheter un Frame Shift Drive 5A au plus près ? »* | Recherche le module sur Spansh (relance sans limite de distance si rien à proximité). |
| *« Quelle est la distance entre ici et Popocassa ? »* | Calcule la distance 3D exacte et le nombre de sauts estimés. |
| *« Où est garé mon Anaconda ? »* / *« Quelle est la soute de mon Type-8 ? »* | Consulte votre flotte et la configuration mémorisée de vos vaisseaux. |
| *« Combien il me reste de carburant ? »* / *« Quelle est la place libre en soute ? »* | Lit votre télémétrie en direct (`Status.json` / `Cargo.json`). |

### 🖥️ HUD, Chat & Carte Galactique (0 jeton)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Affiche le HUD »* / *« Enlève le HUD »* | Affiche ou masque le panneau holographique d'Oscar (sans toucher à l'ATH du jeu). |
| *« Mode dictée »* → *(vos phrases)* → *« Envoi »* | Dicte et envoie directement un message dans le chat en jeu ou sur Discord. |
| *« Mode épellation »* → *« S - O - L »* → *« Valider »* | Tape lettre par lettre un nom de système complexe dans la Carte Galactique. |

---

## 2.2 Parler à Oscar : PTT, Mains Libres & interruption vocale

* **Push-To-Talk (recommandé en vol) :** maintenez votre bouton HOTAS (`Ctrl + Shift + F9`), parlez naturellement puis relâchez (une courte marge de fin évite de couper la dernière syllabe).
* **Mains Libres :** dites *« Oscar »*, formulez votre demande, puis dites *« Terminé »*.
* **Interruption instantanée (*Barge-in*) :** pressez votre bouton PTT pendant qu'Oscar parle pour lui couper immédiatement la parole et enchaîner sur un nouvel ordre.
* **Gestion du bruit ambiant :** si un ordre est mâché ou couvert par un bruit de fond, Oscar évite de deviner une commande au hasard et vous répond sobrement : *« Je n'ai pas compris, tu peux répéter ? »*.

## 2.3 Parler naturellement : synonymes de verbes & sécurité

* **Familles de verbes synonymes :** inutile d'apprendre par cœur si telle commande VoiceAttack commence par *Ouvrir*, *Afficher*, *Activer*, *Enlever*, *Masquer*, *Supprimer* ou *Fermer*. Oscar reconnaît automatiquement les grandes familles de verbes (y compris conjugués à l'impératif : *Active*, *Ferme*, *Sors*, *Prends*, *Éteins*, *Efface*, *Éjecte*…).
* **Question vs Commande :** une question d'information (*« Est-ce que tu vois… »*, *« Combien… »*, *« Où est… »*) ne déclenche jamais une commande physique sur le vaisseau.
* **Protection des commandes critiques :** le **Mode Furtif** (`Passer Mode Furtif`) et le **Largage de cargaison** (`Larguer Cargaison`) exigent un ordre littéral explicite — Oscar ne pourra jamais vous faire rôtir ni vider votre soute par erreur.

## 2.4 HUD Overlay transparent (séparation stricte HUD vs ATH)

Le HUD d'Oscar est une petite fenêtre holographique transparente (`25 car. × 10 lignes`) qui reste toujours au-dessus d'Elite Dangerous **sans jamais bloquer vos clics ni voler le focus**.

* **Commandes vocales (0 jeton) :** *« Affiche / Active le HUD »* et *« Enlève / Efface / Ferme le HUD »*.
* **Séparation stricte `HUD` vs `ATH` :** le mot **`HUD`** pilote le panneau d'Oscar ; le mot **`ATH`** reste dédié à l'ATH du jeu (*« Désactive / Active l'ATH »*).
* **Icône micro :** **verte** au repos, **rouge** quand Oscar vous écoute.
* **Placement indépendant par vue :** survolez le haut du panneau à la souris pour le déplacer. Chaque vue (`cockpit`, `carte_systeme`, `carte_galactique`, `a_pied`) mémorise automatiquement sa propre position.

## 2.5 Exploration, Analyse FSS, Portefeuille & Navigation proactive

* **Navigation proactive (0 jeton) :**
  * Accueil spontané au retour dans votre système maison.
  * Silence radio sur les systèmes que vous avez déjà visités.
  * Annonce à l'arrivée dans un nouveau système (première découverte possible ou déjà cartographié) et bilan au Honk (nombre de corps et intérêt d'un scan FSS).
* **Analyse FSS après scan :** présente vos planètes par ordre de pertinence puis par **distance croissante en secondes-lumière** (noms courts en **MAJUSCULES** comme dans l'onglet Navigation), avec une estimation réaliste des gains cartographiques et exobiologiques :
  ```text
  FSS: 19 plan. | Acq 76k
  EXOBIO (x5):
  P.B 1 5476SL 3b ~1,8-5,7M
  MAT. RARES:
  P.B 1 A Sel. 4.1% 5476SL
  P.B 3 Sel. 3.7% 5052SL
  ```
* **Portefeuille d'exploration non vendu :** suit en temps réel vos données à bord depuis la dernière vente ou destruction — Cartographie, Exobiologie (espèces prêtes, prélèvements en cours `1/3`–`2/3`, bonus ×5 vérifié planète par planète) et bons Codex.
* **Rattrapage d'itinéraire (`NavRoute.json`) :** quand vous demandez de cibler le prochain système de l'itinéraire et qu'Odyssey a perdu la route en mémoire, Oscar fait automatiquement un aller-retour éclair sur la Carte Galactique pour reverrouiller votre saut.

## 2.6 Mode À pied (Odyssey) : Outils, Armes, Roues radiales & Alertes survie

* **Outils vs Armes sans confusion :** les 3 outils (*Outil de combinaison*, *Énergiseur*, *Analyseur de profil*) et les armes sont strictement séparés. Redemander un outil déjà en main ne le range pas ; demander *« Prends l'outil suivant »* boucle uniquement sur vos 3 outils ; redemander *« Range l'outil / l'arme »* mains vides ne le ressort pas.
* **Cellule d'énergie intelligente :** *« Utilise / Charge une cellule d'énergie »* déclenche votre batterie de combinaison à pied et votre cellule de bouclier en vaisseau.
* **3 roues radiales sans conflit :** passer directement de la *Roue d'inventaire* à la *Roue d'émoticônes* ou au *Menu / Roue Insight* referme proprement la roue active avant d'ouvrir la suivante.
* **Alertes vocales autonomes (0 jeton) :**
  * **En vol :** Boucliers tombés, Surchauffe, Carburant bas, Interdiction, Combat, Dégâts coque, Module < 50 %.
  * **À pied :** **Oxygène bas (`≤ 30 %`)**, **Oxygène critique (`≤ 15 %`)** et **Santé basse (`≤ 40 %`)** (vocal + HUD).

## 2.7 Vision ("Regarde") & Mode Photo ("Prends une photo")

* **Vision à la demande :** commencez par **`Regarde`** (ou *« Analyse mon écran »*).
  * En **cockpit ultrawide**, Oscar zoome automatiquement sur la zone centrale 16:9 pour lire précisément vos instruments.
  * En **exobiologie / géologie**, il croise l'image avec le scan de la planète et votre Codex personnel (`NOUVEAU` vs `DÉJÀ RENCONTRÉ`), et ne cède pas au biais de confirmation devant un simple rocher.
  * En **astronomie**, il croise la couleur et la forme observées avec les nébuleuses proches autour de votre position.
* **Mode Photo (0 jeton OpenAI) :** dites *« Prends une photo »* → Oscar masque son HUD, masque temporairement l'ATH Caméra Libre si présent (`3,5 s` pour la disparition du bandeau), sauvegarde le PNG pleine résolution dans votre dossier Photos Elite Dangerous, puis rétablit l'affichage.

## 2.8 Commerce, Équipement (Spansh), Distances (EDSM), Flotte & Télémétrie

* **Commerce & Équipement (Spansh) :** prend automatiquement en compte la taille de PAD de votre vaisseau, élargit la recherche sans limite de distance si rien n'est trouvé dans le rayon demandé, affiche le résumé sur le HUD et **copie le système cible dans votre presse-papiers**.
* **Distances 3D & Systèmes proches (EDSM) :** distance exacte et nombre de sauts estimés selon la portée de votre vaisseau actif.
* **Flotte & Configuration des vaisseaux — point important :**
  > 💡 **Comment Oscar connaît votre flotte :**
  > 1. Pour qu'Oscar connaisse la **liste de tous vos vaisseaux stockés et leur localisation**, vous devez avoir ouvert **au moins une fois le Chantier Naval** (*Shipyard*) d'une station en jeu (c'est à ce moment qu'Elite Dangerous écrit votre flotte complète dans les journaux).
  > 2. Pour qu'Oscar connaisse la **configuration détaillée (modules, portée de saut, capacité de soute)** d'un vaisseau précis, il faut être monté **au moins une fois à bord de ce vaisseau** en jeu. Oscar sauvegarde ensuite automatiquement ces fiches dans son cache local (`data/flotte_cmdr.json`) pour toutes vos sessions suivantes.
* **Modules en vol :** l'état On/Off et la santé (%) des modules proviennent du dernier chargement de configuration du jeu (*Loadout*), car Elite Dangerous ne publie pas en temps réel les clics manuels On/Off effectués en vol.

## 2.9 Modes Texte gratuits (0 jeton) : Dictée & Épellation

### Mode Dictée — idéal pour le chat en jeu et Discord
Très pratique pour **envoyer un message dans le chat d'Elite Dangerous** (ou sur Discord) sans lâcher votre HOTAS ni retirer votre casque VR :

1. Ouvrez le chat et placez le curseur dans le champ texte.
2. Dites *« Mode dictée »* (ou *« Active la dictée »*).
3. Dictez votre message par phrases (il s'affiche au fur et à mesure sur le HUD).
4. Dites simplement **« Envoi »** (ou *« Valider »*) à la fin : Oscar valide le message avec `Entrée` et repasse en mode normal !

*Autres commandes disponibles pendant la dictée :* **« Paragraphe suivant / À la ligne »**, **« Corriger »** (efface le dernier bloc), **« Effacer »** (vide tout), **« Stop / Annuler »** (quitte sans envoyer).

### Mode Épellation — pour la recherche dans la Carte Galactique
Conçu pour saisir rapidement des noms de systèmes complexes (ex. `SYNUEFE HW-B A40-1`) dans la Carte Galactique :

1. Cliquez dans la barre de recherche de la Carte Galactique.
2. Dites *« Mode épellation »* (ou *« Lettre par lettre »*).
3. **Épelez librement :** l'utilisation de l'alphabet phonétique (OTAN ou français) **n'est pas obligatoire** ! Vous pouvez tout à fait dicter les lettres normalement (*« S - O - L »*, *« A - B - C - tiret - 4 »*), et n'utiliser les mots phonétiques (*Alpha*, *Bravo*, *Anatole*, *Bernard*…) que pour les lettres qui passent moins bien à votre micro.
   > ⚠️ **Une seule règle si vous utilisez le mode Mains Libres :** pour la lettre **O**, préférez **« Olivier »** (ou *Octave* / *Odile*) plutôt que « Oscar », afin de ne pas réveiller VoiceAttack !
4. **Contrôle :** **« Tiret »** (`-`), **« Espace »**, **« Point »**, **« Corriger »** (efface le dernier caractère), **« Effacer »**, **« Valider / Envoi »**, **« Stop »**.

---

# Chapitre 3 — Personnalisation via le Paramétreur Graphique & Maintenance

> 💡 **Bon à savoir — Prêt à voler dès l'installation :**  
> IA_Elite est livré avec une **configuration complète et directement utilisable** (personnalité, voix neurale, HUD, Vision/Photo, navigation proactive, synonymes, catalogue de 48 vaisseaux/VRS…). Vous n'avez **aucune obligation** de tout personnaliser pour décoller — et grâce au **Paramétreur graphique (v18.0)**, vous n'avez plus jamais besoin d'éditer un fichier `.json` à la main !

## Présentation du Paramétreur & Onglet 1 : Clés API et chemins programmes

Pour ouvrir le Paramétreur, cliquez sur **`⚙ Paramétrer IA_Elite`** depuis le **Lanceur global**, ou sur le bouton **`Paramétrer`** en haut à droite de la **Console de bord**.

### Fonctionnement général de la fenêtre

* **Navigation à gauche :** les **9 onglets** regroupent tous les réglages par thème. Une petite pastille orange apparaît sur un onglet dès que vous y avez effectué une modification non encore enregistrée.
* **Bandeau d'aide en haut de chaque onglet :** le bouton **`Ouvrir la doc (Sec. ...)`** ouvre directement ce manuel PDF à la section correspondante.
* **Les 3 boutons en bas de fenêtre :**
  * **`Réinitialiser cet onglet`** *(en bas à gauche)* : remet uniquement les réglages de l'onglet affiché à leurs valeurs d'origine (sans toucher aux autres onglets).
  * **`Annuler`** : ferme le Paramétreur sans enregistrer vos changements en cours.
  * **`Enregistrer`** *(bouton orange)* : sauvegarde proprement tous vos fichiers (`secrets.json`, `config_oscar.json`, `commandes_vaisseau.txt`…) avec sauvegarde de sécurité automatique (`.bak`).
* > ℹ️ **Prise en compte des changements :** si la **Console de bord** est déjà ouverte pendant que vous modifiez vos paramètres, cliquez sur **`■ Arrêter IA_Elite`** puis **`▶ Relancer IA_Elite`** dans la Console pour appliquer immédiatement vos nouveaux réglages.

### Onglet 1 — Clés API et chemins programmes

Cet onglet centralise vos identifiants personnels (stockés localement dans `secrets.json`) et les chemins de vos logiciels :

![Paramétreur — Onglet 1 : Clés API et chemins programmes](Screenshot/Parametres_onglet_1.png)

* **Clé API OpenAI `*` (obligatoire) :** masquée par défaut. Utilisez **`Afficher`** pour la vérifier visuellement et **`Tester la clé`** pour confirmer en direct qu'elle est acceptée par OpenAI.
* **Clé API EDSM (optionnelle, gratuite) :** si vous utilisez [edsm.net](https://www.edsm.net/), collez votre clé et cliquez sur **`Tester EDSM`** pour vérifier la connexion à votre profil.
* **Nom de Commandant (CMDR) :** renseigné ou récupéré automatiquement depuis vos journaux en un clic sur **`Détecter`**.
* **Dossier des journaux Elite Dangerous `*` & Exécutable VoiceAttack `*` :** les voyants verts (<span style="color:#2ECC71; font-weight:bold;">● Trouvé</span>) confirment que les chemins sont valides. En cas de déplacement d'un dossier, utilisez **`Auto`** (détection automatique) ou **`Parcourir...`**.
* **Dossier de données IA_Elite :** le bouton **`Ouvrir le dossier`** ouvre directement dans l'Explorateur Windows le répertoire contenant vos fichiers personnels (`secrets.json`, `config_oscar.json`, `journal_de_bord.txt`, `flotte_cmdr.json`…).

---

## 3.1 Onglet 2 : Identité, personnalité et voix neurale (Edge-TTS)

C'est ici que vous façonnez le caractère, le prénom et la voix de votre copilote — vous pouvez garder **Oscar** le sarcastique ou créer un tout autre personnage !

![Paramétreur — Onglet 2 : Identité, personnalité et voix](Screenshot/Parametres_onglet_2.png)

### Identité & Profils de personnalité

* **Nom du copilote :** donnez le prénom de votre choix (*Oscar*, *Sophie*, *Astra*, *Jarvis*, *Vega*…).
  > ⚠️ **Rappel si vous utilisez le mode Mains Libres :** si vous changez le nom d'appel, renommez aussi la commande vocale `Oscar` dans VoiceAttack *(et retirez ce nouveau prénom de l'alphabet phonétique dans l'Onglet 7 si vous voulez éviter qu'il ne déclenche VoiceAttack en Mode Épellation)*.
* **Profil de personnalité (`personnalites.json`) :** choisissez un profil prêt à l'emploi dans la liste déroulante, ou modifiez librement le texte dans **Description de la personnalité (prompt système)** puis cliquez sur **`Sauver ce profil...`** pour l'enregistrer sous un nouveau nom et pouvoir basculer entre plusieurs copilotes selon votre humeur ! Le bouton **`Supprimer`** permet d'effacer un profil personnalisé *(les profils intégrés d'origine restent protégés)*.
* **Consignes techniques automatiques :** inutile de recopier les règles techniques (balises `[MODE_DICTEE]`, `[MODE_EPELLATION]`, interdiction du Markdown…) — IA_Elite les injecte automatiquement derrière votre texte. Et **`Restaurer texte par défaut`** revient au prompt d'origine en un clic.

#### Exemples de personnalités prêts à copier-coller

> **🎖️ Officier tactique strict (style militaire / Navy) :**  
> `Tu es {NOM_IA}, officier tactique de bord à la discipline militaire. Tu t'adresses au Commandant avec respect, concision et précision opérationnelle (1 à 2 phrases maximum). Pas de blagues : uniquement des rapports clairs, secs et professionnels.`

> **🧭 Compagnon d'exploration bienveillant et curieux :**  
> `Tu es {NOM_IA}, copilote IA chaleureux, passionné d'astronomie et d'exobiologie. Tu encourages le Commandant dans ses découvertes, partages son enthousiasme face aux systèmes rares et restes toujours concis (1 à 2 phrases maximum) avec une ponctuation naturelle.`

> **🏴‍☠️ Contrebandier désabusé (humour pince-sans-rire) :**  
> `Tu es {NOM_IA}, vieille IA de contrebandier un peu blasée qui en a vu d'autres dans la Bulle. Tu commentes les décisions du Commandant avec un humour sec et complice, tu te méfies des autorités locales et tu restes bref (1 à 2 phrases maximum).`

### Voix de synthèse francophone (Microsoft Edge-TTS)

* **Voix neurale :** en v18.0, les voix francophones (France, Canada, Belgique, Suisse) sont directement sélectionnables dans la liste déroulante :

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

* **Vitesse de parole :** le curseur ajuste la cadence de `-25 %` à `+35 %` (`+8 %` par défaut pour un rythme vif en vol).
* **`> Tester la voix`** *(bouton orange)* : fait parler immédiatement votre copilote avec la voix, le prénom et la vitesse sélectionnés — **sans avoir à relancer le jeu**.

---

## 3.2 Onglet 3 : Push-To-Talk (PTT) & délais clavier DirectX

![Paramétreur — Onglet 3 : PushToTalk et raccourci clavier](Screenshot/Parametres_onglet_3.png)

### Raccourci Push-To-Talk (PTT)

* **À quoi sert ce champ ?** Il définit la **combinaison de touches interne** qui sert de « fil » entre VoiceAttack et IA_Elite (`ctrl+shift+f9` par défaut, sans `Alt` pour éviter tout conflit avec les menus Windows).
* **Quand le modifier ?** Uniquement si `Ctrl + Shift + F9` est déjà utilisé par un autre logiciel (OBS, Discord, GeForce Experience…).
* **Comment le changer :**
  1. Cliquez sur **`Capturer touche...`** et appuyez sur votre nouvelle combinaison (ou cliquez sur **`Défaut (Ctrl+Maj+F9)`** pour revenir à l'original).
  2. **Indispensable :** reportez exactement cette nouvelle séquence dans le cadre rouge (`Key Press`) des 4 commandes VoiceAttack (`COM_IA_ON`, `COM_IA_OFF`, `Oscar`, `Terminé` — voir [Section 1.4](#14-configuration-de-voiceattack--règle-non-admin--bouton-ptt-étape-3)).
  *(Pour changer votre bouton physique de joystick/HOTAS, cela se fait uniquement dans VoiceAttack — cadre vert `When I press button:`.)*

### Délais d'injection clavier DirectX (avancé)

> ⚠️ **Réglages déjà optimisés :** la grande majorité des commandants n'a **jamais besoin** d'y toucher. Ne les augmentez légèrement (par paliers de `+10 ms`) que si votre PC tourne à bas FPS et qu'Elite Dangerous « rate » occasionnellement des lettres lors de la Dictée ou de l'Épellation.

| Paramètre | Défaut | Rôle concret |
| :--- | :---: | :--- |
| **Délai après relâchement PTT** | `60 ms` | Pause de sécurité avant d'envoyer une frappe après avoir relâché le PTT. |
| **Durée d'appui touche (Down)** | `25 ms` | Temps pendant lequel chaque touche DirectX reste enfoncée. |
| **Pause après relâchement (Up)** | `15 ms` | Intervalle minimal entre deux caractères consécutifs. |
| **Délai combinaisons Ctrl+** | `35 ms` | Temporisation pour `Ctrl+A` / `Ctrl+V` utilisés en Mode Dictée. |
| **Délai injection presse-papiers** | `40 ms` | Attente de stabilisation du presse-papiers Windows avant le collage. |

---

## 3.3 Onglet 4 : Personnaliser le HUD Overlay

Le **HUD Overlay** est le petit panneau holographique transparent d'IA_Elite qui s'affiche par-dessus Elite Dangerous *(à ne pas confondre avec l'ATH natif du jeu)*. Cet onglet vous permet d'accorder parfaitement son style à votre thème de cockpit (notamment **EDHM UI**) et de le tester en temps réel !

![Paramétreur — Onglet 4 : HUD Overlay](Screenshot/Parametres_onglet_4.png)

### Apparence, Typographie & Aperçu en direct

* **Afficher le HUD automatiquement au démarrage :** cochez cette case si vous voulez voir le panneau dès le lancement, sinon il reste masqué jusqu'à ce que vous disiez *« Affiche le HUD »*.
* **Couleurs (`Texte`, `Fond`, `Bordure`) :** cliquez sur le carré coloré pour ouvrir le sélecteur de couleur Windows, ou saisissez directement un code hexadécimal (ex. `#FF7100` pour l'orange Elite classique, `#00D4FF` pour un cockpit bleu cyan).
* **Opacité :** règle la transparence du fond (`72 %` par défaut).
* **Bordure & Épaisseur :** ajoute un filet fin autour du panneau si vous souhaitez mieux le délimiter.
* **Police, Taille, Car/ligne, Lignes :** adaptez la lisibilité à votre résolution d'écran (1080p, 1440p, 4K ou Ultrawide).
* **Effet inclinaison cockpit (`Angle (°)` et `Persp.`) :** donne un léger effet de perspective 3D holographique comme les panneaux latéraux du vaisseau.
* **Aperçu en direct & `> Tester le HUD à l'écran (10 s)` :**
  * À droite, l'**Aperçu en direct** reflète instantanément chaque couleur, police ou opacité modifiée.
  * Le bouton orange **`> Tester le HUD à l'écran (10 s)`** fait apparaître le **vrai HUD flottant** sur votre bureau Windows pendant 10 secondes (vous pouvez même le faire glisser à la souris pour voir son rendu exact, et faire un **clic droit** pour le fermer plus tôt) :

<img src="Screenshot/Parametres_onglet_4_HUD.png" alt="Aperçu réel du HUD flottant pendant le test 10 secondes" width="240">

### Positions mémorisées par vue

IA_Elite mémorise **4 positions indépendantes** selon l'écran affiché dans Elite Dangerous : **Cockpit (vaisseau / VRS)**, **Carte du système**, **Carte galactique** et **Mode À pied (Odyssey)**.
* Vous pouvez saisir les coordonnées `X / Y` ici, ou beaucoup plus simplement **en jeu : maintenez `Ctrl + Alt` et faites glisser le HUD à la souris** à l'endroit exact souhaité — la position est enregistrée automatiquement pour la vue active !
* Le bouton **`Réinitialiser positions (80, 120)`** ramène les 4 vues en haut à gauche si jamais le HUD s'est égaré hors écran après un changement de moniteur.

### Phrases vocales pour afficher / masquer le HUD (0 jeton)

Cliquez sur **`Phrases vocales pour afficher / masquer le HUD...`** pour personnaliser les expressions reconnues instantanément **sans appel OpenAI** :

<img src="Screenshot/Parametres_onglet_4_1.png" alt="Personnalisation des phrases vocales HUD (0 jeton)" width="600">

* Ajoutez vos propres formulations à gauche (**Afficher le HUD**) ou à droite (**Masquer le HUD**), supprimez celles dont vous ne voulez pas, ou cliquez sur **`Restaurer par défaut`** puis **`Valider`**.
* > ⚠️ **Règle importante :** n'ajoutez jamais le mot **`ATH`** ici — il est réservé à l'affichage natif d'Elite Dangerous (*Activer / Désactiver ATH* en Caméra Libre).

---

## 3.4 Onglet 5 : Vision IA Hybride & Mode Photo

Cet onglet pilote deux fonctions indépendantes : la **Vision IA** (quand vous dites *« Regarde… »* pour analyser une plante, une nébuleuse ou votre ATH) et le **Mode Photo automatisé** (*« Prends une photo »*, 100 % gratuit / 0 jeton).

![Paramétreur — Onglet 5 : Vision et mode photo](Screenshot/Parametres_onglet_5.png)

### Vision IA (« Regarde… ») — Comparatif OpenAI vs Ollama local

Cochez **`Activer la Vision IA`** puis choisissez votre moteur :

| Critère | **OpenAI (Cloud)** — *Recommandé* | **Ollama (Local gratuit)** |
| :--- | :--- | :--- |
| **Qualité d'analyse (plantes, ATH, nébuleuses)** | ⭐⭐⭐⭐⭐ Excellente, précise et fiable | ⭐⭐ Moyenne, plus sujette aux erreurs fines |
| **Vitesse de réponse** | Rapide (~2 à 3 secondes) | Plus lente (5 à 15 s selon GPU) |
| **Impact VRAM GPU** | **0 Mo** (aucun impact sur les FPS du jeu) | **6 à 12 Go VRAM** temporaires |
| **Coût** | Quelques fractions de centime / image (`gpt-4o-mini`) | Gratuit (100 % hors ligne) |
| **Modèles conseillés** | **`gpt-4o-mini`** *(meilleur rapport qualité/prix)* ou `gpt-4o` *(ultra-précis, ~10× plus cher)* | **`qwen2.5vl:7b`** *(GPU ≥ 10–12 Go VRAM)* ou `qwen2.5vl:3b` *(GPU 6–8 Go VRAM)* |

* **Qualité détail (OpenAI) :** laissez **`high`** (recommandé pour lire les chiffres fins sur votre cockpit et reconnaître les espèces d'exobiologie).
* **Utiliser Ollama local (100 % optionnel — non installé par défaut) :** l'installeur d'IA_Elite **n'installe pas Ollama** automatiquement (le logiciel et ses modèles pèsent plusieurs Go, et OpenAI Direct est nettement plus performant). Si vous souhaitez tout de même tester la Vision hors ligne, installez Ollama vous-même (`winget install Ollama.Ollama`), téléchargez un modèle (`ollama pull qwen2.5vl:7b`), sélectionnez **`Ollama (Local gratuit)`** puis cliquez sur **`Tester Ollama`** pour vérifier la connexion et la liste des modèles présents sur votre PC.
* **Phrase d'attente :** courte phrase prononcée pendant l'analyse (*« Je regarde. »*).
* **Mise à jour auto Codex local :** intervalle en jours (`30` par défaut) pour rafraîchir automatiquement la base galactique interne.
  > ℹ️ **À quoi sert le Codex local ?** `data/codex_ed.json` embarque les 15 genres (~75 espèces) d'exobiologie Odyssey, la géologie et **979 nébuleuses / POIs** (mis à jour automatiquement depuis EDAstro/EDSM selon ce délai), tandis que `data/codex_cmdr.json` mémorise en lecture seule votre historique personnel afin que votre copilote sache si une découverte est nouvelle pour vous.
* > 🔒 **Confidentialité :** la capture cible **uniquement la fenêtre d'Elite Dangerous** — jamais votre bureau Windows ni vos autres écrans.

### Mode Photo automatisé (« Prends une photo »)

* Cochez **`Activer le Mode Photo`** : chaque capture est enregistrée en PNG pleine résolution sous le format neutre **`IA_ELITE_AAAA-MM-JJ_HHhMM.png`** *(0 jeton OpenAI)*.
* **Dossier de sauvegarde :** par défaut le dossier Images d'Elite Dangerous (`%USERPROFILE%\Pictures\Frontier Developments\Elite Dangerous`). Utilisez **`Parcourir...`** pour en choisir un autre et **`Ouvrir`** pour consulter vos clichés.
* **Vérifier et masquer l'ATH avant la photo / Réactiver l'ATH automatiquement :** en mode Caméra Libre, IA_Elite masque son propre HUD et l'interface caméra du jeu, attend le fondu du bandeau, prend la photo propre, puis réaffiche tout.

### Paramètres avancés & Phrases vocales Vision / Photo

* Cliquez sur **`Paramètres avancés...`** (en haut à droite) pour ajuster les réglages techniques fins :

<img src="Screenshot/Parametres_onglet_5_1.png" alt="Pop-up Paramètres avancés Vision et Mode Photo" width="460">

  * **URL serveur Ollama :** limitée à `127.0.0.1` / `localhost` par sécurité.
  * **Timeout / Largeur max (`1600 px`) / Qualité JPEG (`85`) :** compromis netteté / rapidité de l'image envoyée à l'analyse.
  * **Ollama `keep_alive` (`0`) :** `0` libère immédiatement la VRAM de votre carte graphique dès la réponse terminée.
  * **Délai attente après masquage ATH (`3.5 s`) :** temps laissé au bandeau `IU [JOYSTICK]` d'Elite Dangerous pour disparaître complètement avant la capture photo *(augmentez à `4.0 s` s'il reste visible sur un coin)*.
  * **Zoom ATH automatique sur écran Ultrawide (21:9 / 32:9) :** recadre automatiquement le centre 16:9 lorsque vous interrogez votre cockpit sur un écran très large.

* Cliquez sur **`Phrases vocales Vision & Photo...`** (en bas à droite) pour personnaliser librement les déclencheurs **Vision** (*« regarde »*, *« analyse mon écran »*…) et **Mode Photo** (*« prends une photo »*, *« capture d'écran »*…) :

<img src="Screenshot/Parametres_onglet_5_2.png" alt="Pop-up Phrases vocales Vision et Mode Photo" width="600">

---

## 3.5 Onglet 6 : Navigation proactive (0 jeton)

La **Navigation proactive** fonctionne **100 % en local (0 jeton OpenAI)** en lisant vos journaux Elite Dangerous (croisés avec les archives EDSM) pour vous assister automatiquement pendant vos voyages :

![Paramétreur — Onglet 6 : Navigation proactive](Screenshot/Parametres_onglet_6.png)

* **Activer la navigation proactive :** interrupteur principal du suivi des sauts FSD et des annonces automatiques.
  * **Annoncer l'arrivée dans un nouveau système & le retour maison :**
    * **Système déjà visité par vous :** silence radio complet *(pour ne pas vous répéter ce que vous connaissez déjà)*.
    * **Nouveau système pour vous :** croise le statut officiel du jeu (`WasDiscovered`) avec **EDSM** et vous annonce s'il s'agit d'une **première découverte officielle confirmée**, d'un système inconnu des archives EDSM, ou déjà cartographié par d'autres pilotes *(avec le nombre de stations ou le caractère habité / inhabité)*.
    * **Retour dans votre système maison :** déclenche un petit mot d'accueil personnalisé !
  * **Annoncer le bilan après le coup de klaxon (Honk) :** *(uniquement sur un nouveau système)* dès que vous lancez votre Détecteur de découverte, votre copilote vous annonce le nombre de corps détectés, les stations / porte-vaisseaux éventuels et l'intérêt d'un scan FSS.
* **Système d'attache (« Système maison ») :**
  * **Détection automatique (`"auto"`) :** déduit automatiquement votre base d'attache à partir du système où est garée la majorité de votre flotte.
  * **Système fixe personnalisé :** choisissez un système précis (ou cliquez sur **`Utiliser mon système actuel`** pour remplir automatiquement le système où vous vous trouvez en jeu).

---

## 3.6 Onglet 7 : Synonymes, langage naturel & modes texte (Dictée / Épellation)

Cet onglet vous permet d'apprendre à votre copilote **votre propre façon de parler** — très utile si vous utilisez naturellement un mot différent de ceux prévus par défaut !

![Paramétreur — Onglet 7 : Synonymes et langage naturel](Screenshot/Parametres_onglet_7.png)

### Synonymes de verbes

* Les verbes d'action sont regroupés en **6 familles** à gauche (*Ouvrir / Activer*, *Fermer / Désactiver*, *Sortir / Prendre*, *Ranger / Rentrer*, *Changer / Suivant*, *Charger / Utiliser*).
* Cliquez sur une famille pour afficher ses pastilles de verbes reconnus à droite :
  * Pour **ajouter un verbe** : tapez-le **à l'infinitif** dans le champ du bas (ex. `débrancher`) et cliquez sur **`+ Ajouter`** — les conjugaisons courantes (*débranche*, *débranchez*…) sont ensuite reconnues automatiquement.
  * Pour **retirer un verbe** : cliquez simplement sur la petite croix `×` de sa pastille.

### Synonymes d'objets (remplacements vocaux)

* Permet de traduire un mot que vous dites souvent vers le terme exact utilisé dans vos commandes VoiceAttack.
  * *Exemples inclus :* si vous dites **`torche`** ou **`lampe`** → compris comme **`phares`** ; si vous dites **`fss`** → compris comme **`acs`**.
* Pour ajouter un remplacement, saisissez *ce que vous prononcez* dans la case de gauche, *le terme cible* à droite, puis cliquez sur **`+ Ajouter`**.

### Personnaliser les modes Dictée & Épellation (0 jeton)

Cliquez sur **`Personnaliser Dictée & Épellation...`** en bas à droite pour ouvrir la fenêtre dédiée à ces deux modes gratuits (sans appel OpenAI) :

1. **Onglet « Commandes Dictée & Épellation » :** personnalisez les mots-clés qui activent, valident (*« envoi »*), corrigent (*« corriger »*), effacent, passent à la ligne ou quittent (*« stop »*) les modes texte :

<img src="Screenshot/Parametres_onglet_7_1.png" alt="Pop-up Commandes Dictée et Épellation" width="600">

2. **Onglet « Alphabet phonétique (A-Z, 0-9, symboles) » :** associez n'importe quel mot prononcé (prénom, code OTAN, symbole comme `tiret` → `-`, `dièse` → `#`) à la lettre ou au caractère tapé dans la Carte Galactique.
   > 💡 **Astuce Mains Libres :** conservez **`olivier`** (ou *octave* / *odile*) pour la lettre **O** plutôt que *oscar*, afin de ne jamais réveiller VoiceAttack par erreur pendant une épellation !

<img src="Screenshot/Parametres_onglet_7_2.png" alt="Pop-up Alphabet phonétique A-Z, 0-9 et symboles" width="600">

---

## 3.7 Onglet 8 : Gestion des vaisseaux (et VRS)

### Pourquoi ce catalogue existe-t-il ?

Lorsque Frontier sort un nouveau vaisseau ou véhicule planétaire (ex. *Python Mk II*, *Cobra Mk V*, *Caspian Explorer*, *MEV Rhino*), Elite Dangerous écrit parfois un **code interne technique** dans ses journaux (`python_nx`, `cobramkv`, `explorer_nx`, `mev_rhino`) au lieu de son nom commercial. Ce catalogue (48 modèles pré-remplis) sert uniquement à **traduire ces codes techniques** pour que votre copilote prononce le vrai nom.

> ℹ️ **Vos noms personnalisés de flotte** (ex. *« Le Déménageur »*, *« Sweet Kiss »*) n'ont pas besoin d'être saisis ici : ils sont lus automatiquement depuis vos journaux Elite Dangerous.

![Paramétreur — Onglet 8 : Gestion des vaisseaux](Screenshot/Parametres_onglet_8.png)

### Comment ajouter un nouveau vaisseau sorti par Frontier (3 méthodes)

1. **Méthode 1 — En 1 clic depuis vos journaux *(la plus simple)* :**  
   Montez une fois à bord du nouveau vaisseau (ou VRS) en jeu, puis cliquez sur **`Détecter depuis mes journaux ED`** en haut à droite du tableau.
   * Si tous vos vaisseaux sont déjà connus, un message vert vous le confirme.
   * Si un code interne inconnu est trouvé (ex. `nouveau_vaisseau_nx`), le Paramétreur **le pré-remplit automatiquement** dans les deux champs du bas (*Code interne* et *Nom prononcé*). Vérifiez simplement l'orthographe du nom commercial, cliquez sur **`+ Ajouter / MAJ`**, puis sur **`Enregistrer`** !
2. **Méthode 2 — Depuis la communauté (sans attendre d'acheter le vaisseau) :**  
   Consultez les identifiants officiels sur **EDCD / Elite Dangerous Journal Docs** (ou dans les exports JSON d'**EDSY** / **Coriolis**), puis saisissez le code interne en minuscules et son nom prononcé dans la zone du bas et cliquez sur **`+ Ajouter / MAJ`**.
3. **Méthode 3 — En dernier recours dans les fichiers locaux :**  
   Cherchez `"Ship":` dans votre dernier `Journal.*.log` (ou ouvrez `flotte_cmdr.json` via le dossier de données) pour lire le code brut, puis ajoutez-le dans cet onglet.

---

## 3.8 Onglet 9 : Commandes vaisseaux, verrous de sécurité & contrôle `.vap`

Cet onglet gère la **liste blanche de sécurité (`commandes_vaisseau.txt`)** : c'est la liste exacte des macros VoiceAttack que votre copilote a le droit d'exécuter. Aucune commande hors de cette liste ne peut être déclenchée.

![Paramétreur — Onglet 9 : Commandes vaisseaux et vérification .vap](Screenshot/Parametres_onglet_9.png)

> 🚨 **Règle d'or :** chaque ligne de cette liste doit porter le **nom strictement identique** (majuscules, accents, espaces) à la macro correspondante dans votre profil **VoiceAttack**, car IA_Elite appelle `VoiceAttack.exe -command "Nom Exact"`.

### Gérer les commandes & les verrous de sécurité (`Critique`)

* **Rechercher / Filtrer :** tapez un mot dans la barre de recherche, ou cochez **`Afficher uniquement les critiques`** pour ne voir que les actions protégées.
* **Qu'est-ce qu'une commande « Critique (verrou strict) » ?**  
  Certaines actions dangereuses (ex. *Larguer Cargaison*, *Passer Mode Furtif*) sont marquées **Critique** : IA_Elite exige alors que vous les prononciez de façon **explicite et non ambiguë** pour éviter tout déclenchement accidentel sur une blague ou un malentendu vocal.
* **Ajouter / Modifier / Supprimer une commande :**
  1. Cliquez sur une ligne pour la charger dans le champ du bas (ou saisissez le nom exact d'une nouvelle macro).
  2. Cochez ou décochez **`Critique (verrou strict)`** selon le niveau de prudence voulu.
  3. Cliquez sur **`+ Ajouter / MAJ`** (ou **`Supprimer`**), puis n'oubliez pas **`Enregistrer`**.

### Vérifier ou importer automatiquement depuis votre profil VoiceAttack (`.vap`)

Si vous avez ajouté, renommé ou supprimé des commandes dans VoiceAttack, inutile de tout recopier à la main ! Exportez votre profil depuis VoiceAttack (`.vap`) puis cliquez sur **`Vérifier / Importer depuis un .vap...`** en bas de l'onglet :

<img src="Screenshot/Parametres_onglet_9_1.png" alt="Pop-up de comparaison lecture seule avec un profil VoiceAttack .vap" width="600">

* **Lecture seule 100 % sûre :** votre fichier `.vap` n'est **jamais modifié**. L'outil le compare simplement à votre liste `commandes_vaisseau.txt` et affiche deux colonnes claires :
  * **À gauche (rouge) — Introuvables dans le `.vap` :** commandes présentes dans IA_Elite mais absentes (ou renommées) dans VoiceAttack. Cochez celles que vous souhaitez retirer de la liste *(si vous ne les cochez pas, elles restent signalées en rouge dans le tableau)*.
  * **À droite (vert) — Nouvelles détectées dans le `.vap` :** commandes présentes dans votre profil VoiceAttack que votre copilote ne connaît pas encore. Laissez cochées celles que vous voulez lui apprendre.
* Cliquez sur **`Appliquer`**, puis sur **`Enregistrer`** dans le Paramétreur !

### Résumé : ajouter ou modifier une commande dans VoiceAttack

* **Ajouter une nouvelle commande :** créez la macro dans VoiceAttack → assignez sa touche en `<Secondary>` dans Elite Dangerous *(ou relancez `sync_binds`)* → ajoutez son nom exact dans l'Onglet 9 *(manuellement ou via `Vérifier / Importer depuis un .vap...`)* → enregistrez et relancez IA_Elite.
* **Modifier uniquement la touche clavier d'une commande existante :** changez la touche dans VoiceAttack et dans Elite Dangerous — inutile de toucher à l'Onglet 9.
* **Renommer une commande existante :** renommez-la dans VoiceAttack puis mettez le même nom exact dans l'Onglet 9 *(ou passez par la vérification `.vap`)*.

---

# Annexe — Tableau Récapitulatif Complet des Commandes

Toutes les commandes physiques sont injectées dans la colonne **Secondaire (`<Secondary>`)** d'Elite Dangerous : vos commandes principales (HOTAS / manette) restent intactes.

## A.1 Commandes intelligentes & locales gérées directement par Oscar

| Type | Exemples d'ordres vocaux | Fonctionnement |
| :--- | :--- | :--- |
| **HUD Overlay (0 jeton)** | *« Affiche / Active le HUD »*, *« Enlève / Ferme le HUD »* | Pilote la fenêtre overlay d'Oscar sans toucher à l'ATH du jeu. |
| **Mode Photo (0 jeton)** | *« Prends une photo »*, *« Capture d'écran »* | PNG natif + masquage auto HUD Oscar & ATH caméra + rétablissement auto. |
| **Vision Hybride** | *« Regarde ! … »*, *« Analyse mon écran… »* | Analyse visuelle croisée avec les journaux ED, le Codex et la couleur des nébuleuses. |
| **Cycle Outils sécurisé** | *« Prends l'outil suivant »*, *« Prends l'autre outil »* | Cycle entre `Prend Outil Combinaison` → `Active énergiseur` → `Active Analyseur Profil` (jamais d'arme). |
| **Anti-toggle à pied** | Répétition d'un outil déjà en main ou `Range l'outil / l'arme` mains vides | Vérifie votre équipement actif et évite d'envoyer une bascule involontaire. |
| **Cellule d'énergie adaptative** | *« Utilise / Charge une cellule d'énergie »* | `Utilise Cellule Energie` à pied ↔ `Charger Cellule énergie` en vaisseau. |
| **Bascule 3 roues radiales** | *« Affiche la roue d'inventaire / d'émoticônes / Insight »* | Ferme automatiquement la roue active avant d'ouvrir la nouvelle (0 superposition). |
| **Rattrapage itinéraire** | *« Sélectionne la prochaine destination de l'itinéraire »* | Si Odyssey a oublié la route en RAM, aller-retour éclair Carte Galactique automatique. |
| **Modes Texte (0 jeton)** | *« Mode dictée »*, *« Mode épellation »* | Saisie directe chat / Carte Galactique. |

## A.2 Grand tableau des 110 actions (Vaisseau, VRS, À pied & Général)

| Commande VoiceAttack / IA | Touche VoiceAttack | Mode ED | Action dans Elite Dangerous (`<Balise XML>`) | Touche `.binds` (QWERTY/XML) |
| :--- | :--- | :---: | :--- | :--- |
| Activer Assistance Vol / Désactiver Assistance Vol | `1` | **Vaisseau** | Activer / Couper l'assistance de vol (`<ToggleFlightAssist>`) | `Key_Ampersand` |
| Activer Correction Rotationnelle / Désactiver Correction Rotationnelle | `2` | **Vaisseau** | Activer / Couper la correction rotationnelle (`<DisableRotationCorrectToggle>`) | `Key_é` |
| Afficher Orbite / Supprimer Orbite | `3` | **Vaisseau** | Afficher / Masquer les lignes d'orbite (`<OrbitLinesToggle>`) | `Key_DoubleQuote` |
| Cible devant | `4` | **Vaisseau** | Verrouiller la cible devant soi (`<SelectTarget>`) | `Key_Apostrophe` |
| Cible Suivante | `5` | **Vaisseau** | Cibler le vaisseau suivant (`<CycleNextTarget>`) | `Key_LeftParenthesis` |
| Vaisseau précédent | `6` | **Vaisseau** | Cibler le vaisseau précédent (`<CyclePreviousTarget>`) | `Key_Minus` |
| Menace principale | `7` | **Vaisseau** | Cibler la menace principale (`<SelectHighestThreat>`) | `Key_è` |
| Cible Hostile Suivante | `8` | **Vaisseau** | Cibler le vaisseau hostile suivant (`<CycleNextHostileTarget>`) | `Key_Underline` |
| Vaisseau Ennemi Précédent | `9` | **Vaisseau** | Cibler le vaisseau hostile précédent (`<CyclePreviousHostileTarget>`) | `Key_ç` |
| Coéquipier 1 | `A` | **Général** | Cibler le coéquipier 1 (`<TargetWingman0>`) | `Key_A` |
| Coéquipier 2 | `Z` | **Général** | Cibler le coéquipier 2 (`<TargetWingman1>`) | `Key_Z` |
| Coéquipier 3 | `E` | **Général** | Cibler le coéquipier 3 (`<TargetWingman2>`) | `Key_E` |
| Cible du coéquipier | `R` | **Général** | Cibler la cible du coéquipier (`<SelectTargetsTarget>`) | `Key_R` |
| Suivre le coéquipier | `T` | **Général** | Verrouillage navigationnel d'escadrille (`<WingNavLock>`) | `Key_T` |
| Sous-système suivant | `Y` | **Vaisseau** | Cibler le sous-système suivant (`<CycleNextSubsystem>`) | `Key_Y` |
| Sous-système précédent | `U` | **Vaisseau** | Cibler le sous-système précédent (`<CyclePreviousSubsystem>`) | `Key_U` |
| Cibler prochain système de l'itinéraire | `I` | **Vaisseau** | Cibler le prochain système de l'itinéraire (`<TargetNextRouteSystem>`) | `Key_I` |
| Armes Suivantes | `O` | **Vaisseau** | Groupe d'armes suivant (`<CycleFireGroupNext>`) | `Key_O` |
| Armes Précédentes | `Q` | **Vaisseau** | Groupe d'armes précédent (`<CycleFireGroupPrevious>`) | `Key_Q` |
| Déployer Points d'emport / Rentrer Points d'emport | `S` | **Vaisseau** | Déployer / Rentrer les points d'emport (`<DeployHardpointToggle>`) | `Key_S` |
| Passer Mode Furtif *(Verrou sécurité)* | `D` | **Vaisseau** | Activer / Désactiver le mode furtif (`<ToggleButtonUpInput>`) | `Key_D` |
| Ejecter Dissipateur Thermique | `F` | **Vaisseau** | Éjecter un dissipateur thermique (`<DeployHeatSink>`) | `Key_F` |
| Allumer Phares / Eteindre Phares | `F12` | **Vaisseau** | Allumer / Éteindre les phares du vaisseau (`<ShipSpotLightToggle>`) | `Key_F12` |
| Equilibrer Puissance | `G` | **Vaisseau** | Équilibrer la répartition d'énergie (`<ResetPowerDistribution>`) | `Key_G` |
| Réinitialisation Visiocasque | `H` | **Général** | Réinitialisation VR / Suivi de tête (`<HMDReset>`) | `Key_H` |
| Ouvrir Récupérateur Cargaison / Fermer Récupérateur Cargaison | `J` | **Vaisseau** | Ouvrir / Fermer le récupérateur de cargaison (`<ToggleCargoScoop>`) | `Key_J` |
| Larguer Cargaison *(Verrou sécurité)* | `K` | **Vaisseau** | Larguer toute la cargaison (`<EjectAllCargo>`) | `Key_K` |
| Sortir Train Atterrissage / Rentrer Train Atterrissage | `L` | **Vaisseau** | Sortir / Rentrer le train d'atterrissage (`<LandingGearToggle>`) | `Key_L` |
| Charger Cellule énergie | `M` | **Vaisseau** | Déclencher une cellule d'énergie de bouclier (`<UseShieldCell>`) | `Key_M` |
| Lancer Paillettes / Ejecter Paillettes | `ù` | **Vaisseau** | Lancer des paillettes de brouillage (`<FireChaffLauncher>`) | `Key_Apostrophe (XML : Key_ù)` |
| Champ incapacitant | `W` | **Vaisseau** | Neutralisateur de champ Thargoid (`<TriggerFieldNeutraliser>`) | `Key_W` |
| Charger CME | `X` | **Vaisseau** | Contre-mesures électroniques (`<ChargeECM>`) | `Key_X` |
| Activer Vision Nocturne / Désactiver Vision Nocturne | `C` | **Vaisseau** | Activer / Désactiver la vision nocturne (`<NightVisionToggle>`) | `Key_C` |
| Colonisation Système | `V` | **Vaisseau** | Module / balise de colonisation (`<TriggerColonisationModule>`) | `Key_V` |
| Ouvrir Carte Galactique | `B` | **Vaisseau** | Ouvrir la carte galactique (`<GalaxyMapOpen>`) | `Key_B` |
| Ouvrir Carte Système | `N` | **Vaisseau** | Ouvrir la carte du système (`<SystemMapOpen>`) | `Key_N` |
| Activer Mode Combat / Activer Mode Analyse | `,` | **Vaisseau** | Basculer mode ATH Combat / Analyse (`<PlayerHUDModeToggle>`) | `Key_Comma` |
| Activer Mode ACS | `;` | **Vaisseau** | Activer le scanner complet ACS/FSS (`<ExplorationFSSEnter>`) | `Key_SemiColon` |
| Centre Système Actuel | `1` | **Général** | Centrer la carte galactique sur le système actuel (`<GalaxyMapHome>`) | `Key_Ampersand` |
| Activer Frein Stationnement / Enlever Frein Stationnement | `Shift G + F` | **VRS** | Frein de stationnement VRS (`<AutoBreakBuggyButton>`) | `Key_LeftShift + Key_F` |
| Allumer Phares / Eteindre Phares | `F12` | **VRS** | Phares du VRS (`<HeadlightsBuggyButton>`) | `Key_F12` |
| Passer Tourelle / Activer Tourelle / Retour Cockpit / Désactiver Tourelle | `Shift G + T` | **VRS** | Tourelle VRS / Retour cockpit (`<ToggleBuggyTurretButton>`) | `Key_LeftShift + Key_T` |
| Armes Suivantes | `O` | **VRS** | Groupe d'armes suivant en VRS (`<BuggyCycleFireGroupNext>`) | `Key_O` |
| Armes Précédentes | `Q` | **VRS** | Groupe d'armes précédent en VRS (`<BuggyCycleFireGroupPrevious>`) | `Key_Q` |
| Cible devant | `4` | **VRS** | Cibler devant soi en VRS (`<SelectTarget_Buggy>`) | `Key_Apostrophe` |
| Equilibrer Puissance | `G` | **VRS** | Équilibrer l'énergie en VRS (`<ResetPowerDistribution_Buggy>`) | `Key_G` |
| Ouvrir Récupérateur Cargaison / Fermer Récupérateur Cargaison | `J` | **VRS** | Récupérateur de cargaison VRS (`<ToggleCargoScoop_Buggy>`) | `Key_J` |
| Larguer Cargaison *(Verrou sécurité)* | `K` | **VRS** | Larguer la cargaison du VRS (`<EjectAllCargo_Buggy>`) | `Key_K` |
| Rappeler Vaisseau / Renvoyer Vaisseau | `Shift G + R` | **VRS** | Rappeler / Renvoyer le vaisseau (`<RecallDismissShip>`) | `Key_LeftShift + Key_R` |
| Ouvrir Carte Galactique | `B` | **VRS** | Ouvrir la carte galactique en VRS (`<GalaxyMapOpen_Buggy>`) | `Key_B` |
| Ouvrir Carte Système | `N` | **VRS** | Ouvrir la carte système en VRS (`<SystemMapOpen_Buggy>`) | `Key_N` |
| Activer Mode Combat / Activer Mode Analyse | `,` | **VRS** | Mode ATH Combat / Analyse en VRS (`<PlayerHUDModeToggle_Buggy>`) | `Key_Comma` |
| Rappeler Chasseur | `Pavé num 1` | **Vaisseau** | Chasseur : Demander l'arrimage (`<OrderRequestDock>`) | `Key_Numpad_1` |
| Chasseur Défendre | `Pavé num 2` | **Vaisseau** | Chasseur : Posture défensive (`<OrderDefensiveBehaviour>`) | `Key_Numpad_2` |
| Chasseur Feu à volonté | `Pavé num 3` | **Vaisseau** | Chasseur : Feu à volonté (`<OrderAggressiveBehaviour>`) | `Key_Numpad_3` |
| Chasseur Attaquer Cible | `Pavé num 4` | **Vaisseau** | Chasseur : Attaquer ma cible (`<OrderFocusTarget>`) | `Key_Numpad_4` |
| Chasseur Maintenir Formation | `Pavé num 5` | **Vaisseau** | Chasseur : Maintenir la formation (`<OrderHoldFire>`) | `Key_Numpad_5` |
| Chasseur Maintenir Position | `Pavé num 6` | **Vaisseau** | Chasseur : Maintenir la position (`<OrderHoldPosition>`) | `Key_Numpad_6` |
| Chasseur Me Suivre | `Pavé num 7` | **Vaisseau** | Chasseur : Me suivre (`<OrderFollow>`) | `Key_Numpad_7` |
| Chasseur Ouvrir Ordres | `Pavé num 8` | **Vaisseau** | Ouvrir les ordres du chasseur (`<OpenOrders>`) | `Key_Numpad_8` |
| Désactiver ATH / Activer ATH | `1` | **Général** | Masquer / Rétablir l'ATH Caméra Libre (`<FreeCamToggleHUD>`) | `Key_Ampersand` |
| Lecture Pause News | `2` | **Général** | Galnet Audio : Lecture / Pause (`<GalnetAudio_Play_Pause>`) | `Key_é` |
| News Suivante | `3` | **Général** | Galnet Audio : Article suivant (`<GalnetAudio_SkipForward>`) | `Key_DoubleQuote` |
| News Précédente | `4` | **Général** | Galnet Audio : Article précédent (`<GalnetAudio_SkipBackward>`) | `Key_Apostrophe` |
| Effacer Liste Lecture | `5` | **Général** | Galnet Audio : Vider la liste (`<GalnetAudio_ClearQueue>`) | `Key_LeftParenthesis` |
| Quitter ACS | `Q` | **Vaisseau** | Quitter le scanner ACS/FSS (`<ExplorationFSSQuit>`) | `Key_Q` |
| Vue arrière ou avant planète | `F1` | **Vaisseau** | DSS : Inverser la vue avant / arrière (`<ExplorationSAAChangeScannedAreaViewToggle>`) | `Key_F1` |
| Quitter DSS | `F2` | **Vaisseau** | Quitter le scanner de surface DSS (`<ExplorationSAAExitThirdPerson>`) | `Key_F2` |
| Affiche Roue d'inventaire / Enlève Roue d'inventaire | `Ctrl G + A` | **À pied** | Ouvrir / Fermer la roue d'inventaire (`<HumanoidItemWheelButton>`) | `Key_LeftControl + Key_A` |
| Affiche Roue d'émoticomes / Enlève Roue d'émoticomes | `Ctrl G + Z` | **À pied** | Ouvrir / Fermer la roue d'émoticônes (`<HumanoidEmoteWheelButton>`) | `Key_LeftControl + Key_Z` |
| Lance une grenade | `Ctrl G + E` | **À pied** | Lancer une grenade (`<HumanoidThrowGrenadeButton>`) | `Key_LeftControl + Key_E` |
| Recharge Arme | `Ctrl G + R` | **À pied** | Recharger l'arme active (`<HumanoidReloadButton>`) | `Key_LeftControl + Key_R` |
| Change Arme | `Ctrl G + T` | **À pied** | Alterner les armes (`<HumanoidSwitchWeapon>`) | `Key_LeftControl + Key_T` |
| Arme principale | `Ctrl G + Y` | **À pied** | Sélectionner l'arme principale (`<HumanoidSelectPrimaryWeaponButton>`) | `Key_LeftControl + Key_Y` |
| Arme secondaire | `Ctrl G + U` | **À pied** | Sélectionner l'arme secondaire (`<HumanoidSelectSecondaryWeaponButton>`) | `Key_LeftControl + Key_U` |
| *(Emplacement utilitaire — masqué au LLM par sécurité)* | `Ctrl G + I` | **À pied** | Sélectionner l'arme/outil utilitaire (`<HumanoidSelectUtilityWeaponButton>`) | `Key_LeftControl + Key_I` |
| Arme suivante | `Ctrl G + O` | **À pied** | Sélectionner l'arme suivante (`<HumanoidSelectNextWeaponButton>`) | `Key_LeftControl + Key_O` |
| Arme précédente | `Ctrl G + P` | **À pied** | Sélectionner l'arme précédente (`<HumanoidSelectPreviousWeaponButton>`) | `Key_LeftControl + Key_P` |
| Ranger Arme / Ranger Outil | `Ctrl G + ^` | **À pied** | Rengainer / Mains vides (`<HumanoidHideWeaponButton>`) | `Key_LeftControl + Key_LeftBracket (XML : Key_Circumflex)` |
| Grenade suivante | `Ctrl G + $` | **À pied** | Type de grenade suivant (`<HumanoidSelectNextGrenadeTypeButton>`) | `Key_LeftControl + Key_RightBracket (XML : Key_Dollar)` |
| Grenade précédente | `Ctrl G + Q` | **À pied** | Type de grenade précédent (`<HumanoidSelectPreviousGrenadeTypeButton>`) | `Key_LeftControl + Key_Q` |
| Allumer Phares / Eteindre Phares *(Torche)* | `F12` | **À pied** | Lampe torche de combinaison (`<HumanoidToggleFlashlightButton>`) | `Key_F12` |
| Activer Vision Nocturne / Désactiver Vision Nocturne | `C` | **À pied** | Vision nocturne de combinaison (`<HumanoidToggleNightVisionButton>`) | `Key_C` |
| Activer Bouclier / Désactiver Bouclier | `Ctrl G + S` | **À pied** | Bouclier personnel de combinaison (`<HumanoidToggleShieldsButton>`) | `Key_LeftControl + Key_S` |
| Supprime Accréditation | `D` | **À pied** | Effacer le profil d'accréditation volé (`<HumanoidClearAuthorityLevel>`) | `Key_LeftControl + Key_D` |
| Soigne moi / Kit de santé | `Ctrl G + 9` | **À pied** | Utiliser un Medkit (`<HumanoidHealthPack>`) | `Key_RightControl + Key_F` |
| Utilise Cellule Energie | `Ctrl G + G` | **À pied** | Utiliser une batterie de combinaison (`<HumanoidBattery>`) | `Key_LeftControl + Key_G` |
| Grenade Fragmentation | `Ctrl G + H` | **À pied** | Grenade à fragmentation (`<HumanoidSelectFragGrenade>`) | `Key_LeftControl + Key_H` |
| Grenade IEM | `J` | **À pied** | Grenade IEM (`<HumanoidSelectEMPGrenade>`) | `Key_LeftControl + Key_J` |
| Grenade Bouclier | `Ctrl G + K` | **À pied** | Grenade à bouclier (`<HumanoidSelectShieldGrenade>`) | `Key_LeftControl + Key_K` |
| Active énergiseur | `Ctrl G + L` | **À pied** | Équiper l'énergiseur (`<HumanoidSwitchToRechargeTool>`) | `Key_LeftControl + Key_L` |
| Active Analyseur Profil | `Ctrl G + M` | **À pied** | Équiper l'analyseur de profil (`<HumanoidSwitchToCompAnalyser>`) | `Key_LeftControl + Key_M` |
| Prend Outil Combinaison | `Ctrl G + ù` | **À pied** | Équiper l'outil de combinaison (`<HumanoidSwitchToSuitTool>`) | `Key_LeftControl + Key_Apostrophe (XML : Key_ù)` |
| Change Mode Outil | `Ctrl G + *` | **À pied** | Changer le mode de l'outil actif (`<HumanoidToggleToolModeButton>`) | `Key_LeftControl + Key_BackSlash (XML : Key_Asterisk)` |
| Affiche l'aide / Masque l'aide | `Ctrl G + W` | **À pied** | Aide de mission à pied (`<HumanoidToggleMissionHelpPanelButton>`) | `Key_LeftControl + Key_W` |
| Ouvrir Carte Galactique | `B` | **À pied** | Carte galactique à pied (`<GalaxyMapOpen_Humanoid>`) | `Key_B` |
| Ouvrir Carte Système | `N` | **À pied** | Carte système à pied (`<SystemMapOpen_Humanoid>`) | `Key_N` |
| Affiche Panneau Communication / Masque Panneau Communication | `Ctrl G + X` | **À pied** | Panneau de communication à pied (`<FocusCommsPanel_Humanoid>`) | `Key_LeftControl + Key_X` |
| Affiche Panneau Com Rapide / Masque Panneau Com Rapide | `Ctrl G + C` | **À pied** | Panneau Com rapide à pied (`<QuickCommsPanel_Humanoid>`) | `Key_LeftControl + Key_C` |
| Ouvre Menu Insight / Ferme Menu Insight | `Ctrl G + !` | **À pied** | Roue / Menu d'accès Insight (`<HumanoidOpenAccessPanelButton>`) | `Key_LeftControl + Key_Slash (XML : Key_ExclamationPoint)` |
| Affiche Statistique Combat / Masque Statistique Combat | `Ctrl G + B` | **À pied** | Statistiques de zone de conflit (`<HumanoidConflictContextualUIButton>`) | `Key_LeftControl + Key_B` |
| Pointe le doigt | `Ctrl G + 1` | **À pied** | Émoticône 1 (`<HumanoidEmoteSlot1>`) | `Key_LeftControl + Key_Ampersand` |
| Fais un coucou | `Ctrl G + 2` | **À pied** | Émoticône 2 (`<HumanoidEmoteSlot2>`) | `Key_LeftControl + Key_é` |
| Fais un geste d'accord | `Ctrl G + 3` | **À pied** | Émoticône 3 (`<HumanoidEmoteSlot3>`) | `Key_LeftControl + Key_DoubleQuote` |
| Fais un non | `Ctrl G + 4` | **À pied** | Émoticône 4 (`<HumanoidEmoteSlot4>`) | `Key_LeftControl + Key_Apostrophe` |
| Fais un en avant | `Ctrl G + 5` | **À pied** | Émoticône 5 (`<HumanoidEmoteSlot5>`) | `Key_LeftControl + Key_LeftParenthesis` |
| Fais un Stop | `Ctrl G + 6` | **À pied** | Émoticône 6 (`<HumanoidEmoteSlot6>`) | `Key_LeftControl + Key_Minus` |
| Fais un applaudissement | `Ctrl G + 7` | **À pied** | Émoticône 7 (`<HumanoidEmoteSlot7>`) | `Key_LeftControl + Key_è` |
| Fais un salut | `Ctrl G + 8` | **À pied** | Émoticône 8 (`<HumanoidEmoteSlot8>`) | `Key_LeftControl + Key_Underline` |

## A.3 Les 4 commandes système VoiceAttack

| Commande | Déclencheur | Action clavier simulée | Rôle |
| :--- | :--- | :--- | :--- |
| **`COM_IA_ON`** | Bouton HOTAS enfoncé | `Key Down` `Ctrl + Shift + F9` | Interrompt la parole en cours (*Barge-in*) et ouvre l'enregistrement micro Whisper. |
| **`COM_IA_OFF`** | Bouton HOTAS relâché | `Key Up` `Ctrl + Shift + F9` | Ferme l'écoute (+180 ms de marge), transcrit sur GPU et déclenche Oscar. |
| **`Oscar`** | Vocal (*« Oscar »*) | Accusé vocal + `Key Down` `Ctrl + Shift + F9` | Ouvre l'écoute en mode Mains Libres. |
| **`Terminé`** | Vocal (*« Terminé »*) | `Key Up` `Ctrl + Shift + F9` | Clôture et soumet la phrase dictée en mode Mains Libres. |

---

*Projet open-source partagé pour la communauté des pilotes d'Elite Dangerous. Elite Dangerous est une marque déposée de Frontier Developments plc. VoiceAttack est édité par VoiceAttack LLC.*
