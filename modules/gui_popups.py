"""Fenêtres pop-up réutilisables pour le paramétreur graphique IA_Elite."""

import copy
import tkinter as tk
from tkinter import messagebox, ttk

from modules.gui_helpers import activer_barre_titre_sombre, centrer_sur_parent, normaliser_simple

# Palette sombre Elite Dangerous (identique à config_gui.py)
PALETTE = {
    "bg": "#12151B",
    "sidebar": "#0D1015",
    "card": "#1A1F29",
    "border": "#2B3240",
    "accent": "#FF7100",
    "accent_dim": "#3D2410",
    "text": "#EAECEF",
    "muted": "#9AA4B2",
    "input": "#0F1319",
    "btn": "#252C3A",
    "danger_bg": "#2E1719",
    "danger_fg": "#E07A7A",
    "success_fg": "#2ECC71",
    "warn_bg": "#261E14",
    "warn_fg": "#F5C37F",
}


def _verif_conflit(parent, phrase: str, commandes_interdites: set[str], label_source: str = "commandes_vaisseau.txt") -> bool:
    """Vérifie si une phrase entre en conflit avec une commande vaisseau existante."""
    norm = normaliser_simple(phrase)
    if not norm:
        return False
    if norm in commandes_interdites:
        return messagebox.askyesno(
            "Conflit potentiel",
            f"Attention : la formulation « {phrase} » correspond déjà à une commande dans {label_source}.\n"
            "Cela risque de créer un comportement imprévisible.\n\nVoulez-vous vraiment l'ajouter ?",
            parent=parent,
        )
    return True


def _bouton(parent, text, command, accent=False, danger=False, width=None):
    bg = PALETTE["accent"] if accent else (PALETTE["danger_bg"] if danger else PALETTE["btn"])
    fg = "#0D1015" if accent else (PALETTE["danger_fg"] if danger else PALETTE["text"])
    kw = dict(
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=PALETTE["accent"] if accent else "#323B4D",
        activeforeground=fg,
        relief="flat",
        bd=0,
        padx=12,
        pady=6,
        cursor="hand2",
        font=("Segoe UI", 9, "bold" if accent else "normal"),
    )
    if width:
        kw["width"] = width
    return tk.Button(parent, **kw)


