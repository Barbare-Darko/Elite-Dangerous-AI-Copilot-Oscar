"""Tests automatisés du Lot 6 — Nettoyage VoiceAttack, Installateur Inno Setup v19.0 & Intégrité globale."""

import json
import py_compile
import re
import sys
from pathlib import Path

V19_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V19_DIR))


def test_1_compilation_et_imports():
    """Tous les fichiers .py de V19/ et V19/modules/ compilent sans erreur et les modules s'importent."""
    fichiers_py = list(V19_DIR.glob("*.py")) + list((V19_DIR / "modules").glob("*.py"))
    assert len(fichiers_py) >= 20, f"Nombre de fichiers .py inattendu : {len(fichiers_py)}"
    for f in fichiers_py:
        py_compile.compile(str(f), doraise=True)

    # Imports critiques après nettoyage VoiceAttack
    import modules.config_loader as cl
    import modules.gui_helpers as gh
    import modules.gui_popups as gp
    import modules.binds_manager as bm
    import modules.binds_guide as bg
    import modules.binds_cards as bc
    import modules.ed_executor as ee

    assert not hasattr(cl, "CHEMIN_VOICEATTACK"), "CHEMIN_VOICEATTACK doit être supprimé"
    assert not hasattr(cl, "valider_chemin_voiceattack"), "valider_chemin_voiceattack doit être supprimé"
    assert not hasattr(gh, "detecter_voiceattack"), "detecter_voiceattack doit être supprimé"
    assert not hasattr(gh, "extraire_commandes_vap"), "extraire_commandes_vap doit être supprimé"
    assert not hasattr(gp, "VapComparePopup"), "VapComparePopup doit être supprimé"
    assert gh.APP_USER_MODEL_ID == "BarbareDarko.IA_Elite.v19"
    assert hasattr(bm, "_FICHIER_ACTIONS_ED")
    assert hasattr(bg, "_FICHIER_HOTAS_LABELS")
    assert callable(bc.generer_toutes_les_fiches)
    assert hasattr(ee, "EdExecutor")
    print(f"[PASS] Test 1 : {len(fichiers_py)} fichiers .py compilés + imports v19 propres")


def test_2_zero_reliques_voiceattack_et_sync_binds():
    """Aucune relique active VoiceAttack / sync_binds / v18 dans les fichiers nettoyés."""
    assert not (V19_DIR / "sync_binds.py").exists(), "V19/sync_binds.py doit être supprimé"
    assert not (V19_DIR / "sync_binds_gui.py").exists(), "V19/sync_binds_gui.py doit être supprimé"

    bat_txt = (V19_DIR / "IA_Elite.bat").read_text(encoding="utf-8")
    assert "voiceattack" not in bat_txt.lower(), "IA_Elite.bat ne doit plus lancer VoiceAttack"
    assert "IA_Elite.py" in bat_txt

    iss_txt = (V19_DIR / "installer" / "IA_Elite.iss").read_text(encoding="utf-8")
    for interdit in ("VoiceAttack", "VAPage", "sync_binds", ".vap", "commandes_vaisseau", "secrets.json", "hotas_labels.json"):
        assert interdit.lower() not in iss_txt.lower(), f"Relique interdite dans IA_Elite.iss : {interdit}"

    ps1_txt = (V19_DIR / "installer" / "setup_env.ps1").read_text(encoding="utf-8")
    for interdit in ("VoiceAttack", "v18.0", "commandes_vaisseau"):
        assert interdit.lower() not in ps1_txt.lower(), f"Relique interdite dans setup_env.ps1 : {interdit}"

    cfg = json.loads((V19_DIR / "config_oscar.json").read_text(encoding="utf-8"))
    assert "commande_va_masquer_ath" not in cfg.get("vision", {}), "commande_va_masquer_ath encore dans config_oscar.json"

    for nom in ("launcher_gui.py", "console_gui.py"):
        txt = (V19_DIR / nom).read_text(encoding="utf-8")
        assert "v18.0" not in txt, f"v18.0 encore présent dans {nom}"

    print("[PASS] Test 2 : zéro relique VoiceAttack / sync_binds / v18 dans les fichiers actifs")


