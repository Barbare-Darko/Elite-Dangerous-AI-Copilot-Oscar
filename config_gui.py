"""Paramétreur graphique Windows pour IA_Elite (v18.0 — 9 onglets, thème sombre Elite Dangerous)."""

import copy
import glob
import json
import os
import textwrap
import threading
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, font as tkfont, messagebox, simpledialog, ttk

from modules.config_loader import (
    BASE_DIR,
    DATA_ROOT,
    FICHIER_COMMANDES,
    FICHIER_CONFIG,
    FICHIER_SECRETS,
    _CONFIG_DEFAUT,
    _SECRETS_DEFAUT,
    ecrire_json_atomique,
    valider_chemin_voiceattack,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    charger_commandes_vaisseau,
    charger_i18n_gui,
    charger_personnalites,
    detecter_dossier_journaux_ed,
    detecter_gpu_nvidia,
    detecter_infos_journaux_ed,
    detecter_voiceattack,
    extraire_commandes_vap,
    nettoyer_queue_technique_prompt,
    normaliser_simple,
    ouvrir_documentation,
    ouvrir_dossier_explorateur,
    sauvegarder_commandes_vaisseau,
    sauvegarder_personnalites,
    tester_cle_edsm,
    tester_cle_openai,
    tester_ollama_local,
    tester_voix_edge_tts,
)
from modules.gui_popups import (
    PALETTE,
    DicteeEpellationPopup,
    DualListPopup,
    VapComparePopup,
    VisionAdvancedPopup,
    _bouton,
)


def _charger_json_complet(chemin: Path, defaut: dict) -> dict:
    res = copy.deepcopy(defaut)
    if chemin.exists():
        try:
            with open(chemin, "r", encoding="utf-8") as f:
                lu = json.load(f)
            if isinstance(lu, dict):
                for k, v in lu.items():
                    if isinstance(v, dict) and isinstance(res.get(k), dict):
                        res[k].update(v)
                    else:
                        res[k] = v
        except Exception:
            pass
    return res