class DualListPopup(tk.Toplevel):
    """Pop-up réutilisable à 2 colonnes (ex : HUD Afficher/Masquer, Vision/Mode Photo)."""

    def __init__(
        self,
        parent,
        titre: str,
        sous_titre: str,
        titre_gauche: str,
        liste_gauche: list[str],
        defaut_gauche: list[str],
        titre_droite: str,
        liste_droite: list[str],
        defaut_droite: list[str],
        avertissement: str,
        commandes_vaisseau: list[str],
        on_validate,
    ):
        super().__init__(parent)
        self.title(titre)
        self.geometry("820x540")
        self.minsize(720, 460)
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)
        centrer_sur_parent(self, parent)

        self._left = list(liste_gauche)
        self._right = list(liste_droite)
        self._def_left = list(defaut_gauche)
        self._def_right = list(defaut_droite)
        self._cmds_norm = {normaliser_simple(c) for c in commandes_vaisseau}
        self._on_validate = on_validate

        tk.Label(self, text=sous_titre, bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(
            anchor="w", padx=18, pady=(12, 8)
        )

        body = tk.Frame(self, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=18, pady=4)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self.lb_left, self.ent_left = self._creer_colonne(body, 0, titre_gauche, self._left)
        self.lb_right, self.ent_right = self._creer_colonne(body, 1, titre_droite, self._right)

        warn = tk.Frame(self, bg=PALETTE["warn_bg"], highlightbackground="#7A5220", highlightthickness=1)
        warn.pack(fill="x", padx=18, pady=(8, 8))
        tk.Label(
            warn, text=avertissement, bg=PALETTE["warn_bg"], fg=PALETTE["warn_fg"],
            font=("Segoe UI", 9), wraplength=760, justify="left"
        ).pack(anchor="w", padx=10, pady=6)

        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=52)
        footer.pack(fill="x", side="bottom")
        _bouton(footer, "Restaurer par défaut", self._restaurer).pack(side="left", padx=16, pady=10)
        _bouton(footer, "Valider", self._valider, accent=True).pack(side="right", padx=(6, 16), pady=10)
        _bouton(footer, "Annuler", self.destroy).pack(side="right", padx=6, pady=10)

        self._rafraichir()

    def _creer_colonne(self, parent, col, titre, cible_liste):
        card = tk.Frame(parent, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        card.grid(row=0, column=col, sticky="nsew", padx=(0, 8) if col == 0 else (8, 0))

        tk.Label(card, text=titre, bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(
            anchor="w", padx=12, pady=(10, 6)
        )

        list_wrap = tk.Frame(card, bg=PALETTE["card"])
        list_wrap.pack(fill="both", expand=True, padx=12)
        sb = tk.Scrollbar(list_wrap)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(
            list_wrap, bg=PALETTE["input"], fg=PALETTE["text"], selectbackground="#2B3748",
            selectforeground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9), yscrollcommand=sb.set
        )
        lb.pack(side="left", fill="both", expand=True)
        sb.config(command=lb.yview)

        add_row = tk.Frame(card, bg=PALETTE["card"])
        add_row.pack(fill="x", padx=12, pady=(8, 6))
        ent = tk.Entry(
            add_row, bg=PALETTE["input"], fg=PALETTE["text"], insertbackground=PALETTE["text"],
            relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        )
        ent.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))

        def _ajouter(_event=None):
            val = ent.get().strip()
            if not val:
                return
            if any(normaliser_simple(x) == normaliser_simple(val) for x in cible_liste):
                return
            if not _verif_conflit(self, val, self._cmds_norm):
                return
            cible_liste.insert(0, val)
            ent.delete(0, "end")
            self._rafraichir()
            lb.selection_set(0)
            lb.see(0)

        ent.bind("<Return>", _ajouter)
        _bouton(add_row, "+ Ajouter", _ajouter).pack(side="right")

        def _supprimer():
            sel = lb.curselection()
            if not sel:
                return
            idx = sel[0]
            if 0 <= idx < len(cible_liste):
                cible_liste.pop(idx)
                self._rafraichir()

        _bouton(card, "Supprimer la sélection", _supprimer, danger=True).pack(fill="x", padx=12, pady=(0, 10))
        return lb, ent

    def _rafraichir(self):
        self.lb_left.delete(0, "end")
        for x in self._left:
            self.lb_left.insert("end", x)
        self.lb_right.delete(0, "end")
        for x in self._right:
            self.lb_right.insert("end", x)

    def _restaurer(self):
        self._left[:] = list(self._def_left)
        self._right[:] = list(self._def_right)
        self._rafraichir()

    def _valider(self):
        self._on_validate(list(self._left), list(self._right))
        self.destroy()


