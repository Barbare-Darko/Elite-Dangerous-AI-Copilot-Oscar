"""Tests unitaires et terrain Lot 4 v19.2 : INARA Local (Ingénierie, Stocks, Recettes & Services Spansh)."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.api_clients import rechercher_service_station
from modules.hud_overlay import formater_resultat_outil_hud
from modules.inara_local import (
    charger_base_ingenieurs,
    consulter_progression_ingenieurs,
    lire_stocks_complets_cmdr,
    verifier_recette_ingenierie,
)
from modules.oscar_brain import _detecter_outil_obligatoire
from modules.stt_engine import _corriger_termes_ed


def test_base_ingenieurs_ed_json():
    base = charger_base_ingenieurs()
    assert len(base.get("ingenieurs") or []) >= 28
    assert len(base.get("recettes_vaisseaux") or {}) >= 6
    assert len(base.get("recettes_odyssey") or {}) >= 10
    assert len(base.get("traductions_materiaux") or {}) >= 60
    print(f"[OK] Base locale ingenieurs_ed.json chargée ({len(base['ingenieurs'])} ingénieurs)")


def test_stocks_reels_cmdr():
    synthese = lire_stocks_complets_cmdr("")
    assert "synthese_categories" in synthese
    print(f"[OK] Synthèse stocks CMDR réelle : {list(synthese['synthese_categories'].keys())}")

    # Test recherche ciblée Odyssey (Graphène) et Vaisseau (Cadmium / Arsenic)
    res_g = lire_stocks_complets_cmdr("Graphène")
    assert res_g["nb_trouves"] >= 1
    res_a = lire_stocks_complets_cmdr("Arsenic")
    assert res_a["nb_trouves"] >= 1
    print(f"[OK] Recherche stock ciblée : Graphène={res_g['resultats'][0]['quantite']} | Arsenic={res_a['resultats'][0]['quantite']}")


def test_progression_ingenieurs_et_recettes():
    bilan = consulter_progression_ingenieurs("")
    assert "nb_debloques" in bilan
    farseer = consulter_progression_ingenieurs("Felicity Farseer")
    assert farseer["nb_trouves"] >= 1
    assert farseer["ingenieurs"][0]["systeme"] == "Deciat"
    print(
        f"[OK] Progression ingénieurs réelle : {bilan['nb_debloques']} débloqués, "
        f"{bilan['nb_invites']} invités | Farseer={farseer['ingenieurs'][0]['statut_cmdr']} G{farseer['ingenieurs'][0]['rang_cmdr']}"
    )

    rec_fsd = verifier_recette_ingenierie("FSD portée augmentée", "G5")
    assert "materiaux_ok" in rec_fsd and "materiaux_manquants" in rec_fsd
    rec_comb = verifier_recette_ingenierie("Combinaison Artemis G4")
    assert "materiaux_ok" in rec_comb and "materiaux_manquants" in rec_comb
    rec_nv = verifier_recette_ingenierie("Vision nocturne")
    assert "materiaux_ok" in rec_nv and "materiaux_manquants" in rec_nv
    print(
        f"[OK] Recettes croisées avec stocks réels : "
        f"FSD G5 manques={len(rec_fsd['materiaux_manquants'])} | "
        f"Combinaison G4 manques={len(rec_comb['materiaux_manquants'])} | "
        f"Vision nocturne manques={len(rec_nv['materiaux_manquants'])}"
    )

    # Formatage HUD des 4 nouveaux outils
    hud_r = formater_resultat_outil_hud("verifier_recette_ingenierie", {}, rec_comb)
    assert hud_r and len(hud_r) >= 2
    hud_i = formater_resultat_outil_hud("consulter_ingenieurs_ed", {}, farseer)
    assert hud_i and len(hud_i) >= 2
    print("[OK] Formateurs HUD INARA Local opérationnels")


def test_routage_force_et_correction_whisper():
    assert _detecter_outil_obligatoire("Où est le courtier de matériaux encodés le plus proche ?") == "rechercher_service_station"
    assert _detecter_outil_obligatoire("Trouve-moi un Interstellar Factors pour payer mes primes") == "rechercher_service_station"
    assert _detecter_outil_obligatoire("Qu'est-ce qu'il me manque pour améliorer ma combinaison G4 ?") == "verifier_recette_ingenierie"
    assert _detecter_outil_obligatoire("Comment débloquer Oden Geiger ?") == "consulter_ingenieurs_ed"
    assert _detecter_outil_obligatoire("Combien j'ai de graphène en stock ?") == "consulter_stocks_ingenierie"
    assert "passe en mode conseiller" in _corriger_termes_ed("pas sans mot de conseiller.").lower()
    print("[OK] Routage forcé INARA Local (4 outils) & correction phonétique Whisper")


def test_service_station_spansh_reel():
    res = rechercher_service_station("courtier de matériaux bruts")
    assert "meilleures_stations" in res and len(res["meilleures_stations"]) >= 1, res
    st0 = res["meilleures_stations"][0]
    hud_s = formater_resultat_outil_hud("rechercher_service_station", {}, res)
    assert hud_s and len(hud_s) >= 3
    print(
        f"[OK] Spansh Service Station réel : {res['service']} -> "
        f"{st0['station']} ({st0['systeme']}, {st0['distance_annees_lumiere']} AL, {st0['economie']})"
    )


if __name__ == "__main__":
    test_base_ingenieurs_ed_json()
    test_stocks_reels_cmdr()
    test_progression_ingenieurs_et_recettes()
    test_routage_force_et_correction_whisper()
    test_service_station_spansh_reel()
    print("=== TOUS LES TESTS LOT 4 v19.2 PASSÉS ===")
