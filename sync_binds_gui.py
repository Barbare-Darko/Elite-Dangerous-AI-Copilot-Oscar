"""Interface graphique moderne pour sync_binds.py — Synchronisation sécurisée des touches Elite Dangerous."""

import os
import re
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import sync_binds
from modules.gui_helpers import activer_barre_titre_sombre, centrer_sur_parent
from modules.gui_popups import PALETTE, _bouton


def _trouver_dossier_bindings_ed() -> Path:
    local_app = os.environ.get("LOCALAPPDATA", "")
    base = Path(local_app) if local_app else Path.home() / "AppData" / "Local"
    return base / "Frontier Developments" / "Elite Dangerous" / "Options" / "Bindings"


def _nom_destination_binds(source: Path) -> tuple[str, Path]:
    nom_base = source.stem
    version_ext = ""
    m = re.search(r"\.(4\.\d)$", nom_base)
    if m:
        nom_sans_ver = nom_base[:m.start()]
        version_ext = f".{m.group(1)}"
    else:
        nom_sans_ver = nom_base

    if nom_sans_ver.endswith("_IA_Elite") or nom_sans_ver.endswith("_Oscar"):
        preset = f"{nom_sans_ver}_Maj"
    else:
        preset = f"{nom_sans_ver}_IA_Elite"
    return preset, source.parent / f"{preset}{version_ext}.binds"


