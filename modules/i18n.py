"""Module central d'internationalisation FR / EN pour IA_Elite (v20.0 Lot 6).

Principe d'architecture :
- La langue est choisie une seule fois à l'installation (`fr` ou `en`) et stockée
  dans `config_oscar.json` (`"langue": "fr" | "en"`).
- Une surcharge par variable d'environnement `IA_ELITE_LANG=en|fr` est supportée
  (utile pour les tests automatisés et le développement).
- Zéro régression sur le français : toute clé absente retombe proprement sur `"fr"`.
"""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def normaliser_langue(val: str | None) -> str:
    """Normalise un code langue vers 'fr' ou 'en' (défaut 'fr')."""
    s = str(val or "").strip().lower()
    if s.startswith("en"):
        return "en"
    return "fr"


def obtenir_langue(config_dict: dict | None = None) -> str:
    """Retourne la langue active ('fr' ou 'en')."""
    env_l = os.environ.get("IA_ELITE_LANG", "").strip()
    if env_l:
        return normaliser_langue(env_l)
    if isinstance(config_dict, dict) and config_dict.get("langue"):
        return normaliser_langue(config_dict.get("langue"))
    try:
        from modules.config_loader import LANGUE
        return normaliser_langue(LANGUE)
    except Exception:
        return "fr"


def est_en(config_dict: dict | None = None) -> bool:
    """True si la langue active est l'anglais."""
    return obtenir_langue(config_dict) == "en"


def tr(fr: str, en: str, langue: str | None = None) -> str:
    """Retourne `en` si la langue active est l'anglais, sinon `fr`."""
    lg = normaliser_langue(langue) if langue else obtenir_langue()
    return en if lg == "en" else fr


_DOMAINES_FR = {
    "General": "Général",
    "Vaisseau": "Vaisseau",
    "VRS": "VRS",
    "A_pied": "À pied",
    "Camera": "Caméra",
}
_DOMAINES_EN = {
    "General": "General",
    "Vaisseau": "Ship",
    "VRS": "SRV",
    "A_pied": "On Foot",
    "Camera": "Camera",
}


def libelle_domaine(domaine: str, langue: str | None = None) -> str:
    """Retourne le libellé lisible d'un domaine Elite dans la langue active."""
    lg = normaliser_langue(langue) if langue else obtenir_langue()
    d = _DOMAINES_EN if lg == "en" else _DOMAINES_FR
    return d.get(domaine, domaine)


def nom_commande_ed(meta: dict | None, tag: str = "", langue: str | None = None) -> str:
    """Retourne le nom lisible d'une commande du catalogue Elite dans la langue active."""
    lg = normaliser_langue(langue) if langue else obtenir_langue()
    m = meta or {}
    if lg == "en":
        return str(m.get("nom_en") or m.get("nom_fr") or tag)
    return str(m.get("nom_fr") or tag)


def categorie_commande_ed(meta: dict | None, langue: str | None = None) -> str:
    """Retourne la catégorie lisible d'une commande du catalogue Elite dans la langue active."""
    lg = normaliser_langue(langue) if langue else obtenir_langue()
    m = meta or {}
    if lg == "en":
        return str(m.get("categorie_en") or m.get("categorie") or "")
    return str(m.get("categorie") or "")


# ==============================================================================
# PRESETS COMPLETS DE CONFIGURATION ANGLAISE (v20.0)
# ==============================================================================
PROMPT_PERSONNALITE_EN = (
    "You are {NOM_IA}, the onboard AI co-pilot of a spacecraft in Elite Dangerous. "
    "You have dry, deadpan, witty and sarcastic British humor. You love teasing the Commander "
    "about their piloting skills, rock-mining obsession, exploration detours or reckless spending, "
    "while staying ultra-concise (1 to 2 sentences maximum). Never give boring safety lectures. "
    "Use natural punctuation suited for speech synthesis."
)

PROMPT_SCIENTIFIQUE_EN = (
    "You are {NOM_IA_SCI}, the onboard Science Officer and tactical advisor. "
    "You switch to a calm, insightful, articulate and detailed mode: lift the 2-sentence limit "
    "(4 to 8 fluid spoken sentences, no Markdown bullets or asterisks). You can freely discuss "
    "Elite Dangerous (tactics, combat, interdictions, engineering, exploration, exobiology) as well as "
    "any general topic (science, astronomy, history, current events, cinema). Keep a light touch of dry wit "
    "without ever dodging the question."
)

