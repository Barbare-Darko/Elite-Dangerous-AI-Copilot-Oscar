"""Console de bord graphique IA_Elite (v19.0) — Suivi 3 colonnes en direct + tiroir logs bruts."""

import datetime
import os
import queue
import re
import signal
import subprocess
import sys
import textwrap
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from modules.binds_guide import charger_hotas_labels, traduire_bouton_humain
from modules.config_loader import (
    APP_VERSION,
    BASE_DIR,
    CMDR_NAME,
    FICHIER_HOTAS_LABELS,
    FOURNISSEUR_IA_SCIENTIFIQUE,
    FOURNISSEUR_IA_STANDARD,
    MODELE_IA_SCIENTIFIQUE,
    MODELE_IA_STANDARD,
    NOM_IA,
    NOM_IA_SCIENTIFIQUE,
    PTT_CONFIG,
    TOUCHE_MICRO,
    TTS_MOTEUR,
    VOIX_LOCALE,
    VOIX_NEURALE,
    masquer_secrets,
)
from modules.gui_helpers import (
    activer_barre_titre_sombre,
    amener_au_premier_plan,
    detecter_gpu_nvidia,
    ouvrir_documentation,
)
from modules.gui_popups import PALETTE, _bouton
from modules.i18n import tr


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


def _nom_voix_court(moteur: str, voix_edge: str, voix_loc: str) -> str:
    if (moteur or "").strip().lower() == "local":
        v = (voix_loc or "tom").split("#")[-1].replace("fr_FR-", "").replace("-medium", "").replace("-low", "")
        return f"Piper ({v})"
    v = (voix_edge or "Henri").split("-")[-1].replace("MultilingualNeural", "").replace("Neural", "")
    return f"Edge-TTS ({v})"


def formater_bandeau_ligne1(
    nom_ia: str,
    nom_sci: str,
    cmdr: str,
    gpu_txt: str,
    tts_moteur: str,
    voix_edge: str,
    voix_loc: str,
    fourn_std: str,
    mod_std: str,
    fourn_sci: str,
    mod_sci: str,
) -> str:
    """Construit la ligne 1 du bandeau Console (Équipage, CMDR, STT, TTS, LLM)."""
    eq = f"{tr('Équipage', 'Crew')} : {nom_ia} + {nom_sci}" if nom_sci else f"{tr('Copilote', 'Copilot')} : {nom_ia}"
    tts_txt = _nom_voix_court(tts_moteur, voix_edge, voix_loc)
    llm_txt = f"{fourn_std}/{mod_std}"
    if mod_sci and (fourn_sci != fourn_std or mod_sci != mod_std):
        llm_txt += f"  •  {nom_sci or 'Sci'}: {mod_sci}"
    return f"{eq}   |   CMDR {cmdr}   |   STT : {gpu_txt}   |   TTS : {tts_txt}   |   LLM : {llm_txt}"


def _traduire_ptt_humain(dev: str, key: str, mod_dev: str, mod_key: str, labels: dict) -> str:
    if not key:
        return ""
    btn = traduire_bouton_humain(dev or "HOTAS", key, labels)
    if mod_key:
        mod = traduire_bouton_humain(mod_dev or dev or "HOTAS", mod_key, labels)
        return f"{mod} + {btn}"
    return btn


