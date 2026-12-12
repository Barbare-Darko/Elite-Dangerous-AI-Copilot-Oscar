"""Tests unitaires Lot 1 v19.2 : Manette Xbox (XInput), Axes en butée & Polish."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.binds_guide import formater_slot_humain, traduire_bouton_humain
from modules.binds_manager import InputSlot
from modules.hotas_input import (
    AXE_SEUIL_OFF,
    AXE_SEUIL_ON,
    HotasListener,
    XINPUT_TRIGGER_SEUIL_OFF,
    XINPUT_TRIGGER_SEUIL_ON,
    _decoder_xinput_gamepad,
    _detecter_axes_en_butee,
    _est_controleur_xinput_doublon,
    est_cle_axe_butee,
    lister_peripheriques_hotas,
)
from modules.ptt_engine import PttEngine


def test_decodage_xinput_boutons_dpad_gachettes():
    repos: dict[str, int] = {}
    actifs: set[str] = set()

    # Appui A (0x1000) + LB (0x0100) + DPadUp (0x0001) + LT à fond (200)
    actifs = _decoder_xinput_gamepad(
        w_buttons=0x1000 | 0x0100 | 0x0001,
        b_left_trigger=200,
        b_right_trigger=30,
        s_thumb_lx=0,
        s_thumb_ly=0,
        s_thumb_rx=0,
        s_thumb_ry=0,
        anciens_actifs=actifs,
        axes_repos=repos,
        inclure_axes=False,
    )
    assert actifs == {"GamePad_FaceDown", "GamePad_LBumper", "GamePad_DPadUp", "Pos_GamePad_LTrigger"}, actifs

    # Hystérésis gâchette LT : reste active au-dessus du seuil OFF, se relâche en dessous
    actifs = _decoder_xinput_gamepad(
        w_buttons=0,
        b_left_trigger=XINPUT_TRIGGER_SEUIL_OFF + 5,
        b_right_trigger=XINPUT_TRIGGER_SEUIL_ON - 5,
        s_thumb_lx=0, s_thumb_ly=0, s_thumb_rx=0, s_thumb_ry=0,
        anciens_actifs=actifs, axes_repos=repos, inclure_axes=False,
    )
    assert "Pos_GamePad_LTrigger" in actifs
    assert "Pos_GamePad_RTrigger" not in actifs

    actifs = _decoder_xinput_gamepad(
        w_buttons=0,
        b_left_trigger=XINPUT_TRIGGER_SEUIL_OFF - 10,
        b_right_trigger=255,
        s_thumb_lx=0, s_thumb_ly=0, s_thumb_rx=0, s_thumb_ry=0,
        anciens_actifs=actifs, axes_repos=repos, inclure_axes=False,
    )
    assert "Pos_GamePad_LTrigger" not in actifs
    assert "Pos_GamePad_RTrigger" in actifs
    print("[OK] Décodage XInput boutons, D-Pad & hystérésis gâchettes LT/RT")


def test_axes_en_butee_palette_et_immunite_throttle():
    repos: dict[str, int] = {}
    actifs: set[str] = set()

    # 1er relevé : capture position de repos (throttle calé à -28000, palette RZ centrée à 120)
    actifs = _detecter_axes_en_butee(
        {"ZAxis": -28000, "RZAxis": 120},
        repos,
        actifs,
    )
    assert actifs == set(), f"Aucun déclenchement attendu au repos : {actifs}"

    # Petit tremblement throttle (-27500) + poussée franche palette droite (+26000)
    actifs = _detecter_axes_en_butee(
        {"ZAxis": -27500, "RZAxis": 26000},
        repos,
        actifs,
    )
    assert actifs == {"Pos_Joy_RZAxis"}, f"Attendu Pos_Joy_RZAxis, obtenu {actifs}"

    # Hystérésis : retour partiel (+10000 > SEUIL_OFF) reste actif
    actifs = _detecter_axes_en_butee(
        {"ZAxis": -27500, "RZAxis": 120 + AXE_SEUIL_OFF + 500},
        repos,
        actifs,
    )
    assert actifs == {"Pos_Joy_RZAxis"}

    # Retour au centre -> relâchement propre
    actifs = _detecter_axes_en_butee(
        {"ZAxis": -27500, "RZAxis": 500},
        repos,
        actifs,
    )
    assert actifs == set()

    # Poussée franche palette gauche (-26000)
    actifs = _detecter_axes_en_butee(
        {"ZAxis": -27500, "RZAxis": -26000},
        repos,
        actifs,
    )
    assert actifs == {"Neg_Joy_RZAxis"}

    # Vérification sticks manette Xbox en mode capture axes
    repos_gp: dict[str, int] = {}
    actifs_gp: set[str] = set()
    actifs_gp = _decoder_xinput_gamepad(0, 0, 0, 100, -100, 0, 0, actifs_gp, repos_gp, inclure_axes=True)
    assert actifs_gp == set()
    actifs_gp = _decoder_xinput_gamepad(0, 0, 0, 100 + AXE_SEUIL_ON + 1000, 0, 0, -28000, actifs_gp, repos_gp, inclure_axes=True)
    assert actifs_gp == {"Pos_GamePad_LStickX", "Neg_GamePad_RStickY"}, actifs_gp
    print("[OK] Axes en butée (> 45 %, hystérésis 25 %, immunité throttle fixe)")


def test_deduplication_xinput_vs_hotas():
    assert _est_controleur_xinput_doublon("GamePad", "045E", "028E", "Controller (XBOX 360 For Windows)") is True
    assert _est_controleur_xinput_doublon("045E0B12", "045E", "0B12", "Controller (Xbox Series X)") is True
    assert _est_controleur_xinput_doublon("T16000M", "044F", "B10A", "T.16000M Joystick") is False
    assert _est_controleur_xinput_doublon("T16000MTHROTTLE", "044F", "B687", "TWCS Throttle") is False
    assert _est_controleur_xinput_doublon("DualShock4", "054C", "0BA0", "Wireless Controller") is False
    print("[OK] Déduplication DirectInput8 / XInput sans faux positifs HOTAS")


def test_traductions_fr_gamepad_et_axes():
    assert traduire_bouton_humain("GamePad", "GamePad_FaceDown") == "Manette bouton A"
    assert traduire_bouton_humain("GamePad", "Pos_GamePad_LTrigger") == "Manette gâchette LT"
    assert traduire_bouton_humain("GamePad", "GamePad_DPadLeft") == "Manette croix gauche"
    assert traduire_bouton_humain("GamePad", "Pos_GamePad_RStickX") == "Manette stick D droite"
    assert traduire_bouton_humain("T16000MTHROTTLE", "Pos_Joy_RZAxis") == "Throttle axe RZ +"
    assert traduire_bouton_humain("T16000MTHROTTLE", "Neg_Joy_RZAxis") == "Throttle axe RZ -"

    slot_combo = InputSlot(
        device="GamePad",
        key="GamePad_FaceUp",
        modifiers=[("GamePad", "GamePad_LBumper")],
    )
    assert formater_slot_humain(slot_combo) == "Manette LB + Manette bouton Y"
    print("[OK] Traductions FR GamePad Xbox & axes Pos_Joy/Neg_Joy")


def test_ptt_auto_axes_et_polish_i18n():
    assert est_cle_axe_butee("Pos_Joy_RZAxis") is True
    assert est_cle_axe_butee("Neg_GamePad_LStickY") is True
    assert est_cle_axe_butee("Pos_GamePad_LTrigger") is False
    assert est_cle_axe_butee("Joy_3") is False

    # Vérifie que PttEngine active automatiquement la détection d'axes si PTT = Pos_Joy_RZAxis
    hl = HotasListener()
    ptt = PttEngine(
        ptt_config={"hotas_actif": True, "hotas_device": "T16000MTHROTTLE", "hotas_key": "Pos_Joy_RZAxis"},
        hotas_listener=hl,
    )
    ptt.demarrer()
    try:
        assert ptt._axes_ptt_actifs is True
        assert hl._nb_clients_axes == 1
        ptt.mettre_a_jour_config({"hotas_key": "GamePad_FaceDown", "hotas_device": "GamePad"})
        assert ptt._axes_ptt_actifs is False
        assert hl._nb_clients_axes == 0
    finally:
        ptt.arreter()
        hl.arreter()

    # Vérifie aussi le PTT secondaire (HOTAS principal + Manette Xbox alternatif en parallèle)
    from modules.hotas_input import HotasButtonEvent
    ptt2 = PttEngine(
        ptt_config={
            "hotas_actif": True,
            "hotas_device": "T16000M",
            "hotas_key": "Joy_3",
            "hotas_device_2": "GamePad",
            "hotas_key_2": "GamePad_Back",
        },
        hotas_listener=hl,
    )
    ev_stick = HotasButtonEvent("T16000M", ["T16000M"], "044F", "B10A", "T.16000M", "Joy_3", True, 0.0)
    ev_pad = HotasButtonEvent("GamePad", ["GamePad"], "045E", "XINP", "Manette Xbox", "GamePad_Back", True, 0.0)
    ev_other = HotasButtonEvent("GamePad", ["GamePad"], "045E", "XINP", "Manette Xbox", "GamePad_FaceDown", True, 0.0)
    assert ptt2._correspond_bouton_hotas(ev_stick) is True
    assert ptt2._correspond_bouton_hotas(ev_pad) is True
    assert ptt2._correspond_bouton_hotas(ev_other) is False
    desc2 = ptt2.decrire_declencheur()
    assert "T16000M : Joy_3" in desc2 and "Manette (GamePad : GamePad_Back)" in desc2, desc2

    # Vérifie le polish Onglet 2 dans gui_fr.json (gpt-4o-mini recommandé)
    i18n = json.loads((ROOT / "data" / "i18n" / "gui_fr.json").read_text(encoding="utf-8"))
    modeles = dict(i18n["modeles_openai_cerveau"])
    assert "recommandé" in modeles["gpt-4o-mini"].lower(), modeles["gpt-4o-mini"]
    assert "recommandé" not in modeles["gpt-4.1-mini"].lower(), modeles["gpt-4.1-mini"]
    print("[OK] Auto-activation axes PTT & polish Onglet 2 (gpt-4o-mini recommandé)")


if __name__ == "__main__":
    test_decodage_xinput_boutons_dpad_gachettes()
    test_axes_en_butee_palette_et_immunite_throttle()
    test_deduplication_xinput_vs_hotas()
    test_traductions_fr_gamepad_et_axes()
    test_ptt_auto_axes_et_polish_i18n()
    devs = lister_peripheriques_hotas()
    print(f"[INFO] Périphériques détectés en direct ({len(devs)}) :")
    for d in devs:
        print(f"   • {d.product_name} | Elite='{d.device_ed}' | {d.backend} | {d.num_buttons} btns, {d.num_povs} POV")
    print("=== TOUS LES TESTS LOT 1 v19.2 PASSÉS ===")
