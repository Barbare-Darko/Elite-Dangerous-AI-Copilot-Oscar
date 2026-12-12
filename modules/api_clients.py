"""Module des clients d'API externes pour Elite Dangerous (EDSM et Spansh)."""

import math
import re
import requests

from modules.config_loader import (
    CMDR_NAME,
    EDSM_API_KEY,
    HEADERS_HTTP
)
from modules.input_engine import copier_presse_papiers
from modules.telemetry_ed import analyser_journaux_locaux, charger_cache_flotte, normaliser_texte

VAISSEAUX_GRAND_PAD = {
    "caspian explorer", "explorer_nx", "anaconda", "type-7 transporter", "type7",
    "orca", "beluga liner", "belugaliner", "imperial cutter", "cutter",
    "federal corvette", "corvette", "type-9 heavy", "type9",
    "type-10 defender", "type9_military", "imperial clipper", "empire_trader"
}

TRADUCTIONS_MARCHANDISES = {
    "or": "Gold", "argent": "Silver", "platine": "Platinum", "palladium": "Palladium",
    "iridium": "Iridium", "myridium": "Iridium", "indium": "Indium", "osmium": "Osmium", "painite": "Painite",
    "tritium": "Tritium", "monazite": "Monazite", "musgravite": "Musgravite",
    "alexandrite": "Alexandrite", "benitoite": "Benitoite", "serendibite": "Serendibite",
    "grandidierite": "Grandidierite", "rhodplumsite": "Rhodplumsite",
    "diamants basse temperature": "Low Temperature Diamonds",
    "opales du vide": "Void Opals", "bertrandite": "Bertrandite",
    "gallite": "Gallite", "cobalt": "Cobalt", "titane": "Titanium",
    "beryllium": "Beryllium", "tantale": "Tantalum", "uranium": "Uranium",
    "superconducteurs": "Superconductors", "polymères": "Polymers",
    "dissipateurs thermiques": "Heat Sinks"
}


def interroger_edsm_position() -> dict:
    """Interroge EDSM pour connaître la position enregistrée du commandant."""
    url = "https://www.edsm.net/api-logs-v1/get-position"
    params = {"commanderName": CMDR_NAME, "apiKey": EDSM_API_KEY, "showCoordinates": 1}
    try:
        r = requests.get(url, params=params, headers=HEADERS_HTTP, timeout=6)
        return r.json()
    except Exception as e:
        return {"erreur": f"EDSM injoignable ({type(e).__name__})"}


def interroger_edsm_systemes_proches(systeme_nom: str, rayon=30):
    """Trouve les systèmes stellaires voisins sur EDSM."""
    try:
        rayon_val = max(1, min(int(rayon), 50))
    except (TypeError, ValueError):
        rayon_val = 30
    url = "https://www.edsm.net/api-v1/sphere-systems"
    params = {"systemName": systeme_nom, "radius": rayon_val, "showInformation": 1}
    try:
        r = requests.get(url, params=params, headers=HEADERS_HTTP, timeout=8)
        data = r.json()
        if isinstance(data, list):
            voisins = [s for s in data if s.get("name", "").lower() != systeme_nom.lower()]
            if not voisins:
                return {"info": f"Aucun système voisin trouvé à moins de {rayon_val} années-lumière de {systeme_nom}."}
            voisins.sort(key=lambda x: x.get("distance", 999))
            return [
                {
                    "nom": s.get("name"),
                    "distance_annees_lumiere": s.get("distance"),
                    "allegeance": s.get("information", {}).get("allegiance", "Inconnue")
                }
                for s in voisins[:8]
            ]
        return data
    except Exception as e:
        return {"erreur": f"Erreur EDSM systèmes proches ({type(e).__name__})"}


def interroger_edsm_stations(systeme_nom: str):
    """Liste les stations d'un système stellaire sur EDSM."""
    url = "https://www.edsm.net/api-system-v1/stations"
    params = {"systemName": systeme_nom}
    try:
        r = requests.get(url, params=params, headers=HEADERS_HTTP, timeout=8)
        data = r.json()
        if not data or not isinstance(data, dict):
            return {"info": f"Aucune donnée de station disponible sur EDSM pour {systeme_nom}."}
        stations = data.get("stations", [])
        if not stations:
            return {"info": f"Aucune station répertoriée dans {systeme_nom}."}
        resume = []
        for st in stations[:8]:
            resume.append({
                "nom": st.get("name"),
                "type": st.get("type"),
                "distance_secondes_lumiere": st.get("distanceToArrival"),
                "services": st.get("otherServices", [])
            })
        return {"systeme": systeme_nom, "stations": resume}
    except Exception as e:
        return {"erreur": f"Erreur EDSM stations ({type(e).__name__})"}