def formater_bandeau_ligne2(
    ptt_cfg: dict,
    touche_micro: str,
    hotas_labels: dict | None = None,
    desc_ptt_live: str = "",
) -> str:
    """Construit la ligne 2 du bandeau Console (PTT Principal/Alternatif en noms humains, Clavier, Mains libres)."""
    labels = hotas_labels or {}
    if desc_ptt_live:
        # Remplace les paires brutes "(Device : Key)" par le nom humain personnalisé issu de hotas_labels.json
        def _rempl(m):
            dev = m.group(1).strip()
            key = m.group(2).strip()
            return f"({traduire_bouton_humain(dev, key, labels)})"

        txt = re.sub(r"\(([^():]+)\s*:\s*([^()]+)\)", _rempl, desc_ptt_live)
        return f"PTT : {txt}"

    mode_lbl = tr("Bascule", "Toggle") if str(ptt_cfg.get("mode", "hold")).lower() == "toggle" else tr("Maintien", "Hold")
    parties = []
    if ptt_cfg.get("hotas_actif", True) and ptt_cfg.get("hotas_key"):
        p1 = _traduire_ptt_humain(
            ptt_cfg.get("hotas_device", ""), ptt_cfg.get("hotas_key", ""),
            ptt_cfg.get("hotas_modifier_device", ""), ptt_cfg.get("hotas_modifier_key", ""),
            labels,
        )
        if p1:
            parties.append(f"{tr('Principal', 'Primary')} : {p1}")
    if ptt_cfg.get("hotas_actif", True) and ptt_cfg.get("hotas_key_2"):
        p2 = _traduire_ptt_humain(
            ptt_cfg.get("hotas_device_2", ""), ptt_cfg.get("hotas_key_2", ""),
            ptt_cfg.get("hotas_modifier_device_2", ""), ptt_cfg.get("hotas_modifier_key_2", ""),
            labels,
        )
        if p2:
            parties.append(f"{tr('Alternatif', 'Alternate')} : {p2}")
    if touche_micro:
        parties.append(f"{tr('Clavier', 'Keyboard')} : {touche_micro.upper()}")
    if ptt_cfg.get("mains_libres_actif", False):
        parties.append(tr("Mains libres : ON", "Hands-Free: ON"))
    corps = "   |   ".join(parties) if parties else tr("Aucun", "None")
    return f"PTT [{mode_lbl}] : {corps}"


