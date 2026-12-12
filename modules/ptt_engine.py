"""Moteur Push-To-Talk (PTT) & Mains libres unifié sans VoiceAttack (v19.0).

Supporte simultanément :
1. Bouton HOTAS / Joystick / POV natif via HotasListener (Raw Input HID, 0 dépendance).
2. Raccourci clavier de secours (via keyboard.is_pressed).
3. Mode 'hold' (maintenir pour parler) ou 'toggle' (1 appui = ouvre, 2e appui = ferme).
4. Mode optionnel 'mains_libres' (mot d'éveil 'Oscar' via VAD énergie RMS locale,
   automatiquement mis en pause pendant la parole TTS pour éviter toute auto-écoute).
"""

from __future__ import annotations

import queue
import threading
import time
from typing import Callable

import keyboard
import numpy as np
import sounddevice as sd

from modules.hotas_input import HotasButtonEvent, HotasListener, est_cle_axe_butee


PTT_CONFIG_DEFAUT = {
    "mode": "hold",                 # "hold" | "toggle"
    "hotas_actif": True,
    "hotas_device": "T16000M",      # Nom Elite ou VID+PID hex (PTT principal)
    "hotas_key": "Joy_3",           # Bouton COM_IA principal
    "hotas_modifier_device": "",    # Optionnel : modificateur HOTAS principal
    "hotas_modifier_key": "",
    "hotas_device_2": "",           # Optionnel : 2e contrôleur PTT (ex: GamePad Manette Xbox à pied)
    "hotas_key_2": "",              # Optionnel : bouton COM_IA secondaire
    "hotas_modifier_device_2": "",
    "hotas_modifier_key_2": "",
    "clavier_secours": "ctrl+shift+f9",
    "mains_libres_actif": False,    # Mode "Oscar" sans bouton (désactivable pour Discord)
    "mains_libres_seuil_rms": 0.018,
    "mains_libres_silence_fin_s": 1.1,
    "toggle_timeout_max_s": 25.0,
}


