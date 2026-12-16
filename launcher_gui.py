"""Lanceur global graphique IA_Elite (v19.0) — Point d'entrée unique Menu Démarrer / Bureau."""

import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from modules.config_loader import (
    APP_VERSION,
    BASE_DIR,
    CMDR_NAME,
    DATA_ROOT,
    NOM_IA,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    detecter_gpu_nvidia,
    ouvrir_documentation,
    ouvrir_dossier_explorateur,
)
from modules.gui_popups import PALETTE
from modules.i18n import tr


def _python_exec(gui: bool = True) -> str:
    """Retourne l'interpréteur Python du .venv si présent, sinon sys.executable."""
    exe_name = "pythonw.exe" if gui else "python.exe"
    venv_py = BASE_DIR / ".venv" / "Scripts" / exe_name
    if venv_py.is_file():
        return str(venv_py)
    if gui and sys.executable.lower().endswith("python.exe"):
        pyw = Path(sys.executable).with_name("pythonw.exe")
        if pyw.is_file():
            return str(pyw)
    return sys.executable


class LanceurIAElite(tk.Tk):
    """Fenêtre principale du lanceur global IA_Elite (3 boutons + Doc + Dossier de données)."""

    def __init__(self):
        super().__init__()
        self.title(f"IA_Elite — {tr('Lanceur', 'Launcher')} ({APP_VERSION})")
        self.geometry("560x440")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)

        self._construire_ui()

    def _construire_ui(self):
        # En-tête pleine largeur + filet orange
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        top_t = tk.Frame(hdr, bg=PALETTE["sidebar"])
        top_t.pack(fill="x", padx=22, pady=(14, 4))
        tk.Label(top_t, text="IA_Elite", bg=PALETTE["sidebar"], fg=PALETTE["accent"], font=("Segoe UI", 18, "bold")).pack(side="left")
        tk.Label(top_t, text=tr("  Copilote IA pour Elite Dangerous", "  AI Copilot for Elite Dangerous"), bg=PALETTE["sidebar"], fg=PALETTE["text"], font=("Segoe UI", 12, "bold")).pack(side="left", pady=(4, 0))

        _has_gpu, gpu_txt = detecter_gpu_nvidia()
        gpu_court = "NVIDIA CUDA" if _has_gpu else "CPU (auto)"
        tk.Label(
            hdr,
            text=f"{tr('Copilote actif', 'Active copilot')} : {NOM_IA}   |   CMDR {CMDR_NAME}   |   STT : {gpu_court}",
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9)
        ).pack(anchor="w", padx=22, pady=(0, 12))
        tk.Frame(self, bg=PALETTE["accent"], height=2).pack(fill="x")

        # Zone des 3 gros boutons
        body = tk.Frame(self, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=22, pady=18)

        self._gros_bouton(
            body,
            titre=tr(">  Lancer IA_Elite", ">  Launch IA_Elite"),
            sous_titre=tr("Démarre votre copilote vocal 100 % autonome", "Starts your 100% standalone voice copilot"),
            command=self._lancer_copilote,
            primaire=True,
        )
        self._gros_bouton(
            body,
            titre=tr("⚙  Paramétrer IA_Elite", "⚙  Configure IA_Elite"),
            sous_titre=tr("Clés API, identité, voix, HUD Overlay, Vision, synonymes et commandes", "API keys, identity, voice, HUD Overlay, Vision, synonyms & commands"),
            command=self._lancer_parametreur,
        )
        self._gros_bouton(
            body,
            titre=tr("⌨  Atelier Commandes & Binds (HOTAS / Voix)", "⌨  Bindings & Commands Workshop (HOTAS / Voice)"),
            sous_titre=tr("Configure vos touches par mode, noms de boutons HOTAS, macros et fiches mémo", "Configure your keys by mode, HOTAS button names, macros & cheat sheets"),
            command=self._lancer_atelier_binds,
        )

        # Pied de fenêtre
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")
        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=44)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        lnk_doc = tk.Label(footer, text=tr("Ouvrir la documentation (PDF)", "Open Documentation (PDF)"), bg=PALETTE["sidebar"], fg="#6FA8FF", font=("Segoe UI", 9), cursor="hand2")
        lnk_doc.pack(side="left", padx=(20, 18), pady=12)
        lnk_doc.bind("<Button-1>", lambda _e: self._ouvrir_doc())

        lnk_data = tk.Label(footer, text=tr("Dossier de données", "Data folder"), bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9), cursor="hand2")
        lnk_data.pack(side="left", padx=6, pady=12)
        lnk_data.bind("<Button-1>", lambda _e: ouvrir_dossier_explorateur(str(DATA_ROOT)))

        tk.Label(footer, text=f"{APP_VERSION} — {tr('FR (Autonome)', 'EN (Standalone)')}", bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(side="right", padx=20, pady=12)

    def _gros_bouton(self, parent, titre: str, sous_titre: str, command, primaire: bool = False):
        bg = PALETTE["accent"] if primaire else PALETTE["card"]
        hover = "#FF8A2B" if primaire else "#222938"
        fg_t = "#0D1015" if primaire else PALETTE["text"]
        fg_s = "#2A1504" if primaire else PALETTE["muted"]
        border = PALETTE["accent"] if primaire else PALETTE["border"]

        card = tk.Frame(parent, bg=bg, highlightbackground=border, highlightthickness=1, cursor="hand2")
        card.pack(fill="x", pady=(0, 12))
        lbl_t = tk.Label(card, text=titre, bg=bg, fg=fg_t, font=("Segoe UI", 13 if primaire else 11, "bold"), anchor="w", cursor="hand2")
        lbl_t.pack(fill="x", padx=18, pady=(12, 2))
        lbl_s = tk.Label(card, text=sous_titre, bg=bg, fg=fg_s, font=("Segoe UI", 8), anchor="w", cursor="hand2")
        lbl_s.pack(fill="x", padx=18, pady=(0, 12))

        def _enter(_e):
            for w in (card, lbl_t, lbl_s):
                w.config(bg=hover)
        def _leave(_e):
            for w in (card, lbl_t, lbl_s):
                w.config(bg=bg)
        for w in (card, lbl_t, lbl_s):
            w.bind("<Enter>", _enter)
            w.bind("<Leave>", _leave)
            w.bind("<Button-1>", lambda _e: command())

    def _lancer_copilote(self):
        """Ouvre la Console de bord IA_Elite (mode autonome v19)."""
        pyw = _python_exec(gui=True)
        script = BASE_DIR / "console_gui.py"
        if not script.is_file():
            messagebox.showerror("Fichier introuvable", f"Impossible de trouver {script}", parent=self)
            return
        try:
            proc = subprocess.Popen([pyw, str(script)], cwd=str(BASE_DIR))
            if os.name == "nt":
                try:
                    import ctypes
                    ctypes.windll.user32.AllowSetForegroundWindow(proc.pid)
                except Exception:
                    pass
            self.withdraw()
            self.after(300, self.destroy)
        except Exception as e:
            messagebox.showerror("Erreur de lancement", f"Impossible d'ouvrir la Console de bord :\n{e}", parent=self)

    def _lancer_parametreur(self):
        pyw = _python_exec(gui=True)
        subprocess.Popen([pyw, str(BASE_DIR / "config_gui.py")], cwd=str(BASE_DIR))

    def _lancer_atelier_binds(self):
        from binds_editor_gui import BindsEditorWindow
        BindsEditorWindow(parent=self)

    def _ouvrir_doc(self):
        ok, msg = ouvrir_documentation()
        if not ok:
            messagebox.showwarning("Documentation", msg, parent=self)


def main():
    app = LanceurIAElite()
    app.mainloop()


if __name__ == "__main__":
    main()
