"""Module de reconnaissance vocale locale (STT) avec Faster-Whisper et capture Sounddevice."""

import re
import time
import numpy as np
import sounddevice as sd
import keyboard
from faster_whisper import WhisperModel

FREQUENCE_AUDIO = 16000
MARGE_FIN_PTT_S = 0.18  # Conserve la fin de la dernière syllabe après relâchement du bouton PTT
STT_INCOMPRIS = "__STT_INCOMPRIS__"
STT_MOT_EVEIL_SEUL = "__STT_MOT_EVEIL_SEUL__"
_modele_whisper = None

PROMPTS_WHISPER = {
    "NORMAL": (
        "Ordres vocaux français Elite Dangerous : Oscar, active, désactive, quitte, ouvre, ferme, "
        "affiche, masque, efface, analyse système, ACS, FSS, DSS, ATH, HUD, VRS, FSD, "
        "com rapide, panneau des rôles, panneau de navigation, panneau d'inventaire, "
        "carte système, carte galactique, orbites, train d'atterrissage, phares, torche, "
        "cargaison, larguer la cargaison, mode furtif, caméra, antisèche, confirme, annule, "
        "outil de la combinaison, échantillonneur génétique, énergiseur, analyseur de profil, "
        "rengaine, ranger l'outil, arme principale, arme secondaire, recharger l'arme, "
        "roue d'inventaire, roue d'émoticônes, Menu Insight, cellule d'énergie, "
        "portefeuille d'exploration, exobiologie, bactérium, stratum, fonticulua, fungoida, tussock, osseus, electricae, "
        "mode scientifique, mode conseiller, mode copilote."
    ),
    "DICTEE": "Envoi, envoyer le message, poster le message, valider le message, expédier, paragraphe suivant, à la ligne, nouvelle ligne, corriger, effacer, stop.",
    "EPELLATION": "Alpha, Bravo, Charlie, Delta, Echo, Foxtrot, Golf, Hotel, India, Juliett, Kilo, Lima, Mike, November, Olivier, Papa, Quebec, Romeo, Sierra, Tango, Uniform, Victor, Whiskey, X-ray, Yankee, Zulu. Point, tiret, trait d'union, underscore, envoi, valider, corriger, effacer, stop."
}


def _est_hallucination_whisper(texte: str, prompt_initial: str = "") -> bool:
    """Détecte les hallucinations classiques de Whisper (boucles répétées ou copie du prompt)."""
    if not texte:
        return True
    t = re.sub(r"\s+", " ", texte).strip()
    t_low = t.lower()

    # 1. Phrases parasites connues de Whisper
    hallucinations = (
        "sous-titrage", "sous-titres", "amara.org",
        "merci d'avoir regardé", "merci d'avoir visionné",
        "glossaire français elite dangerous",
        "ordres vocaux français elite dangerous",
        "thank you for watching", "thanks for watching",
        "subtitles by", "please subscribe",
        "elite dangerous cockpit voice commands",
    )
    if any(h in t_low for h in hallucinations):
        return True

    # 2. Copie littérale d'un long morceau du prompt initial
    if prompt_initial and len(t_low) >= 24 and t_low in prompt_initial.lower():
        return True

    # 3. Boucle de répétition exacte (ex: "Qu'il te plaît. Qu'il te plaît." ou "X. Y. X. Y.")
    segments_p = [re.sub(r"[^a-z0-9àâäéèêëïîôöùûüç\s]", "", p.lower()).strip() for p in re.split(r"[.!?]+", t) if p.strip()]
    if len(segments_p) >= 2 and len(set(segments_p)) == 1 and len(segments_p[0]) >= 5:
        return True
    if len(segments_p) >= 4 and segments_p[:2] == segments_p[2:4]:
        return True

    return False


