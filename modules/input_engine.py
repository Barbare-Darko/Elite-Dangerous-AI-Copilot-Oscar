"""Module de simulation clavier DirectX, raccourcis et gestion du presse-papiers sous Windows."""

import ctypes
from ctypes import wintypes
import time
import subprocess
import win32clipboard
import win32con

from modules.config_loader import DELAIS_CLAVIER

user32 = ctypes.windll.user32

# Codes touches virtuelles Windows
VK_BACK = 0x08
VK_RETURN = 0x0D
VK_ESCAPE = 0x1B
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12       # Touche Alt
VK_DELETE = 0x2E
VK_LEFT = 0x25
VK_A = 0x41
VK_V = 0x56

# Touches spécifiques pour contrôle des modificateurs
VK_LSHIFT = 0xA0
VK_RSHIFT = 0xA1
VK_LCONTROL = 0xA2
VK_RCONTROL = 0xA3

# Drapeaux SendInput
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_SCANCODE = 0x0008

# ==============================================================================
# STRUCTURES CTYPES WIN32 COMPATIBLES X64 (EXACTEMENT 40 OCTETS POUR INPUT)
# ==============================================================================
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t)
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t)
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD)
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT)
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("union", _INPUT_UNION)
    ]


# Validation formelle du dimensionnement x64
assert ctypes.sizeof(INPUT) == 40, f"Erreur critique de dimensionnement INPUT x64: {ctypes.sizeof(INPUT)} != 40"

user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT


def verifier_et_fermer_menu_windows():
    """Fonction de compatibilité (inactive car Alt n'est plus sollicité)."""
    pass


def relacher_modificateurs(attente_max: float = 0.2):
    """Attend le relâchement physique de Ctrl et Shift et force leur KEYUP si nécessaire."""
    t_start = time.time()
    # 1. Attente que l'utilisateur ou VoiceAttack relâche physiquement Ctrl et Shift
    while (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000 or user32.GetAsyncKeyState(VK_SHIFT) & 0x8000) and (time.time() - t_start < attente_max):
        time.sleep(0.01)

    # 2. Relâchement forcé au cas où Windows garderait l'état logique pressé
    touches_mod = [
        VK_LCONTROL, VK_RCONTROL, VK_CONTROL,
        VK_LSHIFT, VK_RSHIFT, VK_SHIFT
    ]
    for vk in touches_mod:
        if user32.GetAsyncKeyState(vk) & 0x8000:
            sc = user32.MapVirtualKeyW(vk, 0)
            inp_up = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(vk, sc, KEYEVENTF_KEYUP, 0, 0)))
            user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
    time.sleep(0.01)


def appuyer_touche_vk(vk, nb_fois=1):
    """Envoie une frappe matérielle via SendInput compatible DirectX / Elite Dangerous et Windows GUI."""
    sc = user32.MapVirtualKeyW(vk, 0)
    flags_down = 0
    flags_up = KEYEVENTF_KEYUP
    if vk in (VK_DELETE, VK_LEFT):
        flags_down |= KEYEVENTF_EXTENDEDKEY
        flags_up |= KEYEVENTF_EXTENDEDKEY

    t_down = DELAIS_CLAVIER.get("delai_frappe_down", 0.025)
    t_up = DELAIS_CLAVIER.get("delai_frappe_up", 0.015)

    for _ in range(nb_fois):
        inp_down = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(vk, sc, flags_down, 0, 0)))
        inp_up = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(vk, sc, flags_up, 0, 0)))
        user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
        time.sleep(t_down)
        user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
        time.sleep(t_up)


def envoyer_raccourci_ctrl(vk):
    """Envoie une combinaison Ctrl + Touche via SendInput compatible DirectX et Windows GUI."""
    sc_ctrl = user32.MapVirtualKeyW(VK_CONTROL, 0)
    sc_key = user32.MapVirtualKeyW(vk, 0)
    t_ctrl = DELAIS_CLAVIER.get("delai_ctrl_combinaison", 0.035)
    t_down = DELAIS_CLAVIER.get("delai_frappe_down", 0.025)

    inp_ctrl_down = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(VK_CONTROL, sc_ctrl, 0, 0, 0)))
    inp_key_down = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(vk, sc_key, 0, 0, 0)))
    inp_key_up = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(vk, sc_key, KEYEVENTF_KEYUP, 0, 0)))
    inp_ctrl_up = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(VK_CONTROL, sc_ctrl, KEYEVENTF_KEYUP, 0, 0)))

    user32.SendInput(1, ctypes.byref(inp_ctrl_down), ctypes.sizeof(INPUT))
    time.sleep(t_down)
    user32.SendInput(1, ctypes.byref(inp_key_down), ctypes.sizeof(INPUT))
    time.sleep(t_ctrl)
    user32.SendInput(1, ctypes.byref(inp_key_up), ctypes.sizeof(INPUT))
    time.sleep(t_down)
    user32.SendInput(1, ctypes.byref(inp_ctrl_up), ctypes.sizeof(INPUT))
    time.sleep(t_down)


