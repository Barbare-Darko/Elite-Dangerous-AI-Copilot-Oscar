"""Module de chargement de la configuration et des secrets d'IA_Elite."""

import json
import os
import re
import shutil
from pathlib import Path

# Version centralisée de l'application (source unique pour toutes les fenêtres et bannières)
APP_VERSION = "v20.0"
APP_VERSION_COURTE = "V20"

# Répertoire racine du code de l'application
BASE_DIR = Path(__file__).resolve().parent.parent


def _resoudre_mode_et_chemins() -> tuple[bool, Path, Path]:
    """Détermine le mode d'exécution (portable/dev vs installé %LOCALAPPDATA%\\IA_Elite\\data)."""
    env_dir = os.environ.get("IA_ELITE_DATA_DIR", "").strip()
    if env_dir:
        racine = Path(os.path.expandvars(env_dir))
        return False, racine, racine

    est_portable = (
        (BASE_DIR / ".git").exists()
        or (BASE_DIR / "portable.flag").exists()
        or (BASE_DIR / "config_oscar.json").exists()
    )
    if est_portable:
        return True, BASE_DIR, BASE_DIR / "data"

    local_app = os.environ.get("LOCALAPPDATA", "")
    racine_inst = (Path(local_app) if local_app else Path.home()) / "IA_Elite" / "data"
    return False, racine_inst, racine_inst


MODE_PORTABLE, DATA_ROOT, DOSSIER_DATA = _resoudre_mode_et_chemins()
DOSSIER_DATA.mkdir(parents=True, exist_ok=True)

# Chemins des fichiers JSON de configuration
FICHIER_CONFIG = DATA_ROOT / "config_oscar.json"
FICHIER_SECRETS = DATA_ROOT / "secrets.json"

# Fichiers de données persistantes
FICHIER_MEMOIRE = DOSSIER_DATA / "journal_de_bord.txt"
FICHIER_FLOTTE = DOSSIER_DATA / "flotte_cmdr.json"
FICHIER_COMMANDES = DOSSIER_DATA / "commandes_vaisseau.txt"
FICHIER_CATALOGUE_ED = BASE_DIR / "data" / "catalogue_ed.json"
FICHIER_ACTIONS_ED = DOSSIER_DATA / "actions_ed.json"
FICHIER_MACROS_ED = DOSSIER_DATA / "macros_ed.json"
FICHIER_HOTAS_LABELS = DOSSIER_DATA / "hotas_labels.json"
DOSSIER_TTS_LOCAL = DOSSIER_DATA / "tts_local"
FICHIER_POSITIONS_HUD = DOSSIER_DATA / "hud_positions.json"
FICHIER_CODEX_ED = DOSSIER_DATA / "codex_ed.json"
FICHIER_CODEX_CMDR = DOSSIER_DATA / "codex_cmdr.json"
FICHIER_INGENIEURS_ED = BASE_DIR / "data" / "ingenieurs_ed.json"
FICHIER_PERSONNALITES = DOSSIER_DATA / "personnalites.json"
DOSSIER_I18N = BASE_DIR / "data" / "i18n"
FICHIER_I18N_GUI = DOSSIER_I18N / "gui_fr.json"

