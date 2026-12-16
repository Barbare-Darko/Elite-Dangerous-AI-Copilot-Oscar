"""Tests automatisés v20.0 — Lot 2 : Streaming LLM -> TTS (stream=True).

Couvre :
- SegmenteurPhrasesStream (ponctuation, décimaux, abréviations, balises [EXECUTE:...], Barge-in, Web)
- SessionParoleStream & demarrer_flux_parole (lazy init, ordre de lecture, Barge-in, repli Piper->Edge)
- Streaming Multi-IA dans oscar_brain (Chat Completions, Function Calling streamé, repli synchrone,
  Gemini Web SSE, OpenAI Responses stream, interruption Barge-in).
"""

import json
import sys
import threading
import time
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import modules.oscar_brain as brain
import modules.tts_engine as tts


def _make_chunk(content=None, tool_calls=None):
    delta = types.SimpleNamespace(content=content, tool_calls=tool_calls)
    choice = types.SimpleNamespace(delta=delta)
    return types.SimpleNamespace(choices=[choice])


def _make_tc_delta(index, tc_id=None, name=None, arguments=None):
    fn = types.SimpleNamespace(name=name, arguments=arguments)
    return types.SimpleNamespace(index=index, id=tc_id, function=fn)


class TestSegmenteurPhrasesStream(unittest.TestCase):
    def test_decoupage_progressif_et_decimaux_abreviations(self):
        emises = []
        seg = brain.SegmenteurPhrasesStream(emises.append)
        deltas = [
            "Bonjour Commandant, la ",
            "version 19.2 est prête",
            " avec M. Dupont. ",
            "La distance est de 3.14 années-lumière ! ",
            "On décolle ?",
        ]
        for d in deltas:
            seg.ajouter_delta(d)
        # Avant flush, les 2 premières phrases doivent déjà être parties !
        self.assertEqual(len(emises), 2)
        self.assertIn("19.2", emises[0])
        self.assertIn("M. Dupont.", emises[0])
        self.assertIn("3.14", emises[1])

        complet = seg.flush()
        self.assertEqual(len(emises), 3)
        self.assertEqual(emises[2], "On décolle ?")
        self.assertEqual(complet, "".join(deltas))

    def test_fusion_fragments_courts(self):
        emises = []
        seg = brain.SegmenteurPhrasesStream(emises.append, min_chars=24)
        seg.ajouter_delta("Ah ! ")
        self.assertEqual(emises, [])  # Trop court (< 24), retenu pour fusion
        seg.ajouter_delta("Train d'atterrissage déployé sans accroc. ")
        self.assertEqual(len(emises), 1)
        self.assertTrue(emises[0].startswith("Ah ! Train d'atterrissage"))

    def test_protection_balise_execute_reponse_courte(self):
        emises = []
        seg = brain.SegmenteurPhrasesStream(emises.append)
        for d in ["C'est parti", " ! [EXEC", "UTE:Mode", " furtif]"]:
            seg.ajouter_delta(d)
        complet = seg.flush(ignorer_si_balise_unique=True)
        # Réponse courte avec balise -> ne rien prononcer avant la validation sécurité 2 temps !
        self.assertEqual(emises, [])
        self.assertIn("[EXECUTE:Mode furtif]", complet)

    def test_balise_en_fin_de_reponse_multi_phrases_jamais_lue(self):
        emises = []
        seg = brain.SegmenteurPhrasesStream(emises.append)
        seg.ajouter_delta("Très bien Commandant, je prépare la manœuvre d'approche. ")
        self.assertEqual(len(emises), 1)
        seg.ajouter_delta("Je déploie le train maintenant. [EXEC")
        seg.ajouter_delta("UTE:Train d'atterrissage]")
        seg.flush(ignorer_si_balise_unique=True)
        self.assertEqual(len(emises), 2)
        for ph in emises:
            self.assertNotIn("EXECUTE", ph)
            self.assertNotIn("[", ph)

    def test_barge_in_stoppe_emission(self):
        emises = []
        coupe = {"flag": False}
        seg = brain.SegmenteurPhrasesStream(emises.append, est_interrompu=lambda: coupe["flag"])
        seg.ajouter_delta("Première phrase suffisamment longue pour partir. ")
        self.assertEqual(len(emises), 1)
        coupe["flag"] = True
        seg.ajouter_delta("Deuxième phrase qui ne doit jamais partir. ")
        seg.flush()
        self.assertEqual(len(emises), 1)

    def test_nettoyage_web_dans_segment(self):
        emises = []
        seg = brain.SegmenteurPhrasesStream(emises.append, nettoyer_web=True)
        seg.ajouter_delta("D'après les données récentes [1], il fait beau à Vitré [2]. ")
        seg.flush(ignorer_si_balise_unique=False)
        self.assertEqual(len(emises), 1)
        self.assertNotIn("[1]", emises[0])
        self.assertNotIn("[2]", emises[0])