def taper_caractere_unicode(car):
    """Injecte un caractère Unicode directement via SendInput (indépendant du layout AZERTY/QWERTY et de Shift)."""
    code_point = ord(car)
    inp_down = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(0, code_point, KEYEVENTF_UNICODE, 0, 0)))
    inp_up = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(0, code_point, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0)))
    t_down = DELAIS_CLAVIER.get("delai_frappe_down", 0.025)
    t_up = DELAIS_CLAVIER.get("delai_frappe_up", 0.015)

    user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
    time.sleep(t_down)
    user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
    time.sleep(t_up)


def coller_texte_via_presse_papier(texte):
    """Copie le texte dans le presse-papiers Windows, simule Ctrl+V puis restaure l'ancien contenu texte."""
    if not texte:
        return
    ancien_texte = None
    try:
        t_ptt = DELAIS_CLAVIER.get("delai_apres_ptt_relachement", 0.06)
        t_clip = DELAIS_CLAVIER.get("delai_clipboard_injection", 0.04)
        time.sleep(t_ptt)
        relacher_modificateurs()
        win32clipboard.OpenClipboard()
        try:
            if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                ancien_texte = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, texte)
        finally:
            win32clipboard.CloseClipboard()
        time.sleep(t_clip)
        envoyer_raccourci_ctrl(VK_V)
        time.sleep(t_clip)
    except Exception as e:
        print(f"[Presse-papiers] Erreur injection : {e}")
    finally:
        if ancien_texte is not None:
            try:
                win32clipboard.OpenClipboard()
                try:
                    win32clipboard.EmptyClipboard()
                    win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, ancien_texte)
                finally:
                    win32clipboard.CloseClipboard()
            except Exception:
                pass


def effacer_dernier_bloc_exact(nb_caracteres):
    """Efface les nb_caracteres derniers caractères saisis via Backspace matériel SendInput."""
    if nb_caracteres <= 0:
        return
    appuyer_touche_vk(VK_BACK, nb_fois=nb_caracteres)


def copier_presse_papiers(texte):
    """Place une chaîne de caractères dans le presse-papiers Windows (pour navigation / systèmes)."""
    if not texte:
        return
    try:
        subprocess.run(["clip"], input=texte.strip().encode("utf-16le"), check=True)
        print(f"[Presse-papiers] Système copié : {texte.strip()}")
    except Exception as e:
        print(f"[Presse-papiers] Erreur : {e}")