# Valeurs par défaut de secours
_CONFIG_DEFAUT = {
    "langue": "fr",
    "nom_ia": "Oscar",
    "personnalite_ia": "Tu es Oscar, copilote sarcastique et concis.",
    "tts": {
        "moteur": "edge",
        "voix": "fr-FR-HenriNeural",
        "voix_locale": "fr_FR-tom-medium",
        "vitesse": "+8%"
    },
    "raccourci_ptt": "ctrl+shift+f9",
    "ptt": {
        "mode": "hold",
        "hotas_actif": True,
        "hotas_device": "T16000M",
        "hotas_key": "Joy_3",
        "hotas_modifier_device": "",
        "hotas_modifier_key": "",
        "hotas_device_2": "",
        "hotas_key_2": "",
        "hotas_modifier_device_2": "",
        "hotas_modifier_key_2": "",
        "clavier_secours": "ctrl+shift+f9",
        "mains_libres_actif": False,
        "mains_libres_seuil_rms": 0.018,
        "mains_libres_silence_fin_s": 1.1,
        "toggle_timeout_max_s": 25.0
    },
    "delais_clavier": {
        "delai_apres_ptt_relachement": 0.06,
        "delai_frappe_down": 0.025,
        "delai_frappe_up": 0.015,
        "delai_ctrl_combinaison": 0.035,
        "delai_clipboard_injection": 0.04
    },
    "noms_vaisseaux": {},
    "commandes_modes": {},
    "hud": {
        "actif_au_demarrage": False,
        "couleur_fond": "#120904",
        "opacite": 0.72,
        "bordure": False,
        "couleur_bordure": "#FF7100",
        "epaisseur_bordure": 1,
        "police": "Consolas",
        "taille_police": 12,
        "couleur_texte": "#FF7100",
        "nb_caracteres_ligne": 25,
        "nb_lignes_max": 10,
        "inclinaison_cockpit": False,
        "perspective_auto": True,
        "angle_cockpit_degres": 3.5,
        "perspective_cockpit": 0.07,
        "positions_par_vue": {
            "cockpit": [80, 120],
            "carte_systeme": [80, 120],
            "carte_galactique": [80, 120],
            "a_pied": [80, 120]
        },
        "commandes_afficher": [
            "affiche ton hud", "afficher ton hud", "affiche le hud", "afficher le hud",
            "ouvre ton hud", "ouvrir ton hud", "montre ton hud",
            "active ton hud", "activer ton hud"
        ],
        "commandes_masquer": [
            "efface ton hud", "effacer ton hud", "supprime ton hud", "supprimer ton hud",
            "enleve ton hud", "enlève ton hud", "enlever ton hud",
            "masque ton hud", "masquer ton hud", "cache ton hud", "cacher ton hud",
            "retire ton hud", "retirer ton hud", "ferme ton hud", "fermer ton hud",
            "efface le hud", "supprime le hud", "enleve le hud", "enlève le hud",
            "masque le hud", "cache le hud", "ferme le hud"
        ]
    },
    "vision": {
        "actif": False,
        "photo_active": True,
        "moteur": "ollama",
        "fournisseur_cloud": "openai",
        "modele_openai": "gpt-4o-mini",
        "detail_openai": "high",
        "ollama_url": "http://127.0.0.1:11434",
        "modele": "qwen2.5vl:7b",
        "keep_alive": 0,
        "num_ctx": 6144,
        "timeout_secondes": 60,
        "largeur_max_analyse": 1600,
        "qualite_jpeg_analyse": 85,
        "zoom_ath_ultrawide": True,
        "codex_maj_auto_jours": 30,
        "dossier_photos": r"%USERPROFILE%\Pictures\Frontier Developments\Elite Dangerous",
        "prefixe_nom_photo": "IA_ELITE",
        "autoriser_plein_ecran": False,
        "autoriser_ollama_distant": False,
        "verifier_ath_photo": True,
        "delai_apres_masquage_ath": 3.5,
        "reactiver_ath_apres_photo": True,
        "delai_masquage_hud_oscar": 0.15,
        "phrase_attente_analyse": "Je regarde.",
        "prefixes_analyse": [
            "regarde", "regardes", "regardez",
            "analyse mon ecran", "analyse l ecran"
        ],
        "commandes_photo": [
            "prendre une photo", "prends une photo", "prend une photo", "prenez une photo",
            "faire une photo", "fais une photo", "fait une photo",
            "prendre photo", "prends photo", "photo", "une photo",
            "prendre un screenshot", "prends un screenshot", "screenshot",
            "capture d ecran", "capture ecran",
            "prendre une capture", "prends une capture"
        ]
    },
    "navigation_proactive": {
        "actif": True,
        "systeme_maison": "auto",
        "annoncer_arrivee_systeme": True,
        "annoncer_honk": True
    },
    "synonymes_verbes": {
        "ouvrir_activer": [
            "activer", "afficher", "ouvrir", "lancer", "éjecter", "mettre",
            "passer", "allumer", "démarrer", "montrer", "rétablir", "remettre"
        ],
        "fermer_desactiver": [
            "désactiver", "fermer", "enlever", "masquer", "cacher", "supprimer",
            "effacer", "couper", "éteindre", "quitter", "retirer", "arrêter"
        ],
        "sortir_prendre": [
            "sortir", "prendre", "équiper", "déployer", "dégainer"
        ],
        "ranger_rentrer": [
            "ranger", "rengainer", "rentrer", "rétracter", "cacher"
        ],
        "changer_suivant": [
            "changer", "basculer", "alterner", "inverser"
        ],
        "charger_utiliser": [
            "utiliser", "charger", "recharger"
        ]
    },
    "synonymes_objets": {
        "roue insight": "menu insight",
        "roue d insight": "menu insight",
        "roue emoticone": "roue d emoticomes",
        "roue emoticones": "roue d emoticomes",
        "roue d emoticone": "roue d emoticomes",
        "roue d emoticones": "roue d emoticomes",
        "fss": "acs",
        "mode fss": "mode acs",
        "torche": "phares",
        "lampe": "phares",
        "lampe torche": "phares"
    },
    "commandes_critiques": [
        "Larguer Cargaison",
        "Passer Mode Furtif"
    ]
}

