"""Panneau d'édition visuelle des Macros Vocales (v20.0 Lot 5) — intégré comme 6e onglet de l'Atelier."""

import copy
import tkinter as tk
import unicodedata
from tkinter import ttk

from modules.binds_manager import InputSlot, formater_slot_clavier_fr
from modules.gui_helpers import activer_barre_titre_sombre
from modules.gui_popups import PALETTE, _bouton, dialogue_choix_sombre
from modules.i18n import est_en, libelle_domaine, nom_commande_ed, tr
from modules.macros_ed import (
    MAX_ETAPES_MACRO,
    MAX_PAUSE_MS,
    MAX_REPETITIONS_ETAPE,
    MIN_PAUSE_MS,
    charger_macros,
    macro_est_critique,
    restaurer_macros_defaut,
    sauvegarder_macros,
    valider_et_normaliser_macro,
    verifier_touches_macro,
)


_NOMS_TAGS_UI_SUPP = {
    "UI_Up": "Navigation UI — Haut",
    "UI_Down": "Navigation UI — Bas",
    "UI_Left": "Navigation UI — Gauche",
    "UI_Right": "Navigation UI — Droite",
    "UI_Select": "Navigation UI — Valider",
    "UI_Back": "Navigation UI — Retour",
    "CycleNextPanel": "Onglet panneau suivant",
    "CyclePreviousPanel": "Onglet panneau précédent",
}

_NOMS_TAGS_UI_SUPP_EN = {
    "UI_Up": "UI Navigation — Up",
    "UI_Down": "UI Navigation — Down",
    "UI_Left": "UI Navigation — Left",
    "UI_Right": "UI Navigation — Right",
    "UI_Select": "UI Navigation — Select",
    "UI_Back": "UI Navigation — Back",
    "CycleNextPanel": "Next Panel Tab",
    "CyclePreviousPanel": "Previous Panel Tab",
}

# Libellés explicites (switch, forcer ON, forcer OFF) pour les 15 commandes à garde-fou Status.json
_LIBELLES_ETAT_TOGGLE: dict[str, tuple[str, str, str]] = {
    "PlayerHUDModeToggle": ("Switch Combat / Analyse", "Mode Analyse", "Mode Combat"),
    "PlayerHUDModeToggle_Buggy": ("Switch Combat / Analyse", "Mode Analyse", "Mode Combat"),
    "LandingGearToggle": ("Switch train d'atterrissage", "Sortir le train", "Rentrer le train"),
    "DeployHardpointToggle": ("Switch armes", "Déployer les armes", "Rentrer les armes"),
    "ShipSpotLightToggle": ("Switch phares", "Allumer les phares", "Éteindre les phares"),
    "HeadlightsBuggyButton": ("Switch phares VRS", "Allumer les phares", "Éteindre les phares"),
    "NightVisionToggle": ("Switch vision nocturne", "Activer vision nocturne", "Désactiver vision nocturne"),
    "ToggleCargoScoop": ("Switch écope de soute", "Ouvrir l'écope", "Fermer l'écope"),
    "ToggleCargoScoop_Buggy": ("Switch écope VRS", "Ouvrir l'écope", "Fermer l'écope"),
    "ToggleButtonUpInput": ("Switch mode furtif", "Activer mode furtif", "Désactiver mode furtif"),
    "ToggleFlightAssist": ("Switch assistance vol", "Activer assistance vol", "Désactiver assistance vol"),
    "ToggleDriveAssist": ("Switch direction assistée", "Activer direction assistée", "Désactiver direction assistée"),
    "AutoBreakBuggyButton": ("Switch frein VRS", "Serrer le frein", "Relâcher le frein"),
    "ToggleBuggyTurretButton": ("Switch tourelle / cockpit", "Vue tourelle", "Vue cockpit VRS"),
    "HumanoidToggleFlashlightButton": ("Switch lampe torche", "Allumer la lampe", "Éteindre la lampe"),
}

_LIBELLES_ETAT_TOGGLE_EN: dict[str, tuple[str, str, str]] = {
    "PlayerHUDModeToggle": ("Toggle Combat / Analysis", "Analysis Mode", "Combat Mode"),
    "PlayerHUDModeToggle_Buggy": ("Toggle Combat / Analysis", "Analysis Mode", "Combat Mode"),
    "LandingGearToggle": ("Toggle Landing Gear", "Deploy Landing Gear", "Retract Landing Gear"),
    "DeployHardpointToggle": ("Toggle Hardpoints", "Deploy Hardpoints", "Retract Hardpoints"),
    "ShipSpotLightToggle": ("Toggle Ship Lights", "Lights ON", "Lights OFF"),
    "HeadlightsBuggyButton": ("Toggle SRV Headlights", "Headlights ON", "Headlights OFF"),
    "NightVisionToggle": ("Toggle Night Vision", "Night Vision ON", "Night Vision OFF"),
    "ToggleCargoScoop": ("Toggle Cargo Scoop", "Open Cargo Scoop", "Close Cargo Scoop"),
    "ToggleCargoScoop_Buggy": ("Toggle SRV Cargo Scoop", "Open Cargo Scoop", "Close Cargo Scoop"),
    "ToggleButtonUpInput": ("Toggle Silent Running", "Silent Running ON", "Silent Running OFF"),
    "ToggleFlightAssist": ("Toggle Flight Assist", "Flight Assist ON", "Flight Assist OFF"),
    "ToggleDriveAssist": ("Toggle Drive Assist", "Drive Assist ON", "Drive Assist OFF"),
    "AutoBreakBuggyButton": ("Toggle SRV Handbrake", "Engage Handbrake", "Release Handbrake"),
    "ToggleBuggyTurretButton": ("Toggle Turret / Cockpit", "Turret View", "SRV Cockpit View"),
    "HumanoidToggleFlashlightButton": ("Toggle Flashlight", "Flashlight ON", "Flashlight OFF"),
}


