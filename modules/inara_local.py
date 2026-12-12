"""Module INARA Local (v19.2) — Ingénierie, Stocks Matériaux/Odyssey & Prérequis sans API Inara.

Exploite directement en lecture seule les fichiers locaux d'Elite Dangerous :
- Journaux locaux : Materials (+ deltas MaterialCollected / MaterialDiscarded / MaterialTrade / EngineerCraft / Synthesis),
  EngineerProgress, SuitLoadout et StoredModules.
- ShipLocker.json : stocks Odyssey temps réel (Items, Components, Consumables, Data).
- data/ingenieurs_ed.json : base locale des ingénieurs (Bulle, Colonia, Odyssey) et recettes vaisseaux/combinaisons/armes.
"""

from __future__ import annotations

import glob
import json
import os
from pathlib import Path
import re

from modules.config_loader import DOSSIER_JOURNAUX_ED, FICHIER_INGENIEURS_ED
from modules.telemetry_ed import normaliser_texte

_CACHE_BASE_INGENIEURS: dict | None = None

_STATUTS_INGENIEUR_FR = {
    "Unlocked": "Débloqué",
    "Invited": "Invité (prêt à débloquer)",
    "Known": "Connu (invitation à obtenir)",
}


def charger_base_ingenieurs(chemin: Path | None = None) -> dict:
    """Charge le référentiel statique local data/ingenieurs_ed.json."""
    global _CACHE_BASE_INGENIEURS
    if chemin is None and _CACHE_BASE_INGENIEURS is not None:
        return _CACHE_BASE_INGENIEURS
    p = Path(chemin or FICHIER_INGENIEURS_ED)
    if not p.is_file():
        return {"ingenieurs": [], "recettes_vaisseaux": {}, "recettes_odyssey": {}, "traductions_materiaux": {}}
    data = json.loads(p.read_text(encoding="utf-8"))
    if chemin is None:
        _CACHE_BASE_INGENIEURS = data
    return data


def _lister_journaux(dossier_journaux: str | None = None, limite: int = 35) -> list[str]:
    dossier = os.path.expandvars(str(dossier_journaux or DOSSIER_JOURNAUX_ED))
    if not dossier or not os.path.isdir(dossier):
        return []
    fichiers = sorted(glob.glob(os.path.join(dossier, "Journal.*.log")), key=os.path.getmtime, reverse=True)
    return fichiers[:limite]


def _nom_materiau_fr(cle: str, nom_localise: str = "", trads: dict | None = None) -> str:
    if nom_localise and not str(nom_localise).startswith("$"):
        return str(nom_localise).strip()
    c = str(cle or "").strip().lower()
    if trads and c in trads:
        return trads[c]
    return c.replace("_", " ").title()


def _lire_locker_odyssey(dossier_journaux: str | None = None, trads: dict | None = None) -> dict[str, dict]:
    """Lit ShipLocker.json (stocks Odyssey temps réel) -> dict[cle_lower, info]."""
    dossier = os.path.expandvars(str(dossier_journaux or DOSSIER_JOURNAUX_ED))
    p = Path(dossier) / "ShipLocker.json"
    stocks: dict[str, dict] = {}
    if not p.is_file():
        return stocks
    try:
        data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return stocks

    cat_map = {
        "Items": "Odyssey (Biens)",
        "Components": "Odyssey (Composants)",
        "Consumables": "Odyssey (Consommables)",
        "Data": "Odyssey (Données)",
    }
    for cat_en, cat_fr in cat_map.items():
        for item in data.get(cat_en) or []:
            cle = str(item.get("Name") or "").strip().lower()
            if not cle:
                continue
            qte = int(item.get("Count") or 0)
            nom_fr = _nom_materiau_fr(cle, item.get("Name_Localised", ""), trads)
            if cle in stocks:
                stocks[cle]["quantite"] += qte
            else:
                stocks[cle] = {
                    "cle": cle,
                    "nom_fr": nom_fr,
                    "categorie": cat_fr,
                    "quantite": qte,
                }
    return stocks