# ==============================================================================
# MOTEUR DIRECTINPUT NATIF PAR SCANCODES MATÉRIELS (V19 — SANS VOICEATTACK)
# ==============================================================================
# Scancodes fixes indépendants du layout (modificateurs, F1-F24, navigation, pavé num.)
_SCANCODES_FIXES_ED: dict[str, tuple[int, bool]] = {
    # Modificateurs (distinction Gauche / Droite exacte)
    "Key_LeftShift": (0x2A, False),
    "Key_RightShift": (0x36, False),
    "Key_LeftControl": (0x1D, False),
    "Key_RightControl": (0x1D, True),
    "Key_LeftAlt": (0x38, False),
    "Key_RightAlt": (0x38, True),

    # Contrôle & Navigation
    "Key_Escape": (0x01, False),
    "Key_Backspace": (0x0E, False),
    "Key_Tab": (0x0F, False),
    "Key_Enter": (0x1C, False),
    "Key_Space": (0x39, False),
    "Key_CapsLock": (0x3A, False),

    # Pavé étendu
    "Key_Insert": (0x52, True),
    "Key_Delete": (0x53, True),
    "Key_Home": (0x47, True),
    "Key_End": (0x4F, True),
    "Key_PageUp": (0x49, True),
    "Key_PageDown": (0x51, True),
    "Key_UpArrow": (0x48, True),
    "Key_DownArrow": (0x50, True),
    "Key_LeftArrow": (0x4B, True),
    "Key_RightArrow": (0x4D, True),

    # Touches de fonction F1..F24
    "Key_F1": (0x3B, False),
    "Key_F2": (0x3C, False),
    "Key_F3": (0x3D, False),
    "Key_F4": (0x3E, False),
    "Key_F5": (0x3F, False),
    "Key_F6": (0x40, False),
    "Key_F7": (0x41, False),
    "Key_F8": (0x42, False),
    "Key_F9": (0x43, False),
    "Key_F10": (0x44, False),
    "Key_F11": (0x57, False),
    "Key_F12": (0x58, False),
    "Key_F13": (0x64, False),
    "Key_F14": (0x65, False),
    "Key_F15": (0x66, False),
    "Key_F16": (0x67, False),
    "Key_F17": (0x68, False),
    "Key_F18": (0x69, False),
    "Key_F19": (0x6A, False),
    "Key_F20": (0x6B, False),
    "Key_F21": (0x6C, False),
    "Key_F22": (0x6D, False),
    "Key_F23": (0x6E, False),
    "Key_F24": (0x76, False),

    # Pavé numérique
    "Key_Numpad_0": (0x52, False),
    "Key_Numpad_1": (0x4F, False),
    "Key_Numpad_2": (0x50, False),
    "Key_Numpad_3": (0x51, False),
    "Key_Numpad_4": (0x4B, False),
    "Key_Numpad_5": (0x4C, False),
    "Key_Numpad_6": (0x4D, False),
    "Key_Numpad_7": (0x47, False),
    "Key_Numpad_8": (0x48, False),
    "Key_Numpad_9": (0x49, False),
    "Key_Numpad_Multiply": (0x37, False),
    "Key_Numpad_Add": (0x4E, False),
    "Key_Numpad_Subtract": (0x4A, False),
    "Key_Numpad_Decimal": (0x53, False),
    "Key_Numpad_Divide": (0x35, True),
    "Key_Numpad_Enter": (0x1C, True),

    # Touches physiques de ponctuation / rangée numérique (valeurs DirectInput standards)
    "Key_1": (0x02, False),
    "Key_2": (0x03, False),
    "Key_3": (0x04, False),
    "Key_4": (0x05, False),
    "Key_5": (0x06, False),
    "Key_6": (0x07, False),
    "Key_7": (0x08, False),
    "Key_8": (0x09, False),
    "Key_9": (0x0A, False),
    "Key_0": (0x0B, False),
    "Key_Grave": (0x29, False),
    "Key_NonUsBackslash": (0x56, False),
    "Key_LeftBracket": (0x1A, False),
    "Key_Circumflex": (0x1A, False),
    "Key_RightBracket": (0x1B, False),
    "Key_Dollar": (0x1B, False),
    "Key_BackSlash": (0x2B, False),
    "Key_Asterisk": (0x2B, False),
    "Key_Equals": (0x0D, False),
    "Key_Slash": (0x35, False),
    "Key_ExclamationPoint": (0x35, False),
    "Key_Period": (0x34, False),
    "Key_Colon": (0x34, False),
}

# Caractères résolus dynamiquement selon le layout actif Windows (AZERTY FR / QWERTY / QWERTZ)
_CARACTERES_LAYOUT_ED: dict[str, str] = {
    "Key_Ampersand": "&",
    "Key_é": "é",
    "Key_DoubleQuote": '"',
    "Key_Apostrophe": "'",
    "Key_LeftParenthesis": "(",
    "Key_RightParenthesis": ")",
    "Key_Minus": "-",
    "Key_è": "è",
    "Key_Underline": "_",
    "Key_ç": "ç",
    "Key_à": "à",
    "Key_ù": "ù",
    "Key_Comma": ",",
    "Key_SemiColon": ";",
}

