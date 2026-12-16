"""Module de synthèse vocale hybride (Microsoft Edge-TTS Cloud OU Piper TTS 100 % Local < 150 ms).

- Mode Edge-TTS : lecture native WinMM MCI, cache court, retry auto & pipelining multi-phrases.
- Mode Piper Local (optionnel, 0 réseau, 0 VRAM) : processus Piper résident en RAM (--json-input),
  cache court, lecture WAV directe via sounddevice (Barge-in < 30 ms) et repli auto vers Edge-TTS.
"""

import asyncio
import atexit
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
import ctypes
import io
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
import wave
import zipfile

import edge_tts
import numpy as np
import requests
import sounddevice as sd

from modules.config_loader import (
    DOSSIER_TTS_LOCAL,
    HEADERS_HTTP,
    TTS_MOTEUR,
    VITESSE_SCIENTIFIQUE,
    VOIX_LOCALE,
    VOIX_NEURALE,
    VOIX_SCIENTIFIQUE_EDGE,
    VOIX_SCIENTIFIQUE_LOCALE,
    VOIX_SCIENTIFIQUE_MODE,
    VOIX_VITESSE,
)

# Source officielle du binaire Windows x64 Piper (zéro dépendance Python/ONNX pip)
PIPER_WINDOWS_ZIP_URL = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip"
_HF_PIPER_FR = "https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR"
_HF_PIPER_EN_GB = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB"
_HF_PIPER_EN_US = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US"

VOIX_PIPER_FR: dict[str, dict] = {
    "fr_FR-tom-medium": {
        "label": "fr_FR-tom-medium  (Homme — France, naturel — recommandé)",
        "fichier": "fr_FR-tom-medium.onnx",
        "url_onnx": f"{_HF_PIPER_FR}/tom/medium/fr_FR-tom-medium.onnx",
        "url_json": f"{_HF_PIPER_FR}/tom/medium/fr_FR-tom-medium.onnx.json",
        "speaker_id": None,
    },
    "fr_FR-upmc-medium#pierre": {
        "label": "fr_FR-upmc-medium#pierre  (Homme — Pierre, clair & dynamique)",
        "fichier": "fr_FR-upmc-medium.onnx",
        "url_onnx": f"{_HF_PIPER_FR}/upmc/medium/fr_FR-upmc-medium.onnx",
        "url_json": f"{_HF_PIPER_FR}/upmc/medium/fr_FR-upmc-medium.onnx.json",
        "speaker_id": 1,
    },
    "fr_FR-gilles-low": {
        "label": "fr_FR-gilles-low  (Homme — France, ultra-léger)",
        "fichier": "fr_FR-gilles-low.onnx",
        "url_onnx": f"{_HF_PIPER_FR}/gilles/low/fr_FR-gilles-low.onnx",
        "url_json": f"{_HF_PIPER_FR}/gilles/low/fr_FR-gilles-low.onnx.json",
        "speaker_id": None,
    },
    "fr_FR-siwis-medium": {
        "label": "fr_FR-siwis-medium  (Femme — France, naturelle)",
        "fichier": "fr_FR-siwis-medium.onnx",
        "url_onnx": f"{_HF_PIPER_FR}/siwis/medium/fr_FR-siwis-medium.onnx",
        "url_json": f"{_HF_PIPER_FR}/siwis/medium/fr_FR-siwis-medium.onnx.json",
        "speaker_id": None,
    },
    "fr_FR-upmc-medium#jessica": {
        "label": "fr_FR-upmc-medium#jessica  (Femme — Jessica, expressive)",
        "fichier": "fr_FR-upmc-medium.onnx",
        "url_onnx": f"{_HF_PIPER_FR}/upmc/medium/fr_FR-upmc-medium.onnx",
        "url_json": f"{_HF_PIPER_FR}/upmc/medium/fr_FR-upmc-medium.onnx.json",
        "speaker_id": 0,
    },
}

VOIX_PIPER_EN: dict[str, dict] = {
    "en_GB-alan-medium": {
        "label": "en_GB-alan-medium  (Male — British, natural — recommended)",
        "fichier": "en_GB-alan-medium.onnx",
        "url_onnx": f"{_HF_PIPER_EN_GB}/alan/medium/en_GB-alan-medium.onnx",
        "url_json": f"{_HF_PIPER_EN_GB}/alan/medium/en_GB-alan-medium.onnx.json",
        "speaker_id": None,
    },
    "en_GB-northern_english_male-medium": {
        "label": "en_GB-northern_english_male-medium  (Male — British North, crisp)",
        "fichier": "en_GB-northern_english_male-medium.onnx",
        "url_onnx": f"{_HF_PIPER_EN_GB}/northern_english_male/medium/en_GB-northern_english_male-medium.onnx",
        "url_json": f"{_HF_PIPER_EN_GB}/northern_english_male/medium/en_GB-northern_english_male-medium.onnx.json",
        "speaker_id": None,
    },
    "en_US-ryan-medium": {
        "label": "en_US-ryan-medium  (Male — US, clear & dynamic)",
        "fichier": "en_US-ryan-medium.onnx",
        "url_onnx": f"{_HF_PIPER_EN_US}/ryan/medium/en_US-ryan-medium.onnx",
        "url_json": f"{_HF_PIPER_EN_US}/ryan/medium/en_US-ryan-medium.onnx.json",
        "speaker_id": None,
    },
    "en_US-lessac-medium": {
        "label": "en_US-lessac-medium  (Female — US, clear & natural)",
        "fichier": "en_US-lessac-medium.onnx",
        "url_onnx": f"{_HF_PIPER_EN_US}/lessac/medium/en_US-lessac-medium.onnx",
        "url_json": f"{_HF_PIPER_EN_US}/lessac/medium/en_US-lessac-medium.onnx.json",
        "speaker_id": None,
    },
}

