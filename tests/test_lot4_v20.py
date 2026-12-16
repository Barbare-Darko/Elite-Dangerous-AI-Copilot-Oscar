"""Tests automatisés v20.0 — Lot 4 : Perspective HUD auto, Lifting bandeau Console & Conflits <Primary> Atelier."""

import math
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import console_gui
from modules.binds_manager import BindsManager, InputSlot
from modules.config_loader import FICHIER_CATALOGUE_ED
from modules.hud_overlay import _calculer_coeffs_perspective, calculer_quad_perspective_auto
from modules.telemetry_ed import est_evenement_attaque_reelle


class TestAlerteCombatMinage(unittest.TestCase):
    def test_under_attack_reel_vs_faux_positifs(self):
        self.assertTrue(est_evenement_attaque_reelle({"event": "UnderAttack", "Target": "You"}))
        self.assertTrue(est_evenement_attaque_reelle({"event": "UnderAttack", "Target": "Mothership"}))
        self.assertTrue(est_evenement_attaque_reelle({"event": "UnderAttack"}))
        self.assertFalse(est_evenement_attaque_reelle({"event": "UnderAttack", "Target": "Fighter"}))
        self.assertFalse(est_evenement_attaque_reelle({"event": "MiningRefined"}))


class TestPerspectiveHudAuto(unittest.TestCase):
    def test_symetrie_gauche_droite_et_bornes(self):
        wp, hp, ms = 600.0, 320.0, 36.0
        sw, sh = 1920.0, 1080.0

        # Panneau à gauche (x=180, y=540) : bord droit (vers centre) plus court que bord gauche
        q_g = calculer_quad_perspective_auto(180, 540, sw, sh, wp, hp, ms)
        h_gauche = q_g[3][1] - q_g[0][1]
        h_droite = q_g[2][1] - q_g[1][1]
        self.assertLess(h_droite, h_gauche)

        # Panneau à droite (x=1740, y=540) : bord gauche (vers centre) plus court que bord droit
        q_d = calculer_quad_perspective_auto(1740, 540, sw, sh, wp, hp, ms)
        h_gauche_d = q_d[3][1] - q_d[0][1]
        h_droite_d = q_d[2][1] - q_d[1][1]
        self.assertLess(h_gauche_d, h_droite_d)
        self.assertAlmostEqual(h_droite, h_gauche_d, places=3)

        # Bornes strictes sans rognage + homographie résoluble
        pts_src = [(0.0, 0.0), (wp, 0.0), (wp, hp), (0.0, hp)]
        for quad in (q_g, q_d):
            for x, y in quad:
                self.assertGreaterEqual(x, 0.0)
                self.assertLessEqual(x, wp + 2 * ms)
                self.assertGreaterEqual(y, 0.0)
                self.assertLessEqual(y, hp + 2 * ms)
            coeffs = _calculer_coeffs_perspective(quad, pts_src)
            self.assertEqual(len(coeffs), 8)
            self.assertTrue(all(math.isfinite(c) for c in coeffs))

    def test_perspective_haut_vs_bas(self):
        wp, hp, ms = 600.0, 320.0, 36.0
        # En bas au centre : bord haut plus étroit que bord bas (effet tableau de bord)
        q_bas = calculer_quad_perspective_auto(960, 960, 1920, 1080, wp, hp, ms)
        w_top_b = q_bas[1][0] - q_bas[0][0]
        w_bot_b = q_bas[2][0] - q_bas[3][0]
        self.assertLess(w_top_b, w_bot_b)

        # En haut au centre : bord bas plus étroit que bord haut (effet panneau Comms)
        q_haut = calculer_quad_perspective_auto(960, 120, 1920, 1080, wp, hp, ms)
        w_top_h = q_haut[1][0] - q_haut[0][0]
        w_bot_h = q_haut[2][0] - q_haut[3][0]
        self.assertLess(w_bot_h, w_top_h)


class TestBandeauConsole2Lignes(unittest.TestCase):
    def test_ligne1_equipage_et_moteurs(self):
        l1 = console_gui.formater_bandeau_ligne1(
            "Oscar", "Jarvis", "Barbare Darko", "NVIDIA CUDA",
            "local", "fr-FR-HenriNeural", "fr_FR-upmc-medium#pierre",
            "openai", "gpt-4o-mini", "gemini", "gemini-3.5-flash-lite",
        )
        self.assertIn("Équipage : Oscar + Jarvis", l1)
        self.assertIn("Piper (pierre)", l1)
        self.assertIn("openai/gpt-4o-mini", l1)
        self.assertIn("Jarvis: gemini-3.5-flash-lite", l1)

    def test_ligne2_noms_humains_hotas_et_manette(self):
        labels = {
            "devices": {
                "T16000M": {"nom_humain": "Manche", "boutons": {"Joy_3": "Manche - Pouce Gauche"}},
                "GamePad": {"nom_humain": "Manette", "boutons": {"GamePad_LBumper": "Manette LB"}},
            }
        }
        ptt_cfg = {
            "mode": "hold",
            "hotas_actif": True,
            "hotas_device": "T16000M",
            "hotas_key": "Joy_3",
            "hotas_device_2": "GamePad",
            "hotas_key_2": "GamePad_LBumper",
            "mains_libres_actif": True,
        }
        l2_init = console_gui.formater_bandeau_ligne2(ptt_cfg, "ctrl+shift+f9", labels)
        self.assertIn("Manche - Pouce Gauche", l2_init)
        self.assertIn("Manette LB", l2_init)
        self.assertNotIn("Joy_3", l2_init)

        # Remplacement sur la ligne live imprimée par IA_Elite
        live = "[Mode Maintien] HOTAS (T16000M : Joy_3) | Manette (GamePad : GamePad_LBumper) | Clavier (CTRL+SHIFT+F9)"
        l2_live = console_gui.formater_bandeau_ligne2(ptt_cfg, "ctrl+shift+f9", labels, desc_ptt_live=live)
        self.assertIn("Manche - Pouce Gauche", l2_live)
        self.assertIn("Manette LB", l2_live)
        self.assertNotIn("Joy_3", l2_live)


class TestConflitsPrimaryAtelier(unittest.TestCase):
    def test_detection_doublon_primary_meme_contexte(self):
        bm = BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
        slot_dup = InputSlot(device="T16000M", key="Joy_9")
        modifs_p = {
            "LandingGearToggle": slot_dup,
            "ToggleCargoScoop": slot_dup,
        }
        conflits = [
            c for c in bm.verifier_conflit_primary("LandingGearToggle", slot_dup, modifs_p, {})
            if c.get("meme_contexte", True) and c.get("slot") == "Primary"
        ]
        self.assertTrue(any(c.get("tag") == "ToggleCargoScoop" for c in conflits))

        # Vérifier qu'un doublon dans un autre contexte (VRS) n'est PAS signalé comme conflit même contexte
        modifs_vrs = {
            "LandingGearToggle": slot_dup,
            "ToggleDriveAssist": slot_dup,
        }
        conflits_vrs = [
            c for c in bm.verifier_conflit_primary("LandingGearToggle", slot_dup, modifs_vrs, {})
            if c.get("meme_contexte", True) and c.get("slot") == "Primary"
        ]
        self.assertFalse(any(c.get("tag") == "ToggleDriveAssist" for c in conflits_vrs))


if __name__ == "__main__":
    unittest.main(verbosity=2)
