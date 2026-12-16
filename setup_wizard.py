"""Assistant de première configuration IA_Elite (v20.0 — Multi-IA, choix voix Edge/Piper, 3 étapes guidées)."""

import copy
import json
import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from binds_editor_gui import BindsEditorWindow
from modules.binds_guide import charger_hotas_labels, traduire_bouton_humain
from modules.binds_manager import BindsManager, InputSlot
from modules.config_loader import (
    APP_VERSION_COURTE,
    BASE_DIR,
    FICHIER_CATALOGUE_ED,
    FICHIER_CONFIG,
    FICHIER_HOTAS_LABELS,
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
    ollama_est_installe,
    ouvrir_documentation,
    tester_cle_gemini,
    tester_cle_openai,
    tester_fournisseur_compat,
    tester_ollama_local,
)
from modules.gui_popups import PALETTE, _bouton, dialogue_choix_sombre
from modules.hotas_input import HotasListener, lister_peripheriques_hotas
from modules.i18n import est_en, tr
from modules.tts_engine import VOIX_PIPER_FR, obtenir_voix_piper_langue


WIZARD_FOURNISSEURS: list[tuple[str, str, str, str]] = [
    # (code, libelle_ui, cle_secret, modele_defaut)
    ("openai", "OpenAI (recommandé — GPT-4o-mini)", "openai_api_key", "gpt-4o-mini"),
    ("gemini", "Google Gemini (AI Studio — gratuit / économique)", "gemini_api_key", "gemini-2.5-flash"),
    ("ollama", "Ollama (100 % local, 0 € sans clé API)", "", "llama3.1:8b"),
    ("mistral", "Mistral AI", "mistral_api_key", "mistral-small-latest"),
    ("groq", "Groq (ultra-rapide)", "groq_api_key", "llama-3.3-70b-versatile"),
    ("openrouter", "OpenRouter", "openrouter_api_key", "openai/gpt-4o-mini"),
    ("custom", "Serveur Custom (compatible OpenAI)", "custom_llm_api_key", "gpt-4o-mini"),
    ("local_sans_ia", "Mode local 0 € sans clé API (ordres cockpit & antisèche)", "", ""),
]

WIZARD_FOURNISSEURS_EN: list[tuple[str, str, str, str]] = [
    ("openai", "OpenAI (recommended — GPT-4o-mini)", "openai_api_key", "gpt-4o-mini"),
    ("gemini", "Google Gemini (AI Studio — free / low cost)", "gemini_api_key", "gemini-2.5-flash"),
    ("ollama", "Ollama (100% local, $0 no API key)", "", "llama3.1:8b"),
    ("mistral", "Mistral AI", "mistral_api_key", "mistral-small-latest"),
    ("groq", "Groq (ultra-fast)", "groq_api_key", "llama-3.3-70b-versatile"),
    ("openrouter", "OpenRouter", "openrouter_api_key", "openai/gpt-4o-mini"),
    ("custom", "Custom Server (OpenAI-compatible)", "custom_llm_api_key", "gpt-4o-mini"),
    ("local_sans_ia", "Local Mode $0 without API key (cockpit orders & cheat sheet)", "", ""),
]


def _wizard_fournisseurs() -> list[tuple[str, str, str, str]]:
    return WIZARD_FOURNISSEURS_EN if est_en() else WIZARD_FOURNISSEURS

_URLS_COMPAT_WIZARD: dict[str, str] = {
    "mistral": "https://api.mistral.ai/v1",
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
}

WIZARD_VOIX_EDGE_FR: list[tuple[str, str]] = [
    ("fr-FR-HenriNeural", "fr-FR-HenriNeural  (Homme — Henri, naturel)"),
    ("fr-FR-RemyMultilingualNeural", "fr-FR-RemyMultilingualNeural  (Homme — Rémy, posé)"),
    ("fr-FR-DeniseNeural", "fr-FR-DeniseNeural  (Femme — Denise, claire)"),
    ("fr-FR-VivienneMultilingualNeural", "fr-FR-VivienneMultilingualNeural  (Femme — Vivienne)"),
    ("fr-FR-AlainNeural", "fr-FR-AlainNeural  (Homme — Alain, grave)"),
]

WIZARD_VOIX_EDGE_EN: list[tuple[str, str]] = [
    ("en-GB-RyanNeural", "en-GB-RyanNeural  (Male — Ryan, British, natural)"),
    ("en-GB-SoniaNeural", "en-GB-SoniaNeural  (Female — Sonia, British, clear)"),
    ("en-US-AndrewMultilingualNeural", "en-US-AndrewMultilingualNeural  (Male — Andrew, US, smooth)"),
    ("en-US-AvaMultilingualNeural", "en-US-AvaMultilingualNeural  (Female — Ava, US, natural)"),
    ("en-US-GuyNeural", "en-US-GuyNeural  (Male — Guy, US, steady)"),
]