class VisionAdvancedPopup(tk.Toplevel):
    """Pop-up des paramètres techniques avancés de la Vision et du Mode Photo."""

    def __init__(self, parent, vision_cfg: dict, vision_defaut: dict, on_validate):
        super().__init__(parent)
        self.title("Vision & Mode Photo — Paramètres avancés")
        self.geometry("600x500")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)
        centrer_sur_parent(self, parent)

        self._defaut = vision_defaut
        self._on_validate = on_validate
        self._vars = {}

        tk.Label(
            self, text="Réglages techniques avancés (ne modifier qu'en cas de besoin spécifique).",
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 9)
        ).pack(anchor="w", padx=18, pady=(12, 8))

        card = tk.Frame(self, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        card.pack(fill="both", expand=True, padx=18, pady=4)

        champs = [
            ("ollama_url", "URL serveur Ollama (local uniquement par défaut)", str),
            ("timeout_secondes", "Timeout analyse Vision (secondes)", int),
            ("largeur_max_analyse", "Largeur max image envoyée à l'IA (px)", int),
            ("qualite_jpeg_analyse", "Qualité JPEG d'analyse (50–95)", int),
            ("keep_alive", "Ollama keep_alive (0 = libère la VRAM aussitôt)", int),
            ("num_ctx", "Ollama taille contexte (num_ctx)", int),
            ("delai_apres_masquage_ath", "Délai attente après masquage ATH (secondes)", float),
            ("delai_masquage_hud_oscar", "Délai masquage HUD avant photo (secondes)", float),
            ("commande_va_masquer_ath", "Commande VoiceAttack masquer ATH (v18)", str),
        ]

        for row, (cle, label, _typ) in enumerate(champs):
            tk.Label(card, text=label, bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9)).grid(
                row=row, column=0, sticky="w", padx=14, pady=6
            )
            var = tk.StringVar(value=str(vision_cfg.get(cle, vision_defaut.get(cle, ""))))
            self._vars[cle] = (var, _typ)
            tk.Entry(
                card, textvariable=var, bg=PALETTE["input"], fg=PALETTE["text"], insertbackground=PALETTE["text"],
                relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"], width=26, font=("Segoe UI", 9)
            ).grid(row=row, column=1, sticky="e", padx=14, pady=6, ipady=3)

        self._zoom_var = tk.BooleanVar(value=bool(vision_cfg.get("zoom_ath_ultrawide", True)))
        tk.Checkbutton(
            card, text="Zoom ATH automatique sur écran Ultrawide (21:9 / 32:9)",
            variable=self._zoom_var, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"],
            font=("Segoe UI", 9)
        ).grid(row=len(champs), column=0, columnspan=2, sticky="w", padx=14, pady=(8, 10))
        card.columnconfigure(0, weight=1)

        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=52)
        footer.pack(fill="x", side="bottom")
        _bouton(footer, "Restaurer par défaut", self._restaurer).pack(side="left", padx=16, pady=10)
        _bouton(footer, "Valider", self._valider, accent=True).pack(side="right", padx=(6, 16), pady=10)
        _bouton(footer, "Annuler", self.destroy).pack(side="right", padx=6, pady=10)

    def _restaurer(self):
        for cle, (var, _) in self._vars.items():
            var.set(str(self._defaut.get(cle, "")))
        self._zoom_var.set(bool(self._defaut.get("zoom_ath_ultrawide", True)))

    def _valider(self):
        maj = {}
        try:
            for cle, (var, typ) in self._vars.items():
                brut = var.get().strip()
                if typ is int:
                    maj[cle] = int(brut)
                elif typ is float:
                    maj[cle] = float(brut.replace(",", "."))
                else:
                    maj[cle] = brut
        except ValueError as e:
            messagebox.showerror("Valeur invalide", f"Vérifiez les valeurs numériques saisies.\n({e})", parent=self)
            return
        maj["zoom_ath_ultrawide"] = bool(self._zoom_var.get())
        self._on_validate(maj)
        self.destroy()


