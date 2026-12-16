"""Moteur de Macros Vocales multi-étapes & Profils PIP pour Elite Dangerous (v20.0 Lot 5).

- Solveur mathématique exact (BFS) des profils PIP (répartiteur de puissance SYS/MOT/ARM).
- Exécution déterministe via EdExecutor / DirectInput natif avec :
  * garde-fou premier plan (EliteDangerous64.exe),
  * protection de contexte (Vaisseau / VRS / À pied),
  * anti-toggle Status.json sur les commandes d'état (Train, Phares, Écope…),
  * héritage automatique du verrou 2 temps si une étape est une commande critique,
  * arrêt immédiat sur Barge-in / annulation.
- Stockage isolé dans `data/macros_ed.json` (zéro risque de corrompre les `.binds`).
"""

from collections import deque
import copy
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import time
import unicodedata

from modules.config_loader import FICHIER_MACROS_ED, ecrire_json_atomique

MAX_ETAPES_MACRO = 15
MAX_REPETITIONS_ETAPE = 6
MIN_PAUSE_MS = 50
MAX_PAUSE_MS = 3000

TAGS_PIP = {
    "reset": "ResetPowerDistribution",
    "sys": "IncreaseSystemsPower",
    "eng": "IncreaseEnginesPower",
    "wep": "IncreaseWeaponsPower",
}

# Tags qui supportent un état cible anti-toggle ("activer" / "desactiver") via EdExecutor
TAGS_ANTI_TOGGLE_MACROS = {
    "LandingGearToggle": ("Sortir train d'atterrissage", "Rentrer train d'atterrissage"),
    "ShipSpotLightToggle": ("Allumer phares", "Éteindre phares"),
    "ToggleCargoScoop": ("Ouvrir écope de cargaison", "Fermer écope de cargaison"),
    "DeployHardpointToggle": ("Déployer points d'emport", "Ranger points d'emport"),
    "NightVisionToggle": ("Activer vision nocturne", "Désactiver vision nocturne"),
}

