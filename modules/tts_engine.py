"""Module de synthèse vocale (Edge-TTS) — lecture native WinMM MCI, cache court, retry & barge-in."""

import asyncio
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
import ctypes
import os
import re
import subprocess
import tempfile
import threading
import time

import edge_tts

from modules.config_loader import VOIX_NEURALE, VOIX_VITESSE

_verrou_parole = threading.Lock()
_verrou_etat = threading.Lock()
_en_train_de_parler = False
_process_audio_actif = None
_id_parole = 0

# Cache mémoire borné pour les phrases courtes récurrentes ("C'est fait !", "Oui Commandant ?", etc.)
_CACHE_TTS_MAX_ENTREES = 64
_CACHE_TTS_MAX_CHARS = 120
_cache_mp3: OrderedDict[tuple[str, str, str], bytes] = OrderedDict()
_verrou_cache = threading.Lock()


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


def _jouer_mp3_winmm_mci(chemin_mp3: str, mon_id: int) -> bool:
    """Joue un fichier MP3 nativement via Windows winmm.dll (MCI) : 0 subprocess, latence ~20 ms, barge-in < 30 ms.

    Toutes les commandes MCI (open/play/status/stop/close) s'exécutent dans le même thread appelant.
    Retourne True si la lecture MCI a réussi, False pour déclencher le fallback PowerShell.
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

    err_open = winmm.mciSendStringW(f'open "{chemin_propre}" type mpegvideo alias {alias}', None, 0, None)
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


def _lire_vocal_bloquant(texte: str, mon_id: int):
    """Exécute la génération Edge-TTS (avec pipeline multi-phrases, cache & retry) et la lecture interruptible."""
    global _en_train_de_parler
    with _verrou_parole:
        with _verrou_etat:
            if mon_id != _id_parole:
                return
            _en_train_de_parler = True

        try:
            # Nettoyage Markdown et symboles résiduels avant synthèse vocale
            texte_vocal = texte.replace("**", "").replace("__", "").replace("*", "").replace("#", "").replace("`", "")
            texte_vocal = re.sub(r'^\s*[-•]\s*', '', texte_vocal, flags=re.MULTILINE)
            texte_vocal = re.sub(r'\s*\(\s*\d[\d\s,.]*\s*[kMG]?\s*Cr\s*\)', '', texte_vocal, flags=re.IGNORECASE)
            texte_vocal = re.sub(r'\s+', ' ', texte_vocal).strip()

            if not texte_vocal:
                return

            phrases = _decouper_en_phrases(texte_vocal)
            if len(phrases) == 1:
                audio_bytes = _generer_mp3_bytes_avec_retry(phrases[0], VOIX_NEURALE, VOIX_VITESSE, essais=2)
                _jouer_mp3_bytes(audio_bytes, mon_id)
            else:
                # Pipelining : télécharge toutes les phrases en parallèle et joue la 1re dès réception
                executor = ThreadPoolExecutor(max_workers=min(3, len(phrases)), thread_name_prefix="OscarTTSDl")
                try:
                    futures = [
                        executor.submit(_generer_mp3_bytes_avec_retry, ph, VOIX_NEURALE, VOIX_VITESSE, 2)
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


def dire_vocal(texte: str, bloquant: bool = True, interrompre_precedent: bool = False):
    """Génère la parole via Edge-TTS et la lit nativement via WinMM MCI (interruptible via arreter_parole).

    - bloquant=True : attend la fin de la lecture (ou l'interruption par arreter_parole).
    - bloquant=False : lance la lecture en arrière-plan pour laisser la boucle PTT immédiatement réactive.
    """
    global _id_parole
    if not texte or not texte.strip():
        return

    if interrompre_precedent:
        arreter_parole()

    with _verrou_etat:
        mon_id = _id_parole

    if bloquant:
        _lire_vocal_bloquant(texte, mon_id)
    else:
        threading.Thread(
            target=_lire_vocal_bloquant,
            args=(texte, mon_id),
            name="OscarTTS",
            daemon=True
        ).start()
