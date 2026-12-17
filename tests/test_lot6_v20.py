"""Tests automatisés v20.0 Lot 6 — Internationalisation complète FR / EN (zéro régression FR)."""

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.binds_guide import (
    construire_fiche_mode,
    detecter_demande_antiseche,
    traduire_bouton_humain,
)
from modules.binds_manager import BindsManager, formater_touche_fr
from modules.ed_executor import EdExecutor
from modules.i18n import (
    categorie_commande_ed,
    est_en,
    fusionner_config_langue,
    initialiser_langue_installation,
    libelle_domaine,
    nom_commande_ed,
    obtenir_langue,
    tr,
)
from modules.macros_ed import obtenir_macros_defaut, resoudre_macro_vocale
from modules.oscar_brain import _detecter_outil_obligatoire, construire_instructions_systeme
from modules.stt_engine import (
    STT_MOT_EVEIL_SEUL,
    _est_hallucination_whisper,
    corriger_phonetique_en,
    extraire_apres_mot_eveil,
)
from modules.tts_engine import VOIX_PIPER_TOUTES, obtenir_voix_piper_langue


def _avec_langue(lang: str, fn):
    ancien = os.environ.get("IA_ELITE_LANG")
    os.environ["IA_ELITE_LANG"] = lang
    try:
        return fn()
    finally:
        if ancien is None:
            os.environ.pop("IA_ELITE_LANG", None)
        else:
            os.environ["IA_ELITE_LANG"] = ancien


def test_1_fondation_i18n_et_init_install():
    def _en():
        assert obtenir_langue() == "en"
        assert est_en() is True
        assert tr("Bonjour", "Hello") == "Hello"
        assert libelle_domaine("Vaisseau") == "Ship"
        assert libelle_domaine("VRS") == "SRV"
        assert libelle_domaine("A_pied") == "On Foot"
        assert nom_commande_ed({"nom_fr": "Phares", "nom_en": "Ship Lights"}, "ShipSpotLightToggle") == "Ship Lights"
        assert categorie_commande_ed({"categorie": "Vol", "categorie_en": "Flight"}) == "Flight"
        cfg = fusionner_config_langue({"tts": {"voix": "fr-FR-HenriNeural"}}, "en")
        assert cfg["langue"] == "en"
        assert cfg["tts"]["voix"].startswith("en-")

    def _fr():
        assert obtenir_langue() == "fr"
        assert est_en() is False
        assert tr("Bonjour", "Hello") == "Bonjour"
        assert libelle_domaine("Vaisseau") == "Vaisseau"

    _avec_langue("en", _en)
    _avec_langue("fr", _fr)

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        cfg_path = initialiser_langue_installation("en", data_root=d)
        assert cfg_path == d / "config_oscar.json"
        assert (d / "config_oscar.json").is_file()
        assert (d / "actions_ed.json").is_file()
        assert (d / "personnalites.json").is_file()
        assert (d / "macros_ed.json").is_file()
        cfg_d = json.loads((d / "config_oscar.json").read_text(encoding="utf-8"))
        assert cfg_d["langue"] == "en"
        assert cfg_d["tts"]["voix_locale"] == "en_GB-alan-medium"
        macros_d = json.loads((d / "macros_ed.json").read_text(encoding="utf-8"))
        assert len(macros_d.get("macros", [])) == 7
        assert macros_d["macros"][0]["nom"].startswith("Combat Mode")
    print("[OK] Test 1 — Fondation i18n & initialisation installation EN")


