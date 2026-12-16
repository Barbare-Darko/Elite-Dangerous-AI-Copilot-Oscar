"""Générateur universel de fiches mémo visuelles Niveau 1 (PNG HD + HTML imprimable A4) — v19.0.

Produit automatiquement depuis les .binds actifs, actions_ed.json et hotas_labels.json :
- 5 fiches PNG haute lisibilité (Vaisseau, VRS, À pied, Général ACS/DSS, Caméra)
- 1 page HTML interactive hors-ligne & imprimable A4 paysage (fiches_memo_ia_elite.html)

Chaque tableau présente les 3 colonnes demandées :
  1. Commande Elite
  2. Contrôle HOTAS (nom personnalisé si défini, sinon nom standard / touche clavier)
  3. Ordre vocal associé (s'il existe dans IA_Elite)
"""

from __future__ import annotations

from datetime import datetime
from html import escape
import os
from pathlib import Path
import sys

_ROOT_MOD = str(Path(__file__).resolve().parent.parent)
if _ROOT_MOD not in sys.path:
    sys.path.insert(0, _ROOT_MOD)

from modules.binds_guide import charger_hotas_labels, construire_fiche_mode
from modules.binds_manager import BindsManager, charger_actions_ed
from modules.config_loader import (
    DATA_ROOT,
    FICHIER_ACTIONS_ED,
    FICHIER_CATALOGUE_ED,
    FICHIER_HOTAS_LABELS,
    PTT_CONFIG,
)
from modules.i18n import est_en, tr

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_OK = True
except Exception:
    PIL_OK = False


MODES_FICHES = [
    ("Vaisseau", "fiche_vaisseau.png", "Vaisseau"),
    ("VRS", "fiche_vrs.png", "VRS"),
    ("A_pied", "fiche_a_pied.png", "À pied"),
    ("General", "fiche_general.png", "Général (ACS/DSS)"),
    ("Camera", "fiche_camera.png", "Caméra"),
]


# ==============================================================================
# UTILITAIRES POLICES & TEXTE PILLOW
# ==============================================================================
def _charger_font(nom_fichier: str, taille: int, fallback: str = "arial.ttf"):
    dossier_fonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for candidat in (nom_fichier, fallback, "segoeui.ttf", "consola.ttf", "arial.ttf"):
        chemin = candidat if os.path.isabs(candidat) else os.path.join(dossier_fonts, candidat)
        if os.path.isfile(chemin):
            try:
                return ImageFont.truetype(chemin, taille)
            except Exception:
                continue
    return ImageFont.load_default()