class DicteeEpellationPopup(tk.Toplevel):
    """Pop-up à 2 sous-onglets pour commandes_modes (Dictée/Épellation + Alphabet phonétique)."""

    CATEGORIES = [
        ("commandes_sortie", "Sortie commune (Stop / Fin)"),
        ("activation_dictee", "Dictée — Activation"),
        ("validation_dictee", "Dictée — Envoi / Validation"),
        ("correction_dictee", "Dictée — Corriger dernier mot"),
        ("effacer_dictee", "Dictée — Tout effacer"),
        ("paragraphe_dictee", "Dictée — Nouveau paragraphe"),
        ("activation_epellation", "Épellation — Activation"),
        ("validation_epellation", "Épellation — Validation"),
        ("correction_epellation", "Épellation — Effacer lettre"),
        ("effacer_epellation", "Épellation — Tout effacer"),
    ]

    def __init__(self, parent, modes_cfg: dict, modes_defaut: dict, commandes_vaisseau: list[str], on_validate):
        super().__init__(parent)
        self.title("Personnaliser les modes Dictée & Épellation (0 jeton)")
        self.geometry("860x570")
        self.minsize(760, 500)
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)
        centrer_sur_parent(self, parent)

        self._data = copy.deepcopy(modes_cfg)
        self._defaut = copy.deepcopy(modes_defaut)
        self._cmds_norm = {normaliser_simple(c) for c in commandes_vaisseau}
        self._on_validate = on_validate
        self._cat_active = self.CATEGORIES[1][0]

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=16, pady=(12, 6))

        self.tab_cmds = tk.Frame(nb, bg=PALETTE["card"])
        self.tab_alpha = tk.Frame(nb, bg=PALETTE["card"])
        nb.add(self.tab_cmds, text="  Commandes Dictée & Épellation  ")
        nb.add(self.tab_alpha, text="  Alphabet phonétique (A-Z, 0-9, symboles)  ")

        self._build_tab_cmds()
        self._build_tab_alpha()

        warn = tk.Frame(self, bg=PALETTE["warn_bg"], highlightbackground="#7A5220", highlightthickness=1)
        warn.pack(fill="x", padx=16, pady=(4, 8))
        tk.Label(
            warn,
            text="(i) Évitez d'ajouter des formulations en conflit avec vos commandes vaisseau existantes.",
            bg=PALETTE["warn_bg"], fg=PALETTE["warn_fg"], font=("Segoe UI", 9)
        ).pack(anchor="w", padx=10, pady=6)

        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=52)
        footer.pack(fill="x", side="bottom")
        _bouton(footer, "Restaurer par défaut", self._restaurer).pack(side="left", padx=16, pady=10)
        _bouton(footer, "Valider", self._valider, accent=True).pack(side="right", padx=(6, 16), pady=10)
        _bouton(footer, "Annuler", self.destroy).pack(side="right", padx=6, pady=10)

        self._rafraichir_cmds()
        self._rafraichir_alpha()

    def _build_tab_cmds(self):
        self.tab_cmds.columnconfigure(0, weight=1)
        self.tab_cmds.columnconfigure(1, weight=2)
        self.tab_cmds.rowconfigure(1, weight=1)

        tk.Label(self.tab_cmds, text="Action vocale", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4)
        )
        self.lbl_cat = tk.Label(self.tab_cmds, text="Formulations reconnues :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 10, "bold"))
        self.lbl_cat.grid(row=0, column=1, sticky="w", padx=12, pady=(10, 4))

        self.lb_cats = tk.Listbox(
            self.tab_cmds, bg=PALETTE["input"], fg=PALETTE["text"], selectbackground=PALETTE["accent_dim"],
            selectforeground=PALETTE["accent"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9), exportselection=False
        )
        self.lb_cats.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=(0, 12))
        for _k, label in self.CATEGORIES:
            self.lb_cats.insert("end", label)
        self.lb_cats.selection_set(1)
        self.lb_cats.bind("<<ListboxSelect>>", self._on_cat_select)

        right = tk.Frame(self.tab_cmds, bg=PALETTE["card"])
        right.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=(0, 12))
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)

        lw = tk.Frame(right, bg=PALETTE["card"])
        lw.grid(row=0, column=0, sticky="nsew")
        sb = tk.Scrollbar(lw)
        sb.pack(side="right", fill="y")
        self.lb_phrases = tk.Listbox(
            lw, bg=PALETTE["input"], fg=PALETTE["text"], selectbackground="#243042",
            relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"],
            font=("Segoe UI", 9), yscrollcommand=sb.set
        )
        self.lb_phrases.pack(side="left", fill="both", expand=True)
        sb.config(command=self.lb_phrases.yview)

        add_f = tk.Frame(right, bg=PALETTE["card"])
        add_f.grid(row=1, column=0, sticky="ew", pady=(8, 6))
        self.ent_phrase = tk.Entry(
            add_f, bg=PALETTE["input"], fg=PALETTE["text"], insertbackground=PALETTE["text"],
            relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        )
        self.ent_phrase.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))
        self.ent_phrase.bind("<Return>", lambda _e: self._ajouter_phrase())
        _bouton(add_f, "+ Ajouter", self._ajouter_phrase).pack(side="right")

        _bouton(right, "Supprimer la sélection", self._supprimer_phrase, danger=True).grid(row=2, column=0, sticky="ew")

    def _build_tab_alpha(self):
        top = tk.Frame(self.tab_alpha, bg=PALETTE["card"])
        top.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(top, text="Filtrer :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(side="left")
        self.var_filter_alpha = tk.StringVar()
        self.var_filter_alpha.trace_add("write", lambda *_: self._rafraichir_alpha())
        tk.Entry(
            top, textvariable=self.var_filter_alpha, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], width=30, font=("Segoe UI", 9)
        ).pack(side="left", padx=8, ipady=3)

        tw = tk.Frame(self.tab_alpha, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True, padx=12, pady=4)
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree_alpha = ttk.Treeview(tw, columns=("mot", "car"), show="headings", yscrollcommand=sb.set)
        self.tree_alpha.heading("mot", text="Mot prononcé")
        self.tree_alpha.heading("car", text="Caractère généré")
        self.tree_alpha.column("mot", width=360)
        self.tree_alpha.column("car", width=180, anchor="center")
        self.tree_alpha.pack(side="left", fill="both", expand=True)
        sb.config(command=self.tree_alpha.yview)

        edit_f = tk.Frame(self.tab_alpha, bg=PALETTE["card"])
        edit_f.pack(fill="x", padx=12, pady=(6, 10))
        self.ent_a_mot = tk.Entry(edit_f, bg=PALETTE["input"], fg=PALETTE["text"], insertbackground=PALETTE["text"], relief="flat", width=26)
        self.ent_a_mot.pack(side="left", ipady=4, padx=(0, 6))
        tk.Label(edit_f, text="->", bg=PALETTE["card"], fg=PALETTE["muted"]).pack(side="left", padx=4)
        self.ent_a_car = tk.Entry(edit_f, bg=PALETTE["input"], fg=PALETTE["text"], insertbackground=PALETTE["text"], relief="flat", width=10)
        self.ent_a_car.pack(side="left", ipady=4, padx=(4, 10))
        _bouton(edit_f, "+ Ajouter / MAJ", self._ajouter_alpha).pack(side="left", padx=4)
        _bouton(edit_f, "Supprimer sélection", self._supprimer_alpha, danger=True).pack(side="right")

    def _on_cat_select(self, _evt=None):
        sel = self.lb_cats.curselection()
        if not sel:
            return
        self._cat_active = self.CATEGORIES[sel[0]][0]
        self._rafraichir_cmds()

    def _rafraichir_cmds(self):
        label = dict(self.CATEGORIES).get(self._cat_active, self._cat_active)
        lst = self._data.setdefault(self._cat_active, [])
        self.lbl_cat.config(text=f"Formulations pour « {label} » ({len(lst)}) :")
        self.lb_phrases.delete(0, "end")
        for x in lst:
            self.lb_phrases.insert("end", x)

    def _ajouter_phrase(self):
        val = self.ent_phrase.get().strip()
        if not val:
            return
        lst = self._data.setdefault(self._cat_active, [])
        if any(normaliser_simple(x) == normaliser_simple(val) for x in lst):
            return
        if not _verif_conflit(self, val, self._cmds_norm):
            return
        lst.insert(0, val)
        self.ent_phrase.delete(0, "end")
        self._rafraichir_cmds()
        self.lb_phrases.selection_set(0)
        self.lb_phrases.see(0)

    def _supprimer_phrase(self):
        sel = self.lb_phrases.curselection()
        if not sel:
            return
        lst = self._data.setdefault(self._cat_active, [])
        if 0 <= sel[0] < len(lst):
            lst.pop(sel[0])
            self._rafraichir_cmds()

    def _rafraichir_alpha(self):
        flt = normaliser_simple(self.var_filter_alpha.get())
        self.tree_alpha.delete(*self.tree_alpha.get_children())
        alpha = self._data.setdefault("alphabet_phonetique", {})
        for mot, car in sorted(alpha.items(), key=lambda kv: (kv[1], kv[0])):
            if flt and flt not in normaliser_simple(mot) and flt not in normaliser_simple(car):
                continue
            self.tree_alpha.insert("", "end", values=(mot, car))

    def _ajouter_alpha(self):
        mot = self.ent_a_mot.get().strip().lower()
        car = self.ent_a_car.get()
        if not mot or car == "":
            return
        self._data.setdefault("alphabet_phonetique", {})[mot] = car
        self.ent_a_mot.delete(0, "end")
        self.ent_a_car.delete(0, "end")
        self._rafraichir_alpha()

    def _supprimer_alpha(self):
        sel = self.tree_alpha.selection()
        if not sel:
            return
        alpha = self._data.setdefault("alphabet_phonetique", {})
        for item in sel:
            mot = self.tree_alpha.item(item, "values")[0]
            alpha.pop(mot, None)
        self._rafraichir_alpha()

    def _restaurer(self):
        self._data = copy.deepcopy(self._defaut)
        self._rafraichir_cmds()
        self._rafraichir_alpha()

    def _valider(self):
        self._on_validate(copy.deepcopy(self._data))
        self.destroy()