# 7 macros prêtes à l'emploi (PIP + Checklists + UI)
MACROS_DEFAUT: list[dict] = [
    {
        "id": "pip_combat",
        "nom": "Mode Combat (PIP 2-0-4)",
        "description": "Répartiteur : 2 Systèmes, 0 Moteurs, 4 Armes.",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": ["mode combat", "pleine puissance armes", "pleine puissance aux armes", "tout aux armes", "pip combat"],
        "reponse_vocale": "Mode combat engagé : quatre barres aux armes, deux aux boucliers.",
        "etapes": [{"type": "pip", "sys": 2, "eng": 0, "wep": 4}],
    },
    {
        "id": "pip_moteurs",
        "nom": "Pleine puissance moteurs (PIP 2-4-0)",
        "description": "Répartiteur : 2 Systèmes, 4 Moteurs, 0 Armes (vitesse / fuite / exploration).",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": ["pleine puissance moteurs", "tout aux moteurs", "mode fuite", "pip moteurs"],
        "reponse_vocale": "Pleine puissance aux moteurs, deux barres aux boucliers.",
        "etapes": [{"type": "pip", "sys": 2, "eng": 4, "wep": 0}],
    },
    {
        "id": "pip_defense",
        "nom": "Défense maximale (PIP 4-2-0)",
        "description": "Répartiteur : 4 Systèmes, 2 Moteurs, 0 Armes (boucliers au maximum).",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": ["defense max", "defense maximale", "tout aux boucliers", "pleine puissance boucliers", "pip defense"],
        "reponse_vocale": "Défense maximale : quatre barres aux boucliers, deux aux moteurs.",
        "etapes": [{"type": "pip", "sys": 4, "eng": 2, "wep": 0}],
    },
    {
        "id": "pip_equilibre",
        "nom": "Puissance équilibrée (PIP 2-2-2)",
        "description": "Réinitialise le répartiteur de puissance à 2-2-2.",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": ["puissance equilibree", "equilibre la puissance", "reset puissance", "pip equilibre"],
        "reponse_vocale": "Répartiteur de puissance équilibré.",
        "etapes": [{"type": "pip", "sys": 2, "eng": 2, "wep": 2}],
    },
    {
        "id": "prep_atterrissage",
        "nom": "Préparation atterrissage",
        "description": "Gaz à 0 %, sortie du train d'atterrissage (anti-toggle) et boucliers au max (4-2-0).",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": ["preparation atterrissage", "prepare l atterrissage", "sequence atterrissage"],
        "reponse_vocale": "Séquence d'atterrissage exécutée : gaz à zéro, train sorti et boucliers au maximum.",
        "etapes": [
            {"type": "tag", "tag": "SetSpeedZero", "repetitions": 1},
            {"type": "pause", "ms": 150},
            {"type": "tag", "tag": "LandingGearToggle", "repetitions": 1, "mode_etat": "activer"},
            {"type": "pause", "ms": 150},
            {"type": "pip", "sys": 4, "eng": 2, "wep": 0},
        ],
    },
    {
        "id": "demande_appontage",
        "nom": "Demande d'appontage",
        "description": "Panneau gauche -> Contacts -> Demander l'appontage -> retour Navigation (laisser le panneau gauche sur Navigation ; nécessite touches clavier UI).",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": ["demande d appontage", "demander l appontage", "demande autorisation appontage"],
        "reponse_vocale": "Demande d'appontage transmise à la station.",
        "etapes": [
            {"type": "tag", "tag": "FocusLeftPanel", "repetitions": 1},
            {"type": "pause", "ms": 450},
            {"type": "tag", "tag": "CycleNextPanel", "repetitions": 2},
            {"type": "pause", "ms": 200},
            {"type": "tag", "tag": "UI_Right", "repetitions": 1},
            {"type": "pause", "ms": 150},
            {"type": "tag", "tag": "UI_Select", "repetitions": 1},
            {"type": "pause", "ms": 150},
            {"type": "tag", "tag": "CyclePreviousPanel", "repetitions": 2},
            {"type": "pause", "ms": 150},
            {"type": "tag", "tag": "FocusLeftPanel", "repetitions": 1},
        ],
    },
    {
        "id": "toggle_atterrissage_auto",
        "nom": "Atterrissage automatique (ON/OFF)",
        "description": "Panneau droit -> Vaisseau -> Assistance de vol -> bascule Atterrissage auto (laisser le panneau droit sur Accueil ; ajustable dans l'éditeur).",
        "domaine": "Vaisseau",
        "actif": True,
        "phrases": [
            "atterrissage automatique",
            "bascule atterrissage automatique",
            "coupe l atterrissage automatique",
            "desactive l atterrissage automatique",
            "active l atterrissage automatique",
        ],
        "reponse_vocale": "Réglage de l'atterrissage automatique basculé.",
        "etapes": [
            {"type": "tag", "tag": "FocusRightPanel", "repetitions": 1},
            {"type": "pause", "ms": 450},
            {"type": "tag", "tag": "CycleNextPanel", "repetitions": 3},
            {"type": "pause", "ms": 220},
            {"type": "tag", "tag": "UI_Down", "repetitions": 2},
            {"type": "pause", "ms": 120},
            {"type": "tag", "tag": "UI_Select", "repetitions": 1},
            {"type": "pause", "ms": 150},
            {"type": "tag", "tag": "CyclePreviousPanel", "repetitions": 3},
            {"type": "pause", "ms": 150},
            {"type": "tag", "tag": "FocusRightPanel", "repetitions": 1},
        ],
    },
]


@dataclass
class ResultatMacro:
    executee: bool
    nom_macro: str
    etapes_ok: int = 0
    etapes_total: int = 0
    annulee: bool = False
    erreur: str = ""
    details: list[str] = field(default_factory=list)