# Alias supplémentaires d'anciennes versions Elite
_ALIAS_KEYS_SCANCODE = {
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

import threading

_LOCK_MAINTENUES = threading.Lock()
_COMPTEUR_MAINTENUES: dict[tuple[int, bool], int] = {}
_TOUCHES_MAINTENUES: list[tuple[int, bool]] = []


def resoudre_scancode_ed(key_ed: str) -> tuple[int, bool] | None:
    """Convertit un nom de touche XML Elite ('Key_A', 'Key_ù', 'Key_LeftControl'...) en (scancode, extended).

    Utilise le layout clavier actif Windows (AZERTY FR, QWERTY, QWERTZ...) pour les lettres
    et symboles dépendants du layout afin que DirectInput reçoive le scancode matériel exact.
    """
    if not key_ed:
        return None
    k = _ALIAS_KEYS_SCANCODE.get(str(key_ed).strip(), str(key_ed).strip())

    # 1. Table fixe (modificateurs, F1-F24, pavé numérique, navigation, touches physiques)
    if k in _SCANCODES_FIXES_ED:
        return _SCANCODES_FIXES_ED[k]

    hkl = user32.GetKeyboardLayout(0)

    # 2. Lettres A..Z : résolues dynamiquement via le layout actif (ex: A -> 0x10 sur AZERTY, 0x1E sur QWERTY)
    if len(k) == 5 and k.startswith("Key_") and "A" <= k[4].upper() <= "Z":
        vk = ord(k[4].upper())
        sc = user32.MapVirtualKeyExW(vk, 0, hkl)
        if sc:
            return (int(sc), False)

    # 3. Symboles dépendants du layout (ex: Key_Apostrophe -> 0x05 sur AZERTY vs 0x28 sur QWERTY ; Key_ù -> 0x28)
    if k in _CARACTERES_LAYOUT_ED:
        ch = _CARACTERES_LAYOUT_ED[k]
        vk_res = user32.VkKeyScanExW(ord(ch), hkl)
        if vk_res != -1:
            vk = vk_res & 0xFF
            sc = user32.MapVirtualKeyExW(vk, 0, hkl)
            if sc:
                return (int(sc), False)

    # Fallback ultime pour symboles AZERTY si le layout système n'est pas FR
    _fallback_azerty = {
        "Key_Ampersand": (0x02, False),
        "Key_é": (0x03, False),
        "Key_DoubleQuote": (0x04, False),
        "Key_Apostrophe": (0x05, False),
        "Key_LeftParenthesis": (0x06, False),
        "Key_Minus": (0x07, False),
        "Key_è": (0x08, False),
        "Key_Underline": (0x09, False),
        "Key_ç": (0x0A, False),
        "Key_à": (0x0B, False),
        "Key_RightParenthesis": (0x0C, False),
        "Key_ù": (0x28, False),
        "Key_Comma": (0x32, False),
        "Key_SemiColon": (0x33, False),
    }
    return _fallback_azerty.get(k)


def _envoyer_scancode_raw(scancode: int, extended: bool, keyup: bool = False) -> bool:
    """Injecte un événement clavier DirectInput pur (KEYEVENTF_SCANCODE) via SendInput.

    Retourne True si Windows a accepté l'événement (1), False en cas de blocage UIPI/erreur.
    """
    flags = KEYEVENTF_SCANCODE
    if extended:
        flags |= KEYEVENTF_EXTENDEDKEY
    if keyup:
        flags |= KEYEVENTF_KEYUP
    inp = INPUT(type=1, union=_INPUT_UNION(ki=KEYBDINPUT(0, scancode, flags, 0, 0)))
    envoye = int(user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT)) or 0)
    if envoye != 1:
        print(f"[InputEngine] Avertissement SendInput refusé (code={envoye}, sc=0x{scancode:02X}, keyup={keyup}) — blocage UIPI possible.")
        return False
    return True


def appuyer_combo_ed_down(key_ed: str, modifiers_ed: list[str] | None = None) -> bool:
    """Enfonce une combinaison Elite (modificateurs puis touche) sans la relâcher (pour mode Hold).

    Thread-safe avec compteur de références par scancode pour protéger les modificateurs partagés.
    """
    sc_main = resoudre_scancode_ed(key_ed)
    if sc_main is None:
        print(f"[InputEngine] Scancode introuvable pour la touche : {key_ed}")
        return False

    sc_mods = []
    for m in (modifiers_ed or []):
        scm = resoudre_scancode_ed(m)
        if scm is None:
            print(f"[InputEngine] Scancode introuvable pour le modificateur : {m}")
            return False
        sc_mods.append(scm)

    t_mod = DELAIS_CLAVIER.get("delai_ctrl_combinaison", 0.035)
    with _LOCK_MAINTENUES:
        for sc, ext in sc_mods:
            cle = (sc, ext)
            if _COMPTEUR_MAINTENUES.get(cle, 0) == 0:
                if not _envoyer_scancode_raw(sc, ext, keyup=False):
                    return False
                time.sleep(t_mod)
            _COMPTEUR_MAINTENUES[cle] = _COMPTEUR_MAINTENUES.get(cle, 0) + 1
            _TOUCHES_MAINTENUES.append(cle)

        if _COMPTEUR_MAINTENUES.get(sc_main, 0) == 0:
            if not _envoyer_scancode_raw(sc_main[0], sc_main[1], keyup=False):
                return False
        _COMPTEUR_MAINTENUES[sc_main] = _COMPTEUR_MAINTENUES.get(sc_main, 0) + 1
        _TOUCHES_MAINTENUES.append(sc_main)
    return True