def interroger_edsm_resume_systeme(systeme_nom: str) -> dict:
    """Interroge rapidement EDSM pour savoir si un système est déjà exploré, habité et riche."""
    resultat = {
        "joignable": False,
        "connu_edsm": False,
        "population": 0,
        "nb_stations": 0,
        "nb_porte_vaisseaux": 0,
        "nb_corps_edsm": 0,
        "planetes_interessantes": [],
        "anneaux_metalliques": 0
    }
    if not systeme_nom:
        return resultat

    try:
        r_sys = requests.get(
            "https://www.edsm.net/api-v1/system",
            params={"systemName": systeme_nom, "showInformation": 1},
            headers=HEADERS_HTTP,
            timeout=4
        )
        resultat["joignable"] = True
        data_sys = r_sys.json()
        if not isinstance(data_sys, dict) or not data_sys.get("name"):
            # Système inconnu d'EDSM -> potentiellement vierge / 1ère découverte !
            return resultat

        resultat["connu_edsm"] = True
        info = data_sys.get("information") or {}
        if isinstance(info, dict):
            resultat["population"] = int(info.get("population", 0) or 0)

        # 1. Stations fixes vs Porte-vaisseaux (Fleet Carriers)
        try:
            r_st = requests.get(
                "https://www.edsm.net/api-system-v1/stations",
                params={"systemName": systeme_nom},
                headers=HEADERS_HTTP,
                timeout=4
            )
            data_st = r_st.json()
            if isinstance(data_st, dict):
                for st in data_st.get("stations", []):
                    stype = str(st.get("type") or "").lower()
                    if "fleet carrier" in stype or "drake-class" in stype:
                        resultat["nb_porte_vaisseaux"] += 1
                    else:
                        resultat["nb_stations"] += 1
        except Exception:
            pass

        # 2. Corps célestes remarquables déjà archivés sur EDSM
        try:
            r_b = requests.get(
                "https://www.edsm.net/api-system-v1/bodies",
                params={"systemName": systeme_nom},
                headers=HEADERS_HTTP,
                timeout=4
            )
            data_b = r_b.json()
            if isinstance(data_b, dict):
                bodies = data_b.get("bodies", [])
                resultat["nb_corps_edsm"] = len(bodies)
                remarquables = []
                for b in bodies:
                    sub = str(b.get("subType") or "").lower()
                    terra = str(b.get("terraformingState") or "").lower() == "candidate for terraforming"
                    if "earth-like" in sub:
                        remarquables.append("Planète tellurique")
                    elif "water world" in sub:
                        remarquables.append("Monde aquatique terraformable" if terra else "Monde aquatique")
                    elif "ammonia" in sub:
                        remarquables.append("Monde d'ammoniac")
                    elif terra:
                        remarquables.append("Planète terraformable")
                    for ring in b.get("rings", []) or []:
                        if "metallic" in str(ring.get("type") or "").lower():
                            resultat["anneaux_metalliques"] += 1
                resultat["planetes_interessantes"] = remarquables
        except Exception:
            pass
    except Exception:
        pass

    return resultat