def _lire_materiaux_vaisseau(dossier_journaux: str | None = None, trads: dict | None = None) -> dict[str, dict]:
    """Lit le dernier snapshot Materials + deltas temps réel ultérieurs dans les journaux."""
    journaux = _lister_journaux(dossier_journaux, limite=20)
    if not journaux:
        return {}

    # Trouve le journal le plus récent contenant un événement "Materials"
    idx_trouve = -1
    lignes_trouve = []
    pos_mat = -1
    for idx_j, chemin in enumerate(journaux):
        try:
            with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
                lignes = f.readlines()
        except Exception:
            continue
        for i in range(len(lignes) - 1, -1, -1):
            if '"event":"Materials"' in lignes[i] or '"event": "Materials"' in lignes[i]:
                idx_trouve = idx_j
                lignes_trouve = lignes
                pos_mat = i
                break
        if idx_trouve >= 0:
            break

    if idx_trouve < 0:
        return {}

    stocks: dict[str, dict] = {}
    cat_map = {"Raw": "Bruts", "Manufactured": "Manufacturés", "Encoded": "Encodés"}
    try:
        snap = json.loads(lignes_trouve[pos_mat])
        for cat_en, cat_fr in cat_map.items():
            for m in snap.get(cat_en) or []:
                cle = str(m.get("Name") or "").strip().lower()
                if not cle:
                    continue
                stocks[cle] = {
                    "cle": cle,
                    "nom_fr": _nom_materiau_fr(cle, m.get("Name_Localised", ""), trads),
                    "categorie": cat_fr,
                    "quantite": int(m.get("Count") or 0),
                }
    except Exception:
        return {}

    # Appliquer les deltas survenus APRÈS le snapshot (fin du même journal + journaux plus récents)
    def _appliquer_ligne(ligne: str):
        if not any(ev in ligne for ev in ("MaterialCollected", "MaterialDiscarded", "MaterialTrade", "EngineerCraft", "Synthesis")):
            return
        try:
            evt = json.loads(ligne)
        except Exception:
            return
        ev = evt.get("event")
        if ev == "MaterialCollected":
            cle = str(evt.get("Name") or "").strip().lower()
            if cle:
                cat_fr = cat_map.get(evt.get("Category", ""), "Vaisseau")
                entry = stocks.setdefault(cle, {"cle": cle, "nom_fr": _nom_materiau_fr(cle, evt.get("Name_Localised", ""), trads), "categorie": cat_fr, "quantite": 0})
                entry["quantite"] += int(evt.get("Count") or 0)
        elif ev == "MaterialDiscarded":
            cle = str(evt.get("Name") or "").strip().lower()
            if cle in stocks:
                stocks[cle]["quantite"] = max(0, stocks[cle]["quantite"] - int(evt.get("Count") or 0))
        elif ev == "MaterialTrade":
            paid = evt.get("Paid") or {}
            recv = evt.get("Received") or {}
            c_p = str(paid.get("Material") or "").strip().lower()
            c_r = str(recv.get("Material") or "").strip().lower()
            if c_p in stocks:
                stocks[c_p]["quantite"] = max(0, stocks[c_p]["quantite"] - int(paid.get("Quantity") or 0))
            if c_r:
                entry = stocks.setdefault(c_r, {"cle": c_r, "nom_fr": _nom_materiau_fr(c_r, recv.get("Material_Localised", ""), trads), "categorie": "Vaisseau", "quantite": 0})
                entry["quantite"] += int(recv.get("Quantity") or 0)
        elif ev in ("EngineerCraft", "Synthesis"):
            for ing in evt.get("Ingredients") or evt.get("Materials") or []:
                cle = str(ing.get("Name") or "").strip().lower()
                if cle in stocks:
                    stocks[cle]["quantite"] = max(0, stocks[cle]["quantite"] - int(ing.get("Count") or 0))

    for lg in lignes_trouve[pos_mat + 1:]:
        _appliquer_ligne(lg)
    for chemin in reversed(journaux[:idx_trouve]):
        try:
            with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
                for lg in f:
                    _appliquer_ligne(lg)
        except Exception:
            continue

    return stocks


