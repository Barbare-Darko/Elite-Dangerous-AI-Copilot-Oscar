"""Gestionnaire multi-presets des fichiers .binds d'Elite Dangerous (v19.0).

Responsabilités :
1. Lecture de StartPreset.4.start (4 domaines : Général, Vaisseau, VRS, À pied)
   avec support natif de 1 à 4 fichiers .binds actifs distincts.
2. Parsing complet de DeviceMappings.xml (correspondance nom Elite <-> VID/PID USB).
3. Lecture complète des slots <Primary>, <Secondary>, <Modifier> et <ToggleOn>.
4. Détection des conflits clavier par domaine (Primary + Secondary) et des conflits
   ou proximités d'ordres vocaux.
5. Auto-attribution intelligente des <Secondary> manquants selon la convention par mode
   (Vaisseau = simple, VRS = Shift+, À pied = Ctrl+, Général = Ctrl+Shift+).
6. Écriture sécurisée exclusivement dans <Secondary> :
   - Profil non géré IA_Elite -> crée une copie sécurisée '<Nom>_IA_Elite.<ver>.binds'
     avec marqueur XML <!-- IA_Elite_Managed="v19" --> (original 100 % intact).
   - Profil déjà géré IA_Elite (détecté par marqueur XML ou suffixe, même renommé) ->
     crée un backup .bak puis met à jour atomiquement via .tmp.
   - Détection en temps réel si EliteDangerous64.exe est en cours d'exécution.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import ctypes
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata
import xml.etree.ElementTree as ET


BASE_DIR = Path(__file__).resolve().parent.parent
try:
    from modules.config_loader import (
        FICHIER_ACTIONS_ED as _FICHIER_ACTIONS_ED,
        FICHIER_CATALOGUE_ED as _FICHIER_CATALOGUE_ED,
    )
except Exception:
    _FICHIER_CATALOGUE_ED = BASE_DIR / "data" / "catalogue_ed.json"
    _FICHIER_ACTIONS_ED = BASE_DIR / "data" / "actions_ed.json"
MARQUEUR_IA_ELITE = '<!-- IA_Elite_Managed="v19" -->'
SECTIONS_PRESET = ("general", "ship", "srv", "onfoot")
SECTION_VERS_DOMAINE = {
    "general": "General",
    "ship": "Vaisseau",
    "srv": "VRS",
    "onfoot": "A_pied",
}
DOMAINE_VERS_SECTION = {v: k for k, v in SECTION_VERS_DOMAINE.items()}

# ==============================================================================
# NORMALISATION DES NOMS DE TOUCHES ELITE DANGEROUS
# ==============================================================================
# Canonisation interne des alias de noms de touches Elite
# IMPORTANT : sur AZERTY FR, Key_Apostrophe (touche 4/' -> SC 0x05) et Key_ù (touche ù -> SC 0x28)
# sont deux touches physiques DISTINCTES : ne jamais les fusionner !
TABLE_NORMALISATION_KEY_ED = {
    "Key_Circumflex": "Key_LeftBracket",
    "Key_Dollar": "Key_RightBracket",
    "Key_Asterisk": "Key_BackSlash",
    "Key_ExclamationPoint": "Key_Slash",
    "Key_Colon": "Key_Period",
    "Key_Numpad0": "Key_Numpad_0",
    "Key_Numpad1": "Key_Numpad_1",
    "Key_Numpad2": "Key_Numpad_2",
    "Key_Numpad3": "Key_Numpad_3",
    "Key_Numpad4": "Key_Numpad_4",
    "Key_Numpad5": "Key_Numpad_5",
    "Key_Numpad6": "Key_Numpad_6",
    "Key_Numpad7": "Key_Numpad_7",
    "Key_Numpad8": "Key_Numpad_8",
    "Key_Numpad9": "Key_Numpad_9",
    "Key_NumpadAdd": "Key_Numpad_Add",
    "Key_NumpadSubtract": "Key_Numpad_Subtract",
    "Key_NumpadMultiply": "Key_Numpad_Multiply",
    "Key_NumpadDivide": "Key_Numpad_Divide",
    "Key_NumpadEnter": "Key_Numpad_Enter",
    "Key_NumpadDecimal": "Key_Numpad_Decimal",
}

# Libellés lisibles AZERTY FR pour affichage UI / HUD / Fiches
LIBELLES_TOUCHES_FR = {
    "Key_LeftControl": "Ctrl G",
    "Key_RightControl": "Ctrl D",
    "Key_LeftShift": "Maj G",
    "Key_RightShift": "Maj D",
    "Key_LeftAlt": "Alt G",
    "Key_RightAlt": "AltGr",
    "Key_Ampersand": "1 (&)",
    "Key_é": "2 (é)",
    "Key_DoubleQuote": '3 (")',
    "Key_Apostrophe": "4 (')",
    "Key_ù": "ù (%)",
    "Key_LeftParenthesis": "5 (()",
    "Key_Minus": "6 (-)",
    "Key_è": "7 (è)",
    "Key_Underline": "8 (_)",
    "Key_ç": "9 (ç)",
    "Key_à": "0 (à)",
    "Key_LeftBracket": "^",
    "Key_RightBracket": "$",
    "Key_BackSlash": "*",
    "Key_Slash": "!",
    "Key_Comma": ",",
    "Key_SemiColon": ";",
    "Key_Period": ":",
    "Key_Equals": "=",
    "Key_Grave": "²",
    "Key_NonUsBackslash": "<",
    "Key_Space": "Espace",
    "Key_Enter": "Entrée",
    "Key_Escape": "Échap",
    "Key_Backspace": "Retour arr.",
    "Key_Tab": "Tab",
    "Key_Insert": "Inser",
    "Key_Delete": "Suppr",
    "Key_Home": "Origine",
    "Key_End": "Fin",
    "Key_PageUp": "Page Haut",
    "Key_PageDown": "Page Bas",
    "Key_UpArrow": "Flèche Haut",
    "Key_DownArrow": "Flèche Bas",
    "Key_LeftArrow": "Flèche Gauche",
    "Key_RightArrow": "Flèche Droite",
    "Key_Numpad_0": "PavNum 0",
    "Key_Numpad_1": "PavNum 1",
    "Key_Numpad_2": "PavNum 2",
    "Key_Numpad_3": "PavNum 3",
    "Key_Numpad_4": "PavNum 4",
    "Key_Numpad_5": "PavNum 5",
    "Key_Numpad_6": "PavNum 6",
    "Key_Numpad_7": "PavNum 7",
    "Key_Numpad_8": "PavNum 8",
    "Key_Numpad_9": "PavNum 9",
    "Key_Numpad_Add": "PavNum +",
    "Key_Numpad_Subtract": "PavNum -",
    "Key_Numpad_Multiply": "PavNum *",
    "Key_Numpad_Divide": "PavNum /",
    "Key_Numpad_Decimal": "PavNum .",
    "Key_Numpad_Enter": "PavNum Entrée",
}

# Touches interdites en auto-attribution (système Windows, capture écran, raccourcis critiques)
TOUCHES_INTERDITES_AUTO = {
    "Key_Escape", "Key_Tab", "Key_Space", "Key_Enter", "Key_Backspace",
    "Key_F4", "Key_F10", "Key_PrintScreen", "Key_LeftWin", "Key_RightWin",
    "Key_CapsLock", "Key_NumLock", "Key_ScrollLock", "Key_Pause",
}

# Pool ordonné de touches candidates propres pour l'auto-attribution <Secondary>
POOL_TOUCHES_AUTO = [
    "Key_A", "Key_Z", "Key_E", "Key_R", "Key_T", "Key_Y", "Key_U", "Key_I", "Key_O", "Key_P",
    "Key_Q", "Key_S", "Key_D", "Key_F", "Key_G", "Key_H", "Key_J", "Key_K", "Key_L", "Key_M",
    "Key_W", "Key_X", "Key_C", "Key_V", "Key_B", "Key_N",
    "Key_Numpad_0", "Key_Numpad_1", "Key_Numpad_2", "Key_Numpad_3", "Key_Numpad_4",
    "Key_Numpad_5", "Key_Numpad_6", "Key_Numpad_7", "Key_Numpad_8", "Key_Numpad_9",
    "Key_Numpad_Add", "Key_Numpad_Subtract", "Key_Numpad_Multiply", "Key_Numpad_Divide",
    "Key_F1", "Key_F2", "Key_F3", "Key_F5", "Key_F6", "Key_F7", "Key_F8", "Key_F9", "Key_F11", "Key_F12",
    "Key_Insert", "Key_Home", "Key_PageUp", "Key_Delete", "Key_End", "Key_PageDown",
]

# Mots réservés d'Oscar pour la détection de conflits d'ordres vocaux
MOTS_RESERVES_OSCAR = {
    "oscar", "dictee", "mode dictee", "epellation", "mode epellation",
    "affiche ton hud", "efface ton hud", "masque ton hud", "prends une photo",
    "regarde", "stop", "termine",
}


# ==============================================================================
# STRUCTURES DE DONNÉES
# ==============================================================================
@dataclass
class InputSlot:
    """Représente un slot <Primary> ou <Secondary> d'une balise XML Elite."""
    device: str = "{NoDevice}"
    key: str = ""
    key_raw: str = ""
    modifiers: list[tuple[str, str]] = field(default_factory=list)  # [(device, key_norm), ...]

    @property
    def est_vide(self) -> bool:
        return not self.device or self.device == "{NoDevice}" or not self.key

    @property
    def est_clavier(self) -> bool:
        return self.device == "Keyboard" and bool(self.key)

    @property
    def est_joystick(self) -> bool:
        return (not self.est_vide) and self.device not in ("Keyboard", "Mouse")

    def cle_clavier(self) -> tuple[str, tuple[str, ...]] | None:
        if not self.est_clavier:
            return None
        mods = tuple(sorted(k for d, k in self.modifiers if d == "Keyboard" and k))
        return (self.key, mods)