def calculer_distance_systemes(systeme_depart: str, systeme_arrivee: str) -> dict:
    """Calcule la distance 3D euclidienne en AL entre deux systèmes via leurs coordonnées EDSM."""
    url = "https://www.edsm.net/api-v1/system"
    try:
        r1 = requests.get(url, params={"systemName": systeme_depart, "showCoordinates": 1}, headers=HEADERS_HTTP, timeout=6).json()
        r2 = requests.get(url, params={"systemName": systeme_arrivee, "showCoordinates": 1}, headers=HEADERS_HTTP, timeout=6).json()
        if "coords" not in r1:
            return {"erreur": f"Coordonnées introuvables sur EDSM pour le système {systeme_depart}."}
        if "coords" not in r2:
            return {"erreur": f"Coordonnées introuvables sur EDSM pour le système {systeme_arrivee}."}
        c1, c2 = r1["coords"], r2["coords"]
        dist = math.sqrt((c2["x"] - c1["x"])**2 + (c2["y"] - c1["y"])**2 + (c2["z"] - c1["z"])**2)

        # Estimation du nombre de sauts selon la portée du vaisseau actif
        portee_saut = 0.0
        try:
            etat = analyser_journaux_locaux(nb_journaux=1)
            v_actif = etat.get("vaisseau_actif", {})
            portee_saut = float(v_actif.get("portee_saut_max") or 0.0)
            if portee_saut <= 0:
                cache = charger_cache_flotte()
                nom_v = normaliser_texte(v_actif.get("nom", ""))
                mod_v = normaliser_texte(v_actif.get("modele", ""))
                for cfg in cache.get("configurations", {}).values():
                    if nom_v and normaliser_texte(cfg.get("nom", "")) == nom_v:
                        portee_saut = float(cfg.get("portee_saut_max") or 0.0)
                        break
                if portee_saut <= 0 and mod_v:
                    for cfg in cache.get("configurations", {}).values():
                        if normaliser_texte(cfg.get("modele", "")) == mod_v:
                            portee_saut = float(cfg.get("portee_saut_max") or 0.0)
                            break
        except Exception:
            portee_saut = 0.0

        if portee_saut <= 0:
            portee_saut = 30.0
        sauts_estimes = 0 if dist <= 0 else max(1, math.ceil(dist / portee_saut))

        return {
            "depart": systeme_depart,
            "arrivee": systeme_arrivee,
            "distance_annees_lumiere": round(dist, 2),
            "sauts_estimes": sauts_estimes,
            "portee_saut_vaisseau": round(portee_saut, 2)
        }
    except Exception as e:
        return {"erreur": f"Erreur calcul distance EDSM ({type(e).__name__})"}


def trouver_nom_station_par_market_id(systeme_nom: str, market_id: str) -> str:
    """Retrouve le nom d'une station distante via son MarketID sur EDSM."""
    if not systeme_nom or not market_id:
        return "Station distante inconnue"
    url = "https://edsm.net/api-system-v1/stations"
    try:
        r = requests.get(url, params={"systemName": systeme_nom}, headers=HEADERS_HTTP, timeout=6).json()
        for st in r.get("stations", []):
            if str(st.get("marketId")) == str(market_id):
                return st.get("name", "Station distante")
    except Exception:
        pass
    return f"Station distante (MarketID {market_id})"