def relacher_combo_ed_up(key_ed: str, modifiers_ed: list[str] | None = None) -> bool:
    """Relâche proprement une combinaison Elite maintenue (touche puis modificateurs inversés)."""
    sc_main = resoudre_scancode_ed(key_ed)
    if sc_main is None:
        return False
    t_up = DELAIS_CLAVIER.get("delai_frappe_up", 0.02)

    with _LOCK_MAINTENUES:
        nb_m = _COMPTEUR_MAINTENUES.get(sc_main, 0)
        if nb_m <= 1:
            _envoyer_scancode_raw(sc_main[0], sc_main[1], keyup=True)
            _COMPTEUR_MAINTENUES.pop(sc_main, None)
        else:
            _COMPTEUR_MAINTENUES[sc_main] = nb_m - 1
        if sc_main in _TOUCHES_MAINTENUES:
            _TOUCHES_MAINTENUES.remove(sc_main)
        time.sleep(t_up)

        for m in reversed(modifiers_ed or []):
            scm = resoudre_scancode_ed(m)
            if scm is not None:
                nb_mod = _COMPTEUR_MAINTENUES.get(scm, 0)
                if nb_mod <= 1:
                    _envoyer_scancode_raw(scm[0], scm[1], keyup=True)
                    _COMPTEUR_MAINTENUES.pop(scm, None)
                    time.sleep(t_up)
                else:
                    _COMPTEUR_MAINTENUES[scm] = nb_mod - 1
                if scm in _TOUCHES_MAINTENUES:
                    _TOUCHES_MAINTENUES.remove(scm)
    return True


def relacher_toutes_touches_maintenues() -> None:
    """Sécurité : relâche toute touche encore maintenue par le moteur DirectInput."""
    with _LOCK_MAINTENUES:
        cles = set(_COMPTEUR_MAINTENUES.keys()) | set(_TOUCHES_MAINTENUES)
        _COMPTEUR_MAINTENUES.clear()
        _TOUCHES_MAINTENUES.clear()
        for sc, ext in cles:
            try:
                _envoyer_scancode_raw(sc, ext, keyup=True)
            except Exception:
                pass


def envoyer_touche_ed(
    key_ed: str,
    modifiers_ed: list[str] | None = None,
    duree_maintien_ms: int = 75,
    nettoyer_mods_avant: bool = True,
) -> bool:
    """Envoie un appui DirectInput complet (DOWN -> maintien -> UP) d'une touche Elite Dangerous.

    Args:
        key_ed: nom XML Elite ('Key_L', 'Key_F12', 'Key_ù', etc.)
        modifiers_ed: liste éventuelle de modificateurs XML ('Key_LeftControl', 'Key_LeftShift'...)
        duree_maintien_ms: durée de maintien en millisecondes (75 ms recommandé pour tap DirectX,
                           1500-2500 ms pour hold type ChargeECM / Champ incapacitant).
        nettoyer_mods_avant: libère d'éventuels Ctrl/Shift résiduels avant l'envoi.
    """
    if nettoyer_mods_avant:
        relacher_modificateurs(attente_max=0.12)

    ok = appuyer_combo_ed_down(key_ed, modifiers_ed)
    if not ok:
        return False
    try:
        time.sleep(max(0.03, float(duree_maintien_ms) / 1000.0))
    finally:
        relacher_combo_ed_up(key_ed, modifiers_ed)
    return True


# ==============================================================================
# TEST AUTONOME INTERACTIF (POUR BLOC-NOTES)
# ==============================================================================
if __name__ == "__main__":
    print("\n=== TEST DE SIMULATION CLAVIER DIRECTX & SENDINPUT X64 ===")
    print("Veuillez cliquer dans votre fenêtre Bloc-notes (Notepad) maintenant !")
    print("Démarrage de l'injection dans 3 secondes...")
    for i in range(3, 0, -1):
        print(f"  [{i}]...")
        time.sleep(1)

    print("\n[1/3] Injection mode Épellation : 'TEST_EPELLATION'...")
    for ch in "TEST_EPELLATION":
        taper_caractere_unicode(ch)
        time.sleep(0.02)

    print("[2/3] Validation avec la touche Entrée...")
    appuyer_touche_vk(VK_RETURN, 1)
    time.sleep(0.1)

    print("[3/3] Injection mode Dictée (Presse-papiers + Ctrl+V) : 'Test dictée réussi.'...")
    coller_texte_via_presse_papier("Test dictée réussi.")

    print("\n>>> TEST TERMINÉ AVEC SUCCÈS : Vérifiez votre Bloc-notes ! <<<\n")