VOIX_PIPER_TOUTES: dict[str, dict] = {**VOIX_PIPER_FR, **VOIX_PIPER_EN}


def obtenir_voix_piper_langue(langue: str | None = None) -> dict[str, dict]:
    """Retourne le dictionnaire des voix Piper pour la langue active ('en' ou 'fr')."""
    from modules.i18n import est_en
    if langue is not None:
        return VOIX_PIPER_EN if str(langue).lower().startswith("en") else VOIX_PIPER_FR
    return VOIX_PIPER_EN if est_en() else VOIX_PIPER_FR

_verrou_parole = threading.Lock()
_verrou_etat = threading.Lock()
_en_train_de_parler = False
_process_audio_actif = None
_id_parole = 0

# Cache mémoire borné pour les phrases courtes récurrentes ("C'est fait !", "Oui Commandant ?", etc.)
_CACHE_TTS_MAX_ENTREES = 64
_CACHE_TTS_MAX_CHARS = 120
_cache_mp3: OrderedDict[tuple[str, str, str], bytes] = OrderedDict()
_cache_wav_local: OrderedDict[tuple[str, str, str], bytes] = OrderedDict()
_verrou_cache = threading.Lock()


# ==============================================================================
# MOTEUR LOCAL PIPER TTS (OPTIONNEL, HORS-LIGNE, < 150 MS, 0 VRAM)
# ==============================================================================
def _vitesse_vers_length_scale(vitesse: str) -> float:
    """Convertit une vitesse Edge ('+8%', '-10%') en length_scale Piper (1.0 = normal, <1 = plus rapide)."""
    try:
        pct = float(str(vitesse or "+0%").replace("%", "").replace("+", "").strip())
    except Exception:
        pct = 0.0
    facteur = max(0.60, min(1.80, 1.0 + pct / 100.0))
    return round(max(0.55, min(1.65, 1.0 / facteur)), 3)


def _chemin_piper_exe(dossier_base: Path | None = None) -> Path:
    base = Path(dossier_base or DOSSIER_TTS_LOCAL)
    candidat_1 = base / "piper" / "piper.exe"
    if candidat_1.is_file():
        return candidat_1
    candidat_2 = base / "piper" / "piper" / "piper.exe"
    if candidat_2.is_file():
        return candidat_2
    return candidat_1


def _chemins_voix_piper(voix_id: str, dossier_base: Path | None = None) -> tuple[Path, Path, int | None]:
    base = Path(dossier_base or DOSSIER_TTS_LOCAL) / "voices"
    meta = VOIX_PIPER_TOUTES.get(voix_id)
    if meta:
        onnx = base / meta["fichier"]
        return onnx, Path(str(onnx) + ".json"), meta.get("speaker_id")
    # Tolère aussi une voix .onnx personnalisée déposée manuellement dans voices/
    nom = str(voix_id or "fr_FR-tom-medium").split("#", 1)[0].strip()
    if not nom.endswith(".onnx"):
        nom = f"{nom}.onnx"
    onnx = base / nom
    return onnx, Path(str(onnx) + ".json"), None


def etat_tts_local(voix_id: str | None = None, dossier_base: Path | None = None) -> dict:
    """Retourne l'état d'installation du binaire Piper et de la voix locale demandée."""
    vid = str(voix_id or VOIX_LOCALE or "fr_FR-tom-medium").strip()
    p_exe = _chemin_piper_exe(dossier_base)
    onnx, cfg_json, spk = _chemins_voix_piper(vid, dossier_base)
    moteur_ok = p_exe.is_file()
    voix_ok = onnx.is_file() and cfg_json.is_file() and onnx.stat().st_size > 100_000
    return {
        "voix_id": vid,
        "moteur_ok": moteur_ok,
        "voix_ok": voix_ok,
        "pret": bool(moteur_ok and voix_ok),
        "piper_exe": p_exe,
        "modele_onnx": onnx,
        "speaker_id": spk,
    }


def _telecharger_fichier_atomique(url: str, dest: Path, on_progress=None, timeout: int = 120) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    try:
        with requests.get(url, headers=HEADERS_HTTP, stream=True, timeout=timeout) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length") or 0)
            recu = 0
            dernier_pct = -1
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(chunk_size=131072):
                    if not chunk:
                        continue
                    f.write(chunk)
                    recu += len(chunk)
                    if on_progress and total > 0:
                        pct = min(100, int(recu * 100 / total))
                        if pct != dernier_pct:
                            dernier_pct = pct
                            try:
                                on_progress(pct)
                            except Exception:
                                pass
        os.replace(tmp, dest)
    except Exception:
        try:
            if tmp.exists():
                tmp.unlink()
        except Exception:
            pass
        raise