def _corriger_termes_ed(texte: str) -> str:
    """Corrige les confusions phonétiques récurrentes de Whisper sur les acronymes Elite Dangerous."""
    if not texte:
        return texte
    # "la TH", "la T.H.", "l'AT H", "l'A.T.H." -> "l'ATH"
    texte = re.sub(r"\b(?:la\s+t\.?\s*h\.?|l['’]\s*a\.?\s*t\.?\s*h\.?|l['’]\s*at\s+h)\b", "l'ATH", texte, flags=re.IGNORECASE)
    # "ton TH" / "le TH" -> "l'ATH"
    texte = re.sub(r"\b(?:le|ton)\s+t\.?\s*h\.?\b", "l'ATH", texte, flags=re.IGNORECASE)
    # Confusions phonétiques juste après un verbe d'action d'affichage ("rétabli/affiche/masque/active la cache/tâche/hache")
    verbes_ath = (
        r"(?:active[rz]?|r[ée]active[rz]?|d[ée]sactive[rz]?|affiche[rz]?|masque[rz]?|"
        r"r[ée]tabli[rstz]?|remet[st]?|remettre|enl[èe]ve[rz]?|coupe[rz]?|cache[rz]?)"
    )
    texte = re.sub(
        rf"(\b{verbes_ath}\s+)(?:la\s+(?:cache|t[âa]che|hache|th)|l['’]at[eé]?)\b",
        r"\1l'ATH",
        texte,
        flags=re.IGNORECASE
    )
    # Confusions phonétiques autour de "l'ACS" ("la CS", "quitte la CS", "kitler-cs", "kit plus s")
    texte = re.sub(r"\b(?:la\s+c\.?\s*s\.?|l['’]\s*a\.?\s*c\.?\s*s\.?)\b", "l'ACS", texte, flags=re.IGNORECASE)
    texte = re.sub(
        r"^\s*(?:kitler[\s\-]*cs|kit\s+plus\s+s|kit\s+l[ae]\s*c\.?\s*s\.?|quitte?\s+l[ae]\s+c\.?\s*s\.?)\s*[.!?]*\s*$",
        "Quitte l'ACS.",
        texte,
        flags=re.IGNORECASE
    )
    # Confusions phonétiques anglaises sur le verbe "Quitte ..." en début d'ordre cockpit ("Hit/Quit/Kit/Keep ...")
    texte = re.sub(
        r"^\s*(?:hit|quit|kit|keep)\s+(l['’]\s*(?:analyse\w*\s+(?:du\s+)?syst[èe]me?|acs|ass)|le\s+(?:fss|dss|mode\s+acs|mode\s+fss)|la\s+cam[ée]ra)\b",
        r"Quitte \1",
        texte,
        flags=re.IGNORECASE,
    )
    # Confusion phonétique Whisper sur "Passe en mode conseiller/scientifique/copilote" ("pas sans mot de ...")
    texte = re.sub(
        r"\bpas\s+sans\s+mots?\s+de\s+(conseiller|scientifique|copilote|standard|discussion)\b",
        r"passe en mode \1",
        texte,
        flags=re.IGNORECASE,
    )
    return texte


PROMPTS_WHISPER_EN = {
    "NORMAL": "Elite Dangerous cockpit voice commands: FSS, DSS, SRV, FSD, Supercruise, Chaff, Heat Sink, Silent Running, Landing Gear, Cargo Scoop, Pips, GalNet, Oscar, Jarvis.",
    "DICTEE": "English dictation for Elite Dangerous in-game chat.",
    "EPELLATION": "NATO phonetic alphabet: Alpha, Bravo, Charlie, Delta, Echo, Foxtrot, Oliver, Omega, Dash, Space.",
}


def corriger_phonetique_en(texte: str) -> str:
    """Corrige les confusions phonétiques classiques de Whisper en anglais dans Elite Dangerous."""
    if not texte:
        return ""
    # F.S.S. / D.S.S. / S.R.V. / F.S.D. avec points ou espaces
    texte = re.sub(r"\bf\.?\s*s\.?\s*s\.?\b", "FSS", texte, flags=re.IGNORECASE)
    texte = re.sub(r"\bd\.?\s*s\.?\s*s\.?\b", "DSS", texte, flags=re.IGNORECASE)
    texte = re.sub(r"\bs\.?\s*r\.?\s*v\.?\b", "SRV", texte, flags=re.IGNORECASE)
    texte = re.sub(r"\bf\.?\s*s\.?\s*d\.?\b", "FSD", texte, flags=re.IGNORECASE)
    # Confusions fréquentes : chaff <-> shaft/chef
    texte = re.sub(r"\b(fire|deploy|launch|pop)\s+(?:shaft|chef|chaf)\b", r"\1 chaff", texte, flags=re.IGNORECASE)
    # Confusions FSS/DSS : "open excess/assess" -> "open FSS", "exit thesis" -> "exit DSS"
    texte = re.sub(r"\b(open|enter|exit|close|leave)\s+(?:excess|assess|f\s+s\s+s)\b", r"\1 FSS", texte, flags=re.IGNORECASE)
    texte = re.sub(r"\b(exit|close|leave)\s+(?:thesis|d\s+s\s+s)\b", r"\1 DSS", texte, flags=re.IGNORECASE)
    # Heat sink / heat sync / heatsink
    texte = re.sub(r"\b(?:heatsink|heat\s+sync)\b", "heat sink", texte, flags=re.IGNORECASE)
    # Pips / peeps / peps
    texte = re.sub(r"\b(reset|balance|divert|max|full)\s+peeps\b", r"\1 pips", texte, flags=re.IGNORECASE)
    # Cargo scoop / cargo scope
    texte = re.sub(r"\bcargo\s+scope\b", "cargo scoop", texte, flags=re.IGNORECASE)
    # Supercruise / GalNet / Jarvis
    texte = re.sub(r"\bsuper\s+cruise\b", "Supercruise", texte, flags=re.IGNORECASE)
    texte = re.sub(r"\bgal\s+net\b", "GalNet", texte, flags=re.IGNORECASE)
    texte = re.sub(r"\b(?:jervis|garvis)\b", "Jarvis", texte, flags=re.IGNORECASE)
    return texte