@dataclass
class BindingEntry:
    """Représente une balise d'action complète issue d'un fichier .binds."""
    tag: str
    section_preset: str        # general | ship | srv | onfoot
    domaine: str               # General | Vaisseau | VRS | A_pied
    fichier_source: Path | None
    primary: InputSlot = field(default_factory=InputSlot)
    secondary: InputSlot = field(default_factory=InputSlot)
    toggle_on: bool | None = None  # True=Toggle, False=Hold, None=non applicable


# ==============================================================================
# FONCTIONS UTILITAIRES
# ==============================================================================
def normaliser_texte_simple(texte: str) -> str:
    if not texte:
        return ""
    sans_acc = "".join(
        c for c in unicodedata.normalize("NFD", str(texte))
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"\s+", " ", sans_acc.lower().replace("-", " ").replace("'", " ")).strip()


def normaliser_key_ed(key: str) -> str:
    """Normalise une touche clavier Elite vers son identifiant canonique."""
    if not key:
        return ""
    k = str(key).strip()
    return TABLE_NORMALISATION_KEY_ED.get(k, k)


LIBELLES_TOUCHES_EN = {
    "Key_LeftControl": "LCtrl",
    "Key_RightControl": "RCtrl",
    "Key_LeftShift": "LShift",
    "Key_RightShift": "RShift",
    "Key_LeftAlt": "LAlt",
    "Key_RightAlt": "RAlt",
    "Key_Space": "Space",
    "Key_Enter": "Enter",
    "Key_Return": "Enter",
    "Key_Escape": "Esc",
    "Key_Tab": "Tab",
    "Key_Backspace": "Backspace",
    "Key_Delete": "Del",
    "Key_Insert": "Ins",
    "Key_Home": "Home",
    "Key_End": "End",
    "Key_PageUp": "PgUp",
    "Key_PageDown": "PgDn",
    "Key_UpArrow": "Up",
    "Key_DownArrow": "Down",
    "Key_LeftArrow": "Left",
    "Key_RightArrow": "Right",
    "Key_Numpad_0": "Num 0",
    "Key_Numpad_1": "Num 1",
    "Key_Numpad_2": "Num 2",
    "Key_Numpad_3": "Num 3",
    "Key_Numpad_4": "Num 4",
    "Key_Numpad_5": "Num 5",
    "Key_Numpad_6": "Num 6",
    "Key_Numpad_7": "Num 7",
    "Key_Numpad_8": "Num 8",
    "Key_Numpad_9": "Num 9",
    "Key_Numpad_Multiply": "Num *",
    "Key_Numpad_Add": "Num +",
    "Key_Numpad_Subtract": "Num -",
    "Key_Numpad_Divide": "Num /",
    "Key_Numpad_Decimal": "Num .",
    "Key_SemiColon": ";",
    "Key_Comma": ",",
    "Key_Period": ".",
    "Key_Slash": "/",
    "Key_BackSlash": "\\",
    "Key_Minus": "-",
    "Key_Equals": "=",
    "Key_LeftBracket": "[",
    "Key_RightBracket": "]",
    "Key_Apostrophe": "'",
}


def formater_touche_fr(key: str) -> str:
    """Retourne un libellé lisible (FR AZERTY ou EN QWERTY selon la langue active) pour une touche Elite."""
    if not key:
        return ""
    k = normaliser_key_ed(key)
    try:
        from modules.i18n import est_en
        if est_en():
            if k in LIBELLES_TOUCHES_EN:
                return LIBELLES_TOUCHES_EN[k]
            if k.startswith("Key_"):
                return k[4:]
            return k
    except Exception:
        pass
    if k in LIBELLES_TOUCHES_FR:
        return LIBELLES_TOUCHES_FR[k]
    if k.startswith("Key_"):
        return k[4:]
    return k


def formater_slot_clavier_fr(slot: InputSlot | None) -> str:
    """Formate un slot clavier en chaîne lisible (ex: 'Ctrl G + Maj G + A')."""
    if slot is None or not slot.est_clavier:
        return ""
    parties = [formater_touche_fr(k) for d, k in slot.modifiers if d == "Keyboard" and k]
    parties.append(formater_touche_fr(slot.key))
    return " + ".join(parties)


# Conversion événement Tkinter (keysym / keycode Windows) -> nom XML Elite Dangerous
_TK_KEYSYM_VERS_ED = {
    "ampersand": "Key_Ampersand",
    "eacute": "Key_é",
    "quotedbl": "Key_DoubleQuote",
    "apostrophe": "Key_Apostrophe",
    "parenleft": "Key_LeftParenthesis",
    "minus": "Key_Minus",
    "egrave": "Key_è",
    "underscore": "Key_Underline",
    "ccedilla": "Key_ç",
    "agrave": "Key_à",
    "parenright": "Key_RightParenthesis",
    "equal": "Key_Equals",
    "ugrave": "Key_ù",
    "percent": "Key_ù",
    "comma": "Key_Comma",
    "semicolon": "Key_SemiColon",
    "colon": "Key_Period",
    "period": "Key_Period",
    "exclam": "Key_Slash",
    "slash": "Key_Slash",
    "asterisk": "Key_BackSlash",
    "backslash": "Key_BackSlash",
    "dollar": "Key_RightBracket",
    "bracketright": "Key_RightBracket",
    "dead_circumflex": "Key_LeftBracket",
    "asciicircum": "Key_LeftBracket",
    "bracketleft": "Key_LeftBracket",
    "twosuperior": "Key_Grave",
    "less": "Key_NonUsBackslash",
    "space": "Key_Space",
    "return": "Key_Enter",
    "tab": "Key_Tab",
    "backspace": "Key_Backspace",
    "insert": "Key_Insert",
    "delete": "Key_Delete",
    "home": "Key_Home",
    "end": "Key_End",
    "prior": "Key_PageUp",
    "next": "Key_PageDown",
    "up": "Key_UpArrow",
    "down": "Key_DownArrow",
    "left": "Key_LeftArrow",
    "right": "Key_RightArrow",
    "kp_0": "Key_Numpad_0", "kp_1": "Key_Numpad_1", "kp_2": "Key_Numpad_2",
    "kp_3": "Key_Numpad_3", "kp_4": "Key_Numpad_4", "kp_5": "Key_Numpad_5",
    "kp_6": "Key_Numpad_6", "kp_7": "Key_Numpad_7", "kp_8": "Key_Numpad_8",
    "kp_9": "Key_Numpad_9", "kp_add": "Key_Numpad_Add", "kp_subtract": "Key_Numpad_Subtract",
    "kp_multiply": "Key_Numpad_Multiply", "kp_divide": "Key_Numpad_Divide",
    "kp_decimal": "Key_Numpad_Decimal", "kp_enter": "Key_Numpad_Enter",
}

_VK_NUMPAD_VERS_ED = {
    96: "Key_Numpad_0", 97: "Key_Numpad_1", 98: "Key_Numpad_2", 99: "Key_Numpad_3",
    100: "Key_Numpad_4", 101: "Key_Numpad_5", 102: "Key_Numpad_6", 103: "Key_Numpad_7",
    104: "Key_Numpad_8", 105: "Key_Numpad_9", 106: "Key_Numpad_Multiply",
    107: "Key_Numpad_Add", 109: "Key_Numpad_Subtract", 110: "Key_Numpad_Decimal",
    111: "Key_Numpad_Divide",
}

_MODS_KEYSYM_IGNORES = {
    "control_l", "control_r", "shift_l", "shift_r", "alt_l", "alt_r",
    "super_l", "super_r", "win_l", "win_r", "caps_lock", "num_lock", "scroll_lock",
}


def _lire_modificateurs_windows() -> list[str] | None:
    """Lit l'état physique réel de Ctrl / Maj / Alt via Win32 GetAsyncKeyState.

    Évite les faux positifs de Tkinter sous Windows (où le bit 0x0008 correspond
    à Verr. Num / Mod1 et non à Alt). Retourne None hors Windows.
    """
    if os.name != "nt":
        return None
    try:
        u32 = ctypes.windll.user32
        def _down(vk: int) -> bool:
            return bool(u32.GetAsyncKeyState(vk) & 0x8000)

        l_ctrl = _down(0xA2)   # VK_LCONTROL
        r_ctrl = _down(0xA3)   # VK_RCONTROL
        l_shift = _down(0xA0)  # VK_LSHIFT
        r_shift = _down(0xA1)  # VK_RSHIFT
        l_alt = _down(0xA4)    # VK_LMENU
        r_alt = _down(0xA5)    # VK_RMENU (AltGr sur clavier FR synthétise LControl+RMenu)

        mods: list[str] = []
        if r_alt and not l_alt:
            # AltGr : ne pas ajouter le LControl fantôme synthétisé par Windows
            if r_ctrl:
                mods.append("Key_RightControl")
            if l_shift or r_shift:
                mods.append("Key_LeftShift")
            mods.append("Key_RightAlt")
            return mods

        if l_ctrl:
            mods.append("Key_LeftControl")
        elif r_ctrl:
            mods.append("Key_RightControl")
        if l_shift:
            mods.append("Key_LeftShift")
        elif r_shift:
            mods.append("Key_RightShift")
        if l_alt:
            mods.append("Key_LeftAlt")
        return mods
    except Exception:
        return None


