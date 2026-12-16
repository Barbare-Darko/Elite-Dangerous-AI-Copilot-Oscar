"""Paramétreur graphique Windows pour IA_Elite (v19.2 — Autonome, Multi-IA & Manette Xbox, 10 onglets)."""

import copy
import glob
import json
import os
import textwrap
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, font as tkfont, messagebox, simpledialog, ttk

from modules.binds_guide import charger_hotas_labels, traduire_bouton_humain
from modules.binds_manager import BindsManager, charger_actions_ed
from modules.config_loader import (
    ACCUSE_SCI_ACTIVER_DEFAUT,
    ACCUSE_SCI_DESACTIVER_DEFAUT,
    APP_VERSION_COURTE,
    BASE_DIR,
    COMMANDES_SCI_ACTIVER_DEFAUT,
    COMMANDES_SCI_DESACTIVER_DEFAUT,
    DATA_ROOT,
    FICHIER_ACTIONS_ED,
    FICHIER_CATALOGUE_ED,
    FICHIER_COMMANDES,
    FICHIER_CONFIG,
    FICHIER_HOTAS_LABELS,
    FICHIER_SECRETS,
    PROMPT_SCIENTIFIQUE_DEFAUT,
    _CONFIG_DEFAUT,
    _SECRETS_DEFAUT,
    ecrire_json_atomique,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    charger_commandes_vaisseau,
    charger_i18n_gui,
    charger_personnalites,
    detecter_dossier_journaux_ed,
    detecter_gpu_nvidia,
    detecter_infos_journaux_ed,
    nettoyer_queue_technique_prompt,
    normaliser_simple,
    ollama_est_installe,
    ouvrir_documentation,
    ouvrir_dossier_explorateur,
    sauvegarder_commandes_vaisseau,
    sauvegarder_personnalites,
    tester_cle_edsm,
    tester_cle_gemini,
    tester_cle_openai,
    tester_fournisseur_compat,
    tester_ollama_local,
    tester_voix_edge_tts,
)
from modules.gui_popups import (
    PALETTE,
    DicteeEpellationPopup,
    DualListPopup,
    VisionAdvancedPopup,
    _bouton,
    dialogue_choix_sombre,
)
from modules.hotas_input import HotasListener
from modules.i18n import tr, traduire_arbre_tk, traduire_texte_ui
from modules.tts_engine import (
    VOIX_PIPER_FR,
    etat_tts_local,
    installer_tts_local,
    obtenir_voix_piper_langue,
    synthetiser_et_jouer_apercu_local,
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
    """Fenêtre principale du paramétreur graphique IA_Elite (v19.2)."""

    _FOURNISSEURS_UI = [
        ("openai", "OpenAI"),
        ("gemini", "Google Gemini"),
        ("ollama", "Ollama (local 0 €)"),
        ("mistral", "Mistral AI"),
        ("groq", "Groq"),
        ("openrouter", "OpenRouter"),
        ("custom", "Custom (OpenAI)"),
    ]

    def __init__(self):
        super().__init__()
        self.i18n = charger_i18n_gui()
        self.title(f"IA_Elite {APP_VERSION_COURTE} — {tr('Paramétreur de votre copilote (Autonome)', 'Copilot Settings (Standalone)')}")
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
        traduire_arbre_tk(self)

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
        # Barre de pied de page globale packée EN PREMIER (side="bottom") pour rester TOUJOURS visible même sur les onglets hauts !
        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=56)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")

        _bouton(footer, tr("Réinitialiser cet onglet", "Reset this tab"), self._reinitialiser_onglet_courant).pack(side="left", padx=16, pady=12)
        self.lbl_status_global = tk.Label(footer, text="", bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9))
        self.lbl_status_global.pack(side="left", padx=12)

        _bouton(footer, tr("Enregistrer", "Save"), self._enregistrer_tout, accent=True, width=14).pack(side="right", padx=(6, 16), pady=12)
        _bouton(footer, tr("Annuler", "Cancel"), self._on_fermer, width=11).pack(side="right", padx=6, pady=12)

        # Zone centrale (sidebar + contenu)
        main = tk.Frame(self, bg=PALETTE["bg"])
        main.pack(fill="both", expand=True)

        # Sidebar 10 onglets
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
            "7. Synonymes", "8. Gestion vaisseau", "9. Commandes vaisseaux", "10. IA évoluée"
        ])
        for idx, nom in enumerate(noms_onglets):
            btn = tk.Button(
                self.sidebar, text=f"  {nom}", anchor="w", justify="left",
                command=lambda i=idx: self._afficher_onglet(i),
                bg=PALETTE["sidebar"], fg=PALETTE["muted"],
                activebackground=PALETTE["accent_dim"], activeforeground=PALETTE["accent"],
                relief="flat", bd=0, padx=12, pady=8, cursor="hand2", font=("Segoe UI", 9)
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._sidebar_btns.append(btn)

        # Zone contenu droite
        self.content_area = tk.Frame(main, bg=PALETTE["bg"])
        self.content_area.pack(side="left", fill="both", expand=True)

    def _marquer_modifie(self, tab_idx: int | None = None):
        if self._loading:
            return
        idx = self._active_tab if tab_idx is None else tab_idx
        self._dirty_tabs.add(idx)
        self._maj_indicateurs_sidebar()
        self.lbl_status_global.config(text="• Modifications non enregistrées", fg=PALETTE["accent"])

    def _maj_indicateurs_sidebar(self):
        noms = self.i18n.get("onglets", [f"Onglet {i+1}" for i in range(10)])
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
        if idx == 8:
            try:
                self._rafraichir_tab9()
            except Exception:
                pass
        self._maj_indicateurs_sidebar()

    # ==========================================================================
    # HELPERS DE CONSTRUCTION DE CARTES / EN-TÊTES
    # ==========================================================================
    def _creer_page(self, key_tab: str, scrollable: bool = False) -> tk.Frame:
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
        banner.pack(fill="x", padx=22, pady=(0, 10))
        tk.Label(banner, text=aide_txt, bg="#172230", fg="#A9D1FF", font=("Segoe UI", 9)).pack(
            side="left", padx=12, pady=7
        )
        tk.Button(
            banner, text=f"Ouvrir la doc ({sec})", command=lambda s=sec: self._ouvrir_doc(s),
            bg="#203854", fg=PALETTE["text"], activebackground="#2C4D73", activeforeground=PALETTE["text"],
            relief="flat", padx=10, pady=4, cursor="hand2", font=("Segoe UI", 8, "bold")
        ).pack(side="right", padx=10, pady=5)

        if not scrollable:
            body = tk.Frame(page, bg=PALETTE["bg"])
            body.pack(fill="both", expand=True, padx=22, pady=(0, 10))
            return body

        wrap = tk.Frame(page, bg=PALETTE["bg"])
        wrap.pack(fill="both", expand=True, padx=(22, 10), pady=(0, 8))
        canvas = tk.Canvas(wrap, bg=PALETTE["bg"], highlightthickness=0, bd=0)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y", padx=(4, 0))
        canvas.pack(side="left", fill="both", expand=True)

        body = tk.Frame(canvas, bg=PALETTE["bg"])
        win_id = canvas.create_window((0, 0), window=body, anchor="nw")
        sb_visible = {"v": True}

        def _maj_visibilite_sb():
            besoin = body.winfo_reqheight() > max(1, canvas.winfo_height()) + 2
            if besoin and not sb_visible["v"]:
                sb.pack(side="right", fill="y", padx=(4, 0), before=canvas)
                sb_visible["v"] = True
            elif not besoin and sb_visible["v"]:
                sb.pack_forget()
                sb_visible["v"] = False
                canvas.yview_moveto(0.0)

        def _sync_scroll(_e=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            _maj_visibilite_sb()

        def _sync_width(e):
            canvas.itemconfigure(win_id, width=e.width)
            _maj_visibilite_sb()

        def _on_wheel(e):
            if body.winfo_reqheight() > canvas.winfo_height() + 2:
                canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

        body.bind("<Configure>", _sync_scroll)
        canvas.bind("<Configure>", _sync_width)

        def _bind_wheel(_e):
            canvas.bind_all("<MouseWheel>", _on_wheel)

        def _unbind_wheel(_e):
            canvas.unbind_all("<MouseWheel>")

        wrap.bind("<Enter>", _bind_wheel)
        wrap.bind("<Leave>", _unbind_wheel)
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
        self._build_tab10_ia_evoluee()

    # ==========================================================================
    # ONGLET 1 — CLÉS API ET CHEMINS PROGRAMMES
    # ==========================================================================
    def _build_tab1_cles_chemins(self):
        body = self._creer_page("tab1")

        # Carte 1 : Compte Commandant & EDSM (les clés IA Multi-fournisseurs sont configurées directement sur Onglets 2 & 10)
        c1 = self._creer_carte(body, "Compte Commandant & Clé EDSM")

        # Variables partagées entre Onglet 2 (Copilote) et Onglet 10 (Officier Scientifique)
        self.var_openai = tk.StringVar()
        self.var_gemini = tk.StringVar()
        self.var_mistral = tk.StringVar()
        self.var_groq = tk.StringVar()
        self.var_openrouter = tk.StringVar()
        self.var_custom_llm_key = tk.StringVar()
        self.var_ollama_llm_url = tk.StringVar(value="http://127.0.0.1:11434")
        self.var_custom_llm_url = tk.StringVar()
        self.var_edsm = tk.StringVar()
        self.var_cmdr = tk.StringVar()
        for v in (self.var_edsm, self.var_cmdr):
            v.trace_add("write", lambda *_: self._marquer_modifie(0))
        for v in (
            self.var_openai, self.var_gemini, self.var_mistral, self.var_groq,
            self.var_openrouter, self.var_custom_llm_key, self.var_ollama_llm_url,
            self.var_custom_llm_url,
        ):
            v.trace_add("write", lambda *_: self._marquer_modifie())

        self.lbl_stat_edsm = self._ligne_champ_tab1(
            c1, "Clé API EDSM (optionnel)", self.var_edsm, secret=True,
            btn_action=("Tester EDSM", self._tester_edsm_async)
        )
        self.lbl_stat_cmdr = self._ligne_champ_tab1(
            c1, "Nom de Commandant (CMDR) (optionnel)", self.var_cmdr, secret=False,
            btn_action=("Détecter", self._detecter_cmdr)
        )

        # Encart d'orientation vers les Onglets 2 & 10 pour les clés API IA
        note_ia = tk.Frame(c1, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        note_ia.pack(fill="x", pady=(8, 0))
        tk.Label(
            note_ia,
            text="ℹ  Les fournisseurs IA et leurs clés API / URLs (OpenAI, Google Gemini, Ollama local 0 €, Mistral, Groq, OpenRouter, Custom)\n"
                 "    se configurent et se testent directement sur l'onglet 2 (Personnalisation Copilote) et l'onglet 10 (Officier Scientifique).",
            bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left",
        ).pack(side="left", padx=10, pady=7)

        # Carte 2 : Chemins programmes
        c2 = self._creer_carte(body, "Chemins des programmes et dossiers")
        self.var_path_ed = tk.StringVar()
        self.var_path_ed.trace_add("write", lambda *_: (self._marquer_modifie(0), self._maj_badges_chemins()))

        self.lbl_stat_ed = self._ligne_chemin_tab1(
            c2, "Dossier des journaux Elite Dangerous *", self.var_path_ed,
            on_auto=self._auto_path_ed, on_browse=self._browse_path_ed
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

    def _tester_openai_async(self):
        cle = self.var_openai.get().strip()
        self.lbl_stat_openai.config(text="Test en cours...", fg=PALETTE["muted"])
        def _run():
            ok, msg = tester_cle_openai(cle)
            self.after(0, lambda: self.lbl_stat_openai.config(
                text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
            ))
        threading.Thread(target=_run, daemon=True).start()

    def _tester_gemini_async(self):
        cle = self.var_gemini.get().strip()
        self.lbl_stat_gemini.config(text="Test en cours...", fg=PALETTE["muted"])
        def _run():
            ok, msg, modeles = tester_cle_gemini(cle)
            def _fin():
                self.lbl_stat_gemini.config(
                    text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
                )
                if ok and modeles:
                    ex = self._modeles_par_fournisseur.get("gemini", [])
                    connus = {c for c, _ in ex}
                    enrichis = list(ex)
                    for m in modeles:
                        if m not in connus:
                            enrichis.append([m, f"{m}  (détecté sur votre clé Gemini)"])
                    self._modeles_par_fournisseur["gemini"] = enrichis
                    self._rafraichir_combos_modeles_llm()
            self.after(0, _fin)
        threading.Thread(target=_run, daemon=True).start()

    def _ouvrir_autres_cles_ia(self):
        """Pop-up sombre pour configurer Mistral, Groq, OpenRouter, Ollama local et serveur Custom."""
        win = tk.Toplevel(self)
        win.title("Autres fournisseurs IA (Multi-IA)")
        win.configure(bg=PALETTE["bg"])
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        activer_barre_titre_sombre(win)

        hdr = tk.Frame(win, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="Autres fournisseurs IA (optionnels)",
            bg=PALETTE["sidebar"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", padx=16, pady=(10, 2))
        tk.Label(
            hdr,
            text="Les clés sont stockées uniquement dans secrets.json. Ollama local fonctionne à 0 € sur 127.0.0.1.",
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 8),
        ).pack(anchor="w", padx=16, pady=(0, 8))
        tk.Frame(win, bg=PALETTE["accent"], height=2).pack(fill="x")

        foot = tk.Frame(win, bg=PALETTE["sidebar"])
        foot.pack(fill="x", side="bottom")
        _bouton(foot, "Fermer", win.destroy, accent=True).pack(side="right", padx=14, pady=10)

        body = tk.Frame(win, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=16, pady=10)

        def _row_key(titre, var, secret=True, test_fn=None):
            f_hdr = tk.Frame(body, bg=PALETTE["bg"])
            f_hdr.pack(fill="x", pady=(6, 1))
            tk.Label(f_hdr, text=titre, bg=PALETTE["bg"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
            st = tk.Label(f_hdr, text="", bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 8))
            st.pack(side="right")
            r = tk.Frame(body, bg=PALETTE["bg"])
            r.pack(fill="x", pady=(0, 2))
            e = self._entry(r, var, show="•" if secret else "")
            e.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))
            if secret:
                def _tg(ent=e):
                    h = ent.cget("show") == "•"
                    ent.config(show="" if h else "•")
                    b_o.config(text="Masquer" if h else "Afficher")
                b_o = _bouton(r, "Afficher", _tg)
                b_o.pack(side="left", padx=(0, 6))
            if test_fn:
                _bouton(r, "Tester", lambda s=st: test_fn(s)).pack(side="right")

        def _test_compat_async(url, var_cle, lbl_st):
            lbl_st.config(text="Test...", fg=PALETTE["muted"])
            def _run():
                ok, msg = tester_fournisseur_compat(url, var_cle.get().strip())
                win.after(0, lambda: win.winfo_exists() and lbl_st.config(
                    text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
                ))
            threading.Thread(target=_run, daemon=True).start()

        def _test_ollama_llm_async(lbl_st):
            lbl_st.config(text="Test...", fg=PALETTE["muted"])
            def _run():
                ok, msg, mods = tester_ollama_local(self.var_ollama_llm_url.get().strip())
                def _fin():
                    if not win.winfo_exists():
                        return
                    lbl_st.config(text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"])
                    if ok and mods:
                        self._modeles_par_fournisseur["ollama"] = [[m, f"{m}  (installé sur Ollama local)"] for m in mods]
                        self._rafraichir_combos_modeles_llm()
                win.after(0, _fin)
            threading.Thread(target=_run, daemon=True).start()

        _row_key("Clé API Mistral AI", self.var_mistral, True, lambda s: _test_compat_async("https://api.mistral.ai/v1", self.var_mistral, s))
        _row_key("Clé API Groq", self.var_groq, True, lambda s: _test_compat_async("https://api.groq.com/openai/v1", self.var_groq, s))
        _row_key("Clé API OpenRouter", self.var_openrouter, True, lambda s: _test_compat_async("https://openrouter.ai/api/v1", self.var_openrouter, s))
        _row_key("URL Ollama local (127.0.0.1 uniquement)", self.var_ollama_llm_url, False, _test_ollama_llm_async)
        _row_key("URL Serveur Custom compatible OpenAI (ex: https://.../v1)", self.var_custom_llm_url, False)
        _row_key("Clé API Serveur Custom (optionnel)", self.var_custom_llm_key, True, lambda s: _test_compat_async(self.var_custom_llm_url.get().strip(), self.var_custom_llm_key, s))

        win.update_idletasks()
        w, h = 640, 480
        x = self.winfo_rootx() + max(20, (self.winfo_width() - w) // 2)
        y = self.winfo_rooty() + max(20, (self.winfo_height() - h) // 2)
        win.geometry(f"{w}x{h}+{x}+{y}")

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

    # ==========================================================================
    # ONGLET 2 — IDENTITÉ, PERSONNALITÉ ET VOIX
    # ==========================================================================
    def _build_tab2_identite_voix(self):
        body = self._creer_page("tab2", scrollable=True)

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
            text="(i) Le nom d'appel sert aussi de mot d'éveil si vous activez le mode Mains libres (onglet PTT).",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(2, 6))

        hdr_p = tk.Frame(c1, bg=PALETTE["card"])
        hdr_p.pack(fill="x")
        tk.Label(hdr_p, text="Description de la personnalité (prompt système)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        _bouton(hdr_p, "Restaurer texte par défaut", self._restaurer_prompt_defaut).pack(side="right")

        self.txt_perso = tk.Text(
            c1, height=4, wrap="word", bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        )
        self.txt_perso.pack(fill="x", pady=(4, 6))
        self.txt_perso.bind("<KeyRelease>", lambda _e: self._marquer_modifie(1))

        # Modèle LLM Copilote standard (vol quotidien — Multi-IA)
        self._llm_map = self.i18n.get("modeles_openai_cerveau", [
            ["gpt-4o-mini", "gpt-4o-mini  (recommandé — rapide & ultra-économe — ~100-200 h / 1 €)"],
            ["gpt-4.1-mini", "gpt-4.1-mini  (malin, un peu plus lent — ~30-40 h / 1 €)"],
            ["gpt-4.1", "gpt-4.1  (expert tactique & science — ~6-10 h / 1 €)"],
            ["gpt-5-mini", "gpt-5-mini  (raisonnement avancé — ~45-60 h / 1 €)"],
            ["gpt-5", "gpt-5  (raisonnement maximal — ~8-12 h / 1 €)"],
        ])
        self._modeles_par_fournisseur = copy.deepcopy(self.i18n.get("modeles_par_fournisseur", {
            "openai": self._llm_map,
            "gemini": [["gemini-3.5-flash-lite", "gemini-3.5-flash-lite  (rapide & économe)"], ["gemini-3.8-flash", "gemini-3.8-flash  (expert)"]],
            "ollama": [["qwen2.5:7b", "qwen2.5:7b  (local 0 €)"]],
            "mistral": [["mistral-small-latest", "mistral-small-latest"]],
            "groq": [["llama-3.1-8b-instant", "llama-3.1-8b-instant"]],
            "openrouter": [["openai/gpt-4o-mini", "openai/gpt-4o-mini"]],
            "custom": [["gpt-4o-mini", "gpt-4o-mini"]],
        }))
        llm_std_row = tk.Frame(c1, bg=PALETTE["card"])
        llm_std_row.pack(fill="x", pady=(0, 4))
        tk.Label(
            llm_std_row, text="Cerveau IA standard :",
            bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 8))
        self.var_fourn_std_label = tk.StringVar(value="OpenAI")
        self.cb_fourn_std = ttk.Combobox(
            llm_std_row, textvariable=self.var_fourn_std_label,
            values=[lbl for _, lbl in self._FOURNISSEURS_UI],
            state="readonly", width=18, style="Dark.TCombobox",
        )
        self.cb_fourn_std.pack(side="left", padx=(0, 8), ipady=2)
        self.cb_fourn_std.bind("<<ComboboxSelected>>", lambda _e: self._sur_changement_fournisseur("std"))

        self.var_llm_std_label = tk.StringVar()
        self.cb_llm_std = ttk.Combobox(
            llm_std_row, textvariable=self.var_llm_std_label,
            values=[lbl for _, lbl in self._modeles_par_fournisseur.get("openai", self._llm_map)],
            style="Dark.TCombobox",
        )
        self.cb_llm_std.pack(side="left", fill="x", expand=True, ipady=2)
        self.cb_llm_std.bind("<<ComboboxSelected>>", lambda _e: self._marquer_modifie(1))
        self.var_llm_std_label.trace_add("write", lambda *_: self._marquer_modifie(1))

        # Clé API / URL dynamique liée au fournisseur choisi pour le Copilote standard
        self._bloc_cle_std = self._creer_bloc_cle_api_llm(c1, "std")

        tk.Label(
            c1,
            text="(i) Ordres cockpit directs à 0 jeton. Choisissez OpenAI, Gemini, Ollama (local 0 €)... Pour le 2e copilote + Recherche Web, voir l'onglet 10.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(anchor="w")

        # Carte 2 : Voix francophone (Choix Microsoft Edge-TTS Cloud OU Piper TTS 100 % Local)
        c2 = self._creer_carte(body, "Voix de synthèse francophone (Edge-TTS Cloud ou Piper Local)")
        self.var_tts_moteur = tk.StringVar(value="edge")
        self._voix_map = self.i18n.get("voix_fr", [["fr-FR-HenriNeural", "fr-FR-HenriNeural (Homme — France)"]])
        self._voix_locales_map = [[k, meta["label"]] for k, meta in obtenir_voix_piper_langue().items()]
        self._voix_edge_sel = "fr-FR-HenriNeural"
        self._voix_locale_sel = "fr_FR-tom-medium"

        r_mot = tk.Frame(c2, bg=PALETTE["card"])
        r_mot.pack(fill="x", pady=(0, 6))
        tk.Label(r_mot, text="Moteur vocal :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 10))
        tk.Radiobutton(
            r_mot, text="Microsoft Edge-TTS (Cloud, gratuit)", value="edge", variable=self.var_tts_moteur,
            command=self._sur_changement_moteur_tts,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 14))
        tk.Radiobutton(
            r_mot, text="Piper TTS Local (Hors-ligne, < 150 ms, 0 VRAM)", value="local", variable=self.var_tts_moteur,
            command=self._sur_changement_moteur_tts,
            bg=PALETTE["card"], fg="#4CE08A", selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        v_row = tk.Frame(c2, bg=PALETTE["card"])
        v_row.pack(fill="x", pady=(0, 4))
        self.var_voix_label = tk.StringVar()
        self.cb_voix = ttk.Combobox(
            v_row, textvariable=self.var_voix_label,
            values=[lbl for _, lbl in self._voix_map], style="Dark.TCombobox"
        )
        self.cb_voix.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=3)
        self.cb_voix.bind("<<ComboboxSelected>>", self._sur_selection_voix_tts)
        self.btn_dl_tts_local = _bouton(v_row, "⬇ Installer voix locale", self._installer_tts_local_async)
        self.btn_test_voix = _bouton(v_row, "> Tester la voix", self._tester_voix, accent=True)
        self.btn_test_voix.pack(side="right")

        self.lbl_stat_tts_local = tk.Label(
            c2, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w",
        )
        self.lbl_stat_tts_local.pack(fill="x", pady=(0, 4))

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

    def _extraire_code_voix(self, moteur: str | None = None) -> str:
        mot = (moteur or self.var_tts_moteur.get() or "edge").strip().lower()
        val = self.var_voix_label.get().strip()
        table = self._voix_locales_map if mot == "local" else self._voix_map
        for code, lbl in table:
            if val == lbl or val == code:
                return code
        if val:
            return val.split()[0]
        return "fr_FR-tom-medium" if mot == "local" else "fr-FR-HenriNeural"

    def _sur_selection_voix_tts(self, _evt=None):
        mot = self.var_tts_moteur.get()
        code = self._extraire_code_voix(mot)
        if mot == "local":
            self._voix_locale_sel = code
        else:
            self._voix_edge_sel = code
        self._maj_etat_tts_ui()
        self._marquer_modifie(1)

    def _sur_changement_moteur_tts(self):
        mot = self.var_tts_moteur.get()
        table = self._voix_locales_map if mot == "local" else self._voix_map
        cible = self._voix_locale_sel if mot == "local" else self._voix_edge_sel
        self.cb_voix.config(values=[lbl for _, lbl in table])
        self.var_voix_label.set(next((lbl for c, lbl in table if c == cible), table[0][1]))
        self._maj_etat_tts_ui()
        self._marquer_modifie(1)

    def _maj_etat_tts_ui(self):
        mot = self.var_tts_moteur.get()
        if mot == "local":
            vid = self._extraire_code_voix("local")
            st = etat_tts_local(vid)
            if st["pret"]:
                self.btn_dl_tts_local.pack_forget()
                self.lbl_stat_tts_local.config(
                    text=f"● Piper TTS local prêt ({vid}) — synthèse hors-ligne < 150 ms, 0 VRAM.",
                    fg=PALETTE["success_fg"],
                )
            else:
                self.btn_dl_tts_local.pack(side="right", padx=(0, 6))
                manque = "moteur Piper (21 Mo) + voix (~60 Mo)" if not st["moteur_ok"] else f"voix {vid} (~60 Mo)"
                self.lbl_stat_tts_local.config(
                    text=f"⚠ À télécharger une seule fois : {manque} (repli auto sur Edge-TTS en attendant).",
                    fg=PALETTE["warn_fg"],
                )
        else:
            self.btn_dl_tts_local.pack_forget()
            self.lbl_stat_tts_local.config(
                text="(i) Voix Microsoft Edge-TTS via Internet. Passez sur « Piper TTS Local » pour supprimer les délais serveur.",
                fg=PALETTE["muted"],
            )

    def _installer_tts_local_async(self):
        vid = self._extraire_code_voix("local")
        self.btn_dl_tts_local.config(state="disabled", text="Téléchargement...")
        self.btn_test_voix.config(state="disabled")
        self.lbl_stat_tts_local.config(text="Préparation du téléchargement Piper...", fg="#7EC8FF")

        def _on_st(msg):
            self.after(0, lambda m=msg: self.winfo_exists() and self.lbl_stat_tts_local.config(text=f"⏳ {m}", fg="#7EC8FF"))

        def _run():
            ok, msg = installer_tts_local(vid, on_status=_on_st)
            def _fin():
                if not self.winfo_exists():
                    return
                self.btn_dl_tts_local.config(state="normal", text="⬇ Installer voix locale")
                self.btn_test_voix.config(state="normal")
                self._maj_etat_tts_ui()
                if ok:
                    self.lbl_stat_tts_local.config(text=f"● {msg} Cliquez sur « Tester la voix » !", fg=PALETTE["success_fg"])
                else:
                    self.lbl_stat_tts_local.config(text=f"⛔ {msg}", fg=PALETTE["danger_fg"])
            self.after(0, _fin)

        threading.Thread(target=_run, daemon=True).start()

    def _on_vitesse_change(self, val):
        n = int(float(val))
        self.lbl_vitesse_val.config(text=f"{n:+d} %")
        self._marquer_modifie(1)

    def _tester_voix(self):
        mot = self.var_tts_moteur.get()
        vitesse = f"{self.var_vitesse_num.get():+d}%"
        nom_ia = self.var_nom_ia.get().strip() or "Oscar"
        if mot == "local":
            vid = self._extraire_code_voix("local")
            if not etat_tts_local(vid)["pret"]:
                self._installer_tts_local_async()
                return
            self.btn_test_voix.config(state="disabled", text="Synthèse locale...")
            phrase = f"Systèmes en ligne, Commandant. {nom_ia} vous parle désormais en synthèse vocale locale ultra-rapide."
            def _run_loc():
                try:
                    ok, msg = synthetiser_et_jouer_apercu_local(vid, vitesse, phrase)
                except Exception as e:
                    ok, msg = False, str(e)
                def _fin_loc():
                    if not self.winfo_exists():
                        return
                    self.btn_test_voix.config(state="normal", text="> Tester la voix")
                    if ok:
                        self.lbl_stat_tts_local.config(text=f"● {msg} ({vid})", fg=PALETTE["success_fg"])
                    else:
                        dialogue_choix_sombre(
                            self,
                            titre="Aperçu vocal local",
                            entete="⚠ Synthèse locale interrompue",
                            message=msg,
                            boutons=[("ok", "OK", "accent")],
                            couleur_entete="#FFC857",
                            largeur=480,
                        )
                self.after(0, _fin_loc)
            threading.Thread(target=_run_loc, daemon=True).start()
            return

        voix = self._extraire_code_voix("edge")
        self.btn_test_voix.config(state="disabled", text="Génération audio...")
        def _fin(ok, msg):
            self.after(0, lambda: self.winfo_exists() and self.btn_test_voix.config(state="normal", text="> Tester la voix"))
            if not ok:
                self.after(0, lambda: messagebox.showwarning("Aperçu vocal", msg, parent=self))
        tester_voix_edge_tts(voix, vitesse, nom_ia, on_done=_fin)

    # ==========================================================================
    # ONGLET 3 — PUSHTOTALK HOTAS NATIF (V19), CLAVIER SECOURS & MAINS LIBRES
    # ==========================================================================
    def _build_tab3_ptt_clavier(self):
        body = self._creer_page("tab3", scrollable=True)

        c1 = self._creer_carte(body, "Déclenchement micro (Push-To-Talk HOTAS)")

        # 1. Boutons HOTAS / Manette Xbox natifs (DirectInput 8 + XInput)
        self.var_ptt_hotas_actif = tk.BooleanVar(value=True)
        self.var_ptt_hotas_dev = tk.StringVar()
        self.var_ptt_hotas_key = tk.StringVar()
        self.var_ptt_hotas_mod_dev = tk.StringVar()
        self.var_ptt_hotas_mod_key = tk.StringVar()
        self.var_ptt_hotas_dev2 = tk.StringVar()
        self.var_ptt_hotas_key2 = tk.StringVar()
        self.var_ptt_hotas_mod_dev2 = tk.StringVar()
        self.var_ptt_hotas_mod_key2 = tk.StringVar()
        self.var_ptt_mode = tk.StringVar(value="hold")
        self.var_ptt_ml_actif = tk.BooleanVar(value=False)

        for v in (self.var_ptt_hotas_actif, self.var_ptt_hotas_dev, self.var_ptt_hotas_key,
                  self.var_ptt_hotas_mod_dev, self.var_ptt_hotas_mod_key,
                  self.var_ptt_hotas_dev2, self.var_ptt_hotas_key2,
                  self.var_ptt_hotas_mod_dev2, self.var_ptt_hotas_mod_key2,
                  self.var_ptt_mode, self.var_ptt_ml_actif):
            v.trace_add("write", lambda *_: self._marquer_modifie(2))

        tk.Checkbutton(
            c1, text="Activer le Push-To-Talk natif sur HOTAS / Joystick / Manette Xbox (recommandé)",
            variable=self.var_ptt_hotas_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        r_hotas = tk.Frame(c1, bg=PALETTE["card"])
        r_hotas.pack(fill="x", pady=(0, 4))
        tk.Label(
            r_hotas, text="Principal :", bg=PALETTE["card"], fg=PALETTE["muted"],
            font=("Segoe UI", 9, "bold"), width=11, anchor="w",
        ).pack(side="left")
        self.lbl_ptt_hotas = tk.Label(
            r_hotas, text="Aucun bouton HOTAS configuré", bg="#0F1319", fg="#7EC8FF",
            font=("Consolas", 9, "bold"), padx=10, pady=5, anchor="w", width=41,
        )
        self.lbl_ptt_hotas.pack(side="left", padx=(0, 8))
        self.btn_cap_hotas = _bouton(r_hotas, "● Capturer...", lambda: self._capturer_ptt_hotas(1), accent=True)
        self.btn_cap_hotas.pack(side="left", padx=(0, 6))
        _bouton(r_hotas, "Effacer", lambda: self._effacer_ptt_hotas(1), danger=True).pack(side="left")

        r_hotas2 = tk.Frame(c1, bg=PALETTE["card"])
        r_hotas2.pack(fill="x", pady=(0, 6))
        tk.Label(
            r_hotas2, text="Alternatif :", bg=PALETTE["card"], fg=PALETTE["muted"],
            font=("Segoe UI", 9, "bold"), width=11, anchor="w",
        ).pack(side="left")
        self.lbl_ptt_hotas2 = tk.Label(
            r_hotas2, text="Optionnel (ex : Manette Xbox à pied)", bg="#0F1319", fg=PALETTE["muted"],
            font=("Consolas", 9, "bold"), padx=10, pady=5, anchor="w", width=41,
        )
        self.lbl_ptt_hotas2.pack(side="left", padx=(0, 8))
        self.btn_cap_hotas2 = _bouton(r_hotas2, "● Capturer...", lambda: self._capturer_ptt_hotas(2), accent=True)
        self.btn_cap_hotas2.pack(side="left", padx=(0, 6))
        _bouton(r_hotas2, "Effacer", lambda: self._effacer_ptt_hotas(2), danger=True).pack(side="left")

        # 2. Mode Maintien vs Bascule (Toggle)
        r_mode = tk.Frame(c1, bg=PALETTE["card"])
        r_mode.pack(fill="x", pady=(4, 8))
        tk.Label(r_mode, text="Mode d'appui :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        tk.Radiobutton(
            r_mode, text="Maintenir pour parler (recommandé en escadrille Discord)", value="hold", variable=self.var_ptt_mode,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 14))
        tk.Radiobutton(
            r_mode, text="Bascule (1 appui ON / 1 appui OFF)", value="toggle", variable=self.var_ptt_mode,
            bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9),
        ).pack(side="left")

        tk.Frame(c1, bg=PALETTE["border"], height=1).pack(fill="x", pady=(2, 8))

        # 3. Raccourci clavier de secours
        tk.Label(c1, text="Raccourci clavier de secours (fonctionne en parallèle du HOTAS)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        row = tk.Frame(c1, bg=PALETTE["card"])
        row.pack(fill="x", pady=(4, 8))
        self.var_ptt = tk.StringVar()
        self.var_ptt.trace_add("write", lambda *_: self._marquer_modifie(2))
        self._entry(row, self.var_ptt, width=28).pack(side="left", ipady=5, padx=(0, 8))
        self.btn_capture_ptt = _bouton(row, "Capturer touche...", self._capturer_ptt)
        self.btn_capture_ptt.pack(side="left", padx=(0, 8))
        _bouton(row, "Défaut (Ctrl+Maj+F9)", lambda: self.var_ptt.set("ctrl+shift+f9")).pack(side="left")

        # 4. Mode Mains libres optionnel (mode double : "Oscar" seul -> réponse -> ordre, ou "Oscar, <ordre>")
        tk.Checkbutton(
            c1, text='Activer le mode Mains libres (dites "Oscar" puis attendez sa réponse, ou "Oscar, <ordre>")',
            variable=self.var_ptt_ml_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(2, 2))
        tk.Label(
            c1,
            text="(i) Conseil escadrille : laissez le mode Mains libres décoché si vous êtes souvent en discussion tierce en jeu "
                 "(Discord par exemple) pour éviter un déclenchement intempestif de l'IA sur reconnaissance du mot d'activation.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), wraplength=820, justify="left",
        ).pack(anchor="w")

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
            rf.pack(fill="x", pady=2)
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

    def _maj_label_ptt_hotas(self):
        labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        for lbl_w, v_dev, v_key, v_mdev, v_mkey, vide_txt in (
            (self.lbl_ptt_hotas, self.var_ptt_hotas_dev, self.var_ptt_hotas_key,
             self.var_ptt_hotas_mod_dev, self.var_ptt_hotas_mod_key, "Aucun bouton HOTAS configuré"),
            (self.lbl_ptt_hotas2, self.var_ptt_hotas_dev2, self.var_ptt_hotas_key2,
             self.var_ptt_hotas_mod_dev2, self.var_ptt_hotas_mod_key2, "Optionnel (ex : Manette Xbox à pied)"),
        ):
            dev = v_dev.get().strip()
            key = v_key.get().strip()
            if not key:
                lbl_w.config(text=vide_txt, fg=PALETTE["muted"])
                continue
            hum = traduire_bouton_humain(dev or "HOTAS", key, labels)
            mod_k = v_mkey.get().strip()
            if mod_k:
                mod_d = v_mdev.get().strip() or dev
                hum = f"{traduire_bouton_humain(mod_d, mod_k, labels)} + {hum}"
            lbl_w.config(text=f"{hum}  ({dev}:{key})", fg="#4CE08A")

    def _capturer_ptt_hotas(self, slot: int = 1):
        btn_cible = self.btn_cap_hotas if slot == 1 else self.btn_cap_hotas2
        btn_autre = self.btn_cap_hotas2 if slot == 1 else self.btn_cap_hotas
        btn_cible.config(text="⏳ Appuyez (10s)...", state="disabled")
        btn_autre.config(state="disabled")
        def _tache():
            hl = HotasListener()
            hl.demarrer()
            ev = hl.capturer_prochain_bouton(timeout_s=10.0, inclure_axes=False)
            hl.arreter()
            def _fin():
                btn_cible.config(text="● Capturer...", state="normal")
                btn_autre.config(state="normal")
                if ev is None:
                    messagebox.showinfo("Capture HOTAS", "Aucun appui détecté dans le délai imparti.", parent=self)
                    return

                # Vérifier immédiatement si ce bouton est déjà utilisé dans les .binds actifs d'Elite !
                bm = BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
                labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
                nom_btn = traduire_bouton_humain(ev.device_ed, ev.key_ed, labels)
                usages = bm.lister_usages_bouton_hotas(ev.device_ed, ev.key_ed, ev.device_ids)
                usages_directs = [u for u in usages if u.get("direct")]
                usages_mods = [u for u in usages if u.get("role") == "Modificateur (SHIFT)"]
                noms_dom = {"General": "Général", "Vaisseau": "Vaisseau", "VRS": "VRS", "A_pied": "À pied"}

                if usages_mods:
                    dialogue_choix_sombre(
                        self,
                        titre="Bouton utilisé comme SHIFT",
                        entete=f"⚠ {nom_btn} ({ev.device_ed}:{ev.key_ed}) sert de modificateur SHIFT",
                        message=(
                            f"Ce bouton est actuellement utilisé comme touche SHIFT sur {len(usages_mods)} commande(s) "
                            f"de votre configuration Elite Dangerous.\n\n"
                            f"Il est fortement déconseillé de l'affecter au Push-To-Talk — veuillez choisir un autre bouton."
                        ),
                        boutons=[("ok", "Choisir un autre bouton", "accent")],
                        couleur_entete=PALETTE["danger_fg"],
                        largeur=560,
                    )
                    return

                if usages_directs:
                    liste_u = "\n".join(
                        f"  • {u['nom_fr']}  ({noms_dom.get(u['domaine'], u['domaine'])})"
                        for u in usages_directs[:10]
                    )
                    if len(usages_directs) > 10:
                        liste_u += f"\n  ... (+{len(usages_directs) - 10} autres)"
                    choix = dialogue_choix_sombre(
                        self,
                        titre="Bouton déjà utilisé dans Elite Dangerous",
                        entete=f"⚠ Conflit détecté sur {nom_btn} ({ev.device_ed}:{ev.key_ed})",
                        message=(
                            f"Ce bouton est déjà assigné dans votre configuration Elite active :\n\n"
                            f"{liste_u}\n\n"
                            f"• Libérer dans les .binds : valide ce bouton pour le micro Oscar et supprime "
                            f"la commande initiale dans vos .binds (copie sécurisée _IA_Elite ou sauvegarde .bak).\n"
                            f"• Garder tel quel : utilise ce bouton pour le micro sans toucher aux .binds "
                            f"(les commandes concernées seront marquées « ⚠ PTT » dans l'Atelier Commandes).\n"
                            f"• Annuler : choisissez un autre bouton."
                        ),
                        boutons=[
                            ("liberer", "Libérer dans les .binds", "danger"),
                            ("garder", "Garder tel quel", "accent"),
                            (None, "Annuler", "normal"),
                        ],
                        couleur_entete="#FFC857",
                        largeur=620,
                    )
                    if choix is None:
                        return
                    if choix == "liberer":
                        from modules.binds_manager import InputSlot
                        modifs_p = {u["tag"]: InputSlot() for u in usages_directs}
                        rap = bm.appliquer_modifications_completes(modifs_primary=modifs_p)
                        details_f = "\n".join(
                            f"  • {Path(fm['destination']).name} ({'copie créée' if fm['mode'] == 'copie_creee' else 'mis à jour + .bak'})"
                            for fm in rap.get("fichiers_modifies", [])
                        )
                        if details_f:
                            dialogue_choix_sombre(
                                self,
                                titre="Commande initiale libérée",
                                entete="✓ Bouton libéré dans vos configurations Elite",
                                message=f"{len(modifs_p)} commande(s) libérée(s) :\n\n{details_f}",
                                boutons=[("ok", "OK", "accent")],
                                couleur_entete=PALETTE["success_fg"],
                                largeur=540,
                            )

                self.var_ptt_hotas_actif.set(True)
                if slot == 1:
                    self.var_ptt_hotas_dev.set(ev.device_ed)
                    self.var_ptt_hotas_key.set(ev.key_ed)
                    self.var_ptt_hotas_mod_dev.set("")
                    self.var_ptt_hotas_mod_key.set("")
                else:
                    self.var_ptt_hotas_dev2.set(ev.device_ed)
                    self.var_ptt_hotas_key2.set(ev.key_ed)
                    self.var_ptt_hotas_mod_dev2.set("")
                    self.var_ptt_hotas_mod_key2.set("")
                self._maj_label_ptt_hotas()
            self.after(0, _fin)
        threading.Thread(target=_tache, daemon=True).start()

    def _effacer_ptt_hotas(self, slot: int = 1):
        if slot == 1:
            self.var_ptt_hotas_dev.set("")
            self.var_ptt_hotas_key.set("")
            self.var_ptt_hotas_mod_dev.set("")
            self.var_ptt_hotas_mod_key.set("")
        else:
            self.var_ptt_hotas_dev2.set("")
            self.var_ptt_hotas_key2.set("")
            self.var_ptt_hotas_mod_dev2.set("")
            self.var_ptt_hotas_mod_key2.set("")
        self._maj_label_ptt_hotas()

    def _capturer_ptt(self):
        self.btn_capture_ptt.config(text="Appuyez sur vos touches...", fg=PALETTE["accent"])
        mod_enfonce = {"sym": ""}
        _MOD_MAP = {
            "Control_L": "ctrl", "Control_R": "ctrl",
            "Shift_L": "shift", "Shift_R": "shift",
            "Alt_L": "alt", "Alt_R": "alt",
        }

        def _nettoyer():
            self.unbind("<KeyPress>")
            self.unbind("<KeyRelease>")
            self.btn_capture_ptt.config(text="Capturer touche...", fg=PALETTE["text"])

        def _on_key(evt):
            if evt.keysym == "Escape":
                _nettoyer()
                return
            if evt.keysym in _MOD_MAP:
                mod_enfonce["sym"] = _MOD_MAP[evt.keysym]
                return
            mod_enfonce["sym"] = ""
            mods = []
            if evt.state & 0x4:
                mods.append("ctrl")
            if evt.state & 0x1:
                mods.append("shift")
            if evt.state & 0x20000:
                mods.append("alt")
            k = "space" if evt.keysym == "space" else evt.keysym.lower()
            mods.append(k)
            self.var_ptt.set("+".join(mods))
            _nettoyer()

        def _on_release(evt):
            if evt.keysym in _MOD_MAP and mod_enfonce["sym"] == _MOD_MAP[evt.keysym]:
                self.var_ptt.set(mod_enfonce["sym"])
                mod_enfonce["sym"] = ""
                _nettoyer()

        self.bind("<KeyPress>", _on_key)
        self.bind("<KeyRelease>", _on_release)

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
        self.var_hud_persp_auto = tk.BooleanVar(value=True)
        self.var_hud_angle = tk.StringVar(value="3.5")
        self.var_hud_persp = tk.StringVar(value="0.07")

        for v in (
            self.var_hud_auto, self.var_hud_fg, self.var_hud_bg, self.var_hud_opac,
            self.var_hud_bord, self.var_hud_bord_col, self.var_hud_bord_ep,
            self.var_hud_font, self.var_hud_size, self.var_hud_chars, self.var_hud_lines,
            self.var_hud_tilt, self.var_hud_persp_auto, self.var_hud_angle, self.var_hud_persp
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

        # Inclinaison cockpit (automatique selon position (x, y) OU manuelle)
        r_t = tk.Frame(left, bg=PALETTE["card"])
        r_t.pack(fill="x", pady=(6, 0))
        tk.Checkbutton(
            r_t, text="Effet cockpit 3D", variable=self.var_hud_tilt, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
        ).pack(side="left", padx=(0, 8))
        self.chk_hud_persp_auto = tk.Checkbutton(
            r_t, text="Auto selon position (x, y)", variable=self.var_hud_persp_auto, bg=PALETTE["card"], fg=PALETTE["accent"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["accent"], font=("Segoe UI", 9, "bold")
        )
        self.chk_hud_persp_auto.pack(side="left", padx=(0, 10))
        tk.Label(r_t, text="Angle (°) :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self.ent_hud_angle = self._entry(r_t, self.var_hud_angle, width=5)
        self.ent_hud_angle.pack(side="left", padx=(3, 8), ipady=2)
        tk.Label(r_t, text="Persp. :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self.ent_hud_persp = self._entry(r_t, self.var_hud_persp, width=5)
        self.ent_hud_persp.pack(side="left", padx=(3, 0), ipady=2)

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
            tilt_on = bool(self.var_hud_tilt.get())
            auto_on = bool(self.var_hud_persp_auto.get())
            if hasattr(self, "chk_hud_persp_auto"):
                self.chk_hud_persp_auto.config(state="normal" if tilt_on else "disabled")
            if hasattr(self, "ent_hud_angle"):
                st_man = "normal" if (tilt_on and not auto_on) else "disabled"
                self.ent_hud_angle.config(state=st_man)
                self.ent_hud_persp.config(state=st_man)
            if tilt_on and auto_on:
                self.lbl_hud_tilt_badge.config(
                    text="Perspective cockpit : AUTO selon la position à l'écran",
                    fg=PALETTE["accent"],
                )
            elif tilt_on:
                self.lbl_hud_tilt_badge.config(
                    text=f"Inclinaison manuelle : {self.var_hud_angle.get()}° (persp. {self.var_hud_persp.get()})",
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
            persp_auto = bool(self.var_hud_persp_auto.get())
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
                        calculer_quad_perspective_auto,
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

                    # Géométrie perspective 3D EXACTE de modules/hud_overlay.py (auto selon (x, y) ou manuelle)
                    persp_x = wp * persp
                    tilt_y = math.tan(math.radians(angle)) * wp * 0.25
                    ms = 34 if persp_auto else max(12, int(abs(tilt_y)) + int(persp_x) + 6)
                    wf = int(wp + 2 * ms)
                    hf = int(hp + 2 * ms)
                    sw = float(self.winfo_screenwidth() or 1920)
                    sh = float(self.winfo_screenheight() or 1080)
                    pts_src = [(0.0, 0.0), (float(wp), 0.0), (float(wp), float(hp)), (0.0, float(hp))]

                    def _render_warped(pos_x: float, pos_y: float):
                        if persp_auto:
                            pts_d = calculer_quad_perspective_auto(
                                pos_x + wf * 0.5, pos_y + hf * 0.5, sw, sh, float(wp), float(hp), float(ms)
                            )
                        else:
                            pts_d = [
                                (ms + persp_x, ms + max(0.0, tilt_y)),
                                (ms + wp - persp_x * 0.45, ms + max(0.0, -tilt_y)),
                                (ms + wp, ms + hp - max(0.0, tilt_y * 0.6)),
                                (ms, ms + hp),
                            ]
                        coeffs = _calculer_coeffs_perspective(pts_d, pts_src)
                        warped = card.transform(
                            (wf, hf), Image.Transform.PERSPECTIVE, coeffs,
                            resample=Image.Resampling.BICUBIC, fillcolor=cle_rgb
                        )
                        return ImageTk.PhotoImage(warped)

                    photo = _render_warped(float(x0), float(y0))
                    win.configure(bg=cle_hex)
                    win.attributes("-transparentcolor", cle_hex)
                    lbl_img = tk.Label(win, image=photo, bg=cle_hex, bd=0, cursor="fleur")
                    lbl_img.image = photo
                    lbl_img.pack()
                    last_t = {"t": 0.0}

                    def _do_drag_3d(e):
                        nx = e.x_root - drag_state["dx"]
                        ny = e.y_root - drag_state["dy"]
                        win.geometry(f"+{nx}+{ny}")
                        if persp_auto:
                            now = time.perf_counter()
                            if now - last_t["t"] >= 0.04:
                                last_t["t"] = now
                                ph = _render_warped(float(nx), float(ny))
                                lbl_img.config(image=ph)
                                lbl_img.image = ph

                    lbl_img.bind("<ButtonPress-1>", _start_drag)
                    lbl_img.bind("<B1-Motion>", _do_drag_3d)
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
            titre="Phrases vocales pour afficher / masquer le HUD",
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
        self.lbl_hud_phrases_info.config(text=f"Phrases vocales : {n1} pour afficher, {n2} pour masquer.")

    # ==========================================================================
    # ONGLET 5 — VISION ET MODE PHOTO
    # ==========================================================================
    def _build_tab5_vision_photo(self):
        body = self._creer_page("tab5")

        c1 = self._creer_carte(body, 'Vision IA ("Regarde...")')
        _bouton(c1.master._header_frame, "Paramètres avancés...", self._ouvrir_popup_vision_avance).pack(side="right")

        self.var_vis_actif = tk.BooleanVar(value=True)
        self.var_vis_moteur = tk.StringVar(value="openai")
        self.var_vis_fourn_cloud = tk.StringVar(value="OpenAI")
        self.var_vis_oa_mod = tk.StringVar(value="gpt-4o-mini")
        self.var_vis_oa_det = tk.StringVar(value="high")
        self.var_vis_ol_mod = tk.StringVar(value="qwen2.5vl:7b")
        self.var_vis_attente = tk.StringVar(value="Je regarde.")
        self.var_vis_codex_j = tk.IntVar(value=30)

        self._vis_fournisseurs_cloud = [
            ("openai", "OpenAI", ["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini", "gpt-4.1"]),
            ("gemini", "Google Gemini", ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3.5-flash-lite"]),
            ("mistral", "Mistral AI", ["pixtral-12b-2409", "pixtral-large-latest"]),
            ("groq", "Groq", ["meta-llama/llama-4-scout-17b-16e-instruct"]),
            ("openrouter", "OpenRouter", ["openai/gpt-4o-mini", "google/gemini-2.5-flash"]),
            ("custom", "Custom (OpenAI-compat)", ["gpt-4o-mini"]),
        ]

        for v in (self.var_vis_actif, self.var_vis_moteur, self.var_vis_oa_mod, self.var_vis_oa_det, self.var_vis_ol_mod, self.var_vis_attente, self.var_vis_codex_j):
            v.trace_add("write", lambda *_: (self._marquer_modifie(4), self._maj_etat_vision_ui()))

        r_top = tk.Frame(c1, bg=PALETTE["card"])
        r_top.pack(fill="x", pady=(0, 8))
        tk.Checkbutton(
            r_top, text="Activer la Vision IA", variable=self.var_vis_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 24))
        tk.Label(r_top, text="Moteur :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        for val, txt in (("openai", "IA Cloud (Multi-IA)"), ("ollama", "Ollama (Local gratuit)")):
            tk.Radiobutton(
                r_top, text=txt, value=val, variable=self.var_vis_moteur, bg=PALETTE["card"], fg=PALETTE["text"],
                selectcolor=PALETTE["input"], activebackground=PALETTE["card"], activeforeground=PALETTE["text"], font=("Segoe UI", 9)
            ).pack(side="left", padx=(0, 14))

        # Bloc IA Cloud Multi-fournisseurs
        self.fr_vis_oa = tk.Frame(c1, bg="#151A24", highlightbackground=PALETTE["accent"], highlightthickness=1)
        self.fr_vis_oa.pack(fill="x", pady=3)
        tk.Label(self.fr_vis_oa, text="IA Cloud :", bg="#151A24", fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"), width=9, anchor="w").pack(side="left", padx=(10, 4), pady=8)
        self.cb_vis_fourn_cloud = ttk.Combobox(
            self.fr_vis_oa, textvariable=self.var_vis_fourn_cloud,
            values=[lbl for _, lbl, _ in self._vis_fournisseurs_cloud],
            state="readonly", width=16, style="Dark.TCombobox",
        )
        self.cb_vis_fourn_cloud.pack(side="left", padx=(0, 10))
        self.cb_vis_fourn_cloud.bind("<<ComboboxSelected>>", lambda _e: self._on_vis_fournisseur_change())
        tk.Label(self.fr_vis_oa, text="Modèle :", bg="#151A24", fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self._oa_models = self.i18n.get("modeles_openai_vision", [["gpt-4o-mini", "gpt-4o-mini"], ["gpt-4o", "gpt-4o"]])
        self.cb_vis_oa_mod = ttk.Combobox(self.fr_vis_oa, textvariable=self.var_vis_oa_mod, values=[m for m, _ in self._oa_models], width=22, style="Dark.TCombobox")
        self.cb_vis_oa_mod.pack(side="left", padx=(4, 12))
        tk.Label(self.fr_vis_oa, text="Détail :", bg="#151A24", fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left")
        self.cb_vis_oa_det = ttk.Combobox(self.fr_vis_oa, textvariable=self.var_vis_oa_det, values=["high", "low", "auto"], state="readonly", width=7, style="Dark.TCombobox")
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
        note_vis = "(i) Confidentialité : seule la fenêtre d'Elite Dangerous est capturée (jamais votre bureau Windows). Utilise les clés API des onglets 2 / 10."
        if not a_nvidia:
            note_vis += "  |  Aucun GPU NVIDIA détecté : IA Cloud recommandée."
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

    def _code_vis_fournisseur_cloud(self) -> str:
        lbl_sel = self.var_vis_fourn_cloud.get()
        for code, lbl, _ in self._vis_fournisseurs_cloud:
            if lbl == lbl_sel:
                return code
        return "openai"

    def _on_vis_fournisseur_change(self):
        code = self._code_vis_fournisseur_cloud()
        for c, _, mods in self._vis_fournisseurs_cloud:
            if c == code:
                self.cb_vis_oa_mod["values"] = mods
                if self.var_vis_oa_mod.get().strip() not in mods:
                    self.var_vis_oa_mod.set(mods[0])
                break
        self._marquer_modifie(4)
        self._maj_etat_vision_ui()

    def _maj_etat_vision_ui(self):
        actif = self.var_vis_actif.get()
        is_oa = self.var_vis_moteur.get() == "openai"
        code_f = self._code_vis_fournisseur_cloud()
        self.fr_vis_oa.config(highlightbackground=PALETTE["accent"] if (actif and is_oa) else PALETTE["border"])
        self.fr_vis_ol.config(highlightbackground=PALETTE["accent"] if (actif and not is_oa) else PALETTE["border"])
        self.cb_vis_fourn_cloud.config(state="readonly" if (actif and is_oa) else "disabled")
        self.cb_vis_oa_mod.config(state="normal" if (actif and is_oa) else "disabled")
        self.cb_vis_oa_det.config(state="readonly" if (actif and is_oa and code_f in ("openai", "openrouter")) else "disabled")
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
            avertissement="(i) Évitez toute formulation déjà utilisée par un ordre vocal vaisseau (Atelier Commandes).",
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
            info, text="(i) 100 % local : la navigation proactive n'envoie rien au cerveau IA (réactivité instantanée en vol).",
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
        tk.Label(bar_m, text="Modes texte (Dictée, Épellation, Alphabet phonétique) : réglages avancés.", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(side="left", padx=12, pady=10)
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
    # ONGLET 9 — COMMANDES VAISSEAUX & HOTAS (ATELIER DÉDIÉ)
    # ==========================================================================
    def _build_tab9_commandes(self):
        body = self._creer_page("tab9")

        c1 = self._creer_carte(body, "Atelier Commandes & Binds Elite Dangerous")
        tk.Label(
            c1,
            text=(
                "• IA_Elite lit directement vos configurations de touches et joystick actives dans Elite Dangerous "
                "et envoie les commandes directement associées à vos ordres vocaux.\n"
                "• L'interface accessible via « Ouvrir l'Atelier Commandes » permet également de modifier vos commandes "
                "<Primary> sans être obligé de passer par le menu Commandes du jeu.\n"
                "• Pour rappel, les commandes vocales associées à des raccourcis clavier (totalement configurables) "
                "sont TOUJOURS sauvegardées dans le champ <Secondary> (seconde colonne) des configurations Elite Dangerous.\n"
                "• Vous pouvez aussi donner des noms personnalisés à vos boutons HOTAS pour bénéficier d'une aide vocale "
                "et HUD en jeu si vous ne vous souvenez plus de leur emplacement (bouton « Nommer mes périphériques & boutons HOTAS »)."
            ),
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left", wraplength=830,
        ).pack(anchor="w", pady=(0, 10))

        self.lbl_resume_binds_v19 = tk.Label(
            c1, text="", bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9),
            justify="left", anchor="w", padx=12, pady=10,
            highlightbackground=PALETTE["border"], highlightthickness=1,
        )
        self.lbl_resume_binds_v19.pack(fill="x", pady=(0, 12))

        row_btn = tk.Frame(c1, bg=PALETTE["card"])
        row_btn.pack(fill="x", pady=(0, 4))
        _bouton(row_btn, "⌨  Ouvrir l'Atelier Commandes", self._ouvrir_editeur_binds_v19, accent=True).pack(side="left", padx=(0, 8), ipady=6)
        _bouton(row_btn, "🎮 Nommer mes périphériques & boutons HOTAS", self._ouvrir_nommage_hotas_v19).pack(side="left", padx=(0, 8), ipady=6)
        _bouton(row_btn, "🖼️ Générer mes fiches mémo", self._generer_fiches_memo_v19).pack(side="left", ipady=6)

        c2 = self._creer_carte(body, "Sécurité & Sauvegarde de vos configurations")
        tk.Label(
            c2,
            text=(
                "• Votre configuration originale (binds actifs) est TOUJOURS sauvegardée et peut être rechargée si nécessaire dans Elite Dangerous.\n"
                "• Si vous n'avez pas encore configuré de commandes IA_Elite sur la configuration en place, un nouveau fichier "
                "(comportant vos commandes initiales + les commandes IA_Elite) est créé avec le suffixe _IA_Elite. "
                "Vous devrez l'appliquer à vos différents modes de commande (menu Options → Commandes d'Elite Dangerous).\n"
                "• Si la configuration active comporte déjà des commandes IA_Elite, une sauvegarde .bak horodatée est d'abord créée puis le fichier actif est mis à jour."
            ),
            bg=PALETTE["card"], fg=PALETTE["success_fg"], font=("Segoe UI", 8), justify="left", wraplength=830,
        ).pack(anchor="w")

    def _rafraichir_tab9(self, select_cmd: str | None = None):
        bm = BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
        acts = charger_actions_ed(FICHIER_ACTIONS_ED)
        labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        nb_actifs = sum(1 for a in acts if a.get("actif", True))
        tags_sec_lies = set()
        for a in acts:
            if not a.get("actif", True):
                continue
            for _dom, t in (a.get("tags") or {}).items():
                entry = bm.obtenir_entry(t)
                if entry and entry.secondary.est_clavier:
                    tags_sec_lies.add(t)
        nb_sec = len(tags_sec_lies)
        nb_nommes = sum(len((d or {}).get("boutons", {})) for d in (labels.get("devices") or {}).values())
        presets = bm.resume_presets_actifs()
        txt_presets = (
            "\n".join(f"  • {p['nom_fichier']} ({', '.join(p['domaines'])}) — {'Géré IA_Elite ✓' if p['gere_ia_elite'] else 'Original Elite'}" for p in presets)
            if presets else "  • Aucun fichier de configuration actif détecté"
        )
        self.lbl_resume_binds_v19.config(
            text=traduire_texte_ui(
                f"Actuellement vous utilisez le(s) fichier(s) de configuration suivant(s) :\n{txt_presets}\n\n"
                f"Vous avez {nb_actifs} ordre(s) vocal(aux) associé(s) à {nb_sec} raccourci(s) clavier (<Secondary>).\n"
                f"Vous avez personnalisé {nb_nommes} bouton(s) de votre HOTAS."
            )
        )

    def _ouvrir_editeur_binds_v19(self):
        from binds_editor_gui import BindsEditorWindow
        ptt_live = {
            "hotas_actif": bool(self.var_ptt_hotas_actif.get()),
            "hotas_device": self.var_ptt_hotas_dev.get().strip(),
            "hotas_key": self.var_ptt_hotas_key.get().strip(),
            "hotas_modifier_device": self.var_ptt_hotas_mod_dev.get().strip(),
            "hotas_modifier_key": self.var_ptt_hotas_mod_key.get().strip(),
            "hotas_device_2": self.var_ptt_hotas_dev2.get().strip(),
            "hotas_key_2": self.var_ptt_hotas_key2.get().strip(),
            "hotas_modifier_device_2": self.var_ptt_hotas_mod_dev2.get().strip(),
            "hotas_modifier_key_2": self.var_ptt_hotas_mod_key2.get().strip(),
            "mode": self.var_ptt_mode.get().strip() or "hold",
            "clavier_secours": self.var_ptt.get().strip() or "ctrl+shift+f9",
        }
        win = BindsEditorWindow(parent=self, ptt_config_override=ptt_live)
        self.wait_window(win)
        self._rafraichir_tab9()
        self._maj_label_ptt_hotas()

    def _ouvrir_nommage_hotas_v19(self):
        from binds_editor_gui import HotasNamingDialog
        bm = BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
        labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        hl = HotasListener()
        hl.demarrer()
        dlg = HotasNamingDialog(self, bm, labels, hl, on_saved=lambda: (self._rafraichir_tab9(), self._maj_label_ptt_hotas()))
        self.wait_window(dlg)
        hl.arreter()

    def _generer_fiches_memo_v19(self):
        from modules.binds_cards import generer_toutes_les_fiches
        ptt_cfg = {
            "hotas_actif": bool(self.var_ptt_hotas_actif.get()),
            "hotas_device": self.var_ptt_hotas_dev.get().strip(),
            "hotas_key": self.var_ptt_hotas_key.get().strip(),
            "hotas_modifier_device": self.var_ptt_hotas_mod_dev.get().strip(),
            "hotas_modifier_key": self.var_ptt_hotas_mod_key.get().strip(),
            "hotas_device_2": self.var_ptt_hotas_dev2.get().strip(),
            "hotas_key_2": self.var_ptt_hotas_key2.get().strip(),
            "hotas_modifier_device_2": self.var_ptt_hotas_mod_dev2.get().strip(),
            "hotas_modifier_key_2": self.var_ptt_hotas_mod_key2.get().strip(),
            "mode": self.var_ptt_mode.get().strip() or "hold",
            "clavier_secours": self.var_ptt.get().strip() or "ctrl+shift+f9",
        }
        try:
            res = generer_toutes_les_fiches(ptt_config=ptt_cfg)
        except Exception as e:
            dialogue_choix_sombre(
                self,
                titre="Erreur fiches mémo",
                entete="⛔ Impossible de générer les fiches mémo",
                message=str(e),
                boutons=[("ok", "Fermer", "danger")],
                couleur_entete=PALETTE["danger_fg"],
                largeur=540,
            )
            return

        nb_png = len(res.get("pngs") or {})
        choix = dialogue_choix_sombre(
            self,
            titre=tr("Fiches mémo générées", "Cheat Sheet Cards Generated"),
            entete=tr(
                f"✓ {nb_png} fiches PNG + 1 page HTML imprimable générées",
                f"✓ {nb_png} PNG cards + 1 printable HTML page generated",
            ),
            message=tr(
                f"Vos fiches mémo (Vaisseau, VRS, À pied, Général et Caméra — {res['nb_entrees']} commandes au total) "
                f"ont été enregistrées dans :\n\n  {res['dossier']}\n\n"
                f"• Page HTML : onglets interactifs, recherche rapide et bouton « Imprimer / PDF (A4) ».\n"
                f"• Images PNG : prêtes à afficher sur un second écran, une tablette ou un téléphone.",
                f"Your cheat sheet cards (Ship, SRV, On Foot, General and Camera — {res['nb_entrees']} controls total) "
                f"have been saved to:\n\n  {res['dossier']}\n\n"
                f"• HTML Page: interactive tabs, instant search and 'Print / PDF (A4)' button.\n"
                f"• PNG Images: ready to display on a second screen, tablet or phone.",
            ),
            boutons=[
                ("html", tr("Ouvrir la page HTML", "Open HTML Page"), "accent"),
                ("dossier", tr("Ouvrir le dossier (PNG)", "Open Folder (PNG)"), "normal"),
                (None, tr("Fermer", "Close"), "normal"),
            ],
            couleur_entete=PALETTE["success_fg"],
            largeur=620,
        )
        try:
            if choix == "html":
                os.startfile(str(res["html"]))
            elif choix == "dossier":
                os.startfile(str(res["dossier"]))
        except Exception:
            pass

    # ==========================================================================
    # ONGLET 10 — IA ÉVOLUÉE (MODE SCIENTIFIQUE, MULTI-IA, WEB & CONTEXTE EXTERNE)
    # ==========================================================================
    def _code_fournisseur(self, label_ou_code: str) -> str:
        v = str(label_ou_code or "").strip()
        for code, lbl in self._FOURNISSEURS_UI:
            if v == lbl or v.lower() == code:
                return code
        return "openai"

    def _label_fournisseur(self, code: str) -> str:
        c = str(code or "openai").strip().lower()
        for k, lbl in self._FOURNISSEURS_UI:
            if k == c:
                return lbl
        return "OpenAI"

    def _rafraichir_combos_modeles_llm(self):
        """Met à jour les listes déroulantes de modèles selon le fournisseur choisi (Onglet 2 & Onglet 10)."""
        f_std = self._code_fournisseur(self.var_fourn_std_label.get())
        mods_std = self._modeles_par_fournisseur.get(f_std) or self._llm_map
        if hasattr(self, "cb_llm_std"):
            self.cb_llm_std.config(values=[lbl for _, lbl in mods_std])
        f_sci = self._code_fournisseur(self.var_fourn_sci_label.get()) if hasattr(self, "var_fourn_sci_label") else "openai"
        mods_sci = self._modeles_par_fournisseur.get(f_sci) or self._llm_map
        if hasattr(self, "cb_llm_sci"):
            self.cb_llm_sci.config(values=[lbl for _, lbl in mods_sci])
        self._maj_info_web_sci()

    def _creer_bloc_cle_api_llm(self, parent, cible: str) -> dict:
        """Crée un bloc inline Clé API / URL (+ Afficher + Tester) lié dynamiquement au fournisseur de l'onglet 2 ou 10."""
        wrap = tk.Frame(parent, bg=PALETTE["card"])
        wrap.pack(fill="x", pady=(2, 4))

        hdr = tk.Frame(wrap, bg=PALETTE["card"])
        hdr.pack(fill="x")
        lbl_titre = tk.Label(hdr, text="Clé API :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold"))
        lbl_titre.pack(side="left")
        lbl_stat = tk.Label(hdr, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        lbl_stat.pack(side="right")

        row = tk.Frame(wrap, bg=PALETTE["card"])
        row.pack(fill="x", pady=(2, 0))
        ent = self._entry(row, self.var_openai, show="•")
        ent.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))

        def _toggle():
            is_hidden = ent.cget("show") == "•"
            ent.config(show="" if is_hidden else "•")
            btn_eye.config(text="Masquer" if is_hidden else "Afficher")

        btn_eye = _bouton(row, "Afficher", _toggle)
        btn_eye.pack(side="left", padx=(0, 6))
        btn_test = _bouton(row, "Tester", lambda c=cible: self._tester_cle_api_llm(c))
        btn_test.pack(side="right")

        row_url = tk.Frame(wrap, bg=PALETTE["card"])
        tk.Label(row_url, text="URL Custom (ex: https://.../v1) :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        ent_url = self._entry(row_url, self.var_custom_llm_url)
        ent_url.pack(side="left", fill="x", expand=True, ipady=3)

        return {
            "wrap": wrap,
            "lbl_titre": lbl_titre,
            "lbl_stat": lbl_stat,
            "ent": ent,
            "btn_eye": btn_eye,
            "btn_test": btn_test,
            "row_url": row_url,
        }

    def _maj_bloc_cle_api_llm(self, cible: str):
        bloc = getattr(self, "_bloc_cle_std" if cible == "std" else "_bloc_cle_sci", None)
        if not bloc:
            return
        var_f = self.var_fourn_std_label if cible == "std" else self.var_fourn_sci_label
        f_code = self._code_fournisseur(var_f.get())
        mapping = {
            "openai": ("Clé API OpenAI (secrets.json) :", self.var_openai, True),
            "gemini": ("Clé API Google Gemini — AI Studio (secrets.json) :", self.var_gemini, True),
            "ollama": ("URL serveur Ollama local (0 € sans clé API) :", self.var_ollama_llm_url, False),
            "mistral": ("Clé API Mistral AI (secrets.json) :", self.var_mistral, True),
            "groq": ("Clé API Groq (secrets.json) :", self.var_groq, True),
            "openrouter": ("Clé API OpenRouter (secrets.json) :", self.var_openrouter, True),
            "custom": ("Clé API Serveur Custom (optionnel, secrets.json) :", self.var_custom_llm_key, True),
        }
        titre, var_target, is_secret = mapping.get(f_code, mapping["openai"])
        bloc["lbl_titre"].config(text=titre)
        bloc["ent"].config(textvariable=var_target, show="•" if is_secret else "", fg=PALETTE["text"])
        bloc["btn_eye"].config(state="normal" if is_secret else "disabled", text="Afficher")
        if f_code == "ollama" and not ollama_est_installe():
            bloc["ent"].config(fg=PALETTE["danger_fg"])
            bloc["lbl_stat"].config(
                text="● Ollama non installé — téléchargeable gratuitement sur ollama.com",
                fg=PALETTE["danger_fg"],
            )
        else:
            bloc["lbl_stat"].config(text="", fg=PALETTE["muted"])
        if f_code == "custom":
            bloc["row_url"].pack(fill="x", pady=(4, 0))
        else:
            bloc["row_url"].pack_forget()

    def _tester_cle_api_llm(self, cible: str):
        bloc = getattr(self, "_bloc_cle_std" if cible == "std" else "_bloc_cle_sci", None)
        if not bloc:
            return
        var_f = self.var_fourn_std_label if cible == "std" else self.var_fourn_sci_label
        f_code = self._code_fournisseur(var_f.get())
        bloc["lbl_stat"].config(text="Test en cours...", fg=PALETTE["muted"])
        urls_compat = {
            "mistral": "https://api.mistral.ai/v1",
            "groq": "https://api.groq.com/openai/v1",
            "openrouter": "https://openrouter.ai/api/v1",
        }

        def _run():
            if f_code == "openai":
                ok, msg = tester_cle_openai(self.var_openai.get().strip())
                mods = []
            elif f_code == "gemini":
                ok, msg, mods = tester_cle_gemini(self.var_gemini.get().strip())
            elif f_code == "ollama":
                ok, msg, mods = tester_ollama_local(self.var_ollama_llm_url.get().strip() or "http://127.0.0.1:11434")
            elif f_code in urls_compat:
                cle_map = {"mistral": self.var_mistral, "groq": self.var_groq, "openrouter": self.var_openrouter}
                ok, msg = tester_fournisseur_compat(urls_compat[f_code], cle_map[f_code].get().strip())
                mods = []
            else:
                ok, msg = tester_fournisseur_compat(self.var_custom_llm_url.get().strip(), self.var_custom_llm_key.get().strip())
                mods = []

            def _fin():
                if not self.winfo_exists():
                    return
                bloc["lbl_stat"].config(
                    text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
                )
                if ok and mods and f_code in ("gemini", "ollama"):
                    connus = {c for c, _ in self._modeles_par_fournisseur.get(f_code, [])}
                    ajouts = [[m, f"{m}  (détecté en direct)"] for m in mods if m not in connus]
                    if ajouts:
                        self._modeles_par_fournisseur.setdefault(f_code, []).extend(ajouts)
                        self._rafraichir_combos_modeles_llm()

            self.after(0, _fin)

        threading.Thread(target=_run, daemon=True).start()

    def _sur_changement_fournisseur(self, cible: str):
        is_std = cible == "std"
        f_code = self._code_fournisseur(self.var_fourn_std_label.get() if is_std else self.var_fourn_sci_label.get())
        mods = self._modeles_par_fournisseur.get(f_code) or self._llm_map
        cb = self.cb_llm_std if is_std else self.cb_llm_sci
        var_m = self.var_llm_std_label if is_std else self.var_llm_sci_label
        cb.config(values=[lbl for _, lbl in mods])
        if mods:
            # Choisir le modèle par défaut du fournisseur (dernier/expert pour scientifique si plusieurs)
            idx_def = 0 if is_std else min(len(mods) - 1, 2 if f_code == "gemini" else (3 if f_code == "openai" else len(mods) - 1))
            var_m.set(mods[idx_def][1])
        self._maj_bloc_cle_api_llm(cible)
        self._marquer_modifie(1 if is_std else 9)
        if not is_std:
            self._maj_info_web_sci()

    def _maj_info_web_sci(self):
        if not hasattr(self, "lbl_web_sci_info"):
            return
        f_sci = self._code_fournisseur(self.var_fourn_sci_label.get())
        if f_sci == "gemini":
            self.lbl_web_sci_info.config(
                text="✓ Google Search Grounding natif (5 000 requêtes/mois gratuites sur API Niveau 1, +1 à 3 s si recherche Web).",
                fg=PALETTE["success_fg"],
            )
        elif f_sci == "openai":
            self.lbl_web_sci_info.config(
                text="✓ OpenAI Web Search natif (API Responses, ~0,01 $ / recherche déclenchée, +1 à 3 s si recherche Web).",
                fg="#7EC8FF",
            )
        else:
            self.lbl_web_sci_info.config(
                text="⚠ Recherche Web native disponible uniquement avec Google Gemini ou OpenAI.",
                fg=PALETTE["warn_fg"],
            )

    def _ajouter_fichier_contexte_externe(self):
        chemins = filedialog.askopenfilenames(
            title="Sélectionnez un ou plusieurs fichiers de contexte (.md / .txt, lecture seule)",
            filetypes=[("Markdown / Texte", "*.md *.txt"), ("Tous les fichiers", "*.*")],
            parent=self,
        )
        if not chemins:
            return
        existants = [x.strip() for x in self.var_ctx_ext_fichiers.get().split(";") if x.strip()]
        for ch in chemins:
            ch_norm = str(Path(ch))
            if ch_norm not in existants:
                existants.append(ch_norm)
        self.var_ctx_ext_fichiers.set(" ; ".join(existants))
        self.var_ctx_ext_actif.set(True)
        self._marquer_modifie(9)

    def _build_tab10_ia_evoluee(self):
        body = self._creer_page("tab10", scrollable=True)

        # Profils de personnalité prédéfinis pour l'Officier Scientifique (symétrique de l'Onglet 2)
        self._profils_sci_map: list[tuple[str, str]] = [
            ("Conseiller posé & complice (défaut)", PROMPT_SCIENTIFIQUE_DEFAUT),
            (
                "Jarvis — Majordome britannique brillant & flegmatique",
                "Tu es un officier scientifique brillant, posé, poli et doté d'un flegme britannique teinté d'humour subtil. "
                "Tu réponds en 4 à 8 phrases fluides et structurées pour l'oral (sans puces ni Markdown), aussi bien sur "
                "Elite Dangerous (tactique, ingénierie, exobiologie, exploration) que sur les sciences, l'actualité ou la culture générale.",
            ),
            (
                "Scientifique rigoureux & encyclopédique",
                "Tu es un officier scientifique rigoureux, précis et pédagogue, passionné d'astrophysique, d'exobiologie et de mécanique orbitale. "
                "Tu donnes des explications claires, chiffrées et vulgarisées en 4 à 8 phrases fluides pour l'oral (sans puces ni Markdown).",
            ),
            (
                "Tacticien de combat froid & analytique",
                "Tu es un officier tactique et renseignement froid, méthodique et pragmatique. "
                "Tu analyses les risques, les builds de vaisseaux, l'ingénierie et les manœuvres de combat en 4 à 7 phrases directes et claires pour l'oral (sans puces ni Markdown).",
            ),
        ]

        # ------------------------------------------------------------------
        # Carte 1 : Identité, Personnalité & Cerveau IA (miroir Onglet 2)
        # ------------------------------------------------------------------
        c1 = self._creer_carte(body, "Identité, Personnalité & Cerveau IA de l'Officier")

        top_sci = tk.Frame(c1, bg=PALETTE["card"])
        top_sci.pack(fill="x", pady=(0, 6))

        left_n = tk.Frame(top_sci, bg=PALETTE["card"])
        left_n.pack(side="left", padx=(0, 14))
        tk.Label(left_n, text="Nom de l'officier (vide = Oscar Scientifique)", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.var_nom_sci = tk.StringVar()
        self.var_nom_sci.trace_add("write", lambda *_: self._marquer_modifie(9))
        self._entry(left_n, self.var_nom_sci, width=22).pack(anchor="w", ipady=4, pady=(2, 0))

        right_p = tk.Frame(top_sci, bg=PALETTE["card"])
        right_p.pack(side="left", fill="x", expand=True)
        tk.Label(right_p, text="Profil de personnalité prédéfini", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        prof_row = tk.Frame(right_p, bg=PALETTE["card"])
        prof_row.pack(fill="x", pady=(2, 0))
        self.var_profil_sci_sel = tk.StringVar(value=self._profils_sci_map[0][0])
        self.cb_profils_sci = ttk.Combobox(
            prof_row, textvariable=self.var_profil_sci_sel,
            values=[nom for nom, _ in self._profils_sci_map],
            state="readonly", style="Dark.TCombobox",
        )
        self.cb_profils_sci.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=2)
        self.cb_profils_sci.bind("<<ComboboxSelected>>", self._on_select_profil_sci)
        _bouton(prof_row, "Restaurer défaut", self._restaurer_prompt_sci_defaut).pack(side="right")

        tk.Label(
            c1, text="Description de la personnalité / Prompt système dédié (lève la limite des 2 phrases)",
            bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.txt_prompt_sci = tk.Text(
            c1, height=4, wrap="word", bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9),
        )
        self.txt_prompt_sci.pack(fill="x", pady=(4, 8))
        self.txt_prompt_sci.bind("<KeyRelease>", lambda _e: self._marquer_modifie(9))

        row_sci = tk.Frame(c1, bg=PALETTE["card"])
        row_sci.pack(fill="x", pady=(0, 4))
        tk.Label(
            row_sci, text="Cerveau IA de l'officier :",
            bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 8))
        self.var_fourn_sci_label = tk.StringVar(value="OpenAI")
        self.cb_fourn_sci = ttk.Combobox(
            row_sci, textvariable=self.var_fourn_sci_label,
            values=[lbl for _, lbl in self._FOURNISSEURS_UI],
            state="readonly", width=18, style="Dark.TCombobox",
        )
        self.cb_fourn_sci.pack(side="left", padx=(0, 8), ipady=2)
        self.cb_fourn_sci.bind("<<ComboboxSelected>>", lambda _e: self._sur_changement_fournisseur("sci"))

        self.var_llm_sci_label = tk.StringVar()
        self.cb_llm_sci = ttk.Combobox(
            row_sci, textvariable=self.var_llm_sci_label,
            values=[lbl for _, lbl in self._modeles_par_fournisseur.get("openai", self._llm_map)],
            style="Dark.TCombobox",
        )
        self.cb_llm_sci.pack(side="left", fill="x", expand=True, ipady=2)
        self.cb_llm_sci.bind("<<ComboboxSelected>>", lambda _e: self._marquer_modifie(9))
        self.var_llm_sci_label.trace_add("write", lambda *_: self._marquer_modifie(9))

        # Clé API / URL dynamique liée au fournisseur choisi pour l'Officier Scientifique
        self._bloc_cle_sci = self._creer_bloc_cle_api_llm(c1, "sci")

        self.var_web_sci_actif = tk.BooleanVar(value=False)
        self.var_web_sci_actif.trace_add("write", lambda *_: self._marquer_modifie(9))
        tk.Checkbutton(
            c1,
            text="🌐 Autoriser la recherche Web en direct (actualité, météo, patchs récents Elite)",
            variable=self.var_web_sci_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.lbl_web_sci_info = tk.Label(
            c1, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w",
        )
        self.lbl_web_sci_info.pack(fill="x", pady=(1, 0))
        self._maj_info_web_sci()

        # ------------------------------------------------------------------
        # Carte 2 : Voix de synthèse de l'officier (miroir Onglet 2 + vitesse)
        # ------------------------------------------------------------------
        c2 = self._creer_carte(body, "Voix de synthèse de l'officier (Identique, Edge-TTS Cloud ou Piper Local)")
        self.var_voix_sci_mode = tk.StringVar(value="identique")
        r_mots = tk.Frame(c2, bg=PALETTE["card"])
        r_mots.pack(fill="x", pady=(0, 6))
        tk.Label(r_mots, text="Moteur vocal :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 10))
        for val_m, txt_m in (
            ("identique", "Même voix que le copilote"),
            ("edge", "Microsoft Edge-TTS (Cloud, gratuit)"),
            ("local", "Piper TTS Local (Hors-ligne, 0 VRAM)"),
        ):
            tk.Radiobutton(
                r_mots, text=txt_m, value=val_m, variable=self.var_voix_sci_mode,
                command=self._sur_changement_mode_voix_sci,
                bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"],
                activebackground=PALETTE["card"], font=("Segoe UI", 9),
            ).pack(side="left", padx=(0, 12))

        self._voix_sci_edge_sel = "fr-FR-RemyMultilingualNeural"
        self._voix_sci_loc_sel = "fr_FR-tom-medium"
        row_v = tk.Frame(c2, bg=PALETTE["card"])
        row_v.pack(fill="x", pady=(0, 6))
        self.var_voix_sci_label = tk.StringVar()
        self.cb_voix_sci = ttk.Combobox(
            row_v, textvariable=self.var_voix_sci_label,
            values=[lbl for _, lbl in self._voix_map],
            state="disabled", style="Dark.TCombobox",
        )
        self.cb_voix_sci.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=2)
        self.cb_voix_sci.bind("<<ComboboxSelected>>", lambda _e: self._sur_selection_voix_sci())
        self.btn_test_voix_sci = _bouton(row_v, "> Tester la voix", self._tester_voix_sci, accent=True)
        self.btn_test_voix_sci.pack(side="right")

        vit_hdr = tk.Frame(c2, bg=PALETTE["card"])
        vit_hdr.pack(fill="x")
        tk.Label(vit_hdr, text="Vitesse de parole de l'officier", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self.lbl_vitesse_sci_val = tk.Label(vit_hdr, text="+8 %", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"))
        self.lbl_vitesse_sci_val.pack(side="right")
        self.var_vitesse_sci_num = tk.IntVar(value=8)
        self.scale_vitesse_sci = tk.Scale(
            c2, from_=-30, to=40, orient="horizontal", variable=self.var_vitesse_sci_num,
            showvalue=False, bg=PALETTE["card"], fg=PALETTE["text"], troughcolor=PALETTE["input"],
            highlightthickness=0, activebackground=PALETTE["accent"],
            command=lambda v: (self.lbl_vitesse_sci_val.config(text=f"{int(float(v)):+d} %"), self._marquer_modifie(9)),
        )
        self.scale_vitesse_sci.pack(fill="x", pady=(2, 0))

        # ------------------------------------------------------------------
        # Carte 3 : Personnalisation des appels (0 jeton)
        # ------------------------------------------------------------------
        c3 = self._creer_carte(body, "Personnalisation des appels et des accusés de réception (phrases d'appel séparées par des virgules)")

        row_ap1 = tk.Frame(c3, bg=PALETTE["card"])
        row_ap1.pack(fill="x", pady=(0, 6))
        col_g1 = tk.Frame(row_ap1, bg=PALETTE["card"])
        col_g1.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(col_g1, text="Appeler l'officier :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.var_sci_activer = tk.StringVar()
        self.var_sci_activer.trace_add("write", lambda *_: self._marquer_modifie(9))
        self._entry(col_g1, self.var_sci_activer).pack(fill="x", ipady=3, pady=(2, 0))

        col_d1 = tk.Frame(row_ap1, bg=PALETTE["card"])
        col_d1.pack(side="left", fill="x", expand=True)
        tk.Label(col_d1, text="Accusé de réception de l'officier (vide = généré par IA) :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.var_accuse_sci_on = tk.StringVar()
        self.var_accuse_sci_on.trace_add("write", lambda *_: self._marquer_modifie(9))
        self._entry(col_d1, self.var_accuse_sci_on).pack(fill="x", ipady=3, pady=(2, 0))

        row_ap2 = tk.Frame(c3, bg=PALETTE["card"])
        row_ap2.pack(fill="x", pady=(0, 4))
        col_g2 = tk.Frame(row_ap2, bg=PALETTE["card"])
        col_g2.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(col_g2, text="Appeler le copilote :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.var_sci_desactiver = tk.StringVar()
        self.var_sci_desactiver.trace_add("write", lambda *_: self._marquer_modifie(9))
        self._entry(col_g2, self.var_sci_desactiver).pack(fill="x", ipady=3, pady=(2, 0))

        col_d2 = tk.Frame(row_ap2, bg=PALETTE["card"])
        col_d2.pack(side="left", fill="x", expand=True)
        tk.Label(col_d2, text="Accusé de réception du copilote (vide = généré par IA) :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.var_accuse_sci_off = tk.StringVar()
        self.var_accuse_sci_off.trace_add("write", lambda *_: self._marquer_modifie(9))
        self._entry(col_d2, self.var_accuse_sci_off).pack(fill="x", ipady=3, pady=(2, 0))

        tk.Label(
            c3,
            text="(i) Accusé rempli = phrase fixe 0-jeton instantanée  •  Accusé vide = réponse dynamique générée par l'IA destination.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8),
        ).pack(anchor="w")

        # ------------------------------------------------------------------
        # Carte 4 : Contexte externe (lecture seule, optionnel — tout en bas)
        # ------------------------------------------------------------------
        c4 = self._creer_carte(body, "Contexte externe en lecture seule (optionnel — notes / lore)")
        self.var_ctx_ext_actif = tk.BooleanVar(value=False)
        self.var_ctx_ext_fichiers = tk.StringVar()
        for v in (self.var_ctx_ext_actif, self.var_ctx_ext_fichiers):
            v.trace_add("write", lambda *_: self._marquer_modifie(9))
        tk.Checkbutton(
            c4,
            text="📄 Injecter des fichiers Markdown / texte (.md, .txt) en lecture seule (Officier Scientifique uniquement, rechargé auto)",
            variable=self.var_ctx_ext_actif, bg=PALETTE["card"], fg=PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))
        row_ctx = tk.Frame(c4, bg=PALETTE["card"])
        row_ctx.pack(fill="x")
        self._entry(row_ctx, self.var_ctx_ext_fichiers).pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))
        _bouton(row_ctx, "+ Ajouter...", self._ajouter_fichier_contexte_externe, accent=True).pack(side="left", padx=(0, 6))
        _bouton(row_ctx, "Vider", lambda: (self.var_ctx_ext_fichiers.set(""), self.var_ctx_ext_actif.set(False)), danger=True).pack(side="left")

    def _on_select_profil_sci(self, _e=None):
        nom = self.var_profil_sci_sel.get().strip()
        for p_nom, p_txt in self._profils_sci_map:
            if p_nom == nom:
                self.txt_prompt_sci.delete("1.0", "end")
                self.txt_prompt_sci.insert("1.0", p_txt)
                self._marquer_modifie(9)
                return

    def _code_mode_voix_sci(self) -> str:
        val = (self.var_voix_sci_mode.get() or "identique").strip().lower()
        return val if val in ("identique", "edge", "local") else "identique"

    def _extraire_code_voix_sci(self, mode: str) -> str:
        val = self.var_voix_sci_label.get().strip()
        table = self._voix_locales_map if mode == "local" else self._voix_map
        for code, lbl in table:
            if val == lbl or val == code:
                return code
        if val:
            return val.split()[0]
        return "fr_FR-tom-medium" if mode == "local" else "fr-FR-RemyMultilingualNeural"

    def _sur_selection_voix_sci(self):
        mode = self._code_mode_voix_sci()
        if mode == "local":
            self._voix_sci_loc_sel = self._extraire_code_voix_sci("local")
        elif mode == "edge":
            self._voix_sci_edge_sel = self._extraire_code_voix_sci("edge")
        self._marquer_modifie(9)

    def _sur_changement_mode_voix_sci(self, marquer: bool = True):
        mode = self._code_mode_voix_sci()
        if mode == "identique":
            self.cb_voix_sci.config(state="disabled", values=[])
            self.var_voix_sci_label.set("(Même voix et vitesse que le copilote)")
            self.btn_test_voix_sci.config(state="disabled")
            self.scale_vitesse_sci.config(state="disabled")
        else:
            table = self._voix_locales_map if mode == "local" else self._voix_map
            cible = self._voix_sci_loc_sel if mode == "local" else self._voix_sci_edge_sel
            self.cb_voix_sci.config(state="readonly", values=[lbl for _, lbl in table])
            self.var_voix_sci_label.set(next((lbl for c, lbl in table if c == cible), table[0][1]))
            self.btn_test_voix_sci.config(state="normal")
            self.scale_vitesse_sci.config(state="normal")
        if marquer:
            self._marquer_modifie(9)

    def _tester_voix_sci(self):
        mode = self._code_mode_voix_sci()
        if mode == "identique":
            return
        vitesse = f"{self.var_vitesse_sci_num.get():+d}%"
        nom_sci = self.var_nom_sci.get().strip() or (self.var_nom_ia.get().strip() or "Oscar")
        if mode == "local":
            vid = self._extraire_code_voix_sci("local")
            if not etat_tts_local(vid)["pret"]:
                dialogue_choix_sombre(
                    self,
                    titre="Voix locale absente",
                    entete="Voix Piper non téléchargée",
                    message=f"La voix locale '{vid}' n'est pas encore installée.\nTéléchargez-la d'abord depuis l'onglet 2 (Personnalisation Copilote).",
                    boutons=[("ok", "OK", "accent")],
                    couleur_entete="#FFC857",
                    largeur=460,
                )
                return
            self.btn_test_voix_sci.config(state="disabled", text="Synthèse...")
            phrase = f"Ici {nom_sci}, officier scientifique à l'écoute, Commandant."
            def _run_loc():
                try:
                    ok, msg = synthetiser_et_jouer_apercu_local(vid, vitesse, phrase)
                except Exception as e:
                    ok, msg = False, str(e)
                def _fin_loc():
                    if not self.winfo_exists():
                        return
                    self.btn_test_voix_sci.config(state="normal", text="> Tester la voix")
                    if not ok:
                        messagebox.showwarning("Aperçu vocal", msg, parent=self)
                self.after(0, _fin_loc)
            threading.Thread(target=_run_loc, daemon=True).start()
            return

        voix = self._extraire_code_voix_sci("edge")
        self.btn_test_voix_sci.config(state="disabled", text="Génération...")
        def _fin(ok, msg):
            self.after(0, lambda: self.winfo_exists() and self.btn_test_voix_sci.config(state="normal", text="> Tester la voix"))
            if not ok:
                self.after(0, lambda: messagebox.showwarning("Aperçu vocal", msg, parent=self))
        tester_voix_edge_tts(voix, vitesse, nom_sci, on_done=_fin)

    def _restaurer_prompt_sci_defaut(self):
        self.txt_prompt_sci.delete("1.0", "end")
        self.txt_prompt_sci.insert("1.0", PROMPT_SCIENTIFIQUE_DEFAUT)
        self._marquer_modifie(9)

    # ==========================================================================
    # CHARGEMENT / LECTURE / RÉINITIALISATION / ENREGISTREMENT GLOBAL
    # ==========================================================================
    def _charger_valeurs_dans_ui(self):
        # Tab 1
        self.var_openai.set(self.secrets_mem.get("openai_api_key", ""))
        self.var_gemini.set(self.secrets_mem.get("gemini_api_key", ""))
        self.var_mistral.set(self.secrets_mem.get("mistral_api_key", ""))
        self.var_groq.set(self.secrets_mem.get("groq_api_key", ""))
        self.var_openrouter.set(self.secrets_mem.get("openrouter_api_key", ""))
        self.var_custom_llm_key.set(self.secrets_mem.get("custom_llm_api_key", ""))
        self.var_edsm.set(self.secrets_mem.get("edsm_api_key", ""))
        self.var_cmdr.set(self.secrets_mem.get("cmdr_name", ""))
        ch = self.secrets_mem.get("chemins", {})
        self.var_path_ed.set(ch.get("dossier_journaux_ed", ""))
        self._maj_badges_chemins()

        # Tab 2 & Tab 10 (Cerveau Multi-IA, Recherche Web & Contexte externe)
        self.var_nom_ia.set(self.config_mem.get("nom_ia", "Oscar"))
        self.txt_perso.delete("1.0", "end")
        self.txt_perso.insert("1.0", nettoyer_queue_technique_prompt(self.config_mem.get("personnalite_ia", "")))
        self._rafraichir_combo_profils()
        tts = {**_CONFIG_DEFAUT["tts"], **(self.config_mem.get("tts") or {})}
        mot_tts = str(tts.get("moteur") or "edge").strip().lower()
        if mot_tts not in ("edge", "local"):
            mot_tts = "edge"
        self._voix_edge_sel = str(tts.get("voix") or "fr-FR-HenriNeural").strip()
        self._voix_locale_sel = str(tts.get("voix_locale") or "fr_FR-tom-medium").strip()
        self.var_tts_moteur.set(mot_tts)
        table_v = self._voix_locales_map if mot_tts == "local" else self._voix_map
        v_code = self._voix_locale_sel if mot_tts == "local" else self._voix_edge_sel
        self.cb_voix.config(values=[lbl for _, lbl in table_v])
        match_lbl = next((lbl for c, lbl in table_v if c == v_code), v_code)
        self.var_voix_label.set(match_lbl)
        self._maj_etat_tts_ui()
        try:
            vit = int(str(tts.get("vitesse", "+8%")).replace("%", "").replace("+", "").strip())
        except Exception:
            vit = 8
        self.var_vitesse_num.set(max(-30, min(40, vit)))
        self.lbl_vitesse_val.config(text=f"{self.var_vitesse_num.get():+d} %")
        cerv = self.config_mem.get("cerveau_ia") if isinstance(self.config_mem.get("cerveau_ia"), dict) else {}
        f_std = str(cerv.get("fournisseur_standard") or "openai").strip().lower()
        f_sci = str(cerv.get("fournisseur_scientifique") or "openai").strip().lower()
        m_std = str(cerv.get("modele_standard") or "gpt-4o-mini").strip()
        m_sci = str(cerv.get("modele_scientifique") or "gpt-4.1-mini").strip()
        p_sci = str(cerv.get("prompt_scientifique") or PROMPT_SCIENTIFIQUE_DEFAUT).strip()
        cmd_on = cerv.get("commandes_activer") or COMMANDES_SCI_ACTIVER_DEFAUT
        cmd_off = cerv.get("commandes_desactiver") or COMMANDES_SCI_DESACTIVER_DEFAUT

        self.var_ollama_llm_url.set(str(cerv.get("ollama_url") or "http://127.0.0.1:11434"))
        self.var_custom_llm_url.set(str(cerv.get("custom_base_url") or ""))
        self.var_fourn_std_label.set(self._label_fournisseur(f_std))
        self.var_fourn_sci_label.set(self._label_fournisseur(f_sci))
        self._rafraichir_combos_modeles_llm()

        mods_std = self._modeles_par_fournisseur.get(f_std) or self._llm_map
        mods_sci = self._modeles_par_fournisseur.get(f_sci) or self._llm_map
        self.var_llm_std_label.set(next((lbl for c, lbl in mods_std if c == m_std), m_std))
        self.var_llm_sci_label.set(next((lbl for c, lbl in mods_sci if c == m_sci), m_sci))
        self.var_web_sci_actif.set(bool(cerv.get("recherche_web_scientifique", False)))
        self.var_nom_sci.set(str(cerv.get("nom_scientifique") or "").strip())
        v_sci_mode = str(cerv.get("voix_scientifique_mode") or "identique").strip().lower()
        if v_sci_mode not in ("identique", "edge", "local"):
            v_sci_mode = "identique"
        self._voix_sci_edge_sel = str(cerv.get("voix_scientifique") or "fr-FR-RemyMultilingualNeural").strip()
        self._voix_sci_loc_sel = str(cerv.get("voix_locale_scientifique") or "fr_FR-tom-medium").strip()
        self.var_voix_sci_mode.set(v_sci_mode)
        try:
            vit_s = int(str(cerv.get("vitesse_scientifique") or tts.get("vitesse", "+8%")).replace("%", "").replace("+", "").strip())
        except Exception:
            vit_s = self.var_vitesse_num.get()
        self.var_vitesse_sci_num.set(max(-30, min(40, vit_s)))
        self.lbl_vitesse_sci_val.config(text=f"{self.var_vitesse_sci_num.get():+d} %")
        self._sur_changement_mode_voix_sci(marquer=False)
        self.var_accuse_sci_on.set(
            str(cerv.get("accuse_activer") if "accuse_activer" in cerv else ACCUSE_SCI_ACTIVER_DEFAUT)
        )
        self.var_accuse_sci_off.set(
            str(cerv.get("accuse_desactiver") if "accuse_desactiver" in cerv else ACCUSE_SCI_DESACTIVER_DEFAUT)
        )
        self.var_ctx_ext_actif.set(bool(cerv.get("contexte_externe_actif", False)))
        self._maj_bloc_cle_api_llm("std")
        self._maj_bloc_cle_api_llm("sci")
        ctx_list = cerv.get("contexte_externe_fichiers") or []
        self.var_ctx_ext_fichiers.set(" ; ".join(str(x).strip() for x in ctx_list if str(x).strip()))
        self.txt_prompt_sci.delete("1.0", "end")
        self.txt_prompt_sci.insert("1.0", p_sci)
        self.var_sci_activer.set(", ".join(str(x).strip() for x in cmd_on if str(x).strip()))
        self.var_sci_desactiver.set(", ".join(str(x).strip() for x in cmd_off if str(x).strip()))
        self._maj_info_web_sci()

        # Tab 3 (PTT HOTAS natif + clavier secours + mains libres + délais)
        ptt = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
        self.var_ptt_hotas_actif.set(bool(ptt.get("hotas_actif", True)))
        self.var_ptt_hotas_dev.set(str(ptt.get("hotas_device", "")))
        self.var_ptt_hotas_key.set(str(ptt.get("hotas_key", "")))
        self.var_ptt_hotas_mod_dev.set(str(ptt.get("hotas_modifier_device", "")))
        self.var_ptt_hotas_mod_key.set(str(ptt.get("hotas_modifier_key", "")))
        self.var_ptt_hotas_dev2.set(str(ptt.get("hotas_device_2", "")))
        self.var_ptt_hotas_key2.set(str(ptt.get("hotas_key_2", "")))
        self.var_ptt_hotas_mod_dev2.set(str(ptt.get("hotas_modifier_device_2", "")))
        self.var_ptt_hotas_mod_key2.set(str(ptt.get("hotas_modifier_key_2", "")))
        self.var_ptt_mode.set(str(ptt.get("mode", "hold")))
        self.var_ptt_ml_actif.set(bool(ptt.get("mains_libres_actif", False)))
        self.var_ptt.set(str(ptt.get("clavier_secours") or self.config_mem.get("raccourci_ptt", "ctrl+shift+f9")))
        self._maj_label_ptt_hotas()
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
        self.var_hud_persp_auto.set(bool(hud.get("perspective_auto", True)))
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
        fc = str(vis.get("fournisseur_cloud", "openai")).strip().lower()
        for c, lbl, mods in self._vis_fournisseurs_cloud:
            if c == fc:
                self.var_vis_fourn_cloud.set(lbl)
                self.cb_vis_oa_mod["values"] = mods
                break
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

        cmdr = self.var_cmdr.get().strip()
        if not cmdr or cmdr in ("Commandant", "VotreNomCommandant"):
            infos = detecter_infos_journaux_ed(self.var_path_ed.get().strip())
            if infos["cmdr"]:
                self.var_cmdr.set(infos["cmdr"])
                self.lbl_stat_cmdr.config(text="● Détecté depuis les journaux ED", fg=PALETTE["success_fg"])

        self._maj_badges_chemins()

    def _collecter_ui_vers_memoire(self):
        # Secrets (Multi-IA + EDSM + CMDR)
        self.secrets_mem["openai_api_key"] = self.var_openai.get().strip()
        self.secrets_mem["gemini_api_key"] = self.var_gemini.get().strip()
        self.secrets_mem["mistral_api_key"] = self.var_mistral.get().strip()
        self.secrets_mem["groq_api_key"] = self.var_groq.get().strip()
        self.secrets_mem["openrouter_api_key"] = self.var_openrouter.get().strip()
        self.secrets_mem["custom_llm_api_key"] = self.var_custom_llm_key.get().strip()
        self.secrets_mem["edsm_api_key"] = self.var_edsm.get().strip()
        self.secrets_mem["cmdr_name"] = self.var_cmdr.get().strip() or "Commandant"
        self.secrets_mem["chemins"] = {
            "dossier_journaux_ed": self.var_path_ed.get().strip(),
        }

        # Identité, Cerveau Multi-IA & Voix
        self.config_mem["nom_ia"] = self.var_nom_ia.get().strip() or "Oscar"
        self.config_mem["personnalite_ia"] = self.txt_perso.get("1.0", "end").strip()
        f_std = self._code_fournisseur(self.var_fourn_std_label.get())
        f_sci = self._code_fournisseur(self.var_fourn_sci_label.get())

        def _extraire_modele_llm(fourn: str, val_lbl: str, defaut: str) -> str:
            v = str(val_lbl or "").strip()
            for code, lbl in (self._modeles_par_fournisseur.get(fourn) or self._llm_map):
                if v == lbl or v == code:
                    return code
            return v.split()[0] if v else defaut

        lst_on = [x.strip() for x in self.var_sci_activer.get().split(",") if x.strip()] or list(COMMANDES_SCI_ACTIVER_DEFAUT)
        lst_off = [x.strip() for x in self.var_sci_desactiver.get().split(",") if x.strip()] or list(COMMANDES_SCI_DESACTIVER_DEFAUT)
        ctx_fichiers = [x.strip() for x in self.var_ctx_ext_fichiers.get().split(";") if x.strip()]
        cerv_prev = self.config_mem.get("cerveau_ia") if isinstance(self.config_mem.get("cerveau_ia"), dict) else {}
        v_sci_mode = self._code_mode_voix_sci()
        if v_sci_mode == "local":
            self._voix_sci_loc_sel = self._extraire_code_voix_sci("local")
        elif v_sci_mode == "edge":
            self._voix_sci_edge_sel = self._extraire_code_voix_sci("edge")
        self.config_mem["cerveau_ia"] = {
            "fournisseur_standard": f_std,
            "modele_standard": _extraire_modele_llm(f_std, self.var_llm_std_label.get(), "gpt-4o-mini"),
            "fournisseur_scientifique": f_sci,
            "modele_scientifique": _extraire_modele_llm(f_sci, self.var_llm_sci_label.get(), "gpt-4.1-mini"),
            "nom_scientifique": self.var_nom_sci.get().strip(),
            "voix_scientifique_mode": v_sci_mode,
            "voix_scientifique": self._voix_sci_edge_sel or "fr-FR-RemyMultilingualNeural",
            "voix_locale_scientifique": self._voix_sci_loc_sel or "fr_FR-tom-medium",
            "vitesse_scientifique": f"{self.var_vitesse_sci_num.get():+d}%",
            "accuse_activer": self.var_accuse_sci_on.get().strip(),
            "accuse_desactiver": self.var_accuse_sci_off.get().strip(),
            "accuse_par_ia": False,
            "prompt_scientifique": self.txt_prompt_sci.get("1.0", "end").strip() or PROMPT_SCIENTIFIQUE_DEFAUT,
            "commandes_activer": lst_on,
            "commandes_desactiver": lst_off,
            "recherche_web_scientifique": bool(self.var_web_sci_actif.get()),
            "contexte_externe_actif": bool(self.var_ctx_ext_actif.get()),
            "contexte_externe_fichiers": ctx_fichiers,
            "contexte_externe_max_car": int(cerv_prev.get("contexte_externe_max_car", 12000) or 12000),
            "ollama_url": self.var_ollama_llm_url.get().strip() or "http://127.0.0.1:11434",
            "custom_base_url": self.var_custom_llm_url.get().strip(),
        }
        mot_tts = (self.var_tts_moteur.get() or "edge").strip().lower()
        if mot_tts == "local":
            self._voix_locale_sel = self._extraire_code_voix("local")
        else:
            self._voix_edge_sel = self._extraire_code_voix("edge")
        self.config_mem["tts"] = {
            "moteur": mot_tts,
            "voix": self._voix_edge_sel or "fr-FR-HenriNeural",
            "voix_locale": self._voix_locale_sel or "fr_FR-tom-medium",
            "vitesse": f"{self.var_vitesse_num.get():+d}%",
        }

        # PTT & Délais (V19 HOTAS natif + clavier secours + mains libres)
        rac_clav = self.var_ptt.get().strip() or "ctrl+shift+f9"
        self.config_mem["raccourci_ptt"] = rac_clav
        ptt_mem = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
        ptt_mem.update({
            "mode": self.var_ptt_mode.get() or "hold",
            "hotas_actif": bool(self.var_ptt_hotas_actif.get()),
            "hotas_device": self.var_ptt_hotas_dev.get().strip(),
            "hotas_key": self.var_ptt_hotas_key.get().strip(),
            "hotas_modifier_device": self.var_ptt_hotas_mod_dev.get().strip(),
            "hotas_modifier_key": self.var_ptt_hotas_mod_key.get().strip(),
            "hotas_device_2": self.var_ptt_hotas_dev2.get().strip(),
            "hotas_key_2": self.var_ptt_hotas_key2.get().strip(),
            "hotas_modifier_device_2": self.var_ptt_hotas_mod_dev2.get().strip(),
            "hotas_modifier_key_2": self.var_ptt_hotas_mod_key2.get().strip(),
            "clavier_secours": rac_clav,
            "mains_libres_actif": bool(self.var_ptt_ml_actif.get()),
        })
        self.config_mem["ptt"] = ptt_mem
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
        hud["perspective_auto"] = bool(self.var_hud_persp_auto.get())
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
        vis["fournisseur_cloud"] = self._code_vis_fournisseur_cloud()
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
        elif idx == 9:
            cerv = dict(self.config_mem.get("cerveau_ia") or {})
            cerv["fournisseur_scientifique"] = "openai"
            cerv["modele_scientifique"] = "gpt-4.1-mini"
            cerv["nom_scientifique"] = ""
            cerv["voix_scientifique_mode"] = "identique"
            cerv["voix_scientifique"] = "fr-FR-RemyMultilingualNeural"
            cerv["voix_locale_scientifique"] = "fr_FR-tom-medium"
            cerv["vitesse_scientifique"] = "+8%"
            cerv["accuse_activer"] = ACCUSE_SCI_ACTIVER_DEFAUT
            cerv["accuse_desactiver"] = ACCUSE_SCI_DESACTIVER_DEFAUT
            cerv["accuse_par_ia"] = False
            cerv["prompt_scientifique"] = PROMPT_SCIENTIFIQUE_DEFAUT
            cerv["commandes_activer"] = list(COMMANDES_SCI_ACTIVER_DEFAUT)
            cerv["commandes_desactiver"] = list(COMMANDES_SCI_DESACTIVER_DEFAUT)
            cerv["recherche_web_scientifique"] = False
            cerv["contexte_externe_actif"] = False
            cerv["contexte_externe_fichiers"] = []
            self.config_mem["cerveau_ia"] = cerv
            self._charger_valeurs_dans_ui()
        self._loading = False
        self._dirty_tabs.discard(idx)
        self._maj_indicateurs_sidebar()
        if not self._dirty_tabs:
            self.lbl_status_global.config(text="", fg=PALETTE["muted"])

    def _verifier_avant_enregistrement(self) -> list[str]:
        problemes = []
        f_std = self._code_fournisseur(self.var_fourn_std_label.get())
        if f_std == "openai":
            cle = self.var_openai.get().strip()
            if not cle or "VOTRE_CLE" in cle or not cle.startswith("sk-"):
                problemes.append("• Clé API OpenAI manquante ou invalide (doit commencer par sk-..., ou choisissez Ollama / Gemini dans l'onglet 2).")
        elif f_std == "gemini":
            if not self.var_gemini.get().strip():
                problemes.append("• Clé API Google Gemini manquante dans l'onglet 1.")
        elif f_std == "mistral":
            if not self.var_mistral.get().strip():
                problemes.append("• Clé API Mistral manquante (Onglet 1 -> Autres fournisseurs IA).")
        elif f_std == "groq":
            if not self.var_groq.get().strip():
                problemes.append("• Clé API Groq manquante (Onglet 1 -> Autres fournisseurs IA).")
        elif f_std == "openrouter":
            if not self.var_openrouter.get().strip():
                problemes.append("• Clé API OpenRouter manquante (Onglet 1 -> Autres fournisseurs IA).")
        elif f_std == "custom":
            if not self.var_custom_llm_url.get().strip():
                problemes.append("• URL du serveur Custom manquante (Onglet 1 -> Autres fournisseurs IA).")
        d_ed = os.path.expandvars(self.var_path_ed.get().strip())
        if not d_ed or not os.path.isdir(d_ed):
            problemes.append("• Dossier des journaux Elite Dangerous introuvable.")
        elif not (glob.glob(os.path.join(d_ed, "Journal.*.log")) or os.path.isfile(os.path.join(d_ed, "Status.json"))):
            problemes.append("• Aucun fichier Journal.*.log ni Status.json trouvé dans le dossier Elite Dangerous.")
        return problemes

    def _enregistrer_tout(self, fermer_apres: bool = True) -> bool:
        problemes = self._verifier_avant_enregistrement()
        if problemes:
            msg = (
                "Certains paramètres indispensables sont manquants ou invalides :\n\n"
                + "\n".join(problemes)
                + "\n\nIA_Elite ne pourra pas fonctionner correctement en l'état.\n"
                "Voulez-vous enregistrer quand même ?"
            )
            rep = dialogue_choix_sombre(
                self,
                titre="Configuration incomplète",
                entete="⚠ Paramètres incomplets détectés",
                message=msg,
                boutons=[("oui", "Enregistrer quand même", "accent"), (None, "Corriger", "normal")],
                couleur_entete="#FFC857",
                largeur=560,
            )
            if rep != "oui":
                return False

        try:
            self._collecter_ui_vers_memoire()
            ecrire_json_atomique(FICHIER_SECRETS, self.secrets_mem, backup=False)
            ecrire_json_atomique(FICHIER_CONFIG, self.config_mem, backup=True)
        except Exception as e:
            dialogue_choix_sombre(
                self,
                titre="Erreur d'enregistrement",
                entete="⛔ Impossible d'enregistrer la configuration",
                message=str(e),
                boutons=[("ok", "Fermer", "danger")],
                couleur_entete=PALETTE["danger_fg"],
                largeur=540,
            )
            return False

        self._dirty_tabs.clear()
        self._maj_indicateurs_sidebar()
        self.lbl_status_global.config(text="● Configuration enregistrée", fg=PALETTE["success_fg"])
        dialogue_choix_sombre(
            self,
            titre="Configuration enregistrée",
            entete="✓ Configuration IA_Elite enregistrée",
            message="Vos réglages ont été enregistrés avec succès (sauvegardes .bak créées).",
            boutons=[("ok", "OK", "accent")],
            couleur_entete=PALETTE["success_fg"],
            largeur=500,
        )
        if fermer_apres and self.winfo_exists():
            self.destroy()
        return True

    def _on_fermer(self):
        if not self._dirty_tabs:
            self.destroy()
            return
        rep = dialogue_choix_sombre(
            self,
            titre="Modifications non enregistrées",
            entete="⚠ Vous avez des modifications non enregistrées",
            message="Voulez-vous enregistrer vos réglages avant de quitter le Paramétreur ?",
            boutons=[
                ("save", "Enregistrer et quitter", "accent"),
                ("quit", "Quitter sans enregistrer", "danger"),
                (None, "Annuler", "normal"),
            ],
            couleur_entete="#FFC857",
            largeur=560,
        )
        if rep == "save":
            self._enregistrer_tout(fermer_apres=True)
        elif rep == "quit":
            self.destroy()


def main():
    app = ParametreurIAElite()
    app.mainloop()


if __name__ == "__main__":
    main()