_SECRETS_DEFAUT = {
    "openai_api_key": "",
    "gemini_api_key": "",
    "mistral_api_key": "",
    "groq_api_key": "",
    "openrouter_api_key": "",
    "custom_llm_api_key": "",
    "edsm_api_key": "",
    "cmdr_name": "Commandant",
    "chemins": {
        "dossier_journaux_ed": r"%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous"
    }
}


def _charger_json(chemin: Path, defaut: dict) -> dict:
    if not chemin.exists():
        return defaut
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[Configuration] Attention, échec de lecture de {chemin.name} ({e}), valeurs par défaut utilisées.")
        return defaut


# Chargement effectif
config_data = _charger_json(FICHIER_CONFIG, _CONFIG_DEFAUT)
secrets_data = _charger_json(FICHIER_SECRETS, _SECRETS_DEFAUT)

# Paramètres généraux de l'IA
NOM_IA: str = config_data.get("nom_ia", "Oscar")
PERSONNALITE_IA: str = config_data.get("personnalite_ia", "")
PROMPT_SCIENTIFIQUE_DEFAUT: str = (
    "Tu restes le copilote habituel du Commandant, avec ta complicité naturelle et ton franc-parler, "
    "mais tu passes en mode posé, sérieux et développé : tu lèves la limite des 2 phrases (4 à 8 phrases fluides "
    "et structurées pour l'oral, sans puces ni astérisques Markdown). Tu peux discuter librement aussi bien "
    "d'Elite Dangerous (tactique, combat, interdictions, approche de station, ingénierie, exploration, exobiologie) "
    "que de n'importe quel autre sujet (sciences, histoire, philosophie, culture générale). "
    "Garde juste une légère pointe d'esprit sans jamais esquiver la question par du sarcasme."
)
COMMANDES_SCI_ACTIVER_DEFAUT: list[str] = [
    "mode scientifique",
    "mode conseiller",
    "mode discussion",
    "j'ai besoin de conseils",
    "j'ai envie de discuter",
]
COMMANDES_SCI_DESACTIVER_DEFAUT: list[str] = [
    "mode copilote",
    "mode standard",
    "fin de discussion",
    "fin des conseils",
    "quitte le mode scientifique",
]
ACCUSE_SCI_ACTIVER_DEFAUT: str = "Mode scientifique activé. Je t'écoute Commandant, tu peux me couper au PTT à tout moment."
ACCUSE_SCI_DESACTIVER_DEFAUT: str = "Retour en mode copilote classique, Commandant."
_cerveau_defaut = {
    "fournisseur_standard": "openai",
    "modele_standard": "gpt-4o-mini",
    "fournisseur_scientifique": "openai",
    "modele_scientifique": "gpt-4.1-mini",
    "nom_scientifique": "",
    "voix_scientifique_mode": "identique",
    "voix_scientifique": "fr-FR-RemyMultilingualNeural",
    "voix_locale_scientifique": "fr_FR-tom-medium",
    "vitesse_scientifique": "+8%",
    "accuse_activer": ACCUSE_SCI_ACTIVER_DEFAUT,
    "accuse_desactiver": ACCUSE_SCI_DESACTIVER_DEFAUT,
    "accuse_par_ia": False,
    "prompt_scientifique": PROMPT_SCIENTIFIQUE_DEFAUT,
    "commandes_activer": list(COMMANDES_SCI_ACTIVER_DEFAUT),
    "commandes_desactiver": list(COMMANDES_SCI_DESACTIVER_DEFAUT),
    "recherche_web_scientifique": False,
    "contexte_externe_actif": False,
    "contexte_externe_fichiers": [],
    "contexte_externe_max_car": 12000,
    "ollama_url": "http://127.0.0.1:11434",
    "custom_base_url": "",
}
_cerveau_raw = config_data.get("cerveau_ia", {}) if isinstance(config_data.get("cerveau_ia"), dict) else {}
CERVEAU_IA_CONFIG: dict = {**_cerveau_defaut, **_cerveau_raw}
FOURNISSEUR_IA_STANDARD: str = str(CERVEAU_IA_CONFIG.get("fournisseur_standard") or "openai").strip().lower()
MODELE_IA_STANDARD: str = str(CERVEAU_IA_CONFIG.get("modele_standard") or "gpt-4o-mini").strip()
FOURNISSEUR_IA_SCIENTIFIQUE: str = str(CERVEAU_IA_CONFIG.get("fournisseur_scientifique") or "openai").strip().lower()
MODELE_IA_SCIENTIFIQUE: str = str(CERVEAU_IA_CONFIG.get("modele_scientifique") or "gpt-4.1-mini").strip()
NOM_IA_SCIENTIFIQUE: str = str(CERVEAU_IA_CONFIG.get("nom_scientifique") or "").strip()
VOIX_SCIENTIFIQUE_MODE: str = str(CERVEAU_IA_CONFIG.get("voix_scientifique_mode") or "identique").strip().lower()
if VOIX_SCIENTIFIQUE_MODE not in ("identique", "edge", "local"):
    VOIX_SCIENTIFIQUE_MODE = "identique"