def rechercher_marche_ou_equipement(objet: str, mode="vendre", critere_tri="prix", nb_sauts_max=None, rayon_al_max=None) -> dict:
    """Interroge Spansh pour trouver une station compatible (PAD) achetant/vendant un produit ou module."""
    etat = analyser_journaux_locaux(nb_journaux=1)
    systeme_actuel = etat.get("systeme", "Sol")
    v_actif = etat.get("vaisseau_actif", {})
    modele_actuel = normaliser_texte(v_actif.get("modele", ""))
    portee_saut = float(v_actif.get("portee_saut_max") or 30.0)

    besoin_grand_pad = any(g in modele_actuel for g in VAISSEAUX_GRAND_PAD)

    rayon_al = 100.0
    if rayon_al_max is not None:
        try:
            r_f = float(rayon_al_max)
            if math.isfinite(r_f) and r_f > 0:
                rayon_al = max(1.0, min(r_f, 1000.0))
        except (TypeError, ValueError):
            pass
    elif nb_sauts_max is not None:
        try:
            n_i = int(nb_sauts_max)
            if n_i > 0:
                rayon_al = max(1.0, min(round(n_i * portee_saut, 1), 1000.0))
        except (TypeError, ValueError):
            pass

    objet_norm = normaliser_texte(objet)
    nom_en = TRADUCTIONS_MARCHANDISES.get(objet_norm, objet.strip())

    filtres = {
        "distance": {"min": 0, "max": rayon_al}
    }
    if besoin_grand_pad:
        filtres["has_large_pad"] = {"value": True}

    mots_cles_modules = [
        "drive", "fsd", "scoop", "shield", "thruster", "plant", "distributor",
        "sensor", "refinery", "laser", "cannon", "railgun", "booster", "hangar",
        "limpet", "scanner", "hull", "reinforcement", "interdictor", "life support",
        "1a", "2a", "3a", "4a", "5a", "6a", "7a", "8a",
        "1b", "2b", "3b", "4b", "5b", "6b", "7b", "8b",
        "1c", "2c", "3c", "4c", "5c", "6c", "7c", "8c",
        "1d", "2d", "3d", "4d", "5d", "6d", "7d", "8d"
    ]
    est_module = (mode == "module") or any(mot in objet_norm for mot in mots_cles_modules)

    if est_module:
        mode = "module"
        trad_modules = {
            "fsd": "Frame Shift Drive",
            "reacteur fsd": "Frame Shift Drive",
            "recuperateur de carburant": "Fuel Scoop",
            "fuel scoop": "Fuel Scoop",
            "bouclier": "Shield Generator",
            "generateur de bouclier": "Shield Generator",
            "propulseurs": "Thrusters",
            "generateur": "Power Plant",
            "distributeur": "Power Distributor",
            "capteurs": "Sensors",
            "raffinerie": "Refinery",
            "booster fsd": "Guardian Frame Shift Drive Booster"
        }
        match_tc = re.search(r'\b([1-8])\s*([a-e])\b', objet_norm)
        taille_mod = int(match_tc.group(1)) if match_tc else None
        classe_mod = match_tc.group(2).upper() if match_tc else None

        nom_module_propre = re.sub(r'\b[1-8]\s*[a-e]\b', '', objet_norm).strip()
        nom_spansh = trad_modules.get(nom_module_propre, nom_module_propre.title())
        if "frame shift drive" in objet_norm:
            nom_spansh = "Frame Shift Drive"

        filtre_mod = {"name": nom_spansh}
        if taille_mod:
            filtre_mod["class"] = taille_mod
        if classe_mod:
            filtre_mod["rating"] = classe_mod

        filtres["modules"] = [filtre_mod]
        tri_spansh = [{"distance": {"direction": "asc"}}]
    else:
        if mode == "vendre":
            filtres["market"] = [{"name": nom_en, "demand": {"comparison": ">", "value": 0}, "sell_price": {"comparison": ">", "value": 0}}]
            tri_spansh = [{"market_sell_price": [{"name": nom_en, "direction": "desc"}]}] if critere_tri == "prix" else [{"distance": {"direction": "asc"}}]
        else:
            filtres["market"] = [{"name": nom_en, "supply": {"comparison": ">", "value": 0}, "buy_price": {"comparison": ">", "value": 0}}]
            tri_spansh = [{"market_buy_price": [{"name": nom_en, "direction": "asc"}]}] if critere_tri == "prix" else [{"distance": {"direction": "asc"}}]

    payload = {
        "filters": filtres,
        "sort": tri_spansh,
        "size": 5,
        "page": 0,
        "reference_system": systeme_actuel
    }

    try:
        url = "https://spansh.co.uk/api/stations/search"
        r = requests.post(url, json=payload, headers=HEADERS_HTTP, timeout=10)
        data = r.json()
        resultats = [st for st in data.get("results", []) if "Carrier" not in st.get("type", "")]

        hors_rayon_initial = False
        if not resultats:
            # Relance automatique sans limite de distance pour trouver la station compatible la plus proche
            filtres_elargis = {k: v for k, v in filtres.items() if k != "distance"}
            payload_elargi = {
                "filters": filtres_elargis,
                "sort": [{"distance": {"direction": "asc"}}],
                "size": 15,
                "page": 0,
                "reference_system": systeme_actuel
            }
            r2 = requests.post(url, json=payload_elargi, headers=HEADERS_HTTP, timeout=12)
            data2 = r2.json()
            resultats = [st for st in data2.get("results", []) if "Carrier" not in st.get("type", "")]
            if resultats:
                hors_rayon_initial = True

        if not resultats:
            pad_txt = "Large" if besoin_grand_pad else "Moyen/Large"
            return {
                "info": f"Aucune station compatible (PAD {pad_txt}) trouvée en mode '{mode}' pour '{nom_en}' autour de {systeme_actuel} (même sans limite de distance).",
                "recherche": nom_en,
                "mode": mode,
                "rayon_recherche_al": rayon_al,
                "systeme_reference": systeme_actuel,
                "pad_requis": pad_txt
            }

        stations_formatees = []
        for st in resultats[:3]:
            dist_al = round(st.get("distance", 0), 2)
            sauts_estimes = max(1, math.ceil(dist_al / portee_saut))
            info_st = {
                "station": st.get("name"),
                "systeme": st.get("system_name"),
                "distance_annees_lumiere": dist_al,
                "sauts_approximatifs": sauts_estimes,
                "distance_etoile_secondes_lumiere": round(st.get("distance_to_arrival", 0)),
                "pad_compatible": "Large" if st.get("has_large_pad") else "Moyen"
            }
            if not est_module:
                for m in st.get("market", []):
                    if m.get("commodity", "").lower() == nom_en.lower():
                        if mode == "vendre":
                            info_st["prix_par_tonne_credits"] = m.get("sell_price")
                            info_st["quantite_tonnes"] = m.get("demand")
                        else:
                            info_st["prix_par_tonne_credits"] = m.get("buy_price")
                            info_st["quantite_tonnes"] = m.get("supply")
                        break

            stations_formatees.append(info_st)

        meilleur_systeme = stations_formatees[0]["systeme"]
        copier_presse_papiers(meilleur_systeme)

        reponse = {
            "recherche": nom_en,
            "mode": mode,
            "rayon_recherche_al": rayon_al,
            "portee_saut_vaisseau": portee_saut,
            "systeme_copie_presse_papiers": meilleur_systeme,
            "meilleures_stations": stations_formatees
        }
        if hors_rayon_initial:
            reponse["hors_rayon_initial"] = True
            reponse["rayon_initial_al"] = rayon_al
            reponse["note_vocale"] = (
                f"Aucune station trouvée dans le rayon initial de {rayon_al} années-lumière. "
                f"La station compatible la plus proche est à {stations_formatees[0]['distance_annees_lumiere']} années-lumière."
            )
        return reponse
    except Exception as e:
        return {"erreur": f"Erreur lors de la recherche Spansh ({type(e).__name__})"}