def _lire_equipement_odyssey_et_modules_stockes(dossier_journaux: str | None = None) -> tuple[dict, list[dict]]:
    """Lit le dernier SuitLoadout (combinaison + armes Odyssey) et StoredModules."""
    suit_info: dict = {}
    stored_mods: list[dict] = []
    for chemin in _lister_journaux(dossier_journaux, limite=25):
        try:
            with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
                lignes = f.readlines()
        except Exception:
            continue
        for lg in reversed(lignes):
            if not suit_info and '"SuitLoadout"' in lg:
                try:
                    ev = json.loads(lg)
                    if ev.get("event") == "SuitLoadout":
                        sname = str(ev.get("SuitName") or "").lower()
                        grade_m = re.search(r"class(\d)", sname)
                        grade = int(grade_m.group(1)) if grade_m else 1
                        nom_comb = (
                            "Artemis" if "exploration" in sname
                            else "Maverick" if "utility" in sname
                            else "Dominator" if "tactical" in sname
                            else "Flight Suit"
                        )
                        armes = []
                        for m in ev.get("Modules") or []:
                            armes.append({
                                "nom": m.get("ModuleName_Localised") or m.get("ModuleName") or "Arme",
                                "grade": int(m.get("Class") or 1),
                                "mods": list(m.get("WeaponMods") or []),
                            })
                        suit_info = {
                            "combinaison": nom_comb,
                            "grade": grade,
                            "mods": list(ev.get("SuitMods") or []),
                            "armes": armes,
                        }
                except Exception:
                    pass
            if not stored_mods and '"StoredModules"' in lg:
                try:
                    ev = json.loads(lg)
                    if ev.get("event") == "StoredModules":
                        for it in (ev.get("Items") or [])[:40]:
                            stored_mods.append({
                                "module": it.get("Name_Localised") or it.get("Name") or "Module",
                                "systeme": it.get("StarSystem") or "Inconnu",
                                "ingenieur": it.get("EngineerModifications") or "",
                                "niveau": it.get("Level") or 0,
                            })
                except Exception:
                    pass
            if suit_info and stored_mods:
                return suit_info, stored_mods
    return suit_info, stored_mods


