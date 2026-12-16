"""Guide des commandes HOTAS, noms humains & Antisèche vocale / HUD (v19.0).

Responsabilités :
1. Chargement / sauvegarde de hotas_labels.json (noms humains donnés par le CMDR aux boutons).
2. Traduction lisible d'un slot Elite (HOTAS + <Modifier> SHIFT + Clavier) en français naturel.
3. Détection 0-jeton des questions d'antisèche en vol :
   - "Où est le boost ?" / "C'est quelle touche les paillettes ?" -> réponse vocale + mini-fiche HUD.
   - "Affiche mes touches" / "Mes commandes VRS" / "Ferme l'antisèche" -> fiche 2 colonnes Mode B.
4. Construction structurée des fiches par mode (partagée entre le HUD Mode B et le générateur PNG/HTML).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil

from modules.binds_manager import (
    BindsManager,
    InputSlot,
    formater_slot_clavier_fr,
    normaliser_texte_simple,
)


BASE_DIR = Path(__file__).resolve().parent.parent
try:
    from modules.config_loader import FICHIER_HOTAS_LABELS as _FICHIER_HOTAS_LABELS
except Exception:
    _FICHIER_HOTAS_LABELS = BASE_DIR / "data" / "hotas_labels.json"

# Mots vides ignorés lors de la recherche d'une commande à la voix
_STOPWORDS_FR = {
    "le", "la", "les", "l", "un", "une", "des", "du", "de", "d", "au", "aux",
    "mon", "ma", "mes", "ton", "ta", "tes", "son", "sa", "ses", "pour", "sur",
    "dans", "en", "a", "est", "sont", "c", "ce", "se", "je", "tu", "on", "il",
    "ou", "quelle", "quel", "quelles", "quels", "touche", "touches", "bouton",
    "boutons", "commande", "commandes", "raccourci", "raccourcis", "bind", "binds",
    "zut", "merde", "mince", "attends", "dis", "moi", "stp", "svp", "oscar",
    "vaisseau", "vrs", "srv", "pied", "mode",
    "activer", "desactiver", "allumer", "eteindre", "ouvrir", "fermer", "sortir",
    "rentrer", "lancer", "utiliser", "charger", "passer", "mettre",
}

# Alias courants en langage naturel -> mots-clés catalogue
_ALIAS_ANTISECHE = {
    "torche": "lampe torche phares",
    "torches": "lampe torche phares",
    "lampe": "lampe torche phares",
    "lampes": "lampe torche phares",
    "phare": "lampe torche phares",
    "phares": "lampe torche phares",
    "boost": "boost propulseurs",
    "afterburner": "boost propulseurs",
    "chaff": "paillettes",
    "paillette": "paillettes",
    "heatsink": "dissipateur thermique",
    "dissipateur": "dissipateur thermique",
    "dissipateurs": "dissipateur thermique",
    "silent": "mode furtif",
    "furtif": "mode furtif",
    "scoop": "recuperateur cargaison",
    "ecoutille": "recuperateur cargaison",
    "train": "train atterrissage",
    "hardpoints": "points emport",
    "emport": "points emport",
    "fss": "mode acs",
    "honk": "scan initial acs",
    "medkit": "kit sante",
    "soin": "kit sante",
    "soigner": "kit sante",
    "batterie": "cellule energie",
    "cellule": "cellule energie",
    "cellules": "cellule energie",
    "bouclier": "bouclier combinaison",
    "boucliers": "bouclier combinaison",
    "frein": "frein stationnement",
    "handbrake": "frein stationnement",
    "tourelle": "tourelle vrs",
    "rappel": "rappeler vaisseau",
    "pips": "puissance",
    "cme": "contre mesure electronique cme",
    "ecm": "contre mesure electronique cme",
    "fa": "assistance vol",
    "vr": "visiocasque",
    "casque": "visiocasque",
    "insight": "menu insight",
    "inventaire": "roue inventaire",
    "emoticone": "roue emoticones",
    "emoticones": "roue emoticones",
    "galnet": "galnet",
    "news": "galnet",
    "grenade": "lancer grenade",
    "grenades": "lancer grenade",
    "ailier": "cibler ailier",
    "ailiers": "cibler ailier",
    "coequipier": "cibler ailier",
    "coequipiers": "cibler ailier",
}

_LIBELLES_DOMAINES_FR = {
    "Vaisseau": "Vaisseau",
    "VRS": "VRS",
    "A_pied": "À pied",
    "General": "Général / ACS / Caméra",
}


# ==============================================================================
# GESTION DE hotas_labels.json (NOMS HUMAINS DES BOUTONS HOTAS)
# ==============================================================================
def charger_hotas_labels(chemin: Path | None = None) -> dict:
    """Charge hotas_labels.json (noms humains des périphériques et boutons, dual-mode)."""
    p = chemin or _FICHIER_HOTAS_LABELS
    if not p.is_file() and chemin is None:
        fallback = BASE_DIR / "data" / "hotas_labels.json"
        if fallback.is_file():
            p = fallback
    if not p.is_file():
        return {"version": "19.0", "devices": {}}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("devices"), dict):
            return data
    except Exception as e:
        print(f"[BindsGuide] Erreur lecture hotas_labels.json : {e}")
    return {"version": "19.0", "devices": {}}


def sauvegarder_hotas_labels(labels: dict, chemin: Path | None = None) -> Path:
    """Sauvegarde atomiquement hotas_labels.json avec backup .bak."""
    p = chemin or _FICHIER_HOTAS_LABELS
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        shutil.copy2(p, p.with_suffix(".json.bak"))
    tmp = p.with_suffix(".json.tmp")
    payload = {"version": "19.0", "devices": labels.get("devices", {})}
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, p)
    return p


def definir_nom_bouton_humain(
    labels: dict,
    device_ed: str,
    key_ed: str,
    nom_bouton: str,
    nom_peripherique: str | None = None,
) -> dict:
    """Enregistre ou supprime (si nom_bouton vide) le nom humain d'un bouton dans le dict labels."""
    devices = labels.setdefault("devices", {})
    dev_cfg = devices.setdefault(device_ed, {"nom_humain": nom_peripherique or device_ed, "boutons": {}})
    if nom_peripherique:
        dev_cfg["nom_humain"] = nom_peripherique.strip()
    boutons = dev_cfg.setdefault("boutons", {})
    nom_clean = str(nom_bouton or "").strip()
    if nom_clean:
        boutons[key_ed] = nom_clean
    else:
        boutons.pop(key_ed, None)
    return labels