def test_2_kits_donnees_en_complets():
    gui_en = json.loads((ROOT / "data" / "i18n" / "gui_en.json").read_text(encoding="utf-8"))
    assert len(gui_en.get("onglets", [])) == 10
    assert all(isinstance(x, str) for x in gui_en["onglets"]), "onglets doit contenir des str simples"
    assert any(v[0].startswith("en-") for v in gui_en.get("voix_fr", []))

    pers_en = json.loads((ROOT / "data" / "personnalites_en.json").read_text(encoding="utf-8"))
    assert len(pers_en.get("profils", [])) >= 4

    acts_en = json.loads((ROOT / "data" / "actions_ed_en.json").read_text(encoding="utf-8"))
    assert len(acts_en.get("actions", [])) == 180

    cat = json.loads((ROOT / "data" / "catalogue_ed.json").read_text(encoding="utf-8"))
    tags = cat.get("tags", {})
    assert len(tags) == 180
    manquants_nom = [k for k, v in tags.items() if not v.get("nom_en")]
    manquants_cat = [k for k, v in tags.items() if not v.get("categorie_en")]
    assert not manquants_nom, f"Tags sans nom_en: {manquants_nom[:5]}"
    assert not manquants_cat, f"Tags sans categorie_en: {manquants_cat[:5]}"

    gf_tags = [k for k, v in tags.items() if v.get("garde_fou_status")]
    assert len(gf_tags) >= 15
    for k in gf_tags:
        gf = tags[k]["garde_fou_status"]
        assert gf.get("libelle_on_en") and gf.get("libelle_off_en"), f"Anti-toggle EN manquant sur {k}"
    print("[OK] Test 2 — Kits de données EN complets (180 tags, 15 garde-fous, 180 actions, 7 macros)")


def test_3_qwerty_vs_azerty_affichage():
    assert _avec_langue("en", lambda: formater_touche_fr("Key_LeftShift")) == "LShift"
    assert _avec_langue("en", lambda: formater_touche_fr("Key_Space")) == "Space"
    assert _avec_langue("en", lambda: formater_touche_fr("Key_Q")) == "Q"
    assert _avec_langue("fr", lambda: formater_touche_fr("Key_LeftShift")) == "Maj G"
    assert _avec_langue("fr", lambda: formater_touche_fr("Key_Space")) == "Espace"
    print("[OK] Test 3 — Formatage touches QWERTY (EN) vs AZERTY (FR)")


def test_4_stt_et_tts_en():
    assert corriger_phonetique_en("fire shaft") == "fire chaff"
    assert corriger_phonetique_en("open excess") == "open FSS"
    assert corriger_phonetique_en("exit thesis") == "exit DSS"
    assert corriger_phonetique_en("deploy heatsink") == "deploy heat sink"
    assert corriger_phonetique_en("open cargo scope") == "open cargo scoop"
    assert corriger_phonetique_en("balance peeps") == "balance pips"
    assert corriger_phonetique_en("enter super cruise") == "enter Supercruise"
    assert extraire_apres_mot_eveil("Hey Oscar, deploy landing gear", "Oscar", True) == "deploy landing gear"
    assert extraire_apres_mot_eveil("Hello Oscar", "Oscar", True) == STT_MOT_EVEIL_SEUL
    assert _est_hallucination_whisper("Thank you for watching.") is True

    voix_en = obtenir_voix_piper_langue("en")
    assert "en_GB-alan-medium" in voix_en
    assert len(voix_en) >= 4
    assert "en_GB-alan-medium" in VOIX_PIPER_TOUTES and "fr_FR-tom-medium" in VOIX_PIPER_TOUTES
    print("[OK] Test 4 — STT EN (phonétique, wake-word, hallucinations) & Piper TTS EN")


def test_5_executeur_et_macros_en():
    def _run():
        bm = BindsManager(chemin_catalogue=ROOT / "data" / "catalogue_ed.json")
        ex = EdExecutor(bm, chemin_actions=ROOT / "data" / "actions_ed_en.json", dry_run=True)
        # Anti-toggle EN : train déjà sorti (bit 4 = Flag 4)
        msg_deja = ex._verifier_anti_toggle("LandingGearToggle", True, {"Flags": 4})
        assert msg_deja and "landing gear" in msg_deja.lower(), f"Message anti-toggle EN inattendu: {msg_deja}"
        # Contexte EN : macro Vaisseau en mode À pied (Flags2 bit 0 = 1)
        msg_ctx = ex.verifier_contexte_domaine("Vaisseau", status_override={"Flags": 0, "Flags2": 1})
        assert msg_ctx and "restricted to Ship" in msg_ctx and "on foot" in msg_ctx, f"Message contexte EN inattendu: {msg_ctx}"

        macros_en = obtenir_macros_defaut()
        assert len(macros_en) == 7
        m1 = resoudre_macro_vocale("switch to combat mode", macros_en)
        assert m1 is not None and m1["id"] == "pip_combat"
        m2 = resoudre_macro_vocale("activate landing prep", macros_en)
        assert m2 is not None and m2["id"] == "prep_atterrissage"

    _avec_langue("en", _run)
    print("[OK] Test 5 — Anti-toggle EN, contexte EN et résolution Macros EN")


