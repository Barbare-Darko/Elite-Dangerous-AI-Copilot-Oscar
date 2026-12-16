"""Tests automatisés v20.0 — Lot 3 : Équipage à 2 IA (Onglet 10) & Wizard Multi-IA.

Couvre :
- Constantes config_loader (nom dédié, voix scientifique, accusés 0-jeton / IA)
- Override moteur/voix TTS dans tts_engine (resoudre_profil_tts, SessionParoleStream, dire_vocal)
- Identité 2e copilote dans construire_instructions_systeme + generer_accuse_bascule_equipage
- Routage outil obtenir_etat_vaisseau_et_ressources (vaisseau actuel / taille de soute)
- Logique Multi-IA & choix voix du Wizard (setup_wizard.appliquer_choix_etape1_wizard)
"""

import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import modules.config_loader as cfg
import modules.oscar_brain as brain
import modules.tts_engine as tts
import setup_wizard


class TestEquipage2IA(unittest.TestCase):
    def test_constantes_config_presentes(self):
        self.assertIn(cfg.VOIX_SCIENTIFIQUE_MODE, ("identique", "edge", "local"))
        self.assertIsInstance(cfg.NOM_IA_SCIENTIFIQUE, str)
        self.assertIsInstance(cfg.ACCUSE_SCI_ACTIVER, str)
        self.assertIsInstance(cfg.ACCUSE_SCI_DESACTIVER, str)
        self.assertIsInstance(cfg.ACCUSE_SCI_PAR_IA, bool)

    def test_resoudre_profil_tts(self):
        with patch.object(tts, "VOIX_SCIENTIFIQUE_MODE", "identique"):
            self.assertEqual(tts.resoudre_profil_tts(False), (None, None))
            self.assertEqual(tts.resoudre_profil_tts(True), (None, None))

        with patch.object(tts, "VOIX_SCIENTIFIQUE_MODE", "edge"), \
             patch.object(tts, "VOIX_SCIENTIFIQUE_EDGE", "fr-FR-RemyMultilingualNeural"):
            self.assertEqual(tts.resoudre_profil_tts(False), (None, None))
            self.assertEqual(tts.resoudre_profil_tts(True), ("edge", "fr-FR-RemyMultilingualNeural"))

        with patch.object(tts, "VOIX_SCIENTIFIQUE_MODE", "local"), \
             patch.object(tts, "VOIX_SCIENTIFIQUE_LOCALE", "fr_FR-upmc-medium#pierre"), \
             patch.object(tts, "VITESSE_SCIENTIFIQUE", "+15%"):
            self.assertEqual(tts.resoudre_profil_tts(True), ("local", "fr_FR-upmc-medium#pierre"))
            self.assertEqual(tts.resoudre_vitesse_tts(True), "+15%")
            self.assertIsNone(tts.resoudre_vitesse_tts(False))

    def test_override_voix_en_streaming(self):
        voix_utilisees = []

        def fake_edge(texte, voix, vitesse, essais=2):
            voix_utilisees.append(voix)
            return b"FAKE_MP3"

        with patch.object(tts, "TTS_MOTEUR", "local"), \
             patch.object(tts, "_generer_mp3_bytes_avec_retry", side_effect=fake_edge), \
             patch.object(tts, "_jouer_mp3_bytes"):
            sess = tts.demarrer_flux_parole(
                interrompre_precedent=False,
                moteur_override="edge",
                voix_override="fr-FR-DeniseNeural",
            )
            sess.ajouter_phrase("Ici Jarvis, officier scientifique.")
            sess.terminer(attendre=True)

        self.assertEqual(voix_utilisees, ["fr-FR-DeniseNeural"])

    def test_identite_2e_copilote_dans_prompt(self):
        with patch.object(brain, "NOM_IA", "Oscar"), \
             patch.object(brain, "NOM_IA_SCIENTIFIQUE", "Jarvis"), \
             patch.object(brain, "charger_contexte_externe", return_value=""):
            p_sci = brain.construire_instructions_systeme("", "", mode_scientifique=True)
            p_std = brain.construire_instructions_systeme("", "", mode_scientifique=False)
        self.assertIn("Tu es Jarvis", p_sci)
        self.assertIn("copilote standard Oscar", p_sci)
        self.assertIn("Tu es l'IA de bord Oscar", p_std)

    def test_accuse_bascule_genere_par_ia_et_repli(self):
        msg_obj = types.SimpleNamespace(content="Jarvis à l'écoute, Commandant !")
        resp = types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg_obj)])
        fake_client = MagicMock()
        fake_client.chat.completions.create.return_value = resp

        with patch.object(brain, "get_llm_client", return_value=fake_client), \
             patch.object(brain, "NOM_IA_SCIENTIFIQUE", "Jarvis"):
            txt = brain.generer_accuse_bascule_equipage(vers_scientifique=True)
        self.assertEqual(txt, "Jarvis à l'écoute, Commandant !")

        # Repli propre si aucun client (mode local 0 €)
        with patch.object(brain, "get_llm_client", return_value=None):
            txt_def = brain.generer_accuse_bascule_equipage(vers_scientifique=False)
        self.assertEqual(txt_def, cfg.ACCUSE_SCI_DESACTIVER_DEFAUT)

    def test_routage_vaisseau_actuel_et_soute(self):
        self.assertEqual(brain._detecter_outil_obligatoire("Quel est mon vaisseau actuel ?"), "obtenir_etat_vaisseau_et_ressources")
        self.assertEqual(brain._detecter_outil_obligatoire("Quelle est la taille de ma soute ?"), "obtenir_etat_vaisseau_et_ressources")
        self.assertEqual(brain._detecter_outil_obligatoire("Dans quel système je suis actuellement ?"), "obtenir_etat_vaisseau_et_ressources")
        self.assertIsNone(brain._detecter_outil_obligatoire("Tu peux me dire où est garé mon Anaconda ?"))


