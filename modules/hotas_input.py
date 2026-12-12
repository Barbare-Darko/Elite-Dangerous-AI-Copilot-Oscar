"""Lecteur natif de périphériques HOTAS / HOSAS / Joysticks / Manettes Xbox sous Windows (v19.2).

Architecture 100 % native via ctypes (zéro dépendance pip, zéro droit Administrateur) :
- Backend principal HOTAS : DirectInput 8 (dinput8.dll, DIJOYSTATE2) — la même API qu'Elite Dangerous :
  * Jusqu'à 128 boutons par contrôleur (VKB Gladiator/STECS, Virpil, WinWing, Warthog, X56, T.16000M...).
  * Jusqu'à 4 chapeaux POV (Joy_POV1..Joy_POV4, 8 directions).
  * 8 axes analogiques capturables en « boutons de butée » (Pos_Joy_* / Neg_Joy_*, ex. palettes TWCS RZAxis).
  * Lecture arrière-plan garantie (DISCL_BACKGROUND | DISCL_NONEXCLUSIVE, sans fenêtre Win32).
  * GUID d'instance unique distinguant 2 contrôleurs identiques (HOSAS double stick).
  * Correspondance exacte VID/PID <-> nom Device Elite Dangerous via DeviceMappings.xml.
- Backend natif Manette Xbox : XInput (xinput1_4.dll / fallback xinput1_3 / xinput9_1_0) :
  * Transcodage exact vers les codes Elite Dangerous (Device="GamePad", GamePad_FaceDown/Right/Left/Up,
    GamePad_LBumper/RBumper, GamePad_DPad*, GamePad_LThumb/RThumb, GamePad_Back/Start,
    Pos_GamePad_LTrigger/RTrigger et sticks en butée Pos/Neg_GamePad_LStick/RStick).
  * Déduplication automatique pour éviter les doublons DirectInput8/XInput sur les manettes Xbox.
- Backend de secours automatique : WinMM (joyGetPosEx, 32 boutons / 1 POV / 6 axes) si DirectInput8 est indisponible.
"""

from __future__ import annotations

from dataclasses import dataclass
import ctypes
from ctypes import wintypes
import queue
import threading
import time
from typing import Callable

from modules.binds_manager import (
    charger_device_mappings,
    identifiant_device_ed_depuis_vid_pid,
)

kernel32 = ctypes.windll.kernel32
winmm = ctypes.windll.winmm

try:
    dinput8 = ctypes.windll.dinput8
    DIRECTINPUT8_DISPONIBLE = True
except Exception:
    dinput8 = None
    DIRECTINPUT8_DISPONIBLE = False

# Chargement XInput natif (Manettes Xbox 360 / One / Series X|S & compatibles XInput)
xinput = None
XINPUT_DISPONIBLE = False
for _xinput_dll in ("xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll"):
    try:
        xinput = ctypes.WinDLL(_xinput_dll)
        XINPUT_DISPONIBLE = True
        break
    except Exception:
        continue

# Constantes DirectInput 8
DIRECTINPUT_VERSION = 0x0800
DI8DEVCLASS_GAMECTRL = 4
DIEDFL_ATTACHEDONLY = 1
DIDF_ABSAXIS = 1
DISCL_NONEXCLUSIVE = 0x00000002
DISCL_BACKGROUND = 0x00000008
DIERR_INPUTLOST = 0x8007001E
DIERR_NOTACQUIRED = 0x8007000C
DIPH_DEVICE = 0
DIPROP_RANGE_ID = 4

# Constantes détection d'axes en « boutons de butée » (Pos_Joy_* / Neg_Joy_* & sticks GamePad)
AXE_PLAGE_DEMI = 32767
AXE_SEUIL_ON = int(AXE_PLAGE_DEMI * 0.45)    # > 45 % d'écart franc par rapport au repos
AXE_SEUIL_OFF = int(AXE_PLAGE_DEMI * 0.25)   # Hystérésis retour < 25 %

# Constantes XInput (Manette Xbox)
XUSER_MAX_COUNT = 4
ERROR_SUCCESS = 0
XINPUT_TRIGGER_SEUIL_ON = 100   # ~39 % de course gâchette LT/RT (0..255)
XINPUT_TRIGGER_SEUIL_OFF = 55   # Hystérésis relâchement gâchette

# Mapping exact des bits XInput wButtons -> codes XML Elite Dangerous (Device="GamePad")
XINPUT_BUTTONS_VERS_ED: list[tuple[int, str]] = [
    (0x0001, "GamePad_DPadUp"),
    (0x0002, "GamePad_DPadDown"),
    (0x0004, "GamePad_DPadLeft"),
    (0x0008, "GamePad_DPadRight"),
    (0x0010, "GamePad_Start"),
    (0x0020, "GamePad_Back"),
    (0x0040, "GamePad_LThumb"),
    (0x0080, "GamePad_RThumb"),
    (0x0100, "GamePad_LBumper"),
    (0x0200, "GamePad_RBumper"),
    (0x1000, "GamePad_FaceDown"),    # A
    (0x2000, "GamePad_FaceRight"),   # B
    (0x4000, "GamePad_FaceLeft"),    # X
    (0x8000, "GamePad_FaceUp"),      # Y
]

# PIDs Microsoft Xbox courants exposés en double sur DirectInput8 + XInput
_XBOX_MICROSOFT_PIDS = {
    "028E", "028F", "0291", "02A1", "02D1", "02DD", "02E0", "02E3",
    "02EA", "02FD", "02FF", "0719", "0B00", "0B05", "0B12", "0B13",
    "0B20", "0B22",
}

# Constantes WinMM (fallback)
JOYERR_NOERROR = 0
JOY_RETURNALL = 0x000000FF
JOY_POVCENTERED = 65535
JOYCAPS_HASPOV = 0x0010


# ==============================================================================
# STRUCTURES DIRECTINPUT 8 & WINMM (CTYPES X64)
# ==============================================================================
class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]

    def to_str(self) -> str:
        b = bytes(self.Data4)
        return (
            f"{self.Data1:08X}-{self.Data2:04X}-{self.Data3:04X}-"
            f"{b[0]:02X}{b[1]:02X}-{b[2]:02X}{b[3]:02X}{b[4]:02X}{b[5]:02X}{b[6]:02X}{b[7]:02X}"
        )


