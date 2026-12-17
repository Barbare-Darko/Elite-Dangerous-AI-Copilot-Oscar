# <img src="Screenshot/ia_elite_logo.png" alt="IA_Elite" width="34" class="title-icon"> IA_Elite (Oscar) — Documentation Complète (v20.0)

[![Release v20.0](https://img.shields.io/badge/Release-v20.0%20Autonome-FF7100.svg)](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Windows 64-bit](https://img.shields.io/badge/OS-Windows%2010%2F11%2064--bit-0078D6.svg)](#prérequis-système--logiciels)
[![100% Autonome](https://img.shields.io/badge/VoiceAttack-Non%20requis%20(100%25%20autonome)-brightgreen.svg)](#combien-coûte-ia_elite--gratuité--budget-réel)
[![Faster-Whisper CUDA / CPU](https://img.shields.io/badge/STT-Faster--Whisper%20CUDA%20%2F%20CPU-green.svg)](https://github.com/SYSTRAN/faster-whisper)
[![Streaming Multi-IA](https://img.shields.io/badge/Cerveau-Équipage%202%20IA%20%2B%20Streaming-orange.svg)](#49-onglet-10--personnalisation-officier-scientifique-équipage-2-ia)
[![TTS Hybride](https://img.shields.io/badge/TTS-Edge--TTS%20%2F%20Piper%20Local-teal.svg)](#41-onglet-2--personnalisation-copilote-identité-llm-et-voix-edge-tts--piper-local)

> **Langue :** 🇫🇷 Français *(manuel 100 % autonome v20.0 : présentation, installation Windows sans logiciel tiers, prise en main en vol, guide complet de l'Atelier Commandes & Binds + Macros vocales, Fiches Mémo, Paramétreur graphique 10 onglets et tableau intégral des commandes).*

---

## 🧭 Sommaire

- [Introduction — Découvrir IA_Elite / Oscar (v20.0)](#introduction--découvrir-ia_elite--oscar-v200)
  - [Combien coûte IA_Elite ? (Gratuité & budget réel)](#combien-coûte-ia_elite--gratuité--budget-réel)
  - [Aperçu de ce que votre copilote sait faire](#aperçu-de-ce-que-votre-copilote-sait-faire)
  - [Prérequis système & logiciels](#prérequis-système--logiciels)
  - [Où sont rangés vos réglages & fichiers ?](#où-sont-rangés-vos-réglages--fichiers-)
- [Chapitre 1 — Installation & Mise en service](#chapitre-1--installation--mise-en-service)
  - [1.1 Téléchargement & installation via `Install_IA_Elite_v20.0.exe`](#11-téléchargement--installation-via-install_ia_elite_v200exe)
  - [1.2 Configuration minimale — Choix Multi-IA, Voix & détections automatiques (Étape 1)](#12-configuration-minimale--choix-multi-ia-voix--détections-automatiques-étape-1)
  - [1.3 Préparation sécurisée de vos commandes (Étape 2)](#13-préparation-sécurisée-de-vos-commandes-étape-2)
  - [1.4 Choix de votre bouton Push-To-Talk (PTT) HOTAS (Étape 3)](#14-choix-de-votre-bouton-push-to-talk-ptt-hotas-étape-3)
  - [1.5 Réglages indispensables dans Elite Dangerous](#15-réglages-indispensables-dans-elite-dangerous)
  - [1.6 Lancement quotidien : Lanceur global & Console de bord en direct](#16-lancement-quotidien--lanceur-global--console-de-bord-en-direct)
  - [1.7 Désinstallation propre & Dépannage rapide](#17-désinstallation-propre--dépannage-rapide)
- [Chapitre 2 — Guide d'Utilisation (En vol, en VRS & À pied)](#chapitre-2--guide-dutilisation-en-vol-en-vrs--à-pied)
  - [2.1 Utiliser IA_Elite sans clé API (Mode local gratuit)](#21-utiliser-ia_elite-sans-clé-api-mode-local-gratuit)
  - [2.2 Tout ce que vous pouvez demander à Oscar (Exemples concrets)](#22-tout-ce-que-vous-pouvez-demander-à-oscar-exemples-concrets)
  - [2.3 Parler à Oscar : PTT HOTAS, Mains Libres & interruption vocale](#23-parler-à-oscar--ptt-hotas-mains-libres--interruption-vocale)
  - [2.4 Parler naturellement & Sécurité renforcée (Confirmation 2 temps, Contexte, Focus)](#24-parler-naturellement--sécurité-renforcée-confirmation-2-temps-contexte-focus)
  - [2.5 HUD Overlay transparent & Déplacement mono-écran](#25-hud-overlay-transparent--déplacement-mono-écran)
  - [2.6 Antisèche vocale & Fenêtre des commandes / Antisèche en vol](#26-antisèche-vocale--fenêtre-des-commandes--antisèche-en-vol)
  - [2.7 Exploration, Analyse FSS, Portefeuille & Navigation proactive](#27-exploration-analyse-fss-portefeuille--navigation-proactive)
  - [2.8 Mode À pied (Odyssey) : Outils, Armes, Roues radiales & Alertes survie](#28-mode-à-pied-odyssey--outils-armes-roues-radiales--alertes-survie)
  - [2.9 Vision ("Regarde") & Mode Photo ("Prends une photo")](#29-vision-regarde--mode-photo-prends-une-photo)
  - [2.10 Commerce, Équipement (Spansh), Distances (EDSM), Flotte & Télémétrie](#210-commerce-équipement-spansh-distances-edsm-flotte--télémétrie)
  - [2.11 Modes Texte : Dictée & Épellation](#211-modes-texte--dictée--épellation)
- [Chapitre 3 — L'Atelier Commandes & Binds + Fiches Mémo (Guide complet)](#chapitre-3--latelier-commandes--binds--fiches-mémo-guide-complet)
  - [3.1 Le principe en 30 secondes : Primary (vos mains) vs Secondary (Oscar)](#31-le-principe-en-30-secondes--primary-vos-mains-vs-secondary-oscar)
  - [3.2 Explorer l'interface : les 5 modes, 2 sous-onglets & 5 filtres](#32-explorer-linterface--les-5-modes-2-sous-onglets--5-filtres)
  - [3.3 Nommer vos périphériques & boutons HOTAS en langage humain](#33-nommer-vos-périphériques--boutons-hotas-en-langage-humain)
  - [3.4 Modifier une touche joueur (`<Primary>`) & gérer les modes Toggle / Hold](#34-modifier-une-touche-joueur-primary--gérer-les-modes-toggle--hold)
  - [3.5 Configurer la voix & les raccourcis IA (`<Secondary>`)](#35-configurer-la-voix--les-raccourcis-ia-secondary)
  - [3.6 Compléter automatiquement les touches manquantes & résoudre les conflits](#36-compléter-automatiquement-les-touches-manquantes--résoudre-les-conflits)
  - [3.7 Enregistrer en toute sécurité (copie `_IA_Elite` & backups automatiques)](#37-enregistrer-en-toute-sécurité-copie-_ia_elite--backups-automatiques)
  - [3.8 Générer vos Fiches Mémo HD (5 PNG + Page HTML imprimable A4)](#38-générer-vos-fiches-mémo-hd-5-png--page-html-imprimable-a4)
  - [3.9 Onglet ⚡ Macros : Profils PIP & séquences multi-étapes (v20.0)](#39-onglet--macros--profils-pip--séquences-multi-étapes-v200)
- [Chapitre 4 — Personnalisation via le Paramétreur Graphique (10 onglets)](#chapitre-4--personnalisation-via-le-paramétreur-graphique-10-onglets)
  - [Présentation du Paramétreur & Onglet 1 : Compte & Chemins](#présentation-du-paramétreur--onglet-1--compte--chemins)
  - [4.1 Onglet 2 : Personnalisation Copilote (Identité, LLM et voix Edge-TTS / Piper Local)](#41-onglet-2--personnalisation-copilote-identité-llm-et-voix-edge-tts--piper-local)
  - [4.2 Onglet 3 : Push-To-Talk HOTAS, Mains Libres & délais clavier](#42-onglet-3--push-to-talk-hotas-mains-libres--délais-clavier)
  - [4.3 Onglet 4 : Personnaliser le HUD Overlay (Perspective cockpit auto)](#43-onglet-4--personnaliser-le-hud-overlay-perspective-cockpit-auto)
  - [4.4 Onglet 5 : Vision IA Hybride & Mode Photo](#44-onglet-5--vision-ia-hybride--mode-photo)
  - [4.5 Onglet 6 : Navigation proactive](#45-onglet-6--navigation-proactive)
  - [4.6 Onglet 7 : Synonymes, langage naturel & modes texte (Dictée / Épellation)](#46-onglet-7--synonymes-langage-naturel--modes-texte-dictée--épellation)
  - [4.7 Onglet 8 : Gestion des vaisseaux (et VRS)](#47-onglet-8--gestion-des-vaisseaux-et-vrs)
  - [4.8 Onglet 9 : Tableau de bord Commandes, Atelier & Fiches Mémo](#48-onglet-9--tableau-de-bord-commandes-atelier--fiches-mémo)
  - [4.9 Onglet 10 : Personnalisation Officier Scientifique (Équipage 2 IA)](#49-onglet-10--personnalisation-officier-scientifique-équipage-2-ia)
- [Annexe — Tableau Récapitulatif Complet des Commandes](#annexe--tableau-récapitulatif-complet-des-commandes)
  - [A.1 Commandes intelligentes & locales gérées directement par Oscar](#a1-commandes-intelligentes--locales-gérées-directement-par-oscar)
  - [A.2 Grand tableau des commandes Elite Dangerous (Vaisseau, VRS, À pied, Général & Caméra)](#a2-grand-tableau-des-commandes-elite-dangerous-vaisseau-vrs-à-pied-général--caméra)

---

# Introduction — Découvrir IA_Elite / Oscar (v20.0)

**IA_Elite** *(dont le copilote par défaut se prénomme **Oscar**, entièrement renommable et personnalisable)* est un copilote vocal intelligent et proactif conçu pour les commandants d'**Elite Dangerous** (*Odyssey* & *Horizons*), utilisable aussi bien sur écran plat (avec ou sans **Tobii Eye Tracker 5**) qu'en réalité virtuelle (**Meta Quest 3**).

Depuis la **version 19**, IA_Elite est **100 % autonome** *(aucun logiciel tiers payant, aucun droit Administrateur nécessaire)* : il lit directement vos périphériques **HOTAS / HOSAS / Joystick** ainsi que vos **manettes Xbox**, et envoie des commandes à votre vaisseau, votre VRS et votre personnage à pied par frappes clavier natives. Il est également capable de vous rappeler vos touches (clavier ou joystick) à la voix si vous les oubliez. Un **Atelier graphique complet** permet d'éditer vos commandes (clavier, joystick, vocales) et vos **macros multi-étapes**, et il génère vos **Fiches Mémo PNG / HTML** (antisèches) imprimables.

> 🚀 **Nouveautés majeures de la v20.0 :**
> * **⚡ Streaming LLM → TTS en temps réel :** Oscar commence à parler dès la **première phrase** de réponse reçue de l'IA. Sur les réponses développées, la latence perçue est divisée par 2 à 3 en Edge-TTS et le démarrage vocal devient quasi instantané en **Piper Local** !
> * **👥 Équipage à 2 IA indépendantes (Copilote + Officier Scientifique) :** vous pouvez embarquer un copilote (*Oscar* par exemple) et un officier scientifique (*Jarvis* par exemple) en leur donnant à chacun un prénom et une personnalité propre. Choisissez l'un des **4 profils scientifiques prédéfinis** (ou écrivez le vôtre), attribuez à chacun sa propre voix (**Edge-TTS** ou **Piper Local** + vitesse dédiée) et son propre cerveau IA, puis passez de l'un à l'autre naturellement (*« Passe-moi Jarvis »* ↔ *« Passe-moi Oscar »*) avec accusés de réception définis ou générés par l'IA associée.
> * **⚡ Macros vocales (Profils PIP & Séquences multi-étapes) :** un nouvel onglet **`⚡ Macros`** dans l'Atelier Commandes permet de créer et modifier visuellement des séquences de pilotage. Il est livré avec **7 macros d'usine** (4 profils PIP, *Préparation atterrissage*, *Demande d'appontage*, *Atterrissage auto ON/OFF*) commandables en langage naturel.
> * **📐 Perspective cockpit auto pour le HUD :** le HUD s'incline désormais automatiquement en 3D selon sa position sur l'écran.
> * **🛡️ Correctif alerte combat en minage :** l'alerte *« sous le feu ennemi »* ne se déclenche plus par erreur pendant le minage.
> * **✨ Confort & ergonomie :** Assistant de première configuration **Multi-IA**, Console de bord liftée sur **2 lignes** avec vos vrais noms de boutons HOTAS/Manette, et détection des doublons de touches HOTAS dans l'Atelier.

## Combien coûte IA_Elite ? (Gratuité & budget réel)

**Tous les logiciels sont 100 % gratuits :** IA_Elite (open-source), son installeur Windows, la reconnaissance vocale locale sur votre PC, la voix neurale **Microsoft Edge-TTS** ou **locale hors-ligne (Piper TTS)**, le HUD transparent, l'Atelier Commandes, les Fiches Mémo, l'assistant **INARA Local** et les services galactiques (Spansh, EDSM, EDAstro).

Le seul coût externe éventuel dépend du cerveau IA que vous choisissez — et il est même **optionnel** grâce à **Ollama (100 % local et gratuit)** :

| Élément | Type de coût | Ordre de prix indicatif |
| :--- | :--- | :--- |
| **API OpenAI (`gpt-4o-mini`)** *(ou Google Gemini / Mistral / Groq)* | Facturation à l'usage (crédit prépayé sans abonnement) | **~0,05 € à 0,15 € par heure de jeu actif** (`gpt-4o-mini` : **~100–200 h / 1 €** ; Google Gemini avec recherche Web : **5 000 recherches gratuites / mois**). |
| **Ollama (100 % local)** *(optionnel — voir [guide d'installation juste en dessous](#comment-installer-ollama-ia-100--locale-et-gratuite-))* | **0 €** (tourne sur votre propre PC) | Gratuit et hors-ligne (sans clé API cloud). |

> 💡 **Bon à savoir — Fonctions 100 % gratuites (sans consommer de crédit IA) :** les commandes cockpit directes, les macros courtes, l'Antisèche vocale (*« C'est quelle touche le boost ? »*), le HUD Antisèche (*« Affiche mes touches »*), l'affichage/déplacement du HUD, le Mode Photo, la Navigation proactive (arrivée système, honk, retour maison), les alertes automatiques (boucliers, surchauffe, combat, oxygène), la confirmation des commandes critiques, le Mode Dictée et le Mode Épellation fonctionnent **entièrement en local sans aucun crédit API** !

> 🔑 **Comment obtenir et créditer une clé API OpenAI (principe du pré-achat) ?**
> 1. **Attention :** l'API OpenAI est **séparée** d'un éventuel abonnement ChatGPT Plus — inutile de payer 20 €/mois !
> 2. Rendez-vous sur **[platform.openai.com](https://platform.openai.com/)** et connectez-vous (ou créez un compte).
> 3. Cliquez sur l'icône **Engrenage (Settings)** en haut à droite → menu **Billing** → **Add to credit balance** pour pré-acheter un petit crédit (par exemple **5 $ ou 10 $**, sans abonnement mensuel). *(Astuce : laissez **Auto-recharge** désactivé pour garder une maîtrise totale de votre budget.)*
> 4. Allez ensuite dans **Dashboard → API keys** → **Create new secret key**, copiez immédiatement la clé qui commence par `sk-proj-...` et collez-la dans l'assistant de première configuration (ou dans le Paramétreur → Onglet 2 ou 10).
>
> **Si vous souhaitez utiliser d'autres fournisseurs IA**, vous pouvez créer votre clé API sur les plateformes suivantes :
> * **Google Gemini :** **[aistudio.google.com/apikey](https://aistudio.google.com/apikey)** *(très rapide, économique et inclut 5 000 recherches Web gratuites par mois)*
> * **Mistral AI :** **[console.mistral.ai](https://console.mistral.ai/)** *(fournisseur français)*
> * **Groq :** **[console.groq.com/keys](https://console.groq.com/keys)** *(inférence ultra-rapide, offre gratuite généreuse)*
> * **OpenRouter :** **[openrouter.ai/keys](https://openrouter.ai/keys)** *(accès unifié à des dizaines de modèles IA)*

### Comment installer Ollama (IA 100 % locale et gratuite) ?

Si vous préférez faire tourner le cerveau de votre copilote **directement sur votre PC** (sans compte cloud ni clé API), installez **Ollama** en 2 minutes :
1. Téléchargez et installez Ollama depuis **[ollama.com/download](https://ollama.com/download)** (Windows).
2. Ouvrez une invite de commande Windows et téléchargez un modèle adapté au pilotage (qui comprend bien les outils d'Oscar), par exemple :  
   `ollama pull qwen2.5:7b` *(recommandé, ~4,7 Go)* ou `ollama pull llama3.1:8b` *(~4,9 Go)*.
3. Dans l'Assistant de configuration ou dans le **Paramétreur (Onglet 2 ou 10)**, sélectionnez **Ollama (Local 0 €)** puis choisissez votre modèle dans la liste : IA_Elite détecte automatiquement Ollama dès qu'il est installé !

> 💡 **Conseil matériel pour Ollama :** une carte graphique avec **8 Go de mémoire vidéo ou plus** est conseillée pour des réponses rapides en vol (sinon préférez un fournisseur cloud très économique comme `gpt-4o-mini` ou Google Gemini, qui n'utilisent **0 %** de votre carte graphique).

## Aperçu de ce que votre copilote sait faire

Le logiciel est conçu pour fonctionner **en langage naturel** : inutile d'apprendre par cœur des phrases rigides, parlez-lui simplement comme à un vrai copilote !

| Ce que vous demandez | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors le train d'atterrissage »* / *« Affiche le FSS »* | Exécute immédiatement la commande par l'envoi de la combinaison de touches en s'assurant de l'état préalable *(ne renvoie pas l'ordre de sortir le train s'il est déjà sorti)*. |
| *« Mode combat »* / *« Défense maximale »* / *« Préparation atterrissage »* | **Macros vocales :** applique automatiquement vos profils PIP exacts (`2-0-4`, `2-4-0`, `4-2-0`, `2-2-2`) ou vos séquences multi-étapes (gaz à zéro + train + PIP). |
| *« C'est quelle touche le boost ? »* / *« Affiche mes touches caméra »* | Vous répond à la voix avec **vos propres noms de boutons HOTAS** (*« Boost propulseurs : c'est Gaz Pouce »*) ou affiche la fiche complète par-dessus le jeu sans voler le focus. |
| *« Passe en mode furtif »* / *« Largue la cargaison »* | **Sécurité 2 temps :** n'exécute rien au 1er tour et vous demande confirmation (*« Confirme »* ou *« Annule »* sous 15 s). |
| *« Débloque le HUD »* → *(glisser à la souris)* → *« Verrouille le HUD »* | Permet de replacer facilement le HUD à la souris, même sur un seul écran, avec inclinaison cockpit 3D automatique et retour du focus sur le jeu. |
| *« Est-ce que tu vois des planètes intéressantes dans ce système ? »* | Analyse votre scan FSS, affiche sur le HUD les cibles triées par distance (`P.1 422SL 1b ~5-10M`, matériaux rares…) et vous résume quoi explorer. |
| *« Quel est le montant de mon portefeuille d'exploration ? »* | Calcule vos données non vendues à bord (Cartographie, Exobiologie avec bonus ×5 et prélèvements en cours, bons Codex). |
| *« Sélectionne la prochaine destination de l'itinéraire »* | Verrouille votre prochain saut — et si Odyssey a oublié la route après un débarquement, fait un aller-retour éclair sur la Carte Galactique pour la recharger ! |
| *« Regarde, c'est quoi cette nébuleuse rouge ? »* / *« C'est une plante ? »* | Observe uniquement la fenêtre d'Elite Dangerous, croise avec votre position et votre Codex, et identifie la nébuleuse ou la plante sans jamais inventer. |
| *« Prends une photo »* | Masque son HUD et l'interface caméra du jeu, sauvegarde une capture PNG pleine résolution, puis rétablit tout automatiquement. |
| *« Sors l'outil de la combinaison »* / *« Range l'outil »* | Sépare strictement outils et armes à pied : ne range jamais votre arme si vous avez dit *« Range l'outil »* (et inversement). |
| *« Où vendre mon Platine au meilleur prix à 100 années-lumière ? »* | Interroge Spansh selon la taille de piste (PAD) de votre vaisseau, affiche la meilleure station sur le HUD et copie son système dans votre presse-papiers. |
| *« Combien j'ai de graphène ? »* / *« Que me manque-t-il pour la vision nocturne ? »* | **INARA Local :** lit vos stocks vaisseau + casier Odyssey, vérifie la recette exacte et vous dit ce qu'il manque (ou trouve le Courtier de matériaux / Facteur Interstellaire le plus proche via Spansh). |
| *« Passe-moi Jarvis »* → *« Quel temps fait-il aujourd'hui ? / Explique-moi les trous noirs »* | **Équipage 2 IA & Streaming :** passe la main à votre Officier Scientifique (nom, voix, vitesse et IA dédiés + Recherche Web en direct optionnelle) avec démarrage vocal dès la 1ère phrase. |
| *« Mode dictée »* → *« Salut les commandants ! »* → *« Envoi »* | Écrit votre message dans le chat en jeu (ou Discord) et l'envoie sans lâcher le HOTAS. |
| *(Automatique, sans rien dire)* | Vous alerte en temps réel si vos boucliers tombent, si on vous attaque (sans faux positif en minage), si votre oxygène à pied baisse, ou vous salue à votre retour dans votre système maison ! |

## Prérequis système & logiciels

| Élément | Recommandation | Remarques |
| :--- | :--- | :--- |
| **Système** | Windows 10 / 11 (64-bit) | Installation et exécution en **mode utilisateur normal** (aucun droit Administrateur requis). |
| **Python** | Installé automatiquement si absent | L'installeur Windows détecte automatiquement Python (ou le télécharge et l'installe pour vous) sans rien avoir à configurer. |
| **Carte graphique** | NVIDIA GTX 1060 / RTX (recommandé) **ou AMD / Intel** | Sur carte NVIDIA, la reconnaissance vocale est accélérée automatiquement (< 0,2 s). Sur PC sans carte NVIDIA, IA_Elite bascule **automatiquement sur le processeur** (un peu plus lent, ~1 s). |
| **Contrôleur** | HOTAS, HOSAS, Joystick, Manette Xbox **ou Clavier seul** | Tous vos joysticks, throttles, chapeaux POV, palettes et manettes Xbox sont reconnus directement. |
| **Elite Dangerous** | Mode **Sans bordure** (*Borderless*) | Requis pour afficher le HUD / Antisèche au-dessus du jeu et pour la Vision / Mode Photo. |
| **Cerveau IA** | Clé **OpenAI**, **Google Gemini**, **Mistral**, **Groq**, **OpenRouter** ou **Ollama local (0 €)** | Crédits prépayés (quelques euros pour des mois) — ou **0 €** avec Ollama local ou en mode local sans clé. |
| **Optionnels** | Clé API **EDSM** (gratuite) ; **Piper TTS Local** (installé en 1 clic dans l'Onglet 2) | 100 % facultatifs. |

## Où sont rangés vos réglages & fichiers ?

Avec l'installeur Windows, le programme et vos données personnelles sont séparés dans deux dossiers distincts — **vos clés API, vos réglages, vos macros, vos noms HOTAS et votre journal de bord survivent intacts à toute mise à jour !**

* **Le programme :** `%LOCALAPPDATA%\IA_Elite\app` *(mis à jour automatiquement par l'installeur)*
* **Vos données personnelles :** `%LOCALAPPDATA%\IA_Elite\data` *(accessible en 1 clic depuis le Lanceur → « Dossier de données » ou le Paramétreur → Onglet 1)* — vous y retrouvez vos **Fiches Mémo PNG / HTML** (`fiches_binds\`), vos réglages, vos macros et vos voix locales si vous avez installé Piper.

> 💡 **Bon à savoir :** vos fichiers de touches Elite Dangerous originaux ne sont **jamais** écrasés. Lors de votre première modification dans l'Atelier, IA_Elite crée une copie dédiée suffixée `_IA_Elite` et conserve automatiquement vos 10 dernières sauvegardes.

---

# Chapitre 1 — Installation & Mise en service

> 🟢 **Sans clé API IA :** Toute l'installation, l'Assistant, le Lanceur, le Paramétreur et l'Atelier Commandes fonctionnent à **100 % sans clé API**. À l'Étape 1 de l'Assistant, vous pouvez simplement choisir le **Mode local gratuit sans clé** (ou **Ollama local**) pour découvrir IA_Elite avant d'éventuellement utiliser un fournisseur IA cloud.

Ce chapitre vous guide pas à pas pour installer **IA_Elite v20.0** en quelques minutes via son installeur Windows dédié, **sans VoiceAttack**, **sans droit Administrateur** et sans jamais toucher à vos profils HOTAS originaux.

## 1.1 Téléchargement & installation via `Install_IA_Elite_v20.0.exe`

### Étape A — Télécharger l'installeur officiel

1. Rendez-vous sur la page officielle du projet sur GitHub :  
   👉 **[github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases](https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar/releases)**
2. Dans la dernière version (**v20.0**), déroulez la section **Assets** et téléchargez **`Install_IA_Elite_v20.0.exe`**.

### Étape B — Lancer l'installeur (sans droit Administrateur)

Double-cliquez simplement sur **`Install_IA_Elite_v20.0.exe`**.

> ⚠️ **Si Windows SmartScreen ou Windows Defender affiche une alerte :**  
> C'est tout à fait normal pour un logiciel open-source indépendant compilé sans certificat commercial payant.  
> • **Écran bleu SmartScreen** (« Windows a protégé votre ordinateur ») : cliquez sur **« Informations complémentaires »**, puis sur **« Exécuter quand même »**.  
> • **Alerte heuristique Windows Defender** (par exemple `Trojan:Win32/Bearfoos.B!ml`) : il s'agit d'un **faux positif connu** des installeurs Inno Setup non signés (confirmé sain sur VirusTotal). Vous pouvez autoriser le fichier dans *Sécurité Windows → Protection contre les virus et menaces → Historique de protection* — tout le code source est 100 % public et vérifiable sur GitHub.

> ℹ️ **Aucun droit Administrateur :** l'installeur ne demandera jamais d'élévation Administrateur. Tout s'installe proprement dans votre session Windows afin de garantir le bon envoi des touches dans Elite Dangerous.

### Étape C — Déroulement de l'installation (2 à 4 minutes)

1. **Choix de la langue d'installation :**  
   Sélectionnez **Français** (ou **English**) dès le premier écran de l'installeur — IA_Elite configurera automatiquement son interface, sa voix et sa reconnaissance vocale dans la langue choisie.

2. **Dossier de destination :**  
   Par défaut, le programme s'installe dans votre dossier utilisateur (`AppData\Local\IA_Elite\app`). Laissez cet emplacement par défaut et cliquez sur **Suivant**.

   <img src="Screenshot/Install_2_Dossier.png" alt="Choix du dossier de destination" width="320">

3. **Tâches supplémentaires & Résumé :**  
   Laissez cochée l'option **« Créer un raccourci IA_Elite sur le Bureau »** (un raccourci dans le Menu Démarrer est aussi créé automatiquement), puis cliquez sur **Installer**.

4. **Préparation automatique (2 à 4 minutes) :**  
   Une fenêtre de console s'ouvre automatiquement le temps d'installer Python si besoin, de détecter votre carte graphique (accélération NVIDIA ou mode processeur automatique) et de préparer tous les composants d'IA_Elite — vous n'avez rien à faire !

5. **Fin de l'installation :**  
   Laissez cochée la case **« Lancer l'assistant de première configuration IA_Elite »**, puis cliquez sur **Terminer**.

   <img src="Screenshot/Install_3_Fin.png" alt="Fin de l'installation et lancement de l'assistant" width="320">

## 1.2 Configuration minimale — Choix Multi-IA, Voix & détections automatiques (Étape 1)

À la fin de l'installation, l'**Assistant de première configuration IA_Elite** s'ouvre en **3 étapes guidées**. *(Si vous fermez l'assistant en cours de route, vous pourrez toujours tout régler plus tard via le Paramétreur.)*

Dans l'**Étape 1 — Choix IA, Voix & Détections** :

1. **Choisissez votre fournisseur IA & modèle :**
   * **OpenAI**, **Google Gemini**, **Ollama (100 % local gratuit)**, **Mistral AI**, **Groq**, **OpenRouter**, **Serveur Custom**, ou **Mode local gratuit sans clé API**.
   * Collez votre **clé API IA** si vous avez choisi un fournisseur cloud, puis cliquez sur **`Tester`** : le voyant passe au vert (<span style="color:#2ECC71; font-weight:bold;">● Connexion valide</span>) et la liste des modèles disponibles se met à jour.
   * Si vous avez choisi le cerveau IA local **Ollama**, un avertissement rouge s'affichera automatiquement si Ollama n'est pas encore installé sur votre PC.
2. **Choisissez votre moteur de voix de synthèse :** **Microsoft Edge-TTS (Cloud)** ou **Piper TTS (100 % local, ultra-réactif)**.
3. **Vérifiez les détections automatiques** affichées en dessous :
   * **Dossier journaux Elite Dangerous** → <span style="color:#2ECC71; font-weight:bold;">● Détecté</span>
   * **Contrôleurs HOTAS / Manettes** détectés *(pensez à brancher vos contrôleurs sur vos ports USB avant de lancer l'assistant)*, **Commandant (CMDR)** lu dans vos sauvegardes et **Moteur vocal** (`NVIDIA` ou `CPU`).
4. Cliquez sur **Suivant >** pour enregistrer et passer à l'étape suivante.

![Assistant de première configuration — Étape 1 : Choix Multi-IA, Voix et détections automatiques](Screenshot/Wizard_1_Cle_API_v20.png)

> 💡 **Clé EDSM (optionnelle) :** vous n'avez pas besoin de clé EDSM pour démarrer. Vous pourrez la renseigner plus tard dans le **Paramétreur → Onglet 1 (`1. Compte & Chemins`)**.

## 1.3 Préparation sécurisée de vos commandes (Étape 2)

En **Étape 2 — Commandes & Binds**, l'assistant vous propose d'ouvrir l'**Atelier Commandes & Binds** d'IA_Elite :

![Assistant de première configuration — Étape 2 : Atelier Commandes & Binds](Screenshot/Wizard_2_Atelier_v19.png)

* **Pourquoi cette étape ?** Pour piloter votre vaisseau à la voix **sans toucher à vos boutons HOTAS**, IA_Elite utilise la colonne **Secondaire (`<Secondary>`)** de votre fichier de touches Elite Dangerous.
* **Zéro risque pour votre configuration actuelle :** dès la première modification, l'Atelier laisse votre profil original **100 % intact** et crée une copie sécurisée suffixée **`_IA_Elite`** (par exemple `HOTAS TOUS MODES_IA_Elite.4.2.binds`).
* **En un seul clic (`⚡ Compléter touches`)**, l'Atelier peut remplir automatiquement toutes les touches secondaires manquantes sans créer de conflit clavier !

> 👉 Pour maîtriser toutes les possibilités de cet écran (nommage humain des boutons HOTAS, capture `<Primary>` / `<Secondary>`, modes Toggle/Hold, conflits vocaux, Fiches Mémo PNG/HTML), reportez-vous au **[Chapitre 3 — L'Atelier Commandes & Binds](#chapitre-3--latelier-commandes--binds--fiches-mémo-guide-complet)** juste après la prise en main !

## 1.4 Choix de votre bouton Push-To-Talk (PTT) HOTAS (Étape 3)

En **Étape 3 — Bouton PTT HOTAS & Fin**, vous désignez directement le bouton de votre joystick, throttle ou manette qui ouvrira le micro pour parler à votre copilote :

![Assistant de première configuration — Étape 3 : Capture du bouton PTT HOTAS et touche clavier](Screenshot/Wizard_3_PTT_HOTAS_v20.png)

1. **Bouton HOTAS / Manette Xbox :** cliquez sur **`● Capturer bouton...`** et appuyez simplement sur le bouton souhaité de votre HOTAS ou manette *(tous vos boutons et chapeaux POV sont reconnus directement)*.
2. **Détection automatique de conflit :** si ce bouton est déjà utilisé comme modificateur `SHIFT` ou affecté à une commande dans Elite Dangerous, IA_Elite vous prévient immédiatement et vous laisse le choix : libérer la commande dans vos touches, la garder en la marquant `⚠ PTT` dans l'Atelier, ou choisir un autre bouton.
3. **Touche clavier (joueurs Clavier/Souris ou secours) :** cliquez sur **`⌨ Capturer touche...`** pour choisir librement votre touche PTT clavier — une touche simple (`Espace`, `Alt`, `Ctrl`, `F9`…) ou une combinaison (`Ctrl + Maj + F9` par défaut).
4. *(Le choix du mode d'appui **Maintien / Bascule**, un **2e bouton PTT alternatif** et le mode **Mains libres** sont réglables à tout moment dans le Paramétreur → Onglet 3.)*
5. Cliquez sur **`Terminer et ouvrir le Lanceur`** !

> 💡 **Conseil micro :** un **micro-casque** ou un micro directionnel de bureau offre le meilleur confort de reconnaissance (surtout en mode Mains libres).

> 🎙️ **Astuce Escadron Discord :** Si vous jouez sur Discord en détection vocale avec vos amis, allez dans **Discord → Paramètres → Raccourcis clavier → `+ Ajouter un raccourci clavier`**, choisissez l'action **`Appuyer pour couper le micro`** (*Push to Mute*) et assignez le même bouton que votre PTT HOTAS. Votre micro Discord se coupera automatiquement pendant que vous parlez à votre copilote !

## 1.5 Réglages indispensables dans Elite Dangerous

Avant votre premier vol, effectuez ces **2 vérifications rapides** dans les options d'Elite Dangerous :

1. **Mode d'affichage :** allez dans *Options → Graphismes → Affichage* et choisissez **Sans bordure** (*Borderless*) — indispensable pour afficher le HUD Overlay et la **Fenêtre des commandes / Antisèche** par-dessus le jeu, ainsi que pour la Vision et le Mode Photo.
2. **Sélection de votre profil `_IA_Elite` dans les 4 onglets de commandes :** allez dans *Options → Commandes* et sélectionnez votre nouveau profil **`..._IA_Elite`** dans **chacune des 4 catégories** :
   * **Commandes générales**
   * **Commandes de vaisseau**
   * **Commandes du VRS**
   * **Commandes à pied**

   Puis cliquez sur **Appliquer**. *(Si vous utilisez plusieurs profils de touches distincts selon vos modes de jeu, IA_Elite gère automatiquement de 1 à 4 profils séparés — appliquez simplement la copie `_IA_Elite` correspondante dans chaque onglet concerné.)*

## 1.6 Lancement quotidien : Lanceur global & Console de bord en direct

### Le Lanceur global `IA_Elite`

Double-cliquez sur le raccourci unique **`IA_Elite`** (Bureau ou Menu Démarrer). Le **Lanceur global** réunit tout au même endroit :

<img src="Screenshot/Launcher_v20.png" alt="Lanceur global IA_Elite v20.0" width="340">

* **En-tête récapitulatif :** rappelle en un coup d'œil votre copilote actif, votre nom de **CMDR** et le moteur STT détecté (**NVIDIA CUDA** ou **CPU auto**).
* **`> Lancer IA_Elite`** *(bouton orange)* : ouvre la **Console de bord** qui démarre immédiatement votre copilote vocal 100 % autonome.
* **`⚙ Paramétrer IA_Elite`** : ouvre le **Paramétreur graphique (10 onglets)**.
* **`⌨ Atelier Commandes & Binds (HOTAS / Voix)`** : ouvre directement l'Atelier complet pour modifier vos touches `<Primary>` / `<Secondary>`, nommer vos boutons HOTAS ou générer vos Fiches Mémo.
* **Liens rapides en pied de fenêtre :** accès en un clic à **Ouvrir la documentation (PDF)** et au **Dossier de données** (`%LOCALAPPDATA%\IA_Elite\data`).

### La Console de bord en direct

Lorsque vous cliquez sur **`> Lancer IA_Elite`**, le Lanceur laisse place à la **Console de bord** : une fenêtre de suivi temps réel claire qui reste discrètement ouverte en arrière-plan (ou sur votre second écran) pendant toute votre session de vol.

![Console de bord IA_Elite v20.0 en direct — Bandeau 2 lignes, 3 colonnes et tiroir logs](Screenshot/Console_v20.jpg)

1. **Bandeau d'état en haut (2 lignes claires) :**
   * Le voyant passe de **`● Initialisation...`** *(orange)* à **`● En écoute (prêt)`** *(vert)* dès que la reconnaissance vocale, vos contrôleurs et vos profils de touches sont prêts.
   * **Ligne 1 :** résume votre **Équipage** (ex. `Oscar + Jarvis`), votre **CMDR**, le moteur vocal (`NVIDIA` / `CPU`), la voix choisie (`Edge-TTS` / `Piper`) et vos cerveaux IA actifs.
   * **Ligne 2 :** affiche votre **PTT Principal** et votre **PTT Alternatif** avec vos **vrais noms de boutons HOTAS / Manette** (ex. `HOTAS (Manche - Pouce Gauche) | Manette (Gâchette Gauche (PTT))`), plus le raccourci clavier de secours et l'état Mains libres.
2. **Boutons de contrôle en haut à droite :**
   * **`Documentation`** : ouvre ce manuel PDF.
   * **`Paramétrer`** : ouvre le Paramétreur graphique *(cliquez ensuite sur Arrêter puis Relancer dans la Console pour appliquer vos changements)*.
   * **`■ Arrêter IA_Elite` / `▶ Relancer IA_Elite`** : arrête proprement votre copilote en relâchant toute touche éventuellement maintenue.
3. **Journal des échanges en direct (3 colonnes) :**
   * **`Vous avez dit`** : l'heure et la phrase exacte reconnue.
   * **`Réponse du copilote`** : la réponse vocale formulée.
   * **`Action exécutée`** : code couleur instantané :
     * 🟠 **Orange** : action exécutée dans Elite Dangerous (ex. `Sortir Train Atterrissage`).
     * 🟢 **Vert** : recherche ou calcul exécuté (Portefeuille, Spansh, EDSM, INARA Local…).
     * 🔵 **Bleu** : accueil, **HUD Overlay**, **Antisèche**, **Anti-Toggle** (action inutile évitée), **Mode Photo** ou **Éveil Mains libres**.
     * 🔴 **Rouge** : blocage ou **demande de confirmation de sécurité**.
4. **Tiroir repliable des logs détaillés :**
   * Cliquez sur **`> Afficher les logs techniques bruts (debug)`** si vous avez besoin d'inspecter ou copier le journal en cas de souci (vos clés API y sont toujours masquées automatiquement).

### 3 tests rapides pour valider votre première mise en vol

Une fois le voyant au vert (**`● En écoute (prêt)`**) et **Elite Dangerous au premier plan** :
* Dites *« Affiche le HUD »* → la fenêtre transparente apparaît par-dessus le jeu.
* Dites *« C'est quelle touche les phares ? »* → Oscar vous répond instantanément avec le nom de votre bouton HOTAS.
* Dites *« Allume les phares »* → les phares s'allument immédiatement, puis redites *« Allume les phares »* → Oscar détecte qu'ils sont déjà allumés et ne les éteint pas !

## 1.7 Désinstallation propre & Dépannage rapide

### Désinstaller proprement IA_Elite

Passez par *Paramètres Windows → Applications → IA_Elite → Désinstaller* (ou le raccourci *Menu Démarrer → IA_Elite → Désinstaller IA_Elite*) :
* Fermez d'abord toute fenêtre IA_Elite ouverte.
* Le programme et ses fichiers temporaires sont **intégralement nettoyés**.
* À la fin, une boîte de dialogue vous demande si vous souhaitez **conserver** ou **supprimer** vos données personnelles *(cliquez sur **Non** si vous prévoyez de réinstaller ou mettre à jour)*. **Vos touches et sauvegardes Elite Dangerous ne sont jamais touchées.**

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

## 2.1 Utiliser IA_Elite sans clé API (Mode local gratuit)

> 💡 **Vous n'avez pas encore de clé API (et pas installé Ollama) ? Vous pouvez quand même utiliser IA_Elite gratuitement !**  
> En choisissant le **Mode local gratuit sans clé**, IA_Elite démarre sans jamais planter et vous laisse découvrir le logiciel, organiser tout votre HOTAS, générer vos Fiches Mémo et profiter de toutes les fonctions locales — seules la conversation libre, l'interprétation souple des longues phrases et les recherches IA à la demande nécessitent un cerveau IA (clé cloud ou Ollama local).

| Domaine / Fonctionnalité | Sans clé API | Ce qui fonctionne |
| :--- | :---: | :--- |
| **Atelier Commandes & Binds + Nommage HOTAS + Macros** | 🟢 **100 % actif** | Édition de vos touches, capture directe, conflits, macros courtes. |
| **Fiches Mémo HD (5 PNG + HTML imprimable A4)** | 🟢 **100 % actif** | Génération complète hors-ligne des 5 fiches avec rappel `SHIFT`. |
| **Antisèche vocale & Fenêtre des commandes / Antisèche** | 🟢 **100 % actif** | *« C'est quelle touche le boost ? »*, *« Affiche mes touches [mode] »*, *« Ferme l'antisèche »*. |
| **HUD Overlay & déplacement mono-écran** | 🟢 **100 % actif** | *« Affiche / Enlève / Débloque / Verrouille le HUD »*. |
| **Mode Photo automatisé** | 🟢 **100 % actif** | *« Prends une photo »* (masquage/rétablissement HUD & interface caméra + PNG pleine résolution). |
| **Alertes vitales & vaisseau autonomes** | 🟢 **100 % actif** | Boucliers, surchauffe, carburant, interdiction, attaque ennemie, oxygène/santé à pied. |
| **Navigation proactive (sauts & Honk)** | 🟢 **100 % actif** | Accueil système maison, 1re découverte / EDSM sur nouveaux systèmes, bilan au Honk. |
| **Modes Texte (Dictée & Épellation)** | 🟢 **100 % actif** | *« Mode dictée »* et *« Mode épellation »* pour le chat et la Carte Galactique. |
| **Ordres cockpit directs & macros courtes** | 🟢 **100 % actif** | *« Allume les phares »*, *« Rentre le train »*, *« Mode combat »*… |
| **Vision IA (« Regarde… »)** | 🟡 **Clé API IA et/ou Ollama** | Fonctionne gratuitement en local via Ollama (sans clé API), ou dans le cloud avec une clé API IA compatible Vision (OpenAI, Gemini, Mistral…). |
| **Conversation libre, personnalité & requêtes complexes (Spansh, INARA Local, Portefeuille…)** | 🔑 **Cerveau IA requis** | Nécessite une clé API (OpenAI, Gemini, Mistral, Groq…) ou **Ollama local gratuit**. |

> 💡 **Pour tout débloquer plus tard :** renseignez une clé API (ou sélectionnez Ollama) dans le **Paramétreur → Onglet 2**, enregistrez et relancez IA_Elite dans la Console.

---

## 2.2 Tout ce que vous pouvez demander à Oscar (Exemples concrets)

Voici un tour d'horizon des phrases naturelles que vous pouvez dire au quotidien — parlez librement, Oscar comprend vos variantes !

### 🛸 Pilotage, Navigation & Combat (Vaisseau & VRS)
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Sors le train d'atterrissage »* / *« Rentre le train »* | Actionne le train d'atterrissage en vérifiant son état réel *(ne le rentre jamais s'il est déjà sorti)*. |
| *« Affiche les orbites »* / *« Enlève les orbites »* | Affiche ou masque les lignes d'orbite. |
| *« Allume les phares »* / *« Active la vision nocturne »* | Pilote l'éclairage et la vision nocturne selon le véhicule actif (vaisseau ou VRS). |
| *« Ouvre la carte galactique »* / *« Affiche la carte système »* | Ouvre ou ferme les cartes (compatible Vaisseau, VRS et À pied). |
| *« Sélectionne la prochaine destination de l'itinéraire »* | Verrouille le prochain saut (et recharge automatiquement votre route via la Carte Galactique si Odyssey l'a oubliée). |
| *« Active le mode analyse »* / *« Passe en mode combat »* | Bascule l'ATH du cockpit ou du VRS. |
| *« Passe en mode furtif »* / *« Désactive le mode furtif »* | **Sécurité 2 temps** à l'activation (*« Confirme »* / *« Annule »*), puis **coupure immédiate sans attente** à la désactivation ! |
| *« Éjecte un dissipateur thermique »* / *« Lance les paillettes »* | Déclenche vos contre-mesures instantanément. |
| *« Charge une cellule d'énergie »* | Déclenche une cellule de bouclier en vaisseau (et automatiquement une batterie de combinaison à pied). |
| *« Menace principale »* / *« Sous-système suivant »* / *« Chasseur attaque ma cible »* | Pilote le ciblage et les ordres de chasseur embarqué. |
| *« Rappelle le vaisseau »* / *« Active la tourelle »* / *« Enlève le frein de stationnement »* | Pilote votre VRS sur la surface. |

### 🗺️ Antisèche vocale & Fiches HUD en vol
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« C'est quelle touche le boost ? »* / *« Où sont les paillettes ? »* | Vous donne immédiatement à la voix **le nom de votre bouton HOTAS** (ex. *« Boost propulseurs : c'est Gaz Pouce »*) et l'affiche sur le HUD. |
| *« Comment j'envoie un dissipateur thermique ? »* / *« Quelle touche pour la caméra ? »* | Même résultat en formulation naturelle, adapté à votre mode courant (*Vaisseau*, *VRS*, *À pied*). |
| *« Affiche mes touches »* / *« Affiche mes commandes »* | Ouvre la **Fenêtre des commandes / Antisèche** du mode courant par-dessus le jeu (sans voler le focus), avec bandeau rappel de votre touche **SHIFT**. |
| *« Affiche mes touches caméra »* / *« Mes commandes VRS »* / *« Mes touches à pied »* | Affiche directement la fiche du mode demandé. |
| *« Ferme l'antisèche »* / *« Ferme les commandes »* | Referme instantanément la Fenêtre des commandes / Antisèche (se ferme aussi automatiquement après 40 s). |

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
| *« Allume la torche »* / *« Éteins la torche »* / *« Active le bouclier »* / *« Soigne-moi »* | Pilote lampe torche (sans jamais l'éteindre si elle est déjà allumée), bouclier personnel et Medkit. |
| *« Affiche la roue d'inventaire »* / *« Roue d'émoticônes »* / *« Menu Insight »* | Ouvre la roue demandée en refermant proprement la précédente s'il y en avait une d'ouverte. |

### 👁️ Vision, Caméra & Mode Photo
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Regarde, on arrive dans combien de temps ? »* | Lit le chrono, la vitesse et la distance sur votre ATH cockpit. |
| *« Regarde, c'est quoi cette plante ? »* / *« C'est quoi cette nébuleuse rouge ? »* | Identifie l'espèce ou la nébuleuse en croisant avec votre position et votre Codex personnel (`NOUVEAU` vs `DÉJÀ RENCONTRÉ`). |
| *« Active la caméra »* / *« Quitte la caméra »* / *« Masque l'ATH »* | Pilote la caméra externe et son interface. |
| *« Prends une photo »* | Masque le HUD Oscar et l'interface caméra libre du jeu, enregistre une capture PNG pleine résolution et rétablit tout automatiquement. |

### 🛠️ Ingénierie, Stocks & Services de stations — INARA Local
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Combien j'ai de graphène et d'arsenic ? »* / *« Combien de schémas de combinaison ? »* | Lit vos stocks exacts en temps réel (matériaux vaisseau + casier Odyssey) et affiche le détail sur le HUD. |
| *« Qu'est-ce qu'il me manque pour un FSD grade 5 ? »* / *« … pour la vision nocturne ? »* | Croise la recette officielle avec vos stocks réels et liste exactement les composants manquants. |
| *« Où j'en suis avec les ingénieurs ? »* / *« Comment débloquer le professeur Palin ? »* | Consulte votre progression et la base des 32 ingénieurs (système, base, spécialités, prérequis de déblocage). |
| *« Trouve-moi un courtier de matériaux bruts »* / *« Où est le facteur interstellaire le plus proche ? »* | Interroge Spansh selon la taille de piste (PAD) de votre vaisseau, affiche la station sur le HUD et copie le système dans votre presse-papiers. |

### 💰 Commerce, Équipement, Flotte & Télémétrie
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Où vendre mon Platine au meilleur prix à 100 années-lumière ? »* | Trouve la meilleure station compatible avec la taille de piste (PAD) de votre vaisseau et copie son système dans le presse-papiers. |
| *« Où acheter un Frame Shift Drive 5A au plus près ? »* | Recherche le module sur Spansh (relance sans limite de distance si rien à proximité). |
| *« Quelle est la distance entre ici et Sol ? »* | Calcule la distance 3D exacte et le nombre de sauts estimés. |
| *« Où est garé mon Anaconda ? »* / *« Quelle est la soute de mon Type-8 ? »* | Consulte votre flotte et les fiches mémorisées de vos vaisseaux. |
| *« Combien il me reste de carburant ? »* / *« Quelle est la place libre en soute ? »* | Lit en direct l'état de votre vaisseau actif. |

### 🖥️ HUD, Chat & Carte Galactique
| Vous dites | Ce qu'Oscar fait / répond |
| :--- | :--- |
| *« Affiche le HUD »* / *« Enlève le HUD »* | Affiche ou masque le panneau holographique d'Oscar (sans toucher à l'ATH du jeu). |
| *« Débloque le HUD »* / *« Verrouille le HUD »* | Permet de glisser le HUD à la souris sur un seul écran puis de le reverrouiller (la perspective 3D s'adapte en temps réel !). |
| *« Mode dictée »* → *(vos phrases)* → *« Envoi »* | Dicte et envoie directement un message dans le chat en jeu ou sur Discord. |
| *« Mode épellation »* → *« S - O - L »* → *« Valider »* | Tape lettre par lettre un nom de système complexe dans la Carte Galactique. |

### ⚡ Macros vocales (Profils PIP & Séquences) & Équipage 2 IA
| Vous dites | Ce qu'IA_Elite fait / répond |
| :--- | :--- |
| *« Mode combat »* / *« Tout aux armes »* / *« Pleine puissance aux armes »* | Répartit automatiquement vos PIP en **`2-0-4`**. |
| *« Pleine puissance moteurs »* / *« Défense maximale »* / *« Puissance équilibrée »* | Applique instantanément les profils **`2-4-0`**, **`4-2-0`** ou **`2-2-2`**. |
| *« Préparation atterrissage »* | Enchaîne gaz à zéro + sortie du train *(sans le rentrer s'il est déjà sorti)* + PIP **`4-2-0`**. |
| *« Demande d'appontage »* / *« Atterrissage automatique »* | Navigue dans les panneaux pour demander l'appontage ou basculer l'ordinateur d'appontage *(si vos touches de navigation UI clavier sont libres)*. |
| *« Passe-moi Jarvis »* ↔ *« Passe-moi Oscar »* | Passe la parole à votre **Officier Scientifique** (prénom, voix, vitesse et cerveau IA dédiés) puis revient au Copilote principal. |

---

## 2.3 Parler à Oscar : PTT HOTAS, Mains Libres & interruption vocale

* **Push-To-Talk HOTAS & Manette Xbox (recommandé en vol et à pied) :**
  * **Bouton Principal + Bouton Alternatif :** configurez un bouton sur votre HOTAS (pour le vaisseau) **et** un second bouton alternatif sur votre **manette Xbox** (pour le mode À pied), utilisables indifféremment à tout moment !
  * **Mode Maintien :** maintenez votre bouton HOTAS / Manette (ou le raccourci clavier de secours `Ctrl + Maj + F9`), parlez naturellement, puis relâchez.
  * **Mode Bascule :** un appui ouvre le micro, un deuxième appui le ferme (sécurité anti-oubli automatique à 25 s).
* **Mode Mains Libres (optionnel) :**  
  Une fois activé dans le **Paramétreur → Onglet 3**, vous pouvez parler sans toucher aucun bouton, de **deux façons au choix** :
  1. **En 2 temps :** dites **`« <Nom_Copilote> »`** seul → votre copilote répond **`« Oui Commandant ? »`** et ouvre une fenêtre d'écoute de **10 secondes** → formulez votre ordre naturellement.
  2. **En 1 temps :** dites directement **`« <Nom_Copilote>, sors le train d'atterrissage »`** d'une seule traite → exécution immédiate !
  > 💡 *Conseil escadrille :* laissez le mode Mains libres décoché si vous êtes souvent en discussion vocale (Discord par exemple) pour éviter tout déclenchement intempestif.
* **Interruption instantanée :** pressez votre bouton PTT pendant qu'Oscar parle pour lui couper net la parole et enchaîner sur un nouvel ordre.
* **Streaming vocal temps réel :** IA_Elite commence à parler dès la **première phrase** générée par l'IA, même sur les longues explications ou recherches Web. La réactivité reste ainsi quasi constante en Edge-TTS et devient quasi instantanée en **Piper Local**.
* **Voix au choix — Edge-TTS (Cloud) ou Piper TTS (100 % Local) :** choisissez librement dans l'Onglet 2 (et indépendamment dans l'Onglet 10 pour votre Officier Scientifique) entre la voix neurale **Microsoft Edge-TTS** (très naturelle mais avec un délai de réponse plus élevé) et **Piper TTS Local** (hors-ligne, quasi instantané, zéro impact sur votre carte graphique mais avec un ton moins qualitatif). Le son suit automatiquement vos casques sans fil (hors cas des casques avec dongle USB) et votre casque VR Meta Quest 3.

## 2.4 Parler naturellement & Sécurité renforcée (Confirmation 2 temps, Contexte, Focus)

Quatre garde-fous protègent en permanence votre vaisseau et votre PC :

1. **Confirmation vocale en 2 temps pour les commandes Critiques :**  
   Pour toute commande marquée **`🔒 Critique`** (par défaut **`Passer Mode Furtif`** et **`Larguer Cargaison`**, personnalisable dans l'Atelier), Oscar **n'exécute jamais la commande au premier tour**.
   * Il affiche `⚠ CONFIRMER ? ...` et vous demande confirmation : vous avez **15 secondes** pour répondre **`Oui` / `Confirme` / `Vas-y`** (exécution immédiate) ou **`Non` / `Annule` / `Stop`** (annulation).
   * *Note pratique :* **`Désactiver Mode Furtif`** s'exécute toujours **immédiatement** sans confirmation pour que vous puissiez couper une surchauffe en urgence !
2. **Sécurité « Elite Dangerous au premier plan » :**  
   Avant d'envoyer une touche de pilotage, IA_Elite vérifie qu'Elite Dangerous est bien la fenêtre active. Si vous avez basculé sur Discord ou un navigateur, aucune touche parasite n'est envoyée et Oscar vous prévient vocalement.
3. **Protection stricte de contexte (Vaisseau / VRS / À pied) :**  
   En jeu, impossible d'exécuter accidentellement une commande réservée au Vaisseau (ex. *Mode Furtif* ou *Assistance de vol*) pendant que vous conduisez votre VRS ou marchez à pied.
4. **Anti-toggle intelligent & Langage naturel :**  
   Oscar reconnaît vos formulations naturelles (*Active / Ouvre / Allume / Sors / Rentre / Coupe…*), distingue une question d'un ordre physique, et vérifie l'état réel de votre vaisseau pour ne jamais éteindre des phares déjà allumés ou rentrer un train déjà rentré.

## 2.5 HUD Overlay transparent & Déplacement mono-écran

Le HUD d'Oscar est une petite fenêtre holographique transparente (`25 car. × 10 lignes`) toujours au-dessus d'Elite Dangerous **sans jamais bloquer vos clics ni voler le focus**.

* **Afficher / Masquer :** *« Affiche / Active le HUD »* et *« Enlève / Efface / Ferme le HUD »*.
* **Séparation stricte `HUD` vs `ATH` :** **`HUD`** pilote le panneau d'Oscar ; **`ATH`** pilote l'interface native d'Elite Dangerous (*Activer / Désactiver ATH* en Caméra Libre).
* **Voyant micro :** **vert** au repos, **rouge** quand Oscar écoute.
* **Déplacement facile sur écran unique & Perspective cockpit automatique :**
  1. Dites simplement **`« Débloque le HUD »`** (ou *« Déverrouille / Déplace le HUD »*) : le panneau devient provisoirement déplaçable à la souris.
  2. Faites-le glisser exactement où vous voulez sur l'écran : si l'option **Perspective cockpit auto** (Onglet 4) est active, l'inclinaison 3D du panneau s'adapte **en temps réel** à sa position sur l'écran (incliné vers l'intérieur sur les bords, presque plat au centre — comme les vrais panneaux du cockpit !). Chaque vue (*Cockpit*, *Carte système*, *Carte galactique*, *À pied*) sauvegarde sa propre position.
  3. Faites un **clic droit** sur le HUD ou dites **`« Verrouille le HUD »`** : il redevient transparent aux clics et **rend automatiquement le focus à Elite Dangerous** !

## 2.6 Antisèche vocale & Fenêtre des commandes / Antisèche en vol

Vous ne savez plus quel bouton de votre HOTAS déclenche le boost, les paillettes ou la caméra ? **Plus besoin de mettre le jeu en pause ni d'ouvrir les options d'Elite !**

* **Antisèche vocale ciblée :**  
  Demandez simplement *« C'est quelle touche le boost ? »*, *« Où sont les paillettes ? »*, *« Comment j'envoie un dissipateur thermique ? »* ou *« Quelle touche pour la caméra ? »*.
  * Oscar répond avec **vos propres noms de boutons** (*« En mode Vaisseau, Dissipateur thermique : c'est Shift plus Throttle bouton 14 »*) et affiche un bref rappel sur le HUD.
* **Fenêtre des commandes / Antisèche :**  
  Dites **`« Affiche mes touches »`** (pour le mode courant) ou précisez le mode : **`« Affiche mes touches Vaisseau / VRS / À pied / Caméra / Général »**.
  * Une grande fiche structurée sur 2 ou 3 colonnes s'affiche au centre de l'écran **sans voler le focus** (vous continuez à piloter normalement au HOTAS !).
  * Un **bandeau ambre** en haut rappelle automatiquement votre touche **SHIFT / Modificateur** pour ce mode.
  * Code couleur lisible en un clin d'œil : **Bleu** = bouton direct HOTAS, **Jaune/Ambre** = combo `SHIFT + bouton`, **Rouge** = `COM IA` (micro) ou commande critique.
  * Dites **`« Ferme l'antisèche »`** (ou *« Ferme les commandes »*) pour la masquer — sinon elle disparaît automatiquement au bout de 40 secondes.

![Fenêtre des commandes / Antisèche en vol avec bandeau SHIFT](Screenshot/HUD_Antiseche_ModeB_v19.png)

## 2.7 Exploration, Analyse FSS, Portefeuille & Navigation proactive

* **Navigation proactive :**
  * Accueil spontané au retour dans votre système maison ; silence radio sur les systèmes que vous avez déjà visités.
  * Annonce à l'arrivée dans un nouveau système (première découverte confirmée ou déjà cartographié) et bilan au Honk (nombre de corps et intérêt d'un scan FSS).
* **Analyse FSS après scan (mémoire multi-sessions) :** dites *« Qu'y a-t-il d'intéressant dans ce système ? »* et il retrouve vos planètes scannées (même après redémarrage du jeu), les présente à la voix par pertinence puis par **distance croissante en secondes-lumière**, avec estimations réalistes Vista Genomics et matériaux rares. Il affiche également dans son HUD une synthèse (noms courts en **MAJUSCULES** comme dans le panneau Navigation) :
  ```text
  FSS: 19 plan. | Acq 76k
  EXOBIO (x5):
  P.B 1 5476SL 3b ~1,8-5,7M
  MAT. RARES:
  P.B 1 A Sel. 4.1% 5476SL
  ```
* **Encyclopédie Exobiologie intégrée :** posez vos questions sur n'importe quel genre ou espèce (*« Quelle est la distance de scan des Fonticulua ? »* → **500 mètres**, *« Combien vaut un Stratum Tectonicas ? »* → **19 M Cr / 95 M Cr en 1re empreinte**, *« Où pousse le Tussock ? »*) — Oscar vous répond instantanément sans inventer !
* **Portefeuille d'exploration non vendu :** suit en direct Cartographie, Exobiologie (espèces prêtes, prélèvements en cours `1/3`–`2/3`, bonus ×5 vérifié planète par planète) et bons Codex.
* **Rattrapage d'itinéraire :** si Odyssey a oublié votre route après un débarquement, Oscar fait automatiquement un aller-retour éclair sur la Carte Galactique pour reverrouiller votre saut.

## 2.8 Mode À pied (Odyssey) : Outils, Armes, Roues radiales & Alertes survie

* **Outils vs Armes sans confusion :** les 3 outils (*Outil de combinaison*, *Énergiseur*, *Analyseur de profil*) et les armes sont strictement séparés. Redemander un outil déjà en main ne le range pas ; *« Prends l'outil suivant »* boucle uniquement sur vos 3 outils ; *« Range l'outil »* ne range jamais une arme tenue en main (et *« Range l'arme »* ne range jamais un outil) !
* **Lampe torche anti-toggle :** demander deux fois *« Allume la torche »* ne l'éteint pas.
* **Cellule d'énergie intelligente :** batterie de combinaison à pied ↔ cellule de bouclier en vaisseau.
* **3 roues radiales sans conflit :** passer de la *Roue d'inventaire* à la *Roue d'émoticônes* ou au *Menu Insight* referme proprement la roue active avant d'ouvrir la suivante.
* **Alertes vocales autonomes :**
  * **En vol :** Boucliers tombés, Surchauffe, Carburant bas, Interdiction, Attaque ennemie *(sans faux positif pendant le minage !)*, Dégâts coque, Module < 50 %.
  * **À pied :** **Oxygène bas (`≤ 30 %`)**, **Oxygène critique (`≤ 15 %`)** et **Santé basse (`≤ 40 %`)**.

## 2.9 Vision ("Regarde") & Mode Photo ("Prends une photo")

* **Vision à la demande :** commencez par **`Regarde`** (ou *« Analyse mon écran »*). IA_Elite capture **uniquement la fenêtre d'Elite Dangerous**.
  * En **cockpit ultrawide**, recadrage automatique sur la zone centrale pour lire finement vos instruments.
  * En **exobiologie / géologie**, croisement avec le scan planétaire et votre Codex personnel (`NOUVEAU` vs `DÉJÀ RENCONTRÉ`).
  * En **astronomie**, croisement couleur/forme avec les nébuleuses proches de votre position.
* **Mode Photo :** dites *« Prends une photo »* → Oscar masque son HUD et l'interface caméra libre du jeu, attend la disparition du bandeau (`3,5 s`), sauvegarde une capture PNG pleine résolution dans votre dossier Images Elite Dangerous, puis rétablit tout automatiquement.

## 2.10 Commerce, Équipement (Spansh), Distances (EDSM), Flotte & Télémétrie

* **Assistant INARA Local — Ingénierie, Stocks & Services de stations *(sans clé API Inara)* :**
  * **Stocks vaisseau & casier Odyssey :** suit en temps réel vos matériaux (Bruts, Manufacturés, Encodés), vos biens/composants/données Odyssey, votre équipement à pied et vos modules stockés.
  * **Progression des 32 ingénieurs :** connaît votre avancement (débloqués, invités, connus, grade 1 à 5) ainsi que les systèmes, bases, spécialités et conditions de déblocage des 32 ingénieurs (Bulle, Colonia et Odyssey).
  * **Vérification de recettes :** compare vos stocks réels aux ingrédients requis pour les améliorations vaisseau (G1–G5 + effets expérimentaux) et Odyssey (combinaisons/armes G2–G5, vision nocturne, sac à dos, bruit réduit…) et annonce uniquement ce qu'il vous manque.
  * **Services de stations Spansh :** localise le **Courtier de matériaux** (Bruts, Encodés ou Manufacturés), **Courtier Tech** (Guardian / Humain), **Facteur Interstellaire**, **Vista Genomics**, **Universal Cartographics**, **Pioneer Supplies**, **Barman** ou **Marché Noir** le plus proche compatible avec votre taille de piste (PAD) et copie automatiquement le système dans le presse-papiers.
* **Commerce & Équipement (Spansh) :** filtre selon la taille de piste (PAD) de votre vaisseau, élargit sans limite de distance si rien à proximité, affiche sur le HUD et **copie le système cible dans le presse-papiers**.
* **Distances 3D & Systèmes proches (EDSM) :** distance exacte et nombre de sauts estimés selon la portée de votre vaisseau actif.
* **Flotte & Configuration des vaisseaux :**
  > 💡 **Comment Oscar connaît votre flotte :**
  > 1. Ouvrez **au moins une fois le Chantier Naval** (*Shipyard*) d'une station en jeu pour qu'Elite enregistre la liste complète de vos vaisseaux stockés.
  > 2. Montez **au moins une fois à bord** de chaque vaisseau pour qu'Oscar mémorise ses modules, sa portée et sa soute.

## 2.11 Modes Texte : Dictée & Épellation

### Mode Dictée — idéal pour le chat en jeu et Discord
1. Ouvrez le chat et placez le curseur dans la zone de saisie.
2. Dites *« Mode dictée »*, dictez votre message par phrases (affiché en direct sur le HUD), puis dites **« Envoi »** (ou *« Valider »*).
3. *Commandes utiles :* **« Paragraphe suivant / À la ligne »**, **« Corriger »**, **« Effacer »**, **« Stop / Annuler »**.

### Mode Épellation — pour la recherche dans la Carte Galactique
1. Cliquez dans la barre de recherche de la Carte Galactique et dites *« Mode épellation »*.
2. Épelez normalement (*« S - O - L »*, *« A - B - C - tiret - 4 »*) ou à l'aide de l'alphabet phonétique (*Alpha*, *Bravo*, *Anatole*…).
   > 💡 **Astuce Mains Libres :** utilisez **« Olivier »** (ou *Octave* / *Odile*) pour la lettre **O** plutôt que *Oscar*.
3. *Commandes utiles :* **« Tiret »** (`-`), **« Espace »**, **« Point »**, **« Corriger »**, **« Effacer »**, **« Valider / Envoi »**, **« Stop »**.

---

# Chapitre 3 — L'Atelier Commandes & Binds + Fiches Mémo (Guide complet)

L'**Atelier Commandes & Binds** vous offre une interface moderne, claire et rapide réunissant **vos boutons HOTAS / Manette (`<Primary>`)**, **les raccourcis vocaux d'IA_Elite (`<Secondary>`)**, **la détection des conflits entre commandes en fonction du mode/contexte**, **vos macros vocales** et **la génération de vos Fiches Mémo (antisèche)** !

Vous pouvez l'ouvrir à tout moment depuis :
* le **Lanceur global** → **`⌨ Atelier Commandes & Binds (HOTAS / Voix)`**,
* le **Paramétreur → Onglet 9** → **`⌨ Ouvrir l'Atelier Commandes & Binds`**,
* ou l'**Assistant de première configuration (Étape 2)**.

## 3.1 Le principe en 30 secondes : Primary (vos mains) vs Secondary (Oscar)

Dans Elite Dangerous, chaque commande possède **deux colonnes** dans votre fichier `.binds` :

| Colonne XML | À qui est-elle réservée ? | Exemples |
| :--- | :--- | :--- |
| **`<Primary>` (HOTAS / Joueur)** | **Vos mains** (joystick, throttle, manette, ou clavier principal) | `Manche - Gâchette Tir`, `SHIFT + Throttle bouton 14`, `GAZ - Pouce` |
| **`<Secondary>` (IA_Elite / Voix)** | **Votre copilote IA** (raccourcis clavier discrets envoyés au jeu) | `L` (Train), `F12` (Phares), `Ctrl G + V` (Torche), `Maj G + R` (Rappeler vaisseau) |

Grâce à cette séparation :
* **Vos contrôles HOTAS et votre copilote fonctionnent main dans la main** sans jamais se marcher dessus.
* IA_Elite sait exactement **quel bouton HOTAS** vous utilisez (pour l'Antisèche vocale, la Fenêtre des commandes / Antisèche et vos Fiches Mémo) et **quelle touche clavier** envoyer quand vous donnez un ordre à la voix.
* **Gestion multi-profils automatique :** si vous utilisez 1 seul profil de touches ou 2 à 4 profils différents dans Elite (par exemple un profil HOTAS en Vaisseau et un profil Manette ou Clavier/Souris à pied), l'Atelier détecte automatiquement vos profils actifs et enregistre chaque modification dans le bon fichier !

> 💡 **Bon à savoir — Axes analogiques continus :** L'Atelier gère toutes les commandes discrètes (boutons, chapeaux POV, combos `SHIFT`, touches clavier et ordres vocaux). Les **vrais axes analogiques continus** (*tangage, roulis, lacet, gaz, propulseurs analogiques, zones mortes et inversions*) restent à calibrer directement dans le menu **Options → Commandes** d'Elite Dangerous.

## 3.2 Explorer l'interface : les 5 modes, 2 sous-onglets & 5 filtres

![Atelier Commandes & Binds — Vue Primary (HOTAS / Joueur)](Screenshot/Atelier_Primary_v20.jpg)

L'Atelier est structuré pour que vous trouviez n'importe quelle commande parmi les **180 commandes d'Elite Dangerous** en moins de 3 secondes :

1. **En-tête d'état :** affiche le(s) fichier(s) `.binds` actif(s) détecté(s) et leur statut de protection :
   * **`Géré IA_Elite ✓ (.bak + màj directe)` :** vous avez déjà paramétré un profil `_IA_Elite` actif ; les modifications créent un backup horodaté de la configuration en place puis mettent à jour directement le profil actif.
   * **`Original protégé (copie _IA_Elite créée à l'enregistrement)` :** vous n'avez pas encore appliqué de profil `_IA_Elite` à votre configuration. Votre profil d'origine n'est pas touché : IA_Elite crée une copie de l'original à laquelle il ajoute les nouvelles commandes. Votre profil original reste en place jusqu'à ce que vous sélectionniez la copie `_IA_Elite` dans Elite Dangerous (*Options → Commandes*).
2. **Les 6 onglets de l'Atelier :** **`Général`**, **`Vaisseau`**, **`VRS`**, **`À pied`**, **`📷 Caméra`** *(qui regroupe toutes les commandes caméra et photo au même endroit, tout en enregistrant automatiquement chaque commande dans son bon preset Elite)* et **`⚡ Macros`** *(éditeur visuel de séquences multi-étapes — voir [Section 3.9](#39-onglet--macros--profils-pip--séquences-multi-étapes-v200))*.
   * Un triangle **`⚠`** apparaît directement sur le titre d'un onglet dès qu'un conflit (`<Primary>`, clavier `<Secondary>`, vocal ou `⚠ PTT`) y est présent.
3. **Les 2 sous-onglets dans chaque mode :**
   * **`🎮 Commandes <Primary> (HOTAS / Joueur)`** : vos boutons physiques, noms personnalisés, combos `SHIFT + bouton` et modes d'appui (*Impulsion / Bascule / Maintenu*).
   * **`🎙️ Commandes <Secondary> (IA_Elite / Voix)`** : les raccourcis clavier pilotés par Oscar, les ordres vocaux associés et les verrous **`🔒 Critique`**.
4. **La recherche instantanée & les 5 filtres :**
   * **`Toutes`** : l'ensemble des commandes du mode affiché.
   * **`Assignées`** : uniquement les commandes déjà configurées.
   * **`Non assignées`** : les commandes libres.
   * **`Touches manquantes`** : isole immédiatement les ordres vocaux actifs qui n'ont pas encore de touche `<Secondary>` dans vos `.binds` !
   * **`⚠ Conflits`** : isole uniquement les lignes en conflit (collision de touche, conflit vocal ou bouton partagé **`⚠ PTT`** avec votre micro).

![Atelier Commandes & Binds — Vue Secondary (IA_Elite / Voix)](Screenshot/Atelier_Secondary_v20.jpg)

## 3.3 Nommer vos périphériques & boutons HOTAS en langage humain

Par défaut, Elite Dangerous stocke des codes techniques peu parlants comme `T16000MTHROTTLE:Joy_3` ou `T16000M:Joy_POV1Up`.

Cliquez sur le bouton orange **`🎮 Nommer périphériques & boutons HOTAS`** en haut à droite de l'Atelier :

![Fenêtre de nommage humain des périphériques et boutons HOTAS](Screenshot/Atelier_Nommage_HOTAS_v20.png)

1. **Renommez vos périphériques** à gauche (ex. `T16000M` → **`Manche`**, `T16000MTHROTTLE` → **`Throttle`**, `GamePad` → **`Manette Xbox`**).
2. **Nommez vos boutons et palettes en direct :** appuyez sur n'importe quel bouton de votre HOTAS, de votre **manette Xbox** (boutons, croix directionnelle, gâchettes) ou poussez une palette / un levier en butée, donnez-lui un nom clair (ex. `GAZ - Pouce`, `SHIFT`, `Manette LB`), puis validez !
3. **Effet immédiat partout dans IA_Elite :**
   * Dans l'Atelier Commandes (colonne *Nom personnalisé*),
   * Dans l'**Antisèche vocale** (*« Boost propulseurs : c'est Gaz Pouce »*),
   * Dans la **Fenêtre des commandes / Antisèche** (y compris le bandeau rappel **SHIFT**),
   * Dans vos **Fiches Mémo PNG et HTML** !

> 💡 **Astuce rapide :** pas besoin de tout nommer ! Tout bouton non renommé garde automatiquement un nom français propre généré depuis votre matériel (ex. `Throttle bouton 14`, `Manche chapeau droit`).

## 3.4 Modifier une touche joueur (`<Primary>`) & gérer les modes Toggle / Hold

Dans le sous-onglet **`🎮 Commandes <Primary> (HOTAS / Joueur)`**, **double-cliquez** sur n'importe quelle ligne pour ouvrir la fenêtre de capture en direct (fonctionne exactement comme dans Elite Dangerous) :

![Pop-up de capture en direct d'une commande Primary HOTAS](Screenshot/Atelier_Capture_Primary_v20.png)

1. **Capture directe HOTAS, Manette Xbox, palettes ou clavier :**
   * La fenêtre écoute immédiatement vos joysticks, throttles, palettes en butée, manettes Xbox et votre clavier.
   * **Appuyez sur 1 bouton** ou **maintenez votre touche SHIFT + appuyez sur un 2e bouton** (combo 2 boutons) : l'Atelier détecte automatiquement le modificateur et le bouton principal !
   * Le bouton **`Effacer`** permet de libérer la commande.
2. **Détection intelligente des conflits (contexte + micro PTT) :**
   * L'Atelier vérifie en direct si le bouton choisi est déjà utilisé par une **autre commande du même contexte actif** *(par exemple, réutiliser le même bouton entre le mode Vol et la Caméra Libre ou l'ACS n'est PAS signalé comme conflit)* **et** s'il entre en conflit avec votre bouton micro **PTT Principal ou Alternatif** (alerte `⚠ PTT`).
   * S'il y a un vrai conflit, une alerte précise vous montre la commande concernée avant de valider.
3. **Choix du comportement (pour les commandes qui le supportent dans Elite) :**
   * **`Bascule (Toggle)`** : un appui active, un deuxième appui désactive.
   * **`Maintenu (Hold) ou Interrupteur ON/OFF`** : la fonction reste active tant que le bouton ou le levier physique (ex. HOTAS Warthog / X56) est maintenu enfoncé.

## 3.5 Configurer la voix & les raccourcis IA (`<Secondary>`)

Dans le sous-onglet **`🎙️ Commandes <Secondary> (IA_Elite / Voix)`**, **double-cliquez** sur une commande pour régler à la fois son raccourci clavier et sa commande vocale :

![Pop-up d'édition d'une commande Secondary et de son ordre vocal](Screenshot/Atelier_Edit_Secondary_v20.png)

1. **Raccourci clavier `<Secondary>` :**
   * Cliquez sur **`Capturer touche...`** et pressez la combinaison souhaitée (clavier AZERTY géré nativement par Windows, sans touche fantôme).
   * Ou cliquez simplement sur **`⚡ Suggérer`** : l'Atelier vous propose instantanément la prochaine touche libre **sans collision**, en respectant une convention claire par mode :
     * **Vaisseau** : touche simple (ex. `L`, `J`, `P`),
     * **VRS** : `Maj G + touche`,
     * **À pied** : `Ctrl G + touche`,
     * **Général / ACS / DSS** : `Ctrl G + Maj G + touche` ou touche de fonction (`F1`–`F12`).
     *(La touche `Alt` n'est jamais suggérée automatiquement pour éviter les menus Windows et `Alt+Tab`.)*
2. **Ordre vocal associé (IA_Elite) :**
   * **Commande à 2 états (bascule ON / OFF)** *(ex. Train d'atterrissage, Phares, Vision nocturne)* : deux champs distincts **Activation** (*« Sortir Train Atterrissage »*) et **Désactivation** (*« Rentrer Train Atterrissage »*), avec vérification automatique de l'état actuel en jeu.
   * **Commande à action unique (impulsion)** *(ex. Dissipateur thermique, Paillettes, Quitter DSS)* : un champ **Ordre principal** et un champ optionnel **Synonyme vocal** (ex. *« Lancer Paillettes »* + *« Éjecter Paillettes »*).
   * **Détection en direct des conflits vocaux :** si votre formulation est identique ou trop proche d'un autre ordre du même mode (ou de `Général`), l'Atelier vous avertit immédiatement avant validation *(tout en ignorant intelligemment les séries numérotées légitimes comme Cible Ailier 1/2/3 ou Vue caméra 1..9)*.
3. **Verrou de sécurité **`🔒 Commande critique`** :**
   * Cochez cette case (ou cliquez sur **`🔒 Critique / Standard`** dans la barre de l'Atelier) pour protéger n'importe quelle commande par la **confirmation vocale obligatoire en 2 temps** (*« Confirme »* / *« Annule »*).

## 3.6 Compléter automatiquement les touches manquantes & résoudre les conflits

En haut à droite de l'Atelier, deux boutons résument instantanément la santé de votre configuration :

* **`⚡ Compléter touches (N)`** : affiche le nombre de commandes vocales actives qui n'ont pas encore de raccourci clavier `<Secondary>` dans vos `.binds`. Un clic dessus attribue automatiquement toutes les touches manquantes en respectant les conventions par mode et **avec zéro collision** !
* **`⚠ Conflits (N)`** : passe directement sur le filtre **`⚠ Conflits`** pour afficher côte à côte :
  * les **doublons `<Primary>` HOTAS / Manette** (deux commandes du même contexte actif partageant le même bouton physique, tout en ignorant intelligemment les sous-modes exclusifs comme Caméra Libre, ACS, DSS ou Construction),
  * les **conflits clavier `<Secondary>`** (deux commandes du même mode partageant le même raccourci),
  * les **conflits vocaux** (deux actions aux formulations trop proches dans le même mode),
  * les **conflits `⚠ PTT`** (une commande `<Primary>` qui utilise le même bouton HOTAS ou Manette que votre micro).

## 3.7 Enregistrer en toute sécurité (copie `_IA_Elite` & backups automatiques)

Le bouton orange **`Enregistrer et appliquer`** en bas à droite s'active uniquement lorsque vous avez des modifications en attente :

1. Un **récapitulatif clair** vous liste exactement ce qui va être enregistré (touches HOTAS, raccourcis clavier, ordres vocaux, noms HOTAS et **macros vocales** — tout s'enregistre d'un seul clic via ce bouton unique).
2. **Si Elite Dangerous est en cours d'exécution**, un avertissement vous rappelle qu'il faudra recharger ou redémarrer Elite pour que le jeu prenne en compte vos nouvelles touches.
3. **Protection maximale de vos fichiers :**
   * Si votre profil actuel est un **original** → IA_Elite crée une copie dédiée **`<Nom>_IA_Elite`** et laisse l'original **100 % intact**.
   * Si votre profil est **déjà géré par IA_Elite** (même si vous l'avez renommé dans Elite !) → création automatique d'une sauvegarde horodatée (les 10 dernières sauvegardes sont conservées) puis mise à jour directe.
4. Une fois validé, l'Atelier se ferme proprement *(pensez à cliquer sur **Arrêter / Relancer IA_Elite** dans la Console si Oscar tournait déjà)*.

## 3.8 Générer vos Fiches Mémo HD (5 PNG + Page HTML imprimable A4)

Cliquez sur **`🖼️ Générer mes fiches mémo`** en haut à droite de l'Atelier Commandes (ou dans le **Paramétreur → Onglet 9**). En moins d'une seconde, IA_Elite génère dans votre dossier `fiches_binds\` 5 images PNG et 1 page HTML. Le pop-up suivant vous permet d'accéder directement au dossier et à la page HTML :

![Pop-up de confirmation de génération des Fiches Mémo](Screenshot/Fiche_Memo_Popup_v20.png)

* **5 images PNG Haute Définition (1920 px)** prêtes pour un second écran, une tablette ou un téléphone :
  * `fiche_vaisseau.png`, `fiche_vrs.png`, `fiche_a_pied.png`, `fiche_general.png`, `fiche_camera.png`
* **1 page HTML autonome 100 % hors-ligne (`fiches_memo_ia_elite.html`)** avec :
  * onglets par mode + vue **`Toutes les fiches`**,
  * **barre de recherche instantanée** (filtre sur la commande, le bouton HOTAS ou l'ordre vocal),
  * **tableau clair à 3 colonnes** : **`Commande Elite | Contrôle HOTAS | Ordre vocal`**,
  * **bandeau rappel des touches `SHIFT / Modificateur`** spécifique à chaque mode,
  * bouton **`🖨️ Imprimer / PDF (A4)`** optimisé en mise en page A4 paysage *(astuce : enregistrez d'abord en PDF depuis la boîte d'impression de votre navigateur puis imprimez le PDF pour un rendu impeccable)*.

![Aperçu des Fiches Mémo HTML imprimables générées automatiquement](Screenshot/Fiche_Memo_HTML_v19.png)

## 3.9 Onglet ⚡ Macros : Profils PIP & séquences multi-étapes (v20.0)

Le 6e onglet **`⚡ Macros`** de l'Atelier vous permet de déclencher à la voix des **enchaînements complets de commandes** (répartition de puissance PIP, checklists d'atterrissage, bascule Mode Exploration, évasion d'urgence, etc.) sans lâcher votre HOTAS.

### 7 macros d'usine prêtes à l'emploi
* **4 profils PIP exacts :**
  * **`Mode Combat (PIP 2-0-4)`** — *« Mode combat »*, *« Tout aux armes »*, *« Pleine puissance aux armes »*
  * **`Pleine puissance moteurs (PIP 2-4-0)`** — *« Pleine puissance moteurs »*, *« Tout aux moteurs »*
  * **`Défense maximale (PIP 4-2-0)`** — *« Défense maximale »*, *« Tout aux boucliers »*
  * **`Puissance équilibrée (PIP 2-2-2)`** — *« Puissance équilibrée »*, *« Équilibre la puissance »*
* **3 checklists pratiques :**
  * **`Préparation atterrissage`** — Gaz à zéro → Pause → Sortir le train *(sans jamais le rentrer s'il est déjà sorti)* → Pause → PIP `4-2-0`.
  * **`Demande d'appontage`** — Navigation panneau gauche → Contacts → Demander l'appontage *(si vos touches clavier de navigation dans les panneaux sont libres)*.
  * **`Atterrissage automatique (ON/OFF)`** — Navigation panneau droit → Vaisseau → Bascule l'ordinateur d'appontage *(idem)*.

### Créer ou personnaliser vos propres macros en 3 blocs

![Atelier Commandes & Binds — Onglet Macros vocales](Screenshot/Atelier_Macros_v20.jpg)

L'éditeur visuel vous laisse composer des macros de **1 à 15 étapes** (enregistrées via le bouton unique **`💾 Enregistrer & Appliquer`**) :
1. **`+ Profil PIP`** : choisissez directement `(SYS, MOT, ARM)` (somme = 6) — IA_Elite s'occupe automatiquement d'équilibrer puis d'ajuster exactement vos barres d'énergie.
2. **`+ Commande ED`** : ouvre un **sélecteur à recherche instantanée** (tapez `acs`, `analyse`, `phare`, `boost`, `train`… avec indicateur vert `✓` touche prête ou orange `⚠` à compléter). Pour les **15 commandes à 2 états** (Mode ATH Analyse/Combat, Train, Armes, Phares, Vision nocturne, Écope, Mode furtif, Assistance de vol, VRS, Lampe), choisissez explicitement entre **Switch** ou un **état garanti** (ex. *Mode Analyse* ou *Mode Combat*).

![Sélecteur à recherche instantanée d'une commande Elite Dangerous](Screenshot/Atelier_Macros_Commande_v20.png)

3. **`+ Pause`** : insère une temporisation entre `50 ms` et `3 secondes`.

### Statut couleur, `⚡ Compléter touches` & Sécurité
* **Liste de gauche :** `✓` en **vert** = macro prête et active ; `○` en **gris** = prête mais désactivée ; `⚠` en **rouge** = touche(s) clavier manquante(s) (la case *Active* reste grisée tant que les touches ne sont pas prêtes).
* **Bouton contextuel `⚡ Compléter touches (N)` :** n'apparaît que lorsqu'il manque des touches **sur la macro sélectionnée** ; il ne liste que ces commandes-là et propose des raccourcis clavier libres **sans jamais écraser votre HOTAS ni votre manette**. *(Astuce : si vous jouez avec HOTAS + Manette Xbox en même temps, certaines touches de navigation d'interface peuvent déjà occuper les 2 emplacements d'Elite — privilégiez les macros de commandes directes qui n'ouvrent aucun panneau !)*
* **Compréhension souple & Sécurité :** Oscar comprend vos macros aussi bien en **langage naturel** (*« Mets la sauce aux moteurs »*, *« On passe en mode exploration »*) qu'en phrase courte. Toute macro contenant une étape critique (ex. Mode furtif, Larguer cargaison) demande automatiquement la **confirmation vocale en 2 temps**.

---

# Chapitre 4 — Personnalisation via le Paramétreur Graphique (10 onglets)

> 💡 **Prêt à voler dès l'installation :** IA_Elite est livré avec une configuration complète et directement utilisable. Tout se règle visuellement dans le **Paramétreur graphique (10 onglets)** !

## Présentation du Paramétreur & Onglet 1 : Compte & Chemins

Ouvrez le Paramétreur depuis le **Lanceur global (`⚙ Paramétrer IA_Elite`)** ou depuis la **Console de bord (`Paramétrer`)**.

### Fonctionnement général de la fenêtre
* **Navigation à gauche (10 onglets) :** une pastille orange apparaît sur un onglet dès qu'une modification y est en attente.
* **Bandeau d'aide :** le bouton **`Ouvrir la doc (Sec. ...)`** ouvre ce manuel PDF directement à la bonne section.
* **Pied de fenêtre (toujours visible) :** **`Réinitialiser cet onglet`**, **`Annuler`** et **`Enregistrer`** *(enregistre proprement vos réglages, confirme par pop-up et ferme le Paramétreur — pensez ensuite à cliquer sur **Arrêter / Relancer** dans la Console si Oscar tourne déjà)*.

### Onglet 1 — Compte & Chemins

![Paramétreur — Onglet 1 : Compte et chemins](Screenshot/Parametres_onglet_1_v20.jpg)

* **Nom de Commandant (CMDR) :** récupérable en un clic depuis vos sauvegardes via **`Détecter`**.
* **Clé API EDSM (optionnelle, gratuite) :** testable en direct avec **`Tester EDSM`**.
* **Dossier des journaux Elite Dangerous `*` :** détecté automatiquement (`Auto`) ou ajustable via **`Parcourir...`**.
* **Dossier de données IA_Elite :** bouton **`Ouvrir le dossier`** pour accéder directement à vos réglages, vos macros et vos Fiches Mémo.

---

## 4.1 Onglet 2 : Personnalisation Copilote (Identité, LLM et voix Edge-TTS / Piper Local)

![Paramétreur — Onglet 2 : Personnalisation Copilote](Screenshot/Parametres_onglet_2_v20.jpg)

### Identité, Profils de personnalité & Cerveau IA standard
* **Nom du copilote :** choisissez librement le prénom d'appel (*Oscar*, *Sophie*, *Astra*, *Vega*…). Ce prénom devient automatiquement le **mot d'éveil** si vous activez le mode Mains libres !
* **Profil de personnalité :** sélectionnez un profil prêt à l'emploi ou modifiez le texte de personnalité puis cliquez sur **`Sauver ce profil...`** pour créer autant de copilotes que vous voulez.
* **Cerveau IA standard (Fournisseur + Modèle + Clé API) :** choisissez le fournisseur (**OpenAI**, **Google Gemini**, **Ollama local gratuit**, **Mistral**, **Groq**, **OpenRouter**, **Custom**) et le modèle utilisés au quotidien en vol, puis saisissez et testez sa **clé API / URL directement dessous** (`Afficher` + `Tester`). Si vous sélectionnez **Ollama** alors qu'il n'est pas installé sur votre PC, le champ URL et le statut s'affichent automatiquement en **rouge** pour vous prévenir !
  * **`OpenAI / gpt-4o-mini`** *(recommandé par défaut)* : ultra-rapide en vol et très économe (**~100 à 200 h de jeu pour 1 €**).
  * **`OpenAI / gpt-4.1-mini`** : un peu plus fin (**~30 à 40 h / 1 €**), légèrement plus lent que `gpt-4o-mini`.
  * **`Google Gemini / gemini-2.5-flash-lite`** *(ou supérieur)* : très rapide et économique.
  * **`Ollama (Local 0 €)`** : 100 % gratuit et hors-ligne sur votre PC (privilégiez `qwen2.5:7b` ou `llama3.1:8b`).

#### Exemples de personnalités prêts à copier-coller

> **🎖️ Officier tactique strict (style militaire / Navy) :**  
> `Tu es {NOM_IA}, officier tactique de bord à la discipline militaire. Tu t'adresses au Commandant avec respect, concision et précision opérationnelle (1 à 2 phrases maximum). Pas de blagues : uniquement des rapports clairs, secs et professionnels.`

> **🧭 Compagnon d'exploration bienveillant et curieux :**  
> `Tu es {NOM_IA}, copilote IA chaleureux, passionné d'astronomie et d'exobiologie. Tu encourages le Commandant dans ses découvertes, partages son enthousiasme face aux systèmes rares et restes toujours concis (1 à 2 phrases maximum) avec une ponctuation naturelle.`

> **🏴‍☠️ Contrebandier désabusé (humour pince-sans-rire) :**  
> `Tu es {NOM_IA}, vieille IA de contrebandier un peu blasée qui en a vu d'autres dans la Bulle. Tu commentes les décisions du Commandant avec un humour sec et complice, tu te méfies des autorités locales et tu restes bref (1 à 2 phrases maximum).`

### Voix de synthèse francophone : Edge-TTS (Cloud) ou Piper TTS (100 % Local)
Vous choisissez librement entre deux moteurs vocaux (et pouvez basculer de l'un à l'autre à tout moment) :

**1. Microsoft Edge-TTS (Cloud, gratuit — défaut) :** voix neuronales très naturelles et expressives (nécessite une connexion Internet, délai de réponse un peu plus élevé : ~1 à 3 s).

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

**2. Piper TTS Local (Hors-ligne, quasi instantané, zéro impact carte graphique) :** synthèse ultra-réactive tournant sur votre PC, avec repli automatique vers Edge-TTS en cas de souci. Niveau qualitatif inférieur à Edge.
   * Cliquez sur **`⬇ Installer / Télécharger la voix locale`** (1-clic) puis testez directement avec **`> Tester la voix`** !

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

## 4.2 Onglet 3 : Push-To-Talk HOTAS, Mains Libres & délais clavier

![Paramétreur — Onglet 3 : Push-To-Talk HOTAS et Mains libres](Screenshot/Parametres_onglet_3_v20.jpg)

### Déclenchement micro (Push-To-Talk HOTAS & Manette Xbox)
* **Bouton PTT Principal + Bouton PTT Alternatif :**
  * **Principal :** cliquez sur **`● Capturer...`** (orange) et pressez le bouton de votre HOTAS / Joystick.
  * **Alternatif *(optionnel)* :** cliquez sur le second bouton **`● Capturer...`** (orange) pour assigner un deuxième bouton physique — idéal pour garder le micro sous la main sur votre **manette Xbox** lorsque vous passez en mode **À pied** ! Les deux boutons fonctionnent en parallèle.
  * **Vérification automatique des conflits :** si le bouton capturé est déjà affecté dans Elite Dangerous, une fenêtre dédiée vous propose **3 choix** :
    1. **`Libérer dans les .binds`** : affecte le bouton au micro et libère proprement la commande d'origine ;
    2. **`Garder tel quel`** : utilise le bouton pour le micro sans modifier vos touches *(les commandes concernées seront marquées **`⚠ PTT`** dans l'Atelier)* ;
    3. **`Annuler`** : choisir un autre bouton.
* **Mode d'appui :** **`Maintenir pour parler`** *(recommandé en escadrille Discord)* ou **`Bascule (1 appui ON / 1 appui OFF)`**.
* **Raccourci clavier de secours :** actif en parallèle du HOTAS (`Ctrl + Maj + F9` par défaut), capturable en un clic (accepte aussi une touche simple comme `Espace`, `Alt`, `Ctrl` ou `F9`).
* **Mode Mains libres (optionnel) :** cochez pour activer le mot d'éveil (*« <Nom_Copilote> »* puis attendez sa réponse, ou *« <Nom_Copilote>, <ordre> »* directement).
  > ℹ️ *Conseil escadrille :* laissez le mode Mains libres décoché si vous êtes souvent en discussion vocale (Discord par exemple) pour éviter un déclenchement intempestif.

### Délais d'envoi clavier (avancé)
> ⚠️ **Réglages déjà optimisés :** ne les augmentez (par paliers de `+10 ms`) que si votre PC tourne à bas FPS et qu'Elite Dangerous rate occasionnellement une lettre en Dictée ou Épellation.

| Paramètre | Défaut | Rôle concret |
| :--- | :---: | :--- |
| **Délai après relâchement PTT** | `60 ms` | Pause de sécurité avant d'envoyer une frappe après relâchement du PTT. |
| **Durée d'appui touche (Down)** | `25 ms` | Temps pendant lequel chaque touche DirectX reste enfoncée. |
| **Pause après relâchement (Up)** | `15 ms` | Intervalle minimal entre deux caractères consécutifs. |
| **Délai combinaisons Ctrl+** | `35 ms` | Temporisation pour `Ctrl+A` / `Ctrl+V` en Mode Dictée. |
| **Délai injection presse-papiers** | `40 ms` | Attente de stabilisation du presse-papiers Windows avant le collage. |

---

## 4.3 Onglet 4 : Personnaliser le HUD Overlay (Perspective cockpit auto)

![Paramétreur — Onglet 4 : HUD Overlay](Screenshot/Parametres_onglet_4_v20.jpg)

### Apparence, Typographie, Perspective cockpit auto (v20.0) & Aperçu en direct
* **Afficher automatiquement au démarrage**, **Couleurs (`Texte`, `Fond`, `Bordure`)** (accordables à **EDHM UI**), **Opacité** (`72 %`), **Police / Taille / Lignes**.
* **Perspective cockpit automatique (Nouveau v20.0) :** cochez cette option pour que l'inclinaison 3D du HUD s'adapte **automatiquement et en temps réel** à sa position `(x, y)` sur votre écran (y compris pendant le glisser-déposer !). Décochez-la si vous préférez régler manuellement les curseurs **`Angle`** et **`Persp.`** *(ou `0` pour un panneau parfaitement plat)*.
* **`> Tester le HUD à l'écran (10 s)`** : affiche le vrai HUD flottant sur votre bureau pendant 10 secondes (déplaçable à la souris en direct pour apprécier l'effet de perspective cockpit, clic droit pour fermer) :

<img src="Screenshot/Parametres_onglet_4_HUD.png" alt="Aperçu réel du HUD flottant pendant le test 10 secondes" width="240">

### Positions mémorisées par vue
IA_Elite mémorise **4 positions indépendantes** (*Cockpit*, *Carte du système*, *Carte galactique*, *Mode À pied*). En jeu, dites simplement **`« Débloque le HUD »`**, glissez-le à la souris, puis faites **clic droit** ou dites **`« Verrouille le HUD »`**. Le bouton **`Réinitialiser positions (80, 120)`** ramène les 4 vues en haut à gauche si besoin.

### Phrases vocales pour afficher / masquer le HUD

<img src="Screenshot/Parametres_onglet_4_1.png" alt="Personnalisation des phrases vocales HUD" width="580">

> ⚠️ N'ajoutez jamais le mot **`ATH`** ici : il reste réservé à l'affichage natif d'Elite Dangerous (*Activer / Désactiver ATH* en Caméra Libre).

---

## 4.4 Onglet 5 : Vision IA Hybride & Mode Photo

![Paramétreur — Onglet 5 : Vision Multi-IA et mode photo](Screenshot/Parametres_onglet_5_v20.jpg)

### Vision IA (« Regarde… ») — Comparatif IA Cloud (Multi-IA) vs Ollama local

| Critère | **IA Cloud (OpenAI, Gemini, Mistral…)** — *Recommandé* | **Ollama (Local gratuit)** |
| :--- | :--- | :--- |
| **Qualité d'analyse (plantes, ATH, nébuleuses)** | ⭐⭐⭐⭐⭐ Excellente, précise et fiable | ⭐⭐ Moyenne, plus sujette aux erreurs fines |
| **Vitesse de réponse** | Rapide (~2 à 3 secondes) | Plus lente (5 à 15 s selon GPU) |
| **Impact VRAM GPU** | **0 Mo** (aucun impact sur les FPS du jeu) | **6 à 12 Go VRAM** temporaires |
| **Coût** | Quelques fractions de centime / image | Gratuit (100 % hors ligne) |
| **Modèles conseillés** | **`gpt-4o-mini`**, **`gemini-2.5-flash`**, **`pixtral-12b`**… *(réutilise vos clés des Onglets 2 / 10)* | **`qwen2.5vl:7b`** *(≥ 10–12 Go VRAM)* ou **`qwen2.5vl:3b`** *(6–8 Go VRAM)* |

* **Codex intégré :** 15 genres (~75 espèces) d'exobiologie, géologie et **979 nébuleuses / points d'intérêt** mis à jour automatiquement selon l'intervalle réglé (`30 jours` par défaut).
* 🔒 **Confidentialité :** capture **uniquement la fenêtre d'Elite Dangerous** — jamais votre bureau ni vos autres écrans.

### Mode Photo automatisé (« Prends une photo »)
* Capture PNG pleine résolution (`IA_ELITE_AAAA-MM-JJ_HHhMM.png`) dans le dossier choisi, avec masquage et rétablissement automatiques du HUD Oscar et de l'interface caméra libre du jeu.

### Paramètres avancés & Phrases vocales Vision / Photo

<img src="Screenshot/Parametres_onglet_5_1.png" alt="Pop-up Paramètres avancés Vision et Mode Photo" width="460">

<img src="Screenshot/Parametres_onglet_5_2.png" alt="Pop-up Phrases vocales Vision et Mode Photo" width="580">

---

## 4.5 Onglet 6 : Navigation proactive

![Paramétreur — Onglet 6 : Navigation proactive](Screenshot/Parametres_onglet_6_v20.jpg)

* **Annoncer l'arrivée dans un nouveau système & le retour maison :** silence radio sur les systèmes déjà visités ; vérification de première découverte sur les nouveaux systèmes ; mot d'accueil au retour dans votre système maison.
* **Annoncer le bilan après le coup de klaxon (Honk) :** nombre de corps, stations / porte-vaisseaux et intérêt d'un scan FSS sur les nouveaux systèmes.
* **Système maison :** **`"auto"`** (déduit de l'endroit où est garée la majorité de votre flotte) ou personnalisé en un clic avec **`Utiliser mon système actuel`**.

---

## 4.6 Onglet 7 : Synonymes, langage naturel & modes texte (Dictée / Épellation)

![Paramétreur — Onglet 7 : Synonymes et langage naturel](Screenshot/Parametres_onglet_7_v20.jpg)

* **Synonymes de verbes (6 familles) :** ajoutez vos propres verbes à l'infinitif (les conjugaisons courantes sont reconnues automatiquement).
* **Synonymes d'objets :** traduisez vos expressions habituelles vers le terme cible (ex. `fss` → `acs`).
* **Personnaliser Dictée & Épellation :** adaptez les commandes de validation/correction/sortie et l'alphabet phonétique (A-Z, 0-9, symboles) :

<img src="Screenshot/Parametres_onglet_7_1_v20.png" alt="Pop-up Commandes Dictée et Épellation" width="580">

<img src="Screenshot/Parametres_onglet_7_2.png" alt="Pop-up Alphabet phonétique A-Z, 0-9 et symboles" width="580">

---

## 4.7 Onglet 8 : Gestion des vaisseaux (et VRS)

Lorsque Frontier sort un nouveau vaisseau ou VRS, Elite écrit parfois un code technique interne (`python_nx`, `cobramkv`, `explorer_nx`, `mev_rhino`) dans ses journaux. Ce catalogue (48 modèles pré-remplis) traduit ces codes pour qu'Oscar prononce le vrai nom commercial *(vos noms personnalisés de flotte sont lus automatiquement depuis vos journaux)*.

![Paramétreur — Onglet 8 : Gestion des vaisseaux](Screenshot/Parametres_onglet_8_v20.jpg)

* **En 1 clic depuis vos journaux :** montez une fois à bord du nouveau vaisseau/VRS en jeu, puis cliquez sur **`Détecter depuis mes journaux ED`** — tout code inconnu est pré-rempli automatiquement !

---

## 4.8 Onglet 9 : Tableau de bord Commandes, Atelier & Fiches Mémo

L'Onglet 9 est le **tableau de bord synthétique** de vos commandes de jeu et votre point d'accès rapide vers l'Atelier et les Fiches Mémo :

![Paramétreur — Onglet 9 : Tableau de bord Commandes, Atelier et Fiches Mémo](Screenshot/Parametres_onglet_9_v20.jpg)

* **État en temps réel de votre configuration :** affiche vos profils `.binds` actifs détectés, le nombre d'ordres vocaux prêts, le nombre de commandes **Critiques** protégées et les éventuelles **touches manquantes**.
* **3 boutons d'action directe :**
  * **`⌨ Ouvrir l'Atelier Commandes & Binds`** *(bouton orange)* : ouvre l'Atelier complet (Chapitre 3) — le tableau de bord se rafraîchit automatiquement à la fermeture !
  * **`🎮 Nommer mes boutons HOTAS`** : ouvre directement la fenêtre de nommage humain.
  * **`🖼️ Générer mes fiches mémo (PNG / HTML)`** : régénère instantanément vos 5 fiches PNG HD + la page HTML imprimable A4.
* **Liste récapitulative des ordres vocaux actifs** (filtrable par recherche ou par commandes **`🔒 Critiques`** uniquement).

---

## 4.9 Onglet 10 : Personnalisation Officier Scientifique (Équipage 2 IA)

> 👥 **Équipage à 2 IA indépendantes :** L'Onglet 10 est structuré exactement comme l'Onglet 2 ! Vous disposez d'un **véritable second membre d'équipage** (ex. **Jarvis**, **Spock**, **Vega**…) avec son propre nom, son profil de personnalité, son propre cerveau LLM (+ clé API inline), sa **propre voix de synthèse & vitesse**, la Recherche Web temps réel et des fichiers de contexte externes optionnels !

En vol normal, votre copilote principal (ex. Oscar) privilégie la vitesse et la concision (1 à 2 phrases sarcastiques). Pendant un long supercruise ou une session d'exobiologie, appelez votre **Officier Scientifique** (*« Passe-moi Jarvis »*) pour obtenir des réponses développées, des conseils tactiques (*interdiction, combat, ingénierie, exobiologie*) ou discuter librement de n'importe quel sujet (*actualité, météo, cinéma, sciences, histoire*) !

![Paramétreur — Onglet 10 : Personnalisation Officier Scientifique](Screenshot/Parametres_onglet_10_v20.jpg)

1. **Identité, Personnalité & Cerveau IA (Fournisseur + Modèle + Clé API inline) :**
   * **Nom de l'Officier Scientifique :** par défaut *Jarvis* (affiché `[Jarvis]` dans la Console de bord et utilisé pour les appels vocaux naturels *« Passe-moi Jarvis »*).
   * **4 profils de personnalité scientifiques prédéfinis :** *Officier scientifique posé (défaut)*, *Vulgarisateur astrophysique*, *Stratège tactique de flotte*, *Conseiller bienveillant & encyclopédique* — tous modifiables librement.
   * **Cerveau IA + Clé API inline :** choisissez n'importe quel fournisseur (**Google Gemini**, **OpenAI**, **Ollama local gratuit**, **Mistral**, **Groq**, **OpenRouter**, **Custom**) indépendamment de l'Onglet 2, avec clé API / URL + `Afficher` + `Tester` juste en dessous.
   * **Recherche Web temps réel *(optionnel)* :** cochez pour autoriser l'Officier à consulter Internet en direct (*Google Search Grounding* sur Gemini — 5 000 recherches gratuites/mois — ou `web_search` sur OpenAI).
2. **Voix de synthèse dédiée & vitesse :**
   * Choisissez **`Identique au copilote principal`**, **`Edge-TTS (Cloud)`** (ex. `fr-FR-AntoineNeural` ou `fr-FR-DeniseNeural`) ou **`Piper TTS Local`**, avec son propre **curseur de vitesse de parole** et bouton **`> Tester la voix`** !
3. **Personnalisation des appels et des accusés de réception :**
   * **Appeler l'officier :** *« Passe-moi Jarvis »*, *« Passons à Jarvis »*, *« Mode scientifique »*, *« Mode conseiller »*… (et vos propres phrases séparées par des virgules).
   * **Accusé de réception de l'officier / du copilote :** saisissez une phrase fixe pour une réponse instantanée, ou **laissez le champ vide** pour que l'IA qui prend le relais improvise un accusé de réception dans sa propre personnalité !
   * **Appeler le copilote :** *« Passe-moi Oscar »*, *« Mode copilote »*, *« Fin de discussion »*…

![Personnalisation des appels et accusés de réception — Onglet 10](Screenshot/Parametres_onglet_10_appels_v20.png)

4. **Contexte externe (notes locales `.md` / `.txt` — optionnel) :**
   * Désactivé et vide par défaut. Ajoutez ici un ou plusieurs fichiers de notes personnelles (profil, lore d'escadrille, notes de campagne, historique…) lus automatiquement et utilisés **uniquement** par l'Officier Scientifique. Cette option vous permet de fusionner des directives que vous utiliseriez avec une autre IA personnelle.

![Contexte externe en lecture seule — Onglet 10](Screenshot/Parametres_onglet_10_contexte_v20.png)

5. **Fil conversationnel & interruption PTT :** vous pouvez rebondir sur les réponses précédentes (*« Précise ce point »*, *« Développe »*), et un appui sur votre bouton **PTT** coupe net la parole à tout moment !

---

# Annexe — Tableau Récapitulatif Complet des Commandes

Toutes les commandes vocales pilotent directement Elite Dangerous grâce aux touches configurées dans votre colonne **Secondaire (`<Secondary>`)** (entièrement personnalisables dans l'**Atelier Commandes & Binds**).

## A.1 Commandes intelligentes & locales gérées directement par Oscar

| Type | Exemples d'ordres vocaux | Fonctionnement |
| :--- | :--- | :--- |
| **Ordres Cockpit rapides** | *« Allume les phares »*, *« Rentre le train »*, *« Sors l'outil »*, *« Active/Quitte le FSS »* | Exécution locale quasi instantanée avec les mêmes garde-fous de sécurité et d'état. |
| **Macros vocales (PIP & Séquences)** | *« Mode combat »*, *« Pleine puissance moteurs »*, *« Défense maximale »*, *« Puissance équilibrée »*, *« Préparation atterrissage »* | Enchaînements de commandes (profils PIP, actions avec état garanti, pauses), éditables dans l'Atelier → `⚡ Macros`, compris en phrase courte ET en langage naturel. |
| **Équipage 2 IA — Officier Scientifique** | *« Passe-moi Jarvis »*, *« Mode scientifique »* ↔ *« Passe-moi Oscar »*, *« Mode copilote »* | Passe la main à votre 2e copilote IA (prénom, voix + vitesse, cerveau IA indépendant, Recherche Web & notes de contexte optionnelles + Streaming vocal + interruption PTT). |
| **INARA Local : Stocks, Ingénieurs & Services** | *« Combien j'ai de graphène ? »*, *« Que manque-t-il pour FSD G5 / Vision nocturne ? »*, *« Où est un courtier de matériaux bruts ? »* | Lit vos stocks vaisseau + casier Odyssey, vos 32 ingénieurs, vérifie les recettes et localise les services Spansh sans compte Inara. |
| **Encyclopédie Exobiologie** | *« Distance de scan des Fonticulua ? »*, *« Valeur d'un Stratum Tectonicas ? »* | Donne la distance exacte entre prélèvements (m), l'habitat et les crédits Vista Genomics (base & ×5). |
| **HUD Overlay** | *« Affiche / Enlève le HUD »* | Pilote le panneau holographique d'Oscar sans toucher à l'ATH du jeu. |
| **Déplacement HUD mono-écran** | *« Débloque le HUD »*, *« Verrouille le HUD »* | Permet de déplacer le HUD à la souris (avec perspective 3D auto) puis rend automatiquement le focus à Elite Dangerous. |
| **Antisèche vocale** | *« C'est quelle touche le boost ? »*, *« Comment j'active la caméra ? »* | Annonce votre bouton HOTAS (avec vos noms personnalisés) et l'affiche sur le HUD. |
| **Fenêtre des commandes / Antisèche** | *« Affiche mes touches [Vaisseau/VRS/À pied/Caméra] »*, *« Ferme l'antisèche »* | Grande fiche 2–3 colonnes sans vol de focus, avec bandeau rappel **SHIFT**. |
| **Confirmation Critique 2 temps** | *« Confirme »* / *« Oui »* ou *« Annule »* / *« Non »* (délai 15 s) | Valide ou annule une commande marquée **`🔒 Critique`** avant toute action. |
| **Mode Photo** | *« Prends une photo »*, *« Capture d'écran »* | Capture PNG pleine résolution + masquage et rétablissement automatiques du HUD et de l'interface caméra. |
| **Vision Hybride** | *« Regarde ! … »*, *« Analyse mon écran… »* | Analyse visuelle de la fenêtre Elite Dangerous croisée avec vos données de vol, votre Codex et les nébuleuses. |
| **Cycle Outils & Garde-fou Armes/Outils** | *« Prends l'outil suivant »*, *« Range l'outil / l'arme »* | Séparation stricte outils vs armes, cycle sur les 3 outils uniquement. |
| **Cellule d'énergie adaptative** | *« Utilise / Charge une cellule d'énergie »* | Batterie de combinaison à pied ↔ cellule de bouclier en vaisseau. |
| **Bascule 3 roues radiales** | *« Affiche la roue d'inventaire / d'émoticônes / Menu Insight »* | Ferme proprement la roue active avant d'ouvrir la suivante. |
| **Rattrapage itinéraire** | *« Sélectionne la prochaine destination de l'itinéraire »* | Recharge automatiquement votre itinéraire via la Carte Galactique si Odyssey l'a oublié. |
| **Modes Texte** | *« Mode dictée »*, *« Mode épellation »* | Saisie directe dans le chat ou la Carte Galactique sans lâcher le HOTAS. |

## A.2 Grand tableau des commandes Elite Dangerous (Vaisseau, VRS, À pied, Général & Caméra)

> 💡 *Ce tableau présente les ordres vocaux livrés par défaut et les touches secondaires de référence. Dans l'**Atelier Commandes & Binds**, vous pouvez personnaliser librement n'importe quelle touche, renommer chaque ordre vocal ou en ajouter parmi les **180 commandes** du catalogue Elite Dangerous !*

| Ordre vocal IA_Elite (par défaut) | Mode ED | Action dans Elite Dangerous | Raccourci secondaire de réf. |
| :--- | :---: | :--- | :---: |
| Activer Assistance Vol / Désactiver Assistance Vol | **Vaisseau** | Activer / Couper l'assistance de vol | `1 (&)` |
| Activer Correction Rotationnelle / Désactiver Correction Rotationnelle | **Vaisseau** | Activer / Couper la correction rotationnelle | `2 (é)` |
| Afficher Orbite / Supprimer Orbite | **Vaisseau** | Afficher / Masquer les lignes d'orbite | `3 (")` |
| Couper les Gaz / Plein Gaz / Vitesse 75 pour cent *(Vitesse d'approche)* | **Vaisseau** | Régler rapidement la poussée (0 %, 75 %, 100 %) | *(via Atelier)* |
| Cible devant | **Vaisseau / VRS** | Verrouiller la cible devant soi | `4 (')` |
| Cible Suivante | **Vaisseau** | Cibler le vaisseau suivant | `5 (()` |
| Vaisseau précédent | **Vaisseau** | Cibler le vaisseau précédent | `6 (-)` |
| Menace principale | **Vaisseau** | Cibler la menace principale | `7 (è)` |
| Cible Hostile Suivante | **Vaisseau** | Cibler le vaisseau hostile suivant | `8 (_)` |
| Vaisseau Ennemi Précédent | **Vaisseau** | Cibler le vaisseau hostile précédent | `9 (ç)` |
| Coéquipier 1 / 2 / 3 | **Vaisseau** | Cibler le coéquipier 1 / 2 / 3 | `A` / `Z` / `E` |
| Cible du coéquipier / Suivre le coéquipier | **Vaisseau** | Cible de l'ailier / Verrouillage navigation | `R` / `T` |
| Sous-système suivant / précédent | **Vaisseau** | Cibler le sous-système suivant ou précédent | `Y` / `U` |
| Cibler prochain système de l'itinéraire | **Vaisseau** | Prochain saut de la route | `I` |
| Armes Suivantes / Armes Précédentes | **Vaisseau / VRS** | Changer de groupe d'armes | `O` / `Q` |
| Déployer Points d'emport / Rentrer Points d'emport | **Vaisseau** | Sortir / Rentrer les points d'emport | `S` |
| **Passer Mode Furtif** *(🔒 Critique 2 temps)* / **Désactiver Mode Furtif** | **Vaisseau** | Mode furtif (vérification d'état automatique) | `D` |
| Ejecter Dissipateur Thermique | **Vaisseau** | Larguer un dissipateur thermique | `F` |
| Allumer Phares / Eteindre Phares | **Vaisseau / VRS** | Allumer / Éteindre les phares (vérification d'état) | `F12` |
| Equilibrer Puissance | **Vaisseau / VRS** | Réinitialiser la répartition d'énergie (PIP 2-2-2) | `G` |
| Réinitialisation Visiocasque | **Général** | Recentrer le casque VR / Suivi de tête | `H` |
| Ouvrir / Fermer Récupérateur Cargaison | **Vaisseau / VRS** | Ouvrir / Fermer l'écope de soute (vérification d'état) | `J` |
| **Larguer Cargaison** *(🔒 Critique 2 temps)* | **Vaisseau / VRS** | Larguer toute la cargaison | `K` |
| Sortir / Rentrer Train Atterrissage | **Vaisseau** | Sortir / Rentrer le train (vérification d'état) | `L` |
| Charger Cellule énergie | **Vaisseau** | Déclencher une cellule d'énergie de bouclier | `M` |
| Lancer Paillettes / Ejecter Paillettes | **Vaisseau** | Déclencher le lanceur de paillettes | `ù (%)` |
| Champ incapacitant | **Vaisseau** | Neutralisateur de champ Thargoid | `W` |
| Charger CME | **Vaisseau** | Contre-mesures électroniques | `X` |
| Activer / Désactiver Vision Nocturne | **Vaisseau / À pied** | Activer / Couper la vision nocturne | `C` |
| Colonisation Système | **Vaisseau** | Ouvrir la suite de colonisation | `V` |
| Ouvrir Carte Galactique / Ouvrir Carte Système | **Vaisseau / VRS / À pied** | Ouvrir ou fermer les cartes galactique et système | `B` / `N` |
| Activer Mode Combat / Activer Mode Analyse | **Vaisseau / VRS** | Basculer l'ATH entre Combat et Analyse | `,` |
| Activer Mode ACS / Quitter ACS | **Vaisseau / Général** | Ouvrir / Fermer le scanner ACS / FSS | `;` / `Q` |
| Vue arrière ou avant planète / Quitter DSS | **Général** | Basculer la vue ou quitter le scanner de surface DSS | `F1` / `F2` |
| Centre Système Actuel | **Général** | Centrer la carte sur le système actuel | `1 (&)` |
| Activer / Enlever Frein Stationnement | **VRS** | Serrer / Relâcher le frein de stationnement VRS | `Maj G + F` |
| Passer / Activer Tourelle / Retour Cockpit | **VRS** | Basculer entre la tourelle et le cockpit du VRS | `Maj G + T` |
| Rappeler Vaisseau / Renvoyer Vaisseau | **VRS** | Rappeler ou renvoyer votre vaisseau | `Maj G + R` |
| Direction assistée (VRS) | **VRS** | Activer / Couper la direction assistée VRS | *(via Atelier)* |
| Ordres Chasseur (Rappeler, Défendre, Feu à volonté, Attaquer, Formation, Position, Suivre, Ordres) | **Vaisseau** | 8 ordres tactiques du chasseur embarqué | `Pavé num 1`–`8` |
| Désactiver ATH / Activer ATH | **Caméra / Général** | Masquer / Rétablir l'interface de la Caméra Libre | `1 (&)` |
| Active la caméra / Quitter la caméra / Caméra Libre / Suivante / Précédente / Vues prédéfinies | **Caméra** | Piloter la suite caméra externe et ses angles de vue | *(via Atelier)* |
| Lecture Pause News / News Suivante / Précédente / Effacer Liste Lecture | **Général** | Contrôler le lecteur audio GalNet | `2` / `3` / `4` / `5` |
| Affiche / Enlève Roue d'inventaire | **À pied** | Ouvrir / Fermer la roue d'inventaire | `Ctrl G + A` |
| Affiche / Enlève Roue d'émoticomes | **À pied** | Ouvrir / Fermer la roue d'émoticônes | `Ctrl G + Z` |
| Ouvre / Ferme Menu Insight | **À pied** | Ouvrir / Fermer le menu d'accès Insight | `Ctrl G + !` |
| Lance une grenade / Grenade suivante / précédente | **À pied** | Lancer ou changer de type de grenade | `Ctrl G + E` / `$` / `Q` |
| Grenade Fragmentation / IEM / Bouclier | **À pied** | Sélection directe d'une grenade | `Ctrl G + H` / `J` / `K` |
| Recharge Arme / Change Arme / Arme principale / secondaire / suivante / précédente | **À pied** | Gestion complète des armes à pied | `Ctrl G + R/T/Y/U/O/P` |
| Ranger Arme / Ranger Outil | **À pied** | Rengainer avec vérification du type tenu en main | `Ctrl G + ^` |
| Allumer Torche / Eteindre Torche | **À pied** | Lampe torche combinaison (vérification d'état) | `Ctrl G + V` |
| Activer / Désactiver Bouclier | **À pied** | Bouclier personnel (vérification d'état) | `Ctrl G + S` |
| Supprime Accréditation | **À pied** | Effacer l'accréditation volée | `Ctrl G + D` |
| Soigne moi / Kit de santé | **À pied** | Utiliser un Medkit | `Ctrl D + F` |
| Utilise Cellule Energie | **À pied** | Utiliser une batterie de combinaison | `Ctrl G + G` |
| Active énergiseur / Active Analyseur Profil / Prend Outil Combinaison / Change Mode Outil | **À pied** | Outils Odyssey avec vérification d'état & cycle sécurisé | `Ctrl G + L/M/ù/*` |
| Affiche / Masque l'aide / Panneau Com / Com Rapide / Statistique Combat | **À pied** | Panneaux mission, communications et combat à pied | `Ctrl G + W/X/C/B` |
| Émoticônes directes (Pointe le doigt, Coucou, D'accord, Non, En avant, Stop, Applaudis, Salut) | **À pied** | Emplacements émoticônes 1 à 8 | `Ctrl G + 1`–`8` |