class PttEngine:
    """Abstraction unifiée de déclenchement micro pour IA_Elite v19."""

    def __init__(
        self,
        ptt_config: dict | None = None,
        hotas_listener: HotasListener | None = None,
        est_tts_en_cours_func: Callable[[], bool] | None = None,
        on_barge_in_func: Callable[[], None] | None = None,
    ):
        self.config = dict(PTT_CONFIG_DEFAUT)
        if ptt_config:
            self.config.update(ptt_config)

        self._hotas_externe = hotas_listener is not None
        self.hotas = hotas_listener or HotasListener()
        self._est_tts_en_cours = est_tts_en_cours_func or (lambda: False)
        self._on_barge_in = on_barge_in_func

        # État interne mode Toggle
        self._lock = threading.Lock()
        self._toggle_ouvert = False
        self._toggle_ts_ouverture = 0.0
        self._toggle_dernier_front = 0.0
        self._clavier_etait_presse = False

        # File d'audio capturé en mode Mains libres (audio_np_float32) + tampon pré-roll PTT (0,30 s)
        self._queue_mains_libres: queue.Queue[np.ndarray] = queue.Queue(maxsize=4)
        self._preroll_chunks: list[np.ndarray] = []
        self._preroll_ts: float = 0.0
        self._thread_ml: threading.Thread | None = None
        self._stop_ml = threading.Event()
        self._ptt_en_cours = threading.Event()
        self._axes_ptt_actifs = False
        self._demarre = False

    def _declencheurs_hotas(self) -> list[tuple[str, str, str, str]]:
        """Retourne les déclencheurs HOTAS/Manette configurés : [(dev, key, mod_dev, mod_key), ...]."""
        res: list[tuple[str, str, str, str]] = []
        if not self.config.get("hotas_actif", True):
            return res
        for suf in ("", "_2"):
            k = str(self.config.get(f"hotas_key{suf}") or "").strip()
            if not k:
                continue
            d = str(self.config.get(f"hotas_device{suf}") or "").strip()
            md = str(self.config.get(f"hotas_modifier_device{suf}") or "").strip()
            mk = str(self.config.get(f"hotas_modifier_key{suf}") or "").strip()
            res.append((d, k, md, mk))
        return res

    def _synchroniser_detection_axes_ptt(self) -> None:
        """Active la détection d'axes en butée uniquement si un PTT configuré utilise un axe."""
        besoin = any(
            est_cle_axe_butee(k) or est_cle_axe_butee(mk)
            for _d, k, _md, mk in self._declencheurs_hotas()
        )
        if besoin and not self._axes_ptt_actifs:
            self.hotas.activer_detection_axes(True)
            self._axes_ptt_actifs = True
        elif not besoin and self._axes_ptt_actifs:
            self.hotas.activer_detection_axes(False)
            self._axes_ptt_actifs = False

    # ------------------------------------------------------------------
    # Cycle de vie
    # ------------------------------------------------------------------
    def demarrer(self) -> None:
        if self._demarre:
            return
        self._demarre = True

        if self.config.get("hotas_actif", True):
            self.hotas.demarrer()
            self.hotas.ajouter_callback_down(self._sur_hotas_down)
            self._synchroniser_detection_axes_ptt()

        if self.config.get("mains_libres_actif", False):
            self._demarrer_mains_libres()

    def arreter(self) -> None:
        self._demarre = False
        self._arreter_mains_libres()
        if self._axes_ptt_actifs:
            try:
                self.hotas.activer_detection_axes(False)
            except Exception:
                pass
            self._axes_ptt_actifs = False
        try:
            self.hotas.retirer_callback_down(self._sur_hotas_down)
        except Exception:
            pass
        if not self._hotas_externe:
            self.hotas.arreter()

    def mettre_a_jour_config(self, nouvelle_config: dict) -> None:
        """Applique une nouvelle configuration PTT à chaud."""
        ml_avant = bool(self.config.get("mains_libres_actif", False))
        self.config.update(nouvelle_config or {})
        ml_apres = bool(self.config.get("mains_libres_actif", False))

        if self._demarre:
            if self.config.get("hotas_actif", True):
                self.hotas.demarrer()
                self.hotas.ajouter_callback_down(self._sur_hotas_down)
            self._synchroniser_detection_axes_ptt()

        if self._demarre and ml_avant != ml_apres:
            if ml_apres:
                self._demarrer_mains_libres()
            else:
                self._arreter_mains_libres()

    # ------------------------------------------------------------------
    # Lecture matérielle instantanée (HOTAS + clavier de secours)
    # ------------------------------------------------------------------
    def _correspond_bouton_hotas(self, ev: HotasButtonEvent) -> bool:
        for dev_cfg, key_cfg, mod_dev, mod_key in self._declencheurs_hotas():
            if ev.key_ed != key_cfg:
                continue
            dev_up = dev_cfg.upper()
            if dev_up and dev_up != "*":
                if not any(d.upper() == dev_up for d in ev.device_ids):
                    continue
            if mod_key:
                if not self.hotas.est_bouton_presse(mod_dev or "*", mod_key):
                    continue
            return True
        return False

    def est_bouton_hotas_presse(self) -> bool:
        for dev_cfg, key_cfg, mod_dev, mod_key in self._declencheurs_hotas():
            if not self.hotas.est_bouton_presse(dev_cfg or "*", key_cfg):
                continue
            if mod_key and not self.hotas.est_bouton_presse(mod_dev or "*", mod_key):
                continue
            return True
        return False

    def est_clavier_secours_presse(self) -> bool:
        rac = str(self.config.get("clavier_secours") or "").strip()
        if not rac:
            return False
        try:
            return bool(keyboard.is_pressed(rac))
        except Exception:
            return False

    def est_declencheur_physique_presse(self) -> bool:
        """True si le bouton HOTAS configuré OU le raccourci clavier de secours est enfoncé."""
        return self.est_bouton_hotas_presse() or self.est_clavier_secours_presse()

    # ------------------------------------------------------------------
    # Callbacks & gestion du mode Toggle + Barge-in instantané
    # ------------------------------------------------------------------
    def _sur_hotas_down(self, ev: HotasButtonEvent) -> None:
        if not self._correspond_bouton_hotas(ev):
            return
        # Barge-in immédiat (< 50 ms) dès pression physique
        if self._on_barge_in:
            try:
                self._on_barge_in()
            except Exception:
                pass
        if self.config.get("mode", "hold") == "toggle":
            self._basculer_toggle()

    def _basculer_toggle(self) -> None:
        now = time.time()
        with self._lock:
            # Anti-rebond 250 ms
            if now - self._toggle_dernier_front < 0.25:
                return
            self._toggle_dernier_front = now
            self._toggle_ouvert = not self._toggle_ouvert
            if self._toggle_ouvert:
                self._toggle_ts_ouverture = now

    def _poll_clavier_toggle(self) -> None:
        presse = self.est_clavier_secours_presse()
        if presse and not self._clavier_etait_presse:
            if self._on_barge_in:
                try:
                    self._on_barge_in()
                except Exception:
                    pass
            self._basculer_toggle()
        self._clavier_etait_presse = presse

    def est_ptt_actif(self) -> bool:
        """Indique si la capture micro PTT doit démarrer ou continuer (mode hold OU toggle)."""
        mode = self.config.get("mode", "hold")
        if mode == "toggle":
            self._poll_clavier_toggle()
            with self._lock:
                if self._toggle_ouvert:
                    timeout_max = float(self.config.get("toggle_timeout_max_s", 25.0))
                    if time.time() - self._toggle_ts_ouverture > timeout_max:
                        self._toggle_ouvert = False
                return self._toggle_ouvert
        return self.est_declencheur_physique_presse()

    def forcer_fin_toggle(self) -> None:
        with self._lock:
            self._toggle_ouvert = False

    def marquer_enregistrement_en_cours(self, actif: bool) -> None:
        """Signale au thread mains libres qu'un enregistrement PTT monopolise le micro."""
        if actif:
            self._ptt_en_cours.set()
        else:
            self._ptt_en_cours.clear()

    def decrire_declencheur(self) -> str:
        """Description lisible des déclencheurs actifs pour les logs et la console."""
        parties = []
        for idx, (dev_cfg, cle, _md, mod_k) in enumerate(self._declencheurs_hotas(), start=1):
            dev = dev_cfg or "HOTAS"
            etq = "Manette" if dev.upper() == "GAMEPAD" else ("HOTAS" if idx == 1 else "Alt")
            if mod_k:
                parties.append(f"{etq} ({dev} : {mod_k} + {cle})")
            else:
                parties.append(f"{etq} ({dev} : {cle})")
        if self.config.get("clavier_secours"):
            parties.append(f"Clavier ({str(self.config['clavier_secours']).upper()})")
        mode_lbl = "Bascule" if self.config.get("mode") == "toggle" else "Maintien"
        if self.config.get("mains_libres_actif", False):
            parties.append("Mains libres (mot d'éveil)")
        return f"[Mode {mode_lbl}] " + (" | ".join(parties) if parties else "Aucun déclencheur configuré")

    # ------------------------------------------------------------------
    # Mode Mains libres optionnel (écoute énergie RMS légère, 0 dépendance)
    # ------------------------------------------------------------------
    def _demarrer_mains_libres(self) -> None:
        if self._thread_ml and self._thread_ml.is_alive():
            return
        self._stop_ml.clear()
        self._thread_ml = threading.Thread(target=self._boucle_mains_libres, name="OscarMainsLibresVAD", daemon=True)
        self._thread_ml.start()

    def _arreter_mains_libres(self) -> None:
        self._stop_ml.set()
        if self._thread_ml and self._thread_ml.is_alive():
            self._thread_ml.join(timeout=2.0)
        self._thread_ml = None

    def _boucle_mains_libres(self) -> None:
        """Capture des segments vocaux courts quand la voix dépasse le seuil RMS et s'arrête."""
        freq = 16000
        bloc_s = 0.05
        bloc_samples = int(freq * bloc_s)
        pre_buffer_max = 10  # Conserve 0,5 s avant le déclenchement pour ne pas couper 'Oscar'
        preroll_ptt_max = 6  # Conserve 0,3 s de pré-roll pour le PTT (évite la 1re syllabe coupée)

        while not self._stop_ml.is_set():
            # Ne pas garder le micro ouvert pendant un PTT actif ou pendant que le TTS parle
            if self._ptt_en_cours.is_set() or self._est_tts_en_cours():
                time.sleep(0.10)
                continue

            pre_buffer: list[np.ndarray] = []
            blocs_voix: list[np.ndarray] = []
            en_parole = False
            ts_derniere_voix = 0.0
            ts_debut_parole = 0.0

            try:
                with sd.InputStream(samplerate=freq, channels=1, dtype="float32", blocksize=bloc_samples) as stream:
                    while not self._stop_ml.is_set():
                        if self._ptt_en_cours.is_set() or self._est_tts_en_cours():
                            break
                        data, _overflow = stream.read(bloc_samples)
                        chunk = data.copy().flatten()
                        now = time.time()
                        # Alimente en continu le tampon pré-roll PTT (0,30 s) tant que le micro tourne
                        with self._lock:
                            self._preroll_chunks.append(chunk)
                            if len(self._preroll_chunks) > preroll_ptt_max:
                                self._preroll_chunks.pop(0)
                            self._preroll_ts = now
                        rms = float(np.sqrt(np.mean(chunk * chunk)))
                        seuil = float(self.config.get("mains_libres_seuil_rms", 0.018))
                        silence_fin = float(self.config.get("mains_libres_silence_fin_s", 1.1))

                        if not en_parole:
                            pre_buffer.append(chunk)
                            if len(pre_buffer) > pre_buffer_max:
                                pre_buffer.pop(0)
                            if rms >= seuil:
                                en_parole = True
                                ts_debut_parole = now
                                ts_derniere_voix = now
                                blocs_voix = list(pre_buffer)
                        else:
                            blocs_voix.append(chunk)
                            if rms >= seuil * 0.75:
                                ts_derniere_voix = now

                            duree = now - ts_debut_parole
                            if (now - ts_derniere_voix) >= silence_fin or duree >= 12.0:
                                if duree >= 0.45:
                                    audio = np.concatenate(blocs_voix, axis=0)
                                    try:
                                        self._queue_mains_libres.put_nowait(audio)
                                    except queue.Full:
                                        pass
                                en_parole = False
                                blocs_voix = []
                                pre_buffer = []
            except Exception as e:
                print(f"[MainsLibres] Pause micro temporaire : {e}")
                time.sleep(1.0)

    def consommer_preroll_ptt(self, max_age_s: float = 0.6) -> np.ndarray | None:
        """Retourne les 0,30 s d'audio captés juste avant l'appui PTT (si récents) pour ne jamais manger la 1re syllabe."""
        with self._lock:
            if not self._preroll_chunks or (time.time() - self._preroll_ts) > max_age_s:
                self._preroll_chunks.clear()
                return None
            audio = np.concatenate(self._preroll_chunks, axis=0)
            self._preroll_chunks.clear()
            return audio

    def lire_segment_mains_libres(self) -> np.ndarray | None:
        """Retourne sans bloquer le prochain segment audio capté en mode mains libres (ou None)."""
        try:
            return self._queue_mains_libres.get_nowait()
        except queue.Empty:
            return None