# Catalogue des services de stations Spansh (INARA Local v19.2 — sans API Inara)
_SERVICES_SPANSH_MAP: list[tuple[tuple[str, ...], str, dict]] = [
    (
        ("brut", "bruts", "raw", "minerai", "element"),
        "Courtier de matériaux Bruts (Raw)",
        {"services": {"value": ["Material Trader"]}, "primary_economy": {"value": ["Extraction", "Refinery"]}},
    ),
    (
        ("encode", "encodes", "donnee", "donnees", "encoded"),
        "Courtier de matériaux Encodés (Encoded)",
        {"services": {"value": ["Material Trader"]}, "primary_economy": {"value": ["High Tech", "Military"]}},
    ),
    (
        ("manufacture", "manufactures", "fabrique", "manufactured"),
        "Courtier de matériaux Manufacturés (Manufactured)",
        {"services": {"value": ["Material Trader"]}, "primary_economy": {"value": ["Industrial"]}},
    ),
    (
        ("courtier de materiaux", "courtier materiaux", "material trader", "marchand de materiaux", "trader"),
        "Courtier de matériaux",
        {"services": {"value": ["Material Trader"]}},
    ),
    (
        ("guardian", "gardien"),
        "Courtier de technologie Guardian",
        {"services": {"value": ["Technology Broker"]}, "primary_economy": {"value": ["High Tech"]}},
    ),
    (
        ("technologie", "tech broker", "technology broker", "courtier de technologie"),
        "Courtier de technologie (Humain / Guardian)",
        {"services": {"value": ["Technology Broker"]}},
    ),
    (
        ("interstellar", "facteur", "amende", "amendes", "prime", "primes", "bounty"),
        "Interstellar Factors",
        {"services": {"value": ["Interstellar Factors Contact"]}},
    ),
    (
        ("vista", "genomics", "exobiologie", "bio"),
        "Vista Genomics",
        {"services": {"value": ["Vista Genomics"]}},
    ),
    (
        ("cartographics", "cartographie", "donnees exploration"),
        "Universal Cartographics",
        {"services": {"value": ["Universal Cartographics"]}},
    ),
    (
        ("pioneer", "combinaison", "combinaisons", "odyssey"),
        "Pioneer Supplies",
        {"services": {"value": ["Pioneer Supplies"]}},
    ),
    (
        ("barman", "bartender"),
        "Barman (Échange matériaux Odyssey)",
        {"services": {"value": ["Bartender"]}},
    ),
    (
        ("marche noir", "black market", "contrebande"),
        "Marché noir",
        {"services": {"value": ["Black Market"]}},
    ),
]