def _tronquer_largeur_px(draw: "ImageDraw.ImageDraw", texte: str, font, max_px: int) -> str:
    """Tronque proprement un texte avec '…' pour qu'il tienne exactement dans max_px pixels."""
    s = str(texte or "").strip()
    if not s:
        return ""
    try:
        if draw.textlength(s, font=font) <= max_px:
            return s
        lo, hi = 1, len(s)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if draw.textlength(s[:mid].rstrip() + "…", font=font) <= max_px:
                lo = mid
            else:
                hi = mid - 1
        return s[:max(1, lo)].rstrip() + "…"
    except Exception:
        return s[:max(4, max_px // 8)]


def _decouper_lignes_px(
    draw,
    texte: str,
    font,
    max_px: int,
    max_lignes: int = 2,
    sep_prioritaire: str | None = None,
) -> list[str]:
    """Découpe un texte en 1 à max_lignes lignes tenant dans max_px (coupure propre sur sep_prioritaire ou mots)."""
    s = str(texte or "").strip()
    if not s:
        return [""]
    try:
        if draw.textlength(s, font=font) <= max_px:
            return [s]
    except Exception:
        return [s]

    if max_lignes <= 1:
        return [_tronquer_largeur_px(draw, s, font, max_px)]

    # 1. Coupure naturelle privilégiée (ex. ' + ' pour combo SHIFT, ' / ' pour couple vocal ON/OFF)
    if sep_prioritaire and sep_prioritaire in s:
        morceaux = s.split(sep_prioritaire)
        # Chercher le meilleur point de coupure équilibré pour 2 lignes
        meilleur = None
        for idx in range(len(morceaux) - 1, 0, -1):
            l1 = sep_prioritaire.join(morceaux[:idx]).rstrip() + sep_prioritaire.rstrip()
            l2 = sep_prioritaire.join(morceaux[idx:]).lstrip()
            try:
                w1 = draw.textlength(l1, font=font)
            except Exception:
                w1 = max_px + 1
            if w1 <= max_px:
                meilleur = (l1, l2)
                break
        if meilleur is not None:
            l1, l2 = meilleur
            return [l1, _tronquer_largeur_px(draw, l2, font, max_px)]

    # 2. Retour à la ligne par mots (greedy)
    mots = s.split(" ")
    lignes: list[str] = []
    courante = ""
    for i, mot in enumerate(mots):
        candidat = f"{courante} {mot}".strip() if courante else mot
        try:
            w_cand = draw.textlength(candidat, font=font)
        except Exception:
            w_cand = max_px + 1
        if w_cand <= max_px or not courante:
            courante = candidat
        else:
            lignes.append(_tronquer_largeur_px(draw, courante, font, max_px))
            reste = " ".join(mots[i:])
            if len(lignes) >= max_lignes - 1:
                lignes.append(_tronquer_largeur_px(draw, reste, font, max_px))
                courante = ""
                break
            courante = mot
    if courante:
        lignes.append(_tronquer_largeur_px(draw, courante, font, max_px))
    return lignes[:max_lignes] or [_tronquer_largeur_px(draw, s, font, max_px)]


def _controle_affiche(entree: dict) -> tuple[str, tuple[int, int, int]]:
    """Retourne (texte_controle, couleur_rgb) selon le code couleur cockpit IA_Elite."""
    hotas = str(entree.get("hotas", "") or "").strip()
    clav = str(entree.get("clavier", "") or "").strip()

    if hotas:
        txt = hotas
    elif clav:
        txt = f"Clavier : {clav}"
    else:
        txt = "— (Voix seule)"

    if entree.get("special") == "COM_IA":
        return txt, (255, 85, 85)        # Rouge vif COM IA
    if entree.get("critique"):
        return txt, (255, 110, 110)      # Rouge alerte Critique
    if entree.get("a_modifier"):
        return txt, (255, 200, 87)       # Ambre SHIFT / Modificateur
    if hotas:
        return txt, (126, 200, 255)      # Bleu clair Direct HOTAS
    if clav:
        return txt, (195, 206, 220)      # Gris clair Clavier
    return txt, (120, 132, 150)          # Discret Voix seule


def _classe_css_controle(entree: dict) -> str:
    if entree.get("special") == "COM_IA":
        return "ctrl-com"
    if entree.get("critique"):
        return "ctrl-crit"
    if entree.get("a_modifier"):
        return "ctrl-shift"
    if entree.get("hotas"):
        return "ctrl-direct"
    if entree.get("clavier"):
        return "ctrl-clav"
    return "ctrl-none"


# ==============================================================================
# 1. GÉNÉRATEUR PNG HAUTE NETTETÉ (PILLOW — 1920 PX LARGE, 2 COLONNES DE CARTES)
# ==============================================================================
def generer_png_fiche(fiche: dict, chemin_sortie: Path, info_profil: str = "") -> Path | None:
    """Rend une fiche mémo PNG HD (3 colonnes : Commande Elite | Contrôle HOTAS | Ordre vocal)."""
    if not PIL_OK:
        return None

    categories = fiche.get("categories") or []
    titre = str(fiche.get("titre") or fiche.get("domaine") or "Fiche Mémo")

    # Géométrie calibrée 1920 px (lisible plein écran, tablette et impression A4 paysage)
    W = 1920
    PAD_EXT = 36
    GAP_COL = 28
    COL_W = (W - 2 * PAD_EXT - GAP_COL) // 2  # ~910 px par colonne de cartes
    HDR_H = 104
    FOOT_H = 44
    CAT_HDR_H = 38
    TH_H = 28
    ROW_H_1 = 30
    ROW_H_2 = 48
    LINE_STEP = 19
    CARD_GAP = 20

    # Largeurs internes des 3 colonnes dans chaque carte (total = COL_W - 24 = ~886 px)
    c1_x = 12
    c1_w = 264   # Commande Elite
    c2_x = c1_x + c1_w + 10
    c2_w = 284   # Contrôle HOTAS (large + 2 lignes propres sur ' + ')
    c3_x = c2_x + c2_w + 10
    c3_w = COL_W - c3_x - 10  # Ordre vocal (~330 px + 2 lignes propres sur ' / ')

    f_titre = _charger_font("segoeuib.ttf", 30)
    f_sub = _charger_font("segoeui.ttf", 15)
    f_leg = _charger_font("segoeuib.ttf", 15)
    f_cat = _charger_font("segoeuib.ttf", 17)
    f_th = _charger_font("segoeuib.ttf", 13)
    f_cell = _charger_font("segoeui.ttf", 15)
    f_cell_b = _charger_font("segoeuib.ttf", 15)
    f_foot = _charger_font("segoeui.ttf", 13)

    # Palette sombre Elite Dangerous
    BG = (13, 16, 23)
    HEADER_BG = (21, 27, 38)
    CARD_BG = (22, 27, 38)
    ROW_ALT = (18, 22, 31)
    BORDER = (43, 50, 64)
    ACCENT = (255, 113, 0)
    TEXT = (234, 236, 239)
    MUTED = (148, 160, 178)
    VOICE_OK = (76, 224, 138)
    VOICE_CRIT = (255, 110, 110)

    # Si très peu de catégories dont une très longue (ex: VRS), découper la grande en 2 pour équilibrer les 2 colonnes
    cats_equilibrees: list[dict] = []
    if len(categories) <= 2:
        for cat in categories:
            ents = cat.get("entrees") or []
            if len(ents) > 12:
                moitie = (len(ents) + 1) // 2
                cats_equilibrees.append({"nom": f"{cat['nom']} (1/2)", "entrees": ents[:moitie]})
                cats_equilibrees.append({"nom": f"{cat['nom']} (2/2)", "entrees": ents[moitie:]})
            else:
                cats_equilibrees.append(cat)
    else:
        cats_equilibrees = list(categories)

    # Pré-calcul des découpages 1 ou 2 lignes et de la hauteur exacte de chaque carte
    draw_mesure = ImageDraw.Draw(Image.new("RGB", (10, 10), BG))
    cartes_preparees: list[dict] = []
    for cat in cats_equilibrees:
        lignes_prep: list[dict] = []
        h_rows = 0
        for ent in (cat.get("entrees") or []):
            nom_cmd = str(ent.get("nom_fr", ""))
            if ent.get("critique"):
                nom_cmd = f"[!] {nom_cmd}"
            txt_ctrl, col_ctrl = _controle_affiche(ent)
            ordre_v = str(ent.get("ordre_vocal", "") or "").strip() or "—"
            col_voix = VOICE_CRIT if (ent.get("critique") and ordre_v != "—") else (
                (255, 160, 120) if ent.get("special") == "COM_IA" else (VOICE_OK if ordre_v != "—" else (105, 115, 130))
            )

            l1 = _decouper_lignes_px(draw_mesure, nom_cmd, f_cell, c1_w - 6, max_lignes=2)
            l2 = _decouper_lignes_px(draw_mesure, txt_ctrl, f_cell_b, c2_w - 6, max_lignes=2, sep_prioritaire=" + ")
            l3 = _decouper_lignes_px(draw_mesure, ordre_v, f_cell, c3_w - 4, max_lignes=2, sep_prioritaire=" / ")
            nb_l = max(len(l1), len(l2), len(l3))
            rh = ROW_H_2 if nb_l >= 2 else ROW_H_1
            h_rows += rh
            lignes_prep.append({
                "l1": l1,
                "l2": l2,
                "l3": l3,
                "col_cmd": (255, 130, 130) if ent.get("critique") else TEXT,
                "col_ctrl": col_ctrl,
                "col_voix": col_voix,
                "h": rh,
            })
        h_card = CAT_HDR_H + TH_H + max(ROW_H_1, h_rows) + 10
        cartes_preparees.append({"nom": cat.get("nom", ""), "lignes": lignes_prep, "h_card": h_card})

    # Répartition équilibrée des cartes entre colonne gauche et colonne droite (greedy par hauteur réelle)
    col_gauche: list[dict] = []
    col_droite: list[dict] = []
    h_g = 0
    h_d = 0
    for cp in cartes_preparees:
        if h_g <= h_d:
            col_gauche.append(cp)
            h_g += cp["h_card"] + CARD_GAP
        else:
            col_droite.append(cp)
            h_d += cp["h_card"] + CARD_GAP

    if not categories:
        h_body = 160
    else:
        h_body = max(h_g, h_d)

    H = max(560, HDR_H + 24 + h_body + FOOT_H + 16)

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # En-tête
    mods_mode = fiche.get("modificateurs") or []
    draw.rectangle([0, 0, W, HDR_H], fill=HEADER_BG)
    draw.rectangle([0, HDR_H, W, HDR_H + 3], fill=ACCENT)
    draw.text((PAD_EXT, 14), f"IA_ELITE — FICHE MÉMO : {titre.upper()}", font=f_titre, fill=ACCENT)
    sous = f"Profil actif : {info_profil}  •  Générée le {datetime.now().strftime('%d/%m/%Y à %H:%M')}" if info_profil else f"Générée le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
    draw.text((PAD_EXT, 54), sous, font=f_sub, fill=MUTED)
    if mods_mode:
        txt_shift = "Touche(s) SHIFT / Modificateur dans ce mode :  " + "  |  ".join(mods_mode[:3])
        draw.text((PAD_EXT, 77), txt_shift, font=f_leg, fill=(255, 200, 87))

    # Légende colorée alignée à droite dans l'en-tête
    legendes = [
        ("■ Direct HOTAS", (126, 200, 255)),
        ("■ SHIFT / Mod", (255, 200, 87)),
        ("■ COM IA / Critique", (255, 90, 90)),
        ("■ Ordre vocal", VOICE_OK),
    ]
    lx = W - PAD_EXT
    for txt_l, col_l in reversed(legendes):
        tw = int(draw.textlength(txt_l, font=f_leg))
        lx -= tw
        draw.text((lx, 42), txt_l, font=f_leg, fill=col_l)
        lx -= 24

    def _dessiner_colonne(liste_cats: list[dict], x0: int):
        y = HDR_H + 24
        for cp in liste_cats:
            h_card = cp["h_card"]
            # Fond & cadre carte
            draw.rounded_rectangle([x0, y, x0 + COL_W, y + h_card], radius=8, fill=CARD_BG, outline=BORDER, width=1)
            # Bandeau titre catégorie
            draw.rounded_rectangle([x0 + 1, y + 1, x0 + COL_W - 1, y + CAT_HDR_H], radius=7, fill=(28, 35, 50))
            draw.rectangle([x0 + 1, y + CAT_HDR_H - 8, x0 + COL_W - 1, y + CAT_HDR_H], fill=(28, 35, 50))
            draw.rectangle([x0 + 1, y + 1, x0 + 5, y + CAT_HDR_H], fill=ACCENT)
            draw.text((x0 + 16, y + 8), str(cp.get("nom", "")).upper(), font=f_cat, fill=ACCENT)

            # En-têtes des 3 colonnes
            y_th = y + CAT_HDR_H
            draw.rectangle([x0 + 1, y_th, x0 + COL_W - 1, y_th + TH_H], fill=(17, 22, 32))
            draw.text((x0 + c1_x, y_th + 6), tr("COMMANDE ELITE", "ELITE CONTROL"), font=f_th, fill=MUTED)
            draw.text((x0 + c2_x, y_th + 6), tr("CONTRÔLE HOTAS", "HOTAS / KEY"), font=f_th, fill=MUTED)
            draw.text((x0 + c3_x, y_th + 6), tr("ORDRE VOCAL", "VOICE COMMAND"), font=f_th, fill=MUTED)
            draw.line([x0 + 1, y_th + TH_H, x0 + COL_W - 1, y_th + TH_H], fill=BORDER, width=1)

            # Lignes d'entrées (hauteur dynamique 1 ou 2 lignes)
            y_row = y_th + TH_H + 2
            for idx_r, row in enumerate(cp["lignes"]):
                rh = row["h"]
                if idx_r % 2 == 1:
                    draw.rectangle([x0 + 2, y_row, x0 + COL_W - 2, y_row + rh], fill=ROW_ALT)

                for li, txt_l in enumerate(row["l1"]):
                    draw.text((x0 + c1_x, y_row + 5 + li * LINE_STEP), txt_l, font=f_cell, fill=row["col_cmd"])
                for li, txt_l in enumerate(row["l2"]):
                    draw.text((x0 + c2_x, y_row + 5 + li * LINE_STEP), txt_l, font=f_cell_b, fill=row["col_ctrl"])
                for li, txt_l in enumerate(row["l3"]):
                    draw.text((x0 + c3_x, y_row + 5 + li * LINE_STEP), txt_l, font=f_cell, fill=row["col_voix"])
                y_row += rh

            y += h_card + CARD_GAP

    if not categories:
        draw.text((PAD_EXT, HDR_H + 50), "Aucune commande configurée dans ce mode.", font=f_cat, fill=MUTED)
    else:
        _dessiner_colonne(col_gauche, PAD_EXT)
        _dessiner_colonne(col_droite, PAD_EXT + COL_W + GAP_COL)

    # Pied de page
    draw.line([PAD_EXT, H - FOOT_H, W - PAD_EXT, H - FOOT_H], fill=BORDER, width=1)
    draw.text(
        (PAD_EXT, H - FOOT_H + 12),
        "IA_Elite — Copilote IA Vocal pour Elite Dangerous  •  [!] = Commande critique (ordre explicite requis)",
        font=f_foot, fill=MUTED,
    )

    chemin_sortie.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(chemin_sortie), format="PNG", optimize=True)
    return chemin_sortie


# ==============================================================================
# 2. GÉNÉRATEUR HTML INTERACTIF HORS-LIGNE & IMPRIMABLE A4 PAYSAGE
# ==============================================================================
def generer_html_fiches(
    fiches: list[dict],
    pngs_par_mode: dict[str, str],
    chemin_html: Path,
    info_profil: str = "",
) -> Path:
    """Génère une page HTML autonome (onglets, recherche live, liens PNG, impression A4 paysage)."""
    horo = datetime.now().strftime("%d/%m/%Y à %H:%M")

    boutons_onglets = []
    sections_html = []

    for idx, fiche in enumerate(fiches):
        dom = fiche["domaine"]
        titre = fiche["titre"]
        active_cls = " active" if idx == 0 else ""
        nom_onglet = next((lbl for d, _fn, lbl in MODES_FICHES if d == dom), dom)
        nb_entrees = sum(len(c.get("entrees") or []) for c in fiche.get("categories") or [])
        boutons_onglets.append(
            f'<button class="tab-btn{active_cls}" data-mode="{escape(dom)}">'
            f'{escape(nom_onglet)} <span class="badge">{nb_entrees}</span></button>'
        )

        # Cartes catégories de cette fiche
        cartes = []
        for cat in fiche.get("categories") or []:
            lignes_tr = []
            for ent in cat.get("entrees") or []:
                nom_cmd = escape(str(ent.get("nom_fr", "")))
                if ent.get("critique"):
                    nom_cmd = f'<span class="tag-crit">🔒</span> {nom_cmd}'
                hotas = str(ent.get("hotas", "") or "").strip()
                clav = str(ent.get("clavier", "") or "").strip()
                txt_ctrl = hotas if hotas else (f"Clavier : {clav}" if clav else "— (Voix seule)")
                cls_ctrl = _classe_css_controle(ent)
                ordre_v = str(ent.get("ordre_vocal", "") or "").strip()
                cls_voix = "voix-crit" if (ent.get("critique") and ordre_v) else ("voix-ok" if ordre_v else "voix-vide")
                txt_voix = escape(ordre_v) if ordre_v else "—"
                lignes_tr.append(
                    f'<tr class="cmd-row">'
                    f'<td class="col-cmd">{nom_cmd}</td>'
                    f'<td class="col-ctrl {cls_ctrl}">{escape(txt_ctrl)}</td>'
                    f'<td class="col-voix {cls_voix}">{txt_voix}</td>'
                    f'</tr>'
                )
            cartes.append(
                f'<div class="card">'
                f'<div class="card-title">{escape(str(cat.get("nom", "")))}</div>'
                f'<table><thead><tr><th>{tr("Commande Elite", "Elite Control")}</th><th>{tr("Contrôle HOTAS", "HOTAS / Key")}</th><th>{tr("Ordre vocal", "Voice Command")}</th></tr></thead>'
                f'<tbody>{"".join(lignes_tr)}</tbody></table>'
                f'</div>'
            )

        png_nom = pngs_par_mode.get(dom, "")
        lien_png = f'<a class="png-link no-print" href="{escape(png_nom)}" target="_blank">🖼️ Ouvrir l\'image PNG ({escape(png_nom)})</a>' if png_nom else ""
        mods_mode = fiche.get("modificateurs") or []
        badge_shift = (
            f'<div class="shift-banner">Touche(s) SHIFT / Modificateur : <strong>{escape("  |  ".join(mods_mode[:3]))}</strong></div>'
            if mods_mode else ""
        )

        sections_html.append(
            f'<section class="mode-section{active_cls}" id="sec-{escape(dom)}" data-mode="{escape(dom)}">'
            f'<div class="section-head"><div><h2>{escape(titre)}</h2>{badge_shift}</div>{lien_png}</div>'
            f'<div class="grid-cards">{"".join(cartes) if cartes else "<p class=empty>Aucune commande configurée dans ce mode.</p>"}</div>'
            f'</section>'
        )

    boutons_onglets.append(
        '<button class="tab-btn" data-mode="TOUS">Toutes les fiches</button>'
    )

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tr("IA_Elite — Fiches Mémo Commandes &amp; HOTAS", "IA_Elite — Controls &amp; HOTAS Cheat Sheets")}</title>
<style>
  :root {{
    --bg: #0D1017; --card: #161B26; --card-alt: #12161F; --border: #2B3240;
    --accent: #FF7100; --text: #EAECEF; --muted: #94A0B2;
    --blue: #7EC8FF; --amber: #FFC857; --red: #FF5A5A; --green: #4CE08A;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: "Segoe UI", system-ui, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.35;
  }}
  header {{
    background: #151B26; border-bottom: 3px solid var(--accent);
    padding: 16px 26px; display: flex; flex-wrap: wrap; align-items: center;
    justify-content: space-between; gap: 14px;
  }}
  header h1 {{ margin: 0; font-size: 21px; color: var(--accent); letter-spacing: 0.4px; }}
  header .meta {{ font-size: 12px; color: var(--muted); margin-top: 3px; }}
  .legend {{ display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; font-weight: 600; }}
  .toolbar {{
    padding: 12px 26px; background: #10141D; border-bottom: 1px solid var(--border);
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .tabs {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .tab-btn {{
    background: #1C2332; color: var(--muted); border: 1px solid var(--border);
    padding: 7px 14px; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 13px;
  }}
  .tab-btn:hover {{ color: var(--text); border-color: var(--accent); }}
  .tab-btn.active {{ background: var(--accent); color: #0D1015; border-color: var(--accent); }}
  .tab-btn .badge {{
    display: inline-block; background: rgba(0,0,0,0.22); padding: 1px 6px;
    border-radius: 10px; font-size: 11px; margin-left: 4px;
  }}
  .actions-right {{ display: flex; align-items: center; gap: 10px; }}
  #search {{
    background: #0B0E14; color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 7px 12px; width: 250px; font-size: 13px;
  }}
  #search:focus {{ outline: none; border-color: var(--accent); }}
  .print-btn {{
    background: var(--accent); color: #0D1015; border: none; border-radius: 6px;
    padding: 8px 14px; font-weight: 700; font-size: 13px; cursor: pointer;
  }}
  main {{ padding: 18px 26px 32px; max-width: 1760px; margin: 0 auto; }}
  .mode-section {{ display: none; }}
  .mode-section.active {{ display: block; }}
  .section-head {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    margin: 4px 0 14px; border-bottom: 1px solid var(--border); padding-bottom: 8px;
  }}
  .section-head h2 {{ margin: 0; font-size: 19px; color: var(--accent); }}
  .shift-banner {{ margin-top: 4px; font-size: 12px; color: var(--amber); }}
  .png-link {{
    color: var(--blue); text-decoration: none; font-size: 13px; font-weight: 600;
    background: #1A2334; border: 1px solid var(--border); padding: 5px 11px; border-radius: 6px;
  }}
  .png-link:hover {{ border-color: var(--blue); }}
  .grid-cards {{
    column-count: 2; column-gap: 20px;
  }}
  @media (max-width: 1180px) {{ .grid-cards {{ column-count: 1; }} }}
  .card {{
    break-inside: avoid; background: var(--card); border: 1px solid var(--border);
    border-radius: 8px; margin-bottom: 18px; overflow: hidden;
  }}
  .card-title {{
    background: #1C2332; color: var(--accent); font-weight: 700; font-size: 13px;
    text-transform: uppercase; letter-spacing: 0.6px; padding: 8px 12px;
    border-left: 4px solid var(--accent);
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  thead th {{
    text-align: left; font-size: 11px; text-transform: uppercase; letter-spacing: 0.4px;
    color: var(--muted); background: #111620; padding: 6px 10px; border-bottom: 1px solid var(--border);
  }}
  tbody td {{ padding: 6px 10px; border-bottom: 1px solid rgba(255,255,255,0.04); vertical-align: top; }}
  tbody tr:nth-child(even) {{ background: var(--card-alt); }}
  .col-cmd {{ width: 35%; color: var(--text); }}
  .col-ctrl {{ width: 33%; font-weight: 700; }}
  .col-voix {{ width: 32%; }}
  .ctrl-direct {{ color: var(--blue); }}
  .ctrl-shift {{ color: var(--amber); }}
  .ctrl-com, .ctrl-crit {{ color: var(--red); }}
  .ctrl-clav {{ color: #C3CEDC; }}
  .ctrl-none {{ color: #6E7A8D; font-weight: 400; }}
  .voix-ok {{ color: var(--green); }}
  .voix-crit {{ color: var(--red); font-weight: 600; }}
  .voix-vide {{ color: #5C677A; }}
  .empty {{ color: var(--muted); font-style: italic; }}
  .hidden-row {{ display: none !important; }}

  /* Impression A4 paysage propre & économe en encre */
  @page {{ size: A4 landscape; margin: 10mm; }}
  @media print {{
    body {{ background: #FFFFFF; color: #111111; font-size: 10px; }}
    .no-print, .toolbar {{ display: none !important; }}
    header {{ background: #FFFFFF; border-bottom: 2px solid #D95B00; padding: 6px 0 8px; }}
    header h1 {{ color: #D95B00; font-size: 16px; }}
    header .meta {{ color: #555555; }}
    main {{ padding: 8px 0 0; max-width: none; }}
    .mode-section {{ display: block !important; page-break-after: always; }}
    .mode-section:last-child {{ page-break-after: auto; }}
    .section-head h2 {{ color: #D95B00; font-size: 14px; }}
    .grid-cards {{ column-count: auto; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; align-items: start; }}
    .shift-banner {{ color: #B45309; font-size: 10px; }}
    .card {{ background: #FFFFFF; border: 1px solid #CCCCCC; margin-bottom: 0; page-break-inside: avoid; }}
    .card-title {{ background: #F4F5F7; color: #D95B00; font-size: 11px; padding: 5px 8px; border-left: 3px solid #D95B00; }}
    table {{ font-size: 10px; }}
    thead th {{ background: #FAFAFA; color: #444444; padding: 4px 6px; border-bottom: 1px solid #CCCCCC; }}
    tbody td {{ padding: 3px 6px; border-bottom: 1px solid #EEEEEE; }}
    tbody tr:nth-child(even) {{ background: #F9FAFB; }}
    .col-cmd {{ color: #111111; }}
    .ctrl-direct {{ color: #0B5CAD; }}
    .ctrl-shift {{ color: #B45309; }}
    .ctrl-com, .ctrl-crit {{ color: #B91C1C; }}
    .ctrl-clav {{ color: #374151; }}
    .ctrl-none {{ color: #777777; }}
    .voix-ok {{ color: #047857; }}
    .voix-crit {{ color: #B91C1C; }}
    .voix-vide {{ color: #999999; }}
  }}
</style>
</head>
<body>
<header>
  <div>
    <h1>{tr("IA_ELITE — Fiches Mémo Commandes &amp; HOTAS", "IA_ELITE — Controls &amp; HOTAS Cheat Sheets")}</h1>
    <div class="meta">Profil actif : {escape(info_profil or 'Elite Dangerous')} &nbsp;•&nbsp; Générées le {escape(horo)}</div>
  </div>
  <div class="legend">
    <span style="color:var(--blue)">■ Direct HOTAS</span>
    <span style="color:var(--amber)">■ SHIFT / Mod</span>
    <span style="color:var(--red)">■ COM IA / Critique</span>
    <span style="color:var(--green)">■ Ordre vocal</span>
  </div>
</header>

<div class="toolbar no-print">
  <div class="tabs">{"".join(boutons_onglets)}</div>
  <div class="actions-right">
    <input id="search" type="search" placeholder="Filtrer commande, bouton ou ordre...">
    <button id="btn-print" class="print-btn">🖨️ Imprimer / PDF (A4)</button>
  </div>
</div>

<main>
{"".join(sections_html)}
</main>

<script>
function afficherMode(mode) {{
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.mode === mode));
  document.querySelectorAll('.mode-section').forEach(s => {{
    if (mode === 'TOUS') s.classList.add('active');
    else s.classList.toggle('active', s.dataset.mode === mode);
  }});
}}
function filtrerLignes() {{
  const q = (document.getElementById('search').value || '').toLowerCase().trim();
  document.querySelectorAll('.cmd-row').forEach(tr => {{
    const txt = (tr.textContent || '').toLowerCase();
    tr.classList.toggle('hidden-row', q.length > 0 && !txt.includes(q));
  }});
}}
document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => afficherMode(btn.dataset.mode || 'TOUS'));
}});
const inpSearch = document.getElementById('search');
if (inpSearch) inpSearch.addEventListener('input', filtrerLignes);
const btnPrint = document.getElementById('btn-print');
if (btnPrint) btnPrint.addEventListener('click', () => window.print());
</script>
</body>
</html>
"""
    chemin_html.parent.mkdir(parents=True, exist_ok=True)
    chemin_html.write_text(html, encoding="utf-8")
    return chemin_html


# ==============================================================================
# 3. POINT D'ENTRÉE PRINCIPAL : GÉNÉRER TOUTES LES FICHES (5 PNG + 1 HTML)
# ==============================================================================
def generer_toutes_les_fiches(
    dossier_sortie: Path | None = None,
    binds_manager: BindsManager | None = None,
    actions: list[dict] | None = None,
    labels: dict | None = None,
    ptt_config: dict | None = None,
) -> dict:
    """Génère les 5 fiches mémo PNG + la page HTML imprimable dans `dossier_sortie`.

    Retourne :
        {
            "dossier": Path,
            "html": Path,
            "pngs": dict[str, Path],
            "nb_entrees": int,
            "pil_ok": bool,
        }
    """
    dossier = Path(dossier_sortie) if dossier_sortie else (DATA_ROOT / "fiches_binds")
    dossier.mkdir(parents=True, exist_ok=True)

    bm = binds_manager or BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
    acts = actions if actions is not None else charger_actions_ed(FICHIER_ACTIONS_ED)
    lbls = labels if labels is not None else charger_hotas_labels(FICHIER_HOTAS_LABELS)
    ptt = ptt_config if ptt_config is not None else PTT_CONFIG

    presets = bm.resume_presets_actifs()
    info_profil = ", ".join(p["nom_fichier"] for p in presets) if presets else "Profil Elite Dangerous"

    fiches: list[dict] = []
    pngs_crees: dict[str, Path] = {}
    pngs_noms: dict[str, str] = {}
    nb_total_entrees = 0

    for mode_code, nom_png, _lbl in MODES_FICHES:
        fiche = construire_fiche_mode(
            domaine=mode_code,
            binds_manager=bm,
            actions=acts,
            labels=lbls,
            ptt_config=ptt,
            inclure_clavier_secondaire=False,
            exclure_camera=(mode_code != "Camera"),
            inclure_voix_sans_hotas=True,
        )
        fiches.append(fiche)
        nb_total_entrees += sum(len(c.get("entrees") or []) for c in fiche.get("categories") or [])

        if PIL_OK:
            p_png = generer_png_fiche(fiche, dossier / nom_png, info_profil=info_profil)
            if p_png:
                pngs_crees[mode_code] = p_png
                pngs_noms[mode_code] = nom_png

    p_html = generer_html_fiches(
        fiches, pngs_noms, dossier / "fiches_memo_ia_elite.html", info_profil=info_profil
    )

    return {
        "dossier": dossier,
        "html": p_html,
        "pngs": pngs_crees,
        "nb_entrees": nb_total_entrees,
        "pil_ok": PIL_OK,
    }


if __name__ == "__main__":
    res = generer_toutes_les_fiches()
    print(f"[Fiches Mémo] {len(res['pngs'])} PNG + HTML générés dans {res['dossier']} ({res['nb_entrees']} entrées).")
