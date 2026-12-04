"""Assistant de première configuration IA_Elite (v19.0 — 3 étapes guidées, 100 % sans VoiceAttack)."""

import copy
import json
import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from binds_editor_gui import BindsEditorWindow
from modules.config_loader import (
    BASE_DIR,
    FICHIER_CONFIG,
    FICHIER_SECRETS,
    _CONFIG_DEFAUT,
    _SECRETS_DEFAUT,
    ecrire_json_atomique,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    detecter_dossier_journaux_ed,
    detecter_gpu_nvidia,
    detecter_infos_journaux_ed,
    ouvrir_documentation,
    tester_cle_openai,
)
from modules.gui_popups import PALETTE, _bouton
from modules.hotas_input import HotasListener, lister_peripheriques_hotas


def _charger_json_local(chemin: Path, defaut: dict) -> dict:
    res = copy.deepcopy(defaut)
    if chemin.exists():
        try:
            lu = json.loads(chemin.read_text(encoding="utf-8"))
            if isinstance(lu, dict):
                res.update(lu)
        except Exception:
            pass
    return res


class SetupWizardIAElite(tk.Tk):
    """Assistant de première configuration en 3 étapes (Clé API -> Commandes & Binds -> Bouton PTT HOTAS & Fin)."""

    def __init__(self):
        super().__init__()
        self.title("IA_Elite — Assistant de première configuration (v19.0 Autonome)")
        self.geometry("760x580")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)

        self.secrets = _charger_json_local(FICHIER_SECRETS, _SECRETS_DEFAUT)
        self.config_mem = _charger_json_local(FICHIER_CONFIG, _CONFIG_DEFAUT)
        self._step = 0
        self._exit_code = 1
        self._frames: list[tk.Frame] = []
        self._pills: list[tk.Label] = []

        # Détections automatiques préalables
        self.path_ed = detecter_dossier_journaux_ed() or self.secrets.get("chemins", {}).get("dossier_journaux_ed", "")
        infos_ed = detecter_infos_journaux_ed(self.path_ed)
        self.cmdr_nom = infos_ed.get("cmdr") or self.secrets.get("cmdr_name") or "Commandant"
        self.has_nvidia, self.gpu_label = detecter_gpu_nvidia()
        self.hotas_detectes = lister_peripheriques_hotas()

        self._construire_squelette()
        self._build_step1()
        self._build_step2()
        self._build_step3()
        self._afficher_step(0)

    def _construire_squelette(self):
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Bienvenue dans IA_Elite v19 (100 % autonome) !", bg=PALETTE["sidebar"], fg=PALETTE["text"], font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 8))

        stepper = tk.Frame(hdr, bg=PALETTE["sidebar"])
        stepper.pack(fill="x", padx=22, pady=(0, 12))
        noms = ["1. Clé API & Chemins", "2. Commandes & Binds", "3. Bouton PTT HOTAS & Fin"]
        for nom in noms:
            lbl = tk.Label(stepper, text=f"  {nom}  ", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9), padx=10, pady=5)
            lbl.pack(side="left", padx=(0, 12))
            self._pills.append(lbl)

        tk.Frame(self, bg=PALETTE["accent"], height=2).pack(fill="x")

        self.body = tk.Frame(self, bg=PALETTE["bg"])
        self.body.pack(fill="both", expand=True, padx=22, pady=16)

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")
        footer = tk.Frame(self, bg=PALETTE["sidebar"], height=56)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.btn_left = _bouton(footer, "Passer / Plus tard", self._on_left)
        self.btn_left.pack(side="left", padx=22, pady=12)
        self.btn_right = _bouton(footer, "Suivant  >", self._on_right, accent=True)
        self.btn_right.pack(side="right", padx=22, pady=12)

    def _build_step1(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text="Étape 1 — L'essentiel pour démarrer", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 2))
        tk.Label(f, text="Renseignez votre clé API OpenAI. Plus besoin de VoiceAttack : IA_Elite v19 est 100 % autonome !", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        hdr_k = tk.Frame(f, bg=PALETTE["card"])
        hdr_k.pack(fill="x", padx=18)
        tk.Label(hdr_k, text="Clé API OpenAI *", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self.lbl_stat_oa = tk.Label(hdr_k, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_stat_oa.pack(side="right")

        row_k = tk.Frame(f, bg=PALETTE["card"])
        row_k.pack(fill="x", padx=18, pady=(4, 14))
        self.var_oa = tk.StringVar(value=self.secrets.get("openai_api_key", ""))
        ent = tk.Entry(
            row_k, textvariable=self.var_oa, show="•", bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        )
        ent.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))

        def _toggle():
            hidden = ent.cget("show") == "•"
            ent.config(show="" if hidden else "•")
            btn_eye.config(text="Masquer" if hidden else "Afficher")
        btn_eye = _bouton(row_k, "Afficher", _toggle)
        btn_eye.pack(side="left", padx=(0, 6))
        _bouton(row_k, "Tester la clé", self._tester_oa).pack(side="right")

        tk.Label(f, text="Détections automatiques :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(0, 6))

        ed_ok = bool(self.path_ed and os.path.isdir(os.path.expandvars(self.path_ed)))
        hotas_txt = (
            ", ".join(f"{d.product_name} ({d.num_buttons} btns)" for d in self.hotas_detectes)
            if self.hotas_detectes else "Aucun HOTAS branché (clavier de secours actif)"
        )
        recap = [
            ("Dossier journaux Elite Dangerous", self.path_ed or "Non détecté (configurable dans le Paramétreur)", ed_ok),
            ("Contrôleurs HOTAS / Joysticks (DirectInput 8)", hotas_txt, bool(self.hotas_detectes)),
            ("Commandant & Matériel", f"CMDR {self.cmdr_nom}   |   {self.gpu_label}", True),
        ]
        for titre, val, ok in recap:
            box = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
            box.pack(fill="x", padx=18, pady=4)
            top = tk.Frame(box, bg="#131822")
            top.pack(fill="x", padx=12, pady=(6, 0))
            tk.Label(top, text=titre, bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
            tk.Label(top, text="● Détecté" if ok else "● Optionnel / À vérifier", bg="#131822", fg=PALETTE["success_fg"] if ok else PALETTE["warn_fg"], font=("Segoe UI", 8)).pack(side="right")
            tk.Label(box, text=val, bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w").pack(fill="x", padx=12, pady=(2, 6))

    def _build_step2(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text="Étape 2 — Configurer vos Commandes & Binds Elite Dangerous", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
        tk.Label(f, text="IA_Elite lit automatiquement vos 1 à 4 fichiers .binds actifs et remplit les raccourcis <Secondary> manquants.", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        safe = tk.Frame(f, bg="#13261E", highlightbackground="#2E6B47", highlightthickness=1)
        safe.pack(fill="x", padx=18, pady=(0, 18))
        tk.Label(safe, text="Zéro risque pour vos réglages actuels :", bg="#13261E", fg=PALETTE["success_fg"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(
            safe,
            text='• Votre fichier .binds original n\'est JAMAIS modifié (une copie dédiée "_IA_Elite" est créée).\n'
                 "• Vous pouvez aussi renommer vos boutons HOTAS à la volée pour l'antisèche vocale et le HUD !",
            bg="#13261E", fg="#C6F6D5", font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        _bouton(f, "⌨  Ouvrir l'Atelier Commandes & Binds", self._ouvrir_editeur_binds, accent=True).pack(pady=10, ipadx=18, ipady=6)

        st_box = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        st_box.pack(fill="x", padx=18, pady=(16, 12))
        self.lbl_sync_stat = tk.Label(
            st_box, text="Statut : Optionnel (vous pourrez aussi ouvrir cet atelier à tout moment depuis le Lanceur).",
            bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8)
        )
        self.lbl_sync_stat.pack(anchor="w", padx=12, pady=10)

    def _build_step3(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text="Étape 3 — Choisir votre bouton Push-To-Talk (HOTAS) & Terminer", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
        tk.Label(f, text="Choisissez le bouton de votre HOTAS qui servira à parler à votre copilote (comme une radio de bord).", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        ptt_cfg = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
        self._ptt_dev = str(ptt_cfg.get("hotas_device", "T16000M"))
        self._ptt_key = str(ptt_cfg.get("hotas_key", "Joy_3"))

        b1 = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["accent"], highlightthickness=1)
        b1.pack(fill="x", padx=18, pady=6)
        tk.Label(b1, text="Bouton Push-To-Talk (COM IA) :", bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
        row_p = tk.Frame(b1, bg="#131822")
        row_p.pack(fill="x", padx=12, pady=(0, 10))
        self.lbl_ptt_wiz = tk.Label(
            row_p, text=f"{self._ptt_dev} : {self._ptt_key}" if self._ptt_key else "Non configuré (clavier Ctrl+Maj+F9)",
            bg="#0D1015", fg="#4CE08A", font=("Consolas", 10, "bold"), padx=12, pady=6, width=32, anchor="w",
        )
        self.lbl_ptt_wiz.pack(side="left", padx=(0, 10))
        self.btn_cap_wiz = _bouton(row_p, "● Capturer mon bouton HOTAS...", self._capturer_ptt_wiz, accent=True)
        self.btn_cap_wiz.pack(side="left")

        tk.Label(
            f, text="Rappel : raccourci clavier de secours toujours actif sur Ctrl + Maj + F9 (modifiable dans le Paramétreur).",
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8),
        ).pack(anchor="w", padx=18, pady=(6, 14))

        row_b = tk.Frame(f, bg=PALETTE["card"])
        row_b.pack(fill="x", padx=18, pady=(6, 0))
        _bouton(row_b, "Ouvrir la documentation (PDF)", lambda: ouvrir_documentation()).pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=4)
        _bouton(row_b, "Ouvrir le Paramétreur complet", self._ouvrir_parametreur).pack(side="right", fill="x", expand=True, padx=(8, 0), ipady=4)

    def _capturer_ptt_wiz(self):
        self.btn_cap_wiz.config(text="⏳ Appuyez sur votre bouton HOTAS (10s)...", state="disabled")
        def _tache():
            hl = HotasListener()
            hl.demarrer()
            ev = hl.capturer_prochain_bouton(timeout_s=10.0)
            hl.arreter()
            def _fin():
                self.btn_cap_wiz.config(text="● Capturer mon bouton HOTAS...", state="normal")
                if ev is not None:
                    self._ptt_dev = ev.device_ed
                    self._ptt_key = ev.key_ed
                    self.lbl_ptt_wiz.config(text=f"{ev.product_name} ({ev.device_ed}) : {ev.key_ed}", fg="#4CE08A")
                    ptt_cfg = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
                    ptt_cfg["hotas_actif"] = True
                    ptt_cfg["hotas_device"] = ev.device_ed
                    ptt_cfg["hotas_key"] = ev.key_ed
                    self.config_mem["ptt"] = ptt_cfg
                    ecrire_json_atomique(FICHIER_CONFIG, self.config_mem, backup=True)
                else:
                    messagebox.showinfo("Capture HOTAS", "Aucun bouton détecté dans les 10 secondes.", parent=self)
            self.after(0, _fin)
        threading.Thread(target=_tache, daemon=True).start()

    def _afficher_step(self, idx: int):
        self._step = idx
        for i, fr in enumerate(self._frames):
            if i == idx:
                fr.pack(fill="both", expand=True)
            else:
                fr.pack_forget()
        for i, pill in enumerate(self._pills):
            if i == idx:
                pill.config(bg=PALETTE["accent_dim"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"))
            elif i < idx:
                pill.config(bg="#13261E", fg=PALETTE["success_fg"], font=("Segoe UI", 9))
            else:
                pill.config(bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9))

        if idx == 0:
            self.btn_left.config(text="Passer / Plus tard")
            self.btn_right.config(text="Suivant  >")
        elif idx == 1:
            self.btn_left.config(text="<  Précédent")
            self.btn_right.config(text="Suivant  >")
        else:
            self.btn_left.config(text="<  Précédent")
            self.btn_right.config(text="Terminer et ouvrir le Lanceur")

    def _tester_oa(self):
        cle = self.var_oa.get().strip()
        self.lbl_stat_oa.config(text="Test en cours...", fg=PALETTE["muted"])
        def _run():
            ok, msg = tester_cle_openai(cle)
            self.after(0, lambda: self.lbl_stat_oa.config(
                text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
            ))
        threading.Thread(target=_run, daemon=True).start()

    def _sauver_etape1(self):
        self.secrets["openai_api_key"] = self.var_oa.get().strip()
        self.secrets["cmdr_name"] = self.cmdr_nom
        self.secrets["chemins"] = {"dossier_journaux_ed": self.path_ed}
        ecrire_json_atomique(FICHIER_SECRETS, self.secrets, backup=False)

    def _ouvrir_editeur_binds(self):
        win = BindsEditorWindow(parent=self)
        self.wait_window(win)
        self.lbl_sync_stat.config(text="● Atelier Commandes & Binds consulté.", fg=PALETTE["success_fg"])

    def _ouvrir_parametreur(self):
        pyw = BASE_DIR / ".venv" / "Scripts" / "pythonw.exe"
        exe = str(pyw) if pyw.is_file() else sys.executable
        subprocess.Popen([exe, str(BASE_DIR / "config_gui.py")], cwd=str(BASE_DIR))

    def _on_left(self):
        if self._step == 0:
            self.destroy()
        else:
            self._afficher_step(self._step - 1)

    def _on_right(self):
        if self._step == 0:
            cle = self.var_oa.get().strip()
            if not cle or not cle.startswith("sk-"):
                if not messagebox.askyesno(
                    "Clé OpenAI manquante",
                    "Votre clé OpenAI semble manquante ou invalide (doit commencer par sk-...).\n"
                    "Vous pourrez la saisir plus tard dans le Paramétreur.\n\nContinuer quand même ?",
                    parent=self,
                ):
                    return
            self._sauver_etape1()
            self._afficher_step(1)
        elif self._step == 1:
            self._afficher_step(2)
        else:
            self._exit_code = 0
            pyw = BASE_DIR / ".venv" / "Scripts" / "pythonw.exe"
            exe = str(pyw) if pyw.is_file() else sys.executable
            subprocess.Popen([exe, str(BASE_DIR / "launcher_gui.py")], cwd=str(BASE_DIR))
            self.destroy()


def main():
    app = SetupWizardIAElite()
    app.mainloop()
    sys.exit(app._exit_code)


if __name__ == "__main__":
    main()