IID_IDirectInput8W = GUID(
    0xBF798031, 0x483A, 0x4DA2,
    (ctypes.c_ubyte * 8)(0xAA, 0x99, 0x5D, 0x64, 0xED, 0x36, 0x97, 0x00),
)

# GUIDs standards DirectInput 8 pour les 8 axes analogiques (DIJOYSTATE2)
_D4_AXIS = (ctypes.c_ubyte * 8)(0xBF, 0xC7, 0x44, 0x45, 0x53, 0x54, 0x00, 0x00)
GUID_XAxis = GUID(0xA36D02E0, 0xC9F3, 0x11CF, _D4_AXIS)
GUID_YAxis = GUID(0xA36D02E1, 0xC9F3, 0x11CF, _D4_AXIS)
GUID_ZAxis = GUID(0xA36D02E2, 0xC9F3, 0x11CF, _D4_AXIS)
GUID_RzAxis = GUID(0xA36D02E3, 0xC9F3, 0x11CF, _D4_AXIS)
GUID_Slider = GUID(0xA36D02E4, 0xC9F3, 0x11CF, _D4_AXIS)
GUID_RxAxis = GUID(0xA36D02F4, 0xC9F3, 0x11CF, _D4_AXIS)
GUID_RyAxis = GUID(0xA36D02F5, 0xC9F3, 0x11CF, _D4_AXIS)


class DIPROPHEADER(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("dwHeaderSize", wintypes.DWORD),
        ("dwObj", wintypes.DWORD),
        ("dwHow", wintypes.DWORD),
    ]


class DIPROPRANGE(ctypes.Structure):
    _fields_ = [
        ("diph", DIPROPHEADER),
        ("lMin", wintypes.LONG),
        ("lMax", wintypes.LONG),
    ]


class XINPUT_GAMEPAD(ctypes.Structure):
    _fields_ = [
        ("wButtons", wintypes.WORD),
        ("bLeftTrigger", ctypes.c_ubyte),
        ("bRightTrigger", ctypes.c_ubyte),
        ("sThumbLX", ctypes.c_short),
        ("sThumbLY", ctypes.c_short),
        ("sThumbRX", ctypes.c_short),
        ("sThumbRY", ctypes.c_short),
    ]


class XINPUT_STATE(ctypes.Structure):
    _fields_ = [
        ("dwPacketNumber", wintypes.DWORD),
        ("Gamepad", XINPUT_GAMEPAD),
    ]


class DIDEVICEINSTANCEW(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("guidInstance", GUID),
        ("guidProduct", GUID),
        ("dwDevType", wintypes.DWORD),
        ("tszInstanceName", wintypes.WCHAR * 260),
        ("tszProductName", wintypes.WCHAR * 260),
        ("guidFFDriver", GUID),
        ("wUsagePage", wintypes.WORD),
        ("wUsage", wintypes.WORD),
    ]


class DIDEVCAPS(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("dwDevType", wintypes.DWORD),
        ("dwAxes", wintypes.DWORD),
        ("dwButtons", wintypes.DWORD),
        ("dwPOVs", wintypes.DWORD),
        ("dwFFSamplePeriod", wintypes.DWORD),
        ("dwFFMinTimeResolution", wintypes.DWORD),
        ("dwFirmwareRevision", wintypes.DWORD),
        ("dwHardwareRevision", wintypes.DWORD),
        ("dwFFDriverVersion", wintypes.DWORD),
    ]


