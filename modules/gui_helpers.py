"""Fonctions métier pour le paramétreur graphique IA_Elite (détections auto, tests, .vap, i18n)."""

import asyncio
import ctypes
import glob
import json
import os
import re
import struct
import subprocess
import tempfile
import threading
import unicodedata
import webbrowser
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from urllib.parse import urlparse

import requests

from modules.config_loader import (
    BASE_DIR,
    DOSSIER_DATA,
    FICHIER_COMMANDES,
    FICHIER_FLOTTE,
    FICHIER_I18N_GUI,
    FICHIER_PERSONNALITES,
    HEADERS_HTTP,
    ecrire_json_atomique,
    valider_chemin_voiceattack,
)

COMMANDES_SYSTEME_VA = {"com_ia_on", "com_ia_off", "oscar", "termine", "terminé", "*termine", "*terminé"}

# Numéros de pages exacts dans DOCUMENTATION_FR.pdf (v18.0 — 43 pages)
PAGES_DOC_FR = {
    "Sec. 1.2": 6,
    "Sec. 3.1": 21,
    "Sec. 3.2": 24,
    "Sec. 3.3": 25,
    "Sec. 3.4": 27,
    "Sec. 3.5": 29,
    "Sec. 3.6": 30,
    "Sec. 3.7": 33,
    "Sec. 3.8": 34,
}


