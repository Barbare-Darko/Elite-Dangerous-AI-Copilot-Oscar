"""Console de bord graphique IA_Elite (v18.0) — Suivi 3 colonnes en direct + tiroir logs bruts."""

import datetime
import os
import queue
import re
import subprocess
import sys
import textwrap
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from modules.config_loader import (
    BASE_DIR,
    CHEMIN_VOICEATTACK,
    CMDR_NAME,
    NOM_IA,
    TOUCHE_MICRO,
    valider_chemin_voiceattack,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    amener_au_premier_plan,
    detecter_gpu_nvidia,
    ouvrir_documentation,
)
from modules.gui_popups import PALETTE, _bouton


def _trouver_python_console() -> str:
    """Retourne impérativement python.exe (jamais pythonw.exe) pour capturer stdout en temps réel."""
    venv_py = BASE_DIR / ".venv" / "Scripts" / "python.exe"
    if venv_py.is_file():
        return str(venv_py)
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe":
        py_console = exe.with_name("python.exe")
        if py_console.is_file():
            return str(py_console)
    return str(exe)


class ConsoleDeBordIAElite(tk.Tk):
    """Fenêtre de suivi en direct d'IA_Elite (3 colonnes + arrêt propre + tiroir logs bruts)."""

    def __init__(self, auto_start: bool = True):
        super().__init__()
        self.title("IA_Elite — Console de bord (v18.0)")
        self.geometry("1040x660")
        self.minsize(860, 500)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)

        self._proc: subprocess.Popen | None = None
        self._queue: queue.Queue[str] = queue.Queue()
        self._logs_bruts: list[str] = []
        self._logs_visible = False
        self._current_item = None
        self._current_said = ""
        self._current_reply = ""
        self._current_action = "—"
        self._current_tag = "normal"

        self._configurer_styles()
        self._construire_ui()

        self.protocol("WM_DELETE_WINDOW", self._on_fermer)
        self.after(50, lambda: amener_au_premier_plan(self, 800))
        self.after(80, self._pomper_queue)
        if auto_start:
            self.after(150, self._demarrer_ia_elite)

    def _configurer_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Console.Treeview",
            background=PALETTE["input"],
            foreground=PALETTE["text"],
            fieldbackground=PALETTE["input"],
            bordercolor=PALETTE["border"],
            rowheight=62,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Console.Treeview.Heading",
            background="#1E2532",
            foreground=PALETTE["muted"],
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Console.Treeview", background=[("selected", "#243042")], foreground=[("selected", PALETTE["text"])])

    def _construire_ui(self):
        # En-tête pleine largeur + filet orange
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")

        top = tk.Frame(hdr, bg=PALETTE["sidebar"])
        top.pack(fill="x", padx=20, pady=(12, 4))

        left_t = tk.Frame(top, bg=PALETTE["sidebar"])
        left_t.pack(side="left")
        tk.Label(left_t, text="IA_Elite", bg=PALETTE["sidebar"], fg=PALETTE["accent"], font=("Segoe UI", 16, "bold")).pack(side="left")

        self.lbl_statut = tk.Label(
            left_t, text="  ● Initialisation...  ", bg="#261E14", fg=PALETTE["warn_fg"],
            font=("Segoe UI", 9, "bold"), padx=8, pady=3
        )
        self.lbl_statut.pack(side="left", padx=(14, 0))

        right_t = tk.Frame(top, bg=PALETTE["sidebar"])
        right_t.pack(side="right")
        _bouton(right_t, "Documentation", self._ouvrir_doc).pack(side="left", padx=(0, 8))
        _bouton(right_t, "Paramétrer", self._ouvrir_parametreur).pack(side="left", padx=(0, 8))
        self.btn_toggle_run = _bouton(right_t, "■ Arrêter IA_Elite", self._basculer_marche_arret, danger=True)
        self.btn_toggle_run.pack(side="left")

        has_nv, _ = detecter_gpu_nvidia()
        gpu_txt = "NVIDIA CUDA" if has_nv else "CPU (auto)"
        tk.Label(
            hdr,
            text=f"Copilote : {NOM_IA}   |   CMDR {CMDR_NAME}   |   STT : {gpu_txt}   |   PTT : {TOUCHE_MICRO}",
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9)
        ).pack(anchor="w", padx=20, pady=(0, 10))
        tk.Frame(self, bg=PALETTE["accent"], height=2).pack(fill="x")

        # Corps principal
        body = tk.Frame(self, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=18, pady=12)

        # Carte 2 : Tiroir repliable Logs bruts — packé EN PREMIER en bas pour rester toujours accessible
        self.c2 = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self.c2.pack(side="bottom", fill="x", pady=(10, 0))

        c2_hdr = tk.Frame(self.c2, bg=PALETTE["card"])
        c2_hdr.pack(fill="x", padx=12, pady=6)
        self.btn_logs_toggle = tk.Button(
            c2_hdr, text=">  Afficher les logs techniques bruts (debug)",
            command=self._basculer_logs, bg=PALETTE["card"], fg=PALETTE["muted"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"],
            relief="flat", bd=0, cursor="hand2", font=("Segoe UI", 9, "bold")
        )
        self.btn_logs_toggle.pack(side="left")
        _bouton(c2_hdr, "Copier les logs", self._copier_logs).pack(side="right")

        self.logs_panel = tk.Frame(self.c2, bg=PALETTE["card"])
        sb_l = tk.Scrollbar(self.logs_panel)
        sb_l.pack(side="right", fill="y", padx=(0, 12), pady=(0, 10))
        self.txt_logs = tk.Text(
            self.logs_panel, height=8, bg="#090B0E", fg=PALETTE["muted"],
            font=("Consolas", 9), relief="flat", state="disabled",
            highlightthickness=1, highlightbackground=PALETTE["border"], yscrollcommand=sb_l.set
        )
        self.txt_logs.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(0, 10))
        sb_l.config(command=self.txt_logs.yview)

        # Carte 1 : Journal des échanges en 3 colonnes (prend tout l'espace restant au-dessus du tiroir)
        c1 = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        c1.pack(side="top", fill="both", expand=True)

        c1_hdr = tk.Frame(c1, bg=PALETTE["card"])
        c1_hdr.pack(fill="x", padx=14, pady=(10, 6))
        tk.Label(c1_hdr, text="Journal des échanges en direct", bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(side="left")
        _bouton(c1_hdr, "Vider la liste", self._vider_tableau).pack(side="right")

        tw = tk.Frame(c1, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree = ttk.Treeview(
            tw, columns=("said", "reply", "action"), show="headings", height=5,
            style="Console.Treeview", yscrollcommand=sb.set
        )
        self.tree.heading("said", text="Vous avez dit (Whisper)")
        self.tree.heading("reply", text="Réponse du copilote")
        self.tree.heading("action", text="Action exécutée")
        self.tree.column("said", width=250, minwidth=160)
        self.tree.column("reply", width=440, minwidth=240)
        self.tree.column("action", width=240, minwidth=150)
        self.tree.tag_configure("va", foreground=PALETTE["accent"])
        self.tree.tag_configure("tool", foreground=PALETTE["success_fg"])
        self.tree.tag_configure("info", foreground="#6FA8FF")
        self.tree.tag_configure("secu", foreground="#FF5C5C")
        self.tree.tag_configure("normal", foreground=PALETTE["text"])
        self.tree.pack(side="left", fill="both", expand=True)
        sb.config(command=self.tree.yview)

    # ==========================================================================
    # CYCLE DE VIE DU SOUS-PROCESSUS IA_ELITE.PY
    # ==========================================================================
    def _demarrer_ia_elite(self):
        if self._proc is not None and self._proc.poll() is None:
            return
        # Lance VoiceAttack en parallèle si valide (mode non-admin)
        if valider_chemin_voiceattack(CHEMIN_VOICEATTACK):
            try:
                subprocess.Popen([CHEMIN_VOICEATTACK], cwd=str(Path(CHEMIN_VOICEATTACK).parent))
                # Ramène la console devant au cas où VoiceAttack vient de prendre le focus au démarrage
                self.after(1400, lambda: self.winfo_exists() and amener_au_premier_plan(self, 500))
            except Exception:
                pass

        py_exe = _trouver_python_console()
        script = BASE_DIR / "IA_Elite.py"
        if not script.is_file():
            self._maj_statut("Erreur : IA_Elite.py introuvable", "#2E1719", PALETTE["danger_fg"])
            return

        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"

        self._maj_statut("Initialisation Whisper...", "#261E14", PALETTE["warn_fg"])
        self.btn_toggle_run.config(text="■ Arrêter IA_Elite", bg=PALETTE["danger_bg"], fg=PALETTE["danger_fg"])

        try:
            self._proc = subprocess.Popen(
                [py_exe, "-u", str(script)],
                cwd=str(BASE_DIR),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            threading.Thread(target=self._lire_stdout, args=(self._proc,), daemon=True).start()
        except Exception as e:
            self._maj_statut(f"Échec démarrage ({type(e).__name__})", "#2E1719", PALETTE["danger_fg"])
            self._ajouter_log_brut(f"[Console] Erreur démarrage : {e}")

    def _lire_stdout(self, proc: subprocess.Popen):
        try:
            assert proc.stdout is not None
            for ligne in proc.stdout:
                self._queue.put(ligne.rstrip("\r\n"))
        except Exception:
            pass
        finally:
            code = proc.wait()
            self._queue.put(f"__PROC_EXIT__:{code}")

    def _arreter_ia_elite(self):
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=2)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
        self._proc = None
        self._maj_statut("Arrêté", "#2E1719", PALETTE["danger_fg"])
        self.btn_toggle_run.config(text="▶ Relancer IA_Elite", bg=PALETTE["accent"], fg="#0D1015")

    def _basculer_marche_arret(self):
        if self._proc is not None and self._proc.poll() is None:
            self._arreter_ia_elite()
        else:
            self._demarrer_ia_elite()

    def _maj_statut(self, texte: str, bg: str, fg: str):
        self.lbl_statut.config(text=f"  ● {texte}  ", bg=bg, fg=fg)

    # ==========================================================================
    # PARSING TEMPS RÉEL DES LOGS VERS LES 3 COLONNES
    # ==========================================================================
    def _pomper_queue(self):
        try:
            while True:
                ligne = self._queue.get_nowait()
                self._traiter_ligne(ligne)
        except queue.Empty:
            pass
        if self.winfo_exists():
            self.after(80, self._pomper_queue)

    @staticmethod
    def _envelopper_3_lignes(texte: str, largeur: int) -> str:
        """Formate un texte sur 3 lignes maximum avec ellipse si tronqué."""
        t = re.sub(r"\s+", " ", str(texte or "")).strip()
        if not t:
            return ""
        lignes = textwrap.wrap(t, width=largeur)
        if len(lignes) > 3:
            lignes = lignes[:3]
            lignes[2] = (lignes[2][:max(1, largeur - 1)].rstrip(" ,;:") + "…")
        return "\n".join(lignes)

    def _nouvelle_ligne_tableau(self, said: str, reply: str = "", action: str = "—", tag: str = "normal"):
        h = datetime.datetime.now().strftime("%H:%M")
        self._current_said = self._envelopper_3_lignes(f"{h}  {said}", 34)
        self._current_reply = self._envelopper_3_lignes(reply, 58)
        self._current_action = self._envelopper_3_lignes(action, 30)
        self._current_tag = tag
        self._current_item = self.tree.insert(
            "", 0, values=(self._current_said, self._current_reply, self._current_action), tags=(tag,)
        )

    def _maj_ligne_courante(self, reply: str | None = None, action: str | None = None, tag: str | None = None):
        if self._current_item is None or not self.tree.exists(self._current_item):
            self._nouvelle_ligne_tableau("(Système)", reply or "", action or "—", tag or "normal")
            return
        if reply is not None:
            self._current_reply = self._envelopper_3_lignes(reply, 58)
        if action is not None:
            self._current_action = self._envelopper_3_lignes(action, 30)
        if tag is not None:
            self._current_tag = tag
        self.tree.item(
            self._current_item,
            values=(self._current_said, self._current_reply, self._current_action),
            tags=(self._current_tag,),
        )

    def _traiter_ligne(self, ligne: str):
        if ligne.startswith("__PROC_EXIT__:"):
            code = ligne.split(":", 1)[1]
            self._ajouter_log_brut(f"[Console] Processus IA_Elite arrêté (code {code}).")
            self._maj_statut("Arrêté", "#2E1719", PALETTE["danger_fg"])
            self.btn_toggle_run.config(text="▶ Relancer IA_Elite", bg=PALETTE["accent"], fg="#0D1015")
            return

        if not ligne.strip():
            return
        self._ajouter_log_brut(ligne)

        if "En écoute sur le raccourci PTT" in ligne or "Modèle Faster-Whisper prêt" in ligne:
            self._maj_statut("En écoute (prêt)", "#13261E", PALETTE["success_fg"])
            return
        if "Une instance d'Oscar tourne déjà" in ligne:
            self._maj_statut("Déjà actif ailleurs", "#2E1719", PALETTE["danger_fg"])
            return

        # 1. Ce que Whisper a compris : [Vous (NORMAL)] : ...
        m_vous = re.match(r"^\[Vous\s*\([^\)]*\)\]\s*:\s*(.+)$", ligne)
        if m_vous:
            self._nouvelle_ligne_tableau(m_vous.group(1).strip())
            return

        # 2. Réponse du copilote : [Oscar] : ... ou [NomIA (Vision)] : ...
        m_rep = re.match(r"^\[([^\]]+)\]\s*:\s*(.+)$", ligne)
        if m_rep and not m_rep.group(1).startswith("Vous"):
            rep = re.sub(r"\[(?:EXECUTE:[^\]]+|MODE_DICTEE|MODE_EPELLATION)\]", "", m_rep.group(2)).strip()
            if self._current_item is None:
                self._nouvelle_ligne_tableau("(Accueil)", rep, "Démarrage", "info")
                self._current_item = None  # Évite d'écraser l'accueil si un message système suit
            else:
                self._maj_ligne_courante(reply=rep)
            return

        # 3. Actions exécutées (VoiceAttack, Outil IA, HUD, Photo, Sécurité)
        if "[VoiceAttack] Exécution de :" in ligne:
            act = ligne.split("Exécution de :", 1)[1].strip()
            self._maj_ligne_courante(action=act, tag="va")
        elif "[API/Outil] Exécution de " in ligne:
            m_out = re.search(r"Exécution de\s+(\S+)", ligne)
            if m_out:
                self._maj_ligne_courante(action=f"Outil : {m_out.group(1)}", tag="tool")
        elif "[HUD] Affichage demandé" in ligne:
            self._maj_ligne_courante(reply="(HUD affiché — 0 jeton)", action="HUD Overlay : Affiché", tag="info")
        elif "[HUD] Masquage demandé" in ligne:
            self._maj_ligne_courante(reply="(HUD masqué — 0 jeton)", action="HUD Overlay : Masqué", tag="info")
        elif "[Vision/Photo] Photo enregistrée" in ligne:
            self._maj_ligne_courante(action="Mode Photo : Capture PNG", tag="info")
        elif "[SÉCURITÉ]" in ligne:
            msg_sec = ligne.replace("[SÉCURITÉ]", "").strip()
            self._maj_ligne_courante(action=f"BLOQUÉ : {msg_sec[:42]}", tag="secu")

    def _ajouter_log_brut(self, ligne: str):
        self._logs_bruts.append(ligne)
        if len(self._logs_bruts) > 500:
            self._logs_bruts = self._logs_bruts[-400:]
        self.txt_logs.config(state="normal")
        self.txt_logs.insert("end", ligne + "\n")
        self.txt_logs.see("end")
        self.txt_logs.config(state="disabled")

    def _basculer_logs(self):
        self._logs_visible = not self._logs_visible
        if self._logs_visible:
            self.logs_panel.pack(fill="x")
            self.btn_logs_toggle.config(text="v  Masquer les logs techniques bruts (debug)")
        else:
            self.logs_panel.pack_forget()
            self.btn_logs_toggle.config(text=">  Afficher les logs techniques bruts (debug)")

    def _copier_logs(self):
        self.clipboard_clear()
        self.clipboard_append("\n".join(self._logs_bruts))
        messagebox.showinfo("Logs copiés", "Les logs techniques ont été copiés dans le presse-papiers.", parent=self)

    def _vider_tableau(self):
        self.tree.delete(*self.tree.get_children())
        self._current_item = None

    def _ouvrir_doc(self):
        ok, msg = ouvrir_documentation()
        if not ok:
            messagebox.showwarning("Documentation", msg, parent=self)

    def _ouvrir_parametreur(self):
        pyw = BASE_DIR / ".venv" / "Scripts" / "pythonw.exe"
        exe = str(pyw) if pyw.is_file() else sys.executable
        subprocess.Popen([exe, str(BASE_DIR / "config_gui.py")], cwd=str(BASE_DIR))

    def _on_fermer(self):
        self._arreter_ia_elite()
        self.destroy()


def main():
    app = ConsoleDeBordIAElite(auto_start=True)
    app.mainloop()


if __name__ == "__main__":
    main()