# ==============================================================================
# TRADUCTION LISIBLE D'UN BOUTON / SLOT ELITE EN FRANÇAIS NATUREL
# ==============================================================================
def _nom_peripherique_defaut(device_ed: str) -> str:
    from modules.i18n import est_en
    d = str(device_ed or "").strip()
    du = d.upper()
    if du == "KEYBOARD":
        return "Keyboard" if est_en() else "Clavier"
    if du == "MOUSE":
        return "Mouse" if est_en() else "Souris"
    if "THROTTLE" in du or "TWCS" in du:
        return "Throttle"
    if "T16000M" in du or "JOYSTICK" in du or "STICK" in du:
        return "Stick" if est_en() else "Manche"
    if "GAMEPAD" in du:
        return "Gamepad" if est_en() else "Manette"
    return d or "Joystick"


# Traductions FR des boutons, croix, gâchettes et sticks Manette Xbox / XInput (Device="GamePad")
_LIBELLES_GAMEPAD_FR = {
    "GamePad_FaceDown": "bouton A",
    "GamePad_FaceRight": "bouton B",
    "GamePad_FaceLeft": "bouton X",
    "GamePad_FaceUp": "bouton Y",
    "GamePad_LBumper": "LB",
    "GamePad_RBumper": "RB",
    "GamePad_Back": "Affichage (Back)",
    "GamePad_Start": "Menu (Start)",
    "GamePad_LThumb": "clic stick G (L3)",
    "GamePad_RThumb": "clic stick D (R3)",
    "GamePad_DPadUp": "croix haut",
    "GamePad_DPadDown": "croix bas",
    "GamePad_DPadLeft": "croix gauche",
    "GamePad_DPadRight": "croix droite",
    "Pos_GamePad_LTrigger": "gâchette LT",
    "Pos_GamePad_RTrigger": "gâchette RT",
    "GamePad_LTrigger": "gâchette LT",
    "GamePad_RTrigger": "gâchette RT",
    "Pos_GamePad_LStickX": "stick G droite",
    "Neg_GamePad_LStickX": "stick G gauche",
    "Pos_GamePad_LStickY": "stick G haut",
    "Neg_GamePad_LStickY": "stick G bas",
    "Pos_GamePad_RStickX": "stick D droite",
    "Neg_GamePad_RStickX": "stick D gauche",
    "Pos_GamePad_RStickY": "stick D haut",
    "Neg_GamePad_RStickY": "stick D bas",
    "GamePad_LStickX": "stick G horizontal",
    "GamePad_LStickY": "stick G vertical",
    "GamePad_RStickX": "stick D horizontal",
    "GamePad_RStickY": "stick D vertical",
    # Alias courts tolérés
    "Pad_A": "bouton A",
    "Pad_B": "bouton B",
    "Pad_X": "bouton X",
    "Pad_Y": "bouton Y",
    "Pad_LBumper": "LB",
    "Pad_RBumper": "RB",
    "Pad_Back": "Affichage (Back)",
    "Pad_Start": "Menu (Start)",
    "Pad_LThumb": "clic stick G (L3)",
    "Pad_RThumb": "clic stick D (R3)",
    "Pad_DPadUp": "croix haut",
    "Pad_DPadDown": "croix bas",
    "Pad_DPadLeft": "croix gauche",
    "Pad_DPadRight": "croix droite",
    "Pad_LTrigger": "gâchette LT",
    "Pad_RTrigger": "gâchette RT",
}


