"""Suite de tests automatisés du Lot 4 (v19.0 — Atelier Commandes & Binds, Paramétreur & Wizard sans VoiceAttack)."""

from pathlib import Path
import py_compile
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET

V19_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V19_DIR))

from modules.binds_manager import (
    BindsManager,
    InputSlot,
    analyser_conflits_ordres,
    est_binds_gere_ia_elite,
    tk_event_vers_combo_ed,
    verifier_conflit_ordre_unique,
)

REF_BINDS = V19_DIR / "data" / "HOTAS TOUS MODES.4.2.binds"


def test_1_zero_voiceattack_ui_et_compilation():
    """Vérifie qu'aucune référence active à VoiceAttack ne reste dans toute l'UI V19."""
    fichiers = [
        V19_DIR / "binds_editor_gui.py",
        V19_DIR / "config_gui.py",
        V19_DIR / "setup_wizard.py",
        V19_DIR / "launcher_gui.py",
        V19_DIR / "console_gui.py",
        V19_DIR / "IA_Elite.py",
    ]
    for p in fichiers:
        txt = p.read_text(encoding="utf-8")
        assert "VoiceAttack.exe" not in txt, f"VoiceAttack.exe encore présent dans {p.name}"
        assert "valider_chemin_voiceattack" not in txt, f"valider_chemin_voiceattack encore présent dans {p.name}"
        assert "VapComparePopup" not in txt, f"VapComparePopup encore présent dans {p.name}"
        py_compile.compile(str(p), doraise=True)
    print(f"[PASS] Test 1 : Zéro VoiceAttack dans les {len(fichiers)} scripts UI/moteur V19 + compilation OK")


def test_2_conversion_capture_clavier_tk_azerty_sans_alt_fantome():
    """Vérifie la conversion KeyPress Tkinter AZERTY -> Elite et l'absence d'Alt fantôme sur bit 0x0008 (Verr.Num)."""
    # Bit 0x0008 (NumLock Windows) ne doit JAMAIS ajouter Key_LeftAlt !
    assert tk_event_vers_combo_ed("l", 76, 0x0008, utiliser_etat_windows=False) == ("Key_L", [])
    assert tk_event_vers_combo_ed("l", 76, 0x0009, utiliser_etat_windows=False) == ("Key_L", ["Key_LeftShift"])
    assert tk_event_vers_combo_ed("a", 65, 0x0004, utiliser_etat_windows=False) == ("Key_A", ["Key_LeftControl"])
    assert tk_event_vers_combo_ed("f", 70, 0x0001, utiliser_etat_windows=False) == ("Key_F", ["Key_LeftShift"])
    assert tk_event_vers_combo_ed("ugrave", 192, 0x0004, utiliser_etat_windows=False) == ("Key_ù", ["Key_LeftControl"])
    assert tk_event_vers_combo_ed("F12", 123, 0, utiliser_etat_windows=False) == ("Key_F12", [])
    assert tk_event_vers_combo_ed("1", 97, 0, utiliser_etat_windows=False) == ("Key_Numpad_1", [])
    assert tk_event_vers_combo_ed("Control_L", 17, 0x0004, utiliser_etat_windows=False) is None
    print("[PASS] Test 2 : Conversion capture clavier AZERTY + zéro Alt fantôme (0x0008) OK")