def test_6_antiseche_et_cerveau_en():
    def _run():
        assert traduire_bouton_humain("T16000M", "Joy_3") == "Stick button 3"
        assert traduire_bouton_humain("GamePad", "GamePad_DPadUp") == "Gamepad D-Pad up"

        d1 = detecter_demande_antiseche("What key is chaff?")
        assert d1 and d1["type"] == "OU_EST" and "chaff" in d1["requete"]
        d2 = detecter_demande_antiseche("Show my SRV bindings")
        assert d2 and d2["type"] == "AFFICHER_ANTISECHE" and d2["domaine"] == "VRS"
        d3 = detecter_demande_antiseche("Close cheat sheet")
        assert d3 and d3["type"] == "FERMER_ANTISECHE"

        bm = BindsManager(chemin_catalogue=ROOT / "data" / "catalogue_ed.json")
        fiche = construire_fiche_mode("Vaisseau", bm)
        assert fiche["titre"] == "Ship — Flight Controls"

        assert _detecter_outil_obligatoire("what ship am i flying") == "obtenir_etat_vaisseau_et_ressources"
        assert _detecter_outil_obligatoire("how much is my exploration data worth") == "obtenir_portefeuille_exploration"
        assert _detecter_outil_obligatoire("anything interesting in this system") == "analyser_systeme_fss"
        assert _detecter_outil_obligatoire("where is the nearest material trader") == "rechercher_service_station"

        prompt = construire_instructions_systeme("", "Deploy Landing Gear", systeme_actuel="Sol")
        assert "STRICT LANGUAGE RULE" in prompt and "English" in prompt

    _avec_langue("en", _run)
    print("[OK] Test 6 — Antisèche EN, Fiches EN & Cerveau IA EN")


def test_7_doc_en_et_installateur_bilingue():
    doc_md = ROOT / "DOCUMENTATION_EN.md"
    doc_pdf = ROOT / "DOCUMENTATION_EN.pdf"
    assert doc_md.is_file() and doc_md.stat().st_size > 5000
    assert doc_pdf.is_file() and doc_pdf.stat().st_size > 50000

    iss = (ROOT / "installer" / "IA_Elite.iss").read_text(encoding="utf-8")
    assert '#define MyAppVersion "20.0' in iss
    assert "ShowLanguageDialog=yes" in iss
    assert 'Name: "english"' in iss
    assert "DOCUMENTATION_EN.pdf" in iss
    assert '-Lang ""{language}""' in iss

    ps1 = (ROOT / "installer" / "setup_env.ps1").read_text(encoding="utf-8")
    assert "modules.i18n --init-lang" in ps1
    print("[OK] Test 7 — Documentation EN (MD + PDF) & Installateur bilingue v20.0+")


def test_8_compat_fstrings_python311():
    """Garantit zéro syntaxe PEP 701 (antislash ou guillemet identique dans f-string) incompatible Python 3.10/3.11."""
    import ast

    py_files = [
        p for p in ROOT.rglob("*.py")
        if ".venv" not in p.parts and "build" not in p.parts and "dist" not in p.parts
    ]
    erreurs = []
    for p in sorted(py_files):
        src = p.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(src, filename=str(p))
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                seg = ast.get_source_segment(src, node) or ""
                i = 0
                while i < len(seg) and seg[i] in "fFrRbBuU":
                    i += 1
                q = seg[i:i + 3] if seg[i:i + 3] in ('"""', "'''") else seg[i:i + 1]
                for val in node.values:
                    if isinstance(val, ast.FormattedValue):
                        vseg = ast.get_source_segment(src, val) or ""
                        if "\\" in vseg:
                            erreurs.append(f"{p.relative_to(ROOT)}:{val.lineno} backslash dans f-string: {vseg[:80]}")
                        if len(q) == 1 and q in vseg:
                            erreurs.append(f"{p.relative_to(ROOT)}:{val.lineno} guillemet {q} imbriqué dans f-string: {vseg[:80]}")
    assert not erreurs, "Incompatibilité Python 3.10/3.11 détectée:\n" + "\n".join(erreurs)
    print(f"[OK] Test 8 — Compatibilité f-strings Python 3.10/3.11 vérifiée sur {len(py_files)} fichiers .py")