_LIBELLES_GAMEPAD_EN = {
    "GamePad_FaceDown": "A button", "GamePad_FaceRight": "B button",
    "GamePad_FaceLeft": "X button", "GamePad_FaceUp": "Y button",
    "GamePad_LBumper": "LB", "GamePad_RBumper": "RB",
    "GamePad_Back": "View (Back)", "GamePad_Start": "Menu (Start)",
    "GamePad_LThumb": "L3 click", "GamePad_RThumb": "R3 click",
    "GamePad_DPadUp": "D-Pad up", "GamePad_DPadDown": "D-Pad down",
    "GamePad_DPadLeft": "D-Pad left", "GamePad_DPadRight": "D-Pad right",
    "Pos_GamePad_LTrigger": "LT trigger", "Pos_GamePad_RTrigger": "RT trigger",
    "GamePad_LTrigger": "LT trigger", "GamePad_RTrigger": "RT trigger",
    "Pos_GamePad_LStickX": "L-Stick right", "Neg_GamePad_LStickX": "L-Stick left",
    "Pos_GamePad_LStickY": "L-Stick up", "Neg_GamePad_LStickY": "L-Stick down",
    "Pos_GamePad_RStickX": "R-Stick right", "Neg_GamePad_RStickX": "R-Stick left",
    "Pos_GamePad_RStickY": "R-Stick up", "Neg_GamePad_RStickY": "R-Stick down",
    "Pad_A": "A button", "Pad_B": "B button", "Pad_X": "X button", "Pad_Y": "Y button",
    "Pad_LBumper": "LB", "Pad_RBumper": "RB", "Pad_Back": "View (Back)", "Pad_Start": "Menu (Start)",
    "Pad_LThumb": "L3 click", "Pad_RThumb": "R3 click",
    "Pad_DPadUp": "D-Pad up", "Pad_DPadDown": "D-Pad down",
    "Pad_DPadLeft": "D-Pad left", "Pad_DPadRight": "D-Pad right",
    "Pad_LTrigger": "LT trigger", "Pad_RTrigger": "RT trigger",
}


def _nom_touche_joy_defaut(key_ed: str) -> str:
    from modules.i18n import est_en
    k = str(key_ed or "").strip()
    if not k:
        return ""
    en = est_en()
    if en and k in _LIBELLES_GAMEPAD_EN:
        return _LIBELLES_GAMEPAD_EN[k]
    if k in _LIBELLES_GAMEPAD_FR:
        return _LIBELLES_GAMEPAD_FR[k]
    m_pov = re.match(r"^Joy_POV(\d+)(Up|Down|Left|Right)$", k, flags=re.IGNORECASE)
    if m_pov:
        idx = m_pov.group(1)
        suffixe = f" {idx}" if idx != "1" else ""
        if en:
            return f"hat{suffixe} {m_pov.group(2).lower()}"
        dirs = {"up": "haut", "down": "bas", "left": "gauche", "right": "droite"}
        d_fr = dirs.get(m_pov.group(2).lower(), m_pov.group(2))
        return f"chapeau{suffixe} {d_fr}"
    m_btn = re.match(r"^Joy_(\d+)$", k, flags=re.IGNORECASE)
    if m_btn:
        return f"{'button' if en else 'bouton'} {m_btn.group(1)}"
    m_ax = re.match(r"^(Pos|Neg)_Joy_(.+)$", k, flags=re.IGNORECASE)
    if m_ax:
        signe = "+" if m_ax.group(1).lower() == "pos" else "-"
        nom_ax = re.sub(r"Axis$", "", m_ax.group(2), flags=re.IGNORECASE)
        return f"{'axis' if en else 'axe'} {nom_ax} {signe}"
    if k == "Mouse_1":
        return "left click" if en else "clic gauche"
    if k == "Mouse_2":
        return "right click" if en else "clic droit"
    if k == "Mouse_3":
        return "middle click" if en else "clic molette"
    return k


def traduire_bouton_humain(device_ed: str, key_ed: str, labels: dict | None = None) -> str:
    """Traduit (device_ed, key_ed) en libellé humain (via hotas_labels.json ou fallback FR propre)."""
    if not device_ed or device_ed == "{NoDevice}" or not key_ed:
        return ""
    if device_ed == "Keyboard":
        return formater_slot_clavier_fr(InputSlot(device="Keyboard", key=key_ed))

    devices_cfg = (labels or {}).get("devices", {})
    # Recherche exacte puis insensible à la casse
    dev_entry = devices_cfg.get(device_ed)
    if dev_entry is None:
        du = device_ed.upper()
        for k_dev, v_dev in devices_cfg.items():
            if k_dev.upper() == du:
                dev_entry = v_dev
                break

    if isinstance(dev_entry, dict):
        boutons = dev_entry.get("boutons") or {}
        if key_ed in boutons and str(boutons[key_ed]).strip():
            return str(boutons[key_ed]).strip()
        nom_dev = str(dev_entry.get("nom_humain") or "").strip() or _nom_peripherique_defaut(device_ed)
    else:
        nom_dev = _nom_peripherique_defaut(device_ed)

    return f"{nom_dev} {_nom_touche_joy_defaut(key_ed)}".strip()