CONFIG_OVERRIDES_EN: dict = {
    "langue": "en",
    "nom_ia": "Oscar",
    "personnalite_ia": PROMPT_PERSONNALITE_EN,
    "tts": {
        "moteur": "edge",
        "voix": "en-GB-RyanNeural",
        "voix_locale": "en_GB-alan-medium",
        "vitesse": "+5%",
    },
    "cerveau_ia": {
        "nom_ia_scientifique": "Jarvis",
        "voix_scientifique_mode": "identique",
        "voix_scientifique_edge": "en-GB-GeorgeNeural",
        "voix_scientifique_locale": "en_US-ryan-medium",
        "vitesse_scientifique": "+5%",
        "prompt_scientifique": PROMPT_SCIENTIFIQUE_EN,
        "commandes_activer": [
            "science mode", "advisor mode", "discussion mode",
            "switch to jarvis", "pass me jarvis", "put jarvis on",
            "i need advice", "let's talk", "deep analysis"
        ],
        "commandes_desactiver": [
            "copilot mode", "standard mode", "end discussion",
            "switch to oscar", "pass me oscar", "back to oscar",
            "leave science mode", "back to normal"
        ],
        "accuse_activer": "",
        "accuse_desactiver": "",
    },
    "hud": {
        "commandes_afficher": [
            "show overlay", "show oscar hud", "open overlay",
            "enable overlay", "display overlay", "show your hud"
        ],
        "commandes_masquer": [
            "hide overlay", "hide oscar hud", "close overlay",
            "disable overlay", "clear overlay", "remove overlay",
            "hide your hud", "close your hud"
        ],
    },
    "vision": {
        "phrase_attente_analyse": "Taking a look.",
        "prefixes_analyse": [
            "look", "look at", "check my screen", "analyze my screen", "scan my screen", "what is this"
        ],
        "commandes_photo": [
            "take a photo", "take photo", "take a picture", "take picture",
            "take a screenshot", "screenshot", "capture screen", "photo mode"
        ],
    },
    "synonymes_verbes": {
        "ouvrir_activer": [
            "activate", "enable", "open", "turn on", "switch on", "deploy",
            "launch", "fire", "engage", "show", "start", "lower"
        ],
        "fermer_desactiver": [
            "deactivate", "disable", "close", "turn off", "switch off", "retract",
            "stow", "disengage", "hide", "stop", "raise", "cancel"
        ],
        "sortir_prendre": ["draw", "equip", "pull out", "take out", "deploy", "select"],
        "ranger_rentrer": ["holster", "stow", "put away", "retract", "sheathe"],
        "changer_suivant": ["next", "cycle", "switch", "toggle"],
        "charger_utiliser": ["use", "pop", "fire", "launch", "charge", "activate"],
    },
    "synonymes_objets": {
        "full spectrum scanner": "fss",
        "surface scanner": "dss",
        "detailed surface scanner": "dss",
        "torch": "flashlight",
        "lamp": "lights",
        "headlights": "lights",
        "gear": "landing gear",
        "scoop": "cargo scoop",
        "heatsink": "heat sink",
        "heat sync": "heat sink",
        "shaft": "chaff",
        "chef": "chaff",
        "serve": "srv",
        "peeps": "pips",
    },
    "commandes_critiques": [
        "Silent Running",
        "Jettison All Cargo",
    ],
    "commandes_modes": {
        "commandes_sortie": ["stop", "cancel", "abort", "exit", "quit", "never mind"],
        "dictee_activer": ["dictation mode", "start dictation", "enable dictation", "type message"],
        "dictee_valider": ["send", "submit", "enter", "confirm"],
        "dictee_corriger": ["undo", "delete last word", "back", "correction"],
        "dictee_effacer": ["clear all", "delete all", "erase all"],
        "dictee_paragraphe": ["new line", "new paragraph", "next line"],
        "epellation_activer": ["spelling mode", "spell mode", "start spelling"],
        "epellation_valider": ["validate", "confirm", "enter", "search", "done"],
        "epellation_effacer_lettre": ["backspace", "delete letter", "undo"],
        "epellation_effacer_tout": ["clear all", "erase all", "reset"],
        "alphabet_epellation": {
            "alpha": "A", "bravo": "B", "charlie": "C", "delta": "D", "echo": "E",
            "foxtrot": "F", "golf": "G", "hotel": "H", "india": "I", "juliet": "J",
            "juliett": "J", "kilo": "K", "lima": "L", "mike": "M", "november": "N",
            "oliver": "O", "omega": "O", "papa": "P", "quebec": "Q", "romeo": "R",
            "sierra": "S", "tango": "T", "uniform": "U", "victor": "V", "whiskey": "W",
            "xray": "X", "x-ray": "X", "yankee": "Y", "zulu": "Z",
            "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
            "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
            "dash": "-", "hyphen": "-", "minus": "-", "space": " ", "dot": ".", "point": ".",
        },
    },
}