class VapComparePopup(tk.Toplevel):
    """Pop-up de bilan après lecture seule d'un profil .vap VoiceAttack (incohérences + ajouts)."""

    def __init__(self, parent, nom_vap: str, absentes: list[str], nouvelles: list[str], on_apply):
        super().__init__(parent)
        self.title(f"Contrôle VoiceAttack — {nom_vap}")
        self.geometry("760x520")
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)
        centrer_sur_parent(self, parent)

        self._on_apply = on_apply
        self._vars_abs = []
        self._vars_new = []

        tk.Label(
            self,
            text=f"Comparaison lecture seule entre {nom_vap} et votre liste commandes_vaisseau.txt :",
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 9)
        ).pack(anchor="w", padx=16, pady=(12, 8))

        body = tk.Frame(self, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=16, pady=4)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # Zone 1 : Absentes du .vap (en rouge)
        c1 = tk.Frame(body, bg=PALETTE["card"], highlightbackground="#8A3A3A", highlightthickness=1)
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(
            c1, text=f"Introuvables dans le .vap ({len(absentes)})",
            bg=PALETTE["card"], fg=PALETTE["danger_fg"], font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 4))
        tk.Label(
            c1, text="Cochez pour supprimer de commandes_vaisseau.txt\n(sinon elles resteront signalées en rouge).",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", padx=10, pady=(0, 6))
        self._remplir_check_scroll(c1, absentes, self._vars_abs, default_val=False, fg=PALETTE["danger_fg"])

        # Zone 2 : Nouvelles dans le .vap (en vert)
        c2 = tk.Frame(body, bg=PALETTE["card"], highlightbackground="#2E6B47", highlightthickness=1)
        c2.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(
            c2, text=f"Nouvelles détectées dans le .vap ({len(nouvelles)})",
            bg=PALETTE["card"], fg=PALETTE["success_fg"], font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 4))
        tk.Label(
            c2, text="Cochez les commandes VoiceAttack à importer\ndans commandes_vaisseau.txt.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", padx=10, pady=(0, 6))
        self._remplir_check_scroll(c2, nouvelles, self._vars_new, default_val=True, fg=PALETTE["success_fg"])

        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=52)
        footer.pack(fill="x", side="bottom")
        _bouton(footer, "Appliquer", self._appliquer, accent=True).pack(side="right", padx=(6, 16), pady=10)
        _bouton(footer, "Fermer", self.destroy).pack(side="right", padx=6, pady=10)

    def _remplir_check_scroll(self, parent, items, store, default_val, fg):
        wrap = tk.Frame(parent, bg=PALETTE["input"])
        wrap.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        canvas = tk.Canvas(wrap, bg=PALETTE["input"], highlightthickness=0)
        sb = tk.Scrollbar(wrap, command=canvas.yview)
        inner = tk.Frame(canvas, bg=PALETTE["input"])
        inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        if not items:
            tk.Label(inner, text="Aucune.", bg=PALETTE["input"], fg=PALETTE["muted"], font=("Segoe UI", 9, "italic")).pack(
                anchor="w", padx=8, pady=8
            )
            return
        for item in items:
            v = tk.BooleanVar(value=default_val)
            store.append((item, v))
            tk.Checkbutton(
                inner, text=item, variable=v, bg=PALETTE["input"], fg=fg,
                selectcolor=PALETTE["card"], activebackground=PALETTE["input"], activeforeground=fg,
                font=("Segoe UI", 9), anchor="w"
            ).pack(fill="x", padx=6, pady=2)

    def _appliquer(self):
        a_supprimer = [nom for nom, v in self._vars_abs if v.get()]
        a_signaler = [nom for nom, v in self._vars_abs if not v.get()]
        a_ajouter = [nom for nom, v in self._vars_new if v.get()]
        self._on_apply(a_supprimer, a_signaler, a_ajouter)
        self.destroy()