def tk_event_vers_combo_ed(
    keysym: str,
    keycode: int = 0,
    state: int = 0,
    utiliser_etat_windows: bool = True,
) -> tuple[str, list[str]] | None:
    """Convertit un événement KeyPress Tkinter en (key_ed, [mods_ed]) pour Elite Dangerous.

    Retourne None si l'utilisateur n'a appuyé que sur un modificateur seul (Ctrl/Shift/Alt).
    """
    ks = str(keysym or "").strip()
    ks_low = ks.lower()
    if not ks_low or ks_low in _MODS_KEYSYM_IGNORES or ks_low == "escape":
        return None

    # 1. Modificateurs : priorité à l'état physique Win32 (immunisé contre le bit Verr.Num 0x0008 de Tk)
    mods_win = _lire_modificateurs_windows() if utiliser_etat_windows else None
    if mods_win is not None:
        mods = mods_win
    else:
        mods = []
        if state & 0x0004:
            mods.append("Key_LeftControl")
        if state & 0x0001:
            mods.append("Key_LeftShift")
        if state & 0x20000:
            mods.append("Key_LeftAlt")

    # 2. Pavé numérique prioritaire par keycode Windows (96..111)
    if keycode in _VK_NUMPAD_VERS_ED:
        return (_VK_NUMPAD_VERS_ED[keycode], mods)

    # 3. Touches de fonction F1..F24
    if re.match(r"^f([1-9]|1[0-9]|2[0-4])$", ks_low):
        return (f"Key_{ks_low.upper()}", mods)

    # 4. Lettres A..Z (ou via VK 65..90 si Ctrl+A renvoie un caractère de contrôle)
    if len(ks) == 1 and "a" <= ks_low <= "z":
        return (f"Key_{ks_low.upper()}", mods)
    if 65 <= keycode <= 90:
        return (f"Key_{chr(keycode)}", mods)

    # 5. Rangée numérique AZERTY (VK 48..57 même quand Shift est enfoncé)
    _vk_rangee_fr = {
        49: "Key_Ampersand", 50: "Key_é", 51: "Key_DoubleQuote", 52: "Key_Apostrophe",
        53: "Key_LeftParenthesis", 54: "Key_Minus", 55: "Key_è", 56: "Key_Underline",
        57: "Key_ç", 48: "Key_à",
    }
    if keycode in _vk_rangee_fr:
        return (_vk_rangee_fr[keycode], mods)

    # 6. Symboles et navigation
    if ks_low in _TK_KEYSYM_VERS_ED:
        return (_TK_KEYSYM_VERS_ED[ks_low], mods)

    # Fallback par VK Windows AZERTY (utile si Ctrl+ù / Ctrl+^ renvoie keysym='??')
    _vk_oem_fr = {
        192: "Key_ù", 221: "Key_LeftBracket", 186: "Key_RightBracket",
        220: "Key_BackSlash", 223: "Key_Slash", 191: "Key_Period",
        190: "Key_SemiColon", 188: "Key_Comma", 219: "Key_RightParenthesis",
        187: "Key_Equals", 222: "Key_Grave", 226: "Key_NonUsBackslash",
    }
    if keycode in _vk_oem_fr:
        return (_vk_oem_fr[keycode], mods)

    return None


def trouver_dossier_bindings_ed() -> Path:
    """Localise le dossier officiel des bindings Elite Dangerous."""
    candidat = Path(os.path.expandvars(r"%LOCALAPPDATA%\Frontier Developments\Elite Dangerous\Options\Bindings"))
    if candidat.exists():
        return candidat
    alt = Path(os.path.expandvars(r"%APPDATA%\Frontier Developments\Elite Dangerous\Options\Bindings"))
    return alt if alt.exists() else candidat


def elite_est_en_cours() -> bool:
    """Vérifie sans droits admin si EliteDangerous64.exe est actuellement lancé."""
    try:
        res = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq EliteDangerous64.exe", "/NH"],
            capture_output=True, text=False, timeout=2,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        return b"elitedangerous64.exe" in (res.stdout or b"").lower()
    except Exception:
        return False


def est_binds_gere_ia_elite(chemin: Path) -> bool:
    """Détermine si un fichier .binds est déjà un profil géré par IA_Elite.

    Résiste au renommage manuel par le joueur grâce au marqueur XML exact
    <!-- IA_Elite_Managed="v19" -->, en plus du suffixe _IA_Elite.
    """
    if not chemin or not chemin.is_file():
        return False
    nom_low = chemin.name.lower()
    if "_ia_elite" in nom_low:
        return True
    try:
        contenu = chemin.read_text(encoding="utf-8", errors="ignore")
        if "<!-- IA_Elite_Managed=" in contenu[:500]:
            return True
        m = re.search(r'PresetName="([^"]+)"', contenu[:600])
        if m:
            pname = m.group(1).lower()
            if "_ia_elite" in pname:
                return True
    except Exception:
        pass
    return False