class ConsoleDeBordIAElite(tk.Tk):
    """Fenêtre de suivi en direct d'IA_Elite (3 colonnes + arrêt propre + tiroir logs bruts)."""

    def __init__(self, auto_start: bool = True):
        super().__init__()
        self.title(f"IA_Elite — {tr('Console de bord', 'Flight Console')} ({APP_VERSION})")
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

    def _formater_resume_ptt_initial(self) -> str:
        parties = []
        if PTT_CONFIG.get("hotas_actif", True) and PTT_CONFIG.get("hotas_key"):
            dev = PTT_CONFIG.get("hotas_device") or "HOTAS"
            parties.append(f"HOTAS ({dev} : {PTT_CONFIG['hotas_key']})")
        if TOUCHE_MICRO:
            parties.append(f"Clavier ({TOUCHE_MICRO.upper()})")
        if PTT_CONFIG.get("mains_libres_actif", False):
            parties.append("Mains libres ON")
        return "PTT : " + (" | ".join(parties) if parties else "Aucun")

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
            left_t, text=tr("  ● Initialisation...  ", "  ● Initializing...  "), bg="#261E14", fg=PALETTE["warn_fg"],
            font=("Segoe UI", 9, "bold"), padx=8, pady=3
        )
        self.lbl_statut.pack(side="left", padx=(14, 0))

        right_t = tk.Frame(top, bg=PALETTE["sidebar"])
        right_t.pack(side="right")
        _bouton(right_t, tr("Documentation", "Documentation"), self._ouvrir_doc).pack(side="left", padx=(0, 8))
        _bouton(right_t, tr("Paramétrer", "Settings"), self._ouvrir_parametreur).pack(side="left", padx=(0, 8))
        self.btn_toggle_run = _bouton(right_t, tr("■ Arrêter IA_Elite", "■ Stop IA_Elite"), self._basculer_marche_arret, danger=True)
        self.btn_toggle_run.pack(side="left")

        has_nv, _ = detecter_gpu_nvidia()
        gpu_txt = "NVIDIA CUDA" if has_nv else "CPU (auto)"
        self._gpu_txt = gpu_txt
        self._hotas_labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)

        l1_txt = formater_bandeau_ligne1(
            NOM_IA, NOM_IA_SCIENTIFIQUE, CMDR_NAME, gpu_txt,
            TTS_MOTEUR, VOIX_NEURALE, VOIX_LOCALE,
            FOURNISSEUR_IA_STANDARD, MODELE_IA_STANDARD,
            FOURNISSEUR_IA_SCIENTIFIQUE, MODELE_IA_SCIENTIFIQUE,
        )
        l2_txt = formater_bandeau_ligne2(PTT_CONFIG, TOUCHE_MICRO, self._hotas_labels)

        self.lbl_infos_hdr = tk.Label(
            hdr, text=l1_txt,
            bg=PALETTE["sidebar"], fg=PALETTE["text"], font=("Segoe UI", 9),
            anchor="w", justify="left",
        )
        self.lbl_infos_hdr.pack(fill="x", padx=20, pady=(0, 2))

        self.lbl_infos_ptt = tk.Label(
            hdr, text=l2_txt,
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 8),
            anchor="w", justify="left",
        )
        self.lbl_infos_ptt.pack(fill="x", padx=20, pady=(0, 9))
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
            c2_hdr, text=tr(">  Afficher les logs techniques bruts (debug)", ">  Show raw technical logs (debug)"),
            command=self._basculer_logs, bg=PALETTE["card"], fg=PALETTE["muted"],
            activebackground=PALETTE["card"], activeforeground=PALETTE["text"],
            relief="flat", bd=0, cursor="hand2", font=("Segoe UI", 9, "bold")
        )
        self.btn_logs_toggle.pack(side="left")
        _bouton(c2_hdr, tr("Copier les logs", "Copy logs"), self._copier_logs).pack(side="right")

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
        tk.Label(c1_hdr, text=tr("Journal des échanges en direct", "Live Communications Log"), bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold")).pack(side="left")
        _bouton(c1_hdr, tr("Vider la liste", "Clear log"), self._vider_tableau).pack(side="right")

        tw = tk.Frame(c1, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree = ttk.Treeview(
            tw, columns=("said", "reply", "action"), show="headings", height=5,
            style="Console.Treeview", yscrollcommand=sb.set
        )
        self.tree.heading("said", text=tr("Vous avez dit (Whisper)", "You said (Whisper)"))
        self.tree.heading("reply", text=tr("Réponse du copilote", "Copilot response"))
        self.tree.heading("action", text=tr("Action exécutée", "Action executed"))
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

        py_exe = _trouver_python_console()
        script = BASE_DIR / "IA_Elite.py"
        if not script.is_file():
            self._maj_statut("Erreur : IA_Elite.py introuvable", "#2E1719", PALETTE["danger_fg"])
            return

        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"

        self._maj_statut("Initialisation Whisper...", "#261E14", PALETTE["warn_fg"])
        self.btn_toggle_run.config(text=tr("■ Arrêter IA_Elite", "■ Stop IA_Elite"), bg=PALETTE["danger_bg"], fg=PALETTE["danger_fg"])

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
                creationflags=(
                    getattr(subprocess, "CREATE_NO_WINDOW", 0)
                    | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                ),
            )
            threading.Thread(target=self._lire_stdout, args=(self._proc,), daemon=True).start()
        except Exception as e:
            self._maj_statut(f"Échec démarrage ({type(e).__name__})", "#2E1719", PALETTE["danger_fg"])
            self._ajouter_log_brut(f"[Console] Erreur démarrage : {masquer_secrets(str(e))}")

    def _lire_stdout(self, proc: subprocess.Popen):
        try:
            assert proc.stdout is not None
            for ligne in proc.stdout:
                self._queue.put(masquer_secrets(ligne.rstrip("\r\n")))
        except Exception:
            pass
        finally:
            code = proc.wait()
            self._queue.put(f"__PROC_EXIT__:{code}")

    def _arreter_ia_elite(self):
        if self._proc is not None and self._proc.poll() is None:
            try:
                # Arrêt propre Windows (permet à IA_Elite d'exécuter _nettoyage_arret et relâcher les touches Hold)
                if os.name == "nt" and hasattr(signal, "CTRL_BREAK_EVENT"):
                    self._proc.send_signal(signal.CTRL_BREAK_EVENT)
                else:
                    self._proc.terminate()
                self._proc.wait(timeout=3.0)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
        self._proc = None
        self._maj_statut(tr("Arrêté", "Stopped"), "#2E1719", PALETTE["danger_fg"])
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
            self._maj_statut(tr("Arrêté", "Stopped"), "#2E1719", PALETTE["danger_fg"])
            self.btn_toggle_run.config(text="▶ Relancer IA_Elite", bg=PALETTE["accent"], fg="#0D1015")
            return

        if not ligne.strip():
            return
        self._ajouter_log_brut(ligne)

        if "En écoute PTT :" in ligne or "En écoute sur le raccourci PTT" in ligne or "Modèle Faster-Whisper prêt" in ligne:
            self._maj_statut(tr("En écoute (prêt)", "Listening (Ready)"), "#13261E", PALETTE["success_fg"])
            if "En écoute PTT :" in ligne:
                desc_ptt = ligne.split("En écoute PTT :", 1)[1].strip()
                self._hotas_labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
                self.lbl_infos_ptt.config(
                    text=formater_bandeau_ligne2(PTT_CONFIG, TOUCHE_MICRO, self._hotas_labels, desc_ptt_live=desc_ptt)
                )
            return
        if "Mot d'éveil seul détecté" in ligne:
            self._nouvelle_ligne_tableau(f"{NOM_IA}", "Oui Commandant ? (en écoute 10 s...)", "Mains libres : Éveil", "info")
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

        # 3. Actions exécutées (DirectInput natif, Antisèche, Anti-Toggle, Outil IA, HUD, Photo, Sécurité)
        if "[Action ED] Exécution de :" in ligne or "[VoiceAttack] Exécution de :" in ligne:
            act = ligne.split("Exécution de :", 1)[1].strip()
            self._maj_ligne_courante(action=act, tag="va")
        elif "[Anti-Toggle]" in ligne:
            msg_at = ligne.replace("[Anti-Toggle]", "").strip()
            self._maj_ligne_courante(action=f"Anti-Toggle : {msg_at[:42]}", tag="info")
        elif "[Antisèche]" in ligne:
            msg_as = ligne.replace("[Antisèche]", "").strip()
            if "->" in msg_as:
                titre_as, rep_as = msg_as.split("->", 1)
                self._maj_ligne_courante(reply=rep_as.strip(), action=f"Antisèche : {titre_as.strip()}", tag="info")
            else:
                self._maj_ligne_courante(reply=f"({msg_as} — 0 jeton)", action=f"Antisèche : {msg_as[:42]}", tag="info")
        elif "[API/Outil] Exécution de " in ligne:
            m_out = re.search(r"Exécution de\s+(\S+)", ligne)
            if m_out:
                self._maj_ligne_courante(action=f"Outil : {m_out.group(1)}", tag="tool")
        elif "[HUD] Affichage demandé" in ligne:
            self._maj_ligne_courante(reply="(HUD affiché — 0 jeton)", action="HUD Overlay : Affiché", tag="info")
        elif "[HUD] Masquage demandé" in ligne:
            self._maj_ligne_courante(reply="(HUD masqué — 0 jeton)", action="HUD Overlay : Masqué", tag="info")
        elif "[HUD] Mode déplacement déverrouillé" in ligne:
            self._maj_ligne_courante(reply="(HUD déverrouillé — 0 jeton)", action="HUD Overlay : Déverrouillé", tag="info")
        elif "[HUD] HUD verrouillé" in ligne:
            self._maj_ligne_courante(reply="(HUD verrouillé — 0 jeton)", action="HUD Overlay : Verrouillé", tag="info")
        elif "[Vision/Photo] Photo enregistrée" in ligne:
            self._maj_ligne_courante(action="Mode Photo : Capture PNG", tag="info")
        elif "[SÉCURITÉ]" in ligne:
            msg_sec = ligne.replace("[SÉCURITÉ]", "").strip()
            if "Confirmation vocale requise" in msg_sec:
                self._maj_ligne_courante(action=f"⚠ {msg_sec[:48]}", tag="secu")
            elif "Confirmation reçue" in msg_sec:
                self._maj_ligne_courante(action=f"✓ {msg_sec[:48]}", tag="va")
            elif "ANNULÉE" in msg_sec:
                self._maj_ligne_courante(action=f"Annulée : {msg_sec[:42]}", tag="info")
            else:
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
            self.btn_logs_toggle.config(text=tr("v  Masquer les logs techniques bruts (debug)", "v  Hide raw technical logs (debug)"))
        else:
            self.logs_panel.pack_forget()
            self.btn_logs_toggle.config(text=tr(">  Afficher les logs techniques bruts (debug)", ">  Show raw technical logs (debug)"))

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