def telecharger_moteur_piper(dossier_base: Path | None = None, on_status=None) -> tuple[bool, str]:
    """Télécharge et extrait le binaire officiel Piper Windows x64 (21 Mo, anti-ZipSlip)."""
    base = Path(dossier_base or DOSSIER_TTS_LOCAL)
    if _chemin_piper_exe(base).is_file():
        return True, "Moteur Piper déjà installé."
    base.mkdir(parents=True, exist_ok=True)
    zip_path = base / "piper_windows_amd64.zip"
    cible_dir = (base / "piper").resolve()
    try:
        if on_status:
            on_status("Téléchargement du moteur Piper (21 Mo)...")
        _telecharger_fichier_atomique(
            PIPER_WINDOWS_ZIP_URL,
            zip_path,
            on_progress=(lambda p: on_status(f"Téléchargement moteur Piper : {p} %")) if on_status else None,
        )
        if on_status:
            on_status("Extraction de Piper...")
        cible_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            for info in zf.infolist():
                nom = info.filename.replace("\\", "/").lstrip("/")
                if not nom or nom.endswith("/"):
                    continue
                # Retire le dossier racine 'piper/' du zip pour obtenir directement base/piper/piper.exe
                rel = nom[6:] if nom.lower().startswith("piper/") else nom
                if not rel:
                    continue
                dest_file = (cible_dir / rel).resolve()
                if not str(dest_file).startswith(str(cible_dir)):
                    raise ValueError(f"Chemin archive non sécurisé : {nom}")
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info, "r") as src, open(dest_file, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        if not _chemin_piper_exe(base).is_file():
            return False, "piper.exe introuvable après extraction."
        return True, "Moteur Piper installé."
    except Exception as e:
        return False, f"Erreur installation Piper : {e}"
    finally:
        try:
            if zip_path.exists():
                zip_path.unlink()
        except Exception:
            pass


def _assainir_json_voix_piper(cfg_json: Path) -> None:
    """Retire les clés multi-caractères (ex: 'aɪ', 'oʊ') de phoneme_id_map qui font planter piper.exe."""
    try:
        if not cfg_json.is_file():
            return
        data = json.loads(cfg_json.read_text(encoding="utf-8"))
        pmap = data.get("phoneme_id_map")
        if isinstance(pmap, dict):
            invalides = [k for k in pmap.keys() if len(k) > 1]
            if invalides:
                for k in invalides:
                    pmap.pop(k, None)
                tmp = cfg_json.with_suffix(cfg_json.suffix + ".tmp")
                tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                os.replace(tmp, cfg_json)
    except Exception:
        pass


def telecharger_voix_piper(voix_id: str, dossier_base: Path | None = None, on_status=None) -> tuple[bool, str]:
    """Télécharge les fichiers .onnx et .onnx.json d'une voix française Piper officielle."""
    meta = VOIX_PIPER_TOUTES.get(voix_id)
    if not meta:
        return False, f"Voix Piper inconnue : {voix_id}"
    onnx, cfg_json, _ = _chemins_voix_piper(voix_id, dossier_base)
    try:
        if not cfg_json.is_file():
            if on_status:
                on_status(f"Téléchargement config {voix_id}...")
            _telecharger_fichier_atomique(meta["url_json"], cfg_json, timeout=30)
        _assainir_json_voix_piper(cfg_json)
        if not (onnx.is_file() and onnx.stat().st_size > 100_000):
            if on_status:
                on_status(f"Téléchargement voix {voix_id} (~60 Mo)...")
            _telecharger_fichier_atomique(
                meta["url_onnx"],
                onnx,
                on_progress=(lambda p: on_status(f"Téléchargement voix {voix_id} : {p} %")) if on_status else None,
                timeout=240,
            )
        return True, f"Voix {voix_id} prête."
    except Exception as e:
        return False, f"Erreur téléchargement voix : {e}"


def installer_tts_local(voix_id: str, dossier_base: Path | None = None, on_status=None) -> tuple[bool, str]:
    """Installe en 1 clic le moteur Piper + la voix française demandée."""
    ok_m, msg_m = telecharger_moteur_piper(dossier_base=dossier_base, on_status=on_status)
    if not ok_m:
        return False, msg_m
    ok_v, msg_v = telecharger_voix_piper(voix_id, dossier_base=dossier_base, on_status=on_status)
    if not ok_v:
        return False, msg_v
    return True, f"TTS local prêt ({voix_id})."


class _PiperWorker:
    """Processus Piper résident en RAM (--json-input) pour synthèse < 120 ms sans recharger le modèle."""

    def __init__(self):
        self._lock = threading.Lock()
        self._proc: subprocess.Popen | None = None
        self._cle_active: tuple[str, str] | None = None  # (voix_id, vitesse)

    def _demarrer_si_besoin(self, voix_id: str, vitesse: str) -> bool:
        cle = (voix_id, vitesse)
        if self._proc is not None and self._proc.poll() is None and self._cle_active == cle:
            return True
        self._fermer_nolock()
        st = etat_tts_local(voix_id)
        if not st["pret"]:
            return False
        _assainir_json_voix_piper(Path(str(st["modele_onnx"]) + ".json"))
        ls = _vitesse_vers_length_scale(vitesse)
        cmd = [
            str(st["piper_exe"]),
            "--model", str(st["modele_onnx"]),
            "--length_scale", str(ls),
            "--json-input",
        ]
        if st["speaker_id"] is not None:
            cmd.extend(["--speaker", str(st["speaker_id"])])
        cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self._proc = subprocess.Popen(
            cmd,
            cwd=str(st["piper_exe"].parent),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            creationflags=cflags,
        )
        self._cle_active = cle
        return True

    def _fermer_nolock(self) -> None:
        if self._proc is not None:
            try:
                if self._proc.stdin:
                    self._proc.stdin.close()
            except Exception:
                pass
            try:
                self._proc.terminate()
                self._proc.wait(timeout=0.5)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
            self._proc = None
            self._cle_active = None

    def fermer(self) -> None:
        with self._lock:
            self._fermer_nolock()

    def prechauffer(self, voix_id: str, vitesse: str) -> bool:
        with self._lock:
            try:
                return self._demarrer_si_besoin(voix_id, vitesse)
            except Exception:
                return False

    def synthetiser_wav_bytes(self, texte: str, voix_id: str, vitesse: str, timeout_s: float = 10.0) -> bytes:
        with self._lock:
            for tentative in range(2):
                if not self._demarrer_si_besoin(voix_id, vitesse):
                    raise RuntimeError(f"TTS local Piper non prêt pour '{voix_id}'.")
                fd, chemin_wav = tempfile.mkstemp(prefix="oscar_piper_", suffix=".wav")
                os.close(fd)
                try:
                    ligne_in = (json.dumps({"text": texte, "output_file": chemin_wav}, ensure_ascii=False) + "\n").encode("utf-8")
                    assert self._proc is not None and self._proc.stdin is not None and self._proc.stdout is not None
                    self._proc.stdin.write(ligne_in)
                    self._proc.stdin.flush()

                    # Lecture bloquante avec timeout (évite tout blocage si piper.exe crashe)
                    res_ligne: list[bytes] = []

                    def _lire_stdout():
                        try:
                            res_ligne.append(self._proc.stdout.readline())
                        except Exception:
                            pass

                    th = threading.Thread(target=_lire_stdout, daemon=True)
                    th.start()
                    th.join(timeout=timeout_s)
                    if th.is_alive() or not res_ligne or not res_ligne[0]:
                        self._fermer_nolock()
                        if tentative == 0:
                            continue
                        raise TimeoutError("Piper TTS n'a pas répondu dans le délai imparti.")

                    if os.path.isfile(chemin_wav) and os.path.getsize(chemin_wav) > 44:
                        with open(chemin_wav, "rb") as f:
                            return f.read()
                    self._fermer_nolock()
                finally:
                    try:
                        if os.path.exists(chemin_wav):
                            os.remove(chemin_wav)
                    except Exception:
                        pass
            raise RuntimeError("Échec synthèse locale Piper.")


_piper_worker = _PiperWorker()
atexit.register(_piper_worker.fermer)


def fermer_moteur_local() -> None:
    """Ferme proprement le processus résident Piper (à l'arrêt d'Oscar)."""
    _piper_worker.fermer()


def prechauffer_tts_async() -> None:
    """Pré-charge le modèle Piper en tâche de fond au démarrage si le moteur local est actif."""
    if TTS_MOTEUR == "local" and etat_tts_local(VOIX_LOCALE)["pret"]:
        threading.Thread(
            target=_piper_worker.prechauffer,
            args=(VOIX_LOCALE, VOIX_VITESSE),
            name="OscarPiperWarmup",
            daemon=True,
        ).start()


def _generer_wav_piper_avec_cache(texte_vocal: str, voix_id: str, vitesse: str) -> bytes:
    cle = (voix_id, vitesse, texte_vocal)
    if len(texte_vocal) <= _CACHE_TTS_MAX_CHARS:
        with _verrou_cache:
            donnees = _cache_wav_local.get(cle)
            if donnees is not None:
                _cache_wav_local.move_to_end(cle)
                return donnees
    data = _piper_worker.synthetiser_wav_bytes(texte_vocal, voix_id, vitesse)
    if data and len(texte_vocal) <= _CACHE_TTS_MAX_CHARS:
        with _verrou_cache:
            _cache_wav_local[cle] = data
            _cache_wav_local.move_to_end(cle)
            while len(_cache_wav_local) > _CACHE_TTS_MAX_ENTREES:
                _cache_wav_local.popitem(last=False)
    return data


def _jouer_wav_bytes(wav_bytes: bytes, mon_id: int) -> None:
    """Joue un WAV local via WinMM MCI waveaudio (suit le casque Windows/VR actif, barge-in < 30 ms), fallback sounddevice."""
    with _verrou_etat:
        if mon_id != _id_parole:
            return

    # 1. Voie principale Windows : WinMM MCI (type mpegvideo = DirectShow/Media Foundation, identique à Edge-TTS)
    # Suit toujours le casque sans fil / VR / DTS actif (contrairement à waveaudio MME mono parfois muet sur casques USB).
    if os.name == "nt":
        chemin_wav = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                tmp.write(wav_bytes)
                chemin_wav = tmp.name
            if _jouer_mp3_winmm_mci(chemin_wav, mon_id, media_type="mpegvideo"):
                return
            if _jouer_mp3_winmm_mci(chemin_wav, mon_id, media_type="waveaudio"):
                return
        except Exception:
            pass
        finally:
            if chemin_wav and os.path.exists(chemin_wav):
                for _ in range(5):
                    try:
                        os.remove(chemin_wav)
                        break
                    except Exception:
                        time.sleep(0.03)

    # 2. Fallback sounddevice (en mémoire, multiplateforme)
    try:
        with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
            n_ch = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            sr = wf.getframerate()
            frames = wf.readframes(wf.getnframes())
        if sampwidth == 2:
            audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
        elif sampwidth == 4:
            audio = np.frombuffer(frames, dtype=np.int32).astype(np.float32) / 2147483648.0
        else:
            raise ValueError(f"Format WAV non géré ({sampwidth} octets)")
        audio = audio.reshape(-1, n_ch) if n_ch > 1 else audio.reshape(-1, 1)
        pad = np.zeros((max(1, int(sr * 0.04)), audio.shape[1]), dtype=np.float32)
        audio = np.concatenate([audio, pad], axis=0)

        bloc = max(256, int(sr * 0.03))
        with sd.OutputStream(samplerate=sr, channels=audio.shape[1], dtype="float32") as stream:
            for pos in range(0, len(audio), bloc):
                if mon_id != _id_parole:
                    break
                stream.write(audio[pos:pos + bloc])
    except Exception as e:
        print(f"[TTS] Erreur lecture WAV locale : {e}")


def synthetiser_et_jouer_apercu_local(voix_id: str, vitesse: str, texte: str) -> tuple[bool, str]:
    """Synthétise et joue un aperçu vocal immédiat avec Piper local (utilisé par le Paramétreur)."""
    st = etat_tts_local(voix_id)
    if not st["pret"]:
        return False, "Moteur Piper ou voix non encore téléchargé."
    t0 = time.monotonic()
    wav_bytes = _piper_worker.synthetiser_wav_bytes(texte, voix_id, vitesse)
    ms = int((time.monotonic() - t0) * 1000)
    with _verrou_etat:
        mon_id = _id_parole
    _jouer_wav_bytes(wav_bytes, mon_id)
    return True, f"Synthèse locale en {ms} ms"


def est_en_train_de_parler() -> bool:
    """Indique si l'IA est actuellement en train de parler."""
    return _en_train_de_parler


def arreter_parole() -> bool:
    """Interrompt immédiatement la synthèse vocale en cours (barge-in au PTT / 'Oscar').

    Retourne True si une parole ou génération audio était en cours et a été coupée.
    """
    global _id_parole, _process_audio_actif, _en_train_de_parler
    interrompu = False
    proc = None
    with _verrou_etat:
        _id_parole += 1
        if _en_train_de_parler or _process_audio_actif is not None:
            interrompu = True
        proc = _process_audio_actif
        _process_audio_actif = None

    if proc is not None:
        try:
            proc.terminate()
        except Exception:
            pass
        try:
            proc.wait(timeout=0.3)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
    if interrompu:
        print("[TTS] Parole interrompue immédiatement (prise de parole Commandant).")
    return interrompu


def _generer_mp3_bytes_avec_retry(texte_vocal: str, voix: str, vitesse: str, essais: int = 2) -> bytes:
    """Télécharge l'audio MP3 depuis Edge-TTS avec 1 retry automatique en cas de micro-coupure Microsoft."""
    cle = (voix, vitesse, texte_vocal)
    if len(texte_vocal) <= _CACHE_TTS_MAX_CHARS:
        with _verrou_cache:
            donnees = _cache_mp3.get(cle)
            if donnees is not None:
                _cache_mp3.move_to_end(cle)
                return donnees

    async def _telecharger() -> bytes:
        communicate = edge_tts.Communicate(texte_vocal, voix, rate=vitesse)
        morceaux = []
        async for chunk in communicate.stream():
            if chunk.get("type") == "audio":
                morceaux.append(chunk["data"])
        return b"".join(morceaux)

    derniere_err = None
    for tentative in range(max(1, essais)):
        try:
            data = asyncio.run(_telecharger())
            if data:
                if len(texte_vocal) <= _CACHE_TTS_MAX_CHARS:
                    with _verrou_cache:
                        _cache_mp3[cle] = data
                        _cache_mp3.move_to_end(cle)
                        while len(_cache_mp3) > _CACHE_TTS_MAX_ENTREES:
                            _cache_mp3.popitem(last=False)
                return data
            derniere_err = RuntimeError("No audio was received from Edge-TTS.")
        except Exception as e:
            derniere_err = e
        if tentative + 1 < essais:
            time.sleep(0.25)

    raise derniere_err or RuntimeError("Échec synthèse Edge-TTS.")


def _jouer_mp3_winmm_mci(chemin_mp3: str, mon_id: int, media_type: str = "mpegvideo") -> bool:
    """Joue un fichier MP3/WAV nativement via Windows winmm.dll (MCI) : 0 subprocess, latence ~10-20 ms, barge-in < 30 ms.

    Toutes les commandes MCI (open/play/status/stop/close) s'exécutent dans le même thread appelant.
    Retourne True si la lecture MCI a réussi, False pour déclencher le fallback.
    """
    if os.name != "nt":
        return False
    try:
        winmm = ctypes.windll.winmm
    except Exception:
        return False

    alias = f"oscar_tts_{mon_id}_{int(time.time() * 1000) % 100000}"
    buf = ctypes.create_unicode_buffer(128)
    chemin_propre = str(chemin_mp3).replace('"', "")

    err_open = winmm.mciSendStringW(f'open "{chemin_propre}" type {media_type} alias {alias}', None, 0, None)
    if err_open != 0:
        return False

    try:
        with _verrou_etat:
            if mon_id != _id_parole:
                return True

        err_play = winmm.mciSendStringW(f"play {alias}", None, 0, None)
        if err_play != 0:
            return False

        # Attente réactive (< 30 ms pour le barge-in)
        debut = time.monotonic()
        while True:
            if mon_id != _id_parole:
                winmm.mciSendStringW(f"stop {alias}", None, 0, None)
                break
            err_st = winmm.mciSendStringW(f"status {alias} mode", buf, len(buf), None)
            if err_st != 0:
                break
            mode = (buf.value or "").strip().lower()
            if mode not in ("playing", "seeking"):
                break
            if time.monotonic() - debut > 120.0:
                winmm.mciSendStringW(f"stop {alias}", None, 0, None)
                break
            time.sleep(0.03)
        return True
    finally:
        try:
            winmm.mciSendStringW(f"close {alias}", None, 0, None)
        except Exception:
            pass


def _jouer_mp3_powershell_fallback(chemin_mp3: str, mon_id: int) -> None:
    """Fallback de lecture MP3 via PowerShell MediaPlayer (chemin passé par variable d'environnement)."""
    global _process_audio_actif
    commande_ps = (
        "Add-Type -AssemblyName presentationCore; "
        "$player = New-Object System.Windows.Media.MediaPlayer; "
        "$player.Open([Uri]($env:OSCAR_TTS_MP3)); "
        "$player.Play(); "
        "Start-Sleep -Milliseconds 300; "
        "while ($player.Position -lt $player.NaturalDuration.TimeSpan) { Start-Sleep -Milliseconds 100 }; "
        "$player.Close();"
    )
    env_ps = os.environ.copy()
    env_ps["OSCAR_TTS_MP3"] = os.path.abspath(chemin_mp3)
    proc = subprocess.Popen(
        ["powershell", "-NoProfile", "-Command", commande_ps],
        env=env_ps,
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    with _verrou_etat:
        if mon_id != _id_parole:
            proc.terminate()
            return
        _process_audio_actif = proc

    try:
        while proc.poll() is None:
            if mon_id != _id_parole:
                try:
                    proc.terminate()
                except Exception:
                    pass
                break
            time.sleep(0.04)
        try:
            proc.wait(timeout=0.3)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
    finally:
        with _verrou_etat:
            if _process_audio_actif is proc:
                _process_audio_actif = None


def _decouper_en_phrases(texte_vocal: str, seuil_min_pipeline: int = 85, max_segments: int = 4) -> list[str]:
    """Découpe un texte multi-phrases en segments pour le pipelining Edge-TTS.

    Permet de commencer la lecture dès que la 1re phrase est téléchargée pendant que les
    suivantes se téléchargent en parallèle (réduit la latence perçue d'environ 1,2 à 1,6 s).
    """
    if len(texte_vocal) <= seuil_min_pipeline:
        return [texte_vocal]

    # Découpe après ponctuation de fin de phrase (. ! ? …) suivie d'un espace et d'une majuscule/chiffre/guillemet
    bruts = [
        p.strip()
        for p in re.split(r"(?<=[.!?…])\s+(?=[A-ZÀÂÄÉÈÊËÎÏÔÖÙÛÜ0-9«\"'—-])", texte_vocal)
        if p.strip()
    ]
    if len(bruts) <= 1:
        return [texte_vocal]

    # Fusionne les fragments trop courts (< 18 car., ex: "Ah !" ou "M.") avec le segment voisin
    fusionnes: list[str] = []
    for seg in bruts:
        if fusionnes and (len(fusionnes[-1]) < 18 or re.search(r"\b(?:M|Mr|Mme|Dr|Ex|Cf|St|Ste|No)\.$", fusionnes[-1], re.IGNORECASE)):
            fusionnes[-1] = f"{fusionnes[-1]} {seg}"
        else:
            fusionnes.append(seg)
    if len(fusionnes) >= 2 and len(fusionnes[-1]) < 18:
        fusionnes[-2] = f"{fusionnes[-2]} {fusionnes[-1]}"
        fusionnes.pop()

    # Plafonne le nombre de requêtes parallèles vers Edge-TTS
    if len(fusionnes) > max_segments:
        fusionnes = fusionnes[:max_segments - 1] + [" ".join(fusionnes[max_segments - 1:])]

    return fusionnes or [texte_vocal]


def _jouer_mp3_bytes(audio_bytes: bytes, mon_id: int) -> None:
    """Écrit un MP3 temporaire, le joue via WinMM MCI (fallback PowerShell) et nettoie le fichier."""
    chemin_mp3 = None
    try:
        with _verrou_etat:
            if mon_id != _id_parole:
                return
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tmp.write(audio_bytes)
            chemin_mp3 = tmp.name
        if not _jouer_mp3_winmm_mci(chemin_mp3, mon_id):
            _jouer_mp3_powershell_fallback(chemin_mp3, mon_id)
    finally:
        if chemin_mp3 and os.path.exists(chemin_mp3):
            for _ in range(5):
                try:
                    os.remove(chemin_mp3)
                    break
                except Exception:
                    time.sleep(0.05)


def nettoyer_texte_vocal(texte: str) -> str:
    """Nettoie le Markdown, les puces et les annotations de crédits avant synthèse vocale."""
    if not texte:
        return ""
    texte_vocal = texte.replace("**", "").replace("__", "").replace("*", "").replace("#", "").replace("`", "")
    texte_vocal = re.sub(r'^\s*[-•]\s*', '', texte_vocal, flags=re.MULTILINE)
    texte_vocal = re.sub(r'\s*\(\s*\d[\d\s,.]*\s*[kMG]?\s*Cr\s*\)', '', texte_vocal, flags=re.IGNORECASE)
    texte_vocal = re.sub(r'\s+', ' ', texte_vocal).strip()
    return texte_vocal


def resoudre_profil_tts(mode_scientifique: bool = False) -> tuple[str | None, str | None]:
    """Retourne `(moteur_override, voix_override)` pour le mode demandé (None = profil principal)."""
    if not mode_scientifique or VOIX_SCIENTIFIQUE_MODE == "identique":
        return None, None
    if VOIX_SCIENTIFIQUE_MODE == "local":
        return "local", (VOIX_SCIENTIFIQUE_LOCALE or VOIX_LOCALE)
    if VOIX_SCIENTIFIQUE_MODE == "edge":
        return "edge", (VOIX_SCIENTIFIQUE_EDGE or VOIX_NEURALE)
    return None, None


def resoudre_vitesse_tts(mode_scientifique: bool = False) -> str | None:
    """Retourne la vitesse dédiée de l'officier scientifique (ou None pour utiliser VOIX_VITESSE)."""
    if not mode_scientifique or VOIX_SCIENTIFIQUE_MODE == "identique":
        return None
    return VITESSE_SCIENTIFIQUE or None


def _lire_vocal_bloquant(
    texte: str,
    mon_id: int,
    moteur_override: str | None = None,
    voix_override: str | None = None,
    vitesse_override: str | None = None,
):
    """Exécute la génération TTS (Edge-TTS ou Piper local, pipeline multi-phrases, cache & retry) et la lecture interruptible."""
    global _en_train_de_parler
    with _verrou_parole:
        with _verrou_etat:
            if mon_id != _id_parole:
                return
            _en_train_de_parler = True

        try:
            texte_vocal = nettoyer_texte_vocal(texte)

            if not texte_vocal:
                return

            phrases = _decouper_en_phrases(texte_vocal)

            moteur_actif = (moteur_override or TTS_MOTEUR or "edge").strip().lower()
            voix_loc_active = voix_override if (moteur_actif == "local" and voix_override) else VOIX_LOCALE
            voix_edge_active = voix_override if (moteur_actif == "edge" and voix_override) else VOIX_NEURALE
            vitesse_active = (vitesse_override or VOIX_VITESSE or "+8%").strip()

            # Voie 1 : TTS 100 % local Piper (si sélectionné ET installé ; sinon repli transparent Edge-TTS)
            utiliser_local = moteur_actif == "local"
            if utiliser_local:
                try:
                    if not etat_tts_local(voix_loc_active)["pret"]:
                        print(f"[TTS] Mode local demandé mais voix '{voix_loc_active}' absente -> repli Edge-TTS.")
                        utiliser_local = False
                    else:
                        phrases_loc = _decouper_en_phrases(texte_vocal, seuil_min_pipeline=55, max_segments=8)
                        if len(phrases_loc) == 1:
                            wav_bytes = _generer_wav_piper_avec_cache(phrases_loc[0], voix_loc_active, vitesse_active)
                            if mon_id == _id_parole:
                                _jouer_wav_bytes(wav_bytes, mon_id)
                        else:
                            # Chevauchement : synthétise la phrase i+1 pendant que la phrase i est lue (0 ms de blanc entre phrases)
                            executor_loc = ThreadPoolExecutor(max_workers=1, thread_name_prefix="OscarPiperGen")
                            try:
                                fut_courante = executor_loc.submit(_generer_wav_piper_avec_cache, phrases_loc[0], voix_loc_active, vitesse_active)
                                for idx_p in range(len(phrases_loc)):
                                    if mon_id != _id_parole:
                                        break
                                    wav_bytes = fut_courante.result()
                                    if idx_p + 1 < len(phrases_loc) and mon_id == _id_parole:
                                        fut_courante = executor_loc.submit(
                                            _generer_wav_piper_avec_cache, phrases_loc[idx_p + 1], voix_loc_active, vitesse_active
                                        )
                                    if mon_id != _id_parole:
                                        break
                                    _jouer_wav_bytes(wav_bytes, mon_id)
                            finally:
                                executor_loc.shutdown(wait=False, cancel_futures=True)
                except Exception as err_loc:
                    print(f"[TTS] Erreur Piper local ({err_loc}) -> repli automatique Edge-TTS.")
                    utiliser_local = False

            # Voie 2 : Microsoft Edge-TTS (défaut ou repli)
            if not utiliser_local:
                if len(phrases) == 1:
                    audio_bytes = _generer_mp3_bytes_avec_retry(phrases[0], voix_edge_active, vitesse_active, essais=2)
                    _jouer_mp3_bytes(audio_bytes, mon_id)
                else:
                    # Pipelining : télécharge toutes les phrases en parallèle et joue la 1re dès réception
                    executor = ThreadPoolExecutor(max_workers=min(3, len(phrases)), thread_name_prefix="OscarTTSDl")
                    try:
                        futures = [
                            executor.submit(_generer_mp3_bytes_avec_retry, ph, voix_edge_active, vitesse_active, 2)
                            for ph in phrases
                        ]
                        for fut in futures:
                            if mon_id != _id_parole:
                                break
                            audio_bytes = fut.result()
                            if mon_id != _id_parole:
                                break
                            _jouer_mp3_bytes(audio_bytes, mon_id)
                    finally:
                        executor.shutdown(wait=False, cancel_futures=True)
        except Exception as audio_err:
            print(f"[TTS] Erreur audio neurale : {audio_err}")
        finally:
            with _verrou_etat:
                _en_train_de_parler = False


def dire_vocal(
    texte: str,
    bloquant: bool = True,
    interrompre_precedent: bool = False,
    moteur_override: str | None = None,
    voix_override: str | None = None,
    vitesse_override: str | None = None,
):
    """Génère la parole via Edge-TTS ou Piper local et la lit nativement via WinMM MCI (interruptible via arreter_parole).

    - bloquant=True : attend la fin de la lecture (ou l'interruption par arreter_parole).
    - bloquant=False : lance la lecture en arrière-plan pour laisser la boucle PTT immédiatement réactive.
    - moteur_override / voix_override / vitesse_override : profil vocal dédié (ex. 2e copilote Scientifique).
    """
    global _id_parole
    if not texte or not texte.strip():
        return

    if interrompre_precedent:
        arreter_parole()

    with _verrou_etat:
        mon_id = _id_parole

    if bloquant:
        _lire_vocal_bloquant(
            texte, mon_id,
            moteur_override=moteur_override, voix_override=voix_override, vitesse_override=vitesse_override,
        )
    else:
        threading.Thread(
            target=_lire_vocal_bloquant,
            args=(texte, mon_id, moteur_override, voix_override, vitesse_override),
            name="OscarTTS",
            daemon=True
        ).start()


# ==============================================================================
# STREAMING LLM -> TTS (v20.0 Lot 2 : synthèse & lecture au fil de l'eau)
# ==============================================================================
class SessionParoleStream:
    """Session de synthèse vocale en streaming alimentée phrase par phrase par le LLM.

    - Démarrage paresseux (0 thread / 0 pool créé tant qu'aucune phrase n'est ajoutée).
    - Pré-synthèse parallèle (Edge-TTS : 3 workers, Piper local : 1 worker séquentiel)
      pendant la lecture de la phrase courante via WinMM MCI.
    - Barge-in instantané : tout appel à arreter_parole() incrémente _id_parole,
      coupe l'audio courant et stoppe la consommation de la file.
    """

    def __init__(
        self,
        mon_id: int,
        moteur_override: str | None = None,
        voix_override: str | None = None,
        vitesse_override: str | None = None,
    ):
        self._mon_id = mon_id
        self._moteur_override = (moteur_override or "").strip().lower() or None
        self._voix_override = (voix_override or "").strip() or None
        self._vitesse_active = (vitesse_override or VOIX_VITESSE or "+8%").strip()
        self._lock = threading.Lock()
        self._queue: queue.Queue = queue.Queue()
        self._executor: ThreadPoolExecutor | None = None
        self._thread: threading.Thread | None = None
        self._demarree = False
        self._fermee = False
        self._nb_phrases = 0
        self._utiliser_local = False
        self._voix_loc_active = VOIX_LOCALE
        self._voix_edge_active = VOIX_NEURALE

    @property
    def a_parle(self) -> bool:
        """True si au moins une phrase a été envoyée à la synthèse."""
        return self._nb_phrases > 0

    @property
    def nb_phrases(self) -> int:
        return self._nb_phrases

    def est_interrompu(self) -> bool:
        """True si la parole a été coupée par un Barge-in (PTT / arreter_parole)."""
        with _verrou_etat:
            return self._mon_id != _id_parole

    def _demarrer_si_besoin(self) -> None:
        """Initialise paresseusement le pool de synthèse et le thread lecteur."""
        if self._demarree:
            return
        moteur_actif = self._moteur_override or TTS_MOTEUR or "edge"
        self._voix_loc_active = self._voix_override if (moteur_actif == "local" and self._voix_override) else VOIX_LOCALE
        self._voix_edge_active = self._voix_override if (moteur_actif == "edge" and self._voix_override) else VOIX_NEURALE
        self._utiliser_local = (moteur_actif == "local") and bool(etat_tts_local(self._voix_loc_active).get("pret"))
        if moteur_actif == "local" and not self._utiliser_local:
            print(f"[TTS Stream] Mode local demandé mais voix '{self._voix_loc_active}' absente -> repli Edge-TTS.")
        max_w = 1 if self._utiliser_local else 3
        self._executor = ThreadPoolExecutor(max_workers=max_w, thread_name_prefix="OscarTTSStreamGen")
        self._thread = threading.Thread(
            target=self._boucle_lecture,
            name="OscarTTSStreamPlay",
            daemon=True,
        )
        self._demarree = True
        self._thread.start()

    def _synthetiser_phrase(self, texte_vocal: str) -> tuple[str, bytes]:
        """Synthétise une phrase en WAV (Piper) ou MP3 (Edge-TTS) avec repli automatique."""
        if self._utiliser_local:
            try:
                wav_bytes = _generer_wav_piper_avec_cache(texte_vocal, self._voix_loc_active, self._vitesse_active)
                if wav_bytes:
                    return ("wav", wav_bytes)
            except Exception as err_loc:
                print(f"[TTS Stream] Erreur Piper local ({err_loc}) -> repli automatique Edge-TTS.")
                self._utiliser_local = False
        mp3_bytes = _generer_mp3_bytes_avec_retry(texte_vocal, self._voix_edge_active, self._vitesse_active, essais=2)
        return ("mp3", mp3_bytes)

    def ajouter_phrase(self, phrase: str) -> bool:
        """Ajoute une phrase complète au flux streaming (déclenche immédiatement sa synthèse)."""
        texte_vocal = nettoyer_texte_vocal(phrase)
        if not texte_vocal:
            return False
        with self._lock:
            if self._fermee or self.est_interrompu():
                return False
            self._demarrer_si_besoin()
            if self._executor is None:
                return False
            fut = self._executor.submit(self._synthetiser_phrase, texte_vocal)
            self._nb_phrases += 1
            self._queue.put(fut)
            return True

    def _boucle_lecture(self) -> None:
        """Consomme et joue les phrases dans l'ordre d'arrivée (thread dédié)."""
        global _en_train_de_parler
        with _verrou_parole:
            with _verrou_etat:
                if self._mon_id != _id_parole:
                    return
                _en_train_de_parler = True
            try:
                while True:
                    if self.est_interrompu():
                        break
                    try:
                        fut = self._queue.get(timeout=0.12)
                    except queue.Empty:
                        if self._fermee:
                            break
                        continue
                    if fut is None:
                        break
                    try:
                        kind, audio_bytes = fut.result()
                    except Exception as err_gen:
                        print(f"[TTS Stream] Erreur synthèse phrase : {err_gen}")
                        continue
                    if self.est_interrompu() or not audio_bytes:
                        break
                    if kind == "wav":
                        _jouer_wav_bytes(audio_bytes, self._mon_id)
                    else:
                        _jouer_mp3_bytes(audio_bytes, self._mon_id)
            except Exception as err_play:
                print(f"[TTS Stream] Erreur lecture audio : {err_play}")
            finally:
                with _verrou_etat:
                    _en_train_de_parler = False
                if self._executor is not None:
                    self._executor.shutdown(wait=False, cancel_futures=True)

    def terminer(self, attendre: bool = False) -> None:
        """Signale qu'aucune nouvelle phrase n'arrivera (laisse finir la lecture en cours)."""
        with self._lock:
            if self._fermee:
                th = self._thread
            else:
                self._fermee = True
                th = self._thread
                if self._demarree:
                    self._queue.put(None)
        if attendre and th is not None:
            th.join(timeout=60.0)

    def annuler(self) -> None:
        """Annule la session (coupe la lecture si démarrée et libère le pool)."""
        with self._lock:
            self._fermee = True
            demarree = self._demarree
            if demarree:
                self._queue.put(None)
        if demarree and not self.est_interrompu():
            arreter_parole()


def demarrer_flux_parole(
    interrompre_precedent: bool = True,
    moteur_override: str | None = None,
    voix_override: str | None = None,
    vitesse_override: str | None = None,
) -> SessionParoleStream:
    """Crée une session de parole streaming prête à recevoir les phrases du LLM."""
    if interrompre_precedent:
        arreter_parole()
    with _verrou_etat:
        mon_id = _id_parole
    return SessionParoleStream(
        mon_id,
        moteur_override=moteur_override,
        voix_override=voix_override,
        vitesse_override=vitesse_override,
    )