def test_3_integrite_installateur_v19():
    """Vérifie IA_Elite.iss, setup_env.ps1 et l'exécutable compilé Install_IA_Elite_v19.0.exe."""
    iss_path = V19_DIR / "installer" / "IA_Elite.iss"
    iss_txt = iss_path.read_text(encoding="utf-8")

    assert '#define MyAppVersion "19.2"' in iss_txt
    assert "PrivilegesRequired=lowest" in iss_txt
    assert "binds_editor_gui.py" in iss_txt
    assert "catalogue_ed.json" in iss_txt
    assert "actions_ed.json" in iss_txt
    assert "ingenieurs_ed.json" in iss_txt
    assert "[UninstallDelete]" in iss_txt
    assert r'Name: "{app}\.venv"' in iss_txt
    assert r'Name: "{app}\__pycache__"' in iss_txt
    assert r'Name: "{app}\modules\__pycache__"' in iss_txt
    assert "function InitializeUninstall(): Boolean;" in iss_txt
    assert "RemoveDir(RootDir);" in iss_txt

    # Vérifier que chaque Source: sans skipifsourcedoesntexist existe sur disque
    installer_dir = V19_DIR / "installer"
    for line in iss_txt.splitlines():
        m = re.match(r'\s*Source:\s*"([^"]+)"', line)
        if not m or "skipifsourcedoesntexist" in line:
            continue
        src = m.group(1)
        if "*" in src:
            parent = (installer_dir / src).parent
            pattern = Path(src).name
            matches = list(parent.glob(pattern))
            assert matches, f"Source wildcard vide dans IA_Elite.iss : {src}"
        else:
            p = (installer_dir / src).resolve()
            assert p.is_file(), f"Source introuvable dans IA_Elite.iss : {src} ({p})"

    ps1_txt = (V19_DIR / "installer" / "setup_env.ps1").read_text(encoding="utf-8")
    assert "actions_ed.json" in ps1_txt
    assert "PIL" in ps1_txt
    assert "v19.0" in ps1_txt

    exe_path = V19_DIR / "dist" / "Install_IA_Elite_v19.2.exe"
    assert exe_path.is_file() and exe_path.stat().st_size > 500_000, f"Installateur compilé manquant ou invalide : {exe_path}"

    print(f"[PASS] Test 3 : installateur Inno Setup v19.2 intègre ({exe_path.stat().st_size // 1024} Ko)")


def test_4_dual_mode_data_et_ordres():
    """Vérifie que charger_commandes_vaisseau lit bien actions_ed.json et que les données usine sont valides."""
    from modules.gui_helpers import charger_commandes_vaisseau
    from modules.binds_manager import charger_actions_ed, charger_catalogue_ed

    cat = charger_catalogue_ed()
    acts = charger_actions_ed()
    ordres = charger_commandes_vaisseau()

    assert len(cat) >= 170, f"Catalogue trop petit : {len(cat)}"
    assert len(acts) >= 100, f"Actions trop peu nombreuses : {len(acts)}"
    assert len(ordres) >= 100, f"Ordres actifs trop peu nombreux : {len(ordres)}"
    assert "Sortir Train Atterrissage" in ordres
    print(f"[PASS] Test 4 : dual-mode OK ({len(cat)} tags catalogue, {len(acts)} actions, {len(ordres)} ordres vocaux actifs)")


if __name__ == "__main__":
    test_1_compilation_et_imports()
    test_2_zero_reliques_voiceattack_et_sync_binds()
    test_3_integrite_installateur_v19()
    test_4_dual_mode_data_et_ordres()
    print("\n=== TOUS LES TESTS LOT 6 PASSÉS (4/4) ===")