def formater_slot_humain(slot: InputSlot | None, labels: dict | None = None) -> str:
    """Formate un InputSlot complet (avec éventuels <Modifier> SHIFT) en français naturel."""
    if slot is None or slot.est_vide:
        return ""
    if slot.est_clavier:
        return formater_slot_clavier_fr(slot)
    parties = []
    for mod_dev, mod_key in slot.modifiers:
        txt_m = traduire_bouton_humain(mod_dev, mod_key, labels)
        if txt_m:
            parties.append(txt_m)
    txt_main = traduire_bouton_humain(slot.device, slot.key, labels)
    if txt_main:
        parties.append(txt_main)
    return " + ".join(parties)


# ==============================================================================
# DÉTECTION 0-JETON DES DEMANDES D'ANTISÈCHE (VOCALE & HUD MODE B)
# ==============================================================================
def _extraire_domaine_explicite(texte_norm: str, pour_fiche: bool = False) -> str | None:
    if re.search(r"\b(?:vrs|srv|buggy|vehicule|rover)\b", texte_norm):
        return "VRS"
    if re.search(r"\b(?:a pied|on foot|combinaison|suit|odyssey|pieton)\b", texte_norm):
        return "A_pied"
    if pour_fiche and re.search(r"\b(?:camera|photo)\b", texte_norm):
        return "Camera"
    if re.search(r"\b(?:acs|fss|dss|galnet|general)\b", texte_norm):
        return "General"
    if re.search(r"\b(?:vaisseau|ship|vol|flight|cockpit)\b", texte_norm):
        return "Vaisseau"
    return None


