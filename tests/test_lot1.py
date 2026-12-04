"""Suite de tests automatisés du Lot 1 (v19.0 — Zéro VoiceAttack).

Vérifie en environnement 100 % isolé (aucun fichier réel d'Elite modifié) :
1. Couverture 100 % des 122 commandes migrées + scancodes DirectInput AZERTY (dont Key_Apostrophe vs Key_ù).
2. Multi-presets StartPreset.4.start (4 fichiers .binds distincts pour Général/Vaisseau/VRS/À pied).
3. Stratégie de sauvegarde : copie _IA_Elite sur profil vierge, détection même après renommage via marqueur XML + .bak.
4. Détection conflits clavier (Primary/Secondary par domaine), auto-attribution Simple/Shift+/Ctrl+ et conflits vocaux.
5. Exécuteur natif : résolution multi-modes, anti-toggle Status.json (normal & inversé) et roues Odyssey Hold/Toggle.
6. Correspondance DeviceMappings.xml <-> VID/PID.
"""

from pathlib import Path
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET

V19_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V19_DIR))

from modules.binds_manager import (
    BindsManager,
    analyser_conflits_ordres,
    charger_actions_ed,
    charger_device_mappings,
    est_binds_gere_ia_elite,
    identifiant_device_ed_depuis_vid_pid,
)
from modules.ed_executor import EdExecutor
from modules.input_engine import resoudre_scancode_ed


REF_BINDS = V19_DIR / "data" / "HOTAS TOUS MODES.4.2.binds"


def test_1_couverture_122_commandes_et_scancodes():
    """Vérifie que les 122 ordres d'actions_ed.json se résolvent tous en touche + scancode DirectInput."""
    bm = BindsManager(
        fichiers_override={
            "general": REF_BINDS,
            "ship": REF_BINDS,
            "srv": REF_BINDS,
            "onfoot": REF_BINDS,
        }
    )
    ex = EdExecutor(binds_manager=bm, dry_run=True)
    ordres = ex.lister_ordres_actifs()
    assert len(ordres) >= 122, f"Attendu >= 122 ordres, trouvé {len(ordres)}"

    echecs = []
    for a in ex.actions:
        if str(a.get("id", "")).startswith("custom_"):
            continue
        for dom, tag in a["tags"].items():
            combo = bm.obtenir_touche_clavier(tag)
            if combo is None:
                echecs.append((a["ordre"], dom, tag, "aucune touche clavier"))
                continue
            key_ed, mods_ed, _ = combo
            if resoudre_scancode_ed(key_ed) is None:
                echecs.append((a["ordre"], dom, tag, f"scancode introuvable pour {key_ed}"))
            for m in mods_ed:
                if resoudre_scancode_ed(m) is None:
                    echecs.append((a["ordre"], dom, tag, f"scancode mod introuvable pour {m}"))

    assert not echecs, f"Échecs de résolution : {echecs[:10]}"

    # Vérification cruciale AZERTY : Key_Apostrophe (4/') != Key_ù (ù/%)
    sc_apos = resoudre_scancode_ed("Key_Apostrophe")
    sc_u = resoudre_scancode_ed("Key_ù")
    assert sc_apos != sc_u, f"Collision scancode Key_Apostrophe ({sc_apos}) == Key_ù ({sc_u})"
    assert bm.obtenir_touche_clavier("SelectTarget")[0] == "Key_Apostrophe"
    assert bm.obtenir_touche_clavier("FireChaffLauncher")[0] == "Key_ù"
    print(f"[PASS] Test 1 : 122 ordres résolus, scancodes OK (Apostrophe={hex(sc_apos[0])} != ù={hex(sc_u[0])})")