VOIX_SCIENTIFIQUE_EDGE: str = str(CERVEAU_IA_CONFIG.get("voix_scientifique") or "fr-FR-RemyMultilingualNeural").strip()
VOIX_SCIENTIFIQUE_LOCALE: str = str(CERVEAU_IA_CONFIG.get("voix_locale_scientifique") or "fr_FR-tom-medium").strip()
VITESSE_SCIENTIFIQUE: str = str(CERVEAU_IA_CONFIG.get("vitesse_scientifique") or "").strip()
ACCUSE_SCI_ACTIVER: str = str(
    CERVEAU_IA_CONFIG.get("accuse_activer")
    if "accuse_activer" in _cerveau_raw
    else ACCUSE_SCI_ACTIVER_DEFAUT
).strip()
ACCUSE_SCI_DESACTIVER: str = str(
    CERVEAU_IA_CONFIG.get("accuse_desactiver")
    if "accuse_desactiver" in _cerveau_raw
    else ACCUSE_SCI_DESACTIVER_DEFAUT
).strip()
ACCUSE_SCI_PAR_IA: bool = bool(CERVEAU_IA_CONFIG.get("accuse_par_ia", False))
PROMPT_IA_SCIENTIFIQUE: str = str(CERVEAU_IA_CONFIG.get("prompt_scientifique") or PROMPT_SCIENTIFIQUE_DEFAUT).strip()
RECHERCHE_WEB_SCIENTIFIQUE: bool = bool(CERVEAU_IA_CONFIG.get("recherche_web_scientifique", False))
CONTEXTE_EXTERNE_ACTIF: bool = bool(CERVEAU_IA_CONFIG.get("contexte_externe_actif", False))
_ctx_fichiers_raw = CERVEAU_IA_CONFIG.get("contexte_externe_fichiers") or []
CONTEXTE_EXTERNE_FICHIERS: list[str] = [
    str(p).strip() for p in (_ctx_fichiers_raw if isinstance(_ctx_fichiers_raw, list) else []) if str(p).strip()
]
try:
    CONTEXTE_EXTERNE_MAX_CAR: int = max(1000, min(60000, int(CERVEAU_IA_CONFIG.get("contexte_externe_max_car", 12000))))
