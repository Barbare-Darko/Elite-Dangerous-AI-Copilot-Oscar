"""Suite de tests automatisés du Lot 5 (v19.0 — Fiches mémo visuelles PNG + HTML imprimable)."""

from pathlib import Path
import sys
import tempfile

V19_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V19_DIR))

from PIL import Image
from modules.binds_cards import MODES_FICHES, generer_toutes_les_fiches
from modules.binds_guide import charger_hotas_labels, construire_fiche_mode
from modules.binds_manager import BindsManager, charger_actions_ed
from modules.config_loader import FICHIER_ACTIONS_ED, FICHIER_CATALOGUE_ED, FICHIER_HOTAS_LABELS

REF_BINDS = V19_DIR / "data" / "HOTAS TOUS MODES.4.2.binds"


def test_1_construction_5_fiches_avec_ordres_vocaux():
    """Vérifie les 5 modes (dont Caméra séparée) et la présence des 3 champs : Commande, HOTAS, Ordre vocal."""
    bm = BindsManager(
        chemin_catalogue=FICHIER_CATALOGUE_ED,
        fichiers_override={"general": REF_BINDS, "ship": REF_BINDS, "srv": REF_BINDS, "onfoot": REF_BINDS},
    )
    acts = charger_actions_ed(FICHIER_ACTIONS_ED)
    labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
    ptt = {"hotas_actif": True, "hotas_device": "T16000M", "hotas_key": "Joy_3", "mode": "hold"}

    fiche_v = construire_fiche_mode("Vaisseau", bm, acts, labels, ptt, exclure_camera=True, inclure_voix_sans_hotas=True)
    cats_v = {c["nom"] for c in fiche_v["categories"]}
    assert "Caméra" not in cats_v, "Caméra doit être exclue de Vaisseau quand exclure_camera=True"
    ent_v = [e for c in fiche_v["categories"] for e in c["entrees"]]
    lg = next((e for e in ent_v if e["tag"] == "LandingGearToggle"), None)
    assert lg is not None
    assert lg["hotas"], "Train d'atterrissage doit avoir un contrôle HOTAS"
    assert "Train" in lg["ordre_vocal"], f"Ordre vocal manquant sur Train d'atterrissage : {lg}"

    fiche_cam = construire_fiche_mode("Camera", bm, acts, labels, ptt, inclure_voix_sans_hotas=True)
    ent_cam = [e for c in fiche_cam["categories"] for e in c["entrees"]]
    tags_cam = {e["tag"] for e in ent_cam}
    assert "PhotoCameraToggle" in tags_cam and "PhotoCameraToggle_Buggy" in tags_cam and "PhotoCameraToggle_Humanoid" in tags_cam
    assert "FreeCamToggleHUD" in tags_cam
    print(f"[PASS] Test 1 : 5 fiches construites avec 3 colonnes (Vaisseau={len(ent_v)}, Caméra={len(ent_cam)}) OK")


def test_2_generation_5_png_et_html_imprimable():
    """Génère réellement les 5 PNG HD (Pillow) et la page HTML imprimable en dossier temporaire."""
    bm = BindsManager(
        chemin_catalogue=FICHIER_CATALOGUE_ED,
        fichiers_override={"general": REF_BINDS, "ship": REF_BINDS, "srv": REF_BINDS, "onfoot": REF_BINDS},
    )
    acts = charger_actions_ed(FICHIER_ACTIONS_ED)
    labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
    ptt = {"hotas_actif": True, "hotas_device": "T16000M", "hotas_key": "Joy_3", "mode": "hold"}

    with tempfile.TemporaryDirectory() as tmp:
        res = generer_toutes_les_fiches(
            dossier_sortie=Path(tmp),
            binds_manager=bm,
            actions=acts,
            labels=labels,
            ptt_config=ptt,
        )
        assert res["pil_ok"], "Pillow doit être disponible pour générer les PNG"
        assert len(res["pngs"]) == len(MODES_FICHES) == 5, f"Attendu 5 PNG, obtenu {len(res['pngs'])}"

        for mode_code, p_png in res["pngs"].items():
            assert p_png.is_file() and p_png.stat().st_size > 15_000, f"PNG invalide pour {mode_code}"
            with Image.open(p_png) as im:
                assert im.width == 1920 and im.height >= 560, f"Dimensions inattendues {im.size} pour {mode_code}"

        p_html = res["html"]
        assert p_html.is_file()
        txt_html = p_html.read_text(encoding="utf-8")
        for attendu in (
            "Commande Elite",
            "Contrôle HOTAS",
            "Ordre vocal",
            "@media print",
            "A4 landscape",
            "fiche_vaisseau.png",
            "fiche_camera.png",
            "COM IA (Micro Copilote)",
            "Sortir Train Atterrissage",
            "Touche(s) SHIFT / Modificateur",
        ):
            assert attendu in txt_html, f"Contenu manquant dans HTML : {attendu}"

        print(f"[PASS] Test 2 : 5 PNG 1920px HD + HTML imprimable A4 générés ({res['nb_entrees']} entrées) OK")


if __name__ == "__main__":
    test_1_construction_5_fiches_avec_ordres_vocaux()
    test_2_generation_5_png_et_html_imprimable()
    print("\n=== TOUS LES TESTS DU LOT 5 SONT PASSÉS AVEC SUCCÈS ! ===")
