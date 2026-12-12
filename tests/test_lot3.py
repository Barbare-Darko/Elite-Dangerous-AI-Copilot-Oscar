"""Suite de tests automatisés du Lot 3 (v19.0 — Zéro VoiceAttack + Antisèche vocale & HUD Mode B)."""

from pathlib import Path
import py_compile
import sys

V19_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V19_DIR))

from modules.binds_guide import (
    construire_fiche_mode,
    definir_nom_bouton_humain,
    detecter_demande_antiseche,
    repondre_ou_est_commande,
)
from modules.binds_manager import BindsManager, charger_actions_ed

REF_BINDS = V19_DIR / "data" / "HOTAS TOUS MODES.4.2.binds"


def test_1_zero_voiceattack_moteur():
    """Vérifie qu'aucun appel à VoiceAttack.exe ne subsiste dans le moteur runtime V19."""
    cibles = [
        V19_DIR / "IA_Elite.py",
        V19_DIR / "modules" / "vision_engine.py",
        V19_DIR / "console_gui.py",
        V19_DIR / "launcher_gui.py",
    ]
    for p in cibles:
        txt = p.read_text(encoding="utf-8")
        assert "CHEMIN_VOICEATTACK" not in txt, f"CHEMIN_VOICEATTACK encore présent dans {p.name}"
        assert "VoiceAttack.exe" not in txt, f"VoiceAttack.exe encore présent dans {p.name}"
        py_compile.compile(str(p), doraise=True)

    # Compilation aussi de hud_overlay, config_loader, binds_guide
    for extra in (
        V19_DIR / "modules" / "hud_overlay.py",
        V19_DIR / "modules" / "config_loader.py",
        V19_DIR / "modules" / "binds_guide.py",
    ):
        py_compile.compile(str(extra), doraise=True)
    print("[PASS] Test 1 : Zéro dépendance VoiceAttack dans le moteur V19 + compilation OK")


def test_2_antiseche_vocale_et_noms_humains():
    """Teste 'Zut ! Où est le boost ?', noms humains hotas_labels, SHIFT et anti-faux-positifs."""
    bm = BindsManager(
        fichiers_override={
            "general": REF_BINDS,
            "ship": REF_BINDS,
            "srv": REF_BINDS,
            "onfoot": REF_BINDS,
        }
    )
    actions = charger_actions_ed(V19_DIR / "data" / "actions_ed.json")
    labels = {"version": "19.0", "devices": {}}
    definir_nom_bouton_humain(labels, "T16000MTHROTTLE", "Joy_1", "Throttle pouce gauche", "Throttle")
    definir_nom_bouton_humain(labels, "T16000MTHROTTLE", "Joy_6", "SHIFT (index throttle)", "Throttle")
    definir_nom_bouton_humain(labels, "T16000MTHROTTLE", "Joy_POV1Right", "Chapeau haut throttle droite", "Throttle")

    # 1. Question de Jean-Luc : "Zut ! Où est le boost ?"
    dem = detecter_demande_antiseche("Zut ! Où est le boost de puissance ?")
    assert dem is not None and dem["type"] == "OU_EST"
    rep = repondre_ou_est_commande(dem["requete"], bm, actions, labels, contexte_courant="Vaisseau")
    assert rep is not None and rep["tag"] == "UseBoostJuice"
    assert "Throttle pouce gauche" in rep["reponse_vocale"], f"Attendu nom humain, obtenu : {rep['reponse_vocale']}"

    # 2. Phares avec <Modifier> SHIFT + multi-modes (ne répète pas <Secondary> F12 quand Primary HOTAS existe)
    rep_ph_v = repondre_ou_est_commande("phares", bm, actions, labels, contexte_courant="Vaisseau")
    assert rep_ph_v and rep_ph_v["tag"] == "ShipSpotLightToggle"
    assert "Chapeau haut throttle droite" in rep_ph_v["reponse_vocale"]
    assert "F12" not in rep_ph_v["reponse_vocale"]
    assert rep_ph_v["secondary"] == "F12"

    rep_ph_srv = repondre_ou_est_commande("phares", bm, actions, labels, contexte_courant="VRS")
    assert rep_ph_srv and rep_ph_srv["tag"] == "HeadlightsBuggyButton"

    rep_ph_foot = repondre_ou_est_commande("torche", bm, actions, labels, contexte_courant="A_pied")
    assert rep_ph_foot and rep_ph_foot["tag"] == "HumanoidToggleFlashlightButton"

    # 3. Anti-faux-positif : "Où est le système Sol ?" ne doit PAS être intercepté par l'antisèche !
    dem_sol = detecter_demande_antiseche("Où est le système Sol ?")
    if dem_sol and dem_sol["type"] == "OU_EST":
        rep_sol = repondre_ou_est_commande(dem_sol["requete"], bm, actions, labels, contexte_courant="Vaisseau")
        assert rep_sol is None, f"Faux positif sur 'Où est Sol ?' : {rep_sol}"

    print(f"[PASS] Test 2 : Antisèche vocale OK -> '{rep['reponse_vocale']}'")