def _norm(txt: str) -> str:
    s = unicodedata.normalize("NFKD", str(txt or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("'", " ").replace("’", " ").replace("-", " ")
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# ==============================================================================
# SOLVEUR MATHÉMATIQUE EXACT DES PROFILS PIP (BFS sur demi-pips 0..8)
# ==============================================================================
def _simuler_appui_pip(etat: tuple[int, int, int], canal: int) -> tuple[int, int, int]:
    """Simule un appui PIP Elite Dangerous sur `canal` (0=SYS, 1=ENG, 2=WEP) en demi-pips (0..8, somme=12)."""
    p = list(etat)
    gain = min(2, 8 - p[canal])
    if gain <= 0:
        return etat
    autres = [i for i in (0, 1, 2) if i != canal]
    a, b = autres[0], autres[1]
    if gain == 2:
        if p[a] >= 1 and p[b] >= 1:
            p[a] -= 1
            p[b] -= 1
        elif p[a] >= 2:
            p[a] -= 2
        elif p[b] >= 2:
            p[b] -= 2
        else:
            pris = p[a] + p[b]
            p[a] = 0
            p[b] = 0
            gain = pris
    else:  # gain == 1
        if p[a] >= p[b] and p[a] >= 1:
            p[a] -= 1
        elif p[b] >= 1:
            p[b] -= 1
        else:
            gain = 0
    p[canal] += gain
    return (p[0], p[1], p[2])


def calculer_sequence_pip(sys_cible: int, eng_cible: int, wep_cible: int) -> list[str]:
    """Calcule la séquence minimale exacte de tags XML ED pour atteindre (SYS, ENG, WEP).

    - Chaque canal est borné dans [0..4] et la somme est normalisée à 6.
    - Commence toujours par `ResetPowerDistribution` (2-2-2) pour garantir un résultat 100 % déterministe.
    """
    s = max(0, min(4, int(sys_cible)))
    e = max(0, min(4, int(eng_cible)))
    w = max(0, min(4, int(wep_cible)))
    # Normalise la somme à 6 si un utilisateur a saisi autre chose
    vals = [s, e, w]
    while sum(vals) > 6:
        idx_max = vals.index(max(vals))
        vals[idx_max] -= 1
    while sum(vals) < 6:
        idx_min = min((i for i in range(3) if vals[i] < 4), key=lambda i: vals[i])
        vals[idx_min] += 1
    cible = (vals[0] * 2, vals[1] * 2, vals[2] * 2)
    depart = (4, 4, 4)  # 2-2-2 après ResetPowerDistribution

    if cible == depart:
        return [TAGS_PIP["reset"]]

    noms_canaux = [TAGS_PIP["sys"], TAGS_PIP["eng"], TAGS_PIP["wep"]]
    vus = {depart}
    file_bfs: deque[tuple[tuple[int, int, int], list[str]]] = deque([(depart, [TAGS_PIP["reset"]])])
    while file_bfs:
        courant, chemin = file_bfs.popleft()
        if len(chemin) > 10:
            continue
        for canal in (0, 1, 2):
            suiv = _simuler_appui_pip(courant, canal)
            if suiv == cible:
                return chemin + [noms_canaux[canal]]
            if suiv not in vus:
                vus.add(suiv)
                file_bfs.append((suiv, chemin + [noms_canaux[canal]]))
    return [TAGS_PIP["reset"]]


# ==============================================================================
# CHARGEMENT, VALIDATION & SAUVEGARDE (data/macros_ed.json)
# ==============================================================================
def valider_et_normaliser_macro(macro: dict) -> dict:
    """Nettoie et borne une macro utilisateur (max 15 étapes, reps 1..6, pauses 50..3000 ms)."""
    m_id = re.sub(r"[^a-zA-Z0-9_-]", "_", str(macro.get("id") or "macro").strip()) or "macro"
    nom = str(macro.get("nom") or m_id).strip()[:80]
    desc = str(macro.get("description") or "").strip()[:240]
    dom = str(macro.get("domaine") or "Vaisseau").strip()
    if dom not in ("General", "Vaisseau", "VRS", "A_pied"):
        dom = "Vaisseau"
    actif = bool(macro.get("actif", True))
    phrases_raw = macro.get("phrases") or []
    if isinstance(phrases_raw, str):
        phrases_raw = [x.strip() for x in phrases_raw.split(",")]
    phrases = [str(x).strip() for x in phrases_raw if str(x).strip()][:12]
    if not phrases:
        phrases = [nom.lower()]
    rep_voc = str(macro.get("reponse_vocale") or "").strip()[:200]

    etapes_propres: list[dict] = []
    for et in (macro.get("etapes") or [])[:MAX_ETAPES_MACRO]:
        if not isinstance(et, dict):
            continue
        t = str(et.get("type") or "").strip().lower()
        if t == "pip":
            s = max(0, min(4, int(et.get("sys", 2))))
            e = max(0, min(4, int(et.get("eng", 2))))
            w = max(0, min(4, int(et.get("wep", 2))))
            etapes_propres.append({"type": "pip", "sys": s, "eng": e, "wep": w})
        elif t == "pause":
            ms = max(MIN_PAUSE_MS, min(MAX_PAUSE_MS, int(et.get("ms", 200))))
            etapes_propres.append({"type": "pause", "ms": ms})
        elif t == "tag":
            tag = str(et.get("tag") or "").strip()
            if not tag:
                continue
            reps = max(1, min(MAX_REPETITIONS_ETAPE, int(et.get("repetitions", 1))))
            item = {"type": "tag", "tag": tag, "repetitions": reps}
            me = str(et.get("mode_etat") or "").strip().lower()
            if me in ("activer", "on"):
                item["mode_etat"] = "activer"
            elif me in ("desactiver", "off"):
                item["mode_etat"] = "desactiver"
            etapes_propres.append(item)

    return {
        "id": m_id,
        "nom": nom,
        "description": desc,
        "domaine": dom,
        "actif": actif,
        "phrases": phrases,
        "reponse_vocale": rep_voc,
        "etapes": etapes_propres,
    }


def obtenir_macros_defaut() -> list[dict]:
    """Retourne les 7 macros d'usine dans la langue active (FR ou EN)."""
    from modules.i18n import est_en
    if est_en():
        p_en = Path(__file__).resolve().parent.parent / "data" / "macros_ed_en.json"
        if p_en.exists():
            try:
                data = json.loads(p_en.read_text(encoding="utf-8"))
                liste = data.get("macros") if isinstance(data, dict) else data
                if isinstance(liste, list) and liste:
                    return [valider_et_normaliser_macro(m) for m in liste if isinstance(m, dict)]
            except Exception:
                pass
    return copy.deepcopy(MACROS_DEFAUT)


def charger_macros(chemin: Path | None = None) -> list[dict]:
    """Charge la liste des macros depuis data/macros_ed.json (ou initialise les macros d'usine)."""
    p = Path(chemin) if chemin is not None else FICHIER_MACROS_ED
    if not p.exists():
        return obtenir_macros_defaut()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        liste = data.get("macros") if isinstance(data, dict) else data
        if isinstance(liste, list):
            return [valider_et_normaliser_macro(m) for m in liste if isinstance(m, dict)]
    except Exception:
        pass
    return obtenir_macros_defaut()


def sauvegarder_macros(macros: list[dict], chemin: Path | None = None) -> Path:
    """Valide et enregistre les macros de façon atomique dans data/macros_ed.json."""
    p = Path(chemin) if chemin is not None else FICHIER_MACROS_ED
    propres = [valider_et_normaliser_macro(m) for m in (macros or []) if isinstance(m, dict)]
    ecrire_json_atomique(p, {"version": 1, "macros": propres}, backup=True)
    return p


def restaurer_macros_defaut(chemin: Path | None = None) -> list[dict]:
    """Réinitialise les macros aux 7 macros d'usine."""
    defaut = obtenir_macros_defaut()
    sauvegarder_macros(defaut, chemin)
    return defaut


# ==============================================================================
# RÉSOLUTION VOCALE, VÉRIFICATION TOUCHES & SÉCURITÉ
# ==============================================================================
def lister_noms_macros_actives(macros: list[dict]) -> list[str]:
    """Retourne les noms des macros actives (injectés dans le prompt LLM pour la souplesse naturelle)."""
    return [m["nom"] for m in (macros or []) if m.get("actif", True) and m.get("etapes")]


_PREFIXES_MACRO_RE = re.compile(
    r"^(?:activer|active|lancer|lance|passer\s+en|passons\s+en|passer\s+au|passons\s+au|"
    r"engager|engage|executer|execute|demarrer|demarre|mettre\s+en|mets\s+en|mettre|mets|"
    r"activate|enable|switch\s+to|set|run|start|trigger|put\s+in|initiate)\s+"
)


def resoudre_macro_vocale(texte: str, macros: list[dict]) -> dict | None:
    """Résout une phrase courte ou un nom de macro (exact, normalisé ou avec préfixe verbal)."""
    t_norm = _norm(texte)
    if not t_norm:
        return None
    candidats = [t_norm]
    sans_pref = _PREFIXES_MACRO_RE.sub("", t_norm).strip()
    if sans_pref and sans_pref != t_norm:
        candidats.append(sans_pref)

    for cand in candidats:
        for m in (macros or []):
            if not m.get("actif", True) or not m.get("etapes"):
                continue
            if _norm(m.get("nom", "")) == cand or _norm(m.get("id", "")) == cand:
                return m
            for ph in (m.get("phrases") or []):
                if _norm(ph) == cand:
                    return m
    return None


def tags_requis_pour_macro(macro: dict) -> list[str]:
    """Retourne la liste dédupliquée des tags XML ED utilisés par une macro."""
    tags: list[str] = []
    for et in (macro.get("etapes") or []):
        t = et.get("type")
        if t == "pip":
            for tg in calculer_sequence_pip(et.get("sys", 2), et.get("eng", 2), et.get("wep", 2)):
                if tg not in tags:
                    tags.append(tg)
        elif t == "tag":
            tg = str(et.get("tag") or "").strip()
            if tg and tg not in tags:
                tags.append(tg)
    return tags


def verifier_touches_macro(macro: dict, bm, modifs_secondary: dict | None = None) -> list[str]:
    """Retourne les tags requis par la macro qui n'ont aucune touche clavier configurée dans `bm`."""
    manquants: list[str] = []
    m_sec = modifs_secondary or {}
    for tag in tags_requis_pour_macro(macro):
        if tag in m_sec:
            if not m_sec[tag]:
                manquants.append(tag)
            continue
        entry = bm.bindings.get(tag) if hasattr(bm, "bindings") else None
        if entry is None:
            manquants.append(tag)
            continue
        if not (entry.secondary.est_clavier or entry.primary.est_clavier):
            manquants.append(tag)
    return manquants


def macro_est_critique(macro: dict, tags_critiques: set[str] | None = None) -> bool:
    """Retourne True si au moins une étape de la macro touche une commande critique."""
    crit = set(tags_critiques or set()) | {"ToggleButtonUpInput", "EjectAllCargo", "SilentRunning"}
    return any(tg in crit for tg in tags_requis_pour_macro(macro))


# ==============================================================================
# EXÉCUTION SÉCURISÉE D'UNE MACRO MULTI-ÉTAPES
# ==============================================================================
def executer_macro(
    macro: dict,
    executeur_ed,
    est_annule=None,
    delai_inter_appui_s: float = 0.08,
) -> ResultatMacro:
    """Exécute séquentiellement toutes les étapes d'une macro via EdExecutor (DirectInput natif)."""
    nom = str(macro.get("nom") or macro.get("id") or "Macro")
    etapes = macro.get("etapes") or []
    res = ResultatMacro(executee=False, nom_macro=nom, etapes_total=len(etapes))
    if not etapes:
        res.erreur = "Macro vide."
        return res

    # 1. Vérification du contexte (Vaisseau / VRS / À pied)
    dom = str(macro.get("domaine") or "Vaisseau")
    if hasattr(executeur_ed, "verifier_contexte_domaine"):
        msg_ctx = executeur_ed.verifier_contexte_domaine(dom)
        if msg_ctx:
            res.erreur = msg_ctx
            return res

    # 2. Exécution étape par étape
    for et in etapes:
        if est_annule and est_annule():
            res.annulee = True
            return res

        t = et.get("type")
        if t == "pause":
            duree = max(MIN_PAUSE_MS, min(MAX_PAUSE_MS, int(et.get("ms", 200)))) / 1000.0
            fin = time.perf_counter() + duree
            while time.perf_counter() < fin:
                if est_annule and est_annule():
                    res.annulee = True
                    return res
                time.sleep(min(0.05, max(0.0, fin - time.perf_counter())))
            res.etapes_ok += 1
            res.details.append(f"Pause {int(duree * 1000)} ms")
            continue

        if t == "pip":
            seq = calculer_sequence_pip(et.get("sys", 2), et.get("eng", 2), et.get("wep", 2))
            for idx_s, tag_pip in enumerate(seq):
                if est_annule and est_annule():
                    res.annulee = True
                    return res
                r_tag = executeur_ed.executer_tag_direct(tag_pip)
                if not r_tag.executee:
                    from modules.i18n import tr
                    res.erreur = r_tag.erreur or r_tag.message_vocal or tr(
                        f"Touche clavier manquante pour {tag_pip}",
                        f"Missing keyboard binding for {tag_pip}",
                    )
                    return res
                if idx_s + 1 < len(seq):
                    time.sleep(delai_inter_appui_s)
            res.etapes_ok += 1
            res.details.append(f"PIP {et.get('sys', 2)}-{et.get('eng', 2)}-{et.get('wep', 2)} ({len(seq)} appuis)")
            continue

        if t == "tag":
            tag = str(et.get("tag") or "").strip()
            reps = max(1, min(MAX_REPETITIONS_ETAPE, int(et.get("repetitions", 1))))
            mode_etat = str(et.get("mode_etat") or "").strip().lower()

            # Si anti-toggle demandé : passer par executer_ordre() si connu, sinon anti-toggle générique via executer_tag_direct(etat_cible=...)
            if mode_etat in ("activer", "on", "desactiver", "off") and reps == 1:
                etat_bool = mode_etat in ("activer", "on")
                if tag in TAGS_ANTI_TOGGLE_MACROS and hasattr(executeur_ed, "executer_ordre"):
                    ordre_nom = TAGS_ANTI_TOGGLE_MACROS[tag][0 if etat_bool else 1]
                    r_ord = executeur_ed.executer_ordre(ordre_nom)
                    if r_ord.executee or r_ord.evitee_etat:
                        res.etapes_ok += 1
                        res.details.append(f"{ordre_nom}" + (" (déjà ok)" if r_ord.evitee_etat else ""))
                        continue
                # Anti-toggle direct via Status.json sur les 15 tags à garde-fou du catalogue
                r_tag = executeur_ed.executer_tag_direct(tag, etat_cible=etat_bool)
                if not r_tag.executee and not r_tag.evitee_etat:
                    from modules.i18n import tr
                    res.erreur = r_tag.erreur or r_tag.message_vocal or tr(
                        f"Touche clavier manquante pour {tag}",
                        f"Missing keyboard binding for {tag}",
                    )
                    return res
                # Cas particulier : Elite pas au premier plan (evitee_etat=True)
                msg_low = (r_tag.message_vocal or "").lower()
                if r_tag.evitee_etat and ("premier plan" in msg_low or "foreground" in msg_low):
                    res.erreur = r_tag.message_vocal
                    return res
                res.etapes_ok += 1
                res.details.append(f"{tag}" + (" (déjà ok)" if r_tag.evitee_etat else ""))
                continue

            for idx_r in range(reps):
                if est_annule and est_annule():
                    res.annulee = True
                    return res
                r_tag = executeur_ed.executer_tag_direct(tag)
                if not r_tag.executee:
                    from modules.i18n import tr
                    res.erreur = r_tag.erreur or r_tag.message_vocal or tr(
                        f"Touche clavier manquante pour {tag}",
                        f"Missing keyboard binding for {tag}",
                    )
                    return res
                if idx_r + 1 < reps:
                    time.sleep(delai_inter_appui_s)
            res.etapes_ok += 1
            res.details.append(f"{tag} x{reps}" if reps > 1 else tag)

    res.executee = True
    return res