def initialiser_whisper(model_size="large-v3-turbo", device="cuda", compute_type="float16") -> WhisperModel:
    """Initialise et met en cache le modèle Faster-Whisper (GPU NVIDIA CUDA, fallback auto CPU)."""
    global _modele_whisper
    if _modele_whisper is None:
        try:
            print(f"[STT] Chargement du modèle Faster-Whisper ({model_size} sur {device})...")
            _modele_whisper = WhisperModel(model_size, device=device, compute_type=compute_type)
            print("[STT] Modèle Faster-Whisper prêt (mode GPU CUDA).")
        except Exception as e:
            print(f"[STT] GPU CUDA indisponible ({type(e).__name__}) -> bascule automatique en mode CPU (small / int8)...")
            _modele_whisper = WhisperModel("small", device="cpu", compute_type="int8")
            print("[STT] Modèle Faster-Whisper prêt (mode CPU).")
    return _modele_whisper


def transcrire_audio_buffer(
    audio_complet: np.ndarray,
    nom_ia: str = "Oscar",
    mode_actuel: str = "NORMAL",
    exiger_mot_eveil: bool = False,
) -> str:
    """Transcrit un buffer audio float32 16 kHz avec AGC doux, filtrage hallucinations, confiance et mot d'éveil optionnel."""
    if audio_complet is None or len(audio_complet) < FREQUENCE_AUDIO * 0.35:
        return ""

    # Pré-traitement audio : retrait composante continue + normalisation douce du gain (AGC)
    # Permet de parler à voix naturelle sans s'approcher ni crier dans le micro.
    audio_prep = np.asarray(audio_complet, dtype=np.float32).flatten()
    audio_prep = audio_prep - float(np.mean(audio_prep))
    peak = float(np.max(np.abs(audio_prep)))
    if 0.006 < peak < 0.78:
        gain = min(10.0, 0.82 / peak)
        audio_prep = np.clip(audio_prep * gain, -1.0, 1.0)
    # Marge silence 120 ms début/fin pour que Whisper & Silero VAD ne coupent jamais la 1re consonne
    pad_sil = np.zeros(int(FREQUENCE_AUDIO * 0.12), dtype=np.float32)
    audio_prep = np.concatenate([pad_sil, audio_prep, pad_sil])

    modele = initialiser_whisper()
    from modules.i18n import obtenir_langue
    lang_active = obtenir_langue()
    prompts_map = PROMPTS_WHISPER_EN if lang_active == "en" else PROMPTS_WHISPER
    initial_prompt = prompts_map.get(mode_actuel, None)

    try:
        segments_iter, _ = modele.transcribe(
            audio_prep,
            language=lang_active,
            task="transcribe",
            beam_size=5,
            initial_prompt=initial_prompt,
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 400, "threshold": 0.30, "speech_pad_ms": 300},
            no_speech_threshold=0.6
        )
        segments = list(segments_iter)
    except Exception:
        segments_iter, _ = modele.transcribe(
            audio_prep,
            language=lang_active,
            task="transcribe",
            beam_size=5,
            initial_prompt=initial_prompt,
            condition_on_previous_text=False
        )
        segments = list(segments_iter)

    texte = " ".join([segment.text for segment in segments]).strip()
    if not texte:
        return ""

    # Filtrage des hallucinations courantes, copies du prompt et boucles répétées de Whisper
    if _est_hallucination_whisper(texte, initial_prompt or ""):
        if not exiger_mot_eveil:
            print(f"[STT] Hallucination / boucle Whisper filtrée : '{texte}'")
            return STT_INCOMPRIS if mode_actuel == "NORMAL" else ""
        return ""

    # Contrôle de confiance Whisper en mode NORMAL
    if mode_actuel == "NORMAL" and segments:
        logprobs = [getattr(s, "avg_logprob", 0.0) for s in segments if getattr(s, "avg_logprob", None) is not None]
        no_speechs = [getattr(s, "no_speech_prob", 0.0) for s in segments if getattr(s, "no_speech_prob", None) is not None]
        moy_logprob = sum(logprobs) / len(logprobs) if logprobs else 0.0
        max_no_speech = max(no_speechs) if no_speechs else 0.0
        if max_no_speech > 0.78 or (moy_logprob < -1.15 and len(texte) < 35):
            if not exiger_mot_eveil:
                print(f"[STT] Confiance trop faible (logprob={moy_logprob:.2f}, no_speech={max_no_speech:.2f}) pour : '{texte}'")
                return STT_INCOMPRIS
            return ""

    return _filtrer_et_normaliser_texte(texte, nom_ia, mode_actuel, exiger_mot_eveil)


