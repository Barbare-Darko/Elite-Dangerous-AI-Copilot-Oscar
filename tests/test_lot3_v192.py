"""Tests unitaires et benchmark réel Lot 3 v19.2 : TTS 100 % local Piper (optionnel) & Barge-in."""

import io
from pathlib import Path
import sys
import tempfile
import time
import wave

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import modules.tts_engine as tts


def test_conversion_vitesse_length_scale():
    assert tts._vitesse_vers_length_scale("+0%") == 1.0
    assert tts._vitesse_vers_length_scale("+8%") < 1.0
    assert tts._vitesse_vers_length_scale("-15%") > 1.0
    assert 0.55 <= tts._vitesse_vers_length_scale("+100%") <= 1.65
    assert 0.55 <= tts._vitesse_vers_length_scale("-90%") <= 1.65
    print("[OK] Conversion vitesse Edge (%) <-> length_scale Piper")


def test_catalogue_voix_fr_et_etat_vide():
    assert "fr_FR-tom-medium" in tts.VOIX_PIPER_FR
    assert "fr_FR-upmc-medium#pierre" in tts.VOIX_PIPER_FR
    assert "fr_FR-siwis-medium" in tts.VOIX_PIPER_FR
    assert tts.VOIX_PIPER_FR["fr_FR-upmc-medium#pierre"]["speaker_id"] == 1
    assert tts.VOIX_PIPER_FR["fr_FR-upmc-medium#jessica"]["speaker_id"] == 0

    with tempfile.TemporaryDirectory() as tmp:
        st = tts.etat_tts_local("fr_FR-tom-medium", dossier_base=Path(tmp))
        assert st["moteur_ok"] is False
        assert st["voix_ok"] is False
        assert st["pret"] is False
    print("[OK] Catalogue 5 voix FR Piper (3 hommes, 2 femmes) & détection état vide")


def test_installation_et_latence_reelle_piper():
    ok, msg = tts.installer_tts_local("fr_FR-tom-medium", on_status=lambda m: print(f"  [DL] {m}"))
    assert ok, f"Échec installation Piper : {msg}"
    st = tts.etat_tts_local("fr_FR-tom-medium")
    assert st["pret"] is True, st

    # 1er appel (démarrage à froid + chargement modèle ONNX)
    t0 = time.monotonic()
    wav1 = tts._piper_worker.synthetiser_wav_bytes("Systèmes en ligne, Commandant.", "fr_FR-tom-medium", "+8%")
    ms_froid = int((time.monotonic() - t0) * 1000)
    assert len(wav1) > 4000
    with wave.open(io.BytesIO(wav1), "rb") as wf:
        assert wf.getnchannels() == 1
        sr = wf.getframerate()
        assert 16000 <= sr <= 48000, f"Fréquence inattendue : {sr}"
        duree_s = wf.getnframes() / sr
        assert duree_s > 0.4

    # 2e appel (processus Piper résident CHAUD en RAM !)
    t1 = time.monotonic()
    wav2 = tts._piper_worker.synthetiser_wav_bytes(
        "Train d'atterrissage rentré, Commandant. Essayez de ne pas rayer la peinture.",
        "fr_FR-tom-medium",
        "+8%",
    )
    ms_chaud = int((time.monotonic() - t1) * 1000)
    assert len(wav2) > 8000

    # 3e appel (cache mémoire phrase courte -> ~0 ms)
    _ = tts._generer_wav_piper_avec_cache("C'est fait !", "fr_FR-tom-medium", "+8%")
    t2 = time.monotonic()
    wav3 = tts._generer_wav_piper_avec_cache("C'est fait !", "fr_FR-tom-medium", "+8%")
    ms_cache = int((time.monotonic() - t2) * 1000)
    assert len(wav3) > 2000
    assert ms_cache < 15

    # 4e appel : voix multi-locuteur UPMC Pierre (après assainissement auto des clés multi-codepoints JSON)
    if tts.etat_tts_local("fr_FR-upmc-medium#pierre")["pret"]:
        wav_p = tts._piper_worker.synthetiser_wav_bytes("Systèmes en ligne, Commandant.", "fr_FR-upmc-medium#pierre", "+8%")
        assert len(wav_p) > 8000

    tts.fermer_moteur_local()
    print(f"[OK] Piper TTS réel : 1er appel à froid = {ms_froid} ms | à chaud = {ms_chaud} ms | cache = {ms_cache} ms (audio {duree_s:.2f} s)")


if __name__ == "__main__":
    test_conversion_vitesse_length_scale()
    test_catalogue_voix_fr_et_etat_vide()
    test_installation_et_latence_reelle_piper()
    print("=== TOUS LES TESTS LOT 3 v19.2 PASSÉS ===")
