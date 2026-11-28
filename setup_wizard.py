"""Assistant de première configuration IA_Elite (v18.0 — 3 étapes guidées post-installation)."""

import copy
import json
import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from modules.config_loader import (
    BASE_DIR,
    FICHIER_SECRETS,
    _SECRETS_DEFAUT,
    ecrire_json_atomique,
    valider_chemin_voiceattack,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    detecter_dossier_journaux_ed,
    detecter_gpu_nvidia,
    detecter_infos_journaux_ed,
    detecter_voiceattack,
    ouvrir_documentation,
    ouvrir_dossier_explorateur,
    tester_cle_openai,
)
from modules.gui_popups import PALETTE, _bouton
from sync_binds_gui import SyncBindsWindow


def _charger_secrets() -> dict:
    res = copy.deepcopy(_SECRETS_DEFAUT)
    if FICHIER_SECRETS.exists():
        try:
            lu = json.loads(FICHIER_SECRETS.read_text(encoding="utf-8"))
            if isinstance(lu, dict):
                res.update(lu)
        except Exception:
            pass
    return res


class SetupWizardIAElite(tk.Tk):
    """Assistant de première configuration en 3 étapes (Clé API -> sync_binds -> VoiceAttack & Fin)."""

    def __init__(self, va_path_override: str = ""):
        super().__init__()
        self.title("IA_Elite — Assistant de première configuration (v18.0)")
        self.geometry("760x570")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)

        self.secrets = _charger_secrets()
        self._step = 0
        self._exit_code = 1  # 1 = annulé/fermé en cours de route, 0 = terminé proprement
        self._frames: list[tk.Frame] = []
        self._pills: list[tk.Label] = []

        # Détections automatiques préalables
        self.path_ed = detecter_dossier_journaux_ed() or self.secrets.get("chemins", {}).get("dossier_journaux_ed", "")
        self.path_va = va_path_override or detecter_voiceattack() or self.secrets.get("chemins", {}).get("chemin_voiceattack", "")
        infos_ed = detecter_infos_journaux_ed(self.path_ed)
        self.cmdr_nom = infos_ed.get("cmdr") or self.secrets.get("cmdr_name") or "Commandant"
        self.has_nvidia, self.gpu_label = detecter_gpu_nvidia()

        self._construire_squelette()
        self._build_step1()
        self._build_step2()
        self._build_step3()
        self._afficher_step(0)

    def _construire_squelette(self):
        # En-tête pleine largeur + stepper 3 étapes
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Bienvenue dans IA_Elite !", bg=PALETTE["sidebar"], fg=PALETTE["text"], font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 8))

        stepper = tk.Frame(hdr, bg=PALETTE["sidebar"])
        stepper.pack(fill="x", padx=22, pady=(0, 12))
        noms = ["1. Clé API & Chemins", "2. Touches Elite (sync_binds)", "3. VoiceAttack & Fin"]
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
        tk.Label(f, text="Renseignez votre clé API OpenAI (les chemins ont déjà été détectés automatiquement).", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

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
        va_ok = valider_chemin_voiceattack(self.path_va)
        recap = [
            ("Dossier journaux Elite Dangerous", self.path_ed or "Non détecté (configurable dans le Paramétreur)", ed_ok),
            ("Exécutable VoiceAttack", self.path_va or "Non détecté", va_ok),
            ("Commandant & Matériel", f"CMDR {self.cmdr_nom}   |   {self.gpu_label}", True),
        ]
        for titre, val, ok in recap:
            box = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
            box.pack(fill="x", padx=18, pady=4)
            top = tk.Frame(box, bg="#131822")
            top.pack(fill="x", padx=12, pady=(6, 0))
            tk.Label(top, text=titre, bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
            tk.Label(top, text="● Trouvé" if ok else "● À vérifier", bg="#131822", fg=PALETTE["success_fg"] if ok else PALETTE["warn_fg"], font=("Segoe UI", 8)).pack(side="right")
            tk.Label(box, text=val, bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w").pack(fill="x", padx=12, pady=(2, 6))

    def _build_step2(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text="Étape 2 — Synchroniser vos touches Elite Dangerous", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
        tk.Label(f, text="Pour qu'IA_Elite puisse piloter votre vaisseau à la voix, il doit connaître vos raccourcis clavier.", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        safe = tk.Frame(f, bg="#13261E", highlightbackground="#2E6B47", highlightthickness=1)
        safe.pack(fill="x", padx=18, pady=(0, 18))
        tk.Label(safe, text="Zéro risque pour vos réglages actuels :", bg="#13261E", fg=PALETTE["success_fg"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(
            safe,
            text='• Votre fichier .binds original n\'est JAMAIS modifié (une copie dédiée "_IA_Elite" est créée).\n'
                 "• Seules les cases secondaires libres sont complétées, avec détection automatique des conflits.",
            bg="#13261E", fg="#C6F6D5", font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        _bouton(f, ">  Ouvrir l'assistant sync_binds", self._ouvrir_sync_binds, accent=True).pack(pady=10, ipadx=18, ipady=6)

        st_box = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        st_box.pack(fill="x", padx=18, pady=(16, 12))
        self.lbl_sync_stat = tk.Label(
            st_box, text="Statut : En attente (vous pourrez aussi faire cette étape plus tard depuis le Lanceur IA_Elite).",
            bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8)
        )
        self.lbl_sync_stat.pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(
            st_box, text="Rappel : si vous utilisez plusieurs profils (Général, Vaisseau, VRS, À pied), pensez à tous les synchroniser.",
            bg="#131822", fg=PALETTE["warn_fg"], font=("Segoe UI", 8)
        ).pack(anchor="w", padx=12, pady=(0, 8))

    def _build_step3(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text="Étape 3 — Derniers réglages dans VoiceAttack (2 minutes)", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
        tk.Label(f, text="IA_Elite est prêt ! Il ne reste que 2 réglages rapides à faire dans VoiceAttack :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        b1 = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        b1.pack(fill="x", padx=18, pady=4)
        b1_l = tk.Frame(b1, bg="#131822")
        b1_l.pack(side="left", fill="x", expand=True, padx=12, pady=8)
        tk.Label(b1_l, text="1. Importer le profil IA_Elite (.vap) dans VoiceAttack", bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(b1_l, text="Dans VoiceAttack : cliquez sur l'icône Profil -> Importer un profil -> sélectionnez le .vap.", bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8), wraplength=440, justify="left").pack(anchor="w")
        _bouton(b1, "Ouvrir dossier .vap", lambda: ouvrir_dossier_explorateur(str(BASE_DIR / "data"))).pack(side="right", padx=12, pady=10)

        b2 = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        b2.pack(fill="x", padx=18, pady=6)
        tk.Label(b2, text="2. Affecter votre bouton Push-To-Talk (HOTAS / clavier)", bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(b2, text="Dans VoiceAttack, éditez COM_IA_ON et COM_IA_OFF pour choisir votre bouton de micro.", bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(anchor="w", padx=12)
        tk.Label(b2, text="(Rappel : lancez toujours VoiceAttack en mode normal, jamais en Administrateur.)", bg="#131822", fg=PALETTE["warn_fg"], font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(2, 8))

        tk.Label(f, text="Aller plus loin (personnaliser la voix, le HUD, la Vision ou consulter le guide) :", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(12, 6))
        row_b = tk.Frame(f, bg=PALETTE["card"])
        row_b.pack(fill="x", padx=18)
        _bouton(row_b, "Ouvrir la documentation (PDF)", lambda: ouvrir_documentation()).pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=4)
        _bouton(row_b, "Ouvrir le Paramétreur complet", self._ouvrir_parametreur).pack(side="right", fill="x", expand=True, padx=(8, 0), ipady=4)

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
        self.secrets["chemins"] = {
            "dossier_journaux_ed": self.path_ed,
            "chemin_voiceattack": self.path_va,
        }
        ecrire_json_atomique(FICHIER_SECRETS, self.secrets, backup=True)

    def _ouvrir_sync_binds(self):
        def _done(dest_nom, n_sync, n_conf):
            self.lbl_sync_stat.config(
                text=f"● Synchronisé : {dest_nom} ({n_sync} ajoutée(s), {n_conf} conflit(s))",
                fg=PALETTE["success_fg"] if n_conf == 0 else PALETTE["warn_fg"],
            )
        SyncBindsWindow(parent=self, on_sync_done=_done)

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
    va_arg = sys.argv[1] if len(sys.argv) > 1 else ""
    app = SetupWizardIAElite(va_path_override=va_arg)
    app.mainloop()
    sys.exit(app._exit_code)


if __name__ == "__main__":
    main()