class ParametreurIAElite(tk.Tk):
    """Fenêtre principale du paramétreur graphique IA_Elite (v18.0)."""

    def __init__(self):
        super().__init__()
        self.i18n = charger_i18n_gui()
        self.title(self.i18n.get("fenetre", {}).get("titre", "IA_Elite — Paramétreur de votre copilote (v18.0)"))
        self.geometry("1160x770")
        self.minsize(1040, 690)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)

        # Chargement de l'état courant en mémoire
        self.config_mem = _charger_json_complet(FICHIER_CONFIG, _CONFIG_DEFAUT)
        self.secrets_mem = _charger_json_complet(FICHIER_SECRETS, _SECRETS_DEFAUT)
        self.profils_perso = charger_personnalites()
        self.commandes_mem = charger_commandes_vaisseau()
        self.commandes_absentes_vap: set[str] = set()

        # Garantit le préfixe photo neutre IA_ELITE
        self.config_mem.setdefault("vision", {})["prefixe_nom_photo"] = "IA_ELITE"

        # Suivi des modifications par onglet (0..8)
        self._dirty_tabs: set[int] = set()
        self._loading = True
        self._active_tab = 0
        self._tab_frames: list[tk.Frame] = []
        self._sidebar_btns: list[tk.Button] = []

        self._configurer_styles_ttk()
        self._construire_squelette()
        self._construire_tous_les_onglets()
        self._charger_valeurs_dans_ui()
        self._detection_auto_ouverture()
        self._loading = False
        self._afficher_onglet(0)

        self.protocol("WM_DELETE_WINDOW", self._on_fermer)

    # ==========================================================================
    # STYLES TTK SOMBRES & SQUELETTE GLOBAL
    # ==========================================================================
    def _configurer_styles_ttk(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Dark.TCombobox",
            fieldbackground=PALETTE["input"],
            background=PALETTE["btn"],
            foreground=PALETTE["text"],
            arrowcolor=PALETTE["muted"],
            bordercolor=PALETTE["border"],
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", PALETTE["input"]), ("disabled", "#131720")],
            foreground=[("readonly", PALETTE["text"]), ("disabled", "#5E6878")],
        )
        style.configure(
            "Treeview",
            background=PALETTE["input"],
            foreground=PALETTE["text"],
            fieldbackground=PALETTE["input"],
            bordercolor=PALETTE["border"],
            rowheight=24,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#1E2532",
            foreground=PALETTE["muted"],
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Treeview", background=[("selected", "#243042")], foreground=[("selected", PALETTE["text"])])
        style.configure("TNotebook", background=PALETTE["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", background=PALETTE["card"], foreground=PALETTE["muted"], padding=[12, 6])
        style.map("TNotebook.Tab", background=[("selected", PALETTE["accent_dim"])], foreground=[("selected", PALETTE["accent"])])

    def _construire_squelette(self):
        # Zone centrale (sidebar + contenu)
        main = tk.Frame(self, bg=PALETTE["bg"])
        main.pack(fill="both", expand=True)

        # Sidebar 9 onglets
        self.sidebar = tk.Frame(main, bg=PALETTE["sidebar"], width=245)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Frame(main, bg=PALETTE["border"], width=1).pack(side="left", fill="y")

        tk.Label(
            self.sidebar,
            text=self.i18n.get("fenetre", {}).get("section_sidebar", "CONFIGURATION"),
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=18, pady=(16, 10))

        noms_onglets = self.i18n.get("onglets", [
            "1. Clés API & Chemins", "2. Identité, Perso & Voix", "3. PushToTalk & Clavier",
            "4. HUD Overlay", "5. Vision & Mode Photo", "6. Navigation proactive",
            "7. Synonymes", "8. Gestion vaisseau", "9. Commandes vaisseaux"
        ])
        for idx, nom in enumerate(noms_onglets):
            btn = tk.Button(
                self.sidebar, text=f"  {nom}", anchor="w",
                command=lambda i=idx: self._afficher_onglet(i),
                bg=PALETTE["sidebar"], fg=PALETTE["muted"],
                activebackground=PALETTE["accent_dim"], activeforeground=PALETTE["accent"],
                relief="flat", bd=0, padx=12, pady=9, cursor="hand2", font=("Segoe UI", 9)
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._sidebar_btns.append(btn)

        # Zone contenu droite
        self.content_area = tk.Frame(main, bg=PALETTE["bg"])
        self.content_area.pack(side="left", fill="both", expand=True)

        # Barre de pied de page globale (sans sync_binds, conformément à PARAMETREUR.md)
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")
        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=56)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        _bouton(footer, "Réinitialiser cet onglet", self._reinitialiser_onglet_courant).pack(side="left", padx=16, pady=12)
        self.lbl_status_global = tk.Label(footer, text="", bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9))
        self.lbl_status_global.pack(side="left", padx=12)

        _bouton(footer, "Enregistrer", self._enregistrer_tout, accent=True, width=14).pack(side="right", padx=(6, 16), pady=12)
        _bouton(footer, "Annuler", self._on_fermer, width=11).pack(side="right", padx=6, pady=12)

    def _marquer_modifie(self, tab_idx: int | None = None):
        if self._loading:
            return
        idx = self._active_tab if tab_idx is None else tab_idx
        self._dirty_tabs.add(idx)
        self._maj_indicateurs_sidebar()
        self.lbl_status_global.config(text="• Modifications non enregistrées", fg=PALETTE["accent"])

    def _maj_indicateurs_sidebar(self):
        noms = self.i18n.get("onglets", [f"Onglet {i+1}" for i in range(9)])
        for idx, btn in enumerate(self._sidebar_btns):
            suffix = "  •" if idx in self._dirty_tabs else ""
            if idx == self._active_tab:
                btn.config(
                    text=f"  {noms[idx]}{suffix}",
                    bg=PALETTE["accent_dim"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold")
                )
            else:
                btn.config(
                    text=f"  {noms[idx]}{suffix}",
                    bg=PALETTE["sidebar"],
                    fg=PALETTE["accent"] if idx in self._dirty_tabs else PALETTE["muted"],
                    font=("Segoe UI", 9)
                )

    def _afficher_onglet(self, idx: int):
        self._active_tab = idx
        for i, fr in enumerate(self._tab_frames):
            if i == idx:
                fr.pack(fill="both", expand=True)
            else:
                fr.pack_forget()
        self._maj_indicateurs_sidebar()

    # ==========================================================================
    # HELPERS DE CONSTRUCTION DE CARTES / EN-TÊTES
    # ==========================================================================
    def _creer_page(self, key_tab: str) -> tk.Frame:
        page = tk.Frame(self.content_area, bg=PALETTE["bg"])
        self._tab_frames.append(page)

        titre, sous_titre = self.i18n.get("titres", {}).get(key_tab, [key_tab, ""])
        tk.Label(page, text=titre, bg=PALETTE["bg"], fg=PALETTE["text"], font=("Segoe UI", 15, "bold")).pack(
            anchor="w", padx=22, pady=(14, 2)
        )
        tk.Label(page, text=sous_titre, bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(
            anchor="w", padx=22, pady=(0, 10)
        )

        # Bandeau d'aide avec bouton Ouvrir la doc
        aide_txt, sec = self.i18n.get("aide", {}).get(key_tab, ["Consultez la documentation.", ""])
        banner = tk.Frame(page, bg="#172230", highlightbackground="#2E5A88", highlightthickness=1)
        banner.pack(fill="x", padx=22, pady=(0, 12))
        tk.Label(banner, text=aide_txt, bg="#172230", fg="#A9D1FF", font=("Segoe UI", 9)).pack(
            side="left", padx=12, pady=8
        )
        tk.Button(
            banner, text=f"Ouvrir la doc ({sec})", command=lambda s=sec: self._ouvrir_doc(s),
            bg="#203854", fg=PALETTE["text"], activebackground="#2C4D73", activeforeground=PALETTE["text"],
            relief="flat", padx=10, pady=4, cursor="hand2", font=("Segoe UI", 8, "bold")
        ).pack(side="right", padx=10, pady=6)

        body = tk.Frame(page, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=22, pady=(0, 10))
        return body

    def _creer_carte(self, parent, titre: str) -> tk.Frame:
        card = tk.Frame(parent, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        card.pack(fill="x", pady=(0, 12))
        hdr = tk.Frame(card, bg=PALETTE["card"])
        hdr.pack(fill="x", padx=14, pady=(10, 6))
        tk.Label(hdr, text=titre, bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 11, "bold")).pack(side="left")
        card._header_frame = hdr
        inner = tk.Frame(card, bg=PALETTE["card"])
        inner.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        return inner

    def _entry(self, parent, var, show="", width=40):
        return tk.Entry(
            parent, textvariable=var, show=show, width=width,
            bg=PALETTE["input"], fg=PALETTE["text"], insertbackground=PALETTE["text"],
            disabledbackground="#131720", disabledforeground="#5E6878",
            relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"],
            highlightcolor=PALETTE["accent"], font=("Segoe UI", 9)
        )

    def _ouvrir_doc(self, sec: str):
        ok, msg = ouvrir_documentation(sec)
        if not ok:
            messagebox.showwarning("Documentation", msg, parent=self)

    def _construire_tous_les_onglets(self):
        self._build_tab1_cles_chemins()
        self._build_tab2_identite_voix()
        self._build_tab3_ptt_clavier()
        self._build_tab4_hud()
        self._build_tab5_vision_photo()
        self._build_tab6_navigation()
        self._build_tab7_synonymes()
        self._build_tab8_vaisseaux()
        self._build_tab9_commandes()

    # ==========================================================================
    # ONGLET 1 — CLÉS API ET CHEMINS PROGRAMMES
    # ==========================================================================
    def _build_tab1_cles_chemins(self):
        body = self._creer_page("tab1")

        # Carte 1 : Clés API & CMDR
        c1 = self._creer_carte(body, "Clés API & Compte Commandant")
        self.var_openai = tk.StringVar()
        self.var_edsm = tk.StringVar()
        self.var_cmdr = tk.StringVar()
        for v in (self.var_openai, self.var_edsm, self.var_cmdr):
            v.trace_add("write", lambda *_: self._marquer_modifie(0))

        self.lbl_stat_openai = self._ligne_champ_tab1(
            c1, "Clé API OpenAI *", self.var_openai, secret=True,
            btn_action=("Tester la clé", self._tester_openai_async)
        )
        self.lbl_stat_edsm = self._ligne_champ_tab1(
            c1, "Clé API EDSM (optionnel)", self.var_edsm, secret=True,
            btn_action=("Tester EDSM", self._tester_edsm_async)
        )
        self.lbl_stat_cmdr = self._ligne_champ_tab1(
            c1, "Nom de Commandant (CMDR) (optionnel)", self.var_cmdr, secret=False,
            btn_action=("Détecter", self._detecter_cmdr)
        )

        # Carte 2 : Chemins programmes
        c2 = self._creer_carte(body, "Chemins des programmes et dossiers")
        self.var_path_ed = tk.StringVar()
        self.var_path_va = tk.StringVar()
        self.var_path_ed.trace_add("write", lambda *_: (self._marquer_modifie(0), self._maj_badges_chemins()))
        self.var_path_va.trace_add("write", lambda *_: (self._marquer_modifie(0), self._maj_badges_chemins()))

        self.lbl_stat_ed = self._ligne_chemin_tab1(
            c2, "Dossier des journaux Elite Dangerous *", self.var_path_ed,
            on_auto=self._auto_path_ed, on_browse=self._browse_path_ed
        )
        self.lbl_stat_va = self._ligne_chemin_tab1(
            c2, "Exécutable VoiceAttack (v18) *", self.var_path_va,
            on_auto=self._auto_path_va, on_browse=self._browse_path_va
        )

        # Encart lecture seule dossier data
        info_box = tk.Frame(c2, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        info_box.pack(fill="x", pady=(10, 0))
        tk.Label(
            info_box,
            text=f"Dossier de données IA_Elite :\n{DATA_ROOT}",
            bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left"
        ).pack(side="left", padx=10, pady=6)
        _bouton(info_box, "Ouvrir le dossier", lambda: ouvrir_dossier_explorateur(str(DATA_ROOT))).pack(
            side="right", padx=10, pady=6
        )

    def _ligne_champ_tab1(self, parent, label, var, secret=False, btn_action=None):
        hdr = tk.Frame(parent, bg=PALETTE["card"])
        hdr.pack(fill="x", pady=(6, 2))
        tk.Label(hdr, text=label, bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        stat = tk.Label(hdr, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        stat.pack(side="right")

        row = tk.Frame(parent, bg=PALETTE["card"])
        row.pack(fill="x", pady=(0, 4))
        ent = self._entry(row, var, show="•" if secret else "")
        ent.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
        if secret:
            def _toggle(e=ent):
                is_hidden = e.cget("show") == "•"
                e.config(show="" if is_hidden else "•")
                btn_eye.config(text="Masquer" if is_hidden else "Afficher")
            btn_eye = _bouton(row, "Afficher", _toggle)
            btn_eye.pack(side="left", padx=(0, 6))
        if btn_action:
            _bouton(row, btn_action[0], btn_action[1]).pack(side="right")
        return stat

    def _ligne_chemin_tab1(self, parent, label, var, on_auto, on_browse):
        hdr = tk.Frame(parent, bg=PALETTE["card"])
        hdr.pack(fill="x", pady=(6, 2))
        tk.Label(hdr, text=label, bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        stat = tk.Label(hdr, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        stat.pack(side="right")

        row = tk.Frame(parent, bg=PALETTE["card"])
        row.pack(fill="x", pady=(0, 4))
        self._entry(row, var).pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
        _bouton(row, "Auto", on_auto).pack(side="left", padx=(0, 6))
        _bouton(row, "Parcourir...", on_browse).pack(side="right")
        return stat

    def _maj_badges_chemins(self):
        d_ed = os.path.expandvars(self.var_path_ed.get().strip())
        if d_ed and os.path.isdir(d_ed):
            a_journaux = bool(glob.glob(os.path.join(d_ed, "Journal.*.log"))) or os.path.isfile(os.path.join(d_ed, "Status.json"))
            if a_journaux:
                self.lbl_stat_ed.config(text="● Trouvé", fg=PALETTE["success_fg"])
            else:
                self.lbl_stat_ed.config(text="● Fichiers journaux introuvables", fg=PALETTE["danger_fg"])
        else:
            self.lbl_stat_ed.config(text="● Dossier introuvable", fg=PALETTE["danger_fg"])

        p_va = self.var_path_va.get().strip()
        if valider_chemin_voiceattack(p_va):
            self.lbl_stat_va.config(text="● Trouvé", fg=PALETTE["success_fg"])
        else:
            self.lbl_stat_va.config(text="● Fichier introuvable (VoiceAttack.exe requis)", fg=PALETTE["danger_fg"])

    def _tester_openai_async(self):
        cle = self.var_openai.get().strip()
        self.lbl_stat_openai.config(text="Test en cours...", fg=PALETTE["muted"])
        def _run():
            ok, msg = tester_cle_openai(cle)
            self.after(0, lambda: self.lbl_stat_openai.config(
                text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
            ))
        threading.Thread(target=_run, daemon=True).start()

    def _tester_edsm_async(self):
        cle = self.var_edsm.get().strip()
        cmdr = self.var_cmdr.get().strip()
        self.lbl_stat_edsm.config(text="Test en cours...", fg=PALETTE["muted"])
        def _run():
            ok, msg = tester_cle_edsm(cle, cmdr)
            self.after(0, lambda: self.lbl_stat_edsm.config(
                text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
            ))
        threading.Thread(target=_run, daemon=True).start()

    def _detecter_cmdr(self):
        infos = detecter_infos_journaux_ed(self.var_path_ed.get().strip())
        if infos["cmdr"]:
            self.var_cmdr.set(infos["cmdr"])
            self.lbl_stat_cmdr.config(text="● Lu depuis les journaux ED", fg=PALETTE["success_fg"])
        else:
            self.lbl_stat_cmdr.config(text="Aucun journal trouvé", fg=PALETTE["warn_fg"])

    def _auto_path_ed(self):
        trouve = detecter_dossier_journaux_ed()
        if trouve:
            self.var_path_ed.set(trouve)
        else:
            messagebox.showinfo("Détection", "Dossier Elite Dangerous introuvable automatiquement.", parent=self)

    def _browse_path_ed(self):
        d = filedialog.askdirectory(title="Sélectionnez le dossier des journaux Elite Dangerous", parent=self)
        if d:
            self.var_path_ed.set(d)

    def _auto_path_va(self):
        trouve = detecter_voiceattack()
        if trouve:
            self.var_path_va.set(trouve)
        else:
            messagebox.showinfo("Détection", "VoiceAttack.exe introuvable automatiquement.", parent=self)

    def _browse_path_va(self):
        f = filedialog.askopenfilename(
            title="Sélectionnez VoiceAttack.exe",
            filetypes=[("VoiceAttack", "VoiceAttack.exe"), ("Exécutables", "*.exe")],
            parent=self,
        )
        if f:
            self.var_path_va.set(f)

    # ==========================================================================
    # ONGLET 2 — IDENTITÉ, PERSONNALITÉ ET VOIX
    # ==========================================================================
    def _build_tab2_identite_voix(self):
        body = self._creer_page("tab2")

        # Carte 1 : Identité & Personnalité
        c1 = self._creer_carte(body, "Identité & Personnalité")
        top = tk.Frame(c1, bg=PALETTE["card"])
        top.pack(fill="x", pady=(0, 6))

        left_nom = tk.Frame(top, bg=PALETTE["card"])
        left_nom.pack(side="left", padx=(0, 14))
        tk.Label(left_nom, text="Nom du copilote", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.var_nom_ia = tk.StringVar()
        self.var_nom_ia.trace_add("write", lambda *_: self._marquer_modifie(1))
        self._entry(left_nom, self.var_nom_ia, width=20).pack(anchor="w", ipady=5, pady=(2, 0))

        right_prof = tk.Frame(top, bg=PALETTE["card"])
        right_prof.pack(side="left", fill="x", expand=True)
        tk.Label(right_prof, text="Profil de personnalité (personnalites.json)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        prof_row = tk.Frame(right_prof, bg=PALETTE["card"])
        prof_row.pack(fill="x", pady=(2, 0))
        self.var_profil_sel = tk.StringVar()
        self.cb_profils = ttk.Combobox(prof_row, textvariable=self.var_profil_sel, state="readonly", style="Dark.TCombobox")
        self.cb_profils.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        self.cb_profils.bind("<<ComboboxSelected>>", self._on_select_profil_perso)
        _bouton(prof_row, "Sauver ce profil...", self._sauver_profil_perso_sous).pack(side="left", padx=(0, 6))
        self.btn_suppr_profil = _bouton(prof_row, "Supprimer", self._supprimer_profil_perso, danger=True)
        self.btn_suppr_profil.pack(side="right")

        tk.Label(
            c1,
            text="(i) Rappel VoiceAttack (v18) : si vous changez le nom d'appel, pensez aussi à le modifier dans VoiceAttack (commandes Oscar et Terminé).",
            bg=PALETTE["card"], fg=PALETTE["warn_fg"], font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(2, 6))

        hdr_p = tk.Frame(c1, bg=PALETTE["card"])
        hdr_p.pack(fill="x")
        tk.Label(hdr_p, text="Description de la personnalité (prompt système)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        _bouton(hdr_p, "Restaurer texte par défaut", self._restaurer_prompt_defaut).pack(side="right")

        self.txt_perso = tk.Text(
            c1, height=6, wrap="word", bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        )
        self.txt_perso.pack(fill="x", pady=(4, 4))
        self.txt_perso.bind("<KeyRelease>", lambda _e: self._marquer_modifie(1))

        tk.Label(
            c1,
            text="(i) Les consignes techniques (modes Dictée/Épellation, format vocal sans puces) sont injectées automatiquement par IA_Elite.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(anchor="w")

        # Carte 2 : Voix francophone Edge-TTS
        c2 = self._creer_carte(body, "Voix de synthèse francophone (Microsoft Edge-TTS)")
        tk.Label(c2, text="Voix neurale (FR / CA / BE / CH uniquement en v18)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        v_row = tk.Frame(c2, bg=PALETTE["card"])
        v_row.pack(fill="x", pady=(2, 10))
        self._voix_map = self.i18n.get("voix_fr", [["fr-FR-HenriNeural", "fr-FR-HenriNeural (Homme — France)"]])
        self.var_voix_label = tk.StringVar()
        self.cb_voix = ttk.Combobox(
            v_row, textvariable=self.var_voix_label,
            values=[lbl for _, lbl in self._voix_map], style="Dark.TCombobox"
        )
        self.cb_voix.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=3)
        self.cb_voix.bind("<<ComboboxSelected>>", lambda _e: self._marquer_modifie(1))
        self.btn_test_voix = _bouton(v_row, "> Tester la voix", self._tester_voix, accent=True)
        self.btn_test_voix.pack(side="right")

        vit_hdr = tk.Frame(c2, bg=PALETTE["card"])
        vit_hdr.pack(fill="x")
        tk.Label(vit_hdr, text="Vitesse de parole", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self.lbl_vitesse_val = tk.Label(vit_hdr, text="+8 %", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"))
        self.lbl_vitesse_val.pack(side="right")

        self.var_vitesse_num = tk.IntVar(value=8)
        sc = tk.Scale(
            c2, from_=-30, to=40, orient="horizontal", variable=self.var_vitesse_num,
            showvalue=False, bg=PALETTE["card"], fg=PALETTE["text"], troughcolor=PALETTE["input"],
            activebackground=PALETTE["accent"], highlightthickness=0,
            command=self._on_vitesse_change
        )
        sc.pack(fill="x", pady=(2, 0))

    def _rafraichir_combo_profils(self, select_nom: str | None = None):
        noms = [p["nom"] for p in self.profils_perso]
        self.cb_profils["values"] = noms
        if select_nom and select_nom in noms:
            self.var_profil_sel.set(select_nom)
        elif noms and not self.var_profil_sel.get():
            self.var_profil_sel.set(noms[0])
        self._maj_etat_btn_suppr_profil()

    def _maj_etat_btn_suppr_profil(self):
        nom = self.var_profil_sel.get()
        prof = next((p for p in self.profils_perso if p["nom"] == nom), None)
        est_perso = prof is not None and not prof.get("builtin", False)
        self.btn_suppr_profil.config(state="normal" if est_perso else "disabled")

    def _on_select_profil_perso(self, _evt=None):
        nom = self.var_profil_sel.get()
        prof = next((p for p in self.profils_perso if p["nom"] == nom), None)
        if prof:
            nom_ia = self.var_nom_ia.get().strip() or "Oscar"
            texte = prof["prompt"].replace("{NOM_IA}", nom_ia)
            self.txt_perso.delete("1.0", "end")
            self.txt_perso.insert("1.0", texte)
            self._marquer_modifie(1)
        self._maj_etat_btn_suppr_profil()

    def _sauver_profil_perso_sous(self):
        texte = self.txt_perso.get("1.0", "end").strip()
        if not texte:
            messagebox.showwarning("Personnalité vide", "Saisissez d'abord un texte de personnalité.", parent=self)
            return
        nom = simpledialog.askstring("Enregistrer la personnalité", "Nom du nouveau profil :", parent=self)
        if not nom or not nom.strip():
            return
        nom = nom.strip()
        existant = next((p for p in self.profils_perso if p["nom"].lower() == nom.lower()), None)
        if existant and existant.get("builtin"):
            messagebox.showwarning("Nom réservé", "Impossible d'écraser un profil intégré par défaut. Choisissez un autre nom.", parent=self)
            return
        if existant:
            existant["prompt"] = texte
        else:
            self.profils_perso.append({
                "id": normaliser_simple(nom).replace(" ", "_"),
                "nom": nom,
                "builtin": False,
                "prompt": texte,
            })
        sauvegarder_personnalites(self.profils_perso)
        self._rafraichir_combo_profils(select_nom=nom)
        self._marquer_modifie(1)

    def _supprimer_profil_perso(self):
        nom = self.var_profil_sel.get()
        prof = next((p for p in self.profils_perso if p["nom"] == nom), None)
        if not prof or prof.get("builtin"):
            return
        if not messagebox.askyesno("Supprimer le profil", f"Supprimer le profil personnalisé « {nom} » ?", parent=self):
            return
        self.profils_perso = [p for p in self.profils_perso if p["nom"] != nom]
        sauvegarder_personnalites(self.profils_perso)
        self._rafraichir_combo_profils(select_nom=self.profils_perso[0]["nom"] if self.profils_perso else None)
        self._on_select_profil_perso()

    def _restaurer_prompt_defaut(self):
        if self.profils_perso:
            self._rafraichir_combo_profils(select_nom=self.profils_perso[0]["nom"])
            self._on_select_profil_perso()

    def _extraire_code_voix(self) -> str:
        val = self.var_voix_label.get().strip()
        for code, lbl in self._voix_map:
            if val == lbl or val == code:
                return code
        return val.split()[0] if val else "fr-FR-HenriNeural"

    def _on_vitesse_change(self, val):
        n = int(float(val))
        self.lbl_vitesse_val.config(text=f"{n:+d} %")
        self._marquer_modifie(1)

    def _tester_voix(self):
        voix = self._extraire_code_voix()
        vitesse = f"{self.var_vitesse_num.get():+d}%"
        nom_ia = self.var_nom_ia.get().strip() or "Oscar"
        self.btn_test_voix.config(state="disabled", text="Génération audio...")
        def _fin(ok, msg):
            self.after(0, lambda: self.btn_test_voix.config(state="normal", text="> Tester la voix"))
            if not ok:
                self.after(0, lambda: messagebox.showwarning("Aperçu vocal", msg, parent=self))
        tester_voix_edge_tts(voix, vitesse, nom_ia, on_done=_fin)

    # ==========================================================================
    # ONGLET 3 — PUSHTOTALK ET RACCOURCI CLAVIER
    # ==========================================================================
    def _build_tab3_ptt_clavier(self):
        body = self._creer_page("tab3")

        c1 = self._creer_carte(body, "Raccourci Push-To-Talk (PTT)")
        tk.Label(c1, text="Combinaison clavier PTT (pont VoiceAttack v18)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        row = tk.Frame(c1, bg=PALETTE["card"])
        row.pack(fill="x", pady=(4, 6))
        self.var_ptt = tk.StringVar()
        self.var_ptt.trace_add("write", lambda *_: self._marquer_modifie(2))
        self._entry(row, self.var_ptt, width=28).pack(side="left", ipady=5, padx=(0, 8))
        self.btn_capture_ptt = _bouton(row, "Capturer touche...", self._capturer_ptt)
        self.btn_capture_ptt.pack(side="left", padx=(0, 8))
        _bouton(row, "Défaut (Ctrl+Maj+F9)", lambda: self.var_ptt.set("ctrl+shift+f9")).pack(side="left")

        tk.Label(
            c1,
            text="(i) La configuration du bouton physique PTT (joystick/HOTAS ou clavier) doit être faite dans VoiceAttack\n"
                 "(commandes COM_IA_ON / COM_IA_OFF, Oscar et Terminé). Ce raccourci doit être identique dans VoiceAttack.",
            bg=PALETTE["card"], fg=PALETTE["warn_fg"], font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", pady=(2, 0))

        # Carte 2 : Délais clavier DirectX en millisecondes
        c2 = self._creer_carte(body, "Délais d'injection clavier DirectX (avancé)")
        warn = tk.Frame(c2, bg=PALETTE["warn_bg"], highlightbackground="#7A5220", highlightthickness=1)
        warn.pack(fill="x", pady=(0, 8))
        tk.Label(
            warn, text="Réglages déjà optimisés pour Elite Dangerous. Ne modifiez ces valeurs qu'en cas de touches manquées.",
            bg=PALETTE["warn_bg"], fg=PALETTE["warn_fg"], font=("Segoe UI", 8)
        ).pack(anchor="w", padx=10, pady=5)

        self.vars_delais_ms = {}
        self.lbls_delais_sec = {}
        specs = [
            ("delai_apres_ptt_relachement", "Délai après relâchement PTT", "Pause avant frappe après relâchement du PTT", 5, 500),
            ("delai_frappe_down", "Durée d'appui touche (Down)", "Temps d'enfoncement DirectX d'une touche", 5, 200),
            ("delai_frappe_up", "Pause après relâchement (Up)", "Intervalle minimal entre deux caractères", 5, 200),
            ("delai_ctrl_combinaison", "Délai combinaisons Ctrl+", "Temporisation pour Ctrl+A / Ctrl+V en Dictée", 5, 300),
            ("delai_clipboard_injection", "Délai injection presse-papiers", "Attente de stabilisation avant collage", 5, 300),
        ]
        for cle, titre, desc, mn, mx in specs:
            rf = tk.Frame(c2, bg=PALETTE["card"])
            rf.pack(fill="x", pady=4)
            lf = tk.Frame(rf, bg=PALETTE["card"])
            lf.pack(side="left", fill="x", expand=True)
            tk.Label(lf, text=titre, bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
            tk.Label(lf, text=desc, bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(anchor="w")

            v_ms = tk.IntVar(value=25)
            self.vars_delais_ms[cle] = v_ms
            lbl_s = tk.Label(rf, text="ms (0.025 s)", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), width=14, anchor="w")
            self.lbls_delais_sec[cle] = lbl_s

            def _on_d(c=cle, v=v_ms, ls=lbl_s):
                try:
                    ms = int(v.get())
                    ls.config(text=f"ms ({ms / 1000.0:.3f} s)")
                    self._marquer_modifie(2)
                except Exception:
                    pass

            v_ms.trace_add("write", lambda *_a, fn=_on_d: fn())
            sp = tk.Spinbox(
                rf, from_=mn, to=mx, increment=5, textvariable=v_ms, width=7,
                bg=PALETTE["input"], fg=PALETTE["text"], buttonbackground=PALETTE["btn"],
                relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
            )
            sp.pack(side="right", padx=(6, 0))
            lbl_s.pack(side="right", padx=(8, 0))

    def _capturer_ptt(self):
        self.btn_capture_ptt.config(text="Appuyez sur vos touches...", fg=PALETTE["accent"])
        def _on_key(evt):
            if evt.keysym in ("Control_L", "Control_R", "Shift_L", "Shift_R", "Alt_L", "Alt_R"):
                return
            mods = []
            if evt.state & 0x4:
                mods.append("ctrl")
            if evt.state & 0x1:
                mods.append("shift")
            if evt.state & 0x20000:
                mods.append("alt")
            mods.append(evt.keysym.lower())
            self.var_ptt.set("+".join(mods))
            self.unbind("<KeyPress>")
            self.btn_capture_ptt.config(text="Capturer touche...", fg=PALETTE["text"])
        self.bind("<KeyPress>", _on_key)

    # ==========================================================================
    # ONGLET 4 — HUD OVERLAY (APERÇU LIVE + TEST RÉEL 5 S)
    # ==========================================================================
    def _build_tab4_hud(self):
        body = self._creer_page("tab4")

        c1 = self._creer_carte(body, "Apparence & Typographie")
        split = tk.Frame(c1, bg=PALETTE["card"])
        split.pack(fill="x")
        left = tk.Frame(split, bg=PALETTE["card"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 14))
        right = tk.Frame(split, bg=PALETTE["card"], width=300)
        right.pack(side="right", fill="y")

        self.var_hud_auto = tk.BooleanVar()
        self.var_hud_fg = tk.StringVar(value="#FF7100")
        self.var_hud_bg = tk.StringVar(value="#120904")
        self.var_hud_opac = tk.IntVar(value=72)
        self.var_hud_bord = tk.BooleanVar(value=False)
        self.var_hud_bord_col = tk.StringVar(value="#FF7100")
        self.var_hud_bord_ep = tk.IntVar(value=1)
        self.var_hud_font = tk.StringVar(value="Consolas")
        self.var_hud_size = tk.IntVar(value=12)
        self.var_hud_chars = tk.IntVar(value=25)
        self.var_hud_lines = tk.IntVar(value=10)
        self.var_hud_tilt = tk.BooleanVar(value=False)
        self.var_hud_angle = tk.StringVar(value="3.5")
        self.var_hud_persp = tk.StringVar(value="0.07")

        for v in (
            self.var_hud_auto, self.var_hud_fg, self.var_hud_bg, self.var_hud_opac,
            self.var_hud_bord, self.var_hud_bord_col, self.var_hud_bord_ep,
            self.var_hud_font, self.var_hud_size, self.var_hud_chars, self.var_hud_lines,
            self.var_hud_tilt, self.var_hud_angle, self.var_hud_persp
        ):
            v.trace_add("write", lambda *_: (self._marquer_modifie(3), self._maj_apercu_hud()))

        tk.Checkbutton(
            left, text="Afficher le HUD automatiquement au démarrage", variable=self.var_hud_auto,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 6))

        # Couleurs + opacité
        r_col = tk.Frame(left, bg=PALETTE["card"])
        r_col.pack(fill="x", pady=3)
        self.btn_sw_fg = self._selecteur_couleur(r_col, "Texte :", self.var_hud_fg)
        self.btn_sw_bg = self._selecteur_couleur(r_col, "Fond :", self.var_hud_bg)
        self.lbl_opac = tk.Label(r_col, text="Opacité : 72 %", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold"))
        self.lbl_opac.pack(side="left", padx=(10, 4))
        tk.Scale(
            r_col, from_=20, to=100, orient="horizontal", variable=self.var_hud_opac, showvalue=False,
            length=110, bg=PALETTE["card"], troughcolor=PALETTE["input"], activebackground=PALETTE["accent"], highlightthickness=0
        ).pack(side="left")

        # Bordure
        r_b = tk.Frame(left, bg=PALETTE["card"])
        r_b.pack(fill="x", pady=4)
        tk.Checkbutton(
            r_b, text="Bordure", variable=self.var_hud_bord, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        ).pack(side="left", padx=(0, 8))
        self.btn_sw_bord = self._selecteur_couleur(r_b, "Couleur :", self.var_hud_bord_col)
        tk.Label(r_b, text="Épaisseur :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left", padx=(10, 4))
        tk.Spinbox(r_b, from_=1, to=5, textvariable=self.var_hud_bord_ep, width=4, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left")

        # Police / Taille / Caractères / Lignes
        r_f = tk.Frame(left, bg=PALETTE["card"])
        r_f.pack(fill="x", pady=4)
        tk.Label(r_f, text="Police :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        polices = sorted(set(tkfont.families()))
        ttk.Combobox(r_f, textvariable=self.var_hud_font, values=polices, width=18, style="Dark.TCombobox").pack(side="left", padx=(4, 10))
        tk.Label(r_f, text="Taille :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        tk.Spinbox(r_f, from_=8, to=28, textvariable=self.var_hud_size, width=4, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(4, 10))
        tk.Label(r_f, text="Car/ligne :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        tk.Spinbox(r_f, from_=15, to=80, textvariable=self.var_hud_chars, width=4, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(4, 10))
        tk.Label(r_f, text="Lignes :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        tk.Spinbox(r_f, from_=3, to=30, textvariable=self.var_hud_lines, width=4, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(4, 0))

        # Inclinaison cockpit
        r_t = tk.Frame(left, bg=PALETTE["card"])
        r_t.pack(fill="x", pady=(6, 0))
        tk.Checkbutton(
            r_t, text="Effet inclinaison cockpit", variable=self.var_hud_tilt, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        ).pack(side="left", padx=(0, 10))
        tk.Label(r_t, text="Angle (°) :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._entry(r_t, self.var_hud_angle, width=6).pack(side="left", padx=(4, 10), ipady=2)
        tk.Label(r_t, text="Persp. :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._entry(r_t, self.var_hud_persp, width=6).pack(side="left", padx=(4, 0), ipady=2)

        # Aperçu live à droite + bouton test réel 5 s (hauteur calibrée pour que le bouton soit toujours visible)
        tk.Label(right, text="Aperçu en direct", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.hud_preview_bg = tk.Frame(right, bg="#090C12", highlightbackground=PALETTE["border"], highlightthickness=1, height=104, width=296)
        self.hud_preview_bg.pack(fill="x", pady=(4, 5))
        self.hud_preview_bg.pack_propagate(False)
        self.hud_preview_box = tk.Frame(self.hud_preview_bg, bg="#120904", highlightthickness=0)
        self.hud_preview_box.pack(fill="both", expand=True, padx=10, pady=8)
        self.hud_preview_lbl = tk.Label(
            self.hud_preview_box,
            text="[IA_ELITE] Analyse FSS :\n1. Planète 4 A (320 SL)\n   > 3 signaux bio\nTotal estimé : 95 M Cr",
            bg="#120904", fg="#FF7100", font=("Consolas", 9), justify="left", anchor="nw"
        )
        self.hud_preview_lbl.pack(fill="both", expand=True, padx=6, pady=4)
        self.lbl_hud_tilt_badge = tk.Label(right, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_hud_tilt_badge.pack(anchor="w", pady=(0, 4))
        _bouton(right, "> Tester le HUD à l'écran (10 s)", self._tester_hud_reel, accent=True).pack(fill="x")

        # Carte 2 : Positions mémorisées par vue & Phrases HUD
        c2 = self._creer_carte(body, "Positions mémorisées par vue & Phrases vocales HUD")
        _bouton(c2.master._header_frame, "Réinitialiser positions (80, 120)", self._reset_hud_positions).pack(side="right")

        tk.Label(
            c2,
            text="(i) Valeurs par défaut : en jeu, vous pourrez déplacer librement le HUD à la souris (Ctrl+Alt+Glisser) pour chaque vue, et les nouvelles positions seront mémorisées automatiquement.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), wraplength=820, justify="left"
        ).pack(anchor="w", pady=(0, 8))

        grid_pos = tk.Frame(c2, bg=PALETTE["card"])
        grid_pos.pack(fill="x")
        self.vars_hud_pos = {}
        vues = [
            ("cockpit", "Cockpit (vaisseau / VRS)"),
            ("carte_systeme", "Carte du système"),
            ("carte_galactique", "Carte galactique"),
            ("a_pied", "Mode À pied (Odyssey)"),
        ]
        for idx, (cle, lbl) in enumerate(vues):
            r, col = idx // 2, idx % 2
            cell = tk.Frame(grid_pos, bg=PALETTE["card"])
            cell.grid(row=r, column=col, sticky="w", padx=(0, 40), pady=4)
            tk.Label(cell, text=lbl, bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"), width=24, anchor="w").pack(side="left")
            vx, vy = tk.IntVar(value=80), tk.IntVar(value=120)
            vx.trace_add("write", lambda *_: self._marquer_modifie(3))
            vy.trace_add("write", lambda *_: self._marquer_modifie(3))
            self.vars_hud_pos[cle] = (vx, vy)
            tk.Label(cell, text="X:", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
            tk.Spinbox(cell, from_=0, to=7680, textvariable=vx, width=5, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(2, 8))
            tk.Label(cell, text="Y:", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
            tk.Spinbox(cell, from_=0, to=4320, textvariable=vy, width=5, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(2, 0))

        tk.Frame(c2, bg=PALETTE["border"], height=1).pack(fill="x", pady=(10, 8))
        b_row = tk.Frame(c2, bg=PALETTE["card"])
        b_row.pack(fill="x")
        self.lbl_hud_phrases_info = tk.Label(b_row, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_hud_phrases_info.pack(side="left")
        _bouton(b_row, "Phrases vocales pour afficher / masquer le HUD...", self._ouvrir_popup_phrases_hud).pack(side="right")

    def _selecteur_couleur(self, parent, label, var):
        tk.Label(parent, text=label, bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left", padx=(0, 4))
        sw = tk.Button(
            parent, bg=var.get(), width=2, height=1, relief="flat", cursor="hand2",
            command=lambda v=var: self._choisir_couleur(v)
        )
        sw.pack(side="left", padx=(0, 4))
        self._entry(parent, var, width=9).pack(side="left", padx=(0, 8), ipady=2)
        return sw

    def _choisir_couleur(self, var):
        res = colorchooser.askcolor(color=var.get(), title="Choisir une couleur", parent=self)
        if res and res[1]:
            var.set(res[1].upper())

    @staticmethod
    def _melanger_hex(hex_fg: str, hex_bg: str, alpha: float) -> str:
        """Simule visuellement la transparence alpha d'un fond sur l'arrière-plan spatial."""
        try:
            a = max(0.0, min(1.0, float(alpha)))
            c1 = tuple(int(hex_fg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
            c2 = tuple(int(hex_bg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
            m = tuple(int(round(c1[i] * a + c2[i] * (1.0 - a))) for i in range(3))
            return f"#{m[0]:02X}{m[1]:02X}{m[2]:02X}"
        except Exception:
            return hex_fg

    def _maj_apercu_hud(self):
        fg = self.var_hud_fg.get().strip() or "#FF7100"
        bg = self.var_hud_bg.get().strip() or "#120904"
        bc = self.var_hud_bord_col.get().strip() or "#FF7100"
        try:
            op_pct = int(self.var_hud_opac.get())
            self.lbl_opac.config(text=f"Opacité : {op_pct} %")
            self.btn_sw_fg.config(bg=fg)
            self.btn_sw_bg.config(bg=bg)
            self.btn_sw_bord.config(bg=bc)
            bg_blend = self._melanger_hex(bg, "#090C12", op_pct / 100.0)
            self.hud_preview_box.config(
                bg=bg_blend,
                highlightbackground=bc,
                highlightthickness=int(self.var_hud_bord_ep.get()) if self.var_hud_bord.get() else 0,
            )
            sz = max(7, min(13, int(self.var_hud_size.get()) - 2))
            nb_car = max(15, min(80, int(self.var_hud_chars.get())))
            nb_lig = max(2, min(10, int(self.var_hud_lines.get())))
            brut = (
                f"[{self.var_nom_ia.get() or 'IA_ELITE'}] Analyse FSS : Planète 4 A à 320 SL avec 3 signaux biologiques "
                "(Stratum Tectonicas, Bacterium, Frutexa). Total estimé : 95 millions de crédits."
            )
            lignes = textwrap.wrap(brut, width=nb_car)[:nb_lig]
            self.hud_preview_lbl.config(
                text="\n".join(lignes),
                bg=bg_blend,
                fg=fg,
                font=(self.var_hud_font.get() or "Consolas", sz),
            )
            if self.var_hud_tilt.get():
                self.lbl_hud_tilt_badge.config(
                    text=f"Inclinaison : {self.var_hud_angle.get()}° (persp. {self.var_hud_persp.get()})",
                    fg=PALETTE["accent"],
                )
            else:
                self.lbl_hud_tilt_badge.config(text="Inclinaison cockpit : désactivée", fg=PALETTE["muted"])
        except Exception:
            pass

    def _tester_hud_reel(self):
        """Affiche un véritable overlay transparent 10 s, déplaçable, avec rendu réel de l'inclinaison cockpit."""
        try:
            fg = self.var_hud_fg.get().strip() or "#FF7100"
            bg = self.var_hud_bg.get().strip() or "#120904"
            bc = self.var_hud_bord_col.get().strip() or fg
            op = max(0.2, min(1.0, self.var_hud_opac.get() / 100.0))
            bord = bool(self.var_hud_bord.get())
            ep = max(1, int(self.var_hud_bord_ep.get()))
            pol = self.var_hud_font.get().strip() or "Consolas"
            sz = max(8, int(self.var_hud_size.get()))
            nb_car = max(15, min(80, int(self.var_hud_chars.get())))
            nb_lig = max(3, min(30, int(self.var_hud_lines.get())))
            inclin = bool(self.var_hud_tilt.get())
            try:
                angle = float(self.var_hud_angle.get().replace(",", "."))
            except ValueError:
                angle = 3.5
            try:
                persp = min(0.18, max(0.0, float(self.var_hud_persp.get().replace(",", "."))))
            except ValueError:
                persp = 0.07

            # Position initiale : en bas au centre du paramétreur
            self.update_idletasks()
            x0 = max(20, self.winfo_rootx() + (self.winfo_width() - 360) // 2)
            y0 = max(20, self.winfo_rooty() + self.winfo_height() - 220)

            win = tk.Toplevel(self)
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            win.attributes("-alpha", op)
            win.geometry(f"+{x0}+{y0}")

            drag_state = {"dx": 0, "dy": 0}
            def _start_drag(e):
                drag_state["dx"] = e.x_root - win.winfo_x()
                drag_state["dy"] = e.y_root - win.winfo_y()
            def _do_drag(e):
                nx = e.x_root - drag_state["dx"]
                ny = e.y_root - drag_state["dy"]
                win.geometry(f"+{nx}+{ny}")
                if lbl_pos is not None:
                    lbl_pos.config(text=f"  Déplacer le HUD  •  X:{nx} Y:{ny}")

            lbl_pos = None
            texte_brut = (
                f"[{self.var_nom_ia.get() or 'IA_ELITE'}] Aperçu HUD réel (10 s)\n"
                "Système : Sol — Étoile G (Scoopable)\n"
                "Planète 4 A (320 SL) : 3 signaux bio\n"
                "Stratum Tectonicas : 95 M Cr\n"
                "(Glisser pour déplacer • Clic droit : fermer)"
            )
            lignes = []
            for para in texte_brut.splitlines():
                lignes.extend(textwrap.wrap(para, width=nb_car) or [""])
            lignes = lignes[:nb_lig]

            rendu_incline_ok = False
            if inclin:
                try:
                    import math
                    from PIL import Image, ImageDraw, ImageTk
                    from modules.hud_overlay import (
                        COULEUR_CLE_HEX,
                        _calculer_coeffs_perspective,
                        _charger_police_pil,
                        _hex_vers_rgb,
                    )

                    cle_hex = COULEUR_CLE_HEX
                    cle_rgb = _hex_vers_rgb(cle_hex, (1, 2, 3))
                    bg_rgb = _hex_vers_rgb(bg, (18, 9, 4))
                    fg_rgb = _hex_vers_rgb(fg, (255, 113, 0))
                    bc_rgb = _hex_vers_rgb(bc, fg_rgb)
                    font_pil = _charger_police_pil(pol, int(round(sz * 1.33)))
                    font_bar = _charger_police_pil("Segoe UI", 11)

                    tmp_draw = ImageDraw.Draw(Image.new("RGB", (10, 10)))
                    max_w = max((tmp_draw.textbbox((0, 0), l, font=font_pil)[2] for l in lignes), default=220)
                    line_h = max(16, int(round(sz * 1.65)))
                    pad_x, pad_y = 14, 10
                    bar_h = 22
                    wp = max(250, max_w + 2 * pad_x)
                    hp = max(90, bar_h + len(lignes) * line_h + 2 * pad_y)

                    card = Image.new("RGB", (wp, hp), bg_rgb)
                    d = ImageDraw.Draw(card)
                    # Bande supérieure intégrée DANS la carte (inclinée avec le HUD !)
                    d.rectangle([0, 0, wp - 1, bar_h], fill=(30, 37, 50))
                    d.text((10, 4), "Glisser pour déplacer  •  Clic droit : fermer", font=font_bar, fill=(255, 113, 0))
                    if bord:
                        d.rectangle([0, 0, wp - 1, hp - 1], outline=bc_rgb, width=ep)
                    y_txt = bar_h + pad_y
                    for l in lignes:
                        d.text((pad_x, y_txt), l, font=font_pil, fill=fg_rgb)
                        y_txt += line_h

                    # Géométrie perspective 3D EXACTE de modules/hud_overlay.py
                    persp_x = wp * persp
                    tilt_y = math.tan(math.radians(angle)) * wp * 0.25
                    ms = max(12, int(abs(tilt_y)) + int(persp_x) + 6)
                    wf = int(wp + 2 * ms)
                    hf = int(hp + 2 * ms)

                    pts_src = [(0.0, 0.0), (float(wp), 0.0), (float(wp), float(hp)), (0.0, float(hp))]
                    pts_dst = [
                        (ms + persp_x, ms + max(0.0, tilt_y)),
                        (ms + wp - persp_x * 0.45, ms + max(0.0, -tilt_y)),
                        (ms + wp, ms + hp - max(0.0, tilt_y * 0.6)),
                        (ms, ms + hp),
                    ]
                    coeffs = _calculer_coeffs_perspective(pts_dst, pts_src)
                    warped = card.transform(
                        (wf, hf), Image.Transform.PERSPECTIVE, coeffs,
                        resample=Image.Resampling.BICUBIC, fillcolor=cle_rgb
                    )
                    photo = ImageTk.PhotoImage(warped)
                    win.configure(bg=cle_hex)
                    win.attributes("-transparentcolor", cle_hex)
                    lbl_img = tk.Label(win, image=photo, bg=cle_hex, bd=0, cursor="fleur")
                    lbl_img.image = photo
                    lbl_img.pack()
                    lbl_img.bind("<ButtonPress-1>", _start_drag)
                    lbl_img.bind("<B1-Motion>", _do_drag)
                    lbl_img.bind("<Button-3>", lambda _e: win.destroy())
                    rendu_incline_ok = True
                except Exception:
                    rendu_incline_ok = False

            if not rendu_incline_ok:
                drag_bar = tk.Frame(win, bg="#1E2532", height=22, cursor="fleur")
                drag_bar.pack(fill="x")
                lbl_pos = tk.Label(
                    drag_bar, text=f"  Déplacer le HUD (10 s)  •  X:{x0} Y:{y0}",
                    bg="#1E2532", fg=PALETTE["accent"], font=("Segoe UI", 8, "bold"), cursor="fleur"
                )
                lbl_pos.pack(side="left", pady=2)
                tk.Button(
                    drag_bar, text="×", command=win.destroy, bg="#1E2532", fg=PALETTE["text"],
                    activebackground=PALETTE["danger_bg"], activeforeground=PALETTE["danger_fg"],
                    relief="flat", bd=0, padx=7, cursor="hand2", font=("Segoe UI", 9, "bold")
                ).pack(side="right")
                corps = tk.Frame(
                    win, bg=bg,
                    highlightbackground=bc,
                    highlightthickness=ep if bord else 0,
                )
                corps.pack(fill="both", expand=True)
                lbl_c = tk.Label(
                    corps, text="\n".join(lignes),
                    bg=bg, fg=fg, font=(pol, sz), justify="left", padx=12, pady=10, cursor="fleur"
                )
                lbl_c.pack()
                for w in (drag_bar, lbl_pos, corps, lbl_c):
                    w.bind("<ButtonPress-1>", _start_drag)
                    w.bind("<B1-Motion>", _do_drag)
                    w.bind("<Button-3>", lambda _e: win.destroy())

            win.after(10000, lambda: win.winfo_exists() and win.destroy())
        except Exception as e:
            messagebox.showwarning("Test HUD", f"Impossible d'afficher l'aperçu ({e}).", parent=self)

    def _reset_hud_positions(self):
        for vx, vy in self.vars_hud_pos.values():
            vx.set(80)
            vy.set(120)

    def _ouvrir_popup_phrases_hud(self):
        hud = self.config_mem.setdefault("hud", {})
        def_hud = _CONFIG_DEFAUT["hud"]
        def _valider(aff, masq):
            hud["commandes_afficher"] = aff
            hud["commandes_masquer"] = masq
            self._maj_label_phrases_hud()
            self._marquer_modifie(3)
        DualListPopup(
            self,
            titre="Phrases vocales pour afficher / masquer le HUD (0 jeton)",
            sous_titre="Ajoutez ou supprimez les formulations reconnues directement par IA_Elite (sans appel OpenAI).",
            titre_gauche="Afficher le HUD",
            liste_gauche=hud.get("commandes_afficher", def_hud["commandes_afficher"]),
            defaut_gauche=def_hud["commandes_afficher"],
            titre_droite="Masquer le HUD",
            liste_droite=hud.get("commandes_masquer", def_hud["commandes_masquer"]),
            defaut_droite=def_hud["commandes_masquer"],
            avertissement="(i) Évitez le mot \"ATH\" (réservé à l'affichage natif d'Elite Dangerous) et toute collision avec vos commandes vaisseau.",
            commandes_vaisseau=self.commandes_mem,
            on_validate=_valider,
        )

    def _maj_label_phrases_hud(self):
        hud = self.config_mem.get("hud", {})
        n1 = len(hud.get("commandes_afficher", []))
        n2 = len(hud.get("commandes_masquer", []))
        self.lbl_hud_phrases_info.config(text=f"Phrases vocales 0 jeton : {n1} pour afficher, {n2} pour masquer.")

    # ==========================================================================
    # ONGLET 5 — VISION ET MODE PHOTO
    # ==========================================================================
    def _build_tab5_vision_photo(self):
        body = self._creer_page("tab5")

        c1 = self._creer_carte(body, 'Vision IA ("Regarde...")')
        _bouton(c1.master._header_frame, "Paramètres avancés...", self._ouvrir_popup_vision_avance).pack(side="right")

        self.var_vis_actif = tk.BooleanVar(value=True)
        self.var_vis_moteur = tk.StringVar(value="openai")
        self.var_vis_oa_mod = tk.StringVar(value="gpt-4o-mini")
        self.var_vis_oa_det = tk.StringVar(value="high")
        self.var_vis_ol_mod = tk.StringVar(value="qwen2.5vl:7b")
        self.var_vis_attente = tk.StringVar(value="Je regarde.")
        self.var_vis_codex_j = tk.IntVar(value=30)

        for v in (self.var_vis_actif, self.var_vis_moteur, self.var_vis_oa_mod, self.var_vis_oa_det, self.var_vis_ol_mod, self.var_vis_attente, self.var_vis_codex_j):
            v.trace_add("write", lambda *_: (self._marquer_modifie(4), self._maj_etat_vision_ui()))

        r_top = tk.Frame(c1, bg=PALETTE["card"])
        r_top.pack(fill="x", pady=(0, 8))
        tk.Checkbutton(
            r_top, text="Activer la Vision IA", variable=self.var_vis_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 24))
        tk.Label(r_top, text="Moteur :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        for val, txt in (("openai", "OpenAI (Cloud)"), ("ollama", "Ollama (Local gratuit)")):
            tk.Radiobutton(
                r_top, text=txt, value=val, variable=self.var_vis_moteur, bg=PALETTE["card"], fg=PALETTE["text"],
                selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
            ).pack(side="left", padx=(0, 14))

        # Bloc OpenAI
        self.fr_vis_oa = tk.Frame(c1, bg="#151A24", highlightbackground=PALETTE["accent"], highlightthickness=1)
        self.fr_vis_oa.pack(fill="x", pady=3)
        tk.Label(self.fr_vis_oa, text="OpenAI :", bg="#151A24", fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"), width=9, anchor="w").pack(side="left", padx=(10, 4), pady=8)
        tk.Label(self.fr_vis_oa, text="Modèle :", bg="#151A24", fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._oa_models = self.i18n.get("modeles_openai_vision", [["gpt-4o-mini", "gpt-4o-mini"], ["gpt-4o", "gpt-4o"]])
        self.cb_vis_oa_mod = ttk.Combobox(self.fr_vis_oa, textvariable=self.var_vis_oa_mod, values=[m for m, _ in self._oa_models], width=18, style="Dark.TCombobox")
        self.cb_vis_oa_mod.pack(side="left", padx=(4, 16))
        tk.Label(self.fr_vis_oa, text="Qualité détail :", bg="#151A24", fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self.cb_vis_oa_det = ttk.Combobox(self.fr_vis_oa, textvariable=self.var_vis_oa_det, values=["high", "low", "auto"], state="readonly", width=10, style="Dark.TCombobox")
        self.cb_vis_oa_det.pack(side="left", padx=(4, 10))

        # Bloc Ollama
        self.fr_vis_ol = tk.Frame(c1, bg="#131720", highlightbackground=PALETTE["border"], highlightthickness=1)
        self.fr_vis_ol.pack(fill="x", pady=3)
        tk.Label(self.fr_vis_ol, text="Ollama :", bg="#131720", fg=PALETTE["text"], font=("Segoe UI", 9, "bold"), width=9, anchor="w").pack(side="left", padx=(10, 4), pady=8)
        tk.Label(self.fr_vis_ol, text="Modèle local :", bg="#131720", fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._ol_models = [m for m, _ in self.i18n.get("modeles_ollama_vision", [["qwen2.5vl:7b", ""]])]
        self.cb_vis_ol_mod = ttk.Combobox(self.fr_vis_ol, textvariable=self.var_vis_ol_mod, values=self._ol_models, width=28, style="Dark.TCombobox")
        self.cb_vis_ol_mod.pack(side="left", padx=(4, 12))
        self.btn_test_ol = _bouton(self.fr_vis_ol, "Tester Ollama", self._tester_ollama_async)
        self.btn_test_ol.pack(side="right", padx=10, pady=4)
        self.lbl_stat_ol = tk.Label(self.fr_vis_ol, text="", bg="#131720", fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_stat_ol.pack(side="right", padx=6)

        # Ligne commune Vision
        r_com = tk.Frame(c1, bg=PALETTE["card"])
        r_com.pack(fill="x", pady=(8, 4))
        tk.Label(r_com, text="Phrase d'attente :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self._entry(r_com, self.var_vis_attente, width=22).pack(side="left", padx=(6, 22), ipady=4)
        tk.Label(r_com, text="Mise à jour auto Codex local :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Spinbox(r_com, from_=1, to=365, textvariable=self.var_vis_codex_j, width=5, bg=PALETTE["input"], fg=PALETTE["text"], relief="flat").pack(side="left", padx=(6, 4))
        tk.Label(r_com, text="jours", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")

        a_nvidia, _gpu_lbl = detecter_gpu_nvidia()
        note_vis = "(i) Confidentialité : seule la fenêtre d'Elite Dangerous est capturée (jamais votre bureau Windows)."
        if not a_nvidia:
            note_vis += "  |  Aucun GPU NVIDIA détecté : OpenAI Cloud recommandé pour la Vision."
        tk.Label(
            c1, text=note_vis,
            bg=PALETTE["card"], fg=PALETTE["warn_fg"] if not a_nvidia else PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(4, 0))

        # Carte 2 : Mode Photo
        c2 = self._creer_carte(body, 'Mode Photo automatisé ("Prends une photo")')
        self.var_photo_actif = tk.BooleanVar(value=True)
        self.var_photo_dir = tk.StringVar()
        self.var_photo_ath_verif = tk.BooleanVar(value=True)
        self.var_photo_ath_react = tk.BooleanVar(value=True)
        for v in (self.var_photo_actif, self.var_photo_dir, self.var_photo_ath_verif, self.var_photo_ath_react):
            v.trace_add("write", lambda *_: self._marquer_modifie(4))

        r_p1 = tk.Frame(c2, bg=PALETTE["card"])
        r_p1.pack(fill="x", pady=(0, 6))
        tk.Checkbutton(
            r_p1, text="Activer le Mode Photo", variable=self.var_photo_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 20))
        tk.Label(r_p1, text="(i) Fichiers nommés automatiquement : IA_ELITE_AAAA-MM-JJ_HHhMM.png", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")

        tk.Label(c2, text="Dossier de sauvegarde des photos", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        r_pd = tk.Frame(c2, bg=PALETTE["card"])
        r_pd.pack(fill="x", pady=(2, 8))
        self._entry(r_pd, self.var_photo_dir).pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))
        _bouton(r_pd, "Parcourir...", self._browse_photo_dir).pack(side="left", padx=(0, 6))
        _bouton(r_pd, "Ouvrir", lambda: ouvrir_dossier_explorateur(self.var_photo_dir.get())).pack(side="right")

        r_ath = tk.Frame(c2, bg=PALETTE["card"])
        r_ath.pack(fill="x", pady=(0, 6))
        tk.Checkbutton(
            r_ath, text="Vérifier et masquer l'ATH avant la photo", variable=self.var_photo_ath_verif,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        ).pack(side="left", padx=(0, 24))
        tk.Checkbutton(
            r_ath, text="Réactiver l'ATH automatiquement après la photo", variable=self.var_photo_ath_react,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        ).pack(side="left")

        tk.Frame(c2, bg=PALETTE["border"], height=1).pack(fill="x", pady=(6, 8))
        r_ph = tk.Frame(c2, bg=PALETTE["card"])
        r_ph.pack(fill="x")
        tk.Label(r_ph, text='Phrases de déclenchement ("Regarde..." / "Prends une photo"...) : personnalisables librement.', bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        _bouton(r_ph, "Phrases vocales Vision & Photo...", self._ouvrir_popup_phrases_vision).pack(side="right")

    def _maj_etat_vision_ui(self):
        actif = self.var_vis_actif.get()
        is_oa = self.var_vis_moteur.get() == "openai"
        self.fr_vis_oa.config(highlightbackground=PALETTE["accent"] if (actif and is_oa) else PALETTE["border"])
        self.fr_vis_ol.config(highlightbackground=PALETTE["accent"] if (actif and not is_oa) else PALETTE["border"])
        self.cb_vis_oa_mod.config(state="normal" if (actif and is_oa) else "disabled")
        self.cb_vis_oa_det.config(state="readonly" if (actif and is_oa) else "disabled")
        self.cb_vis_ol_mod.config(state="normal" if (actif and not is_oa) else "disabled")
        self.btn_test_ol.config(state="normal" if (actif and not is_oa) else "disabled")

    def _tester_ollama_async(self):
        url = self.config_mem.get("vision", {}).get("ollama_url", "http://127.0.0.1:11434")
        self.lbl_stat_ol.config(text="Test...", fg=PALETTE["muted"])
        def _run():
            ok, msg, modeles = tester_ollama_local(url)
            def _ui():
                self.lbl_stat_ol.config(text=msg, fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"])
                if modeles:
                    comb = list(dict.fromkeys(self._ol_models + modeles))
                    self.cb_vis_ol_mod["values"] = comb
            self.after(0, _ui)
        threading.Thread(target=_run, daemon=True).start()

    def _browse_photo_dir(self):
        d = filedialog.askdirectory(title="Sélectionnez le dossier de sauvegarde des photos", parent=self)
        if d:
            self.var_photo_dir.set(d)

    def _ouvrir_popup_vision_avance(self):
        vis = self.config_mem.setdefault("vision", {})
        def _valider(maj):
            vis.update(maj)
            self._marquer_modifie(4)
        VisionAdvancedPopup(self, vis, _CONFIG_DEFAUT["vision"], on_validate=_valider)

    def _ouvrir_popup_phrases_vision(self):
        vis = self.config_mem.setdefault("vision", {})
        def_v = _CONFIG_DEFAUT["vision"]
        def _valider(pref, cmds):
            vis["prefixes_analyse"] = pref
            vis["commandes_photo"] = cmds
            self._marquer_modifie(4)
        DualListPopup(
            self,
            titre="Phrases vocales Vision & Mode Photo",
            sous_titre="Personnalisez les déclencheurs d'analyse visuelle et de capture photo.",
            titre_gauche='Déclencheurs Vision ("Regarde...")',
            liste_gauche=vis.get("prefixes_analyse", def_v["prefixes_analyse"]),
            defaut_gauche=def_v["prefixes_analyse"],
            titre_droite='Commandes Mode Photo ("Prends une photo")',
            liste_droite=vis.get("commandes_photo", def_v["commandes_photo"]),
            defaut_droite=def_v["commandes_photo"],
            avertissement="(i) Évitez toute formulation déjà utilisée par une commande vaisseau (ex : commandes_vaisseau.txt).",
            commandes_vaisseau=self.commandes_mem,
            on_validate=_valider,
        )

    # ==========================================================================
    # ONGLET 6 — NAVIGATION PROACTIVE
    # ==========================================================================
    def _build_tab6_navigation(self):
        body = self._creer_page("tab6")

        c1 = self._creer_carte(body, "Annonces automatiques en saut hyperespace")
        self.var_nav_actif = tk.BooleanVar(value=True)
        self.var_nav_arrivee = tk.BooleanVar(value=True)
        self.var_nav_honk = tk.BooleanVar(value=True)
        for v in (self.var_nav_actif, self.var_nav_arrivee, self.var_nav_honk):
            v.trace_add("write", lambda *_: (self._marquer_modifie(5), self._maj_etat_nav_ui()))

        tk.Checkbutton(
            c1, text="Activer la navigation proactive (suivi des sauts FSD et annonces automatiques)", variable=self.var_nav_actif,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 8))
        tk.Frame(c1, bg=PALETTE["border"], height=1).pack(fill="x", pady=(0, 8))
        self.chk_nav_arr = tk.Checkbutton(
            c1, text="Annoncer l'arrivée dans un nouveau système (1re découverte, EDSM, stations) et le retour maison",
            variable=self.var_nav_arrivee, bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        )
        self.chk_nav_arr.pack(anchor="w", padx=18, pady=4)
        self.chk_nav_honk = tk.Checkbutton(
            c1, text="Annoncer le bilan après le coup de klaxon (Honk / Détecteur de découverte)",
            variable=self.var_nav_honk, bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        )
        self.chk_nav_honk.pack(anchor="w", padx=18, pady=4)

        c2 = self._creer_carte(body, 'Système d\'attache ("Système maison")')
        self.var_nav_maison_mode = tk.StringVar(value="auto")
        self.var_nav_maison_nom = tk.StringVar()
        self.var_nav_maison_mode.trace_add("write", lambda *_: (self._marquer_modifie(5), self._maj_etat_nav_ui()))
        self.var_nav_maison_nom.trace_add("write", lambda *_: self._marquer_modifie(5))

        tk.Radiobutton(
            c2, text='Détection automatique ("auto") — utilise votre système de départ / base habituelle',
            value="auto", variable=self.var_nav_maison_mode, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=4)
        tk.Radiobutton(
            c2, text="Système fixe personnalisé :",
            value="custom", variable=self.var_nav_maison_mode, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=4)

        r_sys = tk.Frame(c2, bg=PALETTE["card"])
        r_sys.pack(fill="x", padx=24, pady=(2, 4))
        self.ent_nav_maison = self._entry(r_sys, self.var_nav_maison_nom, width=36)
        self.ent_nav_maison.pack(side="left", ipady=5, padx=(0, 8))
        self.btn_sys_actuel = _bouton(r_sys, "Utiliser mon système actuel", self._detecter_systeme_actuel)
        self.btn_sys_actuel.pack(side="left")

        info = tk.Frame(body, bg="#151B24", highlightbackground=PALETTE["border"], highlightthickness=1)
        info.pack(fill="x")
        tk.Label(
            info, text="(i) 100 % local : la navigation proactive n'envoie rien à OpenAI (0 jeton, réactivité instantanée en vol).",
            bg="#151B24", fg=PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(anchor="w", padx=12, pady=8)

    def _maj_etat_nav_ui(self):
        st_nav = "normal" if self.var_nav_actif.get() else "disabled"
        self.chk_nav_arr.config(state=st_nav)
        self.chk_nav_honk.config(state=st_nav)
        st_cust = "normal" if self.var_nav_maison_mode.get() == "custom" else "disabled"
        self.ent_nav_maison.config(state=st_cust)
        self.btn_sys_actuel.config(state=st_cust)

    def _detecter_systeme_actuel(self):
        infos = detecter_infos_journaux_ed(self.var_path_ed.get().strip())
        if infos["systeme"]:
            self.var_nav_maison_nom.set(infos["systeme"])
        else:
            messagebox.showinfo("Système actuel", "Impossible de lire le système actuel dans les journaux ED.", parent=self)

    # ==========================================================================
    # ONGLET 7 — SYNONYMES ET LANGAGE NATUREL
    # ==========================================================================
    def _build_tab7_synonymes(self):
        body = self._creer_page("tab7")

        # Carte 1 : Synonymes de verbes
        c1 = self._creer_carte(body, "Synonymes de verbes")
        split = tk.Frame(c1, bg=PALETTE["card"])
        split.pack(fill="x")
        self._familles_keys = list(self.i18n.get("familles_verbes", _CONFIG_DEFAUT["synonymes_verbes"]).keys())
        self._famille_active = self._familles_keys[0]

        self.lb_familles = tk.Listbox(
            split, width=26, height=6, bg=PALETTE["input"], fg=PALETTE["text"],
            selectbackground=PALETTE["accent_dim"], selectforeground=PALETTE["accent"],
            relief="flat", highlightthickness=1, highlightbackground=PALETTE["border"],
            font=("Segoe UI", 9), exportselection=False
        )
        self.lb_familles.pack(side="left", fill="y", padx=(0, 12))
        self.lb_familles.bind("<<ListboxSelect>>", self._on_select_famille)

        right = tk.Frame(split, bg=PALETTE["card"])
        right.pack(side="left", fill="both", expand=True)
        self.lbl_famille = tk.Label(right, text="Verbes reconnus :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_famille.pack(anchor="w")
        self.fr_chips = tk.Frame(right, bg=PALETTE["input"], highlightbackground=PALETTE["border"], highlightthickness=1, height=96)
        self.fr_chips.pack(fill="x", pady=(2, 6))
        self.fr_chips.pack_propagate(False)

        add_v = tk.Frame(right, bg=PALETTE["card"])
        add_v.pack(fill="x")
        self.var_new_verbe = tk.StringVar()
        ent_v = self._entry(add_v, self.var_new_verbe)
        ent_v.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))
        ent_v.bind("<Return>", lambda _e: self._ajouter_verbe())
        _bouton(add_v, "+ Ajouter", self._ajouter_verbe).pack(side="right")

        # Carte 2 : Synonymes d'objets
        c2 = self._creer_carte(body, "Synonymes d'objets (remplacements vocaux)")
        tw = tk.Frame(c2, bg=PALETTE["card"])
        tw.pack(fill="x")
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree_obj = ttk.Treeview(tw, columns=("src", "dst"), show="headings", height=5, yscrollcommand=sb.set)
        self.tree_obj.heading("src", text="Si je prononce...")
        self.tree_obj.heading("dst", text="Comprendre le terme cible...")
        self.tree_obj.column("src", width=340)
        self.tree_obj.column("dst", width=340)
        self.tree_obj.pack(side="left", fill="x", expand=True)
        sb.config(command=self.tree_obj.yview)

        add_o = tk.Frame(c2, bg=PALETTE["card"])
        add_o.pack(fill="x", pady=(8, 0))
        self.var_obj_src = tk.StringVar()
        self.var_obj_dst = tk.StringVar()
        self._entry(add_o, self.var_obj_src, width=26).pack(side="left", ipady=4, padx=(0, 6))
        tk.Label(add_o, text="->", bg=PALETTE["card"], fg=PALETTE["muted"]).pack(side="left", padx=4)
        self._entry(add_o, self.var_obj_dst, width=26).pack(side="left", ipady=4, padx=(4, 8))
        _bouton(add_o, "+ Ajouter", self._ajouter_syn_objet).pack(side="left", padx=(0, 6))
        _bouton(add_o, "Supprimer sélection", self._supprimer_syn_objet, danger=True).pack(side="right")

        # Barre Modes texte 0 jeton
        bar_m = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        bar_m.pack(fill="x")
        tk.Label(bar_m, text="Modes texte 0 jeton (Dictée, Épellation, Alphabet phonétique) : réglages avancés.", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left", padx=12, pady=10)
        _bouton(bar_m, "Personnaliser Dictée & Épellation...", self._ouvrir_popup_dictee).pack(side="right", padx=12, pady=6)

    def _rafraichir_tab7(self):
        labels_fam = self.i18n.get("familles_verbes", {})
        syn_v = self.config_mem.setdefault("synonymes_verbes", {})
        self.lb_familles.delete(0, "end")
        for idx, k in enumerate(self._familles_keys):
            n = len(syn_v.get(k, []))
            self.lb_familles.insert("end", f" {labels_fam.get(k, k)} ({n})")
            if k == self._famille_active:
                self.lb_familles.selection_set(idx)
        self._rafraichir_chips_verbes()

        self.tree_obj.delete(*self.tree_obj.get_children())
        for src, dst in sorted(self.config_mem.get("synonymes_objets", {}).items()):
            self.tree_obj.insert("", "end", values=(src, dst))

    def _on_select_famille(self, _evt=None):
        sel = self.lb_familles.curselection()
        if not sel:
            return
        self._famille_active = self._familles_keys[sel[0]]
        self._rafraichir_chips_verbes()

    def _rafraichir_chips_verbes(self):
        for w in self.fr_chips.winfo_children():
            w.destroy()
        labels_fam = self.i18n.get("familles_verbes", {})
        self.lbl_famille.config(text=f"Verbes reconnus pour « {labels_fam.get(self._famille_active, self._famille_active)} » (clic pour retirer) :")
        verbes = self.config_mem.setdefault("synonymes_verbes", {}).setdefault(self._famille_active, [])
        row_f = tk.Frame(self.fr_chips, bg=PALETTE["input"])
        row_f.pack(anchor="w", padx=6, pady=4)
        col_count = 0
        for v in verbes:
            if col_count >= 6:
                row_f = tk.Frame(self.fr_chips, bg=PALETTE["input"])
                row_f.pack(anchor="w", padx=6, pady=2)
                col_count = 0
            tk.Button(
                row_f, text=f"{v}  ×", command=lambda mot=v: self._retirer_verbe(mot),
                bg="#222A38", fg=PALETTE["text"], activebackground=PALETTE["danger_bg"],
                activeforeground=PALETTE["danger_fg"], relief="flat", padx=8, pady=2,
                cursor="hand2", font=("Segoe UI", 8)
            ).pack(side="left", padx=3)
            col_count += 1

    def _ajouter_verbe(self):
        mot = self.var_new_verbe.get().strip().lower()
        if not mot:
            return
        syn_v = self.config_mem.setdefault("synonymes_verbes", {})
        # Alerte conflit inter-familles
        for fk, flist in syn_v.items():
            if fk != self._famille_active and mot in [x.lower() for x in flist]:
                if not messagebox.askyesno(
                    "Conflit de verbe",
                    f"Le verbe « {mot} » existe déjà dans la famille « {fk} ».\nVoulez-vous vraiment l'ajouter ici aussi ?",
                    parent=self,
                ):
                    return
        lst = syn_v.setdefault(self._famille_active, [])
        if mot not in [x.lower() for x in lst]:
            lst.append(mot)
            self.var_new_verbe.set("")
            self._marquer_modifie(6)
            self._rafraichir_tab7()

    def _retirer_verbe(self, mot: str):
        lst = self.config_mem.setdefault("synonymes_verbes", {}).setdefault(self._famille_active, [])
        if mot in lst:
            lst.remove(mot)
            self._marquer_modifie(6)
            self._rafraichir_tab7()

    def _ajouter_syn_objet(self):
        src = self.var_obj_src.get().strip().lower()
        dst = self.var_obj_dst.get().strip().lower()
        if not src or not dst:
            return
        self.config_mem.setdefault("synonymes_objets", {})[src] = dst
        self.var_obj_src.set("")
        self.var_obj_dst.set("")
        self._marquer_modifie(6)
        self._rafraichir_tab7()

    def _supprimer_syn_objet(self):
        sel = self.tree_obj.selection()
        if not sel:
            return
        d = self.config_mem.setdefault("synonymes_objets", {})
        for item in sel:
            src = self.tree_obj.item(item, "values")[0]
            d.pop(src, None)
        self._marquer_modifie(6)
        self._rafraichir_tab7()

    def _ouvrir_popup_dictee(self):
        modes = self.config_mem.setdefault("commandes_modes", {})
        def_modes = _charger_json_complet(BASE_DIR / "config_oscar.json", _CONFIG_DEFAUT).get("commandes_modes", {})
        def _valider(nouveau):
            self.config_mem["commandes_modes"] = nouveau
            self._marquer_modifie(6)
        DicteeEpellationPopup(self, modes, def_modes, self.commandes_mem, on_validate=_valider)

    # ==========================================================================
    # ONGLET 8 — GESTION DES VAISSEAUX
    # ==========================================================================
    def _build_tab8_vaisseaux(self):
        body = self._creer_page("tab8")

        c1 = self._creer_carte(body, "Catalogue des vaisseaux reconnus")
        top = tk.Frame(c1, bg=PALETTE["card"])
        top.pack(fill="x", pady=(0, 8))
        self.var_search_ship = tk.StringVar()
        self.var_search_ship.trace_add("write", lambda *_: self._rafraichir_tab8())
        self._entry(top, self.var_search_ship, width=38).pack(side="left", ipady=4)
        _bouton(top, "Détecter depuis mes journaux ED", self._detecter_vaisseaux_journaux).pack(side="right")

        tw = tk.Frame(c1, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True)
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree_ships = ttk.Treeview(tw, columns=("code", "nom"), show="headings", height=9, yscrollcommand=sb.set)
        self.tree_ships.heading("code", text="Code interne Elite (Journal Ship)")
        self.tree_ships.heading("nom", text="Nom commercial prononcé par le copilote")
        self.tree_ships.column("code", width=280)
        self.tree_ships.column("nom", width=440)
        self.tree_ships.pack(side="left", fill="both", expand=True)
        self.tree_ships.bind("<<TreeviewSelect>>", self._on_select_ship)
        sb.config(command=self.tree_ships.yview)

        c2 = self._creer_carte(body, "Ajouter ou modifier un vaisseau")
        row = tk.Frame(c2, bg=PALETTE["card"])
        row.pack(fill="x")
        self.var_ship_code = tk.StringVar()
        self.var_ship_nom = tk.StringVar()
        tk.Label(row, text="Code interne :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._entry(row, self.var_ship_code, width=22).pack(side="left", padx=(4, 12), ipady=4)
        tk.Label(row, text="Nom prononcé :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._entry(row, self.var_ship_nom, width=28).pack(side="left", padx=(4, 12), ipady=4)
        _bouton(row, "+ Ajouter / MAJ", self._ajouter_ship, accent=True).pack(side="left", padx=(0, 6))
        _bouton(row, "Supprimer", self._supprimer_ship, danger=True).pack(side="right")

        tk.Label(
            c2,
            text='(i) Ce catalogue traduit les modèles techniques Elite. Les noms personnalisés de votre flotte (ex : "Le Déménageur") sont lus automatiquement depuis vos journaux Elite Dangerous.',
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), wraplength=820, justify="left"
        ).pack(anchor="w", pady=(8, 0))

    def _rafraichir_tab8(self, select_code: str | None = None, selectionner: bool = True):
        flt = normaliser_simple(self.var_search_ship.get())
        self.tree_ships.delete(*self.tree_ships.get_children())
        ships = self.config_mem.get("noms_vaisseaux", {})
        cible_item = None
        for code, nom in sorted(ships.items()):
            if flt and flt not in normaliser_simple(code) and flt not in normaliser_simple(nom):
                continue
            item = self.tree_ships.insert("", "end", values=(code, nom))
            if select_code and code == select_code:
                cible_item = item
        if cible_item:
            if selectionner:
                self.tree_ships.selection_set(cible_item)
                self.tree_ships.focus(cible_item)
            self.tree_ships.see(cible_item)

    def _on_select_ship(self, _evt=None):
        sel = self.tree_ships.selection()
        if not sel:
            return
        code, nom = self.tree_ships.item(sel[0], "values")
        self.var_ship_code.set(code)
        self.var_ship_nom.set(nom)

    def _ajouter_ship(self):
        code = self.var_ship_code.get().strip().lower()
        nom = self.var_ship_nom.get().strip()
        if not code or not nom:
            return
        self.config_mem.setdefault("noms_vaisseaux", {})[code] = nom
        self.var_search_ship.set("")
        self.var_ship_code.set("")
        self.var_ship_nom.set("")
        self._marquer_modifie(7)
        self._rafraichir_tab8(select_code=code, selectionner=False)

    def _supprimer_ship(self):
        code = self.var_ship_code.get().strip().lower()
        if code and code in self.config_mem.get("noms_vaisseaux", {}):
            del self.config_mem["noms_vaisseaux"][code]
            self.var_ship_code.set("")
            self.var_ship_nom.set("")
            self._marquer_modifie(7)
            self._rafraichir_tab8()

    def _detecter_vaisseaux_journaux(self):
        infos = detecter_infos_journaux_ed(self.var_path_ed.get().strip())
        connus = {k.lower() for k in self.config_mem.get("noms_vaisseaux", {}).keys()}
        inconnus = sorted(infos["vaisseaux"] - connus)
        if not inconnus:
            messagebox.showinfo(
                "Détection vaisseaux",
                f"{len(infos['vaisseaux'])} vaisseau(x) trouvé(s) dans vos journaux : tous sont déjà connus dans votre catalogue !",
                parent=self,
            )
            return
        premier = inconnus[0]
        self.var_ship_code.set(premier)
        self.var_ship_nom.set(premier.replace("_", " ").title())
        messagebox.showinfo(
            "Nouveau(x) vaisseau(x) détecté(s)",
            "Code(s) interne(s) non répertorié(s) trouvé(s) :\n• " + "\n• ".join(inconnus) +
            f"\n\nLe premier ({premier}) a été pré-rempli ci-dessous : vérifiez son nom commercial puis cliquez sur + Ajouter / MAJ.",
            parent=self,
        )

    # ==========================================================================
    # ONGLET 9 — COMMANDES VAISSEAUX (SANS SYNC_BINDS)
    # ==========================================================================
    def _build_tab9_commandes(self):
        body = self._creer_page("tab9")

        c1 = self._creer_carte(body, "Commandes autorisées (commandes_vaisseau.txt)")
        top = tk.Frame(c1, bg=PALETTE["card"])
        top.pack(fill="x", pady=(0, 8))
        self.var_search_cmd = tk.StringVar()
        self.var_search_cmd.trace_add("write", lambda *_: self._rafraichir_tab9())
        self._entry(top, self.var_search_cmd, width=36).pack(side="left", ipady=4, padx=(0, 10))
        self.var_only_crit = tk.BooleanVar(value=False)
        tk.Checkbutton(
            top, text="Afficher uniquement les critiques", variable=self.var_only_crit,
            command=self._rafraichir_tab9, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        ).pack(side="left")
        self.lbl_count_cmds = tk.Label(top, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_count_cmds.pack(side="right")

        tw = tk.Frame(c1, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True)
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree_cmds = ttk.Treeview(tw, columns=("nom", "secu"), show="headings", height=9, yscrollcommand=sb.set)
        self.tree_cmds.heading("nom", text="Nom exact de la commande (identique à VoiceAttack)")
        self.tree_cmds.heading("secu", text="Niveau de sécurité / État")
        self.tree_cmds.column("nom", width=480)
        self.tree_cmds.column("secu", width=230)
        self.tree_cmds.tag_configure("crit", foreground=PALETTE["danger_fg"])
        self.tree_cmds.tag_configure("absent", foreground="#FF5C5C")
        self.tree_cmds.pack(side="left", fill="both", expand=True)
        self.tree_cmds.bind("<<TreeviewSelect>>", self._on_select_cmd)
        sb.config(command=self.tree_cmds.yview)

        ed = tk.Frame(c1, bg=PALETTE["card"])
        ed.pack(fill="x", pady=(8, 4))
        self.var_cmd_edit = tk.StringVar()
        self.var_cmd_crit = tk.BooleanVar(value=False)
        self._entry(ed, self.var_cmd_edit, width=36).pack(side="left", ipady=4, padx=(0, 10))
        tk.Checkbutton(
            ed, text="Critique (verrou strict)", variable=self.var_cmd_crit,
            bg=PALETTE["card"], fg=PALETTE["danger_fg"], selectcolor=PALETTE["input"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["danger_fg"], font=("Segoe UI", 9)
        ).pack(side="left", padx=(0, 10))
        _bouton(ed, "+ Ajouter / MAJ", self._ajouter_maj_cmd, accent=True).pack(side="left", padx=(0, 6))
        _bouton(ed, "Supprimer", self._supprimer_cmd, danger=True).pack(side="right")

        tk.Label(
            c1, text='(i) Une commande "Critique" exige une formulation explicite pour éviter tout déclenchement accidentel.',
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(anchor="w")

        # Carte 2 : Contrôle lecture seule .vap (sans sync_binds)
        c2 = self._creer_carte(body, "Vérification VoiceAttack (v18 — lecture seule)")
        tk.Label(
            c2,
            text="Chaque commande ci-dessus doit porter le même nom exact que dans votre profil VoiceAttack.\n"
                 "Le contrôle .vap lit votre profil sans jamais le modifier et signale toute commande manquante ou nouvelle.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", pady=(0, 8))
        _bouton(c2, "Vérifier / Importer depuis un .vap...", self._verifier_vap).pack(anchor="w")

    def _rafraichir_tab9(self, select_cmd: str | None = None):
        flt = normaliser_simple(self.var_search_cmd.get())
        only_c = self.var_only_crit.get()
        crits_norm = {normaliser_simple(c) for c in self.config_mem.get("commandes_critiques", [])}
        abs_norm = {normaliser_simple(c) for c in self.commandes_absentes_vap}
        self.tree_cmds.delete(*self.tree_cmds.get_children())
        nb = 0
        cible_item = None
        sel_norm = normaliser_simple(select_cmd) if select_cmd else None
        for cmd in self.commandes_mem:
            cn = normaliser_simple(cmd)
            is_c = cn in crits_norm
            is_abs = cn in abs_norm
            if only_c and not is_c:
                continue
            if flt and flt not in cn:
                continue
            tags = []
            if is_abs:
                secu = "Introuvable dans .vap !"
                tags.append("absent")
            elif is_c:
                secu = "Critique (verrou strict)"
                tags.append("crit")
            else:
                secu = "Standard"
            item = self.tree_cmds.insert("", "end", values=(cmd, secu), tags=tuple(tags))
            if sel_norm and cn == sel_norm:
                cible_item = item
            nb += 1
        self.lbl_count_cmds.config(text=f"{nb} / {len(self.commandes_mem)} commandes")
        if cible_item:
            self.tree_cmds.selection_set(cible_item)
            self.tree_cmds.focus(cible_item)
            self.tree_cmds.see(cible_item)

    def _on_select_cmd(self, _evt=None):
        sel = self.tree_cmds.selection()
        if not sel:
            return
        nom, _ = self.tree_cmds.item(sel[0], "values")
        self.var_cmd_edit.set(nom)
        crits_norm = {normaliser_simple(c) for c in self.config_mem.get("commandes_critiques", [])}
        self.var_cmd_crit.set(normaliser_simple(nom) in crits_norm)

    def _ajouter_maj_cmd(self):
        nom = self.var_cmd_edit.get().strip()
        if not nom:
            return
        cn = normaliser_simple(nom)
        if not any(normaliser_simple(c) == cn for c in self.commandes_mem):
            self.commandes_mem.append(nom)
        crits = self.config_mem.setdefault("commandes_critiques", [])
        crits[:] = [c for c in crits if normaliser_simple(c) != cn]
        if self.var_cmd_crit.get():
            crits.append(nom)
        self.commandes_absentes_vap.discard(nom)
        self.var_search_cmd.set("")
        self._marquer_modifie(8)
        self._rafraichir_tab9(select_cmd=nom)

    def _supprimer_cmd(self):
        nom = self.var_cmd_edit.get().strip()
        if not nom:
            return
        cn = normaliser_simple(nom)
        self.commandes_mem[:] = [c for c in self.commandes_mem if normaliser_simple(c) != cn]
        crits = self.config_mem.setdefault("commandes_critiques", [])
        crits[:] = [c for c in crits if normaliser_simple(c) != cn]
        self.var_cmd_edit.set("")
        self.var_cmd_crit.set(False)
        self._marquer_modifie(8)
        self._rafraichir_tab9()

    def _verifier_vap(self):
        f = filedialog.askopenfilename(
            title="Sélectionnez un profil VoiceAttack (.vap) — lecture seule",
            filetypes=[("Profil VoiceAttack", "*.vap"), ("Tous les fichiers", "*.*")],
            parent=self,
        )
        if not f:
            return
        ok, cmds_vap, msg = extraire_commandes_vap(f)
        if not ok:
            messagebox.showwarning("Lecture .vap", msg, parent=self)
            return
        vap_norm = {normaliser_simple(c): c for c in cmds_vap}
        txt_norm = {normaliser_simple(c): c for c in self.commandes_mem}
        absentes = [c for k, c in txt_norm.items() if k not in vap_norm]
        nouvelles = [c for k, c in vap_norm.items() if k not in txt_norm]

        def _appliquer(a_suppr, a_signaler, a_ajouter):
            suppr_norm = {normaliser_simple(c) for c in a_suppr}
            if suppr_norm:
                self.commandes_mem[:] = [c for c in self.commandes_mem if normaliser_simple(c) not in suppr_norm]
            self.commandes_absentes_vap = set(a_signaler)
            exist_norm = {normaliser_simple(c) for c in self.commandes_mem}
            for n in a_ajouter:
                if normaliser_simple(n) not in exist_norm:
                    self.commandes_mem.append(n)
                    exist_norm.add(normaliser_simple(n))
            if a_suppr or a_ajouter:
                self._marquer_modifie(8)
            self._rafraichir_tab9()

        VapComparePopup(self, Path(f).name, absentes, nouvelles, on_apply=_appliquer)

    # ==========================================================================
    # CHARGEMENT / LECTURE / RÉINITIALISATION / ENREGISTREMENT GLOBAL
    # ==========================================================================
    def _charger_valeurs_dans_ui(self):
        # Tab 1
        self.var_openai.set(self.secrets_mem.get("openai_api_key", ""))
        self.var_edsm.set(self.secrets_mem.get("edsm_api_key", ""))
        self.var_cmdr.set(self.secrets_mem.get("cmdr_name", ""))
        ch = self.secrets_mem.get("chemins", {})
        self.var_path_ed.set(ch.get("dossier_journaux_ed", ""))
        self.var_path_va.set(ch.get("chemin_voiceattack", ""))
        self._maj_badges_chemins()

        # Tab 2
        self.var_nom_ia.set(self.config_mem.get("nom_ia", "Oscar"))
        self.txt_perso.delete("1.0", "end")
        self.txt_perso.insert("1.0", nettoyer_queue_technique_prompt(self.config_mem.get("personnalite_ia", "")))
        self._rafraichir_combo_profils()
        tts = self.config_mem.get("tts", {})
        v_code = tts.get("voix", "fr-FR-HenriNeural")
        match_lbl = next((lbl for c, lbl in self._voix_map if c == v_code), v_code)
        self.var_voix_label.set(match_lbl)
        try:
            vit = int(str(tts.get("vitesse", "+8%")).replace("%", "").replace("+", "").strip())
        except Exception:
            vit = 8
        self.var_vitesse_num.set(max(-30, min(40, vit)))
        self.lbl_vitesse_val.config(text=f"{self.var_vitesse_num.get():+d} %")

        # Tab 3
        self.var_ptt.set(self.config_mem.get("raccourci_ptt", "ctrl+shift+f9"))
        dc = self.config_mem.get("delais_clavier", _CONFIG_DEFAUT["delais_clavier"])
        for cle, var_ms in self.vars_delais_ms.items():
            ms = int(round(float(dc.get(cle, _CONFIG_DEFAUT["delais_clavier"][cle])) * 1000))
            var_ms.set(ms)
            self.lbls_delais_sec[cle].config(text=f"ms ({ms / 1000.0:.3f} s)")

        # Tab 4
        hud = self.config_mem.get("hud", _CONFIG_DEFAUT["hud"])
        self.var_hud_auto.set(bool(hud.get("actif_au_demarrage", False)))
        self.var_hud_fg.set(hud.get("couleur_texte", "#FF7100"))
        self.var_hud_bg.set(hud.get("couleur_fond", "#120904"))
        self.var_hud_opac.set(int(round(float(hud.get("opacite", 0.72)) * 100)))
        self.var_hud_bord.set(bool(hud.get("bordure", False)))
        self.var_hud_bord_col.set(hud.get("couleur_bordure", "#FF7100"))
        self.var_hud_bord_ep.set(int(hud.get("epaisseur_bordure", 1)))
        self.var_hud_font.set(hud.get("police", "Consolas"))
        self.var_hud_size.set(int(hud.get("taille_police", 12)))
        self.var_hud_chars.set(int(hud.get("nb_caracteres_ligne", 25)))
        self.var_hud_lines.set(int(hud.get("nb_lignes_max", 10)))
        self.var_hud_tilt.set(bool(hud.get("inclinaison_cockpit", False)))
        self.var_hud_angle.set(str(hud.get("angle_cockpit_degres", 3.5)))
        self.var_hud_persp.set(str(hud.get("perspective_cockpit", 0.07)))
        pos = hud.get("positions_par_vue", {})
        for cle, (vx, vy) in self.vars_hud_pos.items():
            xy = pos.get(cle, [80, 120])
            vx.set(int(xy[0]))
            vy.set(int(xy[1]))
        self._maj_apercu_hud()
        self._maj_label_phrases_hud()

        # Tab 5
        vis = self.config_mem.get("vision", _CONFIG_DEFAUT["vision"])
        self.var_vis_actif.set(bool(vis.get("actif", False)))
        self.var_vis_moteur.set(vis.get("moteur", "openai"))
        self.var_vis_oa_mod.set(vis.get("modele_openai", "gpt-4o-mini"))
        self.var_vis_oa_det.set(vis.get("detail_openai", "high"))
        self.var_vis_ol_mod.set(vis.get("modele", "qwen2.5vl:7b"))
        self.var_vis_attente.set(vis.get("phrase_attente_analyse", "Je regarde."))
        self.var_vis_codex_j.set(int(vis.get("codex_maj_auto_jours", 30)))
        self.var_photo_actif.set(bool(vis.get("photo_active", True)))
        self.var_photo_dir.set(vis.get("dossier_photos", _CONFIG_DEFAUT["vision"]["dossier_photos"]))
        self.var_photo_ath_verif.set(bool(vis.get("verifier_ath_photo", True)))
        self.var_photo_ath_react.set(bool(vis.get("reactiver_ath_apres_photo", True)))
        self._maj_etat_vision_ui()

        # Tab 6
        nav = self.config_mem.get("navigation_proactive", _CONFIG_DEFAUT["navigation_proactive"])
        self.var_nav_actif.set(bool(nav.get("actif", True)))
        self.var_nav_arrivee.set(bool(nav.get("annoncer_arrivee_systeme", True)))
        self.var_nav_honk.set(bool(nav.get("annoncer_honk", True)))
        sm = str(nav.get("systeme_maison", "auto")).strip()
        if not sm or sm.lower() == "auto":
            self.var_nav_maison_mode.set("auto")
            self.var_nav_maison_nom.set("")
        else:
            self.var_nav_maison_mode.set("custom")
            self.var_nav_maison_nom.set(sm)
        self._maj_etat_nav_ui()

        # Tabs 7, 8, 9
        self._rafraichir_tab7()
        self._rafraichir_tab8()
        self._rafraichir_tab9()

    def _detection_auto_ouverture(self):
        """Recherche automatique préalable des chemins et du CMDR si vides ou invalides."""
        d_ed = os.path.expandvars(self.var_path_ed.get().strip())
        if not d_ed or not os.path.isdir(d_ed):
            trouve = detecter_dossier_journaux_ed()
            if trouve:
                self.var_path_ed.set(trouve)

        if not valider_chemin_voiceattack(self.var_path_va.get().strip()):
            trouve_va = detecter_voiceattack()
            if trouve_va:
                self.var_path_va.set(trouve_va)

        cmdr = self.var_cmdr.get().strip()
        if not cmdr or cmdr in ("Commandant", "VotreNomCommandant"):
            infos = detecter_infos_journaux_ed(self.var_path_ed.get().strip())
            if infos["cmdr"]:
                self.var_cmdr.set(infos["cmdr"])
                self.lbl_stat_cmdr.config(text="● Détecté depuis les journaux ED", fg=PALETTE["success_fg"])

        self._maj_badges_chemins()

    def _collecter_ui_vers_memoire(self):
        # Secrets
        self.secrets_mem["openai_api_key"] = self.var_openai.get().strip()
        self.secrets_mem["edsm_api_key"] = self.var_edsm.get().strip()
        self.secrets_mem["cmdr_name"] = self.var_cmdr.get().strip() or "Commandant"
        self.secrets_mem["chemins"] = {
            "dossier_journaux_ed": self.var_path_ed.get().strip(),
            "chemin_voiceattack": self.var_path_va.get().strip(),
        }

        # Identité & Voix
        self.config_mem["nom_ia"] = self.var_nom_ia.get().strip() or "Oscar"
        self.config_mem["personnalite_ia"] = self.txt_perso.get("1.0", "end").strip()
        self.config_mem["tts"] = {
            "voix": self._extraire_code_voix(),
            "vitesse": f"{self.var_vitesse_num.get():+d}%",
        }

        # PTT & Délais
        self.config_mem["raccourci_ptt"] = self.var_ptt.get().strip() or "ctrl+shift+f9"
        self.config_mem["delais_clavier"] = {
            cle: round(int(var_ms.get()) / 1000.0, 4) for cle, var_ms in self.vars_delais_ms.items()
        }

        # HUD
        hud = self.config_mem.setdefault("hud", {})
        hud["actif_au_demarrage"] = bool(self.var_hud_auto.get())
        hud["couleur_texte"] = self.var_hud_fg.get().strip() or "#FF7100"
        hud["couleur_fond"] = self.var_hud_bg.get().strip() or "#120904"
        hud["opacite"] = round(max(0.2, min(1.0, self.var_hud_opac.get() / 100.0)), 2)
        hud["bordure"] = bool(self.var_hud_bord.get())
        hud["couleur_bordure"] = self.var_hud_bord_col.get().strip() or "#FF7100"
        hud["epaisseur_bordure"] = int(self.var_hud_bord_ep.get())
        hud["police"] = self.var_hud_font.get().strip() or "Consolas"
        hud["taille_police"] = int(self.var_hud_size.get())
        hud["nb_caracteres_ligne"] = int(self.var_hud_chars.get())
        hud["nb_lignes_max"] = int(self.var_hud_lines.get())
        hud["inclinaison_cockpit"] = bool(self.var_hud_tilt.get())
        try:
            hud["angle_cockpit_degres"] = float(self.var_hud_angle.get().replace(",", "."))
        except ValueError:
            hud["angle_cockpit_degres"] = 3.5
        try:
            hud["perspective_cockpit"] = float(self.var_hud_persp.get().replace(",", "."))
        except ValueError:
            hud["perspective_cockpit"] = 0.07
        hud["positions_par_vue"] = {
            cle: [int(vx.get()), int(vy.get())] for cle, (vx, vy) in self.vars_hud_pos.items()
        }

        # Vision & Photo
        vis = self.config_mem.setdefault("vision", {})
        vis["actif"] = bool(self.var_vis_actif.get())
        vis["moteur"] = self.var_vis_moteur.get()
        vis["modele_openai"] = self.var_vis_oa_mod.get().strip() or "gpt-4o-mini"
        vis["detail_openai"] = self.var_vis_oa_det.get().strip() or "high"
        vis["modele"] = self.var_vis_ol_mod.get().strip() or "qwen2.5vl:7b"
        vis["phrase_attente_analyse"] = self.var_vis_attente.get().strip() or "Je regarde."
        vis["codex_maj_auto_jours"] = int(self.var_vis_codex_j.get())
        vis["photo_active"] = bool(self.var_photo_actif.get())
        vis["prefixe_nom_photo"] = "IA_ELITE"
        vis["dossier_photos"] = self.var_photo_dir.get().strip()
        vis["verifier_ath_photo"] = bool(self.var_photo_ath_verif.get())
        vis["reactiver_ath_apres_photo"] = bool(self.var_photo_ath_react.get())

        # Navigation proactive
        self.config_mem["navigation_proactive"] = {
            "actif": bool(self.var_nav_actif.get()),
            "annoncer_arrivee_systeme": bool(self.var_nav_arrivee.get()),
            "annoncer_honk": bool(self.var_nav_honk.get()),
            "systeme_maison": "auto"
            if self.var_nav_maison_mode.get() == "auto" or not self.var_nav_maison_nom.get().strip()
            else self.var_nav_maison_nom.get().strip(),
        }

    def _reinitialiser_onglet_courant(self):
        idx = self._active_tab
        if not messagebox.askyesno("Réinitialiser l'onglet", "Restaurer les valeurs par défaut de cet onglet ?", parent=self):
            return
        self._loading = True
        if idx == 0:
            self.secrets_mem["chemins"] = copy.deepcopy(_SECRETS_DEFAUT["chemins"])
            self._charger_valeurs_dans_ui()
            self._detection_auto_ouverture()
        elif idx == 1:
            self.config_mem["nom_ia"] = "Oscar"
            self.config_mem["tts"] = copy.deepcopy(_CONFIG_DEFAUT["tts"])
            if self.profils_perso:
                self.config_mem["personnalite_ia"] = self.profils_perso[0]["prompt"].replace("{NOM_IA}", "Oscar")
                self.var_profil_sel.set(self.profils_perso[0]["nom"])
            self._charger_valeurs_dans_ui()
            if self.profils_perso:
                self._rafraichir_combo_profils(select_nom=self.profils_perso[0]["nom"])
        elif idx == 2:
            self.config_mem["raccourci_ptt"] = _CONFIG_DEFAUT["raccourci_ptt"]
            self.config_mem["delais_clavier"] = copy.deepcopy(_CONFIG_DEFAUT["delais_clavier"])
            self._charger_valeurs_dans_ui()
        elif idx == 3:
            self.config_mem["hud"] = copy.deepcopy(_CONFIG_DEFAUT["hud"])
            self._charger_valeurs_dans_ui()
        elif idx == 4:
            self.config_mem["vision"] = copy.deepcopy(_CONFIG_DEFAUT["vision"])
            self._charger_valeurs_dans_ui()
        elif idx == 5:
            self.config_mem["navigation_proactive"] = copy.deepcopy(_CONFIG_DEFAUT["navigation_proactive"])
            self._charger_valeurs_dans_ui()
        elif idx == 6:
            self.config_mem["synonymes_verbes"] = copy.deepcopy(_CONFIG_DEFAUT["synonymes_verbes"])
            self.config_mem["synonymes_objets"] = copy.deepcopy(_CONFIG_DEFAUT["synonymes_objets"])
            self._rafraichir_tab7()
        elif idx == 7:
            ref = _charger_json_complet(BASE_DIR / "config_oscar.json", _CONFIG_DEFAUT)
            self.config_mem["noms_vaisseaux"] = copy.deepcopy(ref.get("noms_vaisseaux", {}))
            self._rafraichir_tab8()
        elif idx == 8:
            self.commandes_mem = charger_commandes_vaisseau()
            self.config_mem["commandes_critiques"] = list(_CONFIG_DEFAUT["commandes_critiques"])
            self.commandes_absentes_vap.clear()
            self._rafraichir_tab9()
        self._loading = False
        self._dirty_tabs.discard(idx)
        self._maj_indicateurs_sidebar()
        if not self._dirty_tabs:
            self.lbl_status_global.config(text="", fg=PALETTE["muted"])

    def _verifier_avant_enregistrement(self) -> list[str]:
        problemes = []
        cle = self.var_openai.get().strip()
        if not cle or "VOTRE_CLE" in cle or not cle.startswith("sk-"):
            problemes.append("• Clé API OpenAI manquante ou invalide (doit commencer par sk-...).")
        d_ed = os.path.expandvars(self.var_path_ed.get().strip())
        if not d_ed or not os.path.isdir(d_ed):
            problemes.append("• Dossier des journaux Elite Dangerous introuvable.")
        elif not (glob.glob(os.path.join(d_ed, "Journal.*.log")) or os.path.isfile(os.path.join(d_ed, "Status.json"))):
            problemes.append("• Aucun fichier Journal.*.log ni Status.json trouvé dans le dossier Elite Dangerous.")
        if not valider_chemin_voiceattack(self.var_path_va.get().strip()):
            problemes.append("• Exécutable VoiceAttack.exe introuvable ou invalide.")
        return problemes

    def _enregistrer_tout(self) -> bool:
        problemes = self._verifier_avant_enregistrement()
        if problemes:
            msg = (
                "Attention : certains paramètres indispensables sont manquants ou invalides :\n\n"
                + "\n".join(problemes)
                + "\n\nIA_Elite ne pourra pas fonctionner correctement en l'état.\n"
                "Voulez-vous enregistrer quand même ?"
            )
            if not messagebox.askyesno("Configuration incomplète", msg, icon="warning", parent=self):
                return False

        try:
            self._collecter_ui_vers_memoire()
            ecrire_json_atomique(FICHIER_SECRETS, self.secrets_mem, backup=True)
            ecrire_json_atomique(FICHIER_CONFIG, self.config_mem, backup=True)
            if 8 in self._dirty_tabs or not FICHIER_COMMANDES.exists():
                sauvegarder_commandes_vaisseau(self.commandes_mem)
        except Exception as e:
            messagebox.showerror("Erreur d'enregistrement", f"Impossible d'enregistrer la configuration :\n{e}", parent=self)
            return False

        self._dirty_tabs.clear()
        self._maj_indicateurs_sidebar()
        self.lbl_status_global.config(text="● Configuration enregistrée", fg=PALETTE["success_fg"])
        messagebox.showinfo(
            "Configuration enregistrée",
            "Votre configuration IA_Elite a été enregistrée avec succès (sauvegardes .bak créées).",
            parent=self,
        )
        return True

    def _on_fermer(self):
        if not self._dirty_tabs:
            self.destroy()
            return
        rep = messagebox.askyesnocancel(
            "Modifications non enregistrées",
            "Vous avez des modifications non enregistrées.\nVoulez-vous les enregistrer avant de quitter ?",
            parent=self,
        )
        if rep is True:
            if self._enregistrer_tout():
                self.destroy()
        elif rep is False:
            self.destroy()


def main():
    app = ParametreurIAElite()
    app.mainloop()


if __name__ == "__main__":
    main()
