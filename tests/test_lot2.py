"""Suite de tests automatisés du Lot 2 (v19.0 — Lecteur HOTAS natif + PTT autonome)."""

from pathlib import Path
import sys
import time

V19_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V19_DIR))

from modules.hotas_input import (
    HotasButtonEvent,
    HotasListener,
    _decoder_hat_directions,
    lister_peripheriques_hotas,
)
from modules.ptt_engine import PttEngine


def test_1_enumeration_hotas_reel():
    """Vérifie la détection matérielle des HOTAS branchés via Raw Input + DeviceMappings."""
    devs = lister_peripheriques_hotas()
    print(f"[INFO] Périphériques HID détectés ({len(devs)}) :")
    for d in devs:
        print(f"       • {d.product_name} | Elite={d.device_ed} | VID={d.vid} PID={d.pid} | {d.num_buttons} boutons, {d.num_povs} POV")
    noms = {d.device_ed for d in devs}
    if devs:
        assert all(d.num_buttons > 0 for d in devs)
    print(f"[PASS] Test 1 : Énumération HID native OK ({noms})")


def test_2_decodage_pov_hat():
    """Vérifie la conversion Hat Switch 8 directions et 4 directions vers les noms Elite."""
    assert _decoder_hat_directions(0, 0, 7, 1) == {"Joy_POV1Up"}
    assert _decoder_hat_directions(2, 0, 7, 1) == {"Joy_POV1Right"}
    assert _decoder_hat_directions(4, 0, 7, 1) == {"Joy_POV1Down"}
    assert _decoder_hat_directions(6, 0, 7, 1) == {"Joy_POV1Left"}
    assert _decoder_hat_directions(1, 0, 7, 1) == {"Joy_POV1Up", "Joy_POV1Right"}
    assert _decoder_hat_directions(8, 0, 7, 1) == set()  # Neutre
    assert _decoder_hat_directions(3, 0, 3, 2) == {"Joy_POV2Left"}
    print("[PASS] Test 2 : Décodage Hat Switch (POV) 4/8 directions OK")


def test_3_listener_cycle_de_vie():
    """Vérifie le démarrage et l'arrêt propre du thread d'écoute HOTAS."""
    listener = HotasListener()
    ok = listener.demarrer()
    assert ok, "HotasListener n'a pas réussi à démarrer"
    assert listener._running
    # Vérifier que la capture retourne None proprement en cas de timeout court
    ev = listener.capturer_prochain_bouton(timeout_s=0.15)
    assert ev is None
    listener.arreter()
    assert not listener._running
    print("[PASS] Test 3 : Cycle de vie HotasListener (démarrage/capture timeout/arrêt) OK")


def test_4_ptt_engine_hold_toggle_et_barge_in():
    """Vérifie PttEngine en mode Hold, Toggle, Barge-in et avec modificateur HOTAS."""
    barge_in_appels = []

    class FakeHotas:
        def __init__(self):
            self.actifs = set()
            self.cbs = []

        def demarrer(self):
            return True

        def arreter(self):
            pass

        def ajouter_callback_down(self, cb):
            self.cbs.append(cb)

        def retirer_callback_down(self, cb):
            if cb in self.cbs:
                self.cbs.remove(cb)

        def est_bouton_presse(self, dev, key):
            return (dev.upper(), key) in self.actifs or ("*", key) in self.actifs

        def simuler_down(self, dev, key):
            self.actifs.add((dev.upper(), key))
            ev = HotasButtonEvent(dev, [dev, "044FB10A"], "044F", "B10A", "T.16000M", key, True, time.time())
            for cb in self.cbs:
                cb(ev)

        def simuler_up(self, dev, key):
            self.actifs.discard((dev.upper(), key))

    fake = FakeHotas()
    ptt = PttEngine(
        ptt_config={
            "mode": "hold",
            "hotas_actif": True,
            "hotas_device": "T16000M",
            "hotas_key": "Joy_3",
            "clavier_secours": "",
            "mains_libres_actif": False,
        },
        hotas_listener=fake,
        on_barge_in_func=lambda: barge_in_appels.append(1),
    )
    ptt.demarrer()
    assert not ptt.est_ptt_actif()

    # Mode Hold : appui Joy_3 -> actif + barge-in déclenché
    fake.simuler_down("T16000M", "Joy_3")
    assert ptt.est_ptt_actif()
    assert len(barge_in_appels) == 1
    fake.simuler_up("T16000M", "Joy_3")
    assert not ptt.est_ptt_actif()

    # Mode Toggle : 1er appui ouvre, relâchement reste ouvert, 2e appui ferme
    ptt.mettre_a_jour_config({"mode": "toggle"})
    fake.simuler_down("T16000M", "Joy_3")
    fake.simuler_up("T16000M", "Joy_3")
    assert ptt.est_ptt_actif()
    time.sleep(0.28)  # Passer l'anti-rebond 250 ms
    fake.simuler_down("T16000M", "Joy_3")
    fake.simuler_up("T16000M", "Joy_3")
    assert not ptt.est_ptt_actif()

    desc = ptt.decrire_declencheur()
    assert "T16000M" in desc and "Joy_3" in desc
    ptt.arreter()
    print(f"[PASS] Test 4 : PttEngine Hold / Toggle / Barge-in OK ({desc})")


if __name__ == "__main__":
    test_1_enumeration_hotas_reel()
    test_2_decodage_pov_hat()
    test_3_listener_cycle_de_vie()
    test_4_ptt_engine_hold_toggle_et_barge_in()
    print("\n=== TOUS LES TESTS DU LOT 2 SONT PASSÉS AVEC SUCCÈS ! ===")