def test_3_ecriture_complete_primary_secondary_toggle():
    """Teste l'écriture sécurisée simultanée <Primary> (combo 2 boutons), <Secondary> et <ToggleOn>."""
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        f_orig = d / "MonHotas.4.2.binds"
        shutil.copy2(REF_BINDS, f_orig)
        txt = f_orig.read_text(encoding="utf-8").replace('PresetName="HOTAS TOUS MODES"', 'PresetName="MonHotas"')
        f_orig.write_text(txt, encoding="utf-8")
        (d / "StartPreset.4.start").write_text("MonHotas\nMonHotas\nMonHotas\nMonHotas\n", encoding="utf-8")
        orig_bytes = f_orig.read_bytes()

        bm = BindsManager(dossier_bindings=d)
        # Vérifier qu'Auto-suggérer n'utilise JAMAIS Alt
        for tag_t in ("UseBoostJuice", "ToggleDriveAssist", "HumanoidThrowGrenadeButton", "FreeCamToggleHUD"):
            sugg = bm.suggerer_touche_secondary(tag_t)
            assert sugg is not None
            assert "Key_LeftAlt" not in sugg[1] and "Key_RightAlt" not in sugg[1], f"Alt suggéré pour {tag_t}: {sugg}"

        # Vérifier détection de conflit Primary en direct (T16000M:Joy_1 déjà sur PrimaryFire)
        conflits_p = bm.verifier_conflit_primary("UseBoostJuice", InputSlot(device="T16000M", key="Joy_1"))
        assert any(c["tag"] == "PrimaryFire" for c in conflits_p), "Conflit PrimaryFire non détecté"

        slot_combo = InputSlot(
            device="T16000M", key="Joy_8", key_raw="Joy_8",
            modifiers=[("T16000MTHROTTLE", "Joy_3")],
        )
        rapport = bm.appliquer_modifications_completes(
            modifs_primary={"UseBoostJuice": slot_combo},
            modifs_secondary={"UseBoostJuice": ("Key_F8", [])},
            modifs_toggle_on={"ToggleCargoScoop": False},
        )
        assert len(rapport["fichiers_modifies"]) == 1
        fm = rapport["fichiers_modifies"][0]
        assert fm["mode"] == "copie_creee"
        assert f_orig.read_bytes() == orig_bytes, "Le fichier original ne doit JAMAIS être modifié !"

        dest = Path(fm["destination"])
        assert est_binds_gere_ia_elite(dest)
        root = ET.parse(dest).getroot()
        bj = root.find("UseBoostJuice")
        assert bj.find("Primary").attrib["Device"] == "T16000M"
        assert bj.find("Primary").attrib["Key"] == "Joy_8"
        assert bj.find("Primary").find("Modifier").attrib["Key"] == "Joy_3"
        assert bj.find("Secondary").attrib["Key"] == "Key_F8"
        assert root.find("ToggleCargoScoop").find("ToggleOn").attrib["Value"] == "0"

        # 2e sauvegarde sur la copie IA_Elite active -> .bak horodaté + maj en place
        (d / "StartPreset.4.start").write_text("MonHotas_IA_Elite\n" * 4, encoding="utf-8")
        bm2 = BindsManager(dossier_bindings=d)
        rap2 = bm2.appliquer_modifications_completes(modifs_toggle_on={"ToggleCargoScoop": True})
        assert rap2["fichiers_modifies"][0]["mode"] == "maj_directe"
        assert Path(rap2["fichiers_modifies"][0]["backup"]).is_file()
        assert bm2.obtenir_entry("ToggleCargoScoop").toggle_on is True
    print("[PASS] Test 3 : Sauvegarde sécurisée + zéro Alt auto-suggéré + conflit Primary en direct OK")


def test_4_conflits_vocaux_par_mode_et_series_numerotees():
    """Vérifie que les conflits vocaux sont scopés par mode (+ Général) et ignorent les séries 1/2/3."""
    actions = [
        {"id": "a1", "ordre": "Coéquipier 1", "tags": {"Vaisseau": "TargetWingman0"}, "actif": True},
        {"id": "a2", "ordre": "Coéquipier 2", "tags": {"Vaisseau": "TargetWingman1"}, "actif": True},
        {"id": "a3", "ordre": "Armes Suivantes", "tags": {"Vaisseau": "CycleFireGroupNext"}, "actif": True},
        {"id": "a4", "ordre": "Arme suivante", "tags": {"A_pied": "HumanoidSwitchWeapon"}, "actif": True},
        {"id": "a5", "ordre": "Range Outil", "tags": {"A_pied": "HumanoidSelectUtilityWeaponButton"}, "actif": True},
        {"id": "a6", "ordre": "Ranger Outil", "tags": {"A_pied": "HumanoidHideWeaponButton"}, "actif": True},
    ]
    alertes = analyser_conflits_ordres(actions)
    # Coéquipier 1 vs 2 : ignoré (série numérotée)
    assert not any("Coéquipier" in a["message"] for a in alertes), f"Faux positif série numérotée : {alertes}"
    # Armes Suivantes (Vaisseau) vs Arme suivante (A_pied) : ignoré (modes exclusifs)
    assert not any("Armes Suivantes" in a["message"] for a in alertes), f"Faux positif inter-modes : {alertes}"
    # Range Outil vs Ranger Outil (tous deux A_pied) : DÉTECTÉ !
    assert any("Range Outil" in a["message"] and "Ranger Outil" in a["message"] for a in alertes), "Vrai conflit A_pied manqué"

    # Niveau 2 : vérification d'un ordre unique en direct
    c2 = verifier_conflit_ordre_unique("Ranger Outil", "HumanoidSelectUtilityWeaponButton", "A_pied", actions)
    assert len(c2) >= 1 and c2[0]["niveau"] == "erreur"
    c3 = verifier_conflit_ordre_unique("Armes Suivantes", "HumanoidSwitchWeapon", "A_pied", actions)
    assert len(c3) == 0, "Ne doit pas alerter contre un ordre exclusivement Vaisseau"
    print("[PASS] Test 4 : Conflits vocaux scopés par mode (+ Général) + filtre séries numérotées OK")