class TestSessionParoleStream(unittest.TestCase):
    def test_demarrage_paresseux_et_annulation_propre(self):
        sess = tts.demarrer_flux_parole(interrompre_precedent=False)
        self.assertFalse(sess.a_parle)
        self.assertFalse(sess._demarree)
        sess.annuler()
        self.assertFalse(sess.a_parle)

    def test_ordre_lecture_stream_edge(self):
        jouees = []

        def fake_gen(texte, voix, vitesse, essais=2):
            # Simule une phrase 2 plus rapide que la phrase 1 : l'ordre de lecture doit rester 1 -> 2 -> 3
            if "Première" in texte:
                time.sleep(0.06)
            return texte.encode("utf-8")

        def fake_play(audio_bytes, mon_id):
            jouees.append(audio_bytes.decode("utf-8"))

        with patch.object(tts, "TTS_MOTEUR", "edge"), \
             patch.object(tts, "_generer_mp3_bytes_avec_retry", side_effect=fake_gen), \
             patch.object(tts, "_jouer_mp3_bytes", side_effect=fake_play):
            sess = tts.demarrer_flux_parole(interrompre_precedent=False)
            self.assertTrue(sess.ajouter_phrase("Première phrase du test."))
            self.assertTrue(sess.ajouter_phrase("Deuxième phrase du test."))
            self.assertTrue(sess.ajouter_phrase("Troisième phrase du test."))
            sess.terminer(attendre=True)

        self.assertTrue(sess.a_parle)
        self.assertEqual(jouees, [
            "Première phrase du test.",
            "Deuxième phrase du test.",
            "Troisième phrase du test.",
        ])

    def test_barge_in_interrompt_session(self):
        jouees = []
        evt_p1 = threading.Event()

        def fake_gen(texte, voix, vitesse, essais=2):
            return texte.encode("utf-8")

        def fake_play(audio_bytes, mon_id):
            jouees.append(audio_bytes.decode("utf-8"))
            evt_p1.set()
            time.sleep(0.05)

        with patch.object(tts, "TTS_MOTEUR", "edge"), \
             patch.object(tts, "_generer_mp3_bytes_avec_retry", side_effect=fake_gen), \
             patch.object(tts, "_jouer_mp3_bytes", side_effect=fake_play):
            sess = tts.demarrer_flux_parole(interrompre_precedent=False)
            sess.ajouter_phrase("Phrase un en cours.")
            evt_p1.wait(timeout=2.0)
            tts.arreter_parole()
            self.assertTrue(sess.est_interrompu())
            self.assertFalse(sess.ajouter_phrase("Phrase deux bloquée."))
            sess.terminer(attendre=True)

        self.assertEqual(jouees, ["Phrase un en cours."])

    def test_repli_piper_vers_edge_en_streaming(self):
        jouees = []
        with patch.object(tts, "TTS_MOTEUR", "local"), \
             patch.object(tts, "etat_tts_local", return_value={"pret": True}), \
             patch.object(tts, "_generer_wav_piper_avec_cache", side_effect=RuntimeError("Piper HS")), \
             patch.object(tts, "_generer_mp3_bytes_avec_retry", side_effect=lambda t, *a, **kw: t.encode("utf-8")), \
             patch.object(tts, "_jouer_mp3_bytes", side_effect=lambda b, mid: jouees.append(b.decode("utf-8"))):
            sess = tts.demarrer_flux_parole(interrompre_precedent=False)
            sess.ajouter_phrase("Phrase de repli Edge.")
            sess.terminer(attendre=True)
        self.assertEqual(jouees, ["Phrase de repli Edge."])