def lire_stocks_complets_cmdr(filtre: str = "", dossier_journaux: str | None = None) -> dict:
    """Interroge les stocks temps réel de matériaux vaisseau + Odyssey + combinaison/modules stockés."""
    base = charger_base_ingenieurs()
    trads = base.get("traductions_materiaux") or {}

    mat_v = _lire_materiaux_vaisseau(dossier_journaux, trads)
    locker = _lire_locker_odyssey(dossier_journaux, trads)
    tous: dict[str, dict] = {**mat_v, **locker}

    filtre_norm = normaliser_texte(filtre)
    if filtre_norm:
        # Cas spécial : demande sur la combinaison ou les modules stockés
        if any(k in filtre_norm for k in ("combinaison", "artemis", "maverick", "dominator", "arme", "modules stockes", "stockes")):
            suit_info, stored_mods = _lire_equipement_odyssey_et_modules_stockes(dossier_journaux)
            return {
                "filtre": filtre,
                "combinaison_odyssey_active": suit_info or "Aucune donnée SuitLoadout récente.",
                "modules_stockes_nb": len(stored_mods),
                "modules_stockes_apercu": stored_mods[:12],
            }

        correspondances = []
        mots_q = [w for w in filtre_norm.split() if len(w) >= 2]
        # Cherche aussi dans les traductions officielles pour signaler un stock à 0 si le matériau est connu mais absent
        for cle, info in tous.items():
            cible = f"{normaliser_texte(cle)} {normaliser_texte(info['nom_fr'])} {normaliser_texte(info['categorie'])}"
            if filtre_norm in cible or (mots_q and all(w in cible for w in mots_q)):
                correspondances.append(info)

        if not correspondances:
            for cle_t, nom_t in trads.items():
                cible = f"{normaliser_texte(cle_t)} {normaliser_texte(nom_t)}"
                if filtre_norm in cible or (mots_q and all(w in cible for w in mots_q)):
                    correspondances.append({
                        "cle": cle_t,
                        "nom_fr": nom_t,
                        "categorie": "Non détenu",
                        "quantite": 0,
                    })

        correspondances.sort(key=lambda x: x["quantite"], reverse=True)
        return {
            "filtre": filtre,
            "nb_trouves": len(correspondances),
            "resultats": correspondances[:12],
            "note": f"Stock à 0 pour '{filtre}'." if not correspondances else "",
        }

    # Sans filtre : synthèse globale par catégorie
    par_cat: dict[str, dict] = {}
    for info in tous.values():
        cat = info["categorie"]
        ent = par_cat.setdefault(cat, {"types": 0, "total_unites": 0})
        if info["quantite"] > 0:
            ent["types"] += 1
            ent["total_unites"] += info["quantite"]

    suit_info, stored_mods = _lire_equipement_odyssey_et_modules_stockes(dossier_journaux)
    return {
        "synthese_categories": par_cat,
        "combinaison_odyssey_active": suit_info or None,
        "modules_stockes_nb": len(stored_mods),
        "astuce": "Précisez le nom d'un matériau (ex: Arsenic, Graphène, Régulateur de puissance) pour le stock exact.",
    }


def _lire_progression_ingenieurs_journaux(dossier_journaux: str | None = None) -> dict[str, dict]:
    """Lit la progression complète des ingénieurs depuis les journaux locaux."""
    journaux = _lister_journaux(dossier_journaux, limite=35)
    progression: dict[str, dict] = {}
    snapshot_trouve = False

    # Parcourt du plus récent au plus ancien : les mises à jour unitaires récentes priment sur l'ancien snapshot
    for chemin in journaux:
        try:
            with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
                lignes = f.readlines()
        except Exception:
            continue
        for lg in reversed(lignes):
            if '"EngineerProgress"' not in lg:
                continue
            try:
                ev = json.loads(lg)
            except Exception:
                continue
            if ev.get("event") != "EngineerProgress":
                continue
            if isinstance(ev.get("Engineers"), list):
                for eng in ev["Engineers"]:
                    nom = str(eng.get("Engineer") or "").strip()
                    if nom and nom.lower() not in progression:
                        progression[nom.lower()] = {
                            "nom": nom,
                            "statut": eng.get("Progress") or "Known",
                            "statut_fr": _STATUTS_INGENIEUR_FR.get(eng.get("Progress"), str(eng.get("Progress") or "Inconnu")),
                            "rang": int(eng.get("Rank") or 0),
                        }
                snapshot_trouve = True
                break
            elif ev.get("Engineer"):
                nom = str(ev.get("Engineer") or "").strip()
                if nom and nom.lower() not in progression:
                    progression[nom.lower()] = {
                        "nom": nom,
                        "statut": ev.get("Progress") or "Known",
                        "statut_fr": _STATUTS_INGENIEUR_FR.get(ev.get("Progress"), str(ev.get("Progress") or "Inconnu")),
                        "rang": int(ev.get("Rank") or 0),
                    }
        if snapshot_trouve:
            break
    return progression