except Exception:
    CONTEXTE_EXTERNE_MAX_CAR = 12000
OLLAMA_LLM_URL: str = str(
    CERVEAU_IA_CONFIG.get("ollama_url")
    or (config_data.get("vision") or {}).get("ollama_url")
    or "http://127.0.0.1:11434"
).strip().rstrip("/")
CUSTOM_LLM_BASE_URL: str = str(CERVEAU_IA_CONFIG.get("custom_base_url") or "").strip().rstrip("/")
COMMANDES_SCI_ACTIVER: list[str] = [
    str(x).strip() for x in (CERVEAU_IA_CONFIG.get("commandes_activer") or COMMANDES_SCI_ACTIVER_DEFAUT) if str(x).strip()
]
COMMANDES_SCI_DESACTIVER: list[str] = [
    str(x).strip() for x in (CERVEAU_IA_CONFIG.get("commandes_desactiver") or COMMANDES_SCI_DESACTIVER_DEFAUT) if str(x).strip()
]

# Langue active ('fr' ou 'en', choisie à l'installation, surchargeable par IA_ELITE_LANG)
_lang_env = os.environ.get("IA_ELITE_LANG", "").strip().lower()
LANGUE: str = "en" if (_lang_env.startswith("en") or (not _lang_env and str(config_data.get("langue", "fr")).strip().lower().startswith("en"))) else "fr"
FICHIER_I18N_GUI = DOSSIER_I18N / ("gui_en.json" if LANGUE == "en" else "gui_fr.json")

# Synthèse vocale TTS (Edge-TTS Cloud ou Piper Local ultra-rapide)
TTS_CONFIG = {**_CONFIG_DEFAUT["tts"], **(config_data.get("tts") or {})}
TTS_MOTEUR: str = str(TTS_CONFIG.get("moteur") or "edge").strip().lower()
VOIX_NEURALE: str = str(TTS_CONFIG.get("voix") or "fr-FR-HenriNeural").strip()
VOIX_LOCALE: str = str(TTS_CONFIG.get("voix_locale") or "fr_FR-tom-medium").strip()
VOIX_VITESSE: str = str(TTS_CONFIG.get("vitesse") or "+8%").strip()