def detecter_demande_antiseche(texte: str) -> dict | None:
    """Détecte une demande d'antisèche vocale ou HUD (0 jeton OpenAI).

    Retourne :
      - {"type": "FERMER_ANTISECHE"}
      - {"type": "AFFICHER_ANTISECHE", "domaine": None | "Vaisseau" | "VRS" | "A_pied" | "General" | "Camera"}
      - {"type": "OU_EST", "requete": str, "domaine": None | str}
      - None si ce n'est pas une demande d'antisèche.
    """
    if not texte:
        return None
    t = re.sub(r"[.!?,;:]+$", "", normaliser_texte_simple(texte)).strip()

    # 1. Fermeture de l'antisèche (FR & EN)
    if re.search(
        r"\b(?:ferme[rntz]*|masque[rz]?|efface[rz]?|enleve[rz]?|cache[rz]?|retire[rz]?|supprime[rz]?|quitte[rz]?|"
        r"close|hide|dismiss|clear|remove)\s+"
        r"(?:l\s+|mon\s+|la\s+|le\s+|les\s+|mes\s+|the\s+|my\s+)?(?:liste\s+des?\s+|tableau\s+des?\s+)?"
        r"(?:(?:ship|srv|on\s+foot|camera|general)\s+)?"
        r"(?:antiseche|anti\s*seche|entre\s*seche|entres[eè]che|lentille[s]?\s*seche[s]?|fiche|touches|commandes|binds|raccourcis|"
        r"cheat\s*sheet|bindings|controls|keybinds|keys|shortcuts)\b",
        t,
    ):
        return {"type": "FERMER_ANTISECHE"}

    # 2. Affichage de la fiche complète (FR & EN)
    if re.search(
        r"\b(?:affiche[rz]?|montre[rz]?|ouvre[rz]?|voir|liste[rz]?|show|open|display|list)\s+"
        r"(?:l\s+|mon\s+|la\s+|le\s+|les\s+|mes\s+|the\s+|my\s+)?(?:liste\s+(?:de\s+mes\s+|des?\s+)?|tableau\s+(?:de\s+mes\s+|des?\s+)?)?"
        r"(?:(?:ship|srv|on\s+foot|camera|general)\s+)?"
        r"(?:antiseche|anti\s*seche|entre\s*seche|entres[eè]che|lentille[s]?\s*seche[s]?|fiche|touches|commandes|binds|raccourcis|"
        r"cheat\s*sheet|bindings|controls|keybinds|keys|shortcuts)\b",
        t,
    ) or re.match(
        r"^(?:(?:la\s+|le\s+)?(?:liste|tableau)\s+(?:de\s+mes\s+|des?\s+)?|(?:mes|les|my)\s+)"
        r"(?:(?:ship|srv|on\s+foot|camera|general)\s+)?"
        r"(?:antiseche|anti\s*seche|touches|commandes|binds|raccourcis|cheat\s*sheet|bindings|controls|keybinds|keys)(?:\s+.*)?$",
        t,
    ):
        return {"type": "AFFICHER_ANTISECHE", "domaine": _extraire_domaine_explicite(t, pour_fiche=True)}

    # 3. Question ciblée "Où est <commande> ?" / "What key is <command>?"
    patterns_explicites = [
        r"c\s+est\s+quoi\s+(?:la|ma|les|mes|le|mon|cette)?\s*(?:touche|commande|bouton|raccourci)s?\s+(?:pour\s+|de\s+|du\s+|des\s+|d\s+|le\s+|la\s+|les\s+|l\s+)?(.+)",
        r"(?:je\s+|tu\s+)?(?:rappelle[sz]?|donne[sz]?|redonne[sz]?|dis|dites|montre[sz]?)(?:\s+moi)?\s+(?:la|ma|les|mes|le|mon)?\s*(?:touche|commande|bouton|raccourci)s?\s+(?:pour\s+|de\s+|du\s+|des\s+|d\s+|le\s+|la\s+|les\s+|l\s+)?(.+)",
        r"(?:c\s+est\s+)?(?:(?:quelle?s?|qu\s+elle)\s+(?:(?:est|sont)\s+(?:la|ma|les|mes|cette)\s+)?(?:touche|commande)s?|quel(?:s)?\s+(?:(?:est|sont)\s+(?:le|mon|les|mes|ce)\s+)?(?:bouton|raccourci)s?)\s+(?:pour\s+|de\s+|du\s+|des\s+|d\s+|le\s+|la\s+|les\s+|l\s+)?(.+)",
        r"(?:sur\s+)?quel(?:s)?\s+bouton(?:s)?\s+(?:est|sont|se\s+trouve(?:nt)?)\s+(.+)",
        r"ou\s+(?:est|sont|se\s+trouve(?:nt)?)\s+(?:le\s+bouton|mon\s+bouton|les\s+boutons|mes\s+boutons|la\s+touche|ma\s+touche|les\s+touches|mes\s+touches|la\s+commande|ma\s+commande|le\s+raccourci|mon\s+raccourci)\s+(?:pour\s+|de\s+|du\s+|des\s+|d\s+)?(.+)",
        r"(?:what|which)\s+(?:key|button|binding|control|shortcut)\s+(?:is|are|for)\s+(?:the\s+|my\s+)?(.+)",
        r"where\s+(?:is|are)\s+(?:the\s+|my\s+)?(?:key|button|binding|control)\s+(?:for\s+)?(.+)",
        r"(?:remind\s+me|tell\s+me)\s+(?:the\s+|my\s+)?(?:key|button|binding|control)\s+(?:for\s+)?(.+)",
    ]
    for pat in patterns_explicites:
        m = re.search(pat, t)
        if m:
            req = m.group(1).strip(" ?.!,")
            if req:
                return {"type": "OU_EST", "requete": req, "domaine": _extraire_domaine_explicite(t)}

    # Tournures naturelles sans le mot "touche"/"bouton" : exclure les questions de navigation/lieux stellaires
    mots_geo = (
        "station", "planete", "planet", "etoile", "star", "nebuleuse", "nebula", "carrier", "porte vaisseau",
        "plus proche", "nearest", "closest", "vendre", "sell", "acheter", "buy", "ingenieur", "engineer", "systeme ", "le systeme", "system "
    )
    if not any(mg in t for mg in mots_geo) or "carte" in t or "map" in t:
        for pat in (
            r"ou\s+(?:est|sont|se\s+trouve(?:nt)?)\s+(.+)",
            r"where\s+(?:is|are)\s+(?:the\s+|my\s+)?(.+)",
            r"comment\s+(?:(?:je|j|on|tu)\s+)?(?:passe[rz]?|active[rz]?|lance[rz]?|envoie[rz]?|envoyer|ejecte[rz]?|tire[rz]?|largue[rz]?|coupe[rz]?|ferme[rz]?|sor[st]|sortir|allume[rz]?|ouvre|ouvrir|declenche[rz]?|utilise[rz]?|deploie[rz]?|rentre[rz]?|etein[ds]|eteindre)\s+(?:en\s+|un\s+|une\s+|des\s+|le\s+|la\s+|les\s+|l\s+|mon\s+|ma\s+|mes\s+)?(.+)",
            r"how\s+do\s+i\s+(?:toggle|activate|open|close|deploy|retract|fire|launch|use|trigger|switch)\s+(?:the\s+|my\s+)?(.+)",
        ):
            m = re.search(pat, t)
            if m:
                req = m.group(1).strip(" ?.!,")
                if req:
                    return {"type": "OU_EST", "requete": req, "domaine": _extraire_domaine_explicite(t)}

    return None


# ==============================================================================
# RECHERCHE D'UNE COMMANDE DANS LES .BINDS ACTIFS ("OÙ EST LE BOOST ?")
# ==============================================================================
def _tokens_significatifs(texte: str) -> set[str]:
    norm = normaliser_texte_simple(texte)
    tokens = set()
    for mot in norm.split():
        if mot in _ALIAS_ANTISECHE:
            for sub in _ALIAS_ANTISECHE[mot].split():
                if len(sub) >= 2 and sub not in _STOPWORDS_FR:
                    tokens.add(sub)
        if len(mot) >= 2 and mot not in _STOPWORDS_FR:
            tokens.add(mot)
    return tokens