_MODELES_WIZARD_DEFAUT: dict[str, list[list[str]]] = {
    "openai": [
        ["gpt-4o-mini", "gpt-4o-mini  (recommandé — rapide & ultra-économe)"],
        ["gpt-4.1-mini", "gpt-4.1-mini  (malin & équilibré)"],
        ["gpt-5-mini", "gpt-5-mini  (raisonnement avancé)"],
        ["gpt-4.1", "gpt-4.1  (expert tactique & science)"],
    ],
    "gemini": [
        ["gemini-3.5-flash-lite", "gemini-3.5-flash-lite  (rapide & économe — Google Search natif)"],
        ["gemini-2.5-flash", "gemini-2.5-flash  (équilibré — Google Search natif)"],
        ["gemini-2.5-pro", "gemini-2.5-pro  (expert)"],
    ],
    "ollama": [
        ["qwen2.5:7b", "qwen2.5:7b  (local 0 €)"],
        ["llama3.1:8b", "llama3.1:8b  (local 0 €)"],
    ],
    "mistral": [["mistral-small-latest", "mistral-small-latest  (rapide)"], ["mistral-large-latest", "mistral-large-latest  (expert)"]],
    "groq": [["llama-3.1-8b-instant", "llama-3.1-8b-instant  (ultra-rapide)"], ["llama-3.3-70b-versatile", "llama-3.3-70b-versatile"]],
    "openrouter": [["openai/gpt-4o-mini", "openai/gpt-4o-mini"], ["anthropic/claude-3.5-haiku", "anthropic/claude-3.5-haiku"]],
    "custom": [["gpt-4o-mini", "gpt-4o-mini"]],
}


def _charger_modeles_par_fournisseur_wizard() -> dict[str, list[list[str]]]:
    fname = "gui_en.json" if est_en() else "gui_fr.json"
    p = BASE_DIR / "data" / "i18n" / fname
    if not p.exists():
        p = BASE_DIR / "data" / "i18n" / "gui_fr.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            mpf = data.get("modeles_par_fournisseur")
            if isinstance(mpf, dict) and mpf:
                return copy.deepcopy(mpf)
        except Exception:
            pass
    return copy.deepcopy(_MODELES_WIZARD_DEFAUT)