def _centrer_dlg(win: tk.Toplevel, parent, w: int, h: int):
    win.update_idletasks()
    try:
        px = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
        py = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
    except Exception:
        px, py = 200, 150
    win.geometry(f"{w}x{h}+{max(20, px)}+{max(20, py)}")


class MacrosEditorFrame(tk.Frame):
    """Onglet visuel ⚡ Macros (liste à gauche, éditeur simple 3 blocs PIP / Commande ED / Pause à droite)."""

    def __init__(self, parent, bm, get_modifs_secondary=None, on_appliquer_secondary=None, on_modifie=None):
        super().__init__(parent, bg=PALETTE["bg"])
        self.bm = bm
        self._get_modifs_secondary = get_modifs_secondary or (lambda: {})
        self._on_appliquer_secondary = on_appliquer_secondary
        self._on_modifie_cb = on_modifie
        self.macros: list[dict] = charger_macros()
        self._idx_sel: int | None = None
        self._loading_form = False
        self._modifie = False

        # Liste triée (nom localisé, tag) pour le sélecteur d'étape Commande ED
        self._catalogue_tags: list[tuple[str, str]] = []
        ui_map = _NOMS_TAGS_UI_SUPP_EN if est_en() else _NOMS_TAGS_UI_SUPP
        for tg, meta in sorted((bm.catalogue or {}).items(), key=lambda x: nom_commande_ed(x[1], x[0]).lower()):
            nom = nom_commande_ed(meta, tg)
            dom = libelle_domaine(str(meta.get("domaine") or ""))
            self._catalogue_tags.append((f"{nom}  [{dom}]", tg))
        for tg, nom_ui in ui_map.items():
            if tg not in (bm.catalogue or {}):
                self._catalogue_tags.append((f"{nom_ui}  [UI]", tg))

        self._construire_ui()
        self._rafraichir_liste_macros(selection=0 if self.macros else None)

    def _nom_lisible_tag(self, tag: str) -> str:
        ui_map = _NOMS_TAGS_UI_SUPP_EN if est_en() else _NOMS_TAGS_UI_SUPP
        if tag in ui_map:
            return ui_map[tag]
        meta = (self.bm.catalogue or {}).get(tag)
        if meta:
            return nom_commande_ed(meta, tag)
        return tag
        meta = (self.bm.catalogue or {}).get(tag, {})
        return str(meta.get("nom_fr") or tag)

    def _construire_ui(self):
        # Bandeau d'explication clair
        top_info = tk.Frame(self, bg="#172230", highlightbackground="#2E5A88", highlightthickness=1)
        top_info.pack(fill="x", padx=6, pady=(6, 6))
        tk.Label(
            top_info,
            text=tr(
                "⚡ Macros vocales : enchaînez des profils PIP, commandes du catalogue ED et pauses. "
                "Oscar les comprend en langage naturel (LLM) ET en voie rapide directe sur phrase courte.",
                "⚡ Voice Macros: chain PIP profiles, Elite commands and pauses. "
                "Oscar understands them in natural language AND via instant short-phrase matching.",
            ),
            bg="#172230", fg="#A9D1FF", font=("Segoe UI", 8, "bold"), anchor="w",
        ).pack(side="left", padx=10, pady=6)

        corps = tk.Frame(self, bg=PALETTE["bg"])
        corps.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        # --- Colonne gauche : liste des macros ---
        col_g = tk.Frame(corps, bg=PALETTE["card"], width=290, highlightbackground=PALETTE["border"], highlightthickness=1)
        col_g.pack(side="left", fill="y", padx=(0, 8))
        col_g.pack_propagate(False)

        tk.Label(col_g, text=tr("Macros configurées", "Configured Macros"), bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(8, 4))

        lb_wrap = tk.Frame(col_g, bg=PALETTE["card"])
        lb_wrap.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        sb = tk.Scrollbar(lb_wrap)
        sb.pack(side="right", fill="y")
        self.lb_macros = tk.Listbox(
            lb_wrap, bg=PALETTE["input"], fg=PALETTE["text"], selectbackground="#243042",
            selectforeground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9), activestyle="none",
            yscrollcommand=sb.set, exportselection=False,
        )
        self.lb_macros.pack(side="left", fill="both", expand=True)
        sb.config(command=self.lb_macros.yview)
        self.lb_macros.bind("<<ListboxSelect>>", self._on_select_macro)

        b_g1 = tk.Frame(col_g, bg=PALETTE["card"])
        b_g1.pack(fill="x", padx=10, pady=(0, 4))
        _bouton(b_g1, tr("+ Nouvelle", "+ New"), self._nouvelle_macro, accent=True).pack(side="left", fill="x", expand=True, padx=(0, 4))
        _bouton(b_g1, tr("Dupliquer", "Duplicate"), self._dupliquer_macro).pack(side="left", fill="x", expand=True)

        b_g2 = tk.Frame(col_g, bg=PALETTE["card"])
        b_g2.pack(fill="x", padx=10, pady=(0, 8))
        _bouton(b_g2, tr("Supprimer", "Delete"), self._supprimer_macro, danger=True).pack(side="left", fill="x", expand=True, padx=(0, 4))
        _bouton(b_g2, tr("↺ Défaut", "↺ Defaults"), self._restaurer_defaut).pack(side="left", fill="x", expand=True)

        # --- Colonne droite : éditeur de la macro sélectionnée ---
        col_d = tk.Frame(corps, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        col_d.pack(side="left", fill="both", expand=True)

        # Ligne 1 : Nom, Domaine, Actif
        r1 = tk.Frame(col_d, bg=PALETTE["card"])
        r1.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(r1, text=tr("Nom :", "Name:"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.var_nom = tk.StringVar()
        self.ent_nom = tk.Entry(
            r1, textvariable=self.var_nom, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9),
        )
        self.ent_nom.pack(side="left", fill="x", expand=True, ipady=3, padx=(0, 10))

        tk.Label(r1, text=tr("Contexte :", "Context:"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.var_dom = tk.StringVar(value="Vaisseau")
        self.cb_dom = ttk.Combobox(
            r1, textvariable=self.var_dom, values=["Vaisseau", "VRS", "A_pied", "General"],
            state="readonly", width=10, style="Dark.TCombobox",
        )
        self.cb_dom.pack(side="left", padx=(0, 10))

        self.var_actif = tk.BooleanVar(value=True)
        self.chk_actif = tk.Checkbutton(
            r1, text=tr("Active", "Enabled"), variable=self.var_actif, bg=PALETTE["card"], fg=PALETTE["success_fg"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        )
        self.chk_actif.pack(side="left")

        # Ligne 2 : Phrases vocales + Réponse vocale
        r2 = tk.Frame(col_d, bg=PALETTE["card"])
        r2.pack(fill="x", padx=12, pady=(4, 4))
        cg = tk.Frame(r2, bg=PALETTE["card"])
        cg.pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Label(cg, text=tr("Phrases vocales (séparées par virgules) :", "Voice phrases (comma-separated):"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.var_phrases = tk.StringVar()
        tk.Entry(
            cg, textvariable=self.var_phrases, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9),
        ).pack(fill="x", ipady=3, pady=(2, 0))

        cd = tk.Frame(r2, bg=PALETTE["card"])
        cd.pack(side="left", fill="x", expand=True)
        tk.Label(cd, text=tr("Confirmation vocale (voie rapide) :", "Spoken confirmation (fast path):"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.var_rep = tk.StringVar()
        tk.Entry(
            cd, textvariable=self.var_rep, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9),
        ).pack(fill="x", ipady=3, pady=(2, 0))

        # Description + Statut touches <Secondary>
        self.lbl_desc = tk.Label(col_d, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w", wraplength=740, justify="left")
        self.lbl_desc.pack(fill="x", padx=12, pady=(2, 2))
        self.lbl_touches = tk.Label(col_d, text="", bg=PALETTE["card"], fg=PALETTE["success_fg"], font=("Segoe UI", 8, "bold"), anchor="w", wraplength=740, justify="left")
        self.lbl_touches.pack(fill="x", padx=12, pady=(0, 6))

        # Séquence d'étapes
        hdr_et = tk.Frame(col_d, bg=PALETTE["card"])
        hdr_et.pack(fill="x", padx=12, pady=(2, 4))
        tk.Label(hdr_et, text=tr("Séquence d'étapes (1 à 15 max) :", "Step Sequence (1 to 15 max):"), bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold")).pack(side="left")
        _bouton(hdr_et, tr("+ Profil PIP", "+ PIP Profile"), self._dlg_ajouter_pip, accent=True).pack(side="right", padx=(4, 0))
        _bouton(hdr_et, tr("+ Commande ED", "+ Elite Command"), self._dlg_ajouter_tag).pack(side="right", padx=(4, 0))
        _bouton(hdr_et, "+ Pause", self._dlg_ajouter_pause).pack(side="right", padx=(4, 0))
        self.btn_completer_macro = _bouton(hdr_et, tr("⚡ Compléter touches", "⚡ Complete Keys"), self._dlg_completer_touches_macro, accent=True)

        et_wrap = tk.Frame(col_d, bg=PALETTE["card"])
        et_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 6))
        sb_e = tk.Scrollbar(et_wrap)
        sb_e.pack(side="right", fill="y")
        self.lb_etapes = tk.Listbox(
            et_wrap, bg=PALETTE["input"], fg=PALETTE["text"], selectbackground="#243042",
            selectforeground=PALETTE["accent"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Consolas", 9), activestyle="none",
            yscrollcommand=sb_e.set, exportselection=False,
        )
        self.lb_etapes.pack(side="left", fill="both", expand=True)
        sb_e.config(command=self.lb_etapes.yview)

        b_et = tk.Frame(col_d, bg=PALETTE["card"])
        b_et.pack(fill="x", padx=12, pady=(0, 10))
        _bouton(b_et, tr("↑ Monter", "↑ Move Up"), lambda: self._deplacer_etape(-1)).pack(side="left", padx=(0, 6))
        _bouton(b_et, tr("↓ Descendre", "↓ Move Down"), lambda: self._deplacer_etape(1)).pack(side="left", padx=(0, 6))
        _bouton(b_et, tr("Retirer l'étape", "Remove Step"), self._retirer_etape, danger=True).pack(side="left")
        self.lbl_statut_save = tk.Label(b_et, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_statut_save.pack(side="right")

        # Liaison temps réel des champs texte vers la macro en mémoire
        for v in (self.var_nom, self.var_dom, self.var_actif, self.var_phrases, self.var_rep):
            v.trace_add("write", self._on_form_modifie)

    # ------------------------------------------------------------------
    # Gestion liste & formulaire
    # ------------------------------------------------------------------
    def _rafraichir_liste_macros(self, selection: int | None = None):
        self.lb_macros.delete(0, "end")
        modifs_sec = self._get_modifs_secondary()
        for idx_m, m in enumerate(self.macros):
            manquants = verifier_touches_macro(m, self.bm, modifs_sec)
            if manquants:
                self.lb_macros.insert("end", f" ⚠  {m.get('nom', m.get('id', '?'))}")
                self.lb_macros.itemconfig(idx_m, fg=PALETTE["danger_fg"], selectforeground=PALETTE["danger_fg"])
            elif m.get("actif", True):
                self.lb_macros.insert("end", f" ✓  {m.get('nom', m.get('id', '?'))}")
                self.lb_macros.itemconfig(idx_m, fg=PALETTE["success_fg"], selectforeground=PALETTE["success_fg"])
            else:
                self.lb_macros.insert("end", f" ○  {m.get('nom', m.get('id', '?'))}")
                self.lb_macros.itemconfig(idx_m, fg=PALETTE["muted"], selectforeground=PALETTE["text"])
        if selection is not None and 0 <= selection < len(self.macros):
            self.lb_macros.selection_clear(0, "end")
            self.lb_macros.selection_set(selection)
            self.lb_macros.see(selection)
            self._charger_macro_dans_form(selection)
        elif not self.macros:
            self._idx_sel = None
            self.lb_etapes.delete(0, "end")

    def _on_select_macro(self, _e=None):
        sel = self.lb_macros.curselection()
        if not sel:
            return
        self._charger_macro_dans_form(int(sel[0]))

    def _charger_macro_dans_form(self, idx: int):
        if not (0 <= idx < len(self.macros)):
            return
        self._loading_form = True
        self._idx_sel = idx
        m = self.macros[idx]
        self.var_nom.set(m.get("nom", ""))
        self.var_dom.set(m.get("domaine", "Vaisseau"))
        self.var_actif.set(bool(m.get("actif", True)))
        self.var_phrases.set(", ".join(m.get("phrases") or []))
        self.var_rep.set(m.get("reponse_vocale", ""))
        self.lbl_desc.config(text=m.get("description", ""))
        self._loading_form = False
        self._rafraichir_etapes_et_touches()

    def _on_form_modifie(self, *_):
        if self._loading_form or self._idx_sel is None or not (0 <= self._idx_sel < len(self.macros)):
            return
        m = self.macros[self._idx_sel]
        m["nom"] = self.var_nom.get().strip() or m.get("id", "Macro")
        m["domaine"] = self.var_dom.get()
        m["actif"] = bool(self.var_actif.get())
        m["phrases"] = [x.strip() for x in self.var_phrases.get().split(",") if x.strip()]
        m["reponse_vocale"] = self.var_rep.get().strip()
        self._marquer_modifie()
        manquants = verifier_touches_macro(m, self.bm, self._get_modifs_secondary())
        self.lb_macros.delete(self._idx_sel)
        if manquants:
            self.lb_macros.insert(self._idx_sel, f" ⚠  {m['nom']}")
            self.lb_macros.itemconfig(self._idx_sel, fg=PALETTE["danger_fg"], selectforeground=PALETTE["danger_fg"])
        elif m["actif"]:
            self.lb_macros.insert(self._idx_sel, f" ✓  {m['nom']}")
            self.lb_macros.itemconfig(self._idx_sel, fg=PALETTE["success_fg"], selectforeground=PALETTE["success_fg"])
        else:
            self.lb_macros.insert(self._idx_sel, f" ○  {m['nom']}")
            self.lb_macros.itemconfig(self._idx_sel, fg=PALETTE["muted"], selectforeground=PALETTE["text"])
        self.lb_macros.selection_set(self._idx_sel)

    def _formater_etape(self, idx: int, et: dict) -> str:
        t = et.get("type")
        if t == "pip":
            return f"{idx:2d}. ⚡ Profil PIP  ->  SYS {et.get('sys', 2)}  /  MOT {et.get('eng', 2)}  /  ARM {et.get('wep', 2)}"
        if t == "pause":
            return f"{idx:2d}. ⏱ Pause  ->  {et.get('ms', 200)} ms"
        if t == "tag":
            tg = str(et.get("tag") or "")
            reps = int(et.get("repetitions", 1))
            me = str(et.get("mode_etat") or "").strip().lower()
            tog_map = _LIBELLES_ETAT_TOGGLE_EN if est_en() else _LIBELLES_ETAT_TOGGLE
            if me in ("on", "activer", "off", "desactiver") and tg in tog_map:
                suf = f" → {tog_map[tg][1 if me in ('on', 'activer') else 2]}"
            elif me:
                suf = f" ({me})"
            else:
                suf = ""
            rep_txt = f"  ×{reps}" if reps > 1 else ""
            return f"{idx:2d}. ⌨ {self._nom_lisible_tag(tg)}{suf}{rep_txt}   [{tg}]"
        return f"{idx:2d}. ?"

    def rafraichir_statut_touches(self):
        self._rafraichir_etapes_et_touches()

    def _rafraichir_etapes_et_touches(self):
        self.lb_etapes.delete(0, "end")
        if self._idx_sel is None or not (0 <= self._idx_sel < len(self.macros)):
            self.lbl_touches.config(text="")
            return
        m = self.macros[self._idx_sel]
        for i, et in enumerate(m.get("etapes") or [], start=1):
            self.lb_etapes.insert("end", self._formater_etape(i, et))
        manquants = verifier_touches_macro(m, self.bm, self._get_modifs_secondary())
        crit_txt = "  •  🔒 Confirmation vocale 2 temps requise (étape critique)" if macro_est_critique(m) else ""
        if not manquants:
            self.chk_actif.config(state="normal", fg=PALETTE["success_fg"])
            self.btn_completer_macro.pack_forget()
            self.lbl_touches.config(
                text=f"✓ Toutes les touches clavier requises sont prêtes{crit_txt}",
                fg=PALETTE["success_fg"],
            )
        else:
            # Empêche l'activation tant qu'il manque des touches clavier
            if self.var_actif.get():
                self._loading_form = True
                self.var_actif.set(False)
                m["actif"] = False
                self._loading_form = False
            self.chk_actif.config(state="disabled", fg=PALETTE["danger_fg"])
            self.btn_completer_macro.config(text=f"⚡ Compléter touches ({len(manquants)})")
            if not self.btn_completer_macro.winfo_ismapped():
                self.btn_completer_macro.pack(side="right", padx=(4, 6))
            noms_m = ", ".join(self._nom_lisible_tag(t) for t in manquants[:4])
            if len(manquants) > 4:
                noms_m += f" (+{len(manquants) - 4})"
            self.lbl_touches.config(
                text=f"⚠ {len(manquants)} touche(s) clavier manquante(s) : {noms_m} — macro désactivée tant que les touches ne sont pas configurées.{crit_txt}",
                fg=PALETTE["danger_fg"],
            )
        # Synchronise la couleur de l'entrée dans la liste de gauche
        if 0 <= self._idx_sel < self.lb_macros.size():
            self.lb_macros.delete(self._idx_sel)
            if manquants:
                self.lb_macros.insert(self._idx_sel, f" ⚠  {m.get('nom', m.get('id', '?'))}")
                self.lb_macros.itemconfig(self._idx_sel, fg=PALETTE["danger_fg"], selectforeground=PALETTE["danger_fg"])
            elif m.get("actif", True):
                self.lb_macros.insert(self._idx_sel, f" ✓  {m.get('nom', m.get('id', '?'))}")
                self.lb_macros.itemconfig(self._idx_sel, fg=PALETTE["success_fg"], selectforeground=PALETTE["success_fg"])
            else:
                self.lb_macros.insert(self._idx_sel, f" ○  {m.get('nom', m.get('id', '?'))}")
                self.lb_macros.itemconfig(self._idx_sel, fg=PALETTE["muted"], selectforeground=PALETTE["text"])
            self.lb_macros.selection_set(self._idx_sel)

    # ------------------------------------------------------------------
    # Actions macros & étapes
    # ------------------------------------------------------------------
    def _nouvelle_macro(self):
        n = len(self.macros) + 1
        nouv = valider_et_normaliser_macro({
            "id": f"macro_{n}",
            "nom": f"Nouvelle macro {n}",
            "description": "Macro personnalisée.",
            "domaine": "Vaisseau",
            "actif": True,
            "phrases": [f"macro {n}"],
            "reponse_vocale": f"Macro {n} exécutée.",
            "etapes": [{"type": "pip", "sys": 2, "eng": 2, "wep": 2}],
        })
        self.macros.append(nouv)
        self._rafraichir_liste_macros(selection=len(self.macros) - 1)
        self._marquer_modifie()

    def _dupliquer_macro(self):
        if self._idx_sel is None:
            return
        copie = copy.deepcopy(self.macros[self._idx_sel])
        copie["id"] = f"{copie.get('id', 'macro')}_copie"
        copie["nom"] = f"{copie.get('nom', 'Macro')} (copie)"
        self.macros.append(valider_et_normaliser_macro(copie))
        self._rafraichir_liste_macros(selection=len(self.macros) - 1)
        self._marquer_modifie()

    def _supprimer_macro(self):
        if self._idx_sel is None or not self.macros:
            return
        nom = self.macros[self._idx_sel].get("nom", "?")
        choix = dialogue_choix_sombre(
            self.winfo_toplevel(),
            titre="Supprimer la macro",
            entete=f"Supprimer « {nom} » ?",
            message="Cette macro sera retirée de votre liste (pensez à cliquer sur Enregistrer & Appliquer).",
            boutons=[("oui", "Supprimer", "danger"), ("non", "Annuler", "normal")],
            couleur_entete=PALETTE["danger_fg"],
            largeur=440,
        )
        if choix != "oui":
            return
        self.macros.pop(self._idx_sel)
        nouv_sel = min(self._idx_sel, len(self.macros) - 1) if self.macros else None
        self._rafraichir_liste_macros(selection=nouv_sel)
        self._marquer_modifie()

    def _restaurer_defaut(self):
        choix = dialogue_choix_sombre(
            self.winfo_toplevel(),
            titre="Restaurer les macros d'usine",
            entete="Réinitialiser toutes les macros ?",
            message="Les 7 macros d'usine (4 profils PIP, Préparation atterrissage, Demande d'appontage, Atterrissage auto) seront restaurées.",
            boutons=[("oui", "Restaurer défaut", "accent"), ("non", "Annuler", "normal")],
            largeur=480,
        )
        if choix != "oui":
            return
        self.macros = restaurer_macros_defaut()
        self._modifie = False
        self._rafraichir_liste_macros(selection=0)
        self.lbl_statut_save.config(text="✓ Macros d'usine restaurées", fg=PALETTE["success_fg"])
        if self._on_modifie_cb:
            self._on_modifie_cb()

    def _ajouter_etape(self, etape: dict):
        if self._idx_sel is None:
            return
        etapes = self.macros[self._idx_sel].setdefault("etapes", [])
        if len(etapes) >= MAX_ETAPES_MACRO:
            dialogue_choix_sombre(
                self.winfo_toplevel(),
                titre="Limite atteinte",
                entete=f"Maximum {MAX_ETAPES_MACRO} étapes par macro",
                message="Pour garder des macros fiables et rapides en vol, le nombre d'étapes est plafonné à 15.",
                boutons=[("ok", "OK", "accent")],
                largeur=440,
            )
            return
        etapes.append(etape)
        self._rafraichir_etapes_et_touches()
        self._marquer_modifie()

    def _deplacer_etape(self, delta: int):
        if self._idx_sel is None:
            return
        sel = self.lb_etapes.curselection()
        if not sel:
            return
        i = int(sel[0])
        etapes = self.macros[self._idx_sel].get("etapes") or []
        j = i + delta
        if not (0 <= j < len(etapes)):
            return
        etapes[i], etapes[j] = etapes[j], etapes[i]
        self._rafraichir_etapes_et_touches()
        self.lb_etapes.selection_set(j)
        self._marquer_modifie()

    def _retirer_etape(self):
        if self._idx_sel is None:
            return
        sel = self.lb_etapes.curselection()
        if not sel:
            return
        i = int(sel[0])
        etapes = self.macros[self._idx_sel].get("etapes") or []
        if 0 <= i < len(etapes):
            etapes.pop(i)
            self._rafraichir_etapes_et_touches()
            self._marquer_modifie()

    def _marquer_modifie(self):
        self._modifie = True
        self.lbl_statut_save.config(text="● Modifications en attente (cliquez sur Enregistrer & Appliquer)", fg=PALETTE["warn_fg"])
        if self._on_modifie_cb:
            self._on_modifie_cb()

    def est_modifie(self) -> bool:
        return bool(self._modifie)

    def enregistrer_sur_disque(self):
        sauvegarder_macros(self.macros)
        self._modifie = False
        self.lbl_statut_save.config(text="✓ Macros enregistrées (actives à chaud !)", fg=PALETTE["success_fg"])

    def recharger_depuis_disque(self):
        self.macros = charger_macros()
        self._modifie = False
        self._rafraichir_liste_macros(selection=0 if self.macros else None)
        self.lbl_statut_save.config(text="", fg=PALETTE["muted"])

    # ------------------------------------------------------------------
    # Mini-dialogues sombres pour les 3 blocs (PIP / Commande ED / Pause)
    # ------------------------------------------------------------------
    def _dlg_completer_touches_macro(self):
        """Propose automatiquement des touches <Secondary> libres uniquement pour les commandes manquantes de cette macro."""
        if self._idx_sel is None:
            return
        m = self.macros[self._idx_sel]
        modifs_sec = dict(self._get_modifs_secondary())
        manquants = verifier_touches_macro(m, self.bm, modifs_sec)
        if not manquants:
            return

        # Calculer les suggestions pour les slots <Secondary> libres vs les slots déjà occupés (ex. HOTAS + Manette)
        propositions: list[dict] = []
        virt = dict(modifs_sec)
        for tag in manquants:
            entry = self.bm.bindings.get(tag)
            sec_occupe_non_clav = bool(entry and not entry.secondary.est_vide and not entry.secondary.est_clavier)
            if sec_occupe_non_clav:
                propositions.append({
                    "tag": tag,
                    "nom": self._nom_lisible_tag(tag),
                    "libre": False,
                    "combo": None,
                    "detail": f"Déjà occupé par {entry.primary.device} + {entry.secondary.device} (aucun slot clavier libre)",
                })
            else:
                sugg = self.bm.suggerer_touche_secondary(tag, virt)
                if sugg:
                    virt[tag] = sugg
                    slot_tmp = InputSlot(device="Keyboard", key=sugg[0], modifiers=[("Keyboard", mk) for mk in sugg[1]])
                    propositions.append({
                        "tag": tag,
                        "nom": self._nom_lisible_tag(tag),
                        "libre": True,
                        "combo": sugg,
                        "detail": f"Touche libre proposée : {formater_slot_clavier_fr(slot_tmp)}",
                    })
                else:
                    propositions.append({
                        "tag": tag,
                        "nom": self._nom_lisible_tag(tag),
                        "libre": False,
                        "combo": None,
                        "detail": "Aucune touche libre trouvée automatiquement",
                    })

        top = tk.Toplevel(self.winfo_toplevel())
        top.title(f"Compléter les touches — {m.get('nom', 'Macro')}")
        top.configure(bg=PALETTE["bg"])
        top.transient(self.winfo_toplevel())
        top.grab_set()
        activer_barre_titre_sombre(top)
        _centrer_dlg(top, self.winfo_toplevel(), 640, min(440, 210 + len(propositions) * 42))

        tk.Label(
            top, text=f"Touches clavier manquantes pour « {m.get('nom', 'Macro')} »",
            bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", padx=16, pady=(14, 4))
        tk.Label(
            top, text="Seules les commandes de cette macro dont le slot <Secondary> est libre sont proposées (votre HOTAS et votre manette ne sont jamais écrasés).",
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 8), wraplength=600, justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 10))

        box = tk.Frame(top, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        box.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        vars_sel: list[tuple[tk.BooleanVar, dict]] = []
        for prop in propositions:
            row = tk.Frame(box, bg=PALETTE["card"])
            row.pack(fill="x", padx=10, pady=4)
            v = tk.BooleanVar(value=prop["libre"])
            chk = tk.Checkbutton(
                row, text=prop["nom"], variable=v,
                state="normal" if prop["libre"] else "disabled",
                bg=PALETTE["card"], fg=PALETTE["text"] if prop["libre"] else PALETTE["danger_fg"],
                selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
            )
            chk.pack(side="left")
            tk.Label(
                row, text=prop["detail"], bg=PALETTE["card"],
                fg=PALETTE["success_fg"] if prop["libre"] else PALETTE["warn_fg"],
                font=("Segoe UI", 8),
            ).pack(side="right")
            vars_sel.append((v, prop))

        applicables = [p for p in propositions if p["libre"]]

        def _appliquer():
            ajouts = {p["tag"]: p["combo"] for v, p in vars_sel if v.get() and p["combo"]}
            if ajouts and self._on_appliquer_secondary:
                self._on_appliquer_secondary(ajouts)
            self._rafraichir_liste_macros(selection=self._idx_sel)
            top.destroy()

        foot = tk.Frame(top, bg=PALETTE["bg"])
        foot.pack(fill="x", padx=16, pady=(0, 12))
        _bouton(foot, "Fermer", top.destroy).pack(side="right", padx=(6, 0))
        if applicables:
            _bouton(foot, f"⚡ Appliquer ({len(applicables)} touche(s))", _appliquer, accent=True).pack(side="right")

    def _dlg_ajouter_pip(self):
        if self._idx_sel is None:
            return
        top = tk.Toplevel(self.winfo_toplevel())
        top.title("Ajouter un profil PIP")
        top.configure(bg=PALETTE["bg"])
        top.transient(self.winfo_toplevel())
        top.grab_set()
        activer_barre_titre_sombre(top)
        _centrer_dlg(top, self.winfo_toplevel(), 380, 210)

        tk.Label(top, text="Répartition de puissance (somme conseillée = 6)", bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(pady=(14, 10))
        row = tk.Frame(top, bg=PALETTE["bg"])
        row.pack(pady=6)
        vs, ve, vw = tk.IntVar(value=2), tk.IntVar(value=0), tk.IntVar(value=4)
        for lbl, var in (("SYS :", vs), ("MOT :", ve), ("ARM :", vw)):
            tk.Label(row, text=lbl, bg=PALETTE["bg"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(8, 4))
            tk.Spinbox(row, from_=0, to=4, textvariable=var, width=4, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(0, 8))

        lbl_sum = tk.Label(top, text="Total : 6 / 6 (Reset auto + séquence exacte)", bg=PALETTE["bg"], fg=PALETTE["success_fg"], font=("Segoe UI", 8))
        lbl_sum.pack(pady=(4, 10))

        def _maj_sum(*_):
            tot = vs.get() + ve.get() + vw.get()
            lbl_sum.config(
                text=f"Total : {tot} / 6" + (" ✓" if tot == 6 else " (sera normalisé à 6)"),
                fg=PALETTE["success_fg"] if tot == 6 else PALETTE["warn_fg"],
            )
        for v in (vs, ve, vw):
            v.trace_add("write", _maj_sum)

        def _ok():
            self._ajouter_etape({"type": "pip", "sys": vs.get(), "eng": ve.get(), "wep": vw.get()})
            top.destroy()

        foot = tk.Frame(top, bg=PALETTE["bg"])
        foot.pack(pady=8)
        _bouton(foot, "Annuler", top.destroy).pack(side="left", padx=6)
        _bouton(foot, "Ajouter PIP", _ok, accent=True).pack(side="left", padx=6)

    def _dlg_ajouter_tag(self):
        if self._idx_sel is None:
            return
        top = tk.Toplevel(self.winfo_toplevel())
        top.title("Ajouter une commande Elite Dangerous")
        top.configure(bg=PALETTE["bg"])
        top.transient(self.winfo_toplevel())
        top.grab_set()
        activer_barre_titre_sombre(top)
        _centrer_dlg(top, self.winfo_toplevel(), 620, 490)

        tk.Label(
            top, text="Rechercher et choisir une commande Elite Dangerous",
            bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=16, pady=(14, 6))

        # Barre de recherche instantanée (insensible aux accents et à la casse)
        row_s = tk.Frame(top, bg=PALETTE["bg"])
        row_s.pack(fill="x", padx=16, pady=(0, 8))
        tk.Label(row_s, text="🔍 Filtrer :", bg=PALETTE["bg"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        var_filtre = tk.StringVar()
        ent_filtre = tk.Entry(
            row_s, textvariable=var_filtre, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["accent"], font=("Segoe UI", 9),
        )
        ent_filtre.pack(side="left", fill="x", expand=True, ipady=4)
        lbl_nb = tk.Label(row_s, text="", bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        lbl_nb.pack(side="right", padx=(8, 0))

        # Liste filtrable avec indicateur touche clavier prête (✓) ou manquante (⚠)
        wrap = tk.Frame(top, bg=PALETTE["bg"])
        wrap.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        sb = tk.Scrollbar(wrap)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(
            wrap, bg=PALETTE["input"], fg=PALETTE["text"], selectbackground="#243042",
            selectforeground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9), activestyle="none",
            yscrollcommand=sb.set, exportselection=False,
        )
        lb.pack(side="left", fill="both", expand=True)
        sb.config(command=lb.yview)

        modifs_sec = self._get_modifs_secondary()

        def _norm(s: str) -> str:
            return "".join(
                c for c in unicodedata.normalize("NFD", s.lower())
                if unicodedata.category(c) != "Mn"
            )

        def _a_touche_clavier(tag: str) -> bool:
            if tag in modifs_sec:
                return modifs_sec[tag] is not None
            entry = self.bm.bindings.get(tag)
            return bool(entry and (entry.secondary.est_clavier or entry.primary.est_clavier))

        # Préparer l'index complet (label, tag, clé de recherche normalisée, prête)
        index_complet: list[tuple[str, str, str, bool]] = []
        for lbl, tag in self._catalogue_tags:
            meta = (self.bm.catalogue or {}).get(tag, {})
            cat = str(meta.get("categorie") or "")
            cle = _norm(f"{lbl} {cat} {tag}")
            index_complet.append((lbl, tag, cle, _a_touche_clavier(tag)))

        visibles: list[tuple[str, str]] = []

        # Bloc optionnel anti-toggle (affiché uniquement si la commande a un garde-fou Status.json)
        frame_etat = tk.Frame(top, bg="#172230", highlightbackground="#2E5A88", highlightthickness=1)
        var_etat = tk.StringVar(value="")
        lbl_etat_titre = tk.Label(
            frame_etat, text=tr("🛡 État garanti (anti-toggle) :", "🛡 Guaranteed State (Anti-Toggle):"),
            bg="#172230", fg="#A9D1FF", font=("Segoe UI", 8, "bold"),
        )
        lbl_etat_titre.pack(anchor="w", padx=10, pady=(5, 2))
        row_rad = tk.Frame(frame_etat, bg="#172230")
        row_rad.pack(fill="x", padx=10, pady=(0, 5))
        rb_toggle = tk.Radiobutton(
            row_rad, text="Basculer (simple)", variable=var_etat, value="",
            bg="#172230", fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground="#172230", activeforeground=PALETTE["text"], font=("Segoe UI", 8),
        )
        rb_on = tk.Radiobutton(
            row_rad, text="Forcer ON", variable=var_etat, value="on",
            bg="#172230", fg=PALETTE["success_fg"], selectcolor=PALETTE["input"],
            activebackground="#172230", activeforeground=PALETTE["success_fg"], font=("Segoe UI", 8, "bold"),
        )
        rb_off = tk.Radiobutton(
            row_rad, text="Forcer OFF", variable=var_etat, value="off",
            bg="#172230", fg="#7EC8FF", selectcolor=PALETTE["input"],
            activebackground="#172230", activeforeground="#7EC8FF", font=("Segoe UI", 8, "bold"),
        )
        rb_toggle.pack(side="left", padx=(0, 10))
        rb_on.pack(side="left", padx=(0, 10))
        rb_off.pack(side="left")
        lbl_etat_info = tk.Label(
            frame_etat, text="", bg="#172230", fg=PALETTE["muted"],
            font=("Segoe UI", 8), wraplength=560, justify="left", anchor="w",
        )
        lbl_etat_info.pack(fill="x", padx=10, pady=(0, 5))

        def _maj_bloc_etat(_e=None):
            sel = lb.curselection()
            if not sel or not (0 <= int(sel[0]) < len(visibles)):
                frame_etat.pack_forget()
                var_etat.set("")
                return
            tag_s = visibles[int(sel[0])][1]
            meta_s = (self.bm.catalogue or {}).get(tag_s, {})
            gf = meta_s.get("garde_fou_status")
            if gf:
                if not frame_etat.winfo_ismapped():
                    frame_etat.pack(fill="x", padx=16, pady=(0, 8), before=foot)
                tog_map = _LIBELLES_ETAT_TOGGLE_EN if est_en() else _LIBELLES_ETAT_TOGGLE
                lbl_sw, lbl_on, lbl_off = tog_map.get(
                    tag_s, ("Switch (bascule)", "Forcer ON", "Forcer OFF")
                )
                rb_toggle.config(text=lbl_sw)
                rb_on.config(text=lbl_on)
                rb_off.config(text=lbl_off)
                lbl_etat_info.config(
                    text=tr(
                        "Anti-toggle auto : aucun appui envoyé si le vaisseau est déjà dans l'état choisi.",
                        "Auto anti-toggle: no keypress sent if your ship is already in the selected state.",
                    )
                )
            else:
                var_etat.set("")
                frame_etat.pack_forget()

        def _remplir_liste(*_):
            q = _norm(var_filtre.get().strip())
            mots = [m for m in q.split() if m]
            lb.delete(0, "end")
            visibles.clear()
            for lbl, tag, cle, prete in index_complet:
                if mots and not all(m in cle for m in mots):
                    continue
                idx_i = len(visibles)
                visibles.append((lbl, tag))
                icone = "✓" if prete else "⚠"
                lb.insert("end", f" {icone}  {lbl}   [{tag}]")
                coul = PALETTE["success_fg"] if prete else PALETTE["warn_fg"]
                lb.itemconfig(idx_i, fg=coul, selectforeground=coul)
            lbl_nb.config(text=f"{len(visibles)} / {len(index_complet)}")
            if visibles:
                lb.selection_set(0)
            _maj_bloc_etat()

        var_filtre.trace_add("write", _remplir_liste)

        tk.Label(
            top,
            text=tr(
                "✓ Touche prête   •   ⚠ Touche à compléter   •   Double-clic pour ajouter",
                "✓ Key ready   •   ⚠ Key missing   •   Double-click to add",
            ),
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 8),
        ).pack(anchor="w", padx=16, pady=(0, 6))

        def _ok(_e=None):
            sel = lb.curselection()
            if not sel:
                return
            idx_s = int(sel[0])
            if 0 <= idx_s < len(visibles):
                tag = visibles[idx_s][1]
                etape = {"type": "tag", "tag": tag, "repetitions": max(1, min(MAX_REPETITIONS_ETAPE, var_rep.get()))}
                me = var_etat.get().strip()
                if me in ("on", "off"):
                    etape["mode_etat"] = me
                self._ajouter_etape(etape)
                top.destroy()

        lb.bind("<<ListboxSelect>>", _maj_bloc_etat)
        lb.bind("<Double-1>", _ok)
        ent_filtre.bind("<Return>", _ok)
        ent_filtre.bind("<Down>", lambda _e: (lb.focus_set(), "break")[1])
        lb.bind("<Return>", _ok)

        foot = tk.Frame(top, bg=PALETTE["bg"])
        foot.pack(fill="x", padx=16, pady=(0, 12))
        tk.Label(foot, text=f"Répétitions (1 à {MAX_REPETITIONS_ETAPE}) :", bg=PALETTE["bg"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        var_rep = tk.IntVar(value=1)
        tk.Spinbox(foot, from_=1, to=MAX_REPETITIONS_ETAPE, textvariable=var_rep, width=5, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left")

        _bouton(foot, "Annuler", top.destroy).pack(side="right", padx=(6, 0))
        _bouton(foot, "Ajouter la commande", _ok, accent=True).pack(side="right")
        _remplir_liste()
        ent_filtre.focus_set()

    def _dlg_ajouter_pause(self):
        if self._idx_sel is None:
            return
        top = tk.Toplevel(self.winfo_toplevel())
        top.title("Ajouter une pause")
        top.configure(bg=PALETTE["bg"])
        top.transient(self.winfo_toplevel())
        top.grab_set()
        activer_barre_titre_sombre(top)
        _centrer_dlg(top, self.winfo_toplevel(), 360, 180)

        tk.Label(top, text=f"Durée de la pause ({MIN_PAUSE_MS} à {MAX_PAUSE_MS} ms)", bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(pady=(16, 10))
        var_ms = tk.IntVar(value=250)
        tk.Spinbox(top, from_=MIN_PAUSE_MS, to=MAX_PAUSE_MS, increment=50, textvariable=var_ms, width=8, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(pady=4)

        def _ok():
            self._ajouter_etape({"type": "pause", "ms": max(MIN_PAUSE_MS, min(MAX_PAUSE_MS, var_ms.get()))})
            top.destroy()

        foot = tk.Frame(top, bg=PALETTE["bg"])
        foot.pack(pady=12)
        _bouton(foot, "Annuler", top.destroy).pack(side="left", padx=6)
        _bouton(foot, "Ajouter pause", _ok, accent=True).pack(side="left", padx=6)