def _sauvegarder_backup_binds(chemin_dest: Path, max_backups: int = 10) -> Path | None:
    """Crée un backup horodaté à la milliseconde et ne conserve que les `max_backups` plus récents."""
    if not chemin_dest.exists():
        return None
    horo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    backup_path = chemin_dest.with_name(f"{chemin_dest.name}.{horo}.bak")
    shutil.copy2(chemin_dest, backup_path)
    try:
        anciens = sorted(
            chemin_dest.parent.glob(f"{chemin_dest.name}.*.bak"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for vieux in anciens[max_backups:]:
            try:
                vieux.unlink()
            except Exception:
                pass
    except Exception:
        pass
    return backup_path


def _ecrire_binds_atomique(chemin_dest: Path, contenu_final: str) -> None:
    """Écrit un fichier .binds de façon atomique (.tmp + fsync + os.replace) avec nettoyage sur erreur."""
    tmp = chemin_dest.with_suffix(".binds.tmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenu_final)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(tmp, chemin_dest)
    except Exception:
        try:
            if tmp.exists():
                tmp.unlink()
        except Exception:
            pass
        raise


def deduire_section_preset_tag(tag: str, catalogue: dict | None = None) -> str:
    """Détermine à quelle ligne de StartPreset.4.start (general/ship/srv/onfoot) appartient une balise."""
    if catalogue and tag in catalogue:
        return catalogue[tag].get("section_preset", "ship")
    t = str(tag or "")
    if t.startswith("Humanoid") or t.endswith("_Humanoid"):
        return "onfoot"
    if any(k in t for k in ("Buggy", "SRV", "DriveAssist", "AutoBreak", "RecallDismissShip", "SteerLeft", "SteerRight", "VerticalThrusters")):
        return "srv"
    if any(k in t for k in (
        "UI_", "CycleNextPanel", "CyclePreviousPanel", "CycleNextPage", "CyclePreviousPage",
        "HeadLook", "Cam", "GalaxyMapHome", "FreeCam", "ToggleFreeCam", "QuitCamera", "VanityCamera",
        "GalnetAudio", "ExplorationFSS", "ExplorationSAA", "SAAThirdPerson", "Store", "HMDReset",
        "Pause", "FriendsMenu", "MicrophoneMute", "CommanderCreator"
    )) and t != "ExplorationFSSEnter":
        return "general"
    return "ship"


# ==============================================================================
# CHARGEMENT CATALOGUE & ACTIONS
# ==============================================================================
def charger_catalogue_ed(chemin: Path | None = None) -> dict[str, dict]:
    """Charge le catalogue de référence Elite Dangerous 4.2 (catalogue_ed.json)."""
    p = chemin or _FICHIER_CATALOGUE_ED
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("tags", {}) if isinstance(data, dict) else {}
    except Exception as e:
        print(f"[BindsManager] Erreur lecture catalogue_ed.json : {e}")
        return {}


def charger_actions_ed(chemin: Path | None = None) -> list[dict]:
    """Charge la liste des actions vocales configurées (actions_ed.json, dual-mode)."""
    p = chemin or _FICHIER_ACTIONS_ED
    if not p.is_file() and chemin is None:
        fallback = BASE_DIR / "data" / "actions_ed.json"
        if fallback.is_file():
            p = fallback
    if not p.is_file():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("actions", []) if isinstance(data, dict) else []
    except Exception as e:
        print(f"[BindsManager] Erreur lecture actions_ed.json : {e}")
        return []


def sauvegarder_actions_ed(actions: list[dict], chemin: Path | None = None) -> Path:
    """Sauvegarde atomiquement actions_ed.json avec backup .bak."""
    p = chemin or _FICHIER_ACTIONS_ED
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        shutil.copy2(p, p.with_suffix(".json.bak"))
    tmp = p.with_suffix(".json.tmp")
    payload = {"version": "19.0", "actions": actions}
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, p)
    return p


# ==============================================================================
# DEVICE MAPPINGS (DeviceMappings.xml <-> VID/PID USB)
# ==============================================================================
# Table de secours minimale si DeviceMappings.xml n'est pas trouvé
_FALLBACK_DEVICE_VID_PID = {
    "T16000M": [("044F", "B10A")],
    "T16000MTHROTTLE": [("044F", "B687")],
    "ThrustMasterWarthogJoystick": [("044F", "0402")],
    "ThrustMasterWarthogThrottle": [("044F", "0404")],
    "ThrustMasterTFlightHOTASX": [("044F", "B108")],
    "SaitekX52": [("06A3", "075C"), ("06A3", "0255")],
    "SaitekX52Pro": [("06A3", "0762")],
    "SaitekX56Joystick": [("0738", "2221")],
    "SaitekX56Throttle": [("0738", "A221")],
}


def charger_device_mappings(dossier_bindings: Path | None = None) -> tuple[dict[str, list[tuple[str, str]]], dict[tuple[str, str], str]]:
    """Lit DeviceMappings.xml et renvoie (nom_ed -> [(VID, PID)], (VID, PID) -> nom_ed)."""
    nom_vers_vp: dict[str, list[tuple[str, str]]] = {
        k: list(v) for k, v in _FALLBACK_DEVICE_VID_PID.items()
    }
    vp_vers_nom: dict[tuple[str, str], str] = {}
    for nom, liste in nom_vers_vp.items():
        for vp in liste:
            vp_vers_nom[vp] = nom

    dossier = dossier_bindings or trouver_dossier_bindings_ed()
    dm_path = dossier / "DeviceMappings.xml"
    if dm_path.is_file():
        try:
            root = ET.parse(dm_path).getroot()
            for dev_el in root:
                nom = dev_el.tag
                paires = []
                vid = (dev_el.findtext("VID") or "").strip().upper().zfill(4)
                pid = (dev_el.findtext("PID") or "").strip().upper().zfill(4)
                if vid != "0000" and pid != "0000" and len(vid) == 4 and len(pid) == 4:
                    paires.append((vid, pid))
                for alt in dev_el.findall("Alternative"):
                    av = (alt.findtext("VID") or "").strip().upper().zfill(4)
                    ap = (alt.findtext("PID") or "").strip().upper().zfill(4)
                    if av != "0000" and ap != "0000" and len(av) == 4 and len(ap) == 4:
                        paires.append((av, ap))
                if paires:
                    nom_vers_vp.setdefault(nom, [])
                    for vp in paires:
                        if vp not in nom_vers_vp[nom]:
                            nom_vers_vp[nom].append(vp)
                        vp_vers_nom[vp] = nom
        except Exception as e:
            print(f"[BindsManager] Lecture partielle DeviceMappings.xml : {e}")

    return nom_vers_vp, vp_vers_nom


def identifiant_device_ed_depuis_vid_pid(vid: int | str, pid: int | str, vp_vers_nom: dict | None = None) -> list[str]:
    """Retourne les noms 'Device' possibles dans un .binds pour un couple VID/PID USB.

    Ex: (0x044F, 0xB10A) -> ['T16000M', '044FB10A'].
    """
    v_hex = f"{vid:04X}" if isinstance(vid, int) else str(vid).strip().upper().zfill(4)
    p_hex = f"{pid:04X}" if isinstance(pid, int) else str(pid).strip().upper().zfill(4)
    candidats = []
    if vp_vers_nom and (v_hex, p_hex) in vp_vers_nom:
        candidats.append(vp_vers_nom[(v_hex, p_hex)])
    hex_id = f"{v_hex}{p_hex}"
    if hex_id not in candidats:
        candidats.append(hex_id)
    return candidats


# ==============================================================================
# GESTIONNAIRE PRINCIPAL MULTI-PRESETS
# ==============================================================================
class BindsManager:
    """Charge, interroge, vérifie et met à jour les 1 à 4 fichiers .binds actifs d'Elite."""

    def __init__(
        self,
        dossier_bindings: Path | None = None,
        chemin_catalogue: Path | None = None,
        fichiers_override: dict[str, Path] | None = None,
    ):
        self.dossier_bindings = Path(dossier_bindings) if dossier_bindings else trouver_dossier_bindings_ed()
        self.catalogue = charger_catalogue_ed(chemin_catalogue)
        self.nom_vers_vp, self.vp_vers_nom = charger_device_mappings(self.dossier_bindings)

        # Mapping section_preset ('general'|'ship'|'srv'|'onfoot') -> Path du .binds actif
        self.fichiers_par_section: dict[str, Path | None] = {s: None for s in SECTIONS_PRESET}
        self.noms_presets_par_section: dict[str, str] = {s: "" for s in SECTIONS_PRESET}
        self.fichiers_override = fichiers_override

        # Index complet des balises chargées depuis les fichiers actifs
        self.bindings: dict[str, BindingEntry] = {}
        # Index clavier par fichier puis global pour détection collisions
        self._arbres_xml: dict[Path, ET.ElementTree] = {}
        self._mtimes: dict[Path, float] = {}

        self.recharger()

    # ------------------------------------------------------------------
    # Résolution de StartPreset.4.start (4 domaines indépendants)
    # ------------------------------------------------------------------
    def _resoudre_fichier_preset(self, nom_preset: str) -> Path | None:
        """Trouve le fichier .binds correspondant à un nom de preset dans le dossier Bindings."""
        if not nom_preset or not self.dossier_bindings.exists():
            return None
        candidats = []
        for f in self.dossier_bindings.glob("*.binds"):
            if ".backup" in f.name.lower() or ".bak" in f.name.lower():
                continue
            # Match par nom de fichier (<Preset>.4.2.binds ou <Preset>.binds)
            stem_base = re.sub(r"\.\d+\.\d+$", "", f.stem)
            if stem_base == nom_preset or f.stem == nom_preset:
                candidats.append(f)
                continue
            # Sinon vérifier l'attribut PresetName en en-tête (cas d'un fichier renommé)
            try:
                head = f.read_text(encoding="utf-8", errors="ignore")[:400]
                m = re.search(r'PresetName="([^"]+)"', head)
                if m and m.group(1) == nom_preset:
                    candidats.append(f)
            except Exception:
                pass
        if not candidats:
            return None
        # Prioriser la version la plus haute (4.2 > 4.1 > 4.0) puis mtime le plus récent
        def _cle_tri(p: Path):
            m = re.search(r"\.(\d+)\.(\d+)\.binds$", p.name)
            ver = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
            return (ver, p.stat().st_mtime)

        candidats.sort(key=_cle_tri, reverse=True)
        return candidats[0]

    def lire_start_preset(self) -> dict[str, str]:
        """Lit StartPreset.4.start (4 lignes : general, ship, srv, onfoot)."""
        res = {s: "" for s in SECTIONS_PRESET}
        for nom in ("StartPreset.4.start", "StartPreset.start"):
            p = self.dossier_bindings / nom
            if p.is_file():
                try:
                    lignes = [l.strip() for l in p.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
                    if len(lignes) == 1:
                        for s in SECTIONS_PRESET:
                            res[s] = lignes[0]
                    else:
                        for idx, sec in enumerate(SECTIONS_PRESET):
                            if idx < len(lignes):
                                res[sec] = lignes[idx]
                    return res
                except Exception:
                    pass
        return res

    @staticmethod
    def _parser_slot(el: ET.Element | None) -> InputSlot:
        if el is None:
            return InputSlot()
        dev = el.attrib.get("Device", "{NoDevice}")
        key_raw = el.attrib.get("Key", "")
        key_norm = normaliser_key_ed(key_raw) if dev == "Keyboard" else key_raw
        mods = []
        for m in el.findall("Modifier"):
            md = m.attrib.get("Device", "")
            mk_raw = m.attrib.get("Key", "")
            mk = normaliser_key_ed(mk_raw) if md == "Keyboard" else mk_raw
            if md and mk:
                mods.append((md, mk))
        return InputSlot(device=dev, key=key_norm, key_raw=key_raw, modifiers=mods)

    def recharger(self) -> None:
        """Recharge tous les .binds actifs (1 à 4 fichiers selon StartPreset.4.start)."""
        self.bindings.clear()
        self._arbres_xml.clear()
        self._mtimes.clear()

        if self.fichiers_override:
            for sec in SECTIONS_PRESET:
                p = self.fichiers_override.get(sec)
                self.fichiers_par_section[sec] = Path(p) if p else None
                self.noms_presets_par_section[sec] = Path(p).stem if p else ""
        else:
            noms = self.lire_start_preset()
            self.noms_presets_par_section = noms
            for sec in SECTIONS_PRESET:
                self.fichiers_par_section[sec] = self._resoudre_fichier_preset(noms.get(sec, ""))

        # Parse chaque fichier distinct une seule fois
        arbres_par_path: dict[Path, ET.Element] = {}
        for sec, chemin in self.fichiers_par_section.items():
            if not chemin or not chemin.is_file():
                continue
            p_res = chemin.resolve()
            if p_res not in arbres_par_path:
                try:
                    tree = ET.parse(p_res)
                    self._arbres_xml[p_res] = tree
                    self._mtimes[p_res] = p_res.stat().st_mtime
                    arbres_par_path[p_res] = tree.getroot()
                except Exception as e:
                    print(f"[BindsManager] Impossible de parser {p_res.name} : {e}")

        # Pour chaque section active, extrait les balises qui relèvent de cette section
        for sec in SECTIONS_PRESET:
            chemin = self.fichiers_par_section.get(sec)
            if not chemin or not chemin.is_file():
                continue
            p_res = chemin.resolve()
            root = arbres_par_path.get(p_res)
            if root is None:
                continue

            for el in root:
                pr_el = el.find("Primary")
                sc_el = el.find("Secondary")
                if pr_el is None and sc_el is None:
                    continue
                sec_tag = deduire_section_preset_tag(el.tag, self.catalogue)
                if sec_tag != sec:
                    continue

                tog_el = el.find("ToggleOn")
                tog_val = None
                if tog_el is not None:
                    v = tog_el.attrib.get("Value", "")
                    if v in ("0", "1"):
                        tog_val = (v == "1")

                self.bindings[el.tag] = BindingEntry(
                    tag=el.tag,
                    section_preset=sec,
                    domaine=SECTION_VERS_DOMAINE[sec],
                    fichier_source=p_res,
                    primary=self._parser_slot(pr_el),
                    secondary=self._parser_slot(sc_el),
                    toggle_on=tog_val,
                )

    def verifier_rechargement_auto(self) -> bool:
        """Recharge automatiquement si un fichier .binds actif a été modifié sur disque."""
        for p, old_mtime in list(self._mtimes.items()):
            try:
                if p.exists() and p.stat().st_mtime != old_mtime:
                    self.recharger()
                    return True
            except Exception:
                pass
        return False

    # ------------------------------------------------------------------
    # Interrogation des bindings
    # ------------------------------------------------------------------
    def obtenir_entry(self, tag: str) -> BindingEntry | None:
        return self.bindings.get(tag)

    def est_en_mode_hold(self, tag: str) -> bool:
        """Retourne True si la balise XML est configurée en maintien (ToggleOn='0') dans le .binds actif."""
        entry = self.bindings.get(tag)
        return bool(entry is not None and entry.toggle_on is False)

    def lister_tags_en_mode_hold(self) -> list[str]:
        """Liste toutes les balises configurées en mode Hold (ToggleOn='0') dans les .binds actifs."""
        return sorted(t for t, e in self.bindings.items() if e.toggle_on is False)

    def obtenir_touche_clavier(self, tag: str) -> tuple[str, list[str], str] | None:
        """Retourne (key_norm, [mods_norm], slot_name) pour exécuter un tag au clavier.

        Priorité : <Secondary> clavier, sinon <Primary> clavier (support natif joueurs clavier/souris).
        """
        entry = self.bindings.get(tag)
        if not entry:
            return None
        for slot_name, slot in (("Secondary", entry.secondary), ("Primary", entry.primary)):
            if slot.est_clavier:
                mods = [k for d, k in slot.modifiers if d == "Keyboard" and k]
                return (slot.key, mods, slot_name)
        return None

    def resume_presets_actifs(self) -> list[dict]:
        """Résumé lisible des 1 à 4 fichiers .binds actifs (pour l'UI)."""
        groupes: dict[Path, dict] = {}
        for sec in SECTIONS_PRESET:
            p = self.fichiers_par_section.get(sec)
            if not p:
                continue
            p_res = p.resolve()
            if p_res not in groupes:
                groupes[p_res] = {
                    "chemin": p_res,
                    "nom_fichier": p_res.name,
                    "preset_name": self.noms_presets_par_section.get(sec, p_res.stem),
                    "gere_ia_elite": est_binds_gere_ia_elite(p_res),
                    "sections": [],
                    "domaines": [],
                }
            groupes[p_res]["sections"].append(sec)
            groupes[p_res]["domaines"].append(SECTION_VERS_DOMAINE[sec])
        return list(groupes.values())

    # ------------------------------------------------------------------
    # Détection des conflits clavier par domaine (Primary + Secondary)
    # ------------------------------------------------------------------
    def indexer_clavier(self, modifications_virtuelles: dict[str, tuple[str, list[str]] | None] | None = None) -> dict[tuple[str, tuple[str, ...]], list[tuple[str, str, str]]]:
        """Indexe toutes les combinaisons clavier (key, mods) -> [(tag, slot, domaine)]."""
        mods_virt = modifications_virtuelles or {}
        index: dict[tuple[str, tuple[str, ...]], list[tuple[str, str, str]]] = {}

        for tag, entry in self.bindings.items():
            # Primary (jamais modifié par IA_Elite)
            pk = entry.primary.cle_clavier()
            if pk:
                index.setdefault(pk, []).append((tag, "Primary", entry.domaine))

            # Secondary (tient compte des éventuelles modifications en attente)
            if tag in mods_virt:
                val = mods_virt[tag]
                if val is not None:
                    k_v, m_v = val
                    cle_v = (normaliser_key_ed(k_v), tuple(sorted(normaliser_key_ed(x) for x in m_v)))
                    index.setdefault(cle_v, []).append((tag, "Secondary", entry.domaine))
            else:
                sk = entry.secondary.cle_clavier()
                if sk:
                    index.setdefault(sk, []).append((tag, "Secondary", entry.domaine))

        return index

    SOUS_MODES_EXCLUSIFS = frozenset({
        "ui", "roue", "camera", "camera_suite", "freecam", "construction",
        "acs", "dss", "cartes_ui", "headlook", "landing", "multicrew",
        "srv_turret", "holome", "cqc",
    })

    @classmethod
    def _contextes_en_conflit(cls, ctx1: str, dom1: str, ctx2: str, dom2: str) -> bool:
        """Détermine si deux commandes peuvent réellement entrer en conflit en jeu.

        Les sous-modes modaux exclusifs (ACS, DSS, Caméra libre, UI, roues, cartes)
        ne peuvent entrer en conflit qu'avec des commandes du même sous-mode.
        """
        if ctx1 in cls.SOUS_MODES_EXCLUSIFS or ctx2 in cls.SOUS_MODES_EXCLUSIFS:
            return ctx1 == ctx2
        return dom1 == dom2 or dom1 == "General" or dom2 == "General"

    def verifier_conflit_clavier(
        self,
        tag_cible: str,
        key: str,
        modifiers: list[str] | None = None,
        modifications_virtuelles: dict[str, tuple[str, list[str]] | None] | None = None,
    ) -> list[dict]:
        """Vérifie si (key, modifiers) crée un vrai conflit avec Primary ou Secondary (hors sous-modes exclusifs)."""
        k_norm = normaliser_key_ed(key)
        m_norm = tuple(sorted(normaliser_key_ed(m) for m in (modifiers or []) if m))
        sec_cible = deduire_section_preset_tag(tag_cible, self.catalogue)
        dom_cible = SECTION_VERS_DOMAINE[sec_cible]
        ctx_cible = self._sous_mode_tag(tag_cible, self.catalogue.get(tag_cible, {}), dom_cible)

        index = self.indexer_clavier(modifications_virtuelles)
        conflits = []
        for autre_tag, slot, autre_dom in index.get((k_norm, m_norm), []):
            if autre_tag == tag_cible:
                continue
            meta_a = self.catalogue.get(autre_tag, {})
            ctx_a = self._sous_mode_tag(autre_tag, meta_a, autre_dom)
            if self._contextes_en_conflit(ctx_cible, dom_cible, ctx_a, autre_dom):
                nom_autre = meta_a.get("nom_fr", autre_tag)
                conflits.append({
                    "tag": autre_tag,
                    "nom_fr": nom_autre,
                    "slot": slot,
                    "domaine": autre_dom,
                })
        return conflits

    @staticmethod
    def _cle_slot_complet(slot: InputSlot | None) -> tuple[str, str, tuple[tuple[str, str], ...]] | None:
        """Retourne une clé canonique comparable pour n'importe quel slot (HOTAS, Clavier, combo)."""
        if slot is None or slot.est_vide:
            return None
        dev = slot.device.upper()
        key = normaliser_key_ed(slot.key) if slot.est_clavier else slot.key
        mods = tuple(sorted(
            (md.upper(), normaliser_key_ed(mk) if md == "Keyboard" else mk)
            for md, mk in slot.modifiers if md and mk
        ))
        return (dev, key, mods)

    @staticmethod
    def _sous_mode_tag(tag: str, meta: dict, domaine_defaut: str = "Vaisseau") -> str:
        """Regroupe les sous-modes exclusifs d'Elite (UI, Roues, ACS, DSS, Caméra, HeadLook, Landing, MultiCrew, Holo-Me, Tourelle VRS)."""
        t = str(tag or "")
        cat = str(meta.get("categorie", ""))
        if t.startswith("UI_") or t in ("CycleNextPanel", "CyclePreviousPanel", "CycleNextPage", "CyclePreviousPage"):
            return "ui"
        if "_XLeft" in t or "_XRight" in t or "_YUp" in t or "_YDown" in t or "WheelButton_" in t:
            return "roue"
        if t.endswith("_Landing"):
            return "landing"
        if t.startswith("HeadLook"):
            return "headlook"
        if t.startswith("CommanderCreator"):
            return "holome"
        if t.startswith("MultiCrew"):
            return "multicrew"
        if t.startswith("BuggyTurret"):
            return "srv_turret"
        if t == "ShowPGScoreSummaryInput":
            return "cqc"
        if "PlacementCam" in t or "Construction" in t or t.startswith("RotateSettlement"):
            return "construction"
        if t == "ExplorationFSSEnter":
            return meta.get("domaine", "Vaisseau")
        if "ACS" in cat or "DSS" in cat or t.startswith("ExplorationFSS") or t.startswith("ExplorationSAA") or t.startswith("SAAThirdPerson"):
            if "SAA" in t or "DSS" in meta.get("nom_fr", ""):
                return "dss"
            return "acs"
        if (
            "FreeCam" in t
            or t in (
                "ToggleRotationLock",
                "ToggleAdvanceMode",
                "FixCameraRelativeToggle",
                "FixCameraWorldToggle",
                "FStopDec",
                "FStopInc",
                "FocusDistanceInc",
                "FocusDistanceDec",
            )
        ):
            return "freecam"
        if not t.startswith("PhotoCameraToggle") and (
            cat == "Caméra" or any(k in t for k in ("Camera", "VanityCamera", "PhotoCamera"))
        ):
            return "camera_suite"
        if "GalNet" in cat or t.startswith("GalnetAudio"):
            return "galnet"
        if t.startswith("Store") or t.startswith("GalaxyMap") or t.startswith("SystemMap") or t.startswith("Cam"):
            return "cartes_ui"
        return meta.get("domaine", domaine_defaut)

    def verifier_conflit_primary(
        self,
        tag_cible: str,
        slot: InputSlot | None,
        modifs_primary: dict[str, InputSlot | None] | None = None,
        modifs_secondary: dict[str, tuple[str, list[str]] | None] | None = None,
        seulement_meme_contexte: bool = True,
    ) -> list[dict]:
        """Vérifie en direct si un slot <Primary> (HOTAS 1/2 boutons ou Clavier) est déjà utilisé.

        Par défaut (seulement_meme_contexte=True), ignore les autres sous-modes exclusifs
        (menus UI_*, ACS, DSS, Caméra, roues ouvertes) pour ne remonter que les vrais conflits.
        """
        cle_cible = self._cle_slot_complet(slot)
        if cle_cible is None:
            return []

        m_pri = modifs_primary or {}
        m_sec = modifs_secondary or {}
        sec_cible = deduire_section_preset_tag(tag_cible, self.catalogue)
        dom_cible = SECTION_VERS_DOMAINE[sec_cible]
        meta_cible = self.catalogue.get(tag_cible, {})
        ctx_cible = self._sous_mode_tag(tag_cible, meta_cible, dom_cible)

        conflits: list[dict] = []
        # 1. Comparer contre tous les <Primary> connus
        tous_tags = set(self.bindings.keys()) | set(m_pri.keys())
        for autre_tag in sorted(tous_tags):
            if autre_tag == tag_cible:
                continue
            entry = self.bindings.get(autre_tag)
            autre_dom = entry.domaine if entry else SECTION_VERS_DOMAINE[deduire_section_preset_tag(autre_tag, self.catalogue)]
            if not (autre_dom == dom_cible or autre_dom == "General" or dom_cible == "General"):
                continue

            slot_autre = m_pri[autre_tag] if autre_tag in m_pri else (entry.primary if entry else None)
            if self._cle_slot_complet(slot_autre) == cle_cible:
                meta_a = self.catalogue.get(autre_tag, {})
                ctx_a = self._sous_mode_tag(autre_tag, meta_a, autre_dom)
                meme_ctx = self._contextes_en_conflit(ctx_cible, dom_cible, ctx_a, autre_dom)
                if seulement_meme_contexte and not meme_ctx:
                    continue
                conflits.append({
                    "tag": autre_tag,
                    "nom_fr": meta_a.get("nom_fr", autre_tag),
                    "categorie": meta_a.get("categorie", ""),
                    "slot": "Primary",
                    "domaine": autre_dom,
                    "meme_contexte": meme_ctx,
                })

        # 2. Si le slot est clavier, vérifier aussi contre les <Secondary> clavier du domaine
        if slot is not None and slot.est_clavier:
            mods_k = [mk for md, mk in slot.modifiers if md == "Keyboard" and mk]
            for c in self.verifier_conflit_clavier(tag_cible, slot.key, mods_k, m_sec):
                if c["slot"] == "Secondary":
                    meta_a = self.catalogue.get(c["tag"], {})
                    ctx_a = self._sous_mode_tag(c["tag"], meta_a, c["domaine"])
                    meme_ctx = self._contextes_en_conflit(ctx_cible, dom_cible, ctx_a, c["domaine"])
                    if seulement_meme_contexte and not meme_ctx:
                        continue
                    c["categorie"] = meta_a.get("categorie", "")
                    c["meme_contexte"] = meme_ctx
                    conflits.append(c)

        conflits.sort(key=lambda x: (not x["meme_contexte"], x["nom_fr"]))
        return conflits

    def lister_usages_bouton_hotas(
        self,
        device_ed: str,
        key_ed: str,
        device_ids: list[str] | None = None,
    ) -> list[dict]:
        """Retourne toutes les commandes des .binds actifs utilisant (device_ed, key_ed) en Primary ou Modifier."""
        if not device_ed or not key_ed:
            return []
        ids_up = {device_ed.upper()}
        for d in (device_ids or []):
            if d:
                ids_up.add(str(d).upper())

        usages: list[dict] = []
        for tag, entry in sorted(self.bindings.items()):
            pri = entry.primary
            if pri.est_vide or not pri.est_joystick:
                continue
            meta = self.catalogue.get(tag, {})
            nom_fr = meta.get("nom_fr", tag)
            dom = entry.domaine
            if pri.device.upper() in ids_up and pri.key == key_ed:
                # Distinguer bouton direct vs combo (avec modificateur)
                usages.append({
                    "tag": tag,
                    "nom_fr": nom_fr,
                    "domaine": dom,
                    "role": "Primary (combo)" if pri.modifiers else "Primary",
                    "direct": not bool(pri.modifiers),
                })
            elif any(md.upper() in ids_up and mk == key_ed for md, mk in pri.modifiers):
                usages.append({
                    "tag": tag,
                    "nom_fr": nom_fr,
                    "domaine": dom,
                    "role": "Modificateur (SHIFT)",
                    "direct": False,
                })
        return usages

    # ------------------------------------------------------------------
    # Auto-attribution intelligente des <Secondary> selon la convention par mode
    # ------------------------------------------------------------------
    def suggerer_touche_secondary(
        self,
        tag_cible: str,
        modifications_virtuelles: dict[str, tuple[str, list[str]] | None] | None = None,
    ) -> tuple[str, list[str]] | None:
        """Propose automatiquement un raccourci clavier libre dans le domaine du tag (sans jamais utiliser Alt).

        Convention :
        - Vaisseau -> touche simple (puis Maj G +, puis Ctrl G + Maj G +)
        - VRS      -> Maj G + touche (puis Ctrl G + Maj G +)
        - A_pied   -> Ctrl G + touche (puis Ctrl G + Maj G +)
        - General  -> Ctrl G + Maj G + touche (puis Ctrl D +)
        """
        sec = deduire_section_preset_tag(tag_cible, self.catalogue)
        dom = SECTION_VERS_DOMAINE[sec]

        if dom == "Vaisseau":
            strategies = [[], ["Key_LeftShift"], ["Key_LeftControl", "Key_LeftShift"]]
        elif dom == "VRS":
            strategies = [["Key_LeftShift"], ["Key_LeftControl", "Key_LeftShift"]]
        elif dom == "A_pied":
            strategies = [["Key_LeftControl"], ["Key_LeftControl", "Key_LeftShift"]]
        else:
            strategies = [["Key_LeftControl", "Key_LeftShift"], ["Key_RightControl"]]

        for mods in strategies:
            for key in POOL_TOUCHES_AUTO:
                if key in TOUCHES_INTERDITES_AUTO:
                    continue
                if not self.verifier_conflit_clavier(tag_cible, key, mods, modifications_virtuelles):
                    return (key, list(mods))
        return None

    # ------------------------------------------------------------------
    # Écriture sécurisée des <Secondary> dans le(s) bon(s) fichier(s) .binds
    # ------------------------------------------------------------------
    @staticmethod
    def _construire_chemin_copie_ia_elite(chemin_source: Path) -> tuple[Path, str]:
        """Construit '<Nom>_IA_Elite.<ver>.binds' et son PresetName sans écraser l'original."""
        nom_base = chemin_source.stem
        version_ext = ""
        m = re.search(r"\.(\d+\.\d+)$", nom_base)
        if m:
            nom_sans_ver = nom_base[:m.start()]
            version_ext = f".{m.group(1)}"
        else:
            nom_sans_ver = nom_base

        nouveau_preset = f"{nom_sans_ver}_IA_Elite"
        return chemin_source.parent / f"{nouveau_preset}{version_ext}.binds", nouveau_preset

    def appliquer_modifications_secondary(
        self,
        modifications: dict[str, tuple[str, list[str]] | None],
        ecraser_secondary_existant: bool = True,
    ) -> dict:
        """Applique un lot de modifications <Secondary> dans les fichiers .binds concernés.

        Args:
            modifications: {tag_xml: (key_ed, [mods_ed]) ou None pour vider Secondary}
            ecraser_secondary_existant: si False, refuse d'écraser un Secondary déjà occupé.

        Règles absolues :
        - Ne modifie JAMAIS <Primary>.
        - Multi-presets : chaque tag est écrit dans le fichier .binds de sa section.
        - Si le fichier source n'est PAS géré par IA_Elite -> crée un double '<Nom>_IA_Elite.<ver>.binds'
          avec marqueur XML <!-- IA_Elite_Managed="v19" -->, laisse l'original intact.
        - Si le fichier source EST déjà géré par IA_Elite -> sauvegarde .bak horodaté et met à jour en place.
        """
        rapport = {
            "fichiers_modifies": [],
            "appliques": [],
            "conflits": [],
            "ignores": [],
            "elite_en_cours": elite_est_en_cours(),
        }

        # 1. Regrouper les tags par fichier source
        par_fichier: dict[Path, list[tuple[str, tuple[str, list[str]] | None]]] = {}
        for tag, val in modifications.items():
            sec = deduire_section_preset_tag(tag, self.catalogue)
            chemin = self.fichiers_par_section.get(sec)
            if not chemin or not chemin.is_file():
                rapport["ignores"].append({"tag": tag, "motif": f"Aucun fichier .binds actif pour la section '{sec}'"})
                continue
            par_fichier.setdefault(chemin.resolve(), []).append((tag, val))

        # 2. Vérifier les conflits globaux avant écriture
        for chemin_src, items in par_fichier.items():
            try:
                tree = ET.parse(chemin_src)
            except Exception as e_xml:
                rapport["ignores"].append({"tag": chemin_src.name, "motif": f"XML .binds illisible ({type(e_xml).__name__})"})
                continue
            root = tree.getroot()
            elements = {el.tag: el for el in root}
            deja_gere = est_binds_gere_ia_elite(chemin_src)

            if deja_gere:
                chemin_dest = chemin_src
                mode_ecriture = "maj_directe"
            else:
                chemin_dest, nouveau_preset = self._construire_chemin_copie_ia_elite(chemin_src)
                root.attrib["PresetName"] = nouveau_preset
                mode_ecriture = "copie_creee"

            nb_modifs_fichier = 0
            for tag, val in items:
                if val is not None:
                    key_norm = normaliser_key_ed(val[0])
                    mods_norm = [normaliser_key_ed(m) for m in (val[1] or []) if m]
                    if not key_norm or key_norm in ("{NoDevice}", "Key_"):
                        rapport["ignores"].append({"tag": tag, "motif": "Touche principale vide ou invalide"})
                        continue
                    conflits = self.verifier_conflit_clavier(tag, key_norm, mods_norm, modifications)
                    if conflits:
                        rapport["conflits"].append({"tag": tag, "key": key_norm, "mods": mods_norm, "avec": conflits})
                        continue

                action_el = elements.get(tag)
                if action_el is None:
                    if val is None:
                        continue
                    action_el = ET.SubElement(root, tag)
                    ET.SubElement(action_el, "Primary", attrib={"Device": "{NoDevice}", "Key": ""})
                    sec_el = ET.SubElement(action_el, "Secondary", attrib={"Device": "{NoDevice}", "Key": ""})
                    elements[tag] = action_el
                else:
                    sec_el = action_el.find("Secondary")
                    if sec_el is None:
                        sec_el = ET.SubElement(action_el, "Secondary", attrib={"Device": "{NoDevice}", "Key": ""})

                if not ecraser_secondary_existant and val is not None:
                    if sec_el.attrib.get("Device") not in ("{NoDevice}", "", None):
                        rapport["conflits"].append({
                            "tag": tag, "key": val[0], "mods": val[1],
                            "avec": [{"tag": tag, "slot": "Secondary", "nom_fr": "Case Secondary déjà occupée"}]
                        })
                        continue

                # Mise à jour exclusive du slot <Secondary>
                for child_m in list(sec_el):
                    sec_el.remove(child_m)
                if val is None:
                    sec_el.attrib["Device"] = "{NoDevice}"
                    sec_el.attrib["Key"] = ""
                else:
                    key_norm = normaliser_key_ed(val[0])
                    mods_norm = [normaliser_key_ed(m) for m in (val[1] or []) if m]
                    sec_el.attrib["Device"] = "Keyboard"
                    sec_el.attrib["Key"] = key_norm
                    for mk in mods_norm:
                        ET.SubElement(sec_el, "Modifier", attrib={"Device": "Keyboard", "Key": mk})

                nb_modifs_fichier += 1
                rapport["appliques"].append({
                    "tag": tag,
                    "fichier": chemin_dest.name,
                    "key": val[0] if val else "",
                    "mods": val[1] if val else [],
                })

            if nb_modifs_fichier == 0:
                continue

            # Backup avant écriture (millisecondes + rotation max 10)
            backup_path = _sauvegarder_backup_binds(chemin_dest)

            # Sérialisation propre + insertion du marqueur XML discret IA_Elite_Managed
            ET.indent(tree, space="\t", level=0)
            xml_str = ET.tostring(root, encoding="unicode")
            contenu_final = f'<?xml version="1.0" encoding="UTF-8" ?>\n{MARQUEUR_IA_ELITE}\n{xml_str}\n'

            _ecrire_binds_atomique(chemin_dest, contenu_final)

            rapport["fichiers_modifies"].append({
                "source": str(chemin_src),
                "destination": str(chemin_dest),
                "preset_name": root.attrib.get("PresetName", chemin_dest.stem),
                "mode": mode_ecriture,
                "backup": str(backup_path) if backup_path else "",
                "nb_modifs": nb_modifs_fichier,
            })

        # Recharge l'état interne si on a mis à jour en place
        if any(f["mode"] == "maj_directe" for f in rapport["fichiers_modifies"]):
            self.recharger()

        return rapport

    def appliquer_modifications_completes(
        self,
        modifs_secondary: dict[str, tuple[str, list[str]] | None] | None = None,
        modifs_primary: dict[str, InputSlot | None] | None = None,
        modifs_toggle_on: dict[str, bool] | None = None,
    ) -> dict:
        """Applique en une passe sécurisée les modifications <Primary>, <Secondary> et <ToggleOn>.

        Règle de sauvegarde stricte (multi-presets StartPreset.4.start) :
        - Profil non géré IA_Elite -> crée un double '<Nom>_IA_Elite.<ver>.binds' (original intact).
        - Profil déjà géré IA_Elite (détecté même après renommage via marqueur XML) -> .bak horodaté + maj en place.
        """
        m_sec = dict(modifs_secondary or {})
        m_pri = dict(modifs_primary or {})
        m_tog = dict(modifs_toggle_on or {})

        rapport = {
            "fichiers_modifies": [],
            "appliques_secondary": [],
            "appliques_primary": [],
            "appliques_toggle": [],
            "conflits": [],
            "ignores": [],
            "elite_en_cours": elite_est_en_cours(),
        }

        tous_tags = set(m_sec.keys()) | set(m_pri.keys()) | set(m_tog.keys())
        par_fichier: dict[Path, list[str]] = {}
        for tag in sorted(tous_tags):
            sec = deduire_section_preset_tag(tag, self.catalogue)
            chemin = self.fichiers_par_section.get(sec)
            if not chemin or not chemin.is_file():
                rapport["ignores"].append({"tag": tag, "motif": f"Aucun fichier .binds actif pour '{sec}'"})
                continue
            par_fichier.setdefault(chemin.resolve(), []).append(tag)

        for chemin_src, tags_fichier in par_fichier.items():
            try:
                tree = ET.parse(chemin_src)
            except Exception as e_xml:
                rapport["ignores"].append({"tag": chemin_src.name, "motif": f"XML .binds illisible ({type(e_xml).__name__})"})
                continue
            root = tree.getroot()
            elements = {el.tag: el for el in root}
            deja_gere = est_binds_gere_ia_elite(chemin_src)

            if deja_gere:
                chemin_dest = chemin_src
                mode_ecriture = "maj_directe"
            else:
                chemin_dest, nouveau_preset = self._construire_chemin_copie_ia_elite(chemin_src)
                root.attrib["PresetName"] = nouveau_preset
                mode_ecriture = "copie_creee"

            nb_modifs = 0
            for tag in tags_fichier:
                action_el = elements.get(tag)
                if action_el is None:
                    action_el = ET.SubElement(root, tag)
                    ET.SubElement(action_el, "Primary", attrib={"Device": "{NoDevice}", "Key": ""})
                    ET.SubElement(action_el, "Secondary", attrib={"Device": "{NoDevice}", "Key": ""})
                    elements[tag] = action_el

                # 1. Mise à jour <Primary> si modifiée par le CMDR
                if tag in m_pri:
                    slot_p = m_pri[tag]
                    pri_el = action_el.find("Primary")
                    if pri_el is None:
                        pri_el = ET.SubElement(action_el, "Primary", attrib={"Device": "{NoDevice}", "Key": ""})
                    for ch in list(pri_el):
                        pri_el.remove(ch)
                    if slot_p is None or slot_p.est_vide:
                        pri_el.attrib["Device"] = "{NoDevice}"
                        pri_el.attrib["Key"] = ""
                    else:
                        pri_el.attrib["Device"] = slot_p.device
                        pri_el.attrib["Key"] = normaliser_key_ed(slot_p.key) if slot_p.device == "Keyboard" else slot_p.key
                        for md, mk in slot_p.modifiers:
                            mk_out = normaliser_key_ed(mk) if md == "Keyboard" else mk
                            ET.SubElement(pri_el, "Modifier", attrib={"Device": md, "Key": mk_out})
                    nb_modifs += 1
                    rapport["appliques_primary"].append({"tag": tag, "fichier": chemin_dest.name})

                # 2. Mise à jour <Secondary> clavier
                if tag in m_sec:
                    val = m_sec[tag]
                    sec_el = action_el.find("Secondary")
                    if sec_el is None:
                        sec_el = ET.SubElement(action_el, "Secondary", attrib={"Device": "{NoDevice}", "Key": ""})
                    if val is not None:
                        k_norm = normaliser_key_ed(val[0])
                        mods_norm = [normaliser_key_ed(m) for m in (val[1] or []) if m]
                        if not k_norm or k_norm in ("{NoDevice}", "Key_"):
                            rapport["ignores"].append({"tag": tag, "motif": "Touche Secondary invalide"})
                        else:
                            for ch in list(sec_el):
                                sec_el.remove(ch)
                            sec_el.attrib["Device"] = "Keyboard"
                            sec_el.attrib["Key"] = k_norm
                            for mk in mods_norm:
                                ET.SubElement(sec_el, "Modifier", attrib={"Device": "Keyboard", "Key": mk})
                            nb_modifs += 1
                            rapport["appliques_secondary"].append({"tag": tag, "fichier": chemin_dest.name, "key": k_norm, "mods": mods_norm})
                    else:
                        for ch in list(sec_el):
                            sec_el.remove(ch)
                        sec_el.attrib["Device"] = "{NoDevice}"
                        sec_el.attrib["Key"] = ""
                        nb_modifs += 1
                        rapport["appliques_secondary"].append({"tag": tag, "fichier": chemin_dest.name, "key": "", "mods": []})

                # 3. Mise à jour <ToggleOn Value="0|1"/> si modifiée
                if tag in m_tog:
                    tog_el = action_el.find("ToggleOn")
                    val_str = "1" if m_tog[tag] else "0"
                    if tog_el is None:
                        tog_el = ET.SubElement(action_el, "ToggleOn", attrib={"Value": val_str})
                    else:
                        tog_el.attrib["Value"] = val_str
                    nb_modifs += 1
                    rapport["appliques_toggle"].append({"tag": tag, "toggle_on": bool(m_tog[tag])})

            if nb_modifs == 0:
                continue

            backup_path = _sauvegarder_backup_binds(chemin_dest)

            ET.indent(tree, space="\t", level=0)
            xml_str = ET.tostring(root, encoding="unicode")
            contenu_final = f'<?xml version="1.0" encoding="UTF-8" ?>\n{MARQUEUR_IA_ELITE}\n{xml_str}\n'

            _ecrire_binds_atomique(chemin_dest, contenu_final)

            rapport["fichiers_modifies"].append({
                "source": str(chemin_src),
                "destination": str(chemin_dest),
                "preset_name": root.attrib.get("PresetName", chemin_dest.stem),
                "mode": mode_ecriture,
                "backup": str(backup_path) if backup_path else "",
                "nb_modifs": nb_modifs,
            })

        if any(f["mode"] == "maj_directe" for f in rapport["fichiers_modifies"]):
            self.recharger()

        return rapport


# ==============================================================================
# ANALYSE DES CONFLITS ET PROXIMITÉS D'ORDRES VOCAUX
# ==============================================================================
def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cout = 0 if ca == cb else 1
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cout))
        prev = curr
    return prev[-1]


def _est_serie_numerotee(n1: str, n2: str) -> bool:
    """Retourne True si deux ordres ne diffèrent que par des nombres (ex: 'coequipier 1/2', 'vitesse 25/50 pour cent')."""
    if not (re.search(r"\d", n1) and re.search(r"\d", n2)):
        return False
    squelette1 = re.sub(r"\d+", "#", n1)
    squelette2 = re.sub(r"\d+", "#", n2)
    return squelette1 == squelette2 and n1 != n2


def _domaines_action(action: dict) -> set[str]:
    doms = set((action.get("tags") or {}).keys())
    return doms if doms else {"General"}


def _domaines_en_collision(doms1: set[str], doms2: set[str]) -> set[str]:
    """Retourne les domaines où deux actions peuvent entrer en collision vocale.

    Deux modes exclusifs (Vaisseau vs VRS vs A_pied) ne se gênent pas ;
    General est actif partout donc entre en collision avec tous les domaines.
    """
    if "General" in doms1 or "General" in doms2:
        return (doms1 | doms2)
    return doms1 & doms2


def analyser_conflits_ordres(actions: list[dict], catalogue: dict | None = None) -> list[dict]:
    """Détecte doublons, collisions avec mots réservés Oscar et ordres trop proches AU SEIN D'UN MÊME MODE (+ Général).

    Ignore les séries numérotées ('Coéquipier 1' vs 'Coéquipier 2') et les paires
    pointant volontairement vers la même commande Elite.
    """
    alertes: list[dict] = []
    actifs = [a for a in actions if a.get("actif", True) and str(a.get("ordre", "")).strip()]

    # Indexer par (norm, domaine) pour ne signaler les doublons que dans un domaine commun
    entries: list[tuple[str, dict, set[str], set[str]]] = []
    for a in actifs:
        ordre = str(a.get("ordre", "")).strip()
        norm = normaliser_texte_simple(ordre)
        doms = _domaines_action(a)
        tags = set((a.get("tags") or {}).values())

        # 1. Collision avec mots réservés Oscar
        if norm in MOTS_RESERVES_OSCAR or any(norm.startswith(m + " ") for m in ("oscar", "regarde")):
            alertes.append({
                "niveau": "avertissement",
                "type": "mot_reserve",
                "ordre_1": ordre,
                "ordre_2": "",
                "tags_1": sorted(tags),
                "tags_2": [],
                "domaines": sorted(doms),
                "message": f"L'ordre '{ordre}' risque d'entrer en conflit avec une commande système d'Oscar.",
            })

        entries.append((norm, a, doms, tags))

    # 2. Doublons exacts et proximités fortes par domaine (+ Général)
    for i in range(len(entries)):
        n1, a1, doms1, tags1 = entries[i]
        for j in range(i + 1, len(entries)):
            n2, a2, doms2, tags2 = entries[j]
            communs = _domaines_en_collision(doms1, doms2)
            if not communs:
                continue

            # Doublon exact normalisé dans un domaine partagé
            if n1 == n2:
                alertes.append({
                    "niveau": "erreur",
                    "type": "doublon",
                    "ordre_1": a1["ordre"],
                    "ordre_2": a2["ordre"],
                    "tags_1": sorted(tags1),
                    "tags_2": sorted(tags2),
                    "domaines": sorted(communs),
                    "message": f"Doublon exact ({', '.join(sorted(communs))}) : '{a1['ordre']}' et '{a2['ordre']}'.",
                })
                continue

            # Même tag (ex: alias volontaire ou paire ON/OFF sur la même commande) -> pas de fausse alerte
            if tags1 and tags1 == tags2:
                continue

            # Séries numérotées (ex: 'Coéquipier 1' vs 'Coéquipier 2', 'Vue Caméra 1' vs 'Vue Caméra 2')
            if _est_serie_numerotee(n1, n2):
                continue

            max_len = max(len(n1), len(n2))
            if max_len < 5:
                continue
            dist = _levenshtein(n1, n2)
            sim = 1.0 - (dist / max_len)
            if dist <= 2 or sim >= 0.88:
                nom_c1 = ", ".join(catalogue.get(t, {}).get("nom_fr", t) for t in sorted(tags1)) if catalogue else ""
                nom_c2 = ", ".join(catalogue.get(t, {}).get("nom_fr", t) for t in sorted(tags2)) if catalogue else ""
                detail_c = f" [{nom_c1} vs {nom_c2}]" if (nom_c1 and nom_c2) else ""
                alertes.append({
                    "niveau": "avertissement",
                    "type": "proximite",
                    "ordre_1": a1["ordre"],
                    "ordre_2": a2["ordre"],
                    "tags_1": sorted(tags1),
                    "tags_2": sorted(tags2),
                    "domaines": sorted(communs),
                    "message": f"Ordres très proches ({', '.join(sorted(communs))}) : '{a1['ordre']}' et '{a2['ordre']}'{detail_c}.",
                })

    return alertes


def verifier_conflit_ordre_unique(
    ordre_teste: str,
    tag_cible: str,
    domaine: str,
    actions: list[dict],
    catalogue: dict | None = None,
) -> list[dict]:
    """Vérifie en direct (Niveau 2) si un ordre vocal saisi entre en conflit dans le même mode (+ Général)."""
    txt = str(ordre_teste or "").strip()
    if not txt:
        return []
    norm = normaliser_texte_simple(txt)
    doms_cible = {domaine or "General"}
    resultats: list[dict] = []

    if norm in MOTS_RESERVES_OSCAR or any(norm.startswith(m + " ") for m in ("oscar", "regarde")):
        resultats.append({
            "niveau": "avertissement",
            "type": "mot_reserve",
            "ordre_autre": "",
            "commande_autre": "Commande système Oscar",
            "domaine": domaine,
            "message": f"'{txt}' risque d'entrer en conflit avec une commande système d'Oscar.",
        })

    for a in actions:
        if not a.get("actif", True):
            continue
        tags_map = a.get("tags") or {}
        if tag_cible in tags_map.values():
            continue
        doms_a = _domaines_action(a)
        communs = _domaines_en_collision(doms_cible, doms_a)
        if not communs:
            continue

        autre_ordre = str(a.get("ordre", "")).strip()
        if not autre_ordre:
            continue
        norm_a = normaliser_texte_simple(autre_ordre)
        tags_a = sorted(set(tags_map.values()))
        nom_cmd = ", ".join(catalogue.get(t, {}).get("nom_fr", t) for t in tags_a) if catalogue else ", ".join(tags_a)

        if norm == norm_a:
            resultats.append({
                "niveau": "erreur",
                "type": "doublon",
                "ordre_autre": autre_ordre,
                "commande_autre": nom_cmd,
                "domaine": ", ".join(sorted(communs)),
                "message": f"Doublon exact avec '{autre_ordre}' ({nom_cmd}).",
            })
            continue

        if _est_serie_numerotee(norm, norm_a):
            continue

        max_len = max(len(norm), len(norm_a))
        if max_len >= 5:
            dist = _levenshtein(norm, norm_a)
            sim = 1.0 - (dist / max_len)
            if dist <= 2 or sim >= 0.88:
                resultats.append({
                    "niveau": "avertissement",
                    "type": "proximite",
                    "ordre_autre": autre_ordre,
                    "commande_autre": nom_cmd,
                    "domaine": ", ".join(sorted(communs)),
                    "message": f"Très proche de '{autre_ordre}' ({nom_cmd}) — risque de confusion vocale.",
                })

    return resultats