def rechercher_service_station(service: str, rayon_al_max: float | None = None) -> dict:
    """Trouve la station compatible (PAD) la plus proche proposant un service précis via Spansh (INARA Local)."""
    etat = analyser_journaux_locaux(nb_journaux=1)
    systeme_actuel = etat.get("systeme", "Sol")
    v_actif = etat.get("vaisseau_actif", {})
    modele_actuel = normaliser_texte(v_actif.get("modele", ""))
    portee_saut = float(v_actif.get("portee_saut_max") or 30.0)
    besoin_grand_pad = any(g in modele_actuel for g in VAISSEAUX_GRAND_PAD)

    serv_norm = normaliser_texte(service)
    libelle_fr = service.strip()
    filtre_service = None

    # Priorité aux courtiers de matériaux typés (Brut / Encodé / Manufacturé) et Guardian
    for mots_cles, lbl, filt in _SERVICES_SPANSH_MAP:
        if any(m in serv_norm for m in mots_cles):
            # Si on dit "courtier materiaux" avec un type précis, ne pas s'arrêter trop tôt
            libelle_fr = lbl
            filtre_service = dict(filt)
            break

    if not filtre_service:
        return {
            "erreur": f"Service de station non reconnu : '{service}'.",
            "services_supportes": [lbl for _, lbl, _ in _SERVICES_SPANSH_MAP],
        }

    filtres: dict = {
        "type": {
            "value": [
                "Coriolis Starport", "Ocellus Starport", "Orbis Starport",
                "Asteroid base", "Outpost", "Planetary Outpost", "Planetary Port",
            ]
        },
        **filtre_service,
    }
    if besoin_grand_pad:
        filtres["has_large_pad"] = {"value": True}
    if rayon_al_max is not None:
        try:
            r_f = float(rayon_al_max)
            if math.isfinite(r_f) and r_f > 0:
                filtres["distance"] = {"min": 0, "max": max(1.0, min(r_f, 1000.0))}
        except (TypeError, ValueError):
            pass

    payload = {
        "filters": filtres,
        "sort": [{"distance": {"direction": "asc"}}],
        "size": 5,
        "page": 0,
        "reference_system": systeme_actuel,
    }

    try:
        url = "https://spansh.co.uk/api/stations/search"
        r = requests.post(url, json=payload, headers=HEADERS_HTTP, timeout=10)
        data = r.json() or {}
        resultats = [st for st in (data.get("results") or []) if "Carrier" not in str(st.get("type", ""))]
        if not resultats and "distance" in filtres:
            filtres_elargis = {k: v for k, v in filtres.items() if k != "distance"}
            payload["filters"] = filtres_elargis
            r2 = requests.post(url, json=payload, headers=HEADERS_HTTP, timeout=12)
            resultats = [st for st in ((r2.json() or {}).get("results") or []) if "Carrier" not in str(st.get("type", ""))]

        if not resultats:
            return {
                "info": f"Aucune station compatible trouvée pour '{libelle_fr}' autour de {systeme_actuel}.",
                "service": libelle_fr,
                "systeme_reference": systeme_actuel,
            }

        stations_fmt = []
        for st in resultats[:3]:
            dist_al = round(float(st.get("distance") or 0), 2)
            sauts = 0 if dist_al <= 0 else max(1, math.ceil(dist_al / portee_saut))
            stations_fmt.append({
                "station": st.get("name"),
                "systeme": st.get("system_name"),
                "economie": st.get("primary_economy") or "",
                "distance_annees_lumiere": dist_al,
                "sauts_approximatifs": sauts,
                "distance_etoile_secondes_lumiere": round(float(st.get("distance_to_arrival") or 0)),
                "pad_compatible": "Large" if st.get("has_large_pad") else "Moyen",
            })

        meilleur_sys = stations_fmt[0]["systeme"]
        if meilleur_sys:
            copier_presse_papiers(meilleur_sys)

        return {
            "service": libelle_fr,
            "systeme_reference": systeme_actuel,
            "systeme_copie_presse_papiers": meilleur_sys,
            "meilleures_stations": stations_fmt,
        }
    except Exception as e:
        return {"erreur": f"Erreur recherche Spansh service station ({type(e).__name__})"}