_SIGLES_TTS_CONSERVES = {
    "VRS", "SRV", "ACS", "FSS", "DSS", "FSD", "ATH", "HUD", "HOTAS",
    "CME", "IEM", "POV", "VR", "ARX", "FA", "IA",
}


def _nettoyer_suffixe_mode(nom_fr: str) -> str:
    """Supprime les suffixes redondants '(VRS)', '(À pied)', '(Vaisseau)' d'un libellé."""
    return re.sub(r"\s*\((?:VRS|À pied|A pied|Vaisseau|Odyssey)\)\s*$", "", str(nom_fr or ""), flags=re.IGNORECASE).strip()


def _formater_pour_tts(texte: str) -> str:
    """Empêche Edge-TTS d'épeler lettre par lettre les mots en MAJUSCULES (ex: 'GAZ' -> 'Gaz', 'SHIFT' -> 'Shift')."""
    if not texte:
        return ""
    s = re.sub(r"\s+-\s+", " ", str(texte))
    s = re.sub(r"\s*\+\s*", " plus ", s)

    def _rempl_mot(m):
        mot = m.group(0)
        if mot in _SIGLES_TTS_CONSERVES:
            return mot
        return mot.capitalize()

    return re.sub(r"\b[A-ZÀÂÄÉÈÊËÎÏÔÖÙÛÜ]{2,}\b", _rempl_mot, s)


def repondre_ou_est_commande(
    requete: str,
    binds_manager: BindsManager,
    actions: list[dict] | None = None,
    labels: dict | None = None,
    contexte_courant: str = "Vaisseau",
    domaine_force: str | None = None,
) -> dict | None:
    """Recherche la commande la plus pertinente et formate la réponse vocale + HUD.

    Retourne None si la requête ne correspond à aucune commande connue d'Elite
    (ex: "Où est le système Sol ?" -> laisse passer au cerveau OpenAI sans faux positif !).
    """
    toks_req = _tokens_significatifs(requete)
    if not toks_req:
        return None

    dom_cible = domaine_force or contexte_courant
    catalogue = binds_manager.catalogue or {}

    # Associer aussi les ordres vocaux d'actions_ed.json à leurs tags pour enrichir la recherche
    ordres_par_tag: dict[str, list[str]] = {}
    for a in (actions or []):
        ordre = str(a.get("ordre", "")).strip()
        for _d, tag in (a.get("tags") or {}).items():
            if ordre:
                ordres_par_tag.setdefault(tag, []).append(ordre)

    meilleur = None
    meilleur_score = 0.0

    for tag, meta in catalogue.items():
        dom_tag = meta.get("domaine", "Vaisseau")
        textes_ref = [meta.get("nom_fr", ""), meta.get("nom_en", ""), meta.get("ordre_suggere", "")] + ordres_par_tag.get(tag, [])
        toks_tag = set()
        for tr in textes_ref:
            toks_tag |= _tokens_significatifs(tr)
        if not toks_tag:
            continue

        # Correspondance exacte ou par préfixe (>= 4 car., ex: "paillett" <-> "paillettes")
        communs = 0.0
        for trq in toks_req:
            if trq in toks_tag:
                communs += 1.0
            elif len(trq) >= 4 and any(tt.startswith(trq[:4]) or trq.startswith(tt[:4]) for tt in toks_tag if len(tt) >= 4):
                communs += 0.8

        if communs <= 0:
            continue

        couverture_req = communs / len(toks_req)
        couverture_tag = communs / len(toks_tag)
        score_lexical = couverture_req * 0.72 + couverture_tag * 0.28
        if score_lexical < 0.48:
            continue
        score = score_lexical

        # Bonus contexte courant (ou demandé)
        if dom_tag == dom_cible:
            score += 0.25
        elif dom_tag == "General":
            score += 0.08

        # Bonus si effectivement mappé dans le .binds actif
        entry = binds_manager.obtenir_entry(tag)
        if entry and (not entry.primary.est_vide or not entry.secondary.est_vide):
            score += 0.08

        if score > meilleur_score:
            meilleur_score = score
            meilleur = (tag, meta, entry)

    # Seuil strict anti-faux-positifs ("Où est Sol ?", "Où est la station ?")
    if meilleur is None or meilleur_score < 0.55:
        return None

    from modules.i18n import est_en, libelle_domaine, nom_commande_ed
    tag, meta, entry = meilleur
    nom_aff = nom_commande_ed(meta, tag)
    nom_propre = _nettoyer_suffixe_mode(nom_aff) or nom_aff
    dom_tag_reel = meta.get("domaine", "")
    dom_aff = libelle_domaine(dom_tag_reel)

    pri_txt = formater_slot_humain(entry.primary, labels) if entry else ""
    sec_txt = formater_slot_humain(entry.secondary, labels) if entry else ""

    pri_tts = _formater_pour_tts(pri_txt)
    sec_tts = _formater_pour_tts(sec_txt)
    if est_en():
        prefixe_dom = f"In {dom_aff} mode, " if (domaine_force or dom_tag_reel != contexte_courant) else ""
        if pri_txt:
            vocal = f"{prefixe_dom}{nom_propre} is bound to {pri_tts}."
        elif sec_txt:
            vocal = f"{prefixe_dom}{nom_propre} is keyboard-only on {sec_tts}."
        else:
            vocal = f"{prefixe_dom}{nom_propre} has no key bound in your current profile."
        lignes_hud = [f"== {dom_aff.upper()} ==", nom_propre]
        if pri_txt:
            lignes_hud.append(pri_txt)
        elif sec_txt:
            lignes_hud.append(f"Key: {sec_txt}")
        else:
            lignes_hud.append("Unbound")
    else:
        prefixe_dom = f"En mode {dom_aff}, " if (domaine_force or dom_tag_reel != contexte_courant) else ""
        if pri_txt:
            vocal = f"{prefixe_dom}{nom_propre} : c'est {pri_tts}."
        elif sec_txt:
            vocal = f"{prefixe_dom}{nom_propre} : uniquement au clavier sur {sec_tts}."
        else:
            vocal = f"{prefixe_dom}{nom_propre} n'a aucune touche configurée dans votre profil actuel."
        lignes_hud = [f"== {dom_aff.upper()} ==", nom_propre]
        if pri_txt:
            lignes_hud.append(pri_txt)
        elif sec_txt:
            lignes_hud.append(f"Clav.: {sec_txt}")
        else:
            lignes_hud.append("Non configure")

    return {
        "tag": tag,
        "nom_fr": nom_propre,
        "domaine": dom_tag_reel,
        "primary": pri_txt,
        "secondary": sec_txt,
        "reponse_vocale": vocal,
        "lignes_hud": lignes_hud,
        "score": round(meilleur_score, 3),
    }