def test_3_fiche_mode_b_hud():
    """Teste la détection d'affichage/fermeture Antisèche Mode B et la génération 2 colonnes."""
    bm = BindsManager(
        fichiers_override={
            "general": REF_BINDS,
            "ship": REF_BINDS,
            "srv": REF_BINDS,
            "onfoot": REF_BINDS,
        }
    )
    actions = charger_actions_ed(V19_DIR / "data" / "actions_ed.json")

    d1 = detecter_demande_antiseche("Affiche mes touches")
    assert d1 == {"type": "AFFICHER_ANTISECHE", "domaine": None}
    d1b = detecter_demande_antiseche("Affiche la liste des commandes.")
    assert d1b == {"type": "AFFICHER_ANTISECHE", "domaine": None}
    d1c = detecter_demande_antiseche("Liste des commandes.")
    assert d1c == {"type": "AFFICHER_ANTISECHE", "domaine": None}
    d2 = detecter_demande_antiseche("Montre mes commandes VRS")
    assert d2 == {"type": "AFFICHER_ANTISECHE", "domaine": "VRS"}
    d3 = detecter_demande_antiseche("Ferme l'antisèche")
    assert d3 == {"type": "FERMER_ANTISECHE"}

    # Phrases exactes issues des logs en vol de Jean-Luc
    d_tour = detecter_demande_antiseche("Comment passer en mode tourelle ?")
    assert d_tour and d_tour["type"] == "OU_EST"
    r_tour = repondre_ou_est_commande(d_tour["requete"], bm, actions, {}, contexte_courant="VRS")
    assert r_tour and r_tour["tag"] == "ToggleBuggyTurretButton", f"Attendu tourelle VRS, eu {r_tour}"

    for phrase_torche in ("Quelle est ma commande pour les torches ?", "Quelle est ma touche pour allumer ma torche ?"):
        dt = detecter_demande_antiseche(phrase_torche)
        assert dt and dt["type"] == "OU_EST", f"Non détectée : {phrase_torche}"
        rt = repondre_ou_est_commande(dt["requete"], bm, actions, {}, contexte_courant="A_pied")
        assert rt and rt["tag"] == "HumanoidToggleFlashlightButton", f"Attendu lampe torche, eu {rt}"

    fiche = construire_fiche_mode(
        "Vaisseau", bm, actions,
        labels={"devices": {"T16000M": {"nom_humain": "Manche", "boutons": {"Joy_3": "Bouton pouce manche"}}}},
        ptt_config={"hotas_actif": True, "hotas_device": "T16000M", "hotas_key": "Joy_3", "clavier_secours": "ctrl+shift+f9"},
    )
    assert fiche["titre"] == "Vaisseau — En vol"
    toutes_entrees = [e for c in fiche["categories"] for e in c["entrees"]]
    assert any(e["special"] == "COM_IA" and "Bouton pouce manche" in e["hotas"] and e["clavier"] == "" for e in toutes_entrees)
    assert all(e["clavier"] == "" for e in toutes_entrees), "Les Secondary clavier doivent être masqués par défaut en mode HOTAS !"
    assert any(e["critique"] for e in toutes_entrees)
    assert any(e["a_modifier"] for e in toutes_entrees), "Des commandes SHIFT auraient dû être repérées !"
    print(f"[PASS] Test 3 : Fiche Mode B épurée (sans Secondary) + phrases réelles vol OK ({len(toutes_entrees)} entrées HOTAS)")


def test_4_mode_hold_generalise_et_directinput8():
    """Teste la généralisation ToggleOn='0' (leviers Warthog/X56) et le backend DirectInput 8."""
    import shutil, tempfile, xml.etree.ElementTree as ET
    from modules.ed_executor import EdExecutor
    from modules.hotas_input import lister_peripheriques_hotas

    devs = lister_peripheriques_hotas()
    if devs:
        assert all(d.backend in ("DirectInput8", "XInput") and d.instance_guid for d in devs), f"Attendu DirectInput8/XInput, eu {devs}"

    with tempfile.TemporaryDirectory() as tmp:
        f_test = Path(tmp) / "Warthog_IA_Elite.4.2.binds"
        shutil.copy2(REF_BINDS, f_test)
        root = ET.parse(f_test).getroot()
        # Passer ToggleCargoScoop en mode Hold (ToggleOn="0") comme sur un levier Warthog
        root.find("ToggleCargoScoop").find("ToggleOn").attrib["Value"] = "0"
        f_test.write_text(ET.tostring(root, encoding="unicode"), encoding="utf-8")

        bm = BindsManager(fichiers_override={"general": f_test, "ship": f_test, "srv": f_test, "onfoot": f_test})
        assert bm.est_en_mode_hold("ToggleCargoScoop")
        ex = EdExecutor(binds_manager=bm, dry_run=True)

        r_on = ex.executer_ordre("Ouvrir Récupérateur Cargaison", status_override={"Flags": 8})
        assert r_on.executee and "(maintenu)" in r_on.touche_lisible
        assert "ToggleCargoScoop" in ex.lister_holds_actifs()

        # Redemander d'ouvrir alors que déjà maintenu par Oscar -> évitée
        r_dup = ex.executer_ordre("Ouvrir Récupérateur Cargaison", status_override={"Flags": 8})
        assert r_dup.evitee_etat and not r_dup.executee

        # Fermer -> relâchement propre
        r_off = ex.executer_ordre("Fermer Récupérateur Cargaison", status_override={"Flags": 8 | 512})
        assert r_off.executee and "(relâché)" in r_off.touche_lisible
        assert "ToggleCargoScoop" not in ex.lister_holds_actifs()
        ex.arreter()

    print(f"[PASS] Test 4 : Mode Hold généralisé (ToggleOn='0') + DirectInput 8 ({len(devs)} contrôleurs) OK")


if __name__ == "__main__":
    test_1_zero_voiceattack_moteur()
    test_2_antiseche_vocale_et_noms_humains()
    test_3_fiche_mode_b_hud()
    test_4_mode_hold_generalise_et_directinput8()
    print("\n=== TOUS LES TESTS DU LOT 3 SONT PASSÉS AVEC SUCCÈS ! ===")