class SyncBindsWindow(tk.Toplevel):
    """Fenêtre moderne de synchronisation des touches Elite Dangerous (utilisable seule ou depuis le Lanceur/Wizard)."""

    def __init__(self, parent=None, on_sync_done=None):
        self._standalone = parent is None
        if self._standalone:
            self._root_owner = tk.Tk()
            self._root_owner.withdraw()
            super().__init__(self._root_owner)
        else:
            self._root_owner = None
            super().__init__(parent)
            self.transient(parent)

        self.title("IA_Elite — Synchronisation sécurisée des touches (sync_binds)")
        self.geometry("860x660")
        self.minsize(780, 580)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)
        if parent is not None:
            centrer_sur_parent(self, parent)

        self._on_sync_done = on_sync_done
        self._dossier_binds = _trouver_dossier_bindings_ed()
        self._binds_list: list[Path] = []
        self._lignes_rapport: list[tuple[str, str, str, str]] = []  # (cat, action, touche, detail)
        self._filtre_actif = "all"

        self._configurer_styles()
        self._construire_ui()
        self._charger_profils()

        self.protocol("WM_DELETE_WINDOW", self._fermer)

    def _configurer_styles(self):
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
            fieldbackground=[("readonly", PALETTE["input"]), ("focus", PALETTE["input"]), ("!focus", PALETTE["input"])],
            foreground=[("readonly", PALETTE["text"]), ("focus", PALETTE["text"]), ("!focus", PALETTE["text"])],
            selectbackground=[("readonly", PALETTE["input"])],
            selectforeground=[("readonly", PALETTE["text"])],
        )
        style.configure(
            "Treeview",
            background=PALETTE["input"],
            foreground=PALETTE["text"],
            fieldbackground=PALETTE["input"],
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
        style.map("Treeview", background=[("selected", "#243042")])

    def _construire_ui(self):
        # En-tête pleine largeur + filet orange
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Synchronisation des touches Elite Dangerous", bg=PALETTE["sidebar"], fg=PALETTE["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(12, 2))
        tk.Label(hdr, text="Complète uniquement les emplacements secondaires (<Secondary>) libres, avec détection des collisions par domaine.", bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=20, pady=(0, 10))
        tk.Frame(self, bg=PALETTE["accent"], height=2).pack(fill="x")

        body = tk.Frame(self, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=20, pady=12)

        # Bandeau vert rassurant
        banner = tk.Frame(body, bg="#13261E", highlightbackground="#2E6B47", highlightthickness=1)
        banner.pack(fill="x", pady=(0, 10))
        tk.Label(
            banner,
            text="Sécurité garantie : votre profil .binds original n'est JAMAIS modifié. Une copie dédiée \"_IA_Elite\" est créée automatiquement.\n"
                 "Rappel : si vous utilisez des profils différents selon le mode (Général, Vaisseau, VRS, À pied), synchronisez chacun d'eux.",
            bg="#13261E", fg="#9AE6B4", font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", padx=12, pady=8)

        # Carte 1 : Sélection profil
        c1 = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        c1.pack(fill="x", pady=(0, 10))
        tk.Label(c1, text="1. Profil de touches Elite Dangerous à copier", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(10, 4))

        row_cb = tk.Frame(c1, bg=PALETTE["card"])
        row_cb.pack(fill="x", padx=14, pady=(2, 6))
        self.var_profil = tk.StringVar()
        self.cb_profils = ttk.Combobox(row_cb, textvariable=self.var_profil, state="readonly", style="Dark.TCombobox")
        self.cb_profils.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 8))
        self.cb_profils.bind("<<ComboboxSelected>>", lambda _e: self._maj_apercu_dest())
        _bouton(row_cb, "Actualiser", self._charger_profils).pack(side="right")

        row_act = tk.Frame(c1, bg=PALETTE["card"])
        row_act.pack(fill="x", padx=14, pady=(2, 12))
        self.lbl_dest = tk.Label(row_act, text="Fichier généré : —", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"))
        self.lbl_dest.pack(side="left")
        _bouton(row_act, "> Synchroniser mes touches", lambda: self._lancer_synchro(simulation=False), accent=True).pack(side="right", padx=(8, 0))
        _bouton(row_act, "Mode Simulation (test)", lambda: self._lancer_synchro(simulation=True)).pack(side="right")

        # Carte 2 : Rapport + 4 filtres cliquables
        c2 = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        c2.pack(fill="both", expand=True)
        tk.Label(c2, text="2. Rapport de synchronisation", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(10, 6))

        bar_f = tk.Frame(c2, bg=PALETTE["card"])
        bar_f.pack(fill="x", padx=14, pady=(0, 8))
        self.btn_f_all = _bouton(bar_f, "Toutes (0)", lambda: self._filtrer("all"))
        self.btn_f_sync = _bouton(bar_f, "● Ajoutées (0)", lambda: self._filtrer("sync"))
        self.btn_f_ok = _bouton(bar_f, "● Déjà OK (0)", lambda: self._filtrer("ok"))
        self.btn_f_conf = _bouton(bar_f, "● Conflits (0)", lambda: self._filtrer("conflit"), danger=True)
        for b in (self.btn_f_all, self.btn_f_sync, self.btn_f_ok, self.btn_f_conf):
            b.pack(side="left", padx=(0, 8))

        tw = tk.Frame(c2, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree = ttk.Treeview(tw, columns=("action", "touche", "statut"), show="headings", yscrollcommand=sb.set)
        self.tree.heading("action", text="Action Elite Dangerous")
        self.tree.heading("touche", text="Touche <Secondary>")
        self.tree.heading("statut", text="Statut / Détail conflit")
        self.tree.column("action", width=260)
        self.tree.column("touche", width=160)
        self.tree.column("statut", width=340)
        self.tree.tag_configure("sync", foreground=PALETTE["success_fg"])
        self.tree.tag_configure("ok", foreground=PALETTE["muted"])
        self.tree.tag_configure("conflit", foreground="#FF5C5C")
        self.tree.pack(side="left", fill="both", expand=True)
        sb.config(command=self.tree.yview)

        self.lbl_aide_conflit = tk.Label(
            c2,
            text="(i) En cas de conflit (rouge) : libérez la touche en conflit dans Elite Dangerous puis relancez sync_binds, ou adaptez la touche dans VoiceAttack.",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8), wraplength=780, justify="left"
        )
        self.lbl_aide_conflit.pack(anchor="w", padx=14, pady=(0, 10))

        # Pied de fenêtre
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")
        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=52)
        footer.pack(fill="x", side="bottom")
        tk.Label(
            footer, text='(i) Sélectionnez ensuite le profil "..._IA_Elite" dans Elite Dangerous -> Options -> Commandes.',
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 8)
        ).pack(side="left", padx=16, pady=14)
        _bouton(footer, "Fermer", self._fermer, width=12).pack(side="right", padx=16, pady=10)

    def _charger_profils(self):
        self._binds_list = []
        if not self._dossier_binds.is_dir():
            self.cb_profils["values"] = []
            self.var_profil.set("")
            self.lbl_dest.config(text=f"Dossier Bindings introuvable : {self._dossier_binds}")
            return

        actifs_map = sync_binds.detecter_profils_actifs_ed(self._dossier_binds)
        fichiers = sorted(self._dossier_binds.glob("*.binds"), key=lambda p: p.stat().st_mtime, reverse=True)
        labels = []
        idx_select = 0
        for p in fichiers:
            if p.name.startswith("Test_Sync_"):
                continue
            self._binds_list.append(p)
            stem_base = re.sub(r"\.4\.\d$", "", p.stem)
            cats = actifs_map.get(stem_base) or actifs_map.get(p.stem)
            if cats:
                lbl = f"{p.name}   [Profil actif : {', '.join(cats)}]"
                if idx_select == 0 and len(labels) > 0:
                    idx_select = len(labels)
            else:
                lbl = p.name
            labels.append(lbl)

        self.cb_profils["values"] = labels
        if labels:
            self.cb_profils.current(idx_select)
            self._maj_apercu_dest()
        else:
            self.lbl_dest.config(text="Aucun fichier .binds trouvé dans Elite Dangerous.")

    def _profil_selectionne(self) -> Path | None:
        idx = self.cb_profils.current()
        if 0 <= idx < len(self._binds_list):
            return self._binds_list[idx]
        return None

    def _maj_apercu_dest(self):
        src = self._profil_selectionne()
        if not src:
            self.lbl_dest.config(text="Fichier généré : —")
            return
        _preset, dest = _nom_destination_binds(src)
        self.lbl_dest.config(text=f"Fichier généré : {dest.name}")

    def _lancer_synchro(self, simulation: bool = False):
        src = self._profil_selectionne()
        if not src:
            messagebox.showwarning("Aucun profil", "Sélectionnez d'abord un fichier .binds Elite Dangerous.", parent=self)
            return

        ref_path = sync_binds.trouver_fichier_binds_reference()
        if not ref_path:
            messagebox.showerror("Référence introuvable", "Le fichier de référence HOTAS TOUS MODES.4.2.binds est introuvable.", parent=self)
            return

        actions_ref = sync_binds.analyser_binds_reference(ref_path)
        preset_nom, dest_path = _nom_destination_binds(src)

        try:
            if simulation:
                with tempfile.TemporaryDirectory() as td:
                    tmp_dest = Path(td) / dest_path.name
                    bilan = sync_binds.injecter_dans_binds(src, tmp_dest, preset_nom, actions_ref)
            else:
                bilan = sync_binds.injecter_dans_binds(src, dest_path, preset_nom, actions_ref)
        except Exception as e:
            messagebox.showerror("Erreur de synchronisation", str(e), parent=self)
            return

        self._lignes_rapport = []
        for tag, ctx, key, mods in bilan["synchronisees"]:
            t_str = f"{key}" + (f" + {'+'.join(mods)}" if mods else "")
            self._lignes_rapport.append(("sync", f"{tag} ({ctx})", t_str, "Ajoutée dans <Secondary>"))
        for tag, ctx, key, mods in bilan["deja_configurees"]:
            t_str = f"{key}" + (f" + {'+'.join(mods)}" if mods else "")
            self._lignes_rapport.append(("ok", f"{tag} ({ctx})", t_str, "Déjà configurée (identique)"))
        for tag, ctx, key, mods, info in bilan["conflits"]:
            t_str = f"{key}" + (f" + {'+'.join(mods)}" if mods else "")
            self._lignes_rapport.append(("conflit", f"{tag} ({ctx})", t_str, info))

        n_all = len(self._lignes_rapport)
        n_sync = len(bilan["synchronisees"])
        n_ok = len(bilan["deja_configurees"])
        n_conf = len(bilan["conflits"])

        self.btn_f_all.config(text=f"Toutes ({n_all})")
        self.btn_f_sync.config(text=f"● Ajoutées ({n_sync})", fg=PALETTE["success_fg"])
        self.btn_f_ok.config(text=f"● Déjà OK ({n_ok})", fg=PALETTE["muted"])
        self.btn_f_conf.config(text=f"● Conflits ({n_conf})")

        self._filtrer("conflit" if n_conf > 0 else "all")

        if simulation:
            messagebox.showinfo(
                "Simulation terminée",
                f"Simulation réussie (aucun fichier modifié dans Elite Dangerous) :\n"
                f"• {n_sync} touche(s) à ajouter\n• {n_ok} déjà OK\n• {n_conf} conflit(s) détecté(s).",
                parent=self,
            )
        else:
            if self._on_sync_done:
                self._on_sync_done(dest_path.name, n_sync, n_conf)
            messagebox.showinfo(
                "Synchronisation réussie",
                f"Profil généré : {dest_path.name}\n\n"
                f"• {n_sync} touche(s) ajoutée(s)\n• {n_ok} déjà OK\n• {n_conf} conflit(s)\n\n"
                f"Sélectionnez « {preset_nom} » dans Elite Dangerous -> Options -> Commandes.",
                parent=self,
            )

    def _filtrer(self, cat: str):
        self._filtre_actif = cat
        self.tree.delete(*self.tree.get_children())
        for c, action, touche, detail in self._lignes_rapport:
            if cat != "all" and c != cat:
                continue
            self.tree.insert("", "end", values=(action, touche, detail), tags=(c,))

    def _fermer(self):
        self.destroy()
        if self._standalone and self._root_owner is not None:
            self._root_owner.destroy()


def main():
    win = SyncBindsWindow()
    win.mainloop()


if __name__ == "__main__":
    main()