def test_2_multi_presets_et_sauvegarde_securisee():
    """Teste 4 fichiers .binds différents dans StartPreset.4.start + copie _IA_Elite + renommage."""
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        f_gen = d / "PresetGen.4.2.binds"
        f_ship = d / "PresetShip.4.2.binds"
        f_srv = d / "PresetSRV.4.2.binds"
        f_foot = d / "PresetFoot.4.2.binds"
        for f, pname in [(f_gen, "PresetGen"), (f_ship, "PresetShip"), (f_srv, "PresetSRV"), (f_foot, "PresetFoot")]:
            shutil.copy2(REF_BINDS, f)
            txt = f.read_text(encoding="utf-8").replace('PresetName="HOTAS TOUS MODES"', f'PresetName="{pname}"')
            f.write_text(txt, encoding="utf-8")

        (d / "StartPreset.4.start").write_text("PresetGen\nPresetShip\nPresetSRV\nPresetFoot\n", encoding="utf-8")

        bm = BindsManager(dossier_bindings=d)
        assert len(bm.resume_presets_actifs()) == 4
        assert bm.fichiers_par_section["ship"].name == "PresetShip.4.2.binds"
        assert bm.fichiers_par_section["srv"].name == "PresetSRV.4.2.binds"
        assert bm.fichiers_par_section["onfoot"].name == "PresetFoot.4.2.binds"

        # Modifier 1 tag Vaisseau (UseBoostJuice) et 1 tag VRS (ToggleDriveAssist) -> doit créer 2 copies _IA_Elite !
        orig_ship_bytes = f_ship.read_bytes()
        orig_srv_bytes = f_srv.read_bytes()
        rapport = bm.appliquer_modifications_secondary({
            "UseBoostJuice": ("Key_F8", []),
            "ToggleDriveAssist": ("Key_F7", ["Key_LeftShift"]),
        })
        assert len(rapport["conflits"]) == 0, f"Conflits inattendus : {rapport['conflits']}"
        assert len(rapport["fichiers_modifies"]) == 2
        assert all(fm["mode"] == "copie_creee" for fm in rapport["fichiers_modifies"])

        # Originaux 100 % intacts !
        assert f_ship.read_bytes() == orig_ship_bytes
        assert f_srv.read_bytes() == orig_srv_bytes

        # Les doubles ont été créés avec le marqueur XML et Primary intact
        copie_ship = d / "PresetShip_IA_Elite.4.2.binds"
        assert copie_ship.is_file()
        assert est_binds_gere_ia_elite(copie_ship)
        root_c = ET.parse(copie_ship).getroot()
        assert root_c.attrib["PresetName"] == "PresetShip_IA_Elite"
        boost_el = root_c.find("UseBoostJuice")
        assert boost_el.find("Primary").attrib["Device"] == "T16000MTHROTTLE"  # Primary JAMAIS touché
        assert boost_el.find("Secondary").attrib["Key"] == "Key_F8"

        # Cas rare demandé par Jean-Luc : le CMDR renomme manuellement son fichier _IA_Elite !
        renomme = d / "MonProfilCustomRenomme.4.2.binds"
        copie_ship.rename(renomme)
        # Même si le nom de fichier ET le PresetName ne contiennent plus _IA_Elite, le marqueur XML reste !
        txt_r = renomme.read_text(encoding="utf-8").replace("PresetShip_IA_Elite", "MonProfilCustomRenomme")
        renomme.write_text(txt_r, encoding="utf-8")
        assert est_binds_gere_ia_elite(renomme), "Le marqueur XML aurait dû identifier le fichier renommé !"

        # En sélectionnant ce fichier renommé dans StartPreset, la mise à jour se fait EN PLACE avec .bak !
        (d / "StartPreset.4.start").write_text("PresetGen\nMonProfilCustomRenomme\nPresetSRV\nPresetFoot\n", encoding="utf-8")
        bm2 = BindsManager(dossier_bindings=d)
        rapport2 = bm2.appliquer_modifications_secondary({"Supercruise": ("Key_F9", [])})
        assert len(rapport2["fichiers_modifies"]) == 1
        fm2 = rapport2["fichiers_modifies"][0]
        assert fm2["mode"] == "maj_directe"
        assert fm2["backup"] and Path(fm2["backup"]).is_file(), "Le fichier .bak n'a pas été créé !"
        assert bm2.obtenir_touche_clavier("Supercruise")[0] == "Key_F9"
        print("[PASS] Test 2 : Multi-presets 4 fichiers + copie sécurisée + détection après renommage + .bak OK")


def test_3_conflits_auto_attribution_et_ordres_vocaux():
    """Teste conflits Primary/Secondary, auto-attribution Simple/Shift+/Ctrl+ et détection conflits vocaux."""
    bm = BindsManager(
        fichiers_override={
            "general": REF_BINDS,
            "ship": REF_BINDS,
            "srv": REF_BINDS,
            "onfoot": REF_BINDS,
        }
    )
    # Key_L est déjà prise par LandingGearToggle en Vaisseau -> conflit détecté si on tente Key_L sur UseBoostJuice
    conflits = bm.verifier_conflit_clavier("UseBoostJuice", "Key_L", [])
    assert any(c["tag"] == "LandingGearToggle" for c in conflits)

    # Auto-attribution respecte la convention par mode (et ne suggère jamais Alt) :
    s_ship = bm.suggerer_touche_secondary("UseBoostJuice")
    s_srv = bm.suggerer_touche_secondary("ToggleDriveAssist")
    s_foot = bm.suggerer_touche_secondary("HumanoidPing")
    assert s_ship is not None and s_ship[1] in ([], ["Key_LeftShift"], ["Key_LeftControl", "Key_LeftShift"])
    assert s_srv is not None and "Key_LeftShift" in s_srv[1]
    assert s_foot is not None and ("Key_LeftControl" in s_foot[1] or "Key_RightControl" in s_foot[1])

    # Conflits vocaux dans un même mode : doublon exact + proximité + mot réservé
    alertes = analyser_conflits_ordres([
        {"ordre": "Sortir Train", "tags": {"Vaisseau": "LandingGearToggle"}, "actif": True},
        {"ordre": "sortir train", "tags": {"Vaisseau": "UseBoostJuice"}, "actif": True},
        {"ordre": "Activer Bouclier", "tags": {"A_pied": "HumanoidToggleShieldsButton"}, "actif": True},
        {"ordre": "Activer Boucliers", "tags": {"A_pied": "HumanoidBattery"}, "actif": True},
        {"ordre": "Oscar", "tags": {"Vaisseau": "DeployHeatSink"}, "actif": True},
    ])
    types = {a["type"] for a in alertes}
    assert {"doublon", "proximite", "mot_reserve"}.issubset(types), f"Types détectés insuffisants : {types}"
    print(f"[PASS] Test 3 : Conflits clavier, auto-attribution ({s_ship}, {s_srv}, {s_foot}) et conflits vocaux OK")