def consulter_progression_ingenieurs(requete: str = "", dossier_journaux: str | None = None) -> dict:
    """Croise la progression réelle du CMDR avec la base locale data/ingenieurs_ed.json."""
    base = charger_base_ingenieurs()
    catalogue = base.get("ingenieurs") or []
    prog = _lire_progression_ingenieurs_journaux(dossier_journaux)

    req_norm = normaliser_texte(requete)
    if req_norm:
        mots = [w for w in req_norm.split() if len(w) >= 2]
        matches = []
        for eng in catalogue:
            txt_rech = normaliser_texte(
                f"{eng.get('nom', '')} {eng.get('systeme', '')} {eng.get('categorie', '')} "
                + " ".join(eng.get("specialites") or [])
            )
            if req_norm in txt_rech or (mots and all(m in txt_rech for m in mots)):
                p_cmdr = prog.get(str(eng.get("nom", "")).lower())
                matches.append({
                    **eng,
                    "statut_cmdr": p_cmdr["statut_fr"] if p_cmdr else "Non découvert",
                    "rang_cmdr": p_cmdr["rang"] if p_cmdr else 0,
                })
        if not matches:
            # Fallback : chercher directement dans la progression brute du journal
            for p_eng in prog.values():
                if req_norm in normaliser_texte(p_eng["nom"]):
                    matches.append({
                        "nom": p_eng["nom"],
                        "statut_cmdr": p_eng["statut_fr"],
                        "rang_cmdr": p_eng["rang"],
                    })
        return {
            "requete": requete,
            "nb_trouves": len(matches),
            "ingenieurs": matches[:6],
        }

    # Sans filtre : bilan global CMDR
    debloques = [p for p in prog.values() if p["statut"] == "Unlocked"]
    invites = [p for p in prog.values() if p["statut"] == "Invited"]
    connus = [p for p in prog.values() if p["statut"] == "Known"]
    cat_by_nom = {e["nom"].lower(): e for e in catalogue}
    invites_details = []
    for inv in invites[:8]:
        meta = cat_by_nom.get(inv["nom"].lower(), {})
        invites_details.append({
            "nom": inv["nom"],
            "systeme": meta.get("systeme", ""),
            "deblocage": meta.get("deblocage", ""),
        })
    return {
        "nb_debloques": len(debloques),
        "nb_invites": len(invites),
        "nb_connus": len(connus),
        "debloques_noms": [f"{p['nom']} (G{p['rang']})" for p in sorted(debloques, key=lambda x: -x["rang"])[:15]],
        "invites_prets_a_debloquer": invites_details,
    }