class DIOBJECTDATAFORMAT(ctypes.Structure):
    _fields_ = [
        ("pguid", ctypes.POINTER(GUID)),
        ("dwOfs", wintypes.DWORD),
        ("dwType", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
    ]


class DIDATAFORMAT(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("dwObjSize", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("dwDataSize", wintypes.DWORD),
        ("dwNumObjs", wintypes.DWORD),
        ("rgodf", ctypes.POINTER(DIOBJECTDATAFORMAT)),
    ]


class DIJOYSTATE2(ctypes.Structure):
    _fields_ = [
        ("lX", wintypes.LONG), ("lY", wintypes.LONG), ("lZ", wintypes.LONG),
        ("lRx", wintypes.LONG), ("lRy", wintypes.LONG), ("lRz", wintypes.LONG),
        ("rglSlider", wintypes.LONG * 2),
        ("rgdwPOV", wintypes.DWORD * 4),
        ("rgbButtons", ctypes.c_ubyte * 128),
        ("lVX", wintypes.LONG), ("lVY", wintypes.LONG), ("lVZ", wintypes.LONG),
        ("lVRx", wintypes.LONG), ("lVRy", wintypes.LONG), ("lVRz", wintypes.LONG),
        ("rglVSlider", wintypes.LONG * 2),
        ("lAX", wintypes.LONG), ("lAY", wintypes.LONG), ("lAZ", wintypes.LONG),
        ("lARx", wintypes.LONG), ("lARy", wintypes.LONG), ("lARz", wintypes.LONG),
        ("rglASlider", wintypes.LONG * 2),
        ("lFX", wintypes.LONG), ("lFY", wintypes.LONG), ("lFZ", wintypes.LONG),
        ("lFRx", wintypes.LONG), ("lFRy", wintypes.LONG), ("lFRz", wintypes.LONG),
        ("rglFSlider", wintypes.LONG * 2),
    ]


class JOYCAPSW(ctypes.Structure):
    _fields_ = [
        ("wMid", wintypes.WORD), ("wPid", wintypes.WORD),
        ("szPname", wintypes.WCHAR * 32),
        ("wXmin", wintypes.UINT), ("wXmax", wintypes.UINT),
        ("wYmin", wintypes.UINT), ("wYmax", wintypes.UINT),
        ("wZmin", wintypes.UINT), ("wZmax", wintypes.UINT),
        ("wNumButtons", wintypes.UINT),
        ("wPeriodMin", wintypes.UINT), ("wPeriodMax", wintypes.UINT),
        ("wRmin", wintypes.UINT), ("wRmax", wintypes.UINT),
        ("wUmin", wintypes.UINT), ("wUmax", wintypes.UINT),
        ("wVmin", wintypes.UINT), ("wVmax", wintypes.UINT),
        ("wCaps", wintypes.UINT), ("wMaxAxes", wintypes.UINT),
        ("wNumAxes", wintypes.UINT), ("wMaxButtons", wintypes.UINT),
        ("szRegKey", wintypes.WCHAR * 32), ("szOEMVxD", wintypes.WCHAR * 260),
    ]


class JOYINFOEX(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
        ("dwXpos", wintypes.DWORD), ("dwYpos", wintypes.DWORD), ("dwZpos", wintypes.DWORD),
        ("dwRpos", wintypes.DWORD), ("dwUpos", wintypes.DWORD), ("dwVpos", wintypes.DWORD),
        ("dwButtons", wintypes.DWORD), ("dwButtonNumber", wintypes.DWORD),
        ("dwPOV", wintypes.DWORD), ("dwReserved1", wintypes.DWORD), ("dwReserved2", wintypes.DWORD),
    ]


kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
if DIRECTINPUT8_DISPONIBLE:
    dinput8.DirectInput8Create.argtypes = [
        wintypes.HINSTANCE, wintypes.DWORD, ctypes.POINTER(GUID),
        ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p
    ]
    dinput8.DirectInput8Create.restype = ctypes.c_long

if XINPUT_DISPONIBLE and xinput is not None:
    xinput.XInputGetState.argtypes = [wintypes.DWORD, ctypes.POINTER(XINPUT_STATE)]
    xinput.XInputGetState.restype = wintypes.DWORD


def _com_method(obj_ptr: ctypes.c_void_p, vtable_idx: int, restype, *argtypes):
    vtable = ctypes.cast(obj_ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    return ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vtable[vtable_idx])


# Format DIJOYSTATE2 : 8 axes (offset 0..28) + 4 POV (offset 32..44) + 128 boutons (offset 48..175)
_DI_AXES_SPECS: list[tuple[GUID, int, str]] = [
    (GUID_XAxis, 0, "XAxis"),
    (GUID_YAxis, 4, "YAxis"),
    (GUID_ZAxis, 8, "ZAxis"),
    (GUID_RxAxis, 12, "RXAxis"),
    (GUID_RyAxis, 16, "RYAxis"),
    (GUID_RzAxis, 20, "RZAxis"),
    (GUID_Slider, 24, "UAxis"),
    (GUID_Slider, 28, "VAxis"),
]
_DI_OBJS_FORMAT = (DIOBJECTDATAFORMAT * 140)()
for _i, (_guid_ax, _ofs_ax, _nom_ax) in enumerate(_DI_AXES_SPECS):
    _DI_OBJS_FORMAT[_i] = DIOBJECTDATAFORMAT(ctypes.pointer(_guid_ax), _ofs_ax, 0x80FFFF03, 0)  # DIDFT_AXIS | ANYINSTANCE | OPTIONAL
for _i in range(4):
    _DI_OBJS_FORMAT[8 + _i] = DIOBJECTDATAFORMAT(None, 32 + _i * 4, 0x80FFFF10, 0)  # DIDFT_POV | ANYINSTANCE | OPTIONAL
for _i in range(128):
    _DI_OBJS_FORMAT[12 + _i] = DIOBJECTDATAFORMAT(None, 48 + _i, 0x80FFFF0C, 0)  # DIDFT_BUTTON | ANYINSTANCE | OPTIONAL

_DI_DATA_FORMAT = DIDATAFORMAT(
    dwSize=ctypes.sizeof(DIDATAFORMAT),
    dwObjSize=ctypes.sizeof(DIOBJECTDATAFORMAT),
    dwFlags=DIDF_ABSAXIS,
    dwDataSize=ctypes.sizeof(DIJOYSTATE2),
    dwNumObjs=140,
    rgodf=_DI_OBJS_FORMAT,
)


# ==============================================================================
# MODÈLES DE DONNÉES
# ==============================================================================
@dataclass
class HotasDeviceInfo:
    """Description d'un contrôleur HOTAS / HOSAS / Joystick / Manette connecté."""
    joy_id: int              # Index logique (0..N)
    vid: str                 # ex: "044F"
    pid: str                 # ex: "B10A"
    device_ed: str           # ex: "T16000M" ou "044FB10A"
    device_ids: list[str]    # tous les alias valides (ex: ["T16000M", "044FB10A"])
    product_name: str        # ex: "T.16000M Joystick" ou "TWCS Throttle"
    num_buttons: int = 0
    num_povs: int = 0
    instance_guid: str = ""  # GUID unique DirectInput8 (distingue 2 sticks identiques HOSAS)
    backend: str = "DirectInput8"


@dataclass
class HotasButtonEvent:
    """Événement d'appui ou relâchement d'un bouton (1..128) ou chapeau POV (1..4)."""
    device_ed: str           # ex: "T16000M"
    device_ids: list[str]
    vid: str
    pid: str
    product_name: str
    key_ed: str              # ex: "Joy_3", "Joy_64", "Joy_POV1Up"
    pressed: bool
    timestamp: float
    instance_guid: str = ""


# ==============================================================================
# CONVERSION POV (CENTIÈMES DE DEGRÉ DI8 / WINMM OU HAT HID) -> DIRECTIONS ELITE
# ==============================================================================
def _decoder_pov_winmm(dw_pov: int, pov_index: int = 1) -> set[str]:
    """Convertit dwPOV (0..35900, 65535/0xFFFFFFFF=neutre) en directions Elite (Joy_POV{i}Up/Right/Down/Left)."""
    if dw_pov == JOY_POVCENTERED or dw_pov == 0xFFFFFFFF or dw_pov >= 36000:
        return set()
    pref = f"Joy_POV{pov_index}"
    secteur = int(((dw_pov + 2250) % 36000) // 4500)
    table = {
        0: {f"{pref}Up"},
        1: {f"{pref}Up", f"{pref}Right"},
        2: {f"{pref}Right"},
        3: {f"{pref}Down", f"{pref}Right"},
        4: {f"{pref}Down"},
        5: {f"{pref}Down", f"{pref}Left"},
        6: {f"{pref}Left"},
        7: {f"{pref}Up", f"{pref}Left"},
    }
    return table.get(secteur, set())


def _decoder_hat_directions(val: int, log_min: int, log_max: int, pov_index: int) -> set[str]:
    """Convertit une valeur HID Hat Switch (4 ou 8 directions) en directions Elite."""
    if val < log_min or val > log_max:
        return set()
    nb_etats = log_max - log_min + 1
    rel = val - log_min
    if nb_etats == 8:
        return _decoder_pov_winmm(rel * 4500, pov_index)
    if nb_etats == 4:
        return _decoder_pov_winmm(rel * 9000, pov_index)
    return set()


# ==============================================================================
# UTILITAIRES AXES EN « BOUTONS DE BUTÉE » & DÉDUPLICATION XINPUT
# ==============================================================================
def est_cle_axe_butee(key_ed: str) -> bool:
    """True si la clé Elite correspond à un axe utilisé en bouton de butée (hors gâchettes LT/RT)."""
    k = str(key_ed or "").strip()
    if k.startswith(("Pos_Joy_", "Neg_Joy_")):
        return True
    if k.startswith(("Pos_GamePad_LStick", "Neg_GamePad_LStick", "Pos_GamePad_RStick", "Neg_GamePad_RStick")):
        return True
    return False


def _est_controleur_xinput_doublon(device_ed: str, vid: str, pid: str, product_name: str) -> bool:
    """Identifie un contrôleur Xbox/XInput exposé en double par DirectInput8/WinMM."""
    dev_up = str(device_ed or "").strip().upper()
    if dev_up == "GAMEPAD":
        return True
    vid_up = str(vid or "").strip().upper().zfill(4)
    pid_up = str(pid or "").strip().upper().zfill(4)
    if vid_up == "045E" and pid_up in _XBOX_MICROSOFT_PIDS:
        return True
    pname_low = str(product_name or "").strip().lower()
    if any(tok in pname_low for tok in ("xbox", "xinput", "controller (xbox")):
        return True
    return False


def _detecter_axes_en_butee(
    axes_vals: dict[str, int],
    axes_repos: dict[str, int],
    anciens_actifs: set[str],
    prefixe_pos: str = "Pos_Joy_",
    prefixe_neg: str = "Neg_Joy_",
    seuil_on: int = AXE_SEUIL_ON,
    seuil_off: int = AXE_SEUIL_OFF,
) -> set[str]:
    """Détecte les axes poussés franchement (> 45 % d'écart par rapport au repos) avec hystérésis.

    Évite tout déclenchement intempestif d'un throttle laissé fixe à n'importe quelle position
    tout en capturant immédiatement les palettes (ex. RZAxis TWCS) et mini-sticks.
    """
    actifs_axes: set[str] = set()
    for nom_ax, val in axes_vals.items():
        if nom_ax not in axes_repos:
            axes_repos[nom_ax] = val
            continue
        delta = val - axes_repos[nom_ax]
        cle_pos = f"{prefixe_pos}{nom_ax}"
        cle_neg = f"{prefixe_neg}{nom_ax}"
        if cle_pos in anciens_actifs:
            if delta >= seuil_off:
                actifs_axes.add(cle_pos)
        elif delta >= seuil_on:
            actifs_axes.add(cle_pos)

        if cle_neg in anciens_actifs:
            if delta <= -seuil_off:
                actifs_axes.add(cle_neg)
        elif delta <= -seuil_on:
            actifs_axes.add(cle_neg)
    return actifs_axes


def _decoder_xinput_gamepad(
    w_buttons: int,
    b_left_trigger: int,
    b_right_trigger: int,
    s_thumb_lx: int,
    s_thumb_ly: int,
    s_thumb_rx: int,
    s_thumb_ry: int,
    anciens_actifs: set[str],
    axes_repos: dict[str, int],
    inclure_axes: bool = False,
) -> set[str]:
    """Transcode un état XInput vers les codes exacts Elite Dangerous (Device='GamePad')."""
    actifs: set[str] = set()
    for masque, cle_ed in XINPUT_BUTTONS_VERS_ED:
        if w_buttons & masque:
            actifs.add(cle_ed)

    # Gâchettes analogiques LT / RT (toujours actives avec hystérésis propre)
    if "Pos_GamePad_LTrigger" in anciens_actifs:
        if b_left_trigger >= XINPUT_TRIGGER_SEUIL_OFF:
            actifs.add("Pos_GamePad_LTrigger")
    elif b_left_trigger >= XINPUT_TRIGGER_SEUIL_ON:
        actifs.add("Pos_GamePad_LTrigger")

    if "Pos_GamePad_RTrigger" in anciens_actifs:
        if b_right_trigger >= XINPUT_TRIGGER_SEUIL_OFF:
            actifs.add("Pos_GamePad_RTrigger")
    elif b_right_trigger >= XINPUT_TRIGGER_SEUIL_ON:
        actifs.add("Pos_GamePad_RTrigger")

    # Sticks analogiques en mode « boutons de butée » (uniquement pendant capture ou PTT stick)
    if inclure_axes:
        axes_sticks = {
            "LStickX": int(s_thumb_lx),
            "LStickY": int(s_thumb_ly),
            "RStickX": int(s_thumb_rx),
            "RStickY": int(s_thumb_ry),
        }
        actifs |= _detecter_axes_en_butee(
            axes_sticks,
            axes_repos,
            anciens_actifs,
            prefixe_pos="Pos_GamePad_",
            prefixe_neg="Neg_GamePad_",
            seuil_on=AXE_SEUIL_ON,
            seuil_off=AXE_SEUIL_OFF,
        )
    return actifs


# ==============================================================================
# BACKEND NATIF XINPUT (MANETTE XBOX 360 / ONE / SERIES X|S -> Device="GamePad")
# ==============================================================================
class _XInputDeviceHandle:
    """Lecteur natif XInput (xinput1_4.dll, zéro dépendance) pour un slot manette 0..3."""

    def __init__(self, user_index: int):
        self.user_index = int(user_index)
        suffixe = "" if self.user_index == 0 else f" #{self.user_index + 1}"
        self.info = HotasDeviceInfo(
            joy_id=100 + self.user_index,
            vid="045E",
            pid="XINP",
            device_ed="GamePad",
            device_ids=["GamePad"],
            product_name=f"Manette Xbox (XInput{suffixe})",
            num_buttons=16,
            num_povs=1,
            instance_guid=f"XINPUT_GAMEPAD_{self.user_index}",
            backend="XInput",
        )
        self.actifs: set[str] = set()
        self._axes_repos: dict[str, int] = {}
        self._state = XINPUT_STATE()

    def reinitialiser_repos_axes(self) -> None:
        self._axes_repos.clear()

    def lire_actifs(self, inclure_axes: bool = False) -> set[str] | None:
        if not XINPUT_DISPONIBLE or xinput is None:
            return None
        res = xinput.XInputGetState(self.user_index, ctypes.byref(self._state))
        if res != ERROR_SUCCESS:
            return None
        gp = self._state.Gamepad
        return _decoder_xinput_gamepad(
            int(gp.wButtons),
            int(gp.bLeftTrigger),
            int(gp.bRightTrigger),
            int(gp.sThumbLX),
            int(gp.sThumbLY),
            int(gp.sThumbRX),
            int(gp.sThumbRY),
            self.actifs,
            self._axes_repos,
            inclure_axes=inclure_axes,
        )


class _XInputBackend:
    """Gestionnaire des manettes Xbox / XInput connectées (slots 0..3)."""

    def __init__(self):
        self._handles: dict[int, _XInputDeviceHandle] = {}

    def scanner(self) -> list[HotasDeviceInfo]:
        if not XINPUT_DISPONIBLE or xinput is None:
            self._handles.clear()
            return []
        st = XINPUT_STATE()
        actifs_idx: set[int] = set()
        for uid in range(XUSER_MAX_COUNT):
            try:
                if xinput.XInputGetState(uid, ctypes.byref(st)) == ERROR_SUCCESS:
                    actifs_idx.add(uid)
                    if uid not in self._handles:
                        self._handles[uid] = _XInputDeviceHandle(uid)
            except Exception:
                continue
        for old_uid in list(self._handles.keys()):
            if old_uid not in actifs_idx:
                self._handles.pop(old_uid, None)
        return [self._handles[i].info for i in sorted(self._handles.keys())]

    def handles(self) -> list[_XInputDeviceHandle]:
        return [self._handles[i] for i in sorted(self._handles.keys())]

    def a_des_manettes(self) -> bool:
        return bool(self._handles)


# ==============================================================================
# BACKEND DIRECTINPUT 8 (128 BOUTONS, 4 POV, 8 AXES, GUID UNIQUE)
# ==============================================================================
class _Di8DeviceHandle:
    """Wrapper COM autour d'un IDirectInputDevice8W ouvert et acquis en arrière-plan."""

    def __init__(self, info: HotasDeviceInfo, dev_ptr: ctypes.c_void_p):
        self.info = info
        self.dev_ptr = dev_ptr
        self.actifs: set[str] = set()
        self._axes_repos: dict[str, int] = {}
        self._release = _com_method(dev_ptr, 2, wintypes.ULONG)
        self._acquire = _com_method(dev_ptr, 7, ctypes.c_long)
        self._unacquire = _com_method(dev_ptr, 8, ctypes.c_long)
        self._get_state = _com_method(dev_ptr, 9, ctypes.c_long, wintypes.DWORD, ctypes.c_void_p)
        self._poll = _com_method(dev_ptr, 25, ctypes.c_long)
        self._js = DIJOYSTATE2()

    def reinitialiser_repos_axes(self) -> None:
        self._axes_repos.clear()

    def lire_actifs(self, inclure_axes: bool = False) -> set[str] | None:
        """Retourne l'ensemble des boutons/POVs (et axes en butée si activé) enfoncés."""
        hr_p = self._poll(self.dev_ptr)
        if (hr_p & 0xFFFFFFFF) in (DIERR_INPUTLOST, DIERR_NOTACQUIRED):
            self._acquire(self.dev_ptr)
            self._poll(self.dev_ptr)

        hr = self._get_state(self.dev_ptr, ctypes.sizeof(DIJOYSTATE2), ctypes.byref(self._js))
        if hr < 0:
            if (hr & 0xFFFFFFFF) in (DIERR_INPUTLOST, DIERR_NOTACQUIRED):
                if self._acquire(self.dev_ptr) >= 0:
                    hr = self._get_state(self.dev_ptr, ctypes.sizeof(DIJOYSTATE2), ctypes.byref(self._js))
            if hr < 0:
                return None

        actifs: set[str] = set()
        nb_b = min(128, max(self.info.num_buttons, 128))
        btns = self._js.rgbButtons
        for idx in range(nb_b):
            if btns[idx] & 0x80:
                actifs.add(f"Joy_{idx + 1}")

        nb_p = min(4, self.info.num_povs)
        for p_idx in range(nb_p):
            actifs |= _decoder_pov_winmm(int(self._js.rgdwPOV[p_idx]), p_idx + 1)

        if inclure_axes:
            axes_vals = {
                "XAxis": int(self._js.lX),
                "YAxis": int(self._js.lY),
                "ZAxis": int(self._js.lZ),
                "RXAxis": int(self._js.lRx),
                "RYAxis": int(self._js.lRy),
                "RZAxis": int(self._js.lRz),
                "UAxis": int(self._js.rglSlider[0]),
                "VAxis": int(self._js.rglSlider[1]),
            }
            actifs |= _detecter_axes_en_butee(
                axes_vals,
                self._axes_repos,
                self.actifs,
                prefixe_pos="Pos_Joy_",
                prefixe_neg="Neg_Joy_",
                seuil_on=AXE_SEUIL_ON,
                seuil_off=AXE_SEUIL_OFF,
            )
        return actifs

    def fermer(self) -> None:
        if self.dev_ptr:
            try:
                self._unacquire(self.dev_ptr)
            except Exception:
                pass
            try:
                self._release(self.dev_ptr)
            except Exception:
                pass
            self.dev_ptr = None


class _Di8Backend:
    """Gestionnaire DirectInput 8 (128 boutons / 4 POV / 8 axes / HOSAS)."""

    def __init__(self, vp_vers_nom: dict):
        self._vp_vers_nom = vp_vers_nom
        self._di_ptr: ctypes.c_void_p | None = None
        self._handles: dict[str, _Di8DeviceHandle] = {}  # cle = instance_guid

    def initialiser(self) -> bool:
        if not DIRECTINPUT8_DISPONIBLE:
            return False
        try:
            hinst = kernel32.GetModuleHandleW(None)
            ptr = ctypes.c_void_p()
            hr = dinput8.DirectInput8Create(
                hinst, DIRECTINPUT_VERSION, ctypes.byref(IID_IDirectInput8W), ctypes.byref(ptr), None
            )
            if hr < 0 or not ptr.value:
                return False
            self._di_ptr = ptr
            return True
        except Exception:
            return False

    def scanner(self, exclure_xinput: bool = False) -> list[HotasDeviceInfo]:
        if not self._di_ptr:
            return []
        ENUM_CB = ctypes.WINFUNCTYPE(wintypes.BOOL, ctypes.POINTER(DIDEVICEINSTANCEW), ctypes.c_void_p)
        enum_fn = _com_method(self._di_ptr, 4, ctypes.c_long, wintypes.DWORD, ENUM_CB, ctypes.c_void_p, wintypes.DWORD)
        create_fn = _com_method(self._di_ptr, 3, ctypes.c_long, ctypes.POINTER(GUID), ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p)

        trouves_bruts: list[tuple[GUID, str, str, str, str]] = []

        def _on_dev(inst_ptr, _ctx):
            inst = inst_ptr.contents
            g_copy = GUID()
            ctypes.memmove(ctypes.byref(g_copy), ctypes.byref(inst.guidInstance), ctypes.sizeof(GUID))
            vid = f"{inst.guidProduct.Data1 & 0xFFFF:04X}"
            pid = f"{(inst.guidProduct.Data1 >> 16) & 0xFFFF:04X}"
            trouves_bruts.append((g_copy, g_copy.to_str(), inst.tszProductName.strip(), vid, pid))
            return 1

        enum_fn(self._di_ptr, DI8DEVCLASS_GAMECTRL, ENUM_CB(_on_dev), None, DIEDFL_ATTACHEDONLY)

        trouves: list[tuple[GUID, str, str, str, str, list[str]]] = []
        for g_inst, g_str, pname, vid, pid in trouves_bruts:
            device_ids = identifiant_device_ed_depuis_vid_pid(vid, pid, self._vp_vers_nom)
            device_ed = device_ids[0]
            if exclure_xinput and _est_controleur_xinput_doublon(device_ed, vid, pid, pname):
                continue
            trouves.append((g_inst, g_str, pname, vid, pid, device_ids))

        guids_actuels = {g_str for _, g_str, _, _, _, _ in trouves}
        # Fermer les périphériques débranchés (ou basculés sur XInput)
        for g_old in list(self._handles.keys()):
            if g_old not in guids_actuels:
                self._handles.pop(g_old).fermer()

        infos: list[HotasDeviceInfo] = []
        for idx, (g_inst, g_str, pname, vid, pid, device_ids) in enumerate(trouves):
            if g_str in self._handles:
                h = self._handles[g_str]
                h.info.joy_id = idx
                infos.append(h.info)
                continue

            dev_ptr = ctypes.c_void_p()
            hr_c = create_fn(self._di_ptr, ctypes.byref(g_inst), ctypes.byref(dev_ptr), None)
            if hr_c < 0 or not dev_ptr.value:
                continue

            get_caps = _com_method(dev_ptr, 3, ctypes.c_long, ctypes.POINTER(DIDEVCAPS))
            set_prop = _com_method(dev_ptr, 6, ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(DIPROPHEADER))
            set_df = _com_method(dev_ptr, 11, ctypes.c_long, ctypes.POINTER(DIDATAFORMAT))
            set_coop = _com_method(dev_ptr, 13, ctypes.c_long, wintypes.HWND, wintypes.DWORD)
            acquire = _com_method(dev_ptr, 7, ctypes.c_long)
            release_dev = _com_method(dev_ptr, 2, wintypes.ULONG)

            caps = DIDEVCAPS(dwSize=ctypes.sizeof(DIDEVCAPS))
            get_caps(dev_ptr, ctypes.byref(caps))
            if set_df(dev_ptr, ctypes.byref(_DI_DATA_FORMAT)) < 0:
                release_dev(dev_ptr)
                continue
            # Plage normalisée [-32768, +32767] sur tous les axes pour la détection uniforme en butée (> 45 %)
            try:
                prop_range = DIPROPRANGE(
                    diph=DIPROPHEADER(
                        dwSize=ctypes.sizeof(DIPROPRANGE),
                        dwHeaderSize=ctypes.sizeof(DIPROPHEADER),
                        dwObj=0,
                        dwHow=DIPH_DEVICE,
                    ),
                    lMin=-32768,
                    lMax=32767,
                )
                set_prop(dev_ptr, ctypes.c_void_p(DIPROP_RANGE_ID), ctypes.byref(prop_range.diph))
            except Exception:
                pass

            set_coop(dev_ptr, None, DISCL_BACKGROUND | DISCL_NONEXCLUSIVE)
            acquire(dev_ptr)

            device_ed = device_ids[0]
            info = HotasDeviceInfo(
                joy_id=idx,
                vid=vid,
                pid=pid,
                device_ed=device_ed,
                device_ids=device_ids,
                product_name=pname or device_ed,
                num_buttons=int(caps.dwButtons),
                num_povs=int(caps.dwPOVs),
                instance_guid=g_str,
                backend="DirectInput8",
            )
            self._handles[g_str] = _Di8DeviceHandle(info, dev_ptr)
            infos.append(info)

        return infos

    def handles(self) -> list[_Di8DeviceHandle]:
        return list(self._handles.values())

    def fermer(self) -> None:
        for h in list(self._handles.values()):
            h.fermer()
        self._handles.clear()
        if self._di_ptr:
            try:
                _com_method(self._di_ptr, 2, wintypes.ULONG)(self._di_ptr)
            except Exception:
                pass
            self._di_ptr = None


# ==============================================================================
# BACKEND FALLBACK WINMM (SI DIRECTINPUT 8 INDISPONIBLE)
# ==============================================================================
class _WinMmDeviceHandle:
    def __init__(self, info: HotasDeviceInfo):
        self.info = info
        self.actifs: set[str] = set()
        self._axes_repos: dict[str, int] = {}
        self._ji = JOYINFOEX(dwSize=ctypes.sizeof(JOYINFOEX))

    def reinitialiser_repos_axes(self) -> None:
        self._axes_repos.clear()

    def lire_actifs(self, inclure_axes: bool = False) -> set[str] | None:
        self._ji.dwFlags = JOY_RETURNALL
        self._ji.dwButtons = 0
        self._ji.dwPOV = JOY_POVCENTERED
        if winmm.joyGetPosEx(self.info.joy_id, ctypes.byref(self._ji)) != JOYERR_NOERROR:
            return None
        actifs: set[str] = set()
        btns = int(self._ji.dwButtons)
        if btns:
            for bit in range(min(32, max(self.info.num_buttons, 32))):
                if btns & (1 << bit):
                    actifs.add(f"Joy_{bit + 1}")
        if self.info.num_povs > 0:
            actifs |= _decoder_pov_winmm(int(self._ji.dwPOV), 1)
        if inclure_axes:
            axes_vals = {
                "XAxis": int(self._ji.dwXpos) - 32768,
                "YAxis": int(self._ji.dwYpos) - 32768,
                "ZAxis": int(self._ji.dwZpos) - 32768,
                "RZAxis": int(self._ji.dwRpos) - 32768,
                "UAxis": int(self._ji.dwUpos) - 32768,
                "VAxis": int(self._ji.dwVpos) - 32768,
            }
            actifs |= _detecter_axes_en_butee(
                axes_vals,
                self._axes_repos,
                self.actifs,
                prefixe_pos="Pos_Joy_",
                prefixe_neg="Neg_Joy_",
                seuil_on=AXE_SEUIL_ON,
                seuil_off=AXE_SEUIL_OFF,
            )
        return actifs


def _lister_winmm(vp_vers_nom: dict, exclure_xinput: bool = False) -> list[HotasDeviceInfo]:
    res: list[HotasDeviceInfo] = []
    for jid in range(min(16, int(winmm.joyGetNumDevs()))):
        caps = JOYCAPSW()
        if winmm.joyGetDevCapsW(jid, ctypes.byref(caps), ctypes.sizeof(caps)) != JOYERR_NOERROR:
            continue
        ji = JOYINFOEX(dwSize=ctypes.sizeof(JOYINFOEX), dwFlags=JOY_RETURNALL)
        if winmm.joyGetPosEx(jid, ctypes.byref(ji)) != JOYERR_NOERROR:
            continue
        vid_hex = f"{caps.wMid:04X}"
        pid_hex = f"{caps.wPid:04X}"
        device_ids = identifiant_device_ed_depuis_vid_pid(vid_hex, pid_hex, vp_vers_nom)
        if exclure_xinput and _est_controleur_xinput_doublon(device_ids[0], vid_hex, pid_hex, caps.szPname):
            continue
        res.append(HotasDeviceInfo(
            joy_id=jid,
            vid=vid_hex,
            pid=pid_hex,
            device_ed=device_ids[0],
            device_ids=device_ids,
            product_name=device_ids[0],
            num_buttons=int(caps.wNumButtons),
            num_povs=1 if (caps.wCaps & JOYCAPS_HASPOV) else 0,
            instance_guid=f"WINMM_{jid}_{vid_hex}_{pid_hex}",
            backend="WinMM",
        ))
    return res


def lister_peripheriques_hotas() -> list[HotasDeviceInfo]:
    """Énumère tous les contrôleurs HOTAS / HOSAS / Joysticks / Manettes Xbox branchés (DI8 + XInput)."""
    _, vp_vers_nom = charger_device_mappings()
    xi = _XInputBackend()
    infos_xi = xi.scanner()
    exclure_xi = bool(infos_xi)

    di = _Di8Backend(vp_vers_nom)
    if di.initialiser():
        try:
            infos_di = di.scanner(exclure_xinput=exclure_xi)
        finally:
            di.fermer()
        return infos_di + infos_xi
    return _lister_winmm(vp_vers_nom, exclure_xinput=exclure_xi) + infos_xi


# ==============================================================================
# LISTENER ARRIÈRE-PLAN UNIFIÉ (DIRECTINPUT 8 + XINPUT XBOX + FALLBACK WINMM)
# ==============================================================================
class HotasListener:
    """Écoute tous les contrôleurs HOTAS/HOSAS et Manettes Xbox en arrière-plan (50 Hz, hot-plug auto)."""

    def __init__(self, periode_poll_s: float = 0.02):
        self.periode_poll_s = max(0.01, float(periode_poll_s))
        _, self._vp_vers_nom = charger_device_mappings()
        self._handles: list = []
        self._backend_actif = ""
        self._lock = threading.RLock()
        self._callbacks_down: list[Callable[[HotasButtonEvent], None]] = []
        self._callbacks_up: list[Callable[[HotasButtonEvent], None]] = []
        self._capture_queue: queue.Queue[HotasButtonEvent] | None = None
        self._nb_clients_axes: int = 0

        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._pret = threading.Event()
        self._running = False

    def demarrer(self) -> bool:
        """Démarre le thread d'écoute HOTAS + XInput (idempotent)."""
        if self._running and self._thread and self._thread.is_alive():
            return True
        self._stop_event.clear()
        self._pret.clear()
        self._running = True
        self._thread = threading.Thread(target=self._boucle_poll, name="OscarHotasListener", daemon=True)
        self._thread.start()
        return self._pret.wait(timeout=3.0)

    def arreter(self) -> None:
        """Arrête proprement le thread d'écoute et libère les interfaces DirectInput 8."""
        self._running = False
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._thread = None

    def activer_detection_axes(self, actif: bool) -> None:
        """Active/désactive la détection d'axes en « boutons de butée » (refcount thread-safe)."""
        with self._lock:
            if actif:
                self._nb_clients_axes += 1
                if self._nb_clients_axes == 1:
                    for h in self._handles:
                        h.reinitialiser_repos_axes()
            else:
                self._nb_clients_axes = max(0, self._nb_clients_axes - 1)

    def reinitialiser_repos_axes(self) -> None:
        """Recalibre la position de repos de tous les axes (ex. avant une nouvelle capture)."""
        with self._lock:
            for h in self._handles:
                h.reinitialiser_repos_axes()

    def _boucle_poll(self) -> None:
        di_backend = _Di8Backend(self._vp_vers_nom)
        xi_backend = _XInputBackend()
        utiliser_di8 = di_backend.initialiser()
        winmm_handles: dict[int, _WinMmDeviceHandle] = {}

        def _scanner():
            xi_backend.scanner()
            exclure_xi = xi_backend.a_des_manettes()
            xi_handles = xi_backend.handles()
            suffixe_xi = " + XInput" if exclure_xi else ""

            if utiliser_di8:
                di_backend.scanner(exclure_xinput=exclure_xi)
                with self._lock:
                    self._handles = di_backend.handles() + xi_handles
                    self._backend_actif = f"DirectInput8{suffixe_xi}"
            else:
                detectes = _lister_winmm(self._vp_vers_nom, exclure_xinput=exclure_xi)
                nouveaux = {}
                for d in detectes:
                    ex = winmm_handles.get(d.joy_id)
                    if ex and ex.info.vid == d.vid and ex.info.pid == d.pid:
                        ex.info = d
                        nouveaux[d.joy_id] = ex
                    else:
                        nouveaux[d.joy_id] = _WinMmDeviceHandle(d)
                winmm_handles.clear()
                winmm_handles.update(nouveaux)
                with self._lock:
                    self._handles = list(winmm_handles.values()) + xi_handles
                    self._backend_actif = f"WinMM{suffixe_xi}"

        try:
            _scanner()
            self._pret.set()
            dernier_scan = time.time()

            while not self._stop_event.is_set():
                try:
                    now = time.time()
                    if now - dernier_scan >= 4.0:
                        _scanner()
                        dernier_scan = now

                    with self._lock:
                        handles_snapshot = list(self._handles)
                        inclure_axes = self._nb_clients_axes > 0

                    for h in handles_snapshot:
                        nouveaux_actifs = h.lire_actifs(inclure_axes=inclure_axes)
                        if nouveaux_actifs is None:
                            continue

                        with self._lock:
                            anciens = h.actifs
                            if nouveaux_actifs == anciens:
                                continue
                            appuyes = nouveaux_actifs - anciens
                            relaches = anciens - nouveaux_actifs
                            h.actifs = nouveaux_actifs
                            cbs_down = list(self._callbacks_down)
                            cbs_up = list(self._callbacks_up)
                            cap_q = self._capture_queue

                        ts = time.time()
                        for k in sorted(appuyes):
                            ev = HotasButtonEvent(
                                device_ed=h.info.device_ed,
                                device_ids=list(h.info.device_ids),
                                vid=h.info.vid,
                                pid=h.info.pid,
                                product_name=h.info.product_name,
                                key_ed=k,
                                pressed=True,
                                timestamp=ts,
                                instance_guid=h.info.instance_guid,
                            )
                            if cap_q is not None:
                                try:
                                    cap_q.put_nowait(ev)
                                except Exception:
                                    pass
                            for cb in cbs_down:
                                try:
                                    cb(ev)
                                except Exception:
                                    pass

                        for k in sorted(relaches):
                            ev = HotasButtonEvent(
                                device_ed=h.info.device_ed,
                                device_ids=list(h.info.device_ids),
                                vid=h.info.vid,
                                pid=h.info.pid,
                                product_name=h.info.product_name,
                                key_ed=k,
                                pressed=False,
                                timestamp=ts,
                                instance_guid=h.info.instance_guid,
                            )
                            for cb in cbs_up:
                                try:
                                    cb(ev)
                                except Exception:
                                    pass
                except Exception as e_poll:
                    print(f"[HOTAS] Erreur temporaire de lecture ({type(e_poll).__name__}) — reprise automatique...")
                    dernier_scan = 0.0
                    self._stop_event.wait(0.5)
                    continue

                self._stop_event.wait(self.periode_poll_s)
        except Exception as e_fatal:
            print(f"[HOTAS] Erreur thread écoute HOTAS ({type(e_fatal).__name__}) : {e_fatal}")
        finally:
            self._pret.set()
            with self._lock:
                self._handles = []
                self._running = False
            if utiliser_di8:
                di_backend.fermer()

    # ------------------------------------------------------------------
    # API publique
    # ------------------------------------------------------------------
    @property
    def backend_actif(self) -> str:
        return self._backend_actif or "DirectInput8"

    def lister_peripheriques(self) -> list[HotasDeviceInfo]:
        with self._lock:
            return [h.info for h in self._handles]

    def est_bouton_presse(self, device_id: str, key_ed: str, instance_guid: str = "") -> bool:
        """Vérifie en temps réel si (device_id, key_ed) est actuellement enfoncé."""
        if not key_ed:
            return False
        dev_up = str(device_id or "").strip().upper()
        guid_req = str(instance_guid or "").strip().upper()
        with self._lock:
            for h in self._handles:
                if guid_req and h.info.instance_guid.upper() != guid_req:
                    continue
                if dev_up in ("", "*") or any(d.upper() == dev_up for d in h.info.device_ids):
                    if key_ed in h.actifs:
                        return True
        return False

    def ajouter_callback_down(self, cb: Callable[[HotasButtonEvent], None]) -> None:
        with self._lock:
            if cb not in self._callbacks_down:
                self._callbacks_down.append(cb)

    def retirer_callback_down(self, cb: Callable[[HotasButtonEvent], None]) -> None:
        with self._lock:
            if cb in self._callbacks_down:
                self._callbacks_down.remove(cb)

    def ajouter_callback_up(self, cb: Callable[[HotasButtonEvent], None]) -> None:
        with self._lock:
            if cb not in self._callbacks_up:
                self._callbacks_up.append(cb)

    def retirer_callback_up(self, cb: Callable[[HotasButtonEvent], None]) -> None:
        with self._lock:
            if cb in self._callbacks_up:
                self._callbacks_up.remove(cb)

    def capturer_prochain_bouton(self, timeout_s: float = 10.0, inclure_axes: bool = True) -> HotasButtonEvent | None:
        """Attend le prochain appui d'un bouton, POV, gâchette Xbox ou axe en butée."""
        if not self._running:
            self.demarrer()
        if inclure_axes:
            self.activer_detection_axes(True)
            self.reinitialiser_repos_axes()
        q: queue.Queue[HotasButtonEvent] = queue.Queue(maxsize=16)
        with self._lock:
            self._capture_queue = q
        try:
            return q.get(timeout=timeout_s)
        except queue.Empty:
            return None
        finally:
            with self._lock:
                if self._capture_queue is q:
                    self._capture_queue = None
            if inclure_axes:
                self.activer_detection_axes(False)


if __name__ == "__main__":
    print("=== TEST LIVE HOTAS DIRECTINPUT 8 + XINPUT XBOX (BOUTONS / POV / AXES EN BUTÉE) ===")
    listener = HotasListener()
    listener.demarrer()
    listener.activer_detection_axes(True)
    print(f"Backend actif : {listener.backend_actif}")
    for d in listener.lister_peripheriques():
        print(f"  • {d.product_name} | Elite='{d.device_ed}' (VID={d.vid} PID={d.pid}) | {d.num_buttons} btns, {d.num_povs} POV | {d.backend} | GUID={d.instance_guid[:14]}...")
    listener.ajouter_callback_down(lambda e: print(f"  [DOWN] {e.product_name} ({e.device_ed}) -> {e.key_ed}", flush=True))
    listener.ajouter_callback_up(lambda e: print(f"  [ UP ] {e.product_name} ({e.device_ed}) -> {e.key_ed}", flush=True))
    try:
        time.sleep(15)
    except KeyboardInterrupt:
        pass
    listener.activer_detection_axes(False)
    listener.arreter()