class TestStreamingMultiIA(unittest.TestCase):
    def test_streaming_chat_completions_emet_avant_fin(self):
        ordre_events = []

        def fake_stream_gen():
            yield _make_chunk(content="Première phrase bien complète ici. ")
            ordre_events.append("apres_chunk_1")
            yield _make_chunk(content="Deuxième phrase finale.")
            ordre_events.append("apres_chunk_2")

        fake_client = MagicMock()
        fake_client.chat.completions.create.return_value = fake_stream_gen()

        def on_phrase(ph):
            ordre_events.append(f"TTS:{ph}")

        with patch.object(brain, "get_llm_client", return_value=fake_client), \
             patch.object(brain, "RECHERCHE_WEB_SCIENTIFIQUE", False), \
             patch.object(brain, "lire_systeme_actuel_rapide", return_value="Sol"), \
             patch.object(brain, "_detecter_outil_obligatoire", return_value=None):
            rep = brain.executer_echange_openai(
                texte_actuel="Parle-moi de la Voie Lactée",
                memoire_long_terme="",
                historique_conversation=[],
                liste_commandes_va="",
                mode_scientifique=True,
                on_phrase_stream=on_phrase,
            )

        self.assertEqual(rep, "Première phrase bien complète ici. Deuxième phrase finale.")
        # Preuve que le TTS a reçu la 1re phrase AVANT que le générateur ne passe au chunk 2 !
        idx_tts1 = ordre_events.index("TTS:Première phrase bien complète ici.")
        idx_c2 = ordre_events.index("apres_chunk_2")
        self.assertLess(idx_tts1, idx_c2)

    def test_streaming_function_calling_puis_appel2_streame(self):
        # Appel 1 retourne un tool_call découpé en 2 chunks ; Appel 2 streame la réponse finale
        stream1 = iter([
            _make_chunk(tool_calls=[_make_tc_delta(0, tc_id="call_1", name="obtenir_ma_flotte", arguments="{")]),
            _make_chunk(tool_calls=[_make_tc_delta(0, arguments="}")]),
        ])
        stream2 = iter([
            _make_chunk(content="Tu possèdes trois vaisseaux dans la bulle. "),
            _make_chunk(content="Ton Mandalay est prêt au départ."),
        ])

        fake_client = MagicMock()
        fake_client.chat.completions.create.side_effect = [stream1, stream2]
        emises = []
        outils_appeles = []

        with patch.object(brain, "get_llm_client", return_value=fake_client), \
             patch.object(brain, "lire_systeme_actuel_rapide", return_value="Popocassa"), \
             patch.object(brain, "_detecter_outil_obligatoire", return_value=None), \
             patch.object(brain, "executer_outil_ia", return_value='{"vaisseaux": ["Mandalay"]}'):
            rep = brain.executer_echange_openai(
                texte_actuel="Quels vaisseaux j'ai ?",
                memoire_long_terme="",
                historique_conversation=[],
                liste_commandes_va="",
                on_outil_execute_func=lambda nom, args, data, txt: outils_appeles.append(nom),
                mode_scientifique=False,
                on_phrase_stream=emises.append,
            )

        self.assertEqual(outils_appeles, ["obtenir_ma_flotte"])
        self.assertEqual(len(emises), 2)
        self.assertIn("Mandalay", rep)

    def test_streaming_repli_synchrone_si_erreur_stream(self):
        msg_sync = types.SimpleNamespace(content="Réponse synchrone de secours.", tool_calls=None)
        resp_sync = types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg_sync)])

        fake_client = MagicMock()
        fake_client.chat.completions.create.side_effect = [
            RuntimeError("stream unsupported"),
            resp_sync,
        ]
        emises = []

        with patch.object(brain, "get_llm_client", return_value=fake_client), \
             patch.object(brain, "RECHERCHE_WEB_SCIENTIFIQUE", False), \
             patch.object(brain, "lire_systeme_actuel_rapide", return_value="Sol"), \
             patch.object(brain, "_detecter_outil_obligatoire", return_value=None):
            rep = brain.executer_echange_openai(
                texte_actuel="Bonjour",
                memoire_long_terme="",
                historique_conversation=[],
                liste_commandes_va="",
                on_phrase_stream=emises.append,
            )

        self.assertEqual(rep, "Réponse synchrone de secours.")
        self.assertEqual(emises, [])

    def test_gemini_web_sse_streaming(self):
        lignes_sse = [
            ("data: " + json.dumps({"candidates": [{"content": {"parts": [{"text": "Réflexion secrète", "thought": True}]}}]})).encode("utf-8"),
            ("data: " + json.dumps({"candidates": [{"content": {"parts": [{"text": "Il fait 15 degrés à Vitré aujourd'hui [1]. "}]}}]})).encode("utf-8"),
            ("data: " + json.dumps({"candidates": [{"content": {"parts": [{"text": "La Voie Lactée reste dégagée ce soir."}]}, "groundingMetadata": {"groundingChunks": [{}]}}]})).encode("utf-8"),
            b"data: [DONE]",
        ]
        fake_resp = MagicMock()
        fake_resp.status_code = 200
        fake_resp.iter_lines.return_value = iter(lignes_sse)
        fake_resp.__enter__.return_value = fake_resp
        fake_resp.__exit__.return_value = False

        emises = []
        with patch.object(brain.requests, "post", return_value=fake_resp):
            rep = brain._executer_gemini_avec_web(
                modele="gemini-2.5-flash",
                instructions="Tu es Oscar.",
                historique_conversation=[],
                texte_actuel="Météo à Vitré ?",
                cle_api="AIzaSyFakeKeyForUnitTest123456789",
                on_phrase_stream=emises.append,
            )

        self.assertIsNotNone(rep)
        self.assertNotIn("Réflexion secrète", rep)
        self.assertEqual(len(emises), 2)
        self.assertNotIn("[1]", emises[0])

    def test_openai_web_responses_streaming(self):
        events = [
            types.SimpleNamespace(type="response.web_search_call.completed"),
            types.SimpleNamespace(type="response.output_text.delta", delta="Voici les nouvelles du jour en direct. "),
            types.SimpleNamespace(type="response.output_text.delta", delta="Tout est calme dans la galaxie."),
        ]
        fake_client = MagicMock()
        fake_client.responses.create.return_value = iter(events)
        emises = []

        rep = brain._executer_openai_avec_web(
            client=fake_client,
            modele="gpt-4.1",
            instructions="Tu es Oscar.",
            historique_conversation=[],
            texte_actuel="Actualités ?",
            on_phrase_stream=emises.append,
        )

        self.assertEqual(len(emises), 2)
        self.assertIn("nouvelles du jour", rep)


if __name__ == "__main__":
    unittest.main(verbosity=2)