# Contrôles et simulation clavier
TOUCHE_MICRO: str = config_data.get("raccourci_ptt", "ctrl+shift+f9")
_ptt_cfg_raw = config_data.get("ptt", {}) if isinstance(config_data.get("ptt"), dict) else {}
PTT_CONFIG: dict = {
    **_CONFIG_DEFAUT["ptt"],
    "clavier_secours": TOUCHE_MICRO,
    **_ptt_cfg_raw,
}
DELAIS_CLAVIER: dict = config_data.get("delais_clavier", _CONFIG_DEFAUT["delais_clavier"])
NOMS_VAISSEAUX: dict = config_data.get("noms_vaisseaux", {})
COMMANDES_MODES: dict = config_data.get("commandes_modes", {})
HUD_CONFIG: dict = {**_CONFIG_DEFAUT["hud"], **config_data.get("hud", {})}
VISION_CONFIG: dict = {**_CONFIG_DEFAUT["vision"], **config_data.get("vision", {})}
NAVIGATION_CONFIG: dict = {**_CONFIG_DEFAUT["navigation_proactive"], **config_data.get("navigation_proactive", {})}
SYNONYMES_VERBES: dict = {**_CONFIG_DEFAUT["synonymes_verbes"], **config_data.get("synonymes_verbes", {})}
SYNONYMES_OBJETS: dict = {**_CONFIG_DEFAUT["synonymes_objets"], **config_data.get("synonymes_objets", {})}
COMMANDES_CRITIQUES: list = list(config_data.get("commandes_critiques", _CONFIG_DEFAUT["commandes_critiques"]))
DOSSIER_PHOTOS_ED: str = os.path.expandvars(
    VISION_CONFIG.get("dossier_photos", _CONFIG_DEFAUT["vision"]["dossier_photos"])
)

# Secrets et API
CLE_API_OPENAI: str = secrets_data.get("openai_api_key", "")
CLE_API_GEMINI: str = secrets_data.get("gemini_api_key", "")
CLE_API_MISTRAL: str = secrets_data.get("mistral_api_key", "")
CLE_API_GROQ: str = secrets_data.get("groq_api_key", "")
CLE_API_OPENROUTER: str = secrets_data.get("openrouter_api_key", "")
CLE_API_CUSTOM_LLM: str = secrets_data.get("custom_llm_api_key", "")
EDSM_API_KEY: str = secrets_data.get("edsm_api_key", "")
CMDR_NAME: str = secrets_data.get("cmdr_name", "Commandant")

# Chemins système
chemins_secrets = secrets_data.get("chemins", {})
dossier_ed_raw = chemins_secrets.get("dossier_journaux_ed", _SECRETS_DEFAUT["chemins"]["dossier_journaux_ed"])
DOSSIER_JOURNAUX_ED: str = os.path.expandvars(dossier_ed_raw)

# En-têtes HTTP propres pour les requêtes EDSM et Spansh
HEADERS_HTTP = {
    "User-Agent": "IA_Elite/19.2 (+https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar)"
}


def masquer_secrets(texte: str) -> str:
    """Masque toute clé API (OpenAI, Gemini, Mistral, Groq, OpenRouter, EDSM) dans un texte de log ou d'erreur."""
    if not texte:
        return ""
    res = str(texte)
    for secret in (
        CLE_API_OPENAI, CLE_API_GEMINI, CLE_API_MISTRAL,
        CLE_API_GROQ, CLE_API_OPENROUTER, CLE_API_CUSTOM_LLM, EDSM_API_KEY,
    ):
        if secret and len(secret) >= 8:
            res = res.replace(secret, "***SECRET***")
    res = re.sub(r"(apiKey=|key=)[^&\s\"']+", r"\1***", res, flags=re.IGNORECASE)
    res = re.sub(r"sk-[A-Za-z0-9_-]{12,}", "sk-***", res)
    res = re.sub(r"AIza[A-Za-z0-9_-]{20,}", "AIza***", res)
    res = re.sub(r"gsk_[A-Za-z0-9_-]{12,}", "gsk_***", res)
    return res


def ecrire_json_atomique(chemin: Path, data: dict, backup: bool = True) -> None:
    """Écrit un fichier JSON de façon atomique (.tmp + os.replace) avec sauvegarde .bak optionnelle."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if backup and chemin.exists():
        try:
            shutil.copy2(chemin, chemin.with_suffix(chemin.suffix + ".bak"))
        except Exception:
            pass
    tmp = chemin.with_suffix(chemin.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, chemin)


def formater_nom_vaisseau(code_vaisseau: str) -> str:
    """Traduit le nom technique de vaisseau en appellation officielle lisible."""
    if not code_vaisseau:
        return "Inconnu"
    cle = str(code_vaisseau).lower().strip()
    return NOMS_VAISSEAUX.get(cle, code_vaisseau)