# ==============================================================================
# CONSTRUCTION DES FICHES COMPLÈTES PAR MODE (HUD MODE B + FICHES PNG/HTML LOT 5)
# ==============================================================================
def construire_fiche_mode(
    domaine: str,
    binds_manager: BindsManager,
    actions: list[dict] | None = None,
    labels: dict | None = None,
    ptt_config: dict | None = None,
    inclure_clavier_secondaire: bool = False,
    exclure_camera: bool = False,
    inclure_voix_sans_hotas: bool = False,
) -> dict:
    """Construit la fiche structurée d'un mode ('Vaisseau' | 'VRS' | 'A_pied' | 'General' | 'Camera').

    Chaque entrée contient désormais aussi 'ordre_vocal' (les ordres vocaux actifs associés dans actions_ed.json).
    """
    from modules.i18n import est_en
    if est_en():
        titres = {
            "Vaisseau": "Ship — Flight Controls",
            "VRS": "SRV Mode",
            "A_pied": "On Foot (Odyssey)",
            "General": "General — FSS / DSS / GalNet" if exclure_camera else "General — FSS / DSS / Camera",
            "Camera": "Camera & Photo Mode",
        }
    else:
        titres = {
            "Vaisseau": "Vaisseau — En vol",
            "VRS": "Mode VRS",
            "A_pied": "Mode à pied (Odyssey)",
            "General": "Général — ACS / DSS / GalNet" if exclure_camera else "Général — ACS / DSS / Caméra",
            "Camera": "Mode Caméra & Photo",
        }
    catalogue = binds_manager.catalogue or {}

    tags_critiques = set()
    ordres_par_tag: dict[str, list[str]] = {}
    for a in (actions or []):
        if not a.get("actif", True):
            continue
        ordre_txt = str(a.get("ordre", "")).strip()
        for _d, t in (a.get("tags") or {}).items():
            if a.get("critique", False):
                tags_critiques.add(t)
            if ordre_txt:
                lst_o = ordres_par_tag.setdefault(t, [])
                if ordre_txt not in lst_o:
                    lst_o.append(ordre_txt)

    def _correspond_mode(meta_item: dict) -> bool:
        est_cam = (str(meta_item.get("categorie", "")) == "Caméra")
        if domaine == "Camera":
            return est_cam
        if exclure_camera and est_cam:
            return False
        return meta_item.get("domaine") == domaine

    # Vérifier si ce mode possède au moins un binding HOTAS/joystick en Primary
    a_du_hotas_dans_domaine = any(
        (binds_manager.obtenir_entry(t) is not None and binds_manager.obtenir_entry(t).primary.est_joystick)
        for t, m in catalogue.items()
        if _correspond_mode(m)
    )

    par_categorie: dict[str, list[dict]] = {}
    modificateurs_mode: list[str] = []

    # Ajouter COM IA (PTT principal + éventuel PTT secondaire Manette Xbox) en tête
    if ptt_config and ptt_config.get("hotas_actif", True):
        lbls_ptt: list[str] = []
        a_mod_ptt = False
        for suf in ("", "_2"):
            cle = str(ptt_config.get(f"hotas_key{suf}") or "").strip()
            if not cle:
                continue
            dev = str(ptt_config.get(f"hotas_device{suf}") or ("T16000M" if not suf else "GamePad")).strip()
            lbl_one = traduire_bouton_humain(dev, cle, labels)
            mod_k = str(ptt_config.get(f"hotas_modifier_key{suf}") or "").strip()
            if mod_k:
                a_mod_ptt = True
                m_lbl = traduire_bouton_humain(
                    str(ptt_config.get(f"hotas_modifier_device{suf}") or dev),
                    mod_k,
                    labels,
                )
                lbl_one = f"{m_lbl} + {lbl_one}"
            if lbl_one and lbl_one not in lbls_ptt:
                lbls_ptt.append(lbl_one)
        if lbls_ptt:
            from modules.i18n import tr
            mode_ptt = tr("Maintenir", "Hold") if str(ptt_config.get("mode", "hold")) == "hold" else tr("Bascule", "Toggle")
            par_categorie.setdefault(tr("Copilote IA", "AI Copilot"), []).append({
                "tag": "__COM_IA__",
                "nom_fr": tr("COM IA (Micro Copilote)", "AI COMMS (Copilot Mic)"),
                "hotas": " / ".join(lbls_ptt),
                "clavier": str(ptt_config.get("clavier_secours") or "").upper() if inclure_clavier_secondaire else "",
                "ordre_vocal": f"Push-To-Talk ({mode_ptt})",
                "a_modifier": a_mod_ptt,
                "critique": False,
                "special": "COM_IA",
            })

    for tag, meta in catalogue.items():
        if not _correspond_mode(meta):
            continue
        entry = binds_manager.obtenir_entry(tag)

        pri_hotas = formater_slot_humain(entry.primary, labels) if (entry and entry.primary.est_joystick) else ""
        pri_clav = formater_slot_clavier_fr(entry.primary) if (entry and entry.primary.est_clavier) else ""
        sec_clav = formater_slot_clavier_fr(entry.secondary) if (entry and entry.secondary.est_clavier) else ""
        ordres_tag = ordres_par_tag.get(tag, [])
        ordre_vocal = " / ".join(ordres_tag[:2])

        # Recenser la/les touche(s) SHIFT / modificateur utilisées dans ce mode (avec code physique pour la légende)
        if entry and entry.primary.est_joystick and entry.primary.modifiers:
            for mod_dev, mod_key in entry.primary.modifiers:
                nom_m = traduire_bouton_humain(mod_dev, mod_key, labels)
                brut_m = f"{_nom_peripherique_defaut(mod_dev)} {_nom_touche_joy_defaut(mod_key)}".strip()
                desc_m = f"{nom_m} ({brut_m})" if nom_m.lower() != brut_m.lower() else nom_m
                if desc_m and desc_m not in modificateurs_mode:
                    modificateurs_mode.append(desc_m)

        # Règle d'affichage propre :
        # - Toujours afficher Primary (HOTAS ou Clavier si joueur clavier/souris)
        # - N'afficher Secondary clavier que si demandé explicitement (ou aucun HOTAS dans le domaine et Primary vide)
        clav_affiche = pri_clav
        if inclure_clavier_secondaire and sec_clav:
            clav_affiche = sec_clav
        elif not a_du_hotas_dans_domaine and not pri_clav and sec_clav:
            clav_affiche = sec_clav

        if not pri_hotas and not clav_affiche and not (inclure_voix_sans_hotas and ordre_vocal):
            continue

        a_mod = bool(entry and entry.primary.est_joystick and entry.primary.modifiers)
        est_crit = (tag in tags_critiques) or bool(meta.get("critique_recommande", False))

        from modules.i18n import categorie_commande_ed, nom_commande_ed, tr
        if domaine == "Camera":
            if tag.startswith("PhotoCameraToggle") or tag == "QuitCamera":
                cat = tr("Activation par mode", "Activation by Mode")
            elif tag.startswith("VanityCamera"):
                cat = tr("Vues prédéfinies", "Preset Views")
            else:
                cat = tr("Caméra libre & Réglages", "Free Camera & Settings")
            nom_aff = nom_commande_ed(meta, tag)
        else:
            cat = categorie_commande_ed(meta)
            nom_raw = nom_commande_ed(meta, tag)
            nom_aff = _nettoyer_suffixe_mode(nom_raw) or nom_raw

        par_categorie.setdefault(cat, []).append({
            "tag": tag,
            "nom_fr": nom_aff,
            "hotas": pri_hotas,
            "clavier": clav_affiche,
            "ordre_vocal": ordre_vocal,
            "a_modifier": a_mod,
            "critique": est_crit,
            "special": "",
        })

    categories = [{"nom": c, "entrees": lst} for c, lst in par_categorie.items() if lst]
    return {
        "domaine": domaine,
        "titre": titres.get(domaine, domaine),
        "modificateurs": modificateurs_mode,
        "categories": categories,
    }