def extraire_apres_mot_eveil(texte: str, nom_ia: str = "Oscar", exiger_mot_eveil: bool = False) -> str:
    """Gère le mot d'éveil en mode double :
    - 'Oscar' seul (exiger_mot_eveil=True) -> retourne STT_MOT_EVEIL_SEUL (pour réponse vocale + écoute suite).
    - 'Oscar, sors le train' -> retourne 'sors le train' directement.
    - Autre phrase sans mot d'éveil (exiger_mot_eveil=True) -> retourne '' (ignoré silencieusement).
    """
    t = str(texte or "").strip()
    if not t:
        return ""
    nom_clean = re.escape(nom_ia.strip().lower())
    m_eveil = re.match(
        rf"^(?:hey\s+|hi\s+|hello\s+|yo\s+|h[eé]\s+|ok\s+|dis\s+|salut\s+|bonjour\s+)?{nom_clean}(?:[\s,.:!?-]+(.*))?$",
        t,
        flags=re.IGNORECASE,
    )
    if exiger_mot_eveil:
        if not m_eveil:
            return ""
        reste = (m_eveil.group(1) or "").strip(" ,.:!?-")
        return reste if reste else STT_MOT_EVEIL_SEUL
    if m_eveil:
        reste = (m_eveil.group(1) or "").strip()
        if reste:
            return reste
    return t


def _filtrer_et_normaliser_texte(texte: str, nom_ia: str, mode_actuel: str, exiger_mot_eveil: bool) -> str:
    texte = extraire_apres_mot_eveil(texte, nom_ia=nom_ia, exiger_mot_eveil=exiger_mot_eveil)
    if texte == STT_MOT_EVEIL_SEUL or not texte:
        return texte

    # Nettoyage de fin de communication
    for mot in ["terminé.", "terminé", "terminée.", "terminée"]:
        if texte.lower().endswith(mot):
            texte = texte[:-len(mot)].strip()
            break

    if not texte:
        return ""

    # Correction phonétique ciblée en mode normal (FR ou EN)
    if mode_actuel == "NORMAL":
        from modules.i18n import est_en
        texte = corriger_phonetique_en(texte) if est_en() else _corriger_termes_ed(texte)

    return texte


def enregistrer_et_transcrire(
    touche_micro: str = "",
    nom_ia: str = "Oscar",
    mode_actuel: str = "NORMAL",
    on_debut_ecoute=None,
    on_fin_ecoute=None,
    est_touche_maintenue_func=None,
    pre_roll_audio: np.ndarray | None = None,
) -> str:
    """Enregistre le son tant que le déclencheur PTT (HOTAS, clavier ou toggle) est actif, puis transcrit."""
    initialiser_whisper()
    blocs_audio = []

    def callback_audio(indata, frames, time_info, status):
        blocs_audio.append(indata.copy())

    verifier_maintien = est_touche_maintenue_func or (lambda: bool(touche_micro) and keyboard.is_pressed(touche_micro))

    if on_debut_ecoute:
        try:
            on_debut_ecoute()
        except Exception:
            pass

    try:
        with sd.InputStream(
            samplerate=FREQUENCE_AUDIO,
            channels=1,
            dtype='float32',
            blocksize=400,
            callback=callback_audio,
        ):
            while verifier_maintien():
                time.sleep(0.03)
            # Petite marge après relâchement du PTT pour ne jamais tronquer la dernière syllabe
            time.sleep(MARGE_FIN_PTT_S)
    finally:
        if on_fin_ecoute:
            try:
                on_fin_ecoute()
            except Exception:
                pass

    # Attente brève de relâchement des modificateurs clavier (si déclenchement clavier secours)
    t_wait = time.time()
    while (keyboard.is_pressed('ctrl') or keyboard.is_pressed('shift')) and (time.time() - t_wait < 0.25):
        time.sleep(0.01)

    if not blocs_audio:
        return ""

    audio_complet = np.concatenate(blocs_audio, axis=0).flatten()
    if pre_roll_audio is not None and len(pre_roll_audio) > 0:
        audio_complet = np.concatenate([np.asarray(pre_roll_audio, dtype=np.float32).flatten(), audio_complet])
    return transcrire_audio_buffer(
        audio_complet,
        nom_ia=nom_ia,
        mode_actuel=mode_actuel,
        exiger_mot_eveil=False,
    )