def appliquer_choix_etape1_wizard(
    secrets: dict,
    config_mem: dict,
    fournisseur_code: str,
    cle_api: str,
    url_serveur: str,
    tts_moteur: str,
    voix_code: str,
    cmdr_nom: str,
    path_ed: str,
    modele_llm: str = "",
) -> tuple[dict, dict]:
    """Applique les choix Multi-IA, Modèle LLM & Voix de l'Étape 1 sur (secrets, config_mem) sans effet de bord disque."""
    sec = copy.deepcopy(secrets)
    cfg = copy.deepcopy(config_mem)

    f_code = (fournisseur_code or "openai").strip().lower()
    meta = next((m for m in WIZARD_FOURNISSEURS if m[0] == f_code), WIZARD_FOURNISSEURS[0])
    _, _, secret_key, modele_def = meta

    if secret_key:
        sec[secret_key] = (cle_api or "").strip()
    sec["cmdr_name"] = (cmdr_nom or "Commandant").strip()
    sec["chemins"] = {"dossier_journaux_ed": (path_ed or "").strip()}

    cerv = copy.deepcopy(cfg.get("cerveau_ia") if isinstance(cfg.get("cerveau_ia"), dict) else {})
    if f_code != "local_sans_ia":
        cerv["fournisseur_standard"] = f_code
        m_sel = (modele_llm or "").strip()
        if m_sel:
            cerv["modele_standard"] = m_sel
        elif modele_def and (
            not cerv.get("modele_standard")
            or cerv.get("fournisseur_standard") != ((config_mem.get("cerveau_ia") or {}).get("fournisseur_standard"))
        ):
            cerv["modele_standard"] = modele_def
        elif not cerv.get("modele_standard"):
            cerv["modele_standard"] = modele_def
    if f_code == "ollama":
        cerv["ollama_url"] = (url_serveur or "http://127.0.0.1:11434").strip().rstrip("/")
    elif f_code == "custom":
        cerv["custom_base_url"] = (url_serveur or "").strip().rstrip("/")
    cfg["cerveau_ia"] = cerv

    mot = "local" if (tts_moteur or "").strip().lower() == "local" else "edge"
    tts_cfg = {**_CONFIG_DEFAUT["tts"], **(cfg.get("tts") if isinstance(cfg.get("tts"), dict) else {})}
    tts_cfg["moteur"] = mot
    if mot == "local":
        tts_cfg["voix_locale"] = (voix_code or "fr_FR-tom-medium").strip()
    else:
        tts_cfg["voix"] = (voix_code or "fr-FR-HenriNeural").strip()
    cfg["tts"] = tts_cfg
    return sec, cfg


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
    """Assistant de première configuration en 3 étapes (Multi-IA & Voix -> Commandes & Binds -> Bouton PTT HOTAS & Fin)."""

    def __init__(self):
        super().__init__()
        self.title(f"IA_Elite {APP_VERSION_COURTE} — {tr('Assistant de première configuration', 'First-Time Setup Wizard')}")
        self.geometry("780x660")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Dark.TCombobox",
            fieldbackground=PALETTE["input"],
            background=PALETTE["card"],
            foreground=PALETTE["text"],
            arrowcolor=PALETTE["accent"],
            bordercolor=PALETTE["border"],
            lightcolor=PALETTE["border"],
            darkcolor=PALETTE["border"],
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", PALETTE["input"])],
            foreground=[("readonly", PALETTE["text"])],
            selectbackground=[("readonly", PALETTE["accent_dim"])],
            selectforeground=[("readonly", PALETTE["text"])],
        )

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
        tk.Label(hdr, text=tr("Bienvenue dans IA_Elite (100 % autonome) !", "Welcome to IA_Elite (100% Standalone)!"), bg=PALETTE["sidebar"], fg=PALETTE["text"], font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 8))

        stepper = tk.Frame(hdr, bg=PALETTE["sidebar"])
        stepper.pack(fill="x", padx=22, pady=(0, 12))
        noms = (
            ["1. AI, Voice & Paths", "2. Commands & Bindings", "3. PTT Button & Finish"]
            if est_en()
            else ["1. IA, Voix & Chemins", "2. Commandes & Binds", "3. Bouton PTT HOTAS & Fin"]
        )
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

        self.btn_left = _bouton(footer, tr("Passer / Plus tard", "Skip / Later"), self._on_left)
        self.btn_left.pack(side="left", padx=22, pady=12)
        self.btn_right = _bouton(footer, tr("Suivant  >", "Next  >"), self._on_right, accent=True)
        self.btn_right.pack(side="right", padx=22, pady=12)

    def _build_step1(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text=tr("Étape 1 — Choisir votre IA, votre voix & vérifier les détections", "Step 1 — Choose your AI, Voice & Check Auto-Detections"), bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(12, 2))
        tk.Label(f, text=tr("Multi-IA (OpenAI, Gemini, Ollama 0 €, Mistral, Groq…) ou Mode local sans clé — 100 % autonome sans VoiceAttack.", "Multi-AI (OpenAI, Gemini, Local Ollama $0, Mistral, Groq…) or Local Mode without API key — 100% standalone."), bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(0, 10))

        # 1a. Fournisseur IA & Modèle LLM
        self._modeles_par_fournisseur = _charger_modeles_par_fournisseur_wizard()
        cerv = self.config_mem.get("cerveau_ia") if isinstance(self.config_mem.get("cerveau_ia"), dict) else {}
        f_init = str(cerv.get("fournisseur_standard") or "openai").strip().lower()
        fourns = _wizard_fournisseurs()
        lbl_init = next((lbl for c, lbl, _, _ in fourns if c == f_init), fourns[0][1])

        row_f = tk.Frame(f, bg=PALETTE["card"])
        row_f.pack(fill="x", padx=18, pady=(0, 6))
        tk.Label(row_f, text=tr("Fournisseur / Modèle :", "Provider / Model:"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        self.var_fourn_wiz = tk.StringVar(value=lbl_init)
        self.cb_fourn_wiz = ttk.Combobox(
            row_f, textvariable=self.var_fourn_wiz,
            values=[lbl for _, lbl, _, _ in fourns],
            state="readonly", width=28, style="Dark.TCombobox",
        )
        self.cb_fourn_wiz.pack(side="left", padx=(0, 8), ipady=2)
        self.cb_fourn_wiz.bind("<<ComboboxSelected>>", lambda _e: self._maj_champs_fournisseur_wiz())

        self.var_mod_wiz = tk.StringVar()
        self.cb_mod_wiz = ttk.Combobox(
            row_f, textvariable=self.var_mod_wiz,
            values=[], style="Dark.TCombobox",
        )
        self.cb_mod_wiz.pack(side="left", fill="x", expand=True, ipady=2)

        # 1b. Clé API / URL dynamique
        hdr_k = tk.Frame(f, bg=PALETTE["card"])
        hdr_k.pack(fill="x", padx=18)
        self.lbl_cle_wiz = tk.Label(hdr_k, text=tr("Clé API :", "API Key:"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"))
        self.lbl_cle_wiz.pack(side="left")
        self.lbl_stat_oa = tk.Label(hdr_k, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8))
        self.lbl_stat_oa.pack(side="right")

        self.row_k = tk.Frame(f, bg=PALETTE["card"])
        self.row_k.pack(fill="x", padx=18, pady=(3, 6))
        self.var_oa = tk.StringVar(value=self.secrets.get("openai_api_key", ""))
        self.ent_cle_wiz = tk.Entry(
            self.row_k, textvariable=self.var_oa, show="•", bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        )
        self.ent_cle_wiz.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))

        def _toggle():
            hidden = self.ent_cle_wiz.cget("show") == "•"
            self.ent_cle_wiz.config(show="" if hidden else "•")
            self.btn_eye_wiz.config(text=tr("Masquer", "Hide") if hidden else tr("Afficher", "Show"))
        self.btn_eye_wiz = _bouton(self.row_k, tr("Afficher", "Show"), _toggle)
        self.btn_eye_wiz.pack(side="left", padx=(0, 6))
        self.btn_test_ia_wiz = _bouton(self.row_k, tr("Tester", "Test"), self._tester_ia_wiz)
        self.btn_test_ia_wiz.pack(side="right")

        self.row_url_wiz = tk.Frame(f, bg=PALETTE["card"])
        tk.Label(self.row_url_wiz, text=tr("URL serveur :", "Server URL:"), bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        self.var_url_wiz = tk.StringVar(value=str(cerv.get("ollama_url") or "http://127.0.0.1:11434"))
        tk.Entry(
            self.row_url_wiz, textvariable=self.var_url_wiz, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["text"], relief="flat", highlightthickness=1,
            highlightbackground=PALETTE["border"], font=("Segoe UI", 9)
        ).pack(side="left", fill="x", expand=True, ipady=3)

        self._maj_champs_fournisseur_wiz()

        # 1c. Synthèse vocale (Edge-TTS Cloud ou Piper Local)
        tts_cfg = {**_CONFIG_DEFAUT["tts"], **(self.config_mem.get("tts") or {})}
        box_tts = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        box_tts.pack(fill="x", padx=18, pady=(6, 8))
        r_tts1 = tk.Frame(box_tts, bg="#131822")
        r_tts1.pack(fill="x", padx=12, pady=(6, 4))
        tk.Label(r_tts1, text=tr("Voix du copilote :", "Copilot Voice:"), bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 10))
        self.var_tts_wiz = tk.StringVar(value=str(tts_cfg.get("moteur") or "edge").strip().lower())
        tk.Radiobutton(
            r_tts1, text=tr("Microsoft Edge-TTS (Cloud — naturel)", "Microsoft Edge-TTS (Cloud — natural)"), variable=self.var_tts_wiz, value="edge",
            command=self._maj_voix_wiz, bg="#131822", fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground="#131822", font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=(0, 12))
        tk.Radiobutton(
            r_tts1, text=tr("Piper Local (Hors-ligne, 0 VRAM)", "Piper Local (Offline, 0 VRAM)"), variable=self.var_tts_wiz, value="local",
            command=self._maj_voix_wiz, bg="#131822", fg=PALETTE["text"], selectcolor=PALETTE["input"],
            activebackground="#131822", font=("Segoe UI", 8, "bold"),
        ).pack(side="left")

        r_tts2 = tk.Frame(box_tts, bg="#131822")
        r_tts2.pack(fill="x", padx=12, pady=(0, 8))
        self._voix_edge_wiz_sel = str(tts_cfg.get("voix") or ("en-GB-RyanNeural" if est_en() else "fr-FR-HenriNeural"))
        self._voix_loc_wiz_sel = str(tts_cfg.get("voix_locale") or ("en_GB-alan-medium" if est_en() else "fr_FR-tom-medium"))
        self.var_voix_wiz = tk.StringVar()
        self.cb_voix_wiz = ttk.Combobox(r_tts2, textvariable=self.var_voix_wiz, state="readonly", style="Dark.TCombobox")
        self.cb_voix_wiz.pack(fill="x", expand=True, ipady=2)
        self._maj_voix_wiz()

        # 1d. Détections automatiques
        tk.Label(f, text=tr("Détections automatiques :", "Auto-Detections:"), bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(0, 4))

        ed_ok = bool(self.path_ed and os.path.isdir(os.path.expandvars(self.path_ed)))
        hotas_txt = (
            ", ".join(f"{d.product_name} ({d.num_buttons} btns)" for d in self.hotas_detectes)
            if self.hotas_detectes else tr("Aucun HOTAS/Manette branché (clavier de secours actif)", "No HOTAS/Gamepad plugged in (backup keyboard active)")
        )
        recap = [
            (tr("Dossier journaux Elite Dangerous", "Elite Dangerous Journals Folder"), self.path_ed or tr("Non détecté (configurable dans le Paramétreur)", "Not detected (configurable in Settings)"), ed_ok),
            (tr("Contrôleurs HOTAS / Manettes (DirectInput 8 + XInput)", "HOTAS / Gamepad Controllers"), hotas_txt, bool(self.hotas_detectes)),
            (tr("Commandant & Matériel", "Commander & Hardware"), f"CMDR {self.cmdr_nom}   |   {self.gpu_label}", True),
        ]
        for titre, val, ok in recap:
            box = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
            box.pack(fill="x", padx=18, pady=3)
            top = tk.Frame(box, bg="#131822")
            top.pack(fill="x", padx=12, pady=(5, 0))
            tk.Label(top, text=titre, bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Label(top, text=tr("● Détecté", "● Detected") if ok else tr("● Optionnel / À vérifier", "● Optional / Check"), bg="#131822", fg=PALETTE["success_fg"] if ok else PALETTE["warn_fg"], font=("Segoe UI", 8)).pack(side="right")
            tk.Label(box, text=val, bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w").pack(fill="x", padx=12, pady=(1, 5))

    def _code_fournisseur_wiz(self) -> str:
        lbl = self.var_fourn_wiz.get().strip()
        for code, l, _, _ in _wizard_fournisseurs():
            if lbl == l or lbl == code:
                return code
        return "openai"

    def _maj_modeles_wiz(self, f_code: str):
        if f_code == "local_sans_ia":
            self.cb_mod_wiz.config(state="disabled", values=[])
            self.var_mod_wiz.set(tr("(Aucun LLM — Mode local 0 €)", "(No LLM — Local Mode $0)"))
            return
        mods = self._modeles_par_fournisseur.get(f_code) or _MODELES_WIZARD_DEFAUT.get(f_code, [["gpt-4o-mini", "gpt-4o-mini"]])
        self.cb_mod_wiz.config(state="normal", values=[lbl for _, lbl in mods])
        cerv = self.config_mem.get("cerveau_ia") if isinstance(self.config_mem.get("cerveau_ia"), dict) else {}
        m_cfg = str(cerv.get("modele_standard") or "").strip() if str(cerv.get("fournisseur_standard") or "").strip().lower() == f_code else ""
        cible = next((lbl for c, lbl in mods if c == m_cfg), mods[0][1] if mods else "")
        self.var_mod_wiz.set(cible)

    def _code_modele_wiz(self) -> str:
        f_code = self._code_fournisseur_wiz()
        if f_code == "local_sans_ia":
            return ""
        val = self.var_mod_wiz.get().strip()
        mods = self._modeles_par_fournisseur.get(f_code) or []
        for c, lbl in mods:
            if val == lbl or val == c:
                return c
        return val.split()[0] if val else ""

    def _maj_champs_fournisseur_wiz(self):
        code = self._code_fournisseur_wiz()
        cerv = self.config_mem.get("cerveau_ia") if isinstance(self.config_mem.get("cerveau_ia"), dict) else {}
        self.lbl_stat_oa.config(text="", fg=PALETTE["muted"])
        self._maj_modeles_wiz(code)
        if code == "local_sans_ia":
            self.lbl_cle_wiz.config(text=tr("Mode local 0 € : aucune clé API requise (ordres cockpit & antisèche actifs).", "Local Mode $0: no API key required (cockpit orders & cheat sheet active)."))
            self.ent_cle_wiz.config(state="disabled", fg=PALETTE["text"])
            self.btn_eye_wiz.config(state="disabled")
            self.btn_test_ia_wiz.config(state="disabled")
            self.row_url_wiz.pack_forget()
            self.var_oa.set("")
            return
        if code == "ollama":
            self.lbl_cle_wiz.config(text=tr("URL du serveur Ollama local (aucune clé API requise) :", "Local Ollama Server URL (no API key required):"))
            self.var_oa.set(str(cerv.get("ollama_url") or "http://127.0.0.1:11434"))
            ollama_ok = ollama_est_installe()
            self.ent_cle_wiz.config(state="normal", show="", fg=PALETTE["text"] if ollama_ok else PALETTE["danger_fg"])
            if not ollama_ok:
                self.lbl_stat_oa.config(
                    text=tr("● Ollama non installé — téléchargeable gratuitement sur ollama.com", "● Ollama not installed — free download at ollama.com"),
                    fg=PALETTE["danger_fg"],
                )
            self.btn_eye_wiz.config(state="disabled")
            self.btn_test_ia_wiz.config(state="normal")
            self.row_url_wiz.pack_forget()
            return

        fourns = _wizard_fournisseurs()
        meta = next((m for m in fourns if m[0] == code), fourns[0])
        secret_key = meta[2]
        self.lbl_cle_wiz.config(text=f"{tr('Clé API', 'API Key')} {meta[1].split(' (')[0]} :")
        self.var_oa.set(str(self.secrets.get(secret_key, "")))
        self.ent_cle_wiz.config(state="normal", show="•", fg=PALETTE["text"])
        self.btn_eye_wiz.config(state="normal", text=tr("Afficher", "Show"))
        self.btn_test_ia_wiz.config(state="normal")
        if code == "custom":
            self.var_url_wiz.set(str(cerv.get("custom_base_url") or ""))
            self.row_url_wiz.pack(fill="x", padx=18, pady=(0, 4), after=self.row_k)
        else:
            self.row_url_wiz.pack_forget()

    def _maj_voix_wiz(self):
        mot = self.var_tts_wiz.get()
        if mot == "local":
            table = [(k, meta["label"]) for k, meta in obtenir_voix_piper_langue().items()]
            cible = self._voix_loc_wiz_sel
        else:
            table = WIZARD_VOIX_EDGE_EN if est_en() else WIZARD_VOIX_EDGE_FR
            cible = self._voix_edge_wiz_sel
        self.cb_voix_wiz.config(values=[lbl for _, lbl in table])
        self.var_voix_wiz.set(next((lbl for c, lbl in table if c == cible), table[0][1]))

    def _code_voix_wiz(self) -> str:
        val = self.var_voix_wiz.get().strip()
        mot = self.var_tts_wiz.get()
        table = (
            [(k, meta["label"]) for k, meta in obtenir_voix_piper_langue().items()]
            if mot == "local"
            else (WIZARD_VOIX_EDGE_EN if est_en() else WIZARD_VOIX_EDGE_FR)
        )
        for c, lbl in table:
            if val == lbl or val == c:
                return c
        def_loc = "en_GB-alan-medium" if est_en() else "fr_FR-tom-medium"
        def_edge = "en-GB-RyanNeural" if est_en() else "fr-FR-HenriNeural"
        return val.split()[0] if val else (def_loc if mot == "local" else def_edge)

    def _build_step2(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text=tr("Étape 2 — Configurer vos Commandes & Binds Elite Dangerous", "Step 2 — Configure Elite Dangerous Commands & Bindings"), bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
        tk.Label(f, text=tr("IA_Elite lit automatiquement vos 1 à 4 fichiers .binds actifs et remplit les raccourcis <Secondary> manquants.", "IA_Elite automatically reads your active .binds files and fills in any missing keyboard shortcuts."), bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        safe = tk.Frame(f, bg="#13261E", highlightbackground="#2E6B47", highlightthickness=1)
        safe.pack(fill="x", padx=18, pady=(0, 18))
        tk.Label(safe, text=tr("Zéro risque pour vos réglages actuels :", "Zero risk to your current bindings:"), bg="#13261E", fg=PALETTE["success_fg"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(
            safe,
            text=tr(
                '• Votre fichier .binds original n\'est JAMAIS modifié (une copie dédiée "_IA_Elite" est créée).\n'
                "• Vous pouvez aussi renommer vos boutons HOTAS à la volée pour l'antisèche vocale et le HUD !",
                '• Your original .binds file is NEVER modified (a dedicated "_IA_Elite" copy is created).\n'
                "• You can also rename your HOTAS buttons on the fly for the voice cheat sheet and cards!",
            ),
            bg="#13261E", fg="#C6F6D5", font=("Segoe UI", 8), justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        _bouton(f, tr("⌨  Ouvrir l'Atelier Commandes & Binds", "⌨  Open Bindings & Commands Workshop"), self._ouvrir_editeur_binds, accent=True).pack(pady=10, ipadx=18, ipady=6)

        st_box = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        st_box.pack(fill="x", padx=18, pady=(16, 12))
        self.lbl_sync_stat = tk.Label(
            st_box, text=tr("Statut : Optionnel (vous pourrez aussi ouvrir cet atelier à tout moment depuis le Lanceur).", "Status: Optional (you can also open the Workshop anytime from the Launcher)."),
            bg="#131822", fg=PALETTE["muted"], font=("Segoe UI", 8)
        )
        self.lbl_sync_stat.pack(anchor="w", padx=12, pady=10)

    def _build_step3(self):
        f = tk.Frame(self.body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        self._frames.append(f)

        tk.Label(f, text=tr("Étape 3 — Choisir votre bouton Push-To-Talk (HOTAS) & Terminer", "Step 3 — Choose your Push-To-Talk (PTT) Button & Finish"), bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
        tk.Label(f, text=tr("Choisissez le bouton de votre HOTAS qui servira à parler à votre copilote (comme une radio de bord).", "Choose the HOTAS, Gamepad or Keyboard button you will use to talk to your copilot (like a cockpit radio)."), bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))

        ptt_cfg = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
        self._ptt_dev = str(ptt_cfg.get("hotas_device", "T16000M"))
        self._ptt_key = str(ptt_cfg.get("hotas_key", "Joy_3"))
        touche_clav = str(
            (self.config_mem.get("touches") or {}).get("touche_micro")
            or ptt_cfg.get("clavier_secours")
            or "ctrl+shift+f9"
        )
        self.var_ptt_clav_wiz = tk.StringVar(value=touche_clav)

        # Bloc 1 : Bouton HOTAS / Manette
        b1 = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["accent"], highlightthickness=1)
        b1.pack(fill="x", padx=18, pady=(6, 8))
        tk.Label(b1, text=tr("Bouton Push-To-Talk — HOTAS / Manette Xbox :", "Push-To-Talk Button — HOTAS / Xbox Gamepad:"), bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
        row_p = tk.Frame(b1, bg="#131822")
        row_p.pack(fill="x", padx=12, pady=(0, 10))
        labels_h = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        txt_ptt_init = (
            f"{traduire_bouton_humain(self._ptt_dev, self._ptt_key, labels_h)}  ({self._ptt_dev}:{self._ptt_key})"
            if self._ptt_key else tr("Aucun bouton HOTAS configuré", "No HOTAS button configured")
        )
        self.lbl_ptt_wiz = tk.Label(
            row_p, text=txt_ptt_init,
            bg="#0D1015", fg="#4CE08A" if self._ptt_key else PALETTE["muted"],
            font=("Consolas", 9, "bold"), padx=10, pady=6, anchor="w",
        )
        self.lbl_ptt_wiz.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.btn_cap_wiz = _bouton(row_p, tr("● Capturer bouton...", "● Capture button..."), self._capturer_ptt_wiz, accent=True)
        self.btn_cap_wiz.pack(side="right")

        # Bloc 2 : Touche clavier PTT (joueurs Clavier/Souris ou secours)
        b2 = tk.Frame(f, bg="#131822", highlightbackground=PALETTE["border"], highlightthickness=1)
        b2.pack(fill="x", padx=18, pady=(0, 10))
        tk.Label(
            b2, text=tr("Touche Push-To-Talk — Clavier (joueurs Clavier/Souris ou touche de secours) :", "Push-To-Talk Key — Keyboard (Keyboard/Mouse players or backup key):"),
            bg="#131822", fg=PALETTE["text"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=12, pady=(8, 4))
        row_k = tk.Frame(b2, bg="#131822")
        row_k.pack(fill="x", padx=12, pady=(0, 10))
        tk.Entry(
            row_k, textvariable=self.var_ptt_clav_wiz, state="readonly",
            readonlybackground="#0D1015", fg="#A9D1FF", relief="flat",
            highlightthickness=1, highlightbackground=PALETTE["border"],
            font=("Consolas", 10, "bold"),
        ).pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 8))
        self.btn_cap_clav_wiz = _bouton(row_k, tr("⌨ Capturer touche...", "⌨ Capture key..."), self._capturer_ptt_clavier_wiz)
        self.btn_cap_clav_wiz.pack(side="left", padx=(0, 6))
        _bouton(row_k, tr("Défaut", "Default"), self._reset_ptt_clavier_wiz).pack(side="left")

        tk.Label(
            f, text=tr("Astuce : les touches simples (Espace, Alt, Ctrl, F9…) ou combinaisons (Ctrl+Maj+F9) sont acceptées.", "Tip: single keys (Space, Alt, Ctrl, F9…) or combos (Ctrl+Shift+F9) are supported."),
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8),
        ).pack(anchor="w", padx=18, pady=(0, 10))

        row_b = tk.Frame(f, bg=PALETTE["card"])
        row_b.pack(fill="x", padx=18, pady=(4, 0))
        _bouton(row_b, tr("Ouvrir la documentation (PDF)", "Open Documentation (PDF)"), lambda: ouvrir_documentation()).pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=4)
        _bouton(row_b, tr("Ouvrir le Paramétreur complet", "Open Full Settings"), self._ouvrir_parametreur).pack(side="right", fill="x", expand=True, padx=(8, 0), ipady=4)

    def _sauver_ptt_clavier_wiz(self, combo: str):
        self.var_ptt_clav_wiz.set(combo)
        touches = dict(self.config_mem.get("touches") or {})
        touches["touche_micro"] = combo
        self.config_mem["touches"] = touches
        ptt_cfg = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
        ptt_cfg["clavier_secours"] = combo
        self.config_mem["ptt"] = ptt_cfg
        ecrire_json_atomique(FICHIER_CONFIG, self.config_mem, backup=True)

    def _reset_ptt_clavier_wiz(self):
        self._sauver_ptt_clavier_wiz("ctrl+shift+f9")

    def _capturer_ptt_clavier_wiz(self):
        self.btn_cap_clav_wiz.config(text="⏳ Appuyez sur une touche...", fg=PALETTE["accent"])
        mod_enfonce = {"sym": ""}
        _MOD_MAP = {
            "Control_L": "ctrl", "Control_R": "ctrl",
            "Shift_L": "shift", "Shift_R": "shift",
            "Alt_L": "alt", "Alt_R": "alt",
        }

        def _nettoyer():
            self.unbind("<KeyPress>")
            self.unbind("<KeyRelease>")
            self.btn_cap_clav_wiz.config(text="⌨ Capturer touche...", fg=PALETTE["text"])

        def _on_press(evt):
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
            _nettoyer()
            self._sauver_ptt_clavier_wiz("+".join(mods))

        def _on_release(evt):
            if evt.keysym in _MOD_MAP and mod_enfonce["sym"] == _MOD_MAP[evt.keysym]:
                m = mod_enfonce["sym"]
                mod_enfonce["sym"] = ""
                _nettoyer()
                self._sauver_ptt_clavier_wiz(m)

        self.bind("<KeyPress>", _on_press)
        self.bind("<KeyRelease>", _on_release)

    def _capturer_ptt_wiz(self):
        self.btn_cap_wiz.config(text="⏳ Appuyez sur un bouton (10s)...", state="disabled")
        def _tache():
            hl = HotasListener()
            hl.demarrer()
            ev = hl.capturer_prochain_bouton(timeout_s=10.0, inclure_axes=False)
            hl.arreter()
            def _fin():
                self.btn_cap_wiz.config(text="● Capturer bouton...", state="normal")
                if ev is None:
                    messagebox.showinfo("Capture HOTAS", "Aucun bouton détecté dans les 10 secondes.", parent=self)
                    return

                # Vérifier immédiatement si ce bouton (ou SHIFT) est déjà utilisé dans les .binds actifs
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
                            f"• Libérer dans les .binds : valide ce bouton pour le micro et libère "
                            f"la commande initiale dans vos .binds (copie sécurisée _IA_Elite ou sauvegarde .bak).\n"
                            f"• Garder tel quel : utilise ce bouton pour le micro sans toucher aux .binds "
                            f"(les commandes concernées seront marquées « ⚠ PTT » dans l'Atelier).\n"
                            f"• Annuler : choisissez un autre bouton."
                        ),
                        boutons=[
                            ("liberer", "Libérer dans les .binds", "danger"),
                            ("garder", "Garder tel quel", "accent"),
                            (None, "Annuler", "normal"),
                        ],
                        couleur_entete="#FFC857",
                        largeur=600,
                    )
                    if choix is None:
                        return
                    if choix == "liberer":
                        modifs_p = {u["tag"]: InputSlot() for u in usages_directs if u.get("tag")}
                        if modifs_p:
                            bm.appliquer_modifications_completes(modifs_primary=modifs_p)

                self._ptt_dev = ev.device_ed
                self._ptt_key = ev.key_ed
                self.lbl_ptt_wiz.config(text=f"{nom_btn}  ({ev.device_ed}:{ev.key_ed})", fg="#4CE08A")
                ptt_cfg = {**_CONFIG_DEFAUT["ptt"], **(self.config_mem.get("ptt") or {})}
                ptt_cfg["hotas_actif"] = True
                ptt_cfg["hotas_device"] = ev.device_ed
                ptt_cfg["hotas_key"] = ev.key_ed
                self.config_mem["ptt"] = ptt_cfg
                ecrire_json_atomique(FICHIER_CONFIG, self.config_mem, backup=True)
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
            self.btn_left.config(text=tr("Passer / Plus tard", "Skip / Later"))
            self.btn_right.config(text=tr("Suivant  >", "Next  >"))
        elif idx == 1:
            self.btn_left.config(text=tr("<  Précédent", "<  Previous"))
            self.btn_right.config(text=tr("Suivant  >", "Next  >"))
        else:
            self.btn_left.config(text=tr("<  Précédent", "<  Previous"))
            self.btn_right.config(text=tr("Terminer et ouvrir le Lanceur", "Finish & Open Launcher"))

    def _tester_ia_wiz(self):
        code = self._code_fournisseur_wiz()
        val = self.var_oa.get().strip()
        url_custom = self.var_url_wiz.get().strip()
        self.lbl_stat_oa.config(text="Test en cours...", fg=PALETTE["muted"])

        def _run():
            mods_det: list[str] = []
            if code == "openai":
                ok, msg = tester_cle_openai(val)
            elif code == "gemini":
                ok, msg, mods_det = tester_cle_gemini(val)
            elif code == "ollama":
                ok, msg, mods_det = tester_ollama_local(val or "http://127.0.0.1:11434")
            elif code in _URLS_COMPAT_WIZARD:
                ok, msg = tester_fournisseur_compat(_URLS_COMPAT_WIZARD[code], val)
            elif code == "custom":
                ok, msg = tester_fournisseur_compat(url_custom, val)
            else:
                ok, msg = True, "Mode local 0 € prêt"

            def _fin():
                if not self.winfo_exists():
                    return
                self.lbl_stat_oa.config(
                    text=f"● {msg}", fg=PALETTE["success_fg"] if ok else PALETTE["danger_fg"]
                )
                if ok and mods_det and code in ("gemini", "ollama"):
                    connus = {c for c, _ in self._modeles_par_fournisseur.get(code, [])}
                    ajouts = [[m, f"{m}  (détecté en direct)"] for m in mods_det if m not in connus]
                    if ajouts:
                        self._modeles_par_fournisseur.setdefault(code, []).extend(ajouts)
                        self._maj_modeles_wiz(code)

            self.after(0, _fin)
        threading.Thread(target=_run, daemon=True).start()

    def _sauver_etape1(self):
        code = self._code_fournisseur_wiz()
        val = self.var_oa.get().strip()
        url_srv = val if code == "ollama" else self.var_url_wiz.get().strip()
        cle_api = "" if code in ("ollama", "local_sans_ia") else val
        self.secrets, self.config_mem = appliquer_choix_etape1_wizard(
            secrets=self.secrets,
            config_mem=self.config_mem,
            fournisseur_code=code,
            cle_api=cle_api,
            url_serveur=url_srv,
            tts_moteur=self.var_tts_wiz.get(),
            voix_code=self._code_voix_wiz(),
            cmdr_nom=self.cmdr_nom,
            path_ed=self.path_ed,
            modele_llm=self._code_modele_wiz(),
        )
        ecrire_json_atomique(FICHIER_SECRETS, self.secrets, backup=False)
        ecrire_json_atomique(FICHIER_CONFIG, self.config_mem, backup=True)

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
            code = self._code_fournisseur_wiz()
            cle = self.var_oa.get().strip()
            if code not in ("ollama", "local_sans_ia") and not cle:
                if not messagebox.askyesno(
                    "Clé API non renseignée",
                    f"Aucune clé API n'a été saisie pour '{code}'.\n"
                    "Vous pourrez la renseigner plus tard dans le Paramétreur (ou utiliser le Mode local 0 €).\n\nContinuer quand même ?",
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