def test_4_executeur_multimodes_antitoggle_et_roues():
    """Teste la résolution multi-modes, l'anti-toggle Status.json (normal & inversé) et roues Hold."""
    with tempfile.TemporaryDirectory() as tmp:
        f_test = Path(tmp) / "Test_IA_Elite.4.2.binds"
        shutil.copy2(REF_BINDS, f_test)
        # Mettre HumanoidItemWheelButton en mode Hold (ToggleOn="0") pour tester le mode Hold
        txt = f_test.read_text(encoding="utf-8")
        root = ET.fromstring(txt)
        wheel = root.find("HumanoidItemWheelButton")
        wheel.find("ToggleOn").attrib["Value"] = "0"
        f_test.write_text(ET.tostring(root, encoding="unicode"), encoding="utf-8")

        bm = BindsManager(fichiers_override={"general": f_test, "ship": f_test, "srv": f_test, "onfoot": f_test})
        ex = EdExecutor(binds_manager=bm, dry_run=True, timeout_roue_hold_s=5.0)

        # 1. Multi-modes : Allumer Phares selon le contexte Status.json
        r_ship = ex.executer_ordre("Allumer Phares", status_override={"Flags": 16})  # Supercruise, phares OFF
        assert r_ship.executee and r_ship.tag_xml == "ShipSpotLightToggle"

        r_srv = ex.executer_ordre("Allumer Phares", status_override={"Flags": 67108864})  # InSRV, phares OFF
        assert r_srv.executee and r_srv.tag_xml == "HeadlightsBuggyButton"

        r_foot_map = ex.executer_ordre("Ouvrir Carte Galactique", status_override={"Flags": 0, "Flags2": 1})  # OnFoot
        assert r_foot_map.executee and r_foot_map.tag_xml == "GalaxyMapOpen_Humanoid"

        # 2. Anti-toggle normal : Train déjà sorti (Flags bit 2 = 4)
        r_train_deja = ex.executer_ordre("Sortir Train Atterrissage", status_override={"Flags": 4 | 8})
        assert r_train_deja.succes and not r_train_deja.executee and r_train_deja.evitee_etat
        assert "déjà sorti" in r_train_deja.message_vocal

        r_train_rentre = ex.executer_ordre("Rentrer Train Atterrissage", status_override={"Flags": 4 | 8})
        assert r_train_rentre.succes and r_train_rentre.executee

        # 3. Anti-toggle inversé : Assistance de vol (Flags bit 5 = 32 signifie FA OFF)
        r_fa_deja_off = ex.executer_ordre("Désactiver Assistance Vol", status_override={"Flags": 32 | 8})
        assert r_fa_deja_off.evitee_etat and "déjà désactivée" in r_fa_deja_off.message_vocal

        r_fa_on = ex.executer_ordre("Activer Assistance Vol", status_override={"Flags": 32 | 8})
        assert r_fa_on.executee

        # 4. Roue Odyssey en mode Hold (ToggleOn="0")
        r_w_open = ex.executer_ordre("Affiche Roue d'inventaire", status_override={"Flags2": 1})
        assert r_w_open.executee and "(maintenu)" in r_w_open.touche_lisible
        r_w_close = ex.executer_ordre("Enlève Roue d'inventaire", status_override={"Flags2": 1})
        assert r_w_close.executee and "(relâché)" in r_w_close.touche_lisible
        ex.arreter()
        print("[PASS] Test 4 : Multi-modes, anti-toggle normal/inversé et roue Odyssey Hold OK")


def test_5_device_mappings():
    """Vérifie la correspondance DeviceMappings.xml <-> VID/PID pour T16000M et TWCS."""
    _, vp_vers_nom = charger_device_mappings()
    c_stick = identifiant_device_ed_depuis_vid_pid(0x044F, 0xB10A, vp_vers_nom)
    c_throt = identifiant_device_ed_depuis_vid_pid(0x044F, 0xB687, vp_vers_nom)
    assert "T16000M" in c_stick and "044FB10A" in c_stick
    assert "T16000MTHROTTLE" in c_throt and "044FB687" in c_throt
    print(f"[PASS] Test 5 : DeviceMappings OK (Stick={c_stick}, Throttle={c_throt})")


if __name__ == "__main__":
    test_1_couverture_122_commandes_et_scancodes()
    test_2_multi_presets_et_sauvegarde_securisee()
    test_3_conflits_auto_attribution_et_ordres_vocaux()
    test_4_executeur_multimodes_antitoggle_et_roues()
    test_5_device_mappings()
    print("\n=== TOUS LES TESTS DU LOT 1 SONT PASSÉS AVEC SUCCÈS ! ===")