class TestWizardMultiIA(unittest.TestCase):
    def test_wizard_gemini_et_edge(self):
        sec, conf = setup_wizard.appliquer_choix_etape1_wizard(
            secrets=cfg._SECRETS_DEFAUT,
            config_mem=cfg._CONFIG_DEFAUT,
            fournisseur_code="gemini",
            cle_api="AIzaSyTestKey123",
            url_serveur="",
            tts_moteur="edge",
            voix_code="fr-FR-DeniseNeural",
            cmdr_nom="Darko",
            path_ed=r"C:\SavedGames\ED",
            modele_llm="gemini-3.5-flash-lite",
        )
        self.assertEqual(sec["gemini_api_key"], "AIzaSyTestKey123")
        self.assertEqual(sec["cmdr_name"], "Darko")
        self.assertEqual(conf["cerveau_ia"]["fournisseur_standard"], "gemini")
        self.assertEqual(conf["cerveau_ia"]["modele_standard"], "gemini-3.5-flash-lite")
        self.assertEqual(conf["tts"]["moteur"], "edge")
        self.assertEqual(conf["tts"]["voix"], "fr-FR-DeniseNeural")

    def test_libelles_onglets_renommes_gui_fr(self):
        import json
        i18n = json.loads((RACINE / "data" / "i18n" / "gui_fr.json").read_text(encoding="utf-8"))
        onglets = i18n["onglets"]
        self.assertEqual(onglets[1], "2. Personnalisation Copilote")
        self.assertIn("Officier Scientifique", onglets[9])

    def test_wizard_ollama_et_piper(self):
        sec, conf = setup_wizard.appliquer_choix_etape1_wizard(
            secrets=cfg._SECRETS_DEFAUT,
            config_mem=cfg._CONFIG_DEFAUT,
            fournisseur_code="ollama",
            cle_api="",
            url_serveur="http://127.0.0.1:11434/",
            tts_moteur="local",
            voix_code="fr_FR-upmc-medium#pierre",
            cmdr_nom="Darko",
            path_ed="",
        )
        self.assertEqual(conf["cerveau_ia"]["fournisseur_standard"], "ollama")
        self.assertEqual(conf["cerveau_ia"]["ollama_url"], "http://127.0.0.1:11434")
        self.assertEqual(conf["tts"]["moteur"], "local")
        self.assertEqual(conf["tts"]["voix_locale"], "fr_FR-upmc-medium#pierre")

    def test_wizard_mode_local_sans_cle(self):
        sec, conf = setup_wizard.appliquer_choix_etape1_wizard(
            secrets=cfg._SECRETS_DEFAUT,
            config_mem=cfg._CONFIG_DEFAUT,
            fournisseur_code="local_sans_ia",
            cle_api="",
            url_serveur="",
            tts_moteur="edge",
            voix_code="fr-FR-HenriNeural",
            cmdr_nom="Darko",
            path_ed="",
        )
        self.assertEqual(sec["cmdr_name"], "Darko")
        self.assertEqual(conf["tts"]["moteur"], "edge")


if __name__ == "__main__":
    unittest.main(verbosity=2)