def test_9_conflits_binds_par_mode():
    """Vérifie l'isolation des sous-modes exclusifs (HeadLook, Holo-Me, _Landing, Tourelle VRS, MultiCrew) et des modes."""
    from modules.binds_manager import BindingEntry, InputSlot

    bm = BindsManager(chemin_catalogue=ROOT / "data" / "catalogue_ed.json")
    bm.bindings = {
        "LandingGearToggle": BindingEntry(
            tag="LandingGearToggle", section_preset="ship", domaine="Vaisseau",
            fichier_source=Path("fake.binds"),
            primary=InputSlot("T16000M", "Joy_5"), secondary=InputSlot("Keyboard", "Key_L"),
        ),
        "HeadLookReset": BindingEntry(
            tag="HeadLookReset", section_preset="general", domaine="General",
            fichier_source=Path("fake.binds"),
            primary=InputSlot("T16000M", "Joy_5"), secondary=InputSlot("Keyboard", "Key_L"),
        ),
        "CommanderCreator_Redo": BindingEntry(
            tag="CommanderCreator_Redo", section_preset="general", domaine="General",
            fichier_source=Path("fake.binds"),
            primary=InputSlot("Keyboard", "Key_L"), secondary=InputSlot(),
        ),
        "PitchUpButton_Landing": BindingEntry(
            tag="PitchUpButton_Landing", section_preset="ship", domaine="Vaisseau",
            fichier_source=Path("fake.binds"),
            primary=InputSlot("T16000M", "Joy_5"), secondary=InputSlot("Keyboard", "Key_L"),
        ),
        "ToggleDriveAssist": BindingEntry(
            tag="ToggleDriveAssist", section_preset="srv", domaine="VRS",
            fichier_source=Path("fake.binds"),
            primary=InputSlot("T16000M", "Joy_5"), secondary=InputSlot("Keyboard", "Key_L"),
        ),
        "HumanoidToggleFlashlightButton": BindingEntry(
            tag="HumanoidToggleFlashlightButton", section_preset="onfoot", domaine="A_pied",
            fichier_source=Path("fake.binds"),
            primary=InputSlot("T16000M", "Joy_5"), secondary=InputSlot("Keyboard", "Key_L"),
        ),
    }
    # Aucun faux conflit entre Vaisseau et HeadLook / Holo-Me / _Landing / VRS / À pied
    assert bm.verifier_conflit_clavier("LandingGearToggle", "Key_L", []) == []
    assert bm.verifier_conflit_primary("LandingGearToggle", InputSlot("T16000M", "Joy_5")) == []
    # Mais un vrai conflit dans le même mode Vaisseau DOIT être détecté
    bm.bindings["ToggleCargoScoop"] = BindingEntry(
        tag="ToggleCargoScoop", section_preset="ship", domaine="Vaisseau",
        fichier_source=Path("fake.binds"),
        primary=InputSlot("T16000M", "Joy_5"), secondary=InputSlot("Keyboard", "Key_L"),
    )
    c_clav = bm.verifier_conflit_clavier("LandingGearToggle", "Key_L", [])
    c_pri = bm.verifier_conflit_primary("LandingGearToggle", InputSlot("T16000M", "Joy_5"))
    assert any(c["tag"] == "ToggleCargoScoop" for c in c_clav), f"Vrai conflit clavier manqué: {c_clav}"
    assert any(c["tag"] == "ToggleCargoScoop" for c in c_pri), f"Vrai conflit Primary manqué: {c_pri}"
    print("[OK] Test 9 — Isolation des conflits par mode & sous-modes exclusifs (HeadLook/Holo-Me/Landing/VRS/À pied)")


if __name__ == "__main__":
    test_1_fondation_i18n_et_init_install()
    test_2_kits_donnees_en_complets()
    test_3_qwerty_vs_azerty_affichage()
    test_4_stt_et_tts_en()
    test_5_executeur_et_macros_en()
    test_6_antiseche_et_cerveau_en()
    test_7_doc_en_et_installateur_bilingue()
    test_8_compat_fstrings_python311()
    test_9_conflits_binds_par_mode()
    print("\n=== TOUS LES TESTS LOT 6 (9/9) PASSÉS AVEC SUCCÈS ===")