def verifier_recette_ingenierie(requete: str, grade: str = "", dossier_journaux: str | None = None) -> dict:
    """Vérifie ce que le CMDR possède et ce qui lui manque pour une recette vaisseau ou Odyssey."""
    base = charger_base_ingenieurs()
    trads = base.get("traductions_materiaux") or {}
    rec_v = base.get("recettes_vaisseaux") or {}
    rec_o = base.get("recettes_odyssey") or {}

    req_norm = normaliser_texte(requete)
    grade_norm = normaliser_texte(grade)
    m_grade = re.search(r"\b(?:g|grade\s*)([1-5])\b", f"{req_norm} {grade_norm}")
    grade_cible = f"G{m_grade.group(1)}" if m_grade else ""

    # 1. Recherche dans recettes Odyssey (combinaisons, armes, mods)
    meilleure_rec = None
    type_rec = ""
    meilleur_score = 0

    for cle_r, rec in rec_o.items():
        score = 0
        aliases = [normaliser_texte(a) for a in (rec.get("alias") or [])] + [normaliser_texte(rec.get("nom_fr", ""))]
        for al in aliases:
            if al and al in req_norm:
                score = max(score, len(al) + 10)
            elif al and req_norm and req_norm in al:
                score = max(score, len(req_norm) + 5)
            else:
                mots = [w for w in req_norm.split() if len(w) >= 2]
                if mots:
                    communs = sum(1 for w in mots if w in al)
                    if communs >= max(1, len(mots) - 1):
                        score = max(score, communs * 4)
        if grade_cible and grade_cible.lower() in cle_r.lower():
            score += 8
        if score > meilleur_score:
            meilleur_score = score
            meilleure_rec = rec
            type_rec = "odyssey"

    # 2. Recherche dans recettes Vaisseaux
    for cle_r, rec in rec_v.items():
        score = 0
        aliases = [normaliser_texte(a) for a in (rec.get("alias") or [])] + [normaliser_texte(rec.get("nom_fr", ""))]
        for al in aliases:
            if al and al in req_norm:
                score = max(score, len(al) + 10)
            elif al and req_norm and req_norm in al:
                score = max(score, len(req_norm) + 5)
            else:
                mots = [w for w in req_norm.split() if len(w) >= 2]
                if mots:
                    communs = sum(1 for w in mots if w in al)
                    if communs >= max(1, len(mots) - 1):
                        score = max(score, communs * 4)
        if score > meilleur_score:
            meilleur_score = score
            meilleure_rec = rec
            type_rec = "vaisseau"

    if meilleure_rec is None or meilleur_score < 4:
        return {
            "erreur": f"Recette d'ingénierie non trouvée dans le référentiel local pour '{requete}'.",
            "recettes_disponibles": [r["nom_fr"] for r in list(rec_v.values()) + list(rec_o.values())],
        }

    # Lecture des stocks réels CMDR
    stocks = {
        **_lire_materiaux_vaisseau(dossier_journaux, trads),
        **_lire_locker_odyssey(dossier_journaux, trads),
    }

    def _evaluer_liste(besoins: dict[str, int]) -> tuple[list[dict], list[dict]]:
        dispos, manques = [], []
        for mat_cle, qte_req in besoins.items():
            possede = int((stocks.get(mat_cle.lower()) or {}).get("quantite", 0))
            nom_fr = _nom_materiau_fr(mat_cle, (stocks.get(mat_cle.lower()) or {}).get("nom_fr", ""), trads)
            ent = {"materiau": nom_fr, "requis": qte_req, "en_stock": possede}
            if possede >= qte_req:
                dispos.append(ent)
            else:
                ent["manquant"] = qte_req - possede
                manques.append(ent)
        return dispos, manques

    if type_rec == "odyssey":
        dispos, manques = _evaluer_liste(meilleure_rec.get("materiaux") or {})
        return {
            "recette": meilleure_rec["nom_fr"],
            "type": "Odyssey (À pied)",
            "ingenieurs": meilleure_rec.get("ingenieurs") or ["Pioneer Supplies (tout comptoir)"],
            "pret_a_fabriquer": len(manques) == 0,
            "materiaux_ok": dispos,
            "materiaux_manquants": manques,
        }

    # Recette vaisseau : évaluer le grade demandé (ou G5 par défaut + note sur le nombre de tirages)
    g_sel = grade_cible if grade_cible in (meilleure_rec.get("grades") or {}) else "G5"
    besoins_g = (meilleure_rec.get("grades") or {}).get(g_sel) or {}
    dispos, manques = _evaluer_liste(besoins_g)

    rep = {
        "recette": f"{meilleure_rec['nom_fr']} ({g_sel}, par tirage)",
        "type": "Vaisseau",
        "grade": g_sel,
        "ingenieurs": meilleure_rec.get("ingenieurs") or [],
        "pret_pour_1_tirage": len(manques) == 0,
        "materiaux_ok": dispos,
        "materiaux_manquants": manques,
    }
    exp = meilleure_rec.get("effet_experimental_recommande")
    if isinstance(exp, dict):
        d_exp, m_exp = _evaluer_liste(exp.get("materiaux") or {})
        rep["effet_experimental_recommande"] = {
            "nom": exp.get("nom", ""),
            "pret": len(m_exp) == 0,
            "materiaux_ok": d_exp,
            "materiaux_manquants": m_exp,
        }
    return rep