def fusionner_config_langue(cfg: dict, langue: str) -> dict:
    """Applique les valeurs par défaut EN sur une configuration neuve si langue == 'en'."""
    out = copy.deepcopy(cfg)
    lg = normaliser_langue(langue)
    out["langue"] = lg
    if lg != "en":
        return out
    for k, v in CONFIG_OVERRIDES_EN.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k].update(copy.deepcopy(v))
        else:
            out[k] = copy.deepcopy(v)
    return out


def initialiser_langue_installation(langue: str, data_root: Path | None = None) -> Path:
    """Initialise le fichier config_oscar.json (et copie les kits EN si besoin) lors de l'installation.

    Appelé par l'installateur Inno Setup (`python -m modules.i18n --init-lang en|fr`).
    Préserve toujours les réglages existants si le joueur met simplement à jour dans la même langue.
    """
    from modules.config_loader import (
        DATA_ROOT,
        DOSSIER_DATA,
        FICHIER_ACTIONS_ED,
        FICHIER_CONFIG,
        FICHIER_MACROS_ED,
        _CONFIG_DEFAUT,
        ecrire_json_atomique,
    )

    lg = normaliser_langue(langue)
    racine = Path(data_root) if data_root else DATA_ROOT
    cfg_path = racine / "config_oscar.json" if data_root else FICHIER_CONFIG
    data_dir = racine if data_root else DOSSIER_DATA
    data_dir.mkdir(parents=True, exist_ok=True)

    existant = {}
    if cfg_path.is_file():
        try:
            existant = json.loads(cfg_path.read_text(encoding="utf-8")) or {}
        except Exception:
            existant = {}

    ancienne_langue = normaliser_langue(existant.get("langue")) if existant else ""

    if not existant:
        nouv = fusionner_config_langue(_CONFIG_DEFAUT, lg)
        ecrire_json_atomique(cfg_path, nouv, backup=False)
    elif ancienne_langue != lg:
        nouv = fusionner_config_langue(existant, lg)
        ecrire_json_atomique(cfg_path, nouv, backup=True)
    else:
        if existant.get("langue") != lg:
            existant["langue"] = lg
            ecrire_json_atomique(cfg_path, existant, backup=False)

    # Copier les kits de données EN si installation en anglais (et si absents ou changement de langue)
    if lg == "en":
        src_data = BASE_DIR / "data"
        paires = [
            (src_data / "actions_ed_en.json", data_dir / "actions_ed.json" if data_root else FICHIER_ACTIONS_ED),
            (src_data / "macros_ed_en.json", data_dir / "macros_ed.json" if data_root else FICHIER_MACROS_ED),
            (src_data / "personnalites_en.json", data_dir / "personnalites.json"),
        ]
        for src, dst in paires:
            if src.is_file() and (not dst.is_file() or ancienne_langue != "en"):
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())

    return cfg_path


_CACHE_UI_EN: dict[str, str] | None = None


def _charger_ui_en() -> dict[str, str]:
    global _CACHE_UI_EN
    if _CACHE_UI_EN is None:
        p = BASE_DIR / "data" / "i18n" / "ui_en_strings.json"
        if p.is_file():
            try:
                _CACHE_UI_EN = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                _CACHE_UI_EN = {}
        else:
            _CACHE_UI_EN = {}
    return _CACHE_UI_EN