def test_5_instanciation_gui_5_onglets_filtres_et_arbre():
    """Instancie réellement BindsEditorWindow (5 onglets dont Caméra) et ParametreurIAElite (masqués)."""
    import binds_editor_gui
    import config_gui
    from modules.stt_engine import STT_MOT_EVEIL_SEUL, extraire_apres_mot_eveil

    # Vérifier zéro relique VoiceAttack dans gui_fr.json
    gui_fr_txt = (V19_DIR / "data" / "i18n" / "gui_fr.json").read_text(encoding="utf-8")
    assert "VoiceAttack" not in gui_fr_txt, "VoiceAttack encore présent dans gui_fr.json !"
    assert "commandes_vaisseau.txt" not in gui_fr_txt, "commandes_vaisseau.txt encore présent dans gui_fr.json !"

    # Vérifier mode Mains libres double ("Oscar" seul + "Oscar, sors le train")
    assert extraire_apres_mot_eveil("Oscar", "Oscar", exiger_mot_eveil=True) == STT_MOT_EVEIL_SEUL
    assert extraire_apres_mot_eveil("Salut Oscar !", "Oscar", exiger_mot_eveil=True) == STT_MOT_EVEIL_SEUL
    assert extraire_apres_mot_eveil("Oscar, sors le train", "Oscar", exiger_mot_eveil=True) == "sors le train"
    assert extraire_apres_mot_eveil("Bonjour tout le monde", "Oscar", exiger_mot_eveil=True) == ""

    ed = binds_editor_gui.BindsEditorWindow(parent=None)
    ed.withdraw()
    ed.update_idletasks()
    assert len(ed._trees_primary) == 5, f"Attendu 5 onglets (dont Caméra), obtenu {len(ed._trees_primary)}"
    assert "Camera" in ed._trees_primary and "Camera" in ed._trees_secondary
    assert len(ed._trees_primary["Camera"].get_children()) >= 15
    assert ed.bm.catalogue["ToggleDriveAssist"]["nom_fr"] == "Direction assistée (VRS)"
    assert ed.bm.catalogue["PhotoCameraToggle"]["nom_fr"].startswith("Activer / Quitter mode Caméra")
    assert ed.bm.catalogue["ExplorationSAAExitThirdPerson"]["ordre_suggere"] == "Quitter Analyse Planétaire"

    # Vérifier 0 auto-conflit d'usine dans toutes les ordre_suggere du catalogue
    fake_acts = [
        {"ordre": m["ordre_suggere"], "tags": {m["domaine"]: t}, "actif": True}
        for t, m in ed.bm.catalogue.items()
        if (m.get("ordre_suggere") or "").strip() and m.get("pilotable_voix", True)
    ]
    assert analyser_conflits_ordres(fake_acts, ed.bm.catalogue) == [], "Auto-conflit détecté dans catalogue_ed.json !"

    # Vérifier que les conflits <Primary> ignorent les autres sous-modes (UI_*, ACS, roues)
    conflits_cross = ed.bm.verifier_conflit_primary(
        "HumanoidSelectPreviousWeaponButton",
        InputSlot(device="T16000M", key="Joy_POV1Right"),
    )
    assert not any(c["tag"] in ("UI_Right", "ExplorationFSSMiniZoomIn", "HumanoidItemWheelButton_XRight") for c in conflits_cross)

    # Vérifier détection usages bouton HOTAS pour PTT (ex: Joy_1 sur Tir principal)
    usages_j1 = ed.bm.lister_usages_bouton_hotas("T16000M", "Joy_1")
    assert any(u["tag"] == "PrimaryFire" and u["direct"] for u in usages_j1)

    # Vérifier qu'une commande à 1 seul ordre (ex: ResetPowerDistribution) n'a PAS de sous-ligne redondante
    tree_v = ed._trees_secondary["Vaisseau"]
    if tree_v.exists("TAG::ResetPowerDistribution"):
        assert len(tree_v.get_children("TAG::ResetPowerDistribution")) == 0, "Commande 1-ordre ne doit pas avoir de sous-ligne"
    if tree_v.exists("TAG::LandingGearToggle"):
        enfants = tree_v.get_children("TAG::LandingGearToggle")
        assert len(enfants) == 2, f"Attendu 2 sous-lignes pour LandingGearToggle, obtenu {len(enfants)}"

    # Vérifier filtres 'non_assignees' et 'touches_manquantes'
    n_toutes = len(ed._trees_primary["Vaisseau"].get_children())
    ed.var_filtre_etat.set("non_assignees")
    ed._rafraichir_tous_les_arbres()
    assert len(ed._trees_primary["Vaisseau"].get_children()) < n_toutes
    ed.var_filtre_etat.set("touches_manquantes")
    ed._rafraichir_tous_les_arbres()

    ed.hotas.arreter()
    ed.destroy()
    ed._root_autonome.destroy()

    app = config_gui.ParametreurIAElite()
    app.withdraw()
    app.update_idletasks()
    assert hasattr(app, "var_ptt_hotas_key")
    assert hasattr(app, "var_ptt_ml_actif")
    assert not hasattr(app, "var_path_va")
    app.destroy()
    print("[PASS] Test 5 : Atelier 5x2 onglets, 0 auto-conflit catalogue, conflits Primary/PTT, Mains libres double & Paramétreur OK")


if __name__ == "__main__":
    test_1_zero_voiceattack_ui_et_compilation()
    test_2_conversion_capture_clavier_tk_azerty_sans_alt_fantome()
    test_3_ecriture_complete_primary_secondary_toggle()
    test_4_conflits_vocaux_par_mode_et_series_numerotees()
    test_5_instanciation_gui_5_onglets_filtres_et_arbre()
    print("\n=== TOUS LES TESTS DU LOT 4 SONT PASSÉS AVEC SUCCÈS ! ===")
