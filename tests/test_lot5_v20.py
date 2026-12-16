"""Tests automatisés v20.0 — Lot 5 : Macros vocales multi-étapes & Profils PIP (BFS exact)."""

import sys
import tempfile
import types
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import modules.macros_ed as mac


class _FakeExec:
    def __init__(self, erreur_ctx=None, tag_manquant=None):
        self.appels = []
        self._erreur_ctx = erreur_ctx
        self._tag_manquant = tag_manquant

    def verifier_contexte_domaine(self, dom):
        return self._erreur_ctx

    def executer_tag_direct(self, tag, ordre_label=""):
        if tag == self._tag_manquant:
            return types.SimpleNamespace(executee=False, erreur=f"Touche absente pour {tag}")
        self.appels.append(("tag", tag))
        return types.SimpleNamespace(executee=True, erreur="")

    def executer_ordre(self, ordre):
        self.appels.append(("ordre", ordre))
        return types.SimpleNamespace(executee=True, evitee_etat=False, erreur="")


class TestSolveurPipBFS(unittest.TestCase):
    def test_exhaustif_toutes_combinaisons_pip_valides(self):
        """Prouve que calculer_sequence_pip atteint EXACTEMENT chaque (SYS, ENG, WEP) valide (somme=6)."""
        tag_vers_canal = {
            mac.TAGS_PIP["sys"]: 0,
            mac.TAGS_PIP["eng"]: 1,
            mac.TAGS_PIP["wep"]: 2,
        }
        nb_combos = 0
        for s in range(5):
            for e in range(5):
                w = 6 - s - e
                if 0 <= w <= 4:
                    nb_combos += 1
                    seq = mac.calculer_sequence_pip(s, e, w)
                    self.assertEqual(seq[0], mac.TAGS_PIP["reset"])
                    etat = (4, 4, 4)  # 2-2-2 après Reset
                    for tg in seq[1:]:
                        etat = mac._simuler_appui_pip(etat, tag_vers_canal[tg])
                    self.assertEqual(etat, (s * 2, e * 2, w * 2), f"Échec pour ({s},{e},{w}) avec {seq}")
        self.assertEqual(nb_combos, 19)

    def test_normalisation_somme_hors_borne(self):
        seq = mac.calculer_sequence_pip(4, 4, 4)
        self.assertEqual(seq[0], mac.TAGS_PIP["reset"])


class TestMacrosEd(unittest.TestCase):
    def test_macros_defaut_completes_et_resolubles(self):
        self.assertEqual(len(mac.MACROS_DEFAUT), 7)
        m_combat = mac.resoudre_macro_vocale("Mode Combat", mac.MACROS_DEFAUT)
        self.assertIsNotNone(m_combat)
        self.assertEqual(m_combat["id"], "pip_combat")

        m_att = mac.resoudre_macro_vocale("coupe l'atterrissage automatique", mac.MACROS_DEFAUT)
        self.assertIsNotNone(m_att)
        self.assertEqual(m_att["id"], "toggle_atterrissage_auto")

        # Résolution par nom complet (cas LLM [EXECUTE:Préparation atterrissage])
        m_prep = mac.resoudre_macro_vocale("Préparation atterrissage", mac.MACROS_DEFAUT)
        self.assertIsNotNone(m_prep)
        self.assertEqual(m_prep["id"], "prep_atterrissage")

    def test_bornes_validation_et_persistance_atomique(self):
        macro_sale = {
            "id": "test 1!",
            "nom": "Test Bornes",
            "domaine": "Inconnu",
            "phrases": "p1, p2",
            "etapes": [{"type": "pause", "ms": 99999}] * 20 + [{"type": "tag", "tag": "SetSpeedZero", "repetitions": 50}],
        }
        propre = mac.valider_et_normaliser_macro(macro_sale)
        self.assertEqual(propre["domaine"], "Vaisseau")
        self.assertEqual(len(propre["etapes"]), mac.MAX_ETAPES_MACRO)
        self.assertEqual(propre["etapes"][0]["ms"], mac.MAX_PAUSE_MS)

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "macros_test.json"
            mac.sauvegarder_macros([propre], p)
            relues = mac.charger_macros(p)
            self.assertEqual(len(relues), 1)
            self.assertEqual(relues[0]["nom"], "Test Bornes")

    def test_heritage_securite_critique(self):
        m_safe = mac.MACROS_DEFAUT[0]
        self.assertFalse(mac.macro_est_critique(m_safe))
        m_crit = {
            "id": "furtif_combo",
            "nom": "Furtif + Moteurs",
            "etapes": [{"type": "tag", "tag": "SilentRunning", "repetitions": 1}],
        }
        self.assertTrue(mac.macro_est_critique(m_crit))

    def test_execution_macro_complete_contexte_et_annulation(self):
        m_prep = mac.resoudre_macro_vocale("Préparation atterrissage", mac.MACROS_DEFAUT)
        ex = _FakeExec()
        res = mac.executer_macro(m_prep, ex, delai_inter_appui_s=0.0)
        self.assertTrue(res.executee)
        self.assertEqual(res.etapes_ok, len(m_prep["etapes"]))
        self.assertIn(("tag", "SetSpeedZero"), ex.appels)
        self.assertIn(("ordre", "Sortir train d'atterrissage"), ex.appels)
        self.assertIn(("tag", "ResetPowerDistribution"), ex.appels)

        # Blocage contexte (ex: à pied)
        ex_pied = _FakeExec(erreur_ctx="Macro réservée au vaisseau, vous êtes actuellement à pied.")
        res_p = mac.executer_macro(m_prep, ex_pied, delai_inter_appui_s=0.0)
        self.assertFalse(res_p.executee)
        self.assertIn("à pied", res_p.erreur)

        # Annulation Barge-in
        res_ann = mac.executer_macro(m_prep, _FakeExec(), est_annule=lambda: True, delai_inter_appui_s=0.0)
        self.assertTrue(res_ann.annulee)
        self.assertFalse(res_ann.executee)


if __name__ == "__main__":
    unittest.main(verbosity=2)