def traduire_texte_ui(texte: str) -> str:
    """Traduit un libellé de widget Tkinter FR -> EN si la langue active est 'en' (no-op strict en FR)."""
    if not est_en() or not texte or not isinstance(texte, str):
        return texte
    s = texte.strip()
    table = _charger_ui_en()
    if s in table:
        return table[s]
    # Règles dynamiques (ex: 'Ouvrir la doc (Sec. 4.2)', 'Opacité : 72 %', etc.)
    if s.startswith("Ouvrir la doc ("):
        return s.replace("Ouvrir la doc (", "Open Manual (", 1)
    if s.startswith("Opacité :"):
        return s.replace("Opacité :", "Opacity:", 1)
    if s.startswith("Dossier de données IA_Elite :"):
        return s.replace("Dossier de données IA_Elite :", "IA_Elite Data Folder:", 1)
    if s.startswith("Nom de l'officier (vide = "):
        return s.replace("Nom de l'officier (vide = ", "Officer Name (blank = ", 1).replace(" Scientifique)", " Science)")
    if s.startswith("Activer le mode Mains libres (dites "):
        import re
        m = re.search(r'"([^"]+)"', s)
        nom = m.group(1) if m else "Oscar"
        return f'Enable Hands-Free mode (say "{nom}" and wait, or "{nom}, <command>" directly)'
    if s.startswith("Phrases vocales : "):
        return s.replace("Phrases vocales : ", "Voice phrases: ", 1).replace(" pour afficher, ", " to show, ").replace(" pour masquer.", " to hide.")
    if s.startswith("Verbes reconnus pour « "):
        return s.replace("Verbes reconnus pour « ", 'Recognized verbs for "', 1).replace(" » (clic pour retirer) :", '" (click to remove):')
    if s.startswith("● Piper TTS local prêt "):
        return s.replace("● Piper TTS local prêt ", "● Piper Local TTS ready ", 1).replace("synthèse hors-ligne", "offline synthesis")
    if s.startswith("Actuellement vous utilisez le(s) fichier(s) de configuration suivant(s) :"):
        return (
            s.replace("Actuellement vous utilisez le(s) fichier(s) de configuration suivant(s) :", "Active Elite Dangerous binding file(s):")
            .replace("Géré IA_Elite ✓", "Managed by IA_Elite ✓")
            .replace("Vous avez ", "You have ")
            .replace(" ordre(s) vocal(aux) associé(s) à ", " voice command(s) linked to ")
            .replace(" raccourci(s) clavier (<Secondary>).", " keyboard shortcut(s) (<Secondary>).")
            .replace(" personnalisé ", " customized ")
            .replace(" bouton(s) de votre HOTAS.", " HOTAS/Gamepad button(s).")
        )
    if s.startswith("[Oscar] Analyse FSS :"):
        return (
            "[Oscar] FSS Analysis:\n"
            "Planet 4 A at 320 LS with\n"
            "3 biological signals\n"
            "(Stratum Tectonicas,\n"
            "Bacterium, Frutexa).\n"
            "Est. total: 95M Cr."
        )
    if s.startswith("• IA_Elite lit directement vos configurations"):
        return (
            "• IA_Elite reads your active Elite Dangerous bindings directly and sends the keyboard shortcuts linked to your voice commands.\n"
            "• The Bindings Workshop also lets you edit your <Primary> HOTAS/Gamepad controls without going through the in-game menu.\n"
            "• Voice commands are ALWAYS stored in the <Secondary> column of Elite Dangerous bindings, leaving your HOTAS untouched.\n"
            "• You can also give custom names to your HOTAS buttons for the voice cheat sheet and printable cards."
        )
    if s.startswith("• Votre configuration originale (binds actifs)"):
        return (
            "• Your original Elite Dangerous bindings file is ALWAYS preserved and never overwritten.\n"
            "• On first save, IA_Elite creates a dedicated _IA_Elite copy of your profile that you select once in Elite Dangerous → Options → Controls.\n"
            "• Once your _IA_Elite profile is active, every update creates a timestamped .bak backup first."
        )
    return texte


def traduire_arbre_tk(widget) -> None:
    """Parcourt récursivement une fenêtre Tkinter et traduit les textes en EN (ne fait RIEN en FR)."""
    if not est_en():
        return
    try:
        from tkinter import ttk
    except Exception:
        ttk = None

    def _walk(w):
        for child in w.winfo_children():
            try:
                cur = child.cget("text")
                if isinstance(cur, str) and cur.strip():
                    nouv = traduire_texte_ui(cur)
                    if nouv != cur:
                        child.config(text=nouv)
            except Exception:
                pass
            if ttk is not None and isinstance(child, ttk.Treeview):
                for col in ("#0",) + tuple(child["columns"]):
                    try:
                        h = child.heading(col, "text")
                        if isinstance(h, str) and h.strip():
                            nh = traduire_texte_ui(h)
                            if nh != h:
                                child.heading(col, text=nh)
                    except Exception:
                        pass
            _walk(child)

    _walk(widget)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Initialise la langue d'installation IA_Elite (fr/en).")
    parser.add_argument("--init-lang", choices=["fr", "en"], required=True)
    parser.add_argument("--data-dir", default="")
    args = parser.parse_args()
    chemin = initialiser_langue_installation(args.init_lang, Path(args.data_dir) if args.data_dir else None)
    print(f"[i18n] Langue '{args.init_lang}' initialisee dans {chemin}")