def centrer_sur_parent(win, parent) -> None:
    """Centre une fenêtre pop-up sur la fenêtre parente (et évite qu'elle s'ouvre en haut à gauche)."""
    try:
        win.update_idletasks()
        pw = parent.winfo_width() or 1160
        ph = parent.winfo_height() or 770
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        w = win.winfo_width() or win.winfo_reqwidth()
        h = win.winfo_height() or win.winfo_reqheight()
        x = max(20, px + (pw - w) // 2)
        y = max(20, py + (ph - h) // 2)
        win.geometry(f"+{x}+{y}")
    except Exception:
        pass


def nettoyer_queue_technique_prompt(prompt: str) -> str:
    """Retire l'ancienne queue technique ([MODE_DICTEE] / [MODE_EPELLATION]) pour un affichage propre.

    Ces règles techniques sont déjà injectées automatiquement par oscar_brain.py.
    """
    if not prompt:
        return ""
    idx = prompt.find("Si le Commandant demande à écrire")
    if idx != -1:
        return prompt[:idx].strip()
    return prompt.strip()


def normaliser_simple(texte: str) -> str:
    """Normalise un texte (sans accents, minuscules, espaces propres)."""
    if not texte:
        return ""
    sans_acc = "".join(c for c in unicodedata.normalize("NFD", str(texte)) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", sans_acc.lower().replace("-", " ")).strip()


APP_USER_MODEL_ID = "BarbareDarko.IA_Elite.v18"


def definir_app_user_model_id() -> None:
    """Détache le processus Python de l'icône générique Python dans la barre des tâches Windows."""
    if os.name != "nt":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except Exception:
        pass


# Appelé dès l'import du module (avant la création de tk.Tk()) pour toutes les interfaces IA_Elite
definir_app_user_model_id()


def activer_barre_titre_sombre(tk_window) -> None:
    """Active la barre de titre sombre native Windows 10/11 (DWM) et applique l'icône IA_Elite (titre + barre des tâches)."""
    if os.name != "nt":
        return
    ico = BASE_DIR / "installer" / "ia_elite.ico"
    if ico.is_file():
        try:
            tk_window.iconbitmap(default=str(ico))
        except Exception:
            pass
    try:
        tk_window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(tk_window.winfo_id())
        if not hwnd:
            hwnd = tk_window.winfo_id()

        # Force les icônes ICON_BIG (barre des tâches / Alt+Tab) et ICON_SMALL (barre de titre) sur le vrai HWND
        if ico.is_file():
            try:
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                WM_SETICON = 0x0080
                ICON_SMALL = 0
                ICON_BIG = 1
                user32 = ctypes.windll.user32
                user32.LoadImageW.restype = ctypes.c_void_p
                user32.LoadImageW.argtypes = [
                    ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
                    ctypes.c_int, ctypes.c_int, ctypes.c_uint,
                ]
                user32.SendMessageW.argtypes = [
                    ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p,
                ]
                hicon_big = user32.LoadImageW(None, str(ico), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
                hicon_small = user32.LoadImageW(None, str(ico), IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                if hicon_big:
                    user32.SendMessageW(ctypes.c_void_p(hwnd), WM_SETICON, ctypes.c_void_p(ICON_BIG), ctypes.c_void_p(hicon_big))
                if hicon_small:
                    user32.SendMessageW(ctypes.c_void_p(hwnd), WM_SETICON, ctypes.c_void_p(ICON_SMALL), ctypes.c_void_p(hicon_small))
                # Conserve les handles sur la fenêtre pour éviter toute libération prématurée
                tk_window._ia_elite_hicons = (hicon_big, hicon_small)
            except Exception:
                pass

        valeur = ctypes.c_int(1)
        # 20 = Windows 11 / 10 2004+, 19 = Windows 10 1903
        for attr in (20, 19):
            res = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                ctypes.c_void_p(hwnd), ctypes.c_int(attr), ctypes.byref(valeur), ctypes.sizeof(valeur)
            )
            if res == 0:
                break
    except Exception:
        pass


def amener_au_premier_plan(tk_window, delai_release_ms: int = 700) -> None:
    """Amène proprement une fenêtre Tkinter au premier plan sans la laisser bloquée en topmost."""
    try:
        tk_window.deiconify()
        tk_window.lift()
        tk_window.attributes("-topmost", True)
        tk_window.focus_force()
        if os.name == "nt":
            try:
                hwnd = ctypes.windll.user32.GetParent(tk_window.winfo_id()) or tk_window.winfo_id()
                ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(hwnd))
            except Exception:
                pass
        tk_window.after(delai_release_ms, lambda: tk_window.winfo_exists() and tk_window.attributes("-topmost", False))
    except Exception:
        pass


def charger_i18n_gui() -> dict:
    """Charge le fichier de libellés externalisés (gui_fr.json)."""
    if FICHIER_I18N_GUI.exists():
        try:
            with open(FICHIER_I18N_GUI, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def charger_personnalites() -> list[dict]:
    """Charge le catalogue de personnalités depuis personnalites.json (fallback depuis BASE_DIR/data)."""
    for chemin in (FICHIER_PERSONNALITES, BASE_DIR / "data" / "personnalites.json"):
        if chemin.exists():
            try:
                with open(chemin, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    profils = data.get("profils", [])
                    if isinstance(profils, list) and profils:
                        return profils
            except Exception:
                pass
    return [
        {
            "id": "oscar_sarcastique",
            "nom": "Oscar — Sarcastique & cynique (défaut)",
            "builtin": True,
            "prompt": "Tu es {NOM_IA}, copilote IA sarcastique et concis (1 à 2 phrases max).",
        }
    ]


def sauvegarder_personnalites(profils: list[dict]) -> None:
    """Sauvegarde le catalogue de personnalités de façon atomique."""
    ecrire_json_atomique(FICHIER_PERSONNALITES, {"profils": profils}, backup=True)


def _trouver_navigateur_pdf() -> str | None:
    """Localise un navigateur Windows supportant l'ancre PDF #page=N (Edge, Chrome, Firefox)."""
    if os.name != "nt":
        return None
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    lad = os.environ.get("LOCALAPPDATA", "")
    candidats = [
        Path(pf86) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        Path(pf) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        Path(pf) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(pf86) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(lad) / "Google" / "Chrome" / "Application" / "chrome.exe" if lad else None,
        Path(pf) / "Mozilla Firefox" / "firefox.exe",
    ]
    for c in candidats:
        if c and c.is_file():
            return str(c)
    return None


def ouvrir_documentation(section_label: str = "") -> tuple[bool, str]:
    """Ouvre la documentation utilisateur FR (PDF à la page exacte #page=N via navigateur, fallback os.startfile)."""
    pdf = BASE_DIR / "DOCUMENTATION_FR.pdf"
    if pdf.exists():
        page = PAGES_DOC_FR.get(section_label)
        if page:
            # Passe directement par le navigateur pour éviter que Windows ShellExecute/webbrowser ne strippe #page=N
            # (?p=N évite aussi à Edge de rouvrir la dernière page mémorisée en cache)
            url = f"{pdf.resolve().as_uri()}?p={page}#page={page}"
            nav = _trouver_navigateur_pdf()
            if nav:
                try:
                    subprocess.Popen([nav, url])
                    return True, f"{pdf.name} (p. {page})"
                except Exception:
                    pass
            try:
                if webbrowser.open(url):
                    return True, f"{pdf.name} (p. {page})"
            except Exception:
                pass
        try:
            os.startfile(str(pdf))
            return True, pdf.name
        except Exception as e:
            return False, str(e)
    md = BASE_DIR / "DOCUMENTATION_FR.md"
    if md.exists():
        try:
            os.startfile(str(md))
            return True, md.name
        except Exception as e:
            return False, str(e)
    return False, "Documentation introuvable dans le dossier du programme."


def detecter_gpu_nvidia() -> tuple[bool, str]:
    """Détecte la présence d'une carte graphique NVIDIA compatible CUDA."""
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=3, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if res.returncode == 0 and res.stdout.strip():
            nom = res.stdout.strip().splitlines()[0].strip()
            return True, f"NVIDIA CUDA ({nom})"
    except Exception:
        pass
    return False, "Mode CPU (aucun GPU NVIDIA détecté)"


def ouvrir_dossier_explorateur(chemin: str) -> tuple[bool, str]:
    """Ouvre un dossier dans l'Explorateur Windows."""
    cible = Path(os.path.expandvars(str(chemin or "")))
    if not cible.exists():
        return False, f"Dossier introuvable : {cible}"
    try:
        os.startfile(str(cible))
        return True, str(cible)
    except Exception as e:
        return False, str(e)


# ==============================================================================
# DÉTECTIONS AUTOMATIQUES (CHEMINS, CMDR, SYSTÈME, VAISSEAUX)
# ==============================================================================
def _obtenir_dossier_saved_games() -> Path | None:
    """Récupère le vrai chemin Windows de 'Saved Games' (y compris si déplacé sur un autre disque)."""
    if os.name == "nt":
        try:
            class GUID(ctypes.Structure):
                _fields_ = [
                    ("Data1", ctypes.c_ulong),
                    ("Data2", ctypes.c_ushort),
                    ("Data3", ctypes.c_ushort),
                    ("Data4", ctypes.c_ubyte * 8),
                ]

            # FOLDERID_SavedGames = {4C5C32FF-BB9D-43b0-B5B4-2D72E54EAAA4}
            guid = GUID(0x4C5C32FF, 0xBB9D, 0x43B0, (ctypes.c_ubyte * 8)(0xB5, 0xB4, 0x2D, 0x72, 0xE5, 0x4E, 0xAA, 0xA4))
            p_path = ctypes.c_wchar_p()
            hr = ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(p_path))
            if hr == 0 and p_path.value:
                res = Path(p_path.value)
                ctypes.windll.ole32.CoTaskMemFree(p_path)
                return res
        except Exception:
            pass
    return None


def detecter_dossier_journaux_ed() -> str | None:
    """Cherche automatiquement le dossier des journaux Elite Dangerous."""
    candidats = []
    sg = _obtenir_dossier_saved_games()
    if sg:
        candidats.append(sg / "Frontier Developments" / "Elite Dangerous")
    home = Path.home()
    candidats.extend([
        home / "Saved Games" / "Frontier Developments" / "Elite Dangerous",
        home / "Parties enregistrées" / "Frontier Developments" / "Elite Dangerous",
    ])
    for c in candidats:
        if c.is_dir():
            return str(c)
    return None


def detecter_voiceattack() -> str | None:
    """Cherche automatiquement VoiceAttack.exe via emplacements classiques et registre Steam."""
    candidats = [
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\VoiceAttack\VoiceAttack.exe"),
        Path(r"C:\Program Files\Steam\steamapps\common\VoiceAttack\VoiceAttack.exe"),
        Path(r"C:\Program Files (x86)\VoiceAttack\VoiceAttack.exe"),
        Path(r"C:\Program Files\VoiceAttack\VoiceAttack.exe"),
    ]
    # Lecture du registre Steam (si installé ailleurs que C:)
    if os.name == "nt":
        try:
            import winreg
            for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                for subkey in (r"Software\Valve\Steam", r"SOFTWARE\WOW6432Node\Valve\Steam"):
                    try:
                        with winreg.OpenKey(hive, subkey) as k:
                            steam_path, _ = winreg.QueryValueEx(k, "SteamPath")
                            if steam_path:
                                candidats.append(Path(steam_path) / "steamapps" / "common" / "VoiceAttack" / "VoiceAttack.exe")
                    except OSError:
                        pass
        except Exception:
            pass

    for c in candidats:
        if valider_chemin_voiceattack(str(c)):
            return str(c)
    return None


def _lister_journaux_recents(dossier_journaux: str, limite: int = 8) -> list[str]:
    dossier = os.path.expandvars(str(dossier_journaux or ""))
    if not dossier or not os.path.isdir(dossier):
        return []
    fichiers = sorted(glob.glob(os.path.join(dossier, "Journal.*.log")), key=os.path.getmtime, reverse=True)
    return fichiers[:limite]


def detecter_infos_journaux_ed(dossier_journaux: str) -> dict:
    """Extrait nom CMDR, système actuel et codes internes des vaisseaux depuis les journaux ED et le cache flotte."""
    info = {"cmdr": "", "systeme": "", "vaisseaux": set()}
    for chemin in _lister_journaux_recents(dossier_journaux, limite=25):
        try:
            with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
                for ligne in reversed(f.readlines()):
                    ligne = ligne.strip()
                    if not ligne.startswith("{"):
                        continue
                    try:
                        evt = json.loads(ligne)
                    except Exception:
                        continue
                    ev = evt.get("event", "")
                    if not info["cmdr"] and ev in ("Commander", "LoadGame"):
                        nom = evt.get("Name") or evt.get("Commander")
                        if nom:
                            info["cmdr"] = str(nom).strip()
                    if not info["systeme"] and ev in ("Location", "FSDJump", "CarrierJump"):
                        sys_nom = evt.get("StarSystem")
                        if sys_nom:
                            info["systeme"] = str(sys_nom).strip()
                    if ev in ("LoadGame", "Loadout", "ShipyardSwap"):
                        ship = evt.get("Ship") or evt.get("ShipType")
                        if ship and "suit" not in str(ship).lower() and "fighter" not in str(ship).lower():
                            info["vaisseaux"].add(str(ship).lower().strip())
                    elif ev == "StoredShips":
                        for grp in ("ShipsHere", "ShipsRemote"):
                            for s in evt.get(grp, []):
                                st = s.get("ShipType")
                                if st:
                                    info["vaisseaux"].add(str(st).lower().strip())
        except Exception:
            continue

    # Complète avec le cache local de flotte s'il existe
    if FICHIER_FLOTTE.exists():
        try:
            flotte = json.loads(FICHIER_FLOTTE.read_text(encoding="utf-8"))
            for v in flotte.get("vaisseaux_stockes", []):
                m = v.get("modele_brut") or v.get("ShipType")
                if m:
                    info["vaisseaux"].add(str(m).lower().strip())
        except Exception:
            pass
    return info


# ==============================================================================
# TESTS EN DIRECT (OPENAI, EDSM, OLLAMA, VOIX EDGE-TTS)
# ==============================================================================
def tester_cle_openai(cle: str) -> tuple[bool, str]:
    """Teste la validité d'une clé API OpenAI via un appel léger /v1/models."""
    cle = (cle or "").strip()
    if not cle or "VOTRE_CLE" in cle:
        return False, "Clé vide ou non renseignée."
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {cle}", **HEADERS_HTTP},
            timeout=6,
        )
        if r.status_code == 200:
            return True, "Clé valide"
        if r.status_code == 401:
            return False, "Clé refusée (401)"
        return False, f"Réponse HTTP {r.status_code}"
    except Exception as e:
        return False, f"Erreur réseau ({type(e).__name__})"


def tester_cle_edsm(cle: str, cmdr: str) -> tuple[bool, str]:
    """Teste la connexion EDSM sans jamais exposer la clé dans les messages d'erreur."""
    cle = (cle or "").strip()
    cmdr = (cmdr or "").strip()
    if not cle or not cmdr:
        return False, "Renseignez la clé EDSM et le nom CMDR."
    try:
        r = requests.get(
            "https://www.edsm.net/api-logs-v1/get-position",
            params={"commanderName": cmdr, "apiKey": cle},
            headers=HEADERS_HTTP,
            timeout=6,
        )
        data = r.json()
        if data.get("msgnum") == 100:
            sys_nom = data.get("system") or "OK"
            return True, f"Connecté ({sys_nom})"
        return False, data.get("msg") or f"Refus EDSM (code {data.get('msgnum', '?')})"
    except Exception as e:
        return False, f"EDSM injoignable ({type(e).__name__})"


def tester_ollama_local(url_base: str) -> tuple[bool, str, list[str]]:
    """Teste la disponibilité d'Ollama local et renvoie les modèles installés."""
    url_base = (url_base or "http://127.0.0.1:11434").strip().rstrip("/")
    parsed = urlparse(url_base)
    if (parsed.hostname or "").lower() not in ("127.0.0.1", "localhost", "::1"):
        return False, "URL distante bloquée par sécurité.", []
    try:
        r = requests.get(f"{url_base}/api/tags", timeout=3)
        if r.status_code != 200:
            return False, f"Ollama HTTP {r.status_code}", []
        modeles = [m.get("name", "") for m in r.json().get("models", []) if m.get("name")]
        return True, f"Ollama actif ({len(modeles)} modèle(s))", modeles
    except Exception:
        return False, "Ollama hors ligne ou non installé.", []


def tester_voix_edge_tts(voix: str, vitesse: str, nom_ia: str, on_done=None) -> None:
    """Joue un aperçu vocal asynchrone avec Edge-TTS sans bloquer l'interface tkinter."""
    def _worker():
        tmp_mp3 = None
        try:
            import edge_tts

            phrase = f"Systèmes en ligne, Commandant. {nom_ia or 'Votre copilote'} est prêt à décoller."
            fd, tmp_mp3 = tempfile.mkstemp(prefix="ia_elite_preview_", suffix=".mp3")
            os.close(fd)

            async def _gen():
                comm = edge_tts.Communicate(phrase, voice=voix, rate=vitesse)
                await comm.save(tmp_mp3)

            asyncio.run(_gen())

            # Lecture légère via Windows MediaPlayer PowerShell (zéro dépendance supplémentaire)
            ps = (
                "Add-Type -AssemblyName presentationCore; "
                "$p = New-Object System.Windows.Media.MediaPlayer; "
                f"$p.Open([Uri]'{tmp_mp3}'); $p.Play(); "
                "Start-Sleep -Milliseconds 300; "
                "while ($p.Position -lt $p.NaturalDuration.TimeSpan -and $p.NaturalDuration.HasTimeSpan) { Start-Sleep -Milliseconds 150 }; "
                "$p.Close()"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                timeout=15,
                check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if on_done:
                on_done(True, "Aperçu terminé.")
        except Exception as e:
            if on_done:
                on_done(False, f"Échec aperçu vocal ({type(e).__name__})")
        finally:
            if tmp_mp3 and os.path.exists(tmp_mp3):
                try:
                    os.remove(tmp_mp3)
                except Exception:
                    pass

    threading.Thread(target=_worker, daemon=True).start()


# ==============================================================================
# LECTURE SEULE D'UN PROFIL VOICEATTACK (.vap) POUR VÉRIFICATION / IMPORT
# ==============================================================================
def extraire_commandes_vap(chemin_vap: str) -> tuple[bool, list[str], str]:
    """Extrait les noms de commandes d'un fichier .vap en lecture seule (XML ou binaire compressé)."""
    p = Path(chemin_vap)
    if not p.is_file():
        return False, [], "Fichier .vap introuvable."
    try:
        raw = p.read_bytes()
    except Exception as e:
        return False, [], f"Impossible de lire le fichier ({type(e).__name__})."

    texte_xml = None
    if raw.startswith(b"\xed\x9d"):
        try:
            decomp = zlib.decompressobj(-15)
            data = decomp.decompress(raw, 50_000_000)
            if b"<Profile" in data[:500] or b"<?xml" in data[:200]:
                texte_xml = data.decode("utf-8", errors="replace")
            else:
                # Extraction heuristique de chaînes lisibles depuis flux .NET binaire si non-XML
                return _extraire_commandes_flux_binaire(data)
        except Exception as e:
            return False, [], f"Échec décompression .vap ({type(e).__name__})."
    elif raw.startswith(b"<?xml") or b"<Profile" in raw[:500]:
        texte_xml = raw.decode("utf-8", errors="replace")
    else:
        return _extraire_commandes_flux_binaire(raw)

    commandes = []
    vus = set()
    try:
        root = ET.fromstring(texte_xml)
        for cmd in root.findall(".//Command"):
            el = cmd.find("CommandString")
            if el is None:
                el = cmd.find("Name")
            if el is not None and el.text:
                # VoiceAttack sépare parfois les variantes par ';'
                for part in el.text.split(";"):
                    nom = part.strip()
                    cle = normaliser_simple(nom)
                    if nom and cle and cle not in COMMANDES_SYSTEME_VA and cle not in vus:
                        vus.add(cle)
                        commandes.append(nom)
        return True, commandes, f"{len(commandes)} commande(s) détectée(s) dans {p.name}."
    except Exception as e:
        return False, [], f"XML .vap illisible ({type(e).__name__})."


def _extraire_commandes_flux_binaire(data: bytes) -> tuple[bool, list[str], str]:
    """Extrait les noms de commandes depuis un profil .vap binaire natif VoiceAttack (.NET DeflateStream)."""
    try:
        # 1. Méthode native binaire VoiceAttack : longueur uint32_le + UTF-8 + 8 octets + \x20\x00\x00\x00\x8c\x00\x00\x00
        marker = b"\x20\x00\x00\x00\x8c\x00\x00\x00"
        cmds, vus = [], set()
        pos = 0
        while True:
            idx = data.find(marker, pos)
            if idx == -1:
                break
            pos = idx + 1
            end_str = idx - 8
            if end_str < 4:
                continue
            for length in range(2, min(300, end_str - 3)):
                start_len = end_str - length - 4
                if struct.unpack("<I", data[start_len:start_len + 4])[0] == length:
                    try:
                        s = data[start_len + 4:end_str].decode("utf-8")
                        if s.isprintable() and any(c.isalpha() for c in s):
                            for part in s.split(";"):
                                nom = part.strip()
                                cle = normaliser_simple(nom)
                                if nom and cle and cle not in COMMANDES_SYSTEME_VA and cle not in vus:
                                    vus.add(cle)
                                    cmds.append(nom)
                            break
                    except UnicodeDecodeError:
                        pass
        if cmds:
            return True, cmds, f"{len(cmds)} commande(s) extraites du profil .vap binaire."

        # 2. Fallback XML embarqué
        txt = data.decode("utf-8", errors="ignore")
        trouvees = re.findall(r"<CommandString>([^<]{2,80})</CommandString>", txt)
        if trouvees:
            res, vus2 = [], set()
            for raw_cmd in trouvees:
                for part in raw_cmd.split(";"):
                    nom = part.strip()
                    cle = normaliser_simple(nom)
                    if nom and cle not in COMMANDES_SYSTEME_VA and cle not in vus2:
                        vus2.add(cle)
                        res.append(nom)
            return True, res, f"{len(res)} commande(s) extraites."
        return False, [], "Aucune commande reconnue dans ce fichier .vap."
    except Exception as e:
        return False, [], f"Analyse binaire impossible ({type(e).__name__})."


def charger_commandes_vaisseau() -> list[str]:
    """Lit commandes_vaisseau.txt (fallback sur BASE_DIR/data/commandes_vaisseau.txt)."""
    for chemin in (FICHIER_COMMANDES, BASE_DIR / "data" / "commandes_vaisseau.txt"):
        if chemin.exists():
            try:
                with open(chemin, "r", encoding="utf-8") as f:
                    return [l.strip() for l in f if l.strip()]
            except Exception:
                pass
    return []


def sauvegarder_commandes_vaisseau(commandes: list[str]) -> None:
    """Sauvegarde commandes_vaisseau.txt de manière atomique avec backup .bak."""
    import shutil
    FICHIER_COMMANDES.parent.mkdir(parents=True, exist_ok=True)
    if FICHIER_COMMANDES.exists():
        try:
            shutil.copy2(FICHIER_COMMANDES, FICHIER_COMMANDES.with_suffix(".txt.bak"))
        except Exception:
            pass
    tmp = FICHIER_COMMANDES.with_suffix(".txt.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for cmd in commandes:
            c = cmd.strip()
            if c:
                f.write(c + "\n")
    os.replace(tmp, FICHIER_COMMANDES)
