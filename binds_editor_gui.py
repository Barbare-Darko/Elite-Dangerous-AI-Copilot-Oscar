"""Atelier graphique complet Commandes & Binds IA_Elite (v19.0 — Zéro VoiceAttack).

Architecture :
- Fenêtre séparée HotasNamingDialog : renommage des périphériques (T16000M -> Manche,
  T16000MTHROTTLE -> Throttle...) et apprentissage des noms humains de boutons à la volée
  (DirectInput 8 : 128 boutons / 4 POV / HOSAS).
- Fenêtre principale BindsEditorWindow :
  * 5 onglets : Général, Vaisseau, VRS, À pied, et 📷 Caméra (regroupant toutes les
    commandes Caméra tout en écrivant dans le bon preset .binds de chaque domaine).
  * 2 sous-onglets par onglet :
    - <Primary> (HOTAS / Clavier joueur) : écoute directe dès l'ouverture (style Elite),
      capture 1 ou 2 boutons (combo SHIFT+bouton) ou clavier, détection immédiate des
      doublons, mode Toggle / Maintenu (Hold) uniquement si supporté par Elite.
    - <Secondary> (IA_Elite / Voix) : 1 ligne directe si 1 ordre vocal, arborescence
      Activation / Désactivation si 2 ordres, détection conflits clavier & vocaux à 2 niveaux
      (badge permanent par mode + contrôle en direct à la saisie), marquage Standard / Critique.
  * Filtres complets (Toutes / Assignées / Non assignées) valables en Primary et Secondary.
  * Enregistrement sécurisé multi-presets avec pop-up de confirmation avant écriture :
    - Profil vierge -> crée copie '<Nom>_IA_Elite.<ver>.binds' (original intact) + rappel 4 modes Elite.
    - Profil déjà IA_Elite (même renommé) -> sauvegarde .bak horodaté + mise à jour en place.
    - Alerte automatique si EliteDangerous64.exe est ouvert.
"""

from __future__ import annotations

from pathlib import Path
import copy
import json
import os
import sys
import tkinter as tk
from tkinter import ttk

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from modules.binds_guide import (
    charger_hotas_labels,
    definir_nom_bouton_humain,
    formater_slot_humain,
    sauvegarder_hotas_labels,
)
from modules.binds_manager import (
    BindsManager,
    InputSlot,
    SECTION_VERS_DOMAINE,
    analyser_conflits_ordres,
    charger_actions_ed,
    deduire_section_preset_tag,
    elite_est_en_cours,
    est_binds_gere_ia_elite,
    formater_slot_clavier_fr,
    sauvegarder_actions_ed,
    tk_event_vers_combo_ed,
    verifier_conflit_ordre_unique,
)
from modules.config_loader import (
    APP_VERSION_COURTE,
    FICHIER_ACTIONS_ED,
    FICHIER_CATALOGUE_ED,
    FICHIER_CONFIG,
    FICHIER_HOTAS_LABELS,
)
from modules.gui_helpers import activer_barre_titre_sombre
from modules.gui_popups import PALETTE, _bouton, dialogue_choix_sombre
from modules.hotas_input import HotasButtonEvent, HotasListener
from modules.i18n import categorie_commande_ed, est_en, libelle_domaine, nom_commande_ed, tr
from modules.macros_editor_ui import MacrosEditorFrame


ONGLETS_UI = [
    ("General", "General" if est_en() else "Général"),
    ("Vaisseau", "Ship" if est_en() else "Vaisseau"),
    ("VRS", "SRV" if est_en() else "VRS"),
    ("A_pied", "On Foot" if est_en() else "À pied"),
    ("Camera", "📷 Camera" if est_en() else "📷 Caméra"),
]

# Rétrocompatibilité si un module externe importe DOMAINES_ONGLETS
DOMAINES_ONGLETS = ONGLETS_UI

LIBELLES_DOMAINES = {
    "General": "General" if est_en() else "Général",
    "Vaisseau": "Ship" if est_en() else "Vaisseau",
    "VRS": "SRV" if est_en() else "VRS",
    "A_pied": "On Foot" if est_en() else "À pied",
}

CONSEILS_PREFIXES_DOMAINE = (
    {
        "Vaisseau": "Ship tip: single key (e.g. L, F12, G) or Shift + key (avoid Alt).",
        "VRS": "SRV tip: Shift + key (e.g. LShift + F, LShift + T).",
        "A_pied": "On Foot tip: Ctrl + key (e.g. LCtrl + A, LCtrl + R).",
        "General": "General / FSS / DSS tip: Ctrl + Shift + key or Function keys.",
        "Camera": "Camera controls grouped here (each control is saved to its proper Elite preset).",
    }
    if est_en()
    else {
        "Vaisseau": "Convention conseillée Vaisseau : touche simple (ex : L, F12, G) ou Maj + touche (éviter Alt).",
        "VRS": "Convention conseillée VRS : Maj + touche (ex : Maj G + F, Maj G + T).",
        "A_pied": "Convention conseillée À pied : Ctrl + touche (ex : Ctrl G + A, Ctrl G + R).",
        "General": "Convention conseillée Général / ACS / DSS : Ctrl + Maj + touche ou touche de fonction.",
        "Camera": "Commandes Caméra regroupées (chaque commande s'enregistre automatiquement dans son preset Elite).",
    }
)


def _onglet_ui_pour_meta(meta: dict) -> str:
    """Route toutes les commandes Caméra vers l'onglet dédié 'Camera', le reste vers leur domaine réel."""
    if str(meta.get("categorie", "")) == "Caméra":
        return "Camera"
    return str(meta.get("domaine", "Vaisseau"))


def _centrer_sur_parent(win: tk.Toplevel, parent, largeur: int, hauteur: int):
    """Positionne proprement une fenêtre modale au centre de la fenêtre appelante (dans les bornes écran)."""
    try:
        win.update_idletasks()
        if parent is not None and parent.winfo_exists() and parent.winfo_viewable():
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = max(parent.winfo_width(), 200)
            ph = max(parent.winfo_height(), 200)
            x = px + (pw - largeur) // 2
            y = py + (ph - hauteur) // 2
        else:
            sw = win.winfo_screenwidth()
            sh = win.winfo_screenheight()
            x = (sw - largeur) // 2
            y = (sh - hauteur) // 2

        sw = win.winfo_screenwidth()
        sh = win.winfo_screenheight()
        x = max(16, min(x, max(16, sw - largeur - 16)))
        y = max(16, min(y, max(16, sh - hauteur - 48)))
        win.geometry(f"{largeur}x{hauteur}+{x}+{y}")
    except Exception:
        win.geometry(f"{largeur}x{hauteur}")


def _configurer_style_sombre_ttk(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure("V19.TNotebook", background=PALETTE["bg"], borderwidth=0)
    style.configure(
        "V19.TNotebook.Tab",
        background=PALETTE["card"], foreground=PALETTE["muted"],
        padding=(14, 7), font=("Segoe UI", 9, "bold"), borderwidth=0,
    )
    style.map(
        "V19.TNotebook.Tab",
        background=[("selected", PALETTE["accent"])],
        foreground=[("selected", "#0D1015")],
    )
    style.configure("Sub.TNotebook", background=PALETTE["bg"], borderwidth=0)
    style.configure(
        "Sub.TNotebook.Tab",
        background="#141923", foreground=PALETTE["muted"],
        padding=(12, 5), font=("Segoe UI", 9, "bold"), borderwidth=0,
    )
    style.map(
        "Sub.TNotebook.Tab",
        background=[("selected", "#253044")],
        foreground=[("selected", PALETTE["text"])],
    )
    style.configure(
        "V19.Treeview",
        background="#12161F", foreground=PALETTE["text"],
        fieldbackground="#12161F", rowheight=24, font=("Segoe UI", 9), borderwidth=0,
    )
    style.configure(
        "V19.Treeview.Heading",
        background="#1B2230", foreground=PALETTE["accent"],
        font=("Segoe UI", 9, "bold"), relief="flat",
    )
    style.map("V19.Treeview", background=[("selected", "#2B3A55")], foreground=[("selected", "#FFFFFF")])


def _formater_code_materiel(slot: InputSlot | None) -> str:
    """Retourne le code matériel brut lisible (ex: 'T16000MTHROTTLE:Joy_3 + T16000M:Joy_POV1Down')."""
    if slot is None or slot.est_vide:
        return "—"
    if slot.est_clavier:
        return f"Clavier : {formater_slot_clavier_fr(slot)}"
    parts = [f"{md}:{mk}" for md, mk in slot.modifiers]
    parts.append(f"{slot.device}:{slot.key}")
    return " + ".join(parts)


# ==============================================================================
# 1. FENÊTRE SÉPARÉE : RENOMMER PÉRIPHÉRIQUES & BOUTONS HOTAS À LA VOLÉE
# ==============================================================================
class HotasNamingDialog(tk.Toplevel):
    """Permet de renommer les périphériques HOTAS et de nommer les boutons à la volée."""

    def __init__(self, parent, binds_manager: BindsManager, labels: dict, hotas_listener: HotasListener, on_saved=None):
        super().__init__(parent)
        self.title(f"IA_Elite {APP_VERSION_COURTE} — {tr('Mes périphériques & boutons HOTAS', 'My HOTAS & Gamepad Buttons')}")
        self.minsize(780, 580)
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)

        self.bm = binds_manager
        self.labels = labels
        self._labels_orig = copy.deepcopy(labels)
        self._modifie = False
        self.hotas = hotas_listener
        self.on_saved = on_saved
        self._dernier_ev: HotasButtonEvent | None = None
        self._vars_periphs: dict[str, tk.StringVar] = {}

        self.hotas.demarrer()
        self.hotas.activer_detection_axes(True)
        self.hotas.reinitialiser_repos_axes()
        self._construire_ui()
        self._rafraichir_table_boutons()
        _centrer_sur_parent(self, parent, 900, 680)

        self.hotas.ajouter_callback_down(self._sur_bouton_hotas_thread)
        self.protocol("WM_DELETE_WINDOW", self._sur_fermeture_croix)

    def _construire_ui(self):
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        tk.Label(
            hdr, text=tr("Renommer mes périphériques & boutons HOTAS à la volée", "Rename HOTAS & Gamepad Devices & Buttons on the Fly"),
            bg=PALETTE["sidebar"], fg=PALETTE["accent"], font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", padx=18, pady=(12, 2))
        tk.Label(
            hdr,
            text=tr(
                "Donnez un nom parlant à vos contrôleurs et boutons (ex : 'Auriculaire Gauche', 'SHIFT', 'Pouce throttle').\n"
                "Ces noms apparaîtront dans l'éditeur <Primary>, dans l'antisèche vocale ('Où est le boost ?') et dans les fiches !",
                "Give human-friendly names to your controllers and buttons (e.g. 'Pinky SHIFT', 'Throttle Thumb', 'Trigger').\n"
                "These names appear in the <Primary> editor, the voice cheat sheet ('What key is boost?') and your printed cards!",
            ),
            bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9), justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 10))
        tk.Frame(self, bg=PALETTE["accent"], height=2).pack(fill="x")

        # Pied de fenêtre empaqueté AVANT body (expand=True) pour qu'il ne soit jamais masqué/rogné
        foot = tk.Frame(self, bg=PALETTE["sidebar"])
        foot.pack(fill="x", side="bottom")
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")
        _bouton(foot, tr("💾 Enregistrer & Fermer", "💾 Save & Close"), self._enregistrer_et_fermer, accent=True).pack(side="right", padx=14, pady=10)
        _bouton(foot, tr("Annuler", "Cancel"), self._annuler).pack(side="right", pady=10)

        body = tk.Frame(self, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=16, pady=12)

        # Section 1 : Noms des périphériques
        c_dev = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        c_dev.pack(fill="x", pady=(0, 10))
        tk.Label(
            c_dev, text=tr("1. Noms courts de vos périphériques détectés / présents dans vos .binds", "1. Short Names for Your Detected / .binds Controllers"),
            bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=12, pady=(8, 4))

        devices_vus: dict[str, str] = {}
        for d in self.hotas.lister_peripheriques():
            devices_vus[d.device_ed] = f"{d.product_name} ({d.num_buttons} btns, {d.num_povs} POV)"
        for entry in self.bm.bindings.values():
            if entry.primary.est_joystick and entry.primary.device not in devices_vus:
                devices_vus[entry.primary.device] = "Présent dans .binds"
            for md, _ in entry.primary.modifiers:
                if md not in ("Keyboard", "Mouse", "{NoDevice}", "") and md not in devices_vus:
                    devices_vus[md] = "Modificateur .binds"
        for dev_k in (self.labels.get("devices") or {}).keys():
            devices_vus.setdefault(dev_k, "Enregistré")

        grid_dev = tk.Frame(c_dev, bg=PALETTE["card"])
        grid_dev.pack(fill="x", padx=12, pady=(2, 10))
        if not devices_vus:
            tk.Label(
                grid_dev, text="Aucun joystick détecté ni trouvé dans vos .binds.",
                bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9),
            ).pack(anchor="w")
        else:
            for row_i, (dev_ed, desc) in enumerate(sorted(devices_vus.items())):
                existant = (self.labels.get("devices", {}).get(dev_ed) or {}).get("nom_humain", "")
                var_nom = tk.StringVar(value=existant)
                var_nom.trace_add("write", lambda *_a: setattr(self, "_modifie", True))
                self._vars_periphs[dev_ed] = var_nom
                tk.Label(
                    grid_dev, text=f"{dev_ed}", bg=PALETTE["card"], fg=PALETTE["text"],
                    font=("Consolas", 9, "bold"), width=22, anchor="w",
                ).grid(row=row_i, column=0, sticky="w", pady=2)
                tk.Label(
                    grid_dev, text=desc, bg=PALETTE["card"], fg=PALETTE["muted"],
                    font=("Segoe UI", 8), width=36, anchor="w",
                ).grid(row=row_i, column=1, sticky="w", padx=6, pady=2)
                ent = tk.Entry(
                    grid_dev, textvariable=var_nom, bg=PALETTE["input"], fg=PALETTE["text"],
                    insertbackground=PALETTE["accent"], relief="flat", width=26, font=("Segoe UI", 9),
                )
                ent.grid(row=row_i, column=2, sticky="ew", padx=(6, 0), pady=2)
            grid_dev.columnconfigure(2, weight=1)

        # Section 2 : Capture à la volée d'un bouton HOTAS / Manette Xbox / Palette en butée
        c_cap = tk.Frame(body, bg="#141C2B", highlightbackground=PALETTE["accent"], highlightthickness=1)
        c_cap.pack(fill="x", pady=(0, 10))
        tk.Label(
            c_cap, text=tr("2. Apprentissage à la volée — Appuyez sur un bouton, chapeau POV, gâchette Xbox ou palette/axe en butée", "2. Live Capture — Press any HOTAS button, POV hat, Xbox trigger or paddle"),
            bg="#141C2B", fg=PALETTE["accent"], font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=12, pady=(8, 4))

        row_cap = tk.Frame(c_cap, bg="#141C2B")
        row_cap.pack(fill="x", padx=12, pady=(2, 6))
        self.lbl_detecte = tk.Label(
            row_cap, text=tr("En attente d'un appui HOTAS / Manette...", "Waiting for HOTAS / Gamepad press..."),
            bg="#0E1420", fg="#7EC8FF", font=("Consolas", 10, "bold"),
            padx=12, pady=6, anchor="w", width=36,
        )
        self.lbl_detecte.pack(side="left", padx=(0, 10))

        self.var_nom_bouton = tk.StringVar()
        self.ent_nom_bouton = tk.Entry(
            row_cap, textvariable=self.var_nom_bouton, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["accent"], relief="flat", font=("Segoe UI", 10),
        )
        self.ent_nom_bouton.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 8))
        self.ent_nom_bouton.bind("<Return>", lambda _e: self._appliquer_nom_bouton())
        _bouton(row_cap, tr("Attribuer (Entrée)", "Assign (Enter)"), self._appliquer_nom_bouton, accent=True).pack(side="right")

        self.lbl_usage_bouton = tk.Label(
            c_cap, text=tr("Astuce : appuyez sur un bouton, tapez son nom (ex : 'SHIFT', 'Pouce gauche throttle'), puis Entrée !", "Tip: press a button, type its name (e.g. 'SHIFT', 'Throttle Thumb'), then press Enter!"),
            bg="#141C2B", fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w",
        )
        self.lbl_usage_bouton.pack(fill="x", padx=12, pady=(0, 8))

        # Section 3 : Tableau des boutons déjà nommés
        c_lst = tk.Frame(body, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        c_lst.pack(fill="both", expand=True)
        hdr_l = tk.Frame(c_lst, bg=PALETTE["card"])
        hdr_l.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(
            hdr_l, text=tr("3. Boutons personnalisés enregistrés", "3. Saved Custom Button Names"),
            bg=PALETTE["card"], fg=PALETTE["accent"], font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        _bouton(hdr_l, tr("Supprimer la sélection", "Delete Selected"), self._supprimer_nom_selectionne, danger=True).pack(side="right")

        tw = tk.Frame(c_lst, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        self.tree = ttk.Treeview(
            tw, columns=("device", "key", "nom"), show="headings",
            style="V19.Treeview", yscrollcommand=sb.set, height=7,
        )
        self.tree.heading("device", text=tr("Périphérique", "Device"))
        self.tree.heading("key", text=tr("Code Elite", "Elite Code"))
        self.tree.heading("nom", text=tr("Nom personnalisé", "Custom Name"))
        self.tree.column("device", width=190)
        self.tree.column("key", width=150)
        self.tree.column("nom", width=420)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.config(command=self.tree.yview)
        self.tree.bind("<Double-1>", self._editer_depuis_tableau)

    def _sur_bouton_hotas_thread(self, ev: HotasButtonEvent):
        try:
            self.after(0, lambda e=ev: self._traiter_appui_ui(e))
        except Exception:
            pass

    def _traiter_appui_ui(self, ev: HotasButtonEvent):
        if not self.winfo_exists():
            return
        self._dernier_ev = ev
        nom_dev = self._vars_periphs.get(ev.device_ed)
        dev_aff = nom_dev.get().strip() if nom_dev and nom_dev.get().strip() else ev.device_ed
        self.lbl_detecte.config(text=f"{dev_aff}  ->  {ev.key_ed}", fg="#4CE08A")

        existant = (self.labels.get("devices", {}).get(ev.device_ed, {}).get("boutons") or {}).get(ev.key_ed, "")
        self.var_nom_bouton.set(existant)
        self.ent_nom_bouton.focus_set()
        self.ent_nom_bouton.selection_range(0, "end")

        actions_liees = []
        ids_up = {d.upper() for d in ev.device_ids}
        for tag, entry in self.bm.bindings.items():
            if entry.primary.est_joystick and entry.primary.device.upper() in ids_up and entry.primary.key == ev.key_ed:
                actions_liees.append(self.bm.catalogue.get(tag, {}).get("nom_fr", tag))
        est_mod = any(
            any(md.upper() in ids_up and mk == ev.key_ed for md, mk in entry.primary.modifiers)
            for entry in self.bm.bindings.values()
        )
        info_txt = []
        if est_mod:
            info_txt.append("Sert de MODIFICATEUR (SHIFT) dans vos .binds")
        if actions_liees:
            info_txt.append("Utilisé par : " + ", ".join(actions_liees[:4]) + ("..." if len(actions_liees) > 4 else ""))
        self.lbl_usage_bouton.config(text=" | ".join(info_txt) if info_txt else "Bouton libre dans vos .binds actuels.")

    def _appliquer_nom_bouton(self):
        if self._dernier_ev is None:
            return
        nom = self.var_nom_bouton.get().strip()
        dev_ed = self._dernier_ev.device_ed
        nom_dev = self._vars_periphs.get(dev_ed).get().strip() if dev_ed in self._vars_periphs else ""
        definir_nom_bouton_humain(self.labels, dev_ed, self._dernier_ev.key_ed, nom, nom_dev or None)
        self._modifie = True
        self._rafraichir_table_boutons()
        self.lbl_detecte.config(text=f"Enregistré : {dev_ed} {self._dernier_ev.key_ed} = '{nom or '(code brut)'}'", fg=PALETTE["accent"])
        self.var_nom_bouton.set("")

    def _rafraichir_table_boutons(self):
        self.tree.delete(*self.tree.get_children())
        for dev_ed, dev_cfg in sorted((self.labels.get("devices") or {}).items()):
            nom_dev = (dev_cfg or {}).get("nom_humain") or dev_ed
            for key_ed, nom_btn in sorted(((dev_cfg or {}).get("boutons") or {}).items()):
                self.tree.insert("", "end", iid=f"{dev_ed}||{key_ed}", values=(f"{nom_dev} ({dev_ed})", key_ed, nom_btn))

    def _editer_depuis_tableau(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        dev_ed, key_ed = sel[0].split("||", 1)
        self._dernier_ev = HotasButtonEvent(dev_ed, [dev_ed], "", "", dev_ed, key_ed, True, 0.0)
        existant = (self.labels.get("devices", {}).get(dev_ed, {}).get("boutons") or {}).get(key_ed, "")
        self.lbl_detecte.config(text=f"{dev_ed}  ->  {key_ed}", fg="#7EC8FF")
        self.var_nom_bouton.set(existant)
        self.ent_nom_bouton.focus_set()

    def _supprimer_nom_selectionne(self):
        sel = self.tree.selection()
        if not sel:
            return
        dev_ed, key_ed = sel[0].split("||", 1)
        definir_nom_bouton_humain(self.labels, dev_ed, key_ed, "")
        self._modifie = True
        self._rafraichir_table_boutons()

    def _enregistrer_et_fermer(self):
        for dev_ed, var_n in self._vars_periphs.items():
            nom_d = var_n.get().strip()
            dev_cfg = self.labels.setdefault("devices", {}).setdefault(dev_ed, {"nom_humain": dev_ed, "boutons": {}})
            dev_cfg["nom_humain"] = nom_d or dev_ed
        sauvegarder_hotas_labels(self.labels, FICHIER_HOTAS_LABELS)
        self._modifie = False
        if self.on_saved:
            self.on_saved()
        self._fermer()

    def _annuler(self):
        self.labels.clear()
        self.labels.update(self._labels_orig)
        self._modifie = False
        self._fermer()

    def _sur_fermeture_croix(self):
        if self._modifie:
            rep = dialogue_choix_sombre(
                self,
                titre="Modifications non enregistrées",
                entete="💾 Enregistrer vos noms HOTAS ?",
                message="Vous avez modifié des noms de périphériques ou de boutons HOTAS.\nSouhaitez-vous enregistrer avant de fermer ?",
                boutons=[
                    ("enregistrer", "💾 Enregistrer & Fermer", "accent"),
                    ("ignorer", "Quitter sans enregistrer", "danger"),
                    (None, "Rester", "normal"),
                ],
                largeur=520,
            )
            if rep == "enregistrer":
                self._enregistrer_et_fermer()
                return
            if rep == "ignorer":
                self._annuler()
                return
            return
        self._fermer()

    def _fermer(self):
        try:
            self.hotas.retirer_callback_down(self._sur_bouton_hotas_thread)
            self.hotas.activer_detection_axes(False)
        except Exception:
            pass
        self.destroy()


# ==============================================================================
# 2. POP-UP CAPTURE <PRIMARY> (ÉCOUTE DIRECTE STYLE ELITE + DOUBLONS EN DIRECT)
# ==============================================================================
class CapturePrimaryDialog(tk.Toplevel):
    """Redéfinit <Primary> (HOTAS 1/2 boutons ou Clavier) avec écoute immédiate et détection conflits en direct."""

    def __init__(
        self,
        parent,
        tag: str,
        nom_fr: str,
        slot_actuel: InputSlot,
        toggle_on: bool | None,
        labels: dict,
        hotas: HotasListener,
        binds_manager: BindsManager | None = None,
        modifs_primary: dict | None = None,
        modifs_secondary: dict | None = None,
        boutons_ptt: list[tuple[str, str]] | None = None,
    ):
        super().__init__(parent)
        self.title(f"Modifier <Primary> — {nom_fr}")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)

        self.tag = tag
        self.labels = labels
        self.hotas = hotas
        self.bm = binds_manager
        self.modifs_primary = modifs_primary or {}
        self.modifs_secondary = modifs_secondary or {}
        self.boutons_ptt = list(boutons_ptt or [])

        self.resultat_slot: InputSlot | None = InputSlot(
            device=slot_actuel.device,
            key=slot_actuel.key,
            key_raw=slot_actuel.key_raw,
            modifiers=list(slot_actuel.modifiers),
        )
        self._toggle_on_initial = toggle_on
        self.resultat_toggle_on: bool | None = toggle_on
        self.valide = False
        self._capture_active = False
        self._enfonces_capture: list[tuple[str, str]] = []
        self._a_conflit = False

        self._construire_ui(nom_fr, toggle_on)
        _centrer_sur_parent(self, parent, 650, 468)

        self.hotas.demarrer()
        self.hotas.activer_detection_axes(True)
        self.hotas.reinitialiser_repos_axes()
        self.hotas.ajouter_callback_down(self._sur_hotas_down_thread)
        self.hotas.ajouter_callback_up(self._sur_hotas_up_thread)
        self.bind("<KeyPress>", self._sur_touche_clavier)
        self.protocol("WM_DELETE_WINDOW", self._annuler)

        # Écoute directe dès l'ouverture (comme dans Elite Dangerous !)
        self.after(60, self._activer_capture)

    def _construire_ui(self, nom_fr: str, toggle_on: bool | None):
        # En-tête propre sans troncature (nom FR avec retour à la ligne + tag XML en sous-titre discret)
        tk.Label(
            self, text=nom_fr,
            bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 13, "bold"),
            wraplength=610, justify="left", anchor="w",
        ).pack(fill="x", padx=18, pady=(14, 2))
        tk.Label(
            self, text=f"Balise Elite : {self.tag}",
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Consolas", 8), anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 8))

        box = tk.Frame(self, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        box.pack(fill="x", padx=18, pady=4)

        self.lbl_etat_ecoute = tk.Label(
            box, text="⏳ En écoute directe — Appuyez sur un bouton HOTAS / Manette Xbox, une palette en butée, un combo SHIFT+bouton ou une touche clavier (Échap = annuler)",
            bg="#142033", fg="#FFC857", font=("Segoe UI", 9, "bold"),
            wraplength=590, justify="left", anchor="w", padx=12, pady=6,
        )
        self.lbl_etat_ecoute.pack(fill="x")

        self.lbl_humain = tk.Label(
            box, text="", bg=PALETTE["card"], fg="#7EC8FF", font=("Segoe UI", 12, "bold"),
            wraplength=590, justify="left", anchor="w",
        )
        self.lbl_humain.pack(fill="x", padx=14, pady=(10, 2))
        self.lbl_brut = tk.Label(
            box, text="", bg=PALETTE["card"], fg=PALETTE["muted"], font=("Consolas", 9), anchor="w",
        )
        self.lbl_brut.pack(fill="x", padx=14, pady=(0, 6))

        self.lbl_conflit = tk.Label(
            box, text="", bg=PALETTE["card"], fg=PALETTE["success_fg"],
            font=("Segoe UI", 9, "bold"), wraplength=590, justify="left", anchor="w",
        )
        self.lbl_conflit.pack(fill="x", padx=14, pady=(0, 8))

        row_b = tk.Frame(box, bg=PALETTE["card"])
        row_b.pack(fill="x", padx=14, pady=(0, 10))
        self.btn_recap = _bouton(row_b, "● Recapturer", self._activer_capture)
        self.btn_recap.pack(side="left", padx=(0, 8))
        _bouton(row_b, "Effacer la touche", self._effacer_slot, danger=True).pack(side="left")

        self.lbl_aide = tk.Label(
            self,
            text="Combo 2 boutons (ex : SHIFT + bouton) : maintenez d'abord le modificateur SHIFT, puis appuyez sur le 2e bouton.\n"
                 "Si le bouton capturé est libre, la fenêtre se valide et se ferme automatiquement (comme dans Elite).",
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 8), justify="left", wraplength=610,
        )
        self.lbl_aide.pack(anchor="w", padx=18, pady=(6, 6))

        # Mode Toggle / Maintenu (uniquement si Elite propose ToggleOn sur cette commande)
        f_mode = tk.Frame(self, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        f_mode.pack(fill="x", padx=18, pady=4)
        tk.Label(
            f_mode, text="Mode Elite :", bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(12, 10), pady=10, anchor="n")
        self.var_mode = tk.StringVar(value="toggle" if toggle_on is True else ("hold" if toggle_on is False else "tap"))
        if toggle_on is not None:
            col_r = tk.Frame(f_mode, bg=PALETTE["card"])
            col_r.pack(side="left", fill="x", expand=True, pady=6)
            tk.Radiobutton(
                col_r, text="Toggle (1 appui ON / 1 autre appui OFF)", variable=self.var_mode, value="toggle",
                bg=PALETTE["card"], fg=PALETTE["text"], selectcolor=PALETTE["input"], activebackground=PALETTE["card"],
                font=("Segoe UI", 9),
            ).pack(anchor="w")
            tk.Radiobutton(
                col_r, text="Maintenu (Hold) ou Interrupteur ON/OFF", variable=self.var_mode, value="hold",
                bg=PALETTE["card"], fg="#FFC857", selectcolor=PALETTE["input"], activebackground=PALETTE["card"],
                font=("Segoe UI", 9),
            ).pack(anchor="w", pady=(2, 0))
        else:
            tk.Label(
                f_mode, text="Impulsion (action ponctuelle — non configurable en Hold dans Elite)",
                bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 9),
            ).pack(side="left", padx=4, pady=10)

        foot = tk.Frame(self, bg=PALETTE["bg"])
        foot.pack(fill="x", side="bottom", padx=18, pady=12)
        self.btn_valider = _bouton(foot, "Valider", self._valider, accent=True)
        self.btn_valider.pack(side="right", padx=(8, 0))
        _bouton(foot, "Annuler (Échap)", self._annuler).pack(side="right")

        self._rafraichir_apercu()

    def _verifier_conflits_actuels(self) -> list[dict]:
        if self.bm is None or self.resultat_slot is None or self.resultat_slot.est_vide:
            return []
        conflits = list(self.bm.verifier_conflit_primary(
            self.tag, self.resultat_slot, self.modifs_primary, self.modifs_secondary
        ))
        # Vérifier aussi le conflit direct avec les boutons micro PTT (principal & alternatif Manette Xbox)
        if self.resultat_slot.est_joystick and not self.resultat_slot.modifiers and self.boutons_ptt:
            paire = (self.resultat_slot.device.upper(), self.resultat_slot.key)
            for p_dev, p_key in self.boutons_ptt:
                if (p_dev.upper(), p_key) == paire:
                    conflits.insert(0, {
                        "tag": "__COM_IA__",
                        "nom_fr": "COM IA — Micro PTT",
                        "slot": "Push-To-Talk",
                        "domaine": "Global",
                        "categorie": "Copilote IA",
                        "meme_contexte": True,
                    })
                    break
        return conflits

    def _rafraichir_apercu(self):
        if self.resultat_slot is None or self.resultat_slot.est_vide:
            self.lbl_humain.config(text="(Aucun bouton / touche affecté)", fg=PALETTE["muted"])
            self.lbl_brut.config(text="Code matériel : —")
            self.lbl_conflit.config(text="", fg=PALETTE["muted"])
            self._a_conflit = False
            self.btn_valider.config(text="Valider")
            return

        hum = formater_slot_humain(self.resultat_slot, self.labels)
        self.lbl_humain.config(text=hum, fg="#FFC857" if self.resultat_slot.modifiers else "#7EC8FF")
        self.lbl_brut.config(text=f"Code matériel : {_formater_code_materiel(self.resultat_slot)}")

        conflits = self._verifier_conflits_actuels()
        if conflits:
            self._a_conflit = True
            graves = [c for c in conflits if c.get("meme_contexte", True)]
            if graves:
                details = ", ".join(f"{c['nom_fr']} ({c['slot']})" for c in graves[:3])
                self.lbl_conflit.config(
                    text=f"⚠ CONFLIT dans ce mode : déjà utilisé par {details} !",
                    fg=PALETTE["danger_fg"],
                )
            else:
                details = ", ".join(f"{c['nom_fr']} [{c.get('categorie') or c['domaine']}]" for c in conflits[:3])
                self.lbl_conflit.config(
                    text=f"⚠ Déjà utilisé dans un autre sous-mode : {details} (partage possible).",
                    fg=PALETTE["warn_fg"],
                )
            self.btn_valider.config(text="Garder quand même")
        else:
            self._a_conflit = False
            self.lbl_conflit.config(text="✓ Bouton / touche libre dans ce domaine.", fg=PALETTE["success_fg"])
            self.btn_valider.config(text="Valider")

    def _activer_capture(self):
        if not self.winfo_exists():
            return
        self._capture_active = True
        self._enfonces_capture = []
        self.hotas.reinitialiser_repos_axes()
        self.lbl_etat_ecoute.config(
            text="🔴 EN ÉCOUTE — Appuyez sur 1 bouton HOTAS / Manette Xbox, une palette en butée, un combo SHIFT+bouton ou une touche clavier (Échap = annuler)",
            bg="#2A1C10", fg="#FFC857",
        )
        self.focus_set()

    def _finaliser_capture(self):
        """Appelé dès qu'une capture (bouton, combo ou touche clavier) est terminée."""
        self._capture_active = False
        self._rafraichir_apercu()
        if self._a_conflit:
            self.lbl_etat_ecoute.config(
                text="⚠ Conflit détecté — Choisissez 'Garder quand même', 'Recapturer' ou 'Annuler'.",
                bg="#2D1518", fg="#FF8A8A",
            )
        else:
            # Aucun conflit -> validation et fermeture automatiques (style Elite !)
            self.lbl_etat_ecoute.config(
                text="✓ Bouton libre capturé — Validation...",
                bg="#12281D", fg="#4CE08A",
            )
            self.after(90, self._valider)

    def _sur_hotas_down_thread(self, ev: HotasButtonEvent):
        if not self._capture_active:
            return
        try:
            self.after(0, lambda e=ev: self._traiter_hotas_down(e))
        except Exception:
            pass

    def _sur_hotas_up_thread(self, ev: HotasButtonEvent):
        if not self._capture_active:
            return
        try:
            self.after(0, lambda e=ev: self._traiter_hotas_up(e))
        except Exception:
            pass

    def _traiter_hotas_down(self, ev: HotasButtonEvent):
        if not self._capture_active:
            return
        # Ignorer les axes principaux du manche/gaz (X/Y/Z) pour éviter les captures accidentelles en effleurant le manche
        if ev.key_ed in ("Pos_Joy_XAxis", "Neg_Joy_XAxis", "Pos_Joy_YAxis", "Neg_Joy_YAxis", "Pos_Joy_ZAxis", "Neg_Joy_ZAxis"):
            return
        paire = (ev.device_ed, ev.key_ed)
        if paire not in self._enfonces_capture:
            self._enfonces_capture.append(paire)

        if len(self._enfonces_capture) == 1:
            self.resultat_slot = InputSlot(device=ev.device_ed, key=ev.key_ed, key_raw=ev.key_ed, modifiers=[])
            self._rafraichir_apercu()
            self.lbl_etat_ecoute.config(
                text="⏳ 1er bouton détecté : relâchez pour valider seul, OU appuyez sur un 2e bouton pour un combo SHIFT+bouton !",
                bg="#1C2738", fg="#7EC8FF",
            )
        elif len(self._enfonces_capture) >= 2:
            mod_dev, mod_key = self._enfonces_capture[0]
            main_dev, main_key = self._enfonces_capture[-1]
            self.resultat_slot = InputSlot(
                device=main_dev, key=main_key, key_raw=main_key, modifiers=[(mod_dev, mod_key)]
            )
            self._finaliser_capture()

    def _traiter_hotas_up(self, ev: HotasButtonEvent):
        if not self._capture_active:
            return
        if len(self._enfonces_capture) == 1:
            self._finaliser_capture()

    def _sur_touche_clavier(self, event):
        if str(event.keysym).lower() == "escape":
            self._annuler()
            return
        if not self._capture_active:
            return
        combo = tk_event_vers_combo_ed(event.keysym, event.keycode, event.state)
        if combo is None:
            return
        k_ed, mods = combo
        self.resultat_slot = InputSlot(
            device="Keyboard", key=k_ed, key_raw=k_ed,
            modifiers=[("Keyboard", m) for m in mods],
        )
        self._finaliser_capture()

    def _effacer_slot(self):
        self._capture_active = False
        self.resultat_slot = InputSlot()
        self.lbl_etat_ecoute.config(
            text="Touche effacée — Cliquez sur 'Valider' pour confirmer ou 'Recapturer' pour choisir un bouton.",
            bg="#1B2230", fg=PALETTE["muted"],
        )
        self._rafraichir_apercu()

    def _valider(self):
        if not self.winfo_exists():
            return
        if self._toggle_on_initial is not None:
            self.resultat_toggle_on = (self.var_mode.get() == "toggle")
        else:
            self.resultat_toggle_on = None
        self.valide = True
        self._fermer()

    def _annuler(self):
        self.valide = False
        self._fermer()

    def _fermer(self):
        try:
            self.hotas.retirer_callback_down(self._sur_hotas_down_thread)
            self.hotas.retirer_callback_up(self._sur_hotas_up_thread)
            self.hotas.activer_detection_axes(False)
        except Exception:
            pass
        if self.winfo_exists():
            self.destroy()


# ==============================================================================
# 3. POP-UP ÉDITION <SECONDARY> (CLAVIER + CONFLITS + ORDRES + CRITIQUE)
# ==============================================================================
class EditSecondaryDialog(tk.Toplevel):
    """Édite le raccourci clavier <Secondary>, le(s) ordre(s) vocal(aux) et le verrou Critique."""

    def __init__(
        self,
        parent,
        tag: str,
        meta: dict,
        domaine: str,
        combo_actuel: tuple[str, list[str]] | None,
        ordre_on: str,
        ordre_off: str,
        est_critique: bool,
        binds_manager: BindsManager,
        modifs_sec_en_cours: dict,
        actions_actuelles: list[dict] | None = None,
        toggle_on: bool | None = None,
    ):
        super().__init__(parent)
        nom_fr = nom_commande_ed(meta, tag)
        self.title(f"{tr('Configurer <Secondary> & Voix', 'Configure <Secondary> & Voice')} — {nom_fr}")
        self.resizable(False, False)
        self.configure(bg=PALETTE["bg"])
        self.transient(parent)
        self.grab_set()
        activer_barre_titre_sombre(self)

        self.tag = tag
        self.meta = meta
        self.domaine = domaine
        self.bm = binds_manager
        self.modifs_sec_en_cours = modifs_sec_en_cours
        self.actions_actuelles = actions_actuelles or []
        self.toggle_on = toggle_on
        self.combo_choisi: tuple[str, list[str]] | None = combo_actuel
        self.valide = False
        self._capture_clavier = False

        self.est_bascule_catalogue = bool(meta.get("bascule_on_off", False))
        self.est_bascule = bool(self.est_bascule_catalogue or str(ordre_off or "").strip())
        self.var_ordre_on = tk.StringVar(value=ordre_on)
        self.var_ordre_off = tk.StringVar(value=ordre_off)
        self.var_critique = tk.BooleanVar(value=est_critique)

        hauteur = 545 if self.est_bascule else 510
        self._construire_ui(nom_fr)
        _centrer_sur_parent(self, parent, 700, hauteur)

        self.var_ordre_on.trace_add("write", lambda *_: self._maj_alerte_vocale())
        self.var_ordre_off.trace_add("write", lambda *_: self._maj_alerte_vocale())
        self._maj_alerte_vocale()
        self.bind("<KeyPress>", self._sur_keypress)

    def _construire_ui(self, nom_fr: str):
        # En-tête propre sans troncature
        tk.Label(
            self, text=nom_fr,
            bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 13, "bold"),
            wraplength=660, justify="left", anchor="w",
        ).pack(fill="x", padx=18, pady=(14, 2))

        dom_aff = LIBELLES_DOMAINES.get(self.domaine, self.domaine)
        if self.toggle_on is False:
            mode_badge = tr("Mode Elite : Maintenu / Hold (ON maintient la touche, OFF la relâche)", "Elite Mode: Hold (ON holds key down, OFF releases it)")
            mode_col = "#FFC857"
        elif self.toggle_on is True:
            mode_badge = tr("Mode Elite : Toggle (appui court + protection anti-bascule)", "Elite Mode: Toggle (short press + anti-toggle guard)")
            mode_col = "#7EC8FF"
        elif self.est_bascule_catalogue:
            mode_badge = tr("Mode Elite : Bascule à 2 états (Activation / Désactivation)", "Elite Mode: 2-State Toggle (Enable / Disable)")
            mode_col = "#7EC8FF"
        else:
            mode_badge = tr("Mode Elite : Action ponctuelle (1 seul ordre vocal suffit)", "Elite Mode: Single Action (1 voice command)")
            mode_col = PALETTE["muted"]

        tk.Label(
            self, text=f"{tr('Balise', 'Tag')} : {self.tag}  •  {tr('Domaine', 'Mode')} : {dom_aff}  •  {mode_badge}",
            bg=PALETTE["bg"], fg=mode_col, font=("Segoe UI", 8), anchor="w", wraplength=660, justify="left",
        ).pack(fill="x", padx=18, pady=(0, 6))

        # Bloc 1 : Raccourci clavier <Secondary>
        b1 = tk.Frame(self, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        b1.pack(fill="x", padx=18, pady=4)
        tk.Label(
            b1, text=tr("1. Raccourci clavier <Secondary> (envoyé par Oscar)", "1. <Secondary> Keyboard Shortcut (sent by Oscar)"),
            bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(
            b1, text=CONSEILS_PREFIXES_DOMAINE.get(self.domaine, ""),
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8),
        ).pack(anchor="w", padx=12, pady=(0, 6))

        row_k = tk.Frame(b1, bg=PALETTE["card"])
        row_k.pack(fill="x", padx=12, pady=(0, 6))
        self.lbl_touche = tk.Label(
            row_k, text="", bg="#0E1420", fg="#7EC8FF", font=("Consolas", 11, "bold"),
            padx=12, pady=5, width=22, anchor="w",
        )
        self.lbl_touche.pack(side="left", padx=(0, 8))
        self.btn_cap = _bouton(row_k, tr("⌨ Capturer touche", "⌨ Capture Key"), self._demarrer_capture, accent=True)
        self.btn_cap.pack(side="left", padx=(0, 6))
        _bouton(row_k, tr("⚡ Auto-suggérer", "⚡ Auto-Suggest"), self._auto_suggerer).pack(side="left", padx=(0, 6))
        _bouton(row_k, tr("Vider", "Clear"), self._vider_touche, danger=True).pack(side="left")

        self.lbl_conflit = tk.Label(
            b1, text="", bg=PALETTE["card"], fg=PALETTE["success_fg"],
            font=("Segoe UI", 8, "bold"), anchor="w", wraplength=640, justify="left",
        )
        self.lbl_conflit.pack(fill="x", padx=12, pady=(0, 8))

        # Bloc 2 : Ordre(s) vocal(aux)
        b2 = tk.Frame(self, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        b2.pack(fill="x", padx=18, pady=6)
        hdr2 = tk.Frame(b2, bg=PALETTE["card"])
        hdr2.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(
            hdr2, text=tr("2. Ordre(s) vocal(aux) reconnu(s) par Oscar", "2. Voice Command(s) Recognized by Oscar"),
            bg=PALETTE["card"], fg=PALETTE["text"], font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        sugg = str(self.meta.get("ordre_suggere", "") or "").strip()
        if sugg:
            # Ne proposer le bouton "Suggérer" que s'il n'est pas déjà saisi et ne crée pas de conflit vocal
            deja_present = sugg.lower() in (
                self.var_ordre_on.get().strip().lower(),
                self.var_ordre_off.get().strip().lower(),
            )
            conflit_sugg = verifier_conflit_ordre_unique(
                sugg, self.tag, self.domaine, self.actions_actuelles, self.bm.catalogue
            )
            if not deja_present and not conflit_sugg:
                _bouton(hdr2, f"Suggérer : '{sugg}'", lambda s=sugg: self.var_ordre_on.set(s)).pack(side="right")

        self.g2 = tk.Frame(b2, bg=PALETTE["card"])
        self.g2.pack(fill="x", padx=12, pady=(2, 6))

        lbl_on_txt = tr("Ordre d'activation :", "Activation command:") if self.est_bascule_catalogue else tr("Ordre vocal :", "Voice command:")
        lbl_off_txt = tr("Ordre de désactivation :", "Deactivation command:") if self.est_bascule_catalogue else tr("Synonyme vocal (optionnel) :", "Voice synonym (optional):")
        self.lbl_on = tk.Label(
            self.g2, text=lbl_on_txt, bg=PALETTE["card"], fg="#4CE08A",
            font=("Segoe UI", 9, "bold"), width=24, anchor="w",
        )
        self.lbl_on.grid(row=0, column=0, sticky="w", pady=4)
        tk.Entry(
            self.g2, textvariable=self.var_ordre_on, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["accent"], relief="flat", font=("Segoe UI", 10),
        ).grid(row=0, column=1, sticky="ew", ipady=4, pady=4)

        self.lbl_off = tk.Label(
            self.g2, text=lbl_off_txt, bg=PALETTE["card"], fg="#7EC8FF",
            font=("Segoe UI", 9, "bold"), width=24, anchor="w",
        )
        self.ent_off = tk.Entry(
            self.g2, textvariable=self.var_ordre_off, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["accent"], relief="flat", font=("Segoe UI", 10),
        )
        txt_lien_plus = (
            tr("+ Ajouter un ordre de désactivation (si commande à 2 états)", "+ Add a deactivation command (for 2-state toggle)")
            if self.est_bascule_catalogue
            else tr("+ Ajouter un synonyme vocal (optionnel)", "+ Add a voice synonym (optional)")
        )
        self.btn_plus_off = tk.Button(
            self.g2, text=txt_lien_plus,
            command=self._afficher_champ_off,
            bg=PALETTE["card"], fg=PALETTE["muted"], activeforeground=PALETTE["accent"],
            activebackground=PALETTE["card"], relief="flat", bd=0, cursor="hand2",
            font=("Segoe UI", 8, "underline"), anchor="w",
        )

        if self.est_bascule:
            self.lbl_off.grid(row=1, column=0, sticky="w", pady=4)
            self.ent_off.grid(row=1, column=1, sticky="ew", ipady=4, pady=4)
        else:
            self.btn_plus_off.grid(row=1, column=1, sticky="w", pady=(0, 2))
        self.g2.columnconfigure(1, weight=1)

        self.lbl_alerte_voix = tk.Label(
            b2, text="", bg=PALETTE["card"], fg=PALETTE["warn_fg"],
            font=("Segoe UI", 8, "bold"), anchor="w", wraplength=640, justify="left",
        )
        self.lbl_alerte_voix.pack(fill="x", padx=12, pady=(0, 8))

        # Bloc 3 : Sécurité Critique / Standard (sans aucun débordement)
        b3 = tk.Frame(self, bg=PALETTE["card"], highlightbackground=PALETTE["border"], highlightthickness=1)
        b3.pack(fill="x", padx=18, pady=4)
        row_c = tk.Frame(b3, bg=PALETTE["card"])
        row_c.pack(fill="x", padx=12, pady=(8, 2))
        tk.Checkbutton(
            row_c, text=tr("🔒 Commande CRITIQUE", "🔒 CRITICAL Command"), variable=self.var_critique,
            bg=PALETTE["card"], fg=PALETTE["danger_fg"] if self.meta.get("critique_recommande") else PALETTE["text"],
            selectcolor=PALETTE["input"], activebackground=PALETTE["card"], font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        if self.meta.get("critique_recommande"):
            tk.Label(
                row_c, text=tr("Recommandé pour cette action", "Recommended for this action"),
                bg="#3A1B1F", fg="#FF8A8A", font=("Segoe UI", 8, "bold"), padx=8, pady=2,
            ).pack(side="left", padx=10)
        tk.Label(
            b3,
            text=tr(
                "Si cochée, le cerveau IA refuse de déclencher cette action sur une simple mention, une blague ou un sous-entendu : "
                "il exige un ordre direct, explicite et sans ambiguïté de votre part.",
                "When checked, the AI refuses to trigger this action on casual mentions or jokes and requires a direct, explicit command plus 2-step confirmation.",
            ),
            bg=PALETTE["card"], fg=PALETTE["muted"], font=("Segoe UI", 8),
            wraplength=590, justify="left", anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 8))

        foot = tk.Frame(self, bg=PALETTE["bg"])
        foot.pack(fill="x", side="bottom", padx=18, pady=12)
        _bouton(foot, tr("Valider", "Confirm"), self._valider, accent=True).pack(side="right", padx=(8, 0))
        _bouton(foot, tr("Annuler", "Cancel"), self.destroy).pack(side="right")

        self._rafraichir_touche_et_conflit()

    def _afficher_champ_off(self):
        self.est_bascule = True
        self.btn_plus_off.grid_forget()
        if self.est_bascule_catalogue:
            self.lbl_on.config(text="Ordre d'activation :")
        else:
            self.lbl_on.config(text="Ordre vocal :")
        self.lbl_off.grid(row=1, column=0, sticky="w", pady=4)
        self.ent_off.grid(row=1, column=1, sticky="ew", ipady=4, pady=4)
        self.ent_off.focus_set()

    def _verifier_conflits_voix_courants(self) -> list[dict]:
        conflits = []
        for champ in (self.var_ordre_on.get().strip(), self.var_ordre_off.get().strip()):
            if champ:
                conflits.extend(
                    verifier_conflit_ordre_unique(
                        champ, self.tag, self.domaine, self.actions_actuelles, self.bm.catalogue
                    )
                )
        return conflits

    def _maj_alerte_vocale(self):
        conflits = self._verifier_conflits_voix_courants()
        if not conflits:
            self.lbl_alerte_voix.config(text="")
            return
        erreurs = [c for c in conflits if c["niveau"] == "erreur"]
        c0 = erreurs[0] if erreurs else conflits[0]
        col = PALETTE["danger_fg"] if erreurs else PALETTE["warn_fg"]
        prefix = "⛔ " if erreurs else "⚠ "
        self.lbl_alerte_voix.config(text=prefix + c0["message"], fg=col)

    def _rafraichir_touche_et_conflit(self):
        if self.combo_choisi is None:
            self.lbl_touche.config(text="(Aucune touche)", fg=PALETTE["muted"])
            self.lbl_conflit.config(text="Aucune touche clavier configurée pour Oscar.", fg=PALETTE["warn_fg"])
            return
        k_ed, mods = self.combo_choisi
        txt = formater_slot_clavier_fr(InputSlot(device="Keyboard", key=k_ed, modifiers=[("Keyboard", m) for m in mods]))
        self.lbl_touche.config(text=txt, fg="#7EC8FF")

        conflits = self.bm.verifier_conflit_clavier(self.tag, k_ed, mods, self.modifs_sec_en_cours)
        if conflits:
            details = ", ".join(f"{c['nom_fr']} ({c['slot']}, {c['domaine']})" for c in conflits[:3])
            self.lbl_conflit.config(text=f"⚠ CONFLIT DÉTECTÉ avec : {details}", fg=PALETTE["danger_fg"])
        else:
            self.lbl_conflit.config(text="✓ Touche libre dans ce domaine (aucun conflit Primary / Secondary).", fg=PALETTE["success_fg"])

    def _demarrer_capture(self):
        self._capture_clavier = True
        self.btn_cap.config(text="⏳ Appuyez sur votre combinaison... (Échap = stop)")
        self.focus_set()

    def _sur_keypress(self, event):
        if not self._capture_clavier:
            return
        if str(event.keysym).lower() == "escape":
            self._capture_clavier = False
            self.btn_cap.config(text="⌨ Capturer touche")
            return
        combo = tk_event_vers_combo_ed(event.keysym, event.keycode, event.state)
        if combo is None:
            return
        self.combo_choisi = combo
        self._capture_clavier = False
        self.btn_cap.config(text="⌨ Capturer touche")
        self._rafraichir_touche_et_conflit()

    def _auto_suggerer(self):
        sugg = self.bm.suggerer_touche_secondary(self.tag, self.modifs_sec_en_cours)
        if sugg:
            self.combo_choisi = sugg
            self._rafraichir_touche_et_conflit()
        else:
            dialogue_choix_sombre(
                self,
                titre="Auto-suggestion",
                entete="⚠ Aucune touche libre",
                message="Aucune touche libre trouvée dans le pool automatique.",
                boutons=[("ok", "Fermer", "accent")],
                couleur_entete=PALETTE["warn_fg"],
                largeur=460,
            )

    def _vider_touche(self):
        self.combo_choisi = None
        self._rafraichir_touche_et_conflit()

    def _valider(self):
        # 1. Vérification conflit clavier (dialogue sombre centré IA_Elite)
        if self.combo_choisi is not None:
            conflits = self.bm.verifier_conflit_clavier(self.tag, self.combo_choisi[0], self.combo_choisi[1], self.modifs_sec_en_cours)
            if conflits:
                details = "\n".join(f"  • {c['nom_fr']} ({c['slot']}, {LIBELLES_DOMAINES.get(c['domaine'], c['domaine'])})" for c in conflits)
                rep = dialogue_choix_sombre(
                    self,
                    titre="Conflit de raccourci clavier",
                    entete="⚠ Cette combinaison clavier est déjà utilisée",
                    message=f"Déjà assignée à :\n\n{details}\n\nVoulez-vous quand même conserver ce raccourci ?",
                    boutons=[("oui", "Garder quand même", "accent"), (None, "Modifier", "normal")],
                    couleur_entete="#FFC857",
                    largeur=540,
                )
                if rep != "oui":
                    return

        # 2. Vérification conflit / proximité vocale (Niveau 2) dans le même mode (+ Général)
        conflits_voix = self._verifier_conflits_voix_courants()
        if conflits_voix:
            details_v = "\n".join(f"  • {c['message']}" for c in conflits_voix[:5])
            rep_v = dialogue_choix_sombre(
                self,
                titre="Alerte d'ordre vocal similaire",
                entete="⚠ Risque de confusion vocale détecté dans ce mode",
                message=f"{details_v}\n\nVoulez-vous quand même conserver cet ordre vocal ?",
                boutons=[("oui", "Conserver quand même", "accent"), (None, "Modifier l'ordre", "normal")],
                couleur_entete="#FFC857",
                largeur=560,
            )
            if rep_v != "oui":
                return

        self.valide = True
        self.destroy()


# ==============================================================================
# 4. FENÊTRE PRINCIPALE : ATELIER COMMANDES & BINDS (5 ONGLETS x 2 SOUS-ONGLETS)
# ==============================================================================
class BindsEditorWindow(tk.Toplevel):
    """Atelier graphique complet 5 onglets (Général, Vaisseau, VRS, À pied, Caméra) x 2 sous-onglets."""

    def __init__(self, parent=None, ptt_config_override: dict | None = None):
        if parent is None:
            self._root_autonome = tk.Tk()
            self._root_autonome.withdraw()
            super().__init__(self._root_autonome)
        else:
            self._root_autonome = None
            super().__init__(parent)
        self._ptt_config_override = dict(ptt_config_override) if ptt_config_override is not None else None

        self.title(f"IA_Elite {APP_VERSION_COURTE} — {tr('Atelier Commandes & Binds Elite Dangerous', 'Bindings & Commands Workshop')}")
        self.minsize(980, 620)
        self.configure(bg=PALETTE["bg"])
        activer_barre_titre_sombre(self)
        _configurer_style_sombre_ttk(self)

        # Données métier
        self.bm = BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
        self.actions: list[dict] = charger_actions_ed(FICHIER_ACTIONS_ED)
        self.labels: dict = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        self.hotas = HotasListener()
        self.hotas.demarrer()

        # Modifications en attente avant clic "Enregistrer & Appliquer"
        self.modifs_primary: dict[str, InputSlot | None] = {}
        self.modifs_secondary: dict[str, tuple[str, list[str]] | None] = {}
        self.modifs_toggle_on: dict[str, bool] = {}
        self._tags_actions_modifies: set[str] = set()
        self._actions_modifiees = False

        # Index UI
        self._pages_onglets: dict[str, tk.Frame] = {}
        self._trees_primary: dict[str, ttk.Treeview] = {}
        self._trees_secondary: dict[str, ttk.Treeview] = {}
        self._alertes_voix_par_tag: dict[str, list[dict]] = {}
        self._alertes_voix_globales: list[dict] = []
        self._tags_conflit_ptt: set[str] = set()
        self._conflits_primary_par_tag: dict[str, list[dict]] = {}
        self._conflits_clavier_par_tag: dict[str, list[dict]] = {}
        self.var_recherche = tk.StringVar()
        self.var_filtre_etat = tk.StringVar(value="toutes")  # toutes | assignees | non_assignees | touches_manquantes | conflits

        self._construire_ui()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        _centrer_sur_parent(self, parent, min(1200, max(980, sw - 80)), min(760, max(620, sh - 100)))
        self._rafraichir_tous_les_arbres()
        self.protocol("WM_DELETE_WINDOW", self._fermer)

    # ------------------------------------------------------------------
    # Construction de l'interface
    # ------------------------------------------------------------------
    def _construire_ui(self):
        hdr = tk.Frame(self, bg=PALETTE["sidebar"])
        hdr.pack(fill="x")
        top_r = tk.Frame(hdr, bg=PALETTE["sidebar"])
        top_r.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(
            top_r, text=tr("Atelier Commandes & Binds Elite Dangerous", "Bindings & Commands Workshop"),
            bg=PALETTE["sidebar"], fg=PALETTE["accent"], font=("Segoe UI", 13, "bold"),
        ).pack(side="left")
        _bouton(top_r, tr("🎮 Nommer périphériques & boutons HOTAS", "🎮 Rename HOTAS & Gamepad Buttons"), self._ouvrir_nommage_hotas, accent=True).pack(side="right")
        _bouton(top_r, tr("🖼️ Générer mes fiches mémo", "🖼️ Generate Cheat Sheet Cards"), self._generer_fiches_memo).pack(side="right", padx=(0, 8))

        self.lbl_presets = tk.Label(
            hdr, text="", bg=PALETTE["sidebar"], fg=PALETTE["muted"], font=("Segoe UI", 9),
            anchor="w", justify="left", wraplength=1040,
        )
        self.lbl_presets.pack(fill="x", padx=14, pady=(0, 8))
        self._maj_bandeau_presets()
        tk.Frame(self, bg=PALETTE["accent"], height=2).pack(fill="x")

        # Barre d'outils (Recherche + Filtre 4 états + Actions rapides)
        tools = tk.Frame(self, bg=PALETTE["bg"])
        tools.pack(fill="x", padx=14, pady=(8, 4))
        tk.Label(tools, text=tr("Filtrer :", "Filter:"), bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 9)).pack(side="left")
        ent_s = tk.Entry(
            tools, textvariable=self.var_recherche, bg=PALETTE["input"], fg=PALETTE["text"],
            insertbackground=PALETTE["accent"], relief="flat", width=18, font=("Segoe UI", 9),
        )
        ent_s.pack(side="left", padx=(6, 10), ipady=3)
        self.var_recherche.trace_add("write", lambda *_: self._rafraichir_tous_les_arbres())

        # Sélecteur d'état 5 modes (valable en <Primary> ET en <Secondary>)
        for val_f, lbl_f in (
            ("toutes", tr("Toutes", "All")),
            ("assignees", tr("Assignées", "Bound")),
            ("non_assignees", tr("Non assignées", "Unbound")),
            ("touches_manquantes", tr("Touches manquantes", "Missing Keys")),
            ("conflits", tr("⚠ Conflits", "⚠ Conflicts")),
        ):
            tk.Radiobutton(
                tools, text=lbl_f, variable=self.var_filtre_etat, value=val_f,
                command=self._rafraichir_tous_les_arbres,
                bg=PALETTE["bg"], fg="#FFC857" if val_f == "conflits" else PALETTE["text"],
                selectcolor=PALETTE["input"],
                activebackground=PALETTE["bg"], font=("Segoe UI", 8),
            ).pack(side="left", padx=(0, 6))

        self.btn_conflits_voix = _bouton(tools, tr("🔍 Conflits vocaux", "🔍 Voice Conflicts"), self._verifier_conflits_vocaux)
        self.btn_conflits_voix.pack(side="right", padx=(6, 0))
        self.btn_auto_remplir = _bouton(tools, tr("⚡ Compléter touches (0)", "⚡ Complete Keys (0)"), self._auto_remplir_secondary_vides)
        self.btn_auto_remplir.pack(side="right", padx=(6, 0))

        # Pied de fenêtre empaqueté AVANT le Notebook (expand=True) pour rester toujours visible
        foot = tk.Frame(self, bg=PALETTE["sidebar"])
        foot.pack(fill="x", side="bottom")
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", side="bottom")
        self.lbl_statut_modifs = tk.Label(
            foot, text=tr("Tout est synchronisé.", "All changes synchronized."), bg=PALETTE["sidebar"], fg=PALETTE["success_fg"],
            font=("Segoe UI", 9), anchor="w",
        )
        self.lbl_statut_modifs.pack(side="left", padx=16, pady=12, fill="x", expand=True)
        self.btn_enregistrer = _bouton(foot, tr("💾 Enregistrer & Appliquer", "💾 Save & Apply"), self._enregistrer_et_appliquer, accent=True)
        self.btn_enregistrer.pack(side="right", padx=(6, 14), pady=10)
        _bouton(foot, tr("↻ Recharger les .binds", "↻ Reload .binds"), self._recharger_tout).pack(side="right", padx=(6, 0), pady=10)
        _bouton(foot, tr("Fermer", "Close"), self._fermer).pack(side="right", padx=(6, 0), pady=10)

        # 5 onglets principaux : Général, Vaisseau, VRS, À pied, Caméra
        self.nb_domaines = ttk.Notebook(self, style="V19.TNotebook")
        self.nb_domaines.pack(fill="both", expand=True, padx=14, pady=4)

        for onglet_code, onglet_titre in ONGLETS_UI:
            page_dom = tk.Frame(self.nb_domaines, bg=PALETTE["bg"])
            self._pages_onglets[onglet_code] = page_dom
            self.nb_domaines.add(page_dom, text=f"  {onglet_titre}  ")

            sub_nb = ttk.Notebook(page_dom, style="Sub.TNotebook")
            sub_nb.pack(fill="both", expand=True, pady=(6, 0))

            tab_pri = tk.Frame(sub_nb, bg=PALETTE["bg"])
            sub_nb.add(tab_pri, text=tr("  🎮 Commandes <Primary> (HOTAS / Joueur)  ", "  🎮 <Primary> Controls (HOTAS / Player)  "))
            self._construire_sous_onglet_primary(tab_pri, onglet_code)

            tab_sec = tk.Frame(sub_nb, bg=PALETTE["bg"])
            sub_nb.add(tab_sec, text=tr("  🎙 Commandes <Secondary> (IA_Elite / Voix)  ", "  🎙 <Secondary> Controls (IA_Elite / Voice)  "))
            self._construire_sous_onglet_secondary(tab_sec, onglet_code)

        # 6e onglet : Éditeur visuel de Macros Vocales (PIP, Checklists, séquences multi-étapes)
        self.page_macros = MacrosEditorFrame(
            self.nb_domaines,
            bm=self.bm,
            get_modifs_secondary=lambda: self.modifs_secondary,
            on_appliquer_secondary=self._appliquer_touches_depuis_macros,
            on_modifie=self._maj_statut_modifs,
        )
        self.nb_domaines.add(self.page_macros, text="  ⚡ Macros  ")

    def _appliquer_touches_depuis_macros(self, ajouts: dict[str, tuple[str, list[str]]]):
        """Applique les touches <Secondary> proposées par l'onglet ⚡ Macros dans les modifications de l'Atelier."""
        if not ajouts:
            return
        for tag, combo in ajouts.items():
            self.modifs_secondary[tag] = combo
        self._rafraichir_tous_les_arbres()
        if hasattr(self, "page_macros"):
            self.page_macros.rafraichir_statut_touches()

    def _construire_sous_onglet_primary(self, parent, onglet_code: str):
        bar = tk.Frame(parent, bg=PALETTE["bg"])
        bar.pack(fill="x", pady=(6, 4))
        tk.Label(
            bar,
            text=tr(
                "💡 Double-cliquez sur une commande pour capturer en direct son bouton HOTAS (1 bouton ou combo SHIFT+bouton), sa touche clavier ou son mode Toggle/Maintenu.",
                "💡 Double-click any control to capture its HOTAS/Gamepad button (single or SHIFT+button combo), keyboard key, or Toggle/Hold mode.",
            ),
            bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        tw = tk.Frame(parent, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True)
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        tree = ttk.Treeview(
            tw, columns=("cat", "nom", "code", "humain", "mode"), show="headings",
            style="V19.Treeview", yscrollcommand=sb.set,
        )
        tree.heading("cat", text=tr("Mode Elite", "Elite Mode") if onglet_code == "Camera" else tr("Catégorie", "Category"))
        tree.heading("nom", text=tr("Commande Elite", "Elite Control"))
        tree.heading("code", text=tr("Code matériel (.binds)", "Hardware Code (.binds)"))
        tree.heading("humain", text=tr("Nom personnalisé", "Custom Name"))
        tree.heading("mode", text="Mode")
        tree.column("cat", width=135, minwidth=100, stretch=False)
        tree.column("nom", width=230, minwidth=150, stretch=True)
        tree.column("code", width=220, minwidth=140, stretch=True)
        tree.column("humain", width=230, minwidth=140, stretch=True)
        tree.column("mode", width=120, minwidth=90, stretch=False)
        tree.tag_configure("modifie", foreground="#4CE08A")
        tree.tag_configure("conflit_ptt", foreground="#FF7B54")
        tree.tag_configure("hold", foreground="#FFC857")
        tree.tag_configure("vide", foreground="#687488")
        tree.pack(side="left", fill="both", expand=True)
        sb.config(command=tree.yview)
        tree.bind("<Double-1>", lambda _e, o=onglet_code: self._editer_primary_selection(o))
        self._trees_primary[onglet_code] = tree

    def _construire_sous_onglet_secondary(self, parent, onglet_code: str):
        bar = tk.Frame(parent, bg=PALETTE["bg"])
        bar.pack(fill="x", pady=(6, 4))
        left_b = tk.Frame(bar, bg=PALETTE["bg"])
        left_b.pack(side="left", fill="x", expand=True)
        tk.Label(
            left_b,
            text=tr("💡 Double-cliquez sur une ligne pour configurer la touche <Secondary> et l'ordre vocal.", "💡 Double-click any row to configure its <Secondary> key and voice command."),
            bg=PALETTE["bg"], fg=PALETTE["accent"], font=("Segoe UI", 9, "bold"), anchor="w",
        ).pack(anchor="w")
        tk.Label(
            left_b, text=CONSEILS_PREFIXES_DOMAINE.get(onglet_code, ""),
            bg=PALETTE["bg"], fg=PALETTE["muted"], font=("Segoe UI", 8), anchor="w",
        ).pack(anchor="w")
        _bouton(bar, tr("🔒 Critique / Standard", "🔒 Critical / Standard"), lambda o=onglet_code: self._basculer_critique_selection(o)).pack(side="right", padx=(6, 0))

        tw = tk.Frame(parent, bg=PALETTE["card"])
        tw.pack(fill="both", expand=True)
        sb = tk.Scrollbar(tw)
        sb.pack(side="right", fill="y")
        tree = ttk.Treeview(
            tw, columns=("touche", "ordre", "secu"), show="tree headings",
            style="V19.Treeview", yscrollcommand=sb.set,
        )
        tree.heading("#0", text=tr("Commande Elite", "Elite Control"))
        tree.heading("touche", text=tr("Touche <Secondary>", "<Secondary> Key"))
        tree.heading("ordre", text=tr("Ordre vocal associé (IA_Elite)", "Voice Command (IA_Elite)"))
        tree.heading("secu", text=tr("Sécurité", "Safety"))
        tree.column("#0", width=300, minwidth=180, stretch=True)
        tree.column("touche", width=165, minwidth=120, stretch=False)
        tree.column("ordre", width=340, minwidth=180, stretch=True)
        tree.column("secu", width=110, minwidth=85, stretch=False)
        tree.tag_configure("parent_ok", foreground=PALETTE["text"])
        tree.tag_configure("parent_manque", foreground="#FFC857")
        tree.tag_configure("parent_conflit_voix", foreground="#FFB347")
        tree.tag_configure("parent_critique", foreground="#FF6B6B")
        tree.tag_configure("parent_inactif", foreground="#687488")
        tree.tag_configure("sub_on", foreground="#4CE08A")
        tree.tag_configure("sub_off", foreground="#7EC8FF")
        tree.pack(side="left", fill="both", expand=True)
        sb.config(command=tree.yview)
        tree.bind("<Double-1>", lambda _e, o=onglet_code: self._sur_double_clic_secondary(o))
        self._trees_secondary[onglet_code] = tree

    # ------------------------------------------------------------------
    # Lecture / écriture helpers sur l'état en mémoire
    # ------------------------------------------------------------------
    def _domaine_reel_tag(self, tag: str) -> str:
        meta = self.bm.catalogue.get(tag, {})
        if meta.get("domaine"):
            return str(meta["domaine"])
        return SECTION_VERS_DOMAINE[deduire_section_preset_tag(tag, self.bm.catalogue)]

    def _compter_touches_manquantes_voix(self) -> list[tuple[str, str]]:
        """Retourne la liste [(tag, ordre), ...] des commandes vocales actives sans <Secondary>."""
        vus: set[str] = set()
        manquants: list[tuple[str, str]] = []
        for a in self.actions:
            if not a.get("actif", True):
                continue
            ordre = str(a.get("ordre", "")).strip()
            for _dom, tag in (a.get("tags") or {}).items():
                if tag in vus:
                    continue
                if self._combo_secondary_effectif(tag) is None:
                    vus.add(tag)
                    manquants.append((tag, ordre))
        return manquants

    def _maj_bandeau_presets(self):
        presets = self.bm.resume_presets_actifs()
        if not presets:
            self.lbl_presets.config(text="⚠ Aucun fichier .binds actif détecté dans StartPreset.4.start.", fg=PALETTE["danger_fg"])
            return
        morceaux = []
        for p in presets:
            statut = (
                tr("Géré IA_Elite ✓ (.bak + màj directe)", "Managed by IA_Elite ✓ (.bak + direct update)")
                if p["gere_ia_elite"]
                else tr("Original Elite (une copie _IA_Elite sera créée)", "Original Elite (an _IA_Elite copy will be created)")
            )
            morceaux.append(f"{p['nom_fichier']} [{', '.join(p['domaines'])}] — {statut}")
        self.lbl_presets.config(text=tr("Profil(s) actif(s) : ", "Active profile(s): ") + "   |   ".join(morceaux), fg=PALETTE["muted"])

    def _resume_action_enregistrement_court(self) -> str:
        presets = self.bm.resume_presets_actifs()
        if not presets:
            return ""
        tous_geres = all(p["gere_ia_elite"] for p in presets)
        aucun_gere = all(not p["gere_ia_elite"] for p in presets)
        if tous_geres:
            return "Màj directe du profil _IA_Elite (+ .bak)"
        if aucun_gere:
            return "Création d'une copie _IA_Elite (original intact)"
        return "Copie _IA_Elite ou màj directe selon le mode"

    def _macros_modifiees(self) -> bool:
        return bool(hasattr(self, "page_macros") and self.page_macros.est_modifie())

    def _maj_statut_modifs(self):
        n_pri = len(set(self.modifs_primary.keys()) | set(self.modifs_toggle_on.keys()))
        n_sec = len(self.modifs_secondary)
        n_voix = len(self._tags_actions_modifies)
        has_macros = self._macros_modifiees()

        parties = []
        if n_pri:
            parties.append(f"{n_pri} <Primary>")
        if n_sec:
            parties.append(f"{n_sec} <Secondary>")
        if n_voix:
            parties.append(f"{n_voix} ordre(s) vocal(aux)")
        elif self._actions_modifiees:
            parties.append("ordres vocaux modifiés")
        if has_macros:
            parties.append("macros modifiées")

        if parties:
            info_dest = self._resume_action_enregistrement_court()
            suffix = f"  →  {info_dest}" if (n_pri or n_sec) and info_dest else ""
            self.lbl_statut_modifs.config(
                text=f"● En attente : {' • '.join(parties)}{suffix}",
                fg=PALETTE["warn_fg"],
            )
            self.btn_enregistrer.config(state="normal")
        else:
            self.lbl_statut_modifs.config(text="✓ Tout est synchronisé.", fg=PALETTE["success_fg"])
            self.btn_enregistrer.config(state="disabled")

        # Mettre à jour le compteur sur le bouton Auto-remplir
        n_manq = len(self._compter_touches_manquantes_voix())
        self.btn_auto_remplir.config(
            text=f"⚡ Compléter touches ({n_manq})",
            state="normal" if n_manq > 0 else "disabled",
        )

        # Mettre à jour le compteur sur le bouton Conflits (vocaux + PTT + doublons <Primary> + clavier <Secondary>)
        n_conf_voix = len(self._alertes_voix_globales)
        n_conf_ptt = len(self._tags_conflit_ptt)
        n_conf_primary = len(self._conflits_primary_par_tag)
        n_conf_clavier = len(self._conflits_clavier_par_tag)
        n_conf_tot = n_conf_voix + n_conf_ptt + n_conf_primary + n_conf_clavier
        if n_conf_tot > 0:
            self.btn_conflits_voix.config(text=f"⚠ Conflits ({n_conf_tot})", fg="#FFC857")
        else:
            self.btn_conflits_voix.config(text="✓ Conflits (0)", fg=PALETTE["success_fg"])

        # Afficher un badge ⚠ directement sur le titre de chaque onglet contenant une alerte vocale, PTT, Primary ou clavier
        onglets_en_alerte: set[str] = set()
        for tag_al in (
            set(self._alertes_voix_par_tag.keys())
            | self._tags_conflit_ptt
            | set(self._conflits_primary_par_tag.keys())
            | set(self._conflits_clavier_par_tag.keys())
        ):
            meta_al = self.bm.catalogue.get(tag_al, {})
            if meta_al:
                onglets_en_alerte.add(_onglet_ui_pour_meta(meta_al))
        for onglet_code, onglet_titre in ONGLETS_UI:
            page = self._pages_onglets.get(onglet_code)
            if page is not None:
                badge = " ⚠" if onglet_code in onglets_en_alerte else ""
                self.nb_domaines.tab(page, text=f"  {onglet_titre}{badge}  ")

    def _slot_primary_effectif(self, tag: str) -> InputSlot:
        if tag in self.modifs_primary:
            return self.modifs_primary[tag] or InputSlot()
        entry = self.bm.obtenir_entry(tag)
        return entry.primary if entry else InputSlot()

    def _combo_secondary_effectif(self, tag: str) -> tuple[str, list[str]] | None:
        if tag in self.modifs_secondary:
            return self.modifs_secondary[tag]
        entry = self.bm.obtenir_entry(tag)
        if entry and entry.secondary.est_clavier:
            mods = [k for d, k in entry.secondary.modifiers if d == "Keyboard" and k]
            return (entry.secondary.key, mods)
        return None

    def _toggle_on_effectif(self, tag: str) -> bool | None:
        if tag in self.modifs_toggle_on:
            return self.modifs_toggle_on[tag]
        entry = self.bm.obtenir_entry(tag)
        return entry.toggle_on if entry else None

    def _trouver_ordres_pour_tag(self, tag: str, domaine: str) -> tuple[str, str, bool]:
        """Retourne (ordre_activation, ordre_desactivation, est_critique) depuis self.actions."""
        on_txt = ""
        off_txt = ""
        est_crit = False
        prefixes_off = (
            "enlève", "enleve", "ferme", "masque", "désactiver", "desactiver",
            "eteindre", "éteindre", "supprimer", "rentrer", "ranger", "quitter", "retirer", "couper",
        )
        for a in self.actions:
            if not a.get("actif", True):
                continue
            tags_map = a.get("tags") or {}
            if tag not in tags_map.values():
                continue
            if a.get("critique"):
                est_crit = True
            ec = a.get("etat_cible")
            ordre = str(a.get("ordre", "")).strip()
            if not ordre:
                continue
            if ec is False:
                if not off_txt:
                    off_txt = ordre
            elif ec is True:
                if not on_txt:
                    on_txt = ordre
            else:
                low = ordre.lower()
                if any(low.startswith(p) for p in prefixes_off):
                    if not off_txt:
                        off_txt = ordre
                    elif not on_txt:
                        on_txt = ordre
                elif not on_txt:
                    on_txt = ordre
                elif not off_txt:
                    off_txt = ordre
        # Si un seul ordre et classé par erreur en off_txt seul (ex: "Ranger Arme"), le remonter en on_txt
        if not on_txt and off_txt:
            on_txt, off_txt = off_txt, ""
        return on_txt, off_txt, est_crit

    def _appliquer_ordres_pour_tag(self, tag: str, domaine: str, ordre_on: str, ordre_off: str, est_critique: bool):
        """Met à jour proprement self.actions pour les ordres d'activation / désactivation d'un tag."""
        ordre_on = ordre_on.strip()
        ordre_off = ordre_off.strip()

        nouvelles: list[dict] = []
        on_place = False
        off_place = False
        for a in self.actions:
            tags_map = a.get("tags") or {}
            if tag not in tags_map.values():
                nouvelles.append(a)
                continue
            if len(tags_map) > 1:
                ordre_existant = str(a.get("ordre", "")).strip()
                if a.get("etat_cible") is False:
                    if ordre_off and ordre_off == ordre_existant:
                        # Même ordre conservé : on reste sur l'entrée partagée multi-modes
                        a["critique"] = est_critique
                        nouvelles.append(a)
                        off_place = True
                    else:
                        # Ordre modifié ou supprimé pour CE domaine : détacher ce domaine sans écraser les autres modes !
                        tags_map.pop(domaine, None)
                        if tags_map:
                            nouvelles.append(a)
                else:
                    if ordre_on and ordre_on == ordre_existant:
                        a["critique"] = est_critique
                        nouvelles.append(a)
                        on_place = True
                    else:
                        tags_map.pop(domaine, None)
                        if tags_map:
                            nouvelles.append(a)
            else:
                continue

        if ordre_on and not on_place:
            nouvelles.append({
                "id": f"custom_{tag.lower()}_on",
                "ordre": ordre_on,
                "tags": {domaine: tag},
                "etat_cible": True if ordre_off else None,
                "type_appui": "tap",
                "critique": est_critique,
                "actif": True,
            })
        if ordre_off and not off_place:
            nouvelles.append({
                "id": f"custom_{tag.lower()}_off",
                "ordre": ordre_off,
                "tags": {domaine: tag},
                "etat_cible": False,
                "type_appui": "tap",
                "critique": est_critique,
                "actif": True,
            })

        self.actions = nouvelles
        self._actions_modifiees = True
        self._tags_actions_modifies.add(tag)

    def _lire_boutons_ptt_actifs(self) -> list[tuple[str, str]]:
        """Lit les boutons HOTAS / Manette PTT actifs (override mémoire Paramétreur ou config_oscar.json)."""
        res: list[tuple[str, str]] = []
        try:
            if self._ptt_config_override is not None:
                ptt = self._ptt_config_override
            elif FICHIER_CONFIG.is_file():
                cfg = json.loads(FICHIER_CONFIG.read_text(encoding="utf-8"))
                ptt = cfg.get("ptt") or {}
            else:
                ptt = {}
            if ptt.get("hotas_actif", True):
                for suf in ("", "_2"):
                    k = str(ptt.get(f"hotas_key{suf}") or "").strip()
                    d = str(ptt.get(f"hotas_device{suf}") or "").strip()
                    mk = str(ptt.get(f"hotas_modifier_key{suf}") or "").strip()
                    if d and k and not mk:
                        res.append((d, k))
        except Exception:
            pass
        return res

    def _recalculer_alertes_voix(self):
        """Recalcule les conflits vocaux par domaine (Niveau 1) et les conflits PTT sur <Primary>."""
        self._alertes_voix_globales = analyser_conflits_ordres(self.actions, self.bm.catalogue)
        par_tag: dict[str, list[dict]] = {}
        for al in self._alertes_voix_globales:
            for t in (al.get("tags_1") or []) + (al.get("tags_2") or []):
                par_tag.setdefault(t, []).append(al)
        self._alertes_voix_par_tag = par_tag

        # Détecter toutes les commandes <Primary> du catalogue qui partagent directement un bouton PTT (principal ou alternatif)
        conflits_ptt: set[str] = set()
        ptt_paires = [(d.upper(), k) for d, k in self._lire_boutons_ptt_actifs()]
        if ptt_paires:
            for tag in self.bm.catalogue.keys():
                slot_p = self._slot_primary_effectif(tag)
                if slot_p.est_joystick and not slot_p.modifiers:
                    if (slot_p.device.upper(), slot_p.key) in ptt_paires:
                        conflits_ptt.add(tag)
        self._tags_conflit_ptt = conflits_ptt

        # Détecter les vrais doublons <Primary> HOTAS / Manette / Clavier dans un même contexte actif
        conflits_primary: dict[str, list[dict]] = {}
        for tag in self.bm.catalogue.keys():
            slot_p = self._slot_primary_effectif(tag)
            if slot_p.est_vide:
                continue
            c_list = [
                c for c in self.bm.verifier_conflit_primary(tag, slot_p, self.modifs_primary, self.modifs_secondary)
                if c.get("meme_contexte", True) and c.get("slot") == "Primary"
            ]
            if c_list:
                conflits_primary[tag] = c_list
        self._conflits_primary_par_tag = conflits_primary

        # Détecter les vrais conflits de touches clavier <Secondary> (hors sous-modes exclusifs ACS/DSS/Caméra/UI)
        conflits_clavier: dict[str, list[dict]] = {}
        for tag, meta in self.bm.catalogue.items():
            if not meta.get("pilotable_voix", True):
                continue
            combo_s = self._combo_secondary_effectif(tag)
            if not combo_s:
                continue
            c_list = self.bm.verifier_conflit_clavier(tag, combo_s[0], combo_s[1], self.modifs_secondary)
            if c_list:
                conflits_clavier[tag] = c_list
        self._conflits_clavier_par_tag = conflits_clavier

    # ------------------------------------------------------------------
    # Rafraîchissement des 5 x 2 tableaux
    # ------------------------------------------------------------------
    def _rafraichir_tous_les_arbres(self):
        self._recalculer_alertes_voix()
        filtre_txt = self.var_recherche.get().strip().lower()
        filtre_etat = self.var_filtre_etat.get()

        for onglet_code, _ in ONGLETS_UI:
            tree_p = self._trees_primary[onglet_code]
            tree_s = self._trees_secondary[onglet_code]
            tree_p.delete(*tree_p.get_children())
            tree_s.delete(*tree_s.get_children())

            tags_onglet = [
                (tag, meta)
                for tag, meta in self.bm.catalogue.items()
                if _onglet_ui_pour_meta(meta) == onglet_code
            ]
            tags_onglet.sort(key=lambda x: (
                x[1].get("domaine", "") if onglet_code == "Camera" else x[1].get("categorie", ""),
                x[1].get("nom_fr", ""),
            ))

            for tag, meta in tags_onglet:
                nom_fr = nom_commande_ed(meta, tag)
                dom_reel = self._domaine_reel_tag(tag)
                cat_aff = LIBELLES_DOMAINES.get(dom_reel, dom_reel) if onglet_code == "Camera" else categorie_commande_ed(meta)

                # --- 1. Ligne <Primary> ---
                slot_p = self._slot_primary_effectif(tag)
                est_assigne_p = not slot_p.est_vide
                est_conflit_ptt = tag in self._tags_conflit_ptt
                conflits_p_tag = self._conflits_primary_par_tag.get(tag, [])
                a_conflit_p = est_conflit_ptt or bool(conflits_p_tag)
                if not (
                    (filtre_etat == "assignees" and not est_assigne_p)
                    or (filtre_etat in ("non_assignees", "touches_manquantes") and est_assigne_p)
                    or (filtre_etat == "conflits" and not a_conflit_p)
                ):
                    code_mat = _formater_code_materiel(slot_p)
                    nom_hum = formater_slot_humain(slot_p, self.labels) if est_assigne_p else "—"
                    if est_conflit_ptt and conflits_p_tag:
                        nom_hum = f"⚠ PTT + Doublon · {nom_hum}"
                    elif est_conflit_ptt:
                        nom_hum = f"⚠ PTT · {nom_hum}"
                    elif conflits_p_tag:
                        nom_hum = f"⚠ Doublon · {nom_hum}"
                    tog = self._toggle_on_effectif(tag)
                    mode_txt = "Toggle" if tog is True else (tr("Maintenu (Hold)", "Hold") if tog is False else tr("Impulsion", "Momentary"))

                    if not filtre_txt or any(filtre_txt in s.lower() for s in (cat_aff, nom_fr, tag, code_mat, nom_hum)):
                        t_tag = (
                            "conflit_ptt" if a_conflit_p
                            else "modifie" if (tag in self.modifs_primary or tag in self.modifs_toggle_on)
                            else "hold" if tog is False
                            else ("vide" if not est_assigne_p else "")
                        )
                        tree_p.insert("", "end", iid=tag, values=(cat_aff, nom_fr, code_mat, nom_hum, mode_txt), tags=(t_tag,) if t_tag else ())

                # --- 2. Tableau <Secondary> (uniquement commandes pilotables à la voix) ---
                if not meta.get("pilotable_voix", True):
                    continue
                ordre_on, ordre_off, est_crit = self._trouver_ordres_pour_tag(tag, dom_reel)
                combo_s = self._combo_secondary_effectif(tag)
                est_assigne_s = bool(ordre_on or ordre_off)
                alertes_tag = self._alertes_voix_par_tag.get(tag, [])
                conflits_clav_tag = self._conflits_clavier_par_tag.get(tag, [])

                if filtre_etat == "assignees" and not est_assigne_s:
                    continue
                if filtre_etat == "non_assignees" and est_assigne_s:
                    continue
                if filtre_etat == "touches_manquantes" and not (est_assigne_s and combo_s is None):
                    continue
                if filtre_etat == "conflits" and not (alertes_tag or conflits_clav_tag):
                    continue

                touche_txt = (
                    formater_slot_clavier_fr(InputSlot(device="Keyboard", key=combo_s[0], modifiers=[("Keyboard", m) for m in combo_s[1]]))
                    if combo_s else tr("(Aucune touche)", "(No key)")
                )
                if conflits_clav_tag and combo_s:
                    touche_txt = f"⚠ {touche_txt}"
                secu_txt = tr("🔒 Critique", "🔒 Critical") if est_crit else "Standard"
                badge_alerte = "⚠ " if alertes_tag else ""

                if ordre_on and ordre_off:
                    resume_ordre = f"{badge_alerte}{ordre_on}  /  {ordre_off}"
                elif ordre_on:
                    resume_ordre = f"{badge_alerte}{ordre_on}"
                else:
                    resume_ordre = tr("(Non activée à la voix)", "(Voice disabled)")

                if filtre_txt and not any(filtre_txt in s.lower() for s in (cat_aff, nom_fr, tag, touche_txt, ordre_on, ordre_off)):
                    continue

                if est_crit:
                    p_tag = "parent_critique"
                elif alertes_tag or conflits_clav_tag:
                    p_tag = "parent_conflit_voix"
                elif est_assigne_s and not combo_s:
                    p_tag = "parent_manque"
                elif est_assigne_s:
                    p_tag = "parent_ok"
                else:
                    p_tag = "parent_inactif"

                parent_iid = f"TAG::{tag}"
                # Règle UX épurée : 1 seule ligne si 0 ou 1 ordre vocal ; 2 sous-lignes uniquement si couple Activation + Désactivation !
                a_deux_ordres = bool(ordre_on and ordre_off)
                tree_s.insert(
                    "", "end", iid=parent_iid, text=f"{nom_fr}  [{cat_aff}]",
                    values=(touche_txt, resume_ordre, secu_txt),
                    open=a_deux_ordres, tags=(p_tag,),
                )
                if a_deux_ordres:
                    est_basc = bool(meta.get("bascule_on_off", False))
                    lbl_sub1 = "└ Activation" if est_basc else "└ Ordre principal"
                    lbl_sub2 = "└ Désactivation" if est_basc else "└ Synonyme vocal"
                    tree_s.insert(parent_iid, "end", iid=f"ON::{tag}", text=lbl_sub1, values=("", ordre_on, ""), tags=("sub_on",))
                    tree_s.insert(parent_iid, "end", iid=f"OFF::{tag}", text=lbl_sub2, values=("", ordre_off, ""), tags=("sub_off",))

        self._maj_statut_modifs()

    # ------------------------------------------------------------------
    # Actions utilisateur
    # ------------------------------------------------------------------
    def _ouvrir_nommage_hotas(self):
        HotasNamingDialog(
            self, self.bm, self.labels, self.hotas,
            on_saved=self._rafraichir_tous_les_arbres,
        )

    def _generer_fiches_memo(self):
        if self.modifs_primary or self.modifs_secondary or self.modifs_toggle_on or self._actions_modifiees:
            rep = dialogue_choix_sombre(
                self,
                titre="Modifications non enregistrées",
                entete="⚠ Modifications en attente dans l'Atelier",
                message=(
                    "Vous avez des modifications non enregistrées.\n"
                    "Les fiches mémo sont générées à partir des fichiers .binds enregistrés sur disque.\n\n"
                    "Souhaitez-vous enregistrer d'abord pour les inclure immédiatement dans vos fiches ?"
                ),
                boutons=[
                    ("enregistrer", "💾 Enregistrer puis générer", "accent"),
                    ("ignorer", "Générer sans enregistrer", "normal"),
                    (None, "Annuler", "normal"),
                ],
                couleur_entete="#FFC857",
                largeur=580,
            )
            if rep is None:
                return
            if rep == "enregistrer":
                if not self._enregistrer_et_appliquer(fermer_apres=False):
                    return

        from modules.binds_cards import generer_toutes_les_fiches
        ptt_cfg = {}
        try:
            if self._ptt_config_override is not None:
                ptt_cfg = dict(self._ptt_config_override)
            elif FICHIER_CONFIG.is_file():
                ptt_cfg = (json.loads(FICHIER_CONFIG.read_text(encoding="utf-8")).get("ptt") or {})
        except Exception:
            pass
        try:
            res = generer_toutes_les_fiches(
                binds_manager=self.bm,
                actions=self.actions,
                labels=self.labels,
                ptt_config=ptt_cfg,
            )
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

    def _editer_primary_selection(self, onglet_code: str):
        tree = self._trees_primary[onglet_code]
        sel = tree.selection()
        if not sel:
            return
        tag = sel[0]
        meta = self.bm.catalogue.get(tag, {})
        dlg = CapturePrimaryDialog(
            self, tag, meta.get("nom_fr", tag),
            self._slot_primary_effectif(tag),
            self._toggle_on_effectif(tag),
            self.labels, self.hotas,
            binds_manager=self.bm,
            modifs_primary=self.modifs_primary,
            modifs_secondary=self.modifs_secondary,
            boutons_ptt=self._lire_boutons_ptt_actifs(),
        )
        self.wait_window(dlg)
        if dlg.valide:
            self.modifs_primary[tag] = dlg.resultat_slot
            if dlg.resultat_toggle_on is not None:
                self.modifs_toggle_on[tag] = dlg.resultat_toggle_on
            self._rafraichir_tous_les_arbres()

    def _tag_depuis_selection_secondary(self, onglet_code: str) -> str | None:
        tree = self._trees_secondary[onglet_code]
        sel = tree.selection()
        if not sel:
            return None
        iid = sel[0]
        if "::" in iid:
            return iid.split("::", 1)[1]
        return iid

    def _sur_double_clic_secondary(self, onglet_code: str):
        self._editer_secondary_selection(onglet_code)
        return "break"

    def _editer_secondary_selection(self, onglet_code: str):
        tag = self._tag_depuis_selection_secondary(onglet_code)
        if not tag:
            return
        meta = self.bm.catalogue.get(tag, {})
        dom_reel = self._domaine_reel_tag(tag)
        ordre_on, ordre_off, est_crit = self._trouver_ordres_pour_tag(tag, dom_reel)
        dlg = EditSecondaryDialog(
            self, tag, meta, dom_reel,
            self._combo_secondary_effectif(tag),
            ordre_on, ordre_off, est_crit,
            self.bm, self.modifs_secondary,
            actions_actuelles=self.actions,
            toggle_on=self._toggle_on_effectif(tag),
        )
        self.wait_window(dlg)
        if dlg.valide:
            nouveau_combo = dlg.combo_choisi
            if nouveau_combo != self._combo_secondary_effectif(tag):
                self.modifs_secondary[tag] = nouveau_combo
            nouv_on = dlg.var_ordre_on.get().strip()
            nouv_off = dlg.var_ordre_off.get().strip() if dlg.est_bascule else ""
            nouv_crit = dlg.var_critique.get()
            if (nouv_on, nouv_off, nouv_crit) != (ordre_on, ordre_off, est_crit):
                self._appliquer_ordres_pour_tag(tag, dom_reel, nouv_on, nouv_off, nouv_crit)
            self._rafraichir_tous_les_arbres()

    def _basculer_critique_selection(self, onglet_code: str):
        tag = self._tag_depuis_selection_secondary(onglet_code)
        if not tag:
            return
        dom_reel = self._domaine_reel_tag(tag)
        ordre_on, ordre_off, est_crit = self._trouver_ordres_pour_tag(tag, dom_reel)
        if not ordre_on and not ordre_off:
            dialogue_choix_sombre(
                self,
                titre="Information",
                entete="ℹ Ordre vocal requis",
                message="Activez d'abord un ordre vocal sur cette commande avant de la marquer Critique.",
                boutons=[("ok", "OK", "accent")],
                largeur=480,
            )
            return
        self._appliquer_ordres_pour_tag(tag, dom_reel, ordre_on, ordre_off, not est_crit)
        self._rafraichir_tous_les_arbres()

    def _auto_remplir_secondary_vides(self):
        """Calcule un aperçu des touches manquantes, demande confirmation, puis les attribue en mémoire."""
        manquants = self._compter_touches_manquantes_voix()
        if not manquants:
            dialogue_choix_sombre(
                self,
                titre="Touches <Secondary>",
                entete="✓ Tout est déjà complété",
                message="Toutes vos commandes vocales actives possèdent déjà un raccourci clavier !",
                boutons=[("ok", "OK", "accent")],
                couleur_entete=PALETTE["success_fg"],
                largeur=480,
            )
            return

        # Prévisualisation sans modifier self.modifs_secondary
        simu = dict(self.modifs_secondary)
        propositions: list[tuple[str, str, tuple[str, list[str]]]] = []
        for tag, ordre in manquants:
            sugg = self.bm.suggerer_touche_secondary(tag, simu)
            if sugg:
                simu[tag] = sugg
                propositions.append((tag, ordre, sugg))

        if not propositions:
            dialogue_choix_sombre(
                self,
                titre="Touches manquantes",
                entete="⚠ Aucune touche libre",
                message="Aucune touche libre n'a pu être trouvée dans le pool automatique.",
                boutons=[("ok", "Fermer", "accent")],
                couleur_entete=PALETTE["warn_fg"],
                largeur=480,
            )
            return

        apercu_lignes = []
        for tag, ordre, (k_ed, mods) in propositions[:12]:
            nom_fr = self.bm.catalogue.get(tag, {}).get("nom_fr", tag)
            touche_fr = formater_slot_clavier_fr(InputSlot(device="Keyboard", key=k_ed, modifiers=[("Keyboard", m) for m in mods]))
            apercu_lignes.append(f"  • {nom_fr} (« {ordre} »)  →  {touche_fr}")
        if len(propositions) > 12:
            apercu_lignes.append(f"  ... (+{len(propositions) - 12} autres commandes)")

        msg = (
            f"{len(propositions)} commande(s) vocale(s) active(s) n'ont pas encore de raccourci clavier <Secondary>.\n\n"
            f"Touches libres proposées (sans jamais toucher à vos <Primary> ni aux <Secondary> existants) :\n"
            + "\n".join(apercu_lignes)
            + "\n\nAppliquer ces propositions en mémoire ? (Rien ne sera écrit sur disque avant de cliquer sur Enregistrer.)"
        )
        rep = dialogue_choix_sombre(
            self,
            titre="Compléter les touches manquantes",
            entete=f"⚡ {len(propositions)} touche(s) libre(s) proposée(s)",
            message=msg,
            boutons=[("oui", "Appliquer en mémoire", "accent"), (None, "Annuler", "normal")],
            largeur=600,
        )
        if rep != "oui":
            return

        for tag, _ordre, sugg in propositions:
            self.modifs_secondary[tag] = sugg
        self._rafraichir_tous_les_arbres()

    def _verifier_conflits_vocaux(self):
        alertes = analyser_conflits_ordres(self.actions, self.bm.catalogue)
        lignes: list[str] = []
        if self._tags_conflit_ptt:
            ptt_str = ", ".join(f"{d}:{k}" for d, k in self._lire_boutons_ptt_actifs())
            lignes.append(f"Conflits bouton micro PTT ({ptt_str}) sur <Primary> :")
            for t in sorted(self._tags_conflit_ptt):
                meta = self.bm.catalogue.get(t, {})
                dom = LIBELLES_DOMAINES.get(meta.get("domaine", ""), meta.get("domaine", ""))
                lignes.append(f"  • {meta.get('nom_fr', t)} ({dom})")
            lignes.append("")
        if alertes:
            lignes.append("Alertes sur les ordres vocaux (par mode) :")
            for a in alertes[:12]:
                lignes.append(f"  • [{a['niveau'].upper()}] {a['message']}")
            if len(alertes) > 12:
                lignes.append(f"  ... (+{len(alertes) - 12} autres)")
            lignes.append("")
        if self._conflits_primary_par_tag:
            lignes.append(tr("Doublons <Primary> HOTAS / Manette (regroupés par mode) :", "Duplicate <Primary> HOTAS / Gamepad bindings (grouped by mode):"))
            par_mode_p: dict[str, list[tuple[str, list[dict]]]] = {}
            for t, c_list in sorted(self._conflits_primary_par_tag.items()):
                meta = self.bm.catalogue.get(t, {})
                mode_lbl = _onglet_ui_pour_meta(meta) if meta else "Vaisseau"
                par_mode_p.setdefault(mode_lbl, []).append((t, c_list))
            for mode_code, mode_titre in ONGLETS_UI:
                items_m = par_mode_p.get(mode_code, [])
                if not items_m:
                    continue
                lignes.append(f"  [{mode_titre} — {len(items_m)}]")
                for t, c_list in items_m[:6]:
                    meta = self.bm.catalogue.get(t, {})
                    slot_p = self._slot_primary_effectif(t)
                    btn_txt = formater_slot_humain(slot_p, self.labels) if not slot_p.est_vide else "?"
                    autres = ", ".join(f"{c['nom_fr']} ({LIBELLES_DOMAINES.get(c['domaine'], c['domaine'])})" for c in c_list[:2])
                    lignes.append(f"    • {meta.get('nom_fr', t)} [{btn_txt}] ↔ {autres}")
                if len(items_m) > 6:
                    lignes.append(tr(f"    … et {len(items_m) - 6} autre(s) dans {mode_titre}.", f"    … and {len(items_m) - 6} more in {mode_titre}."))
            lignes.append("")
        if self._conflits_clavier_par_tag:
            lignes.append(tr("Conflits de touches clavier <Secondary> (regroupés par mode) :", "Keyboard <Secondary> key conflicts (grouped by mode):"))
            par_mode_s: dict[str, list[tuple[str, list[dict]]]] = {}
            for t, c_list in sorted(self._conflits_clavier_par_tag.items()):
                meta = self.bm.catalogue.get(t, {})
                mode_lbl = _onglet_ui_pour_meta(meta) if meta else "Vaisseau"
                par_mode_s.setdefault(mode_lbl, []).append((t, c_list))
            for mode_code, mode_titre in ONGLETS_UI:
                items_m = par_mode_s.get(mode_code, [])
                if not items_m:
                    continue
                lignes.append(f"  [{mode_titre} — {len(items_m)}]")
                for t, c_list in items_m[:6]:
                    meta = self.bm.catalogue.get(t, {})
                    combo_s = self._combo_secondary_effectif(t)
                    touche = (
                        formater_slot_clavier_fr(InputSlot(device="Keyboard", key=combo_s[0], modifiers=[("Keyboard", m) for m in combo_s[1]]))
                        if combo_s else "?"
                    )
                    autres = ", ".join(f"{c['nom_fr']} ({c['slot']}, {LIBELLES_DOMAINES.get(c['domaine'], c['domaine'])})" for c in c_list[:2])
                    lignes.append(f"    • {meta.get('nom_fr', t)} [{touche}] ↔ {autres}")
                if len(items_m) > 6:
                    lignes.append(tr(f"    … et {len(items_m) - 6} autre(s) dans {mode_titre}.", f"    … and {len(items_m) - 6} more in {mode_titre}."))

        if not lignes:
            dialogue_choix_sombre(
                self,
                titre="Contrôle des conflits",
                entete="✓ Aucun conflit détecté",
                message="Aucun conflit de bouton micro PTT, de touche clavier <Secondary> ni d'ordre vocal n'a été détecté dans votre configuration !",
                boutons=[("ok", "OK", "accent")],
                couleur_entete=PALETTE["success_fg"],
                largeur=540,
            )
            return

        total_alertes = (
            len(self._tags_conflit_ptt)
            + len(self._conflits_primary_par_tag)
            + len(alertes)
            + len(self._conflits_clavier_par_tag)
        )
        lignes.append("\nAstuce : cochez le filtre « ⚠ Conflits » pour isoler directement ces lignes.")
        choix = dialogue_choix_sombre(
            self,
            titre="Conflits détectés (PTT, Primary, Clavier & Ordres vocaux)",
            entete=f"⚠ {total_alertes} alerte(s) détectée(s)",
            message="\n".join(lignes),
            boutons=[("filtrer", "Activer le filtre ⚠ Conflits", "accent"), ("ok", "Fermer", "normal")],
            couleur_entete="#FFC857",
            largeur=620,
        )
        if choix == "filtrer":
            self.var_filtre_etat.set("conflits")
            self._rafraichir_tous_les_arbres()

    def _construire_resume_confirmation_save(self) -> str:
        """Construit un récapitulatif transparent avant toute écriture sur disque."""
        n_pri = len(set(self.modifs_primary.keys()) | set(self.modifs_toggle_on.keys()))
        n_sec = len(self.modifs_secondary)
        n_voix = len(self._tags_actions_modifies)
        has_macros = self._macros_modifiees()

        lignes = ["Vous êtes sur le point d'enregistrer :"]
        if n_pri:
            lignes.append(f"  • {n_pri} commande(s) <Primary> / mode Toggle-Hold")
        if n_sec:
            lignes.append(f"  • {n_sec} raccourci(s) clavier <Secondary>")
        if n_voix or self._actions_modifiees:
            lignes.append(f"  • {n_voix or 'Des'} ordre(s) vocal(aux) dans actions_ed.json")
        if has_macros:
            lignes.append("  • Vos macros vocales dans macros_ed.json (actives à chaud)")
        if not (n_pri or n_sec or n_voix or self._actions_modifiees or has_macros):
            lignes.append("  • Labels HOTAS uniquement (aucune modification .binds)")

        # Déterminer précisément quels fichiers .binds seront touchés
        tous_tags = set(self.modifs_primary.keys()) | set(self.modifs_secondary.keys()) | set(self.modifs_toggle_on.keys())
        fichiers_impactes: dict[Path, list[str]] = {}
        for tag in sorted(tous_tags):
            sec = deduire_section_preset_tag(tag, self.bm.catalogue)
            chemin = self.bm.fichiers_par_section.get(sec)
            if chemin and chemin.is_file():
                fichiers_impactes.setdefault(chemin.resolve(), []).append(tag)

        a_nouveau_profil = False
        if fichiers_impactes:
            lignes.append("\nFichier(s) .binds concerné(s) :")
            for chemin_src in fichiers_impactes:
                if est_binds_gere_ia_elite(chemin_src):
                    lignes.append(f"  ✓ Mise à jour en place : {chemin_src.name} (+ sauvegarde .bak horodatée)")
                else:
                    dest_path, preset_nom = self.bm._construire_chemin_copie_ia_elite(chemin_src)
                    lignes.append(f"  ★ Création d'une COPIE : {dest_path.name} (original '{chemin_src.name}' 100 % intact)")
                    a_nouveau_profil = True

        if a_nouveau_profil:
            lignes.append(
                "\nℹ Nouveau profil créé : dans Elite Dangerous (Options > Commandes), "
                "pensez à sélectionner le profil '_IA_Elite' dans chacune des 4 catégories "
                "(Général, Vaisseau, VRS, À pied)."
            )

        if fichiers_impactes and elite_est_en_cours():
            lignes.append(
                "\n⚠ Elite Dangerous est actuellement en cours d'exécution !\n"
                "Après enregistrement, relancez le jeu (ou rechargez le profil dans Options > Commandes) "
                "pour que vos nouvelles touches soient prises en compte."
            )

        lignes.append("\nConfirmer l'enregistrement ?")
        return "\n".join(lignes)

    def _enregistrer_et_appliquer(self, fermer_apres: bool = True) -> bool:
        # 1. Doublons vocaux exacts
        alertes = analyser_conflits_ordres(self.actions, self.bm.catalogue)
        erreurs = [a for a in alertes if a["niveau"] == "erreur"]
        if erreurs:
            msg = "\n".join(f"• {e['message']}" for e in erreurs[:8])
            rep_err = dialogue_choix_sombre(
                self,
                titre="Doublons d'ordres vocaux",
                entete="⚠ Doublons exacts détectés dans un même mode",
                message=f"{msg}\n\nPoursuivre l'enregistrement quand même ?",
                boutons=[("oui", "Poursuivre quand même", "accent"), (None, "Annuler", "normal")],
                couleur_entete="#FFC857",
                largeur=580,
            )
            if rep_err != "oui":
                return False

        # 2. Pop-up de confirmation sombre IA_Elite AVANT toute écriture disque
        resume_confirm = self._construire_resume_confirmation_save()
        rep_save = dialogue_choix_sombre(
            self,
            titre="Confirmer l'enregistrement",
            entete="💾 Enregistrer & Appliquer vos modifications",
            message=resume_confirm,
            boutons=[("oui", "Confirmer et enregistrer", "accent"), (None, "Annuler", "normal")],
            couleur_entete=PALETTE["accent"],
            largeur=620,
        )
        if rep_save != "oui":
            return False

        # 3. Sauvegarder actions_ed.json, hotas_labels.json et macros_ed.json
        if self._actions_modifiees:
            sauvegarder_actions_ed(self.actions, FICHIER_ACTIONS_ED)
            self._actions_modifiees = False
            self._tags_actions_modifies.clear()
        sauvegarder_hotas_labels(self.labels, FICHIER_HOTAS_LABELS)
        if self._macros_modifiees():
            self.page_macros.enregistrer_sur_disque()

        # 4. Appliquer les modifications .binds (Primary + Secondary + ToggleOn)
        has_binds_modifs = bool(self.modifs_primary or self.modifs_secondary or self.modifs_toggle_on)
        rappels_importants: list[str] = []

        if has_binds_modifs:
            rapport = self.bm.appliquer_modifications_completes(
                modifs_secondary=self.modifs_secondary,
                modifs_primary=self.modifs_primary,
                modifs_toggle_on=self.modifs_toggle_on,
            )
            self.modifs_primary.clear()
            self.modifs_secondary.clear()
            self.modifs_toggle_on.clear()

            for fm in rapport["fichiers_modifies"]:
                if fm["mode"] == "copie_creee":
                    rappels_importants.append(
                        f"★ Nouveau profil créé (original intact) : {Path(fm['destination']).name}\n"
                        f"   → Dans Elite Dangerous (Options > Commandes), sélectionnez « {fm['preset_name']} » "
                        f"dans les 4 catégories (Général, Vaisseau, VRS, À pied)."
                    )

            if rapport.get("elite_en_cours"):
                rappels_importants.append(
                    "⚠ Elite Dangerous est actuellement ouvert !\n"
                    "   → Relancez le jeu (ou rechargez votre profil dans Options > Commandes) "
                    "pour que vos nouvelles touches soient prises en compte."
                )

        # Si un rappel important existe (nouveau profil ou jeu ouvert), un seul pop-up sombre IA_Elite
        if rappels_importants:
            dialogue_choix_sombre(
                self,
                titre="Enregistrement terminé",
                entete="✓ Modifications enregistrées — Action requise dans Elite",
                message="\n\n".join(rappels_importants),
                boutons=[("ok", "Fermer l'Atelier" if fermer_apres else "Continuer", "accent")],
                couleur_entete=PALETTE["success_fg"],
                largeur=620,
            )

        if fermer_apres:
            self._fermer(forcer=True)
        else:
            self.bm.recharger()
            self._maj_bandeau_presets()
            self._rafraichir_tous_les_arbres()
        return True

    def _recharger_tout(self):
        if self.modifs_primary or self.modifs_secondary or self.modifs_toggle_on or self._actions_modifiees or self._macros_modifiees():
            rep = dialogue_choix_sombre(
                self,
                titre="Recharger les fichiers .binds",
                entete="⚠ Modifications non enregistrées en attente",
                message="Recharger depuis le disque va annuler toutes vos modifications en cours.\nContinuer ?",
                boutons=[("oui", "Recharger quand même", "danger"), (None, "Annuler", "normal")],
                couleur_entete="#FFC857",
                largeur=540,
            )
            if rep != "oui":
                return
        self.bm.recharger()
        self.actions = charger_actions_ed(FICHIER_ACTIONS_ED)
        self.labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        self.modifs_primary.clear()
        self.modifs_secondary.clear()
        self.modifs_toggle_on.clear()
        self._tags_actions_modifies.clear()
        self._actions_modifiees = False
        if hasattr(self, "page_macros"):
            self.page_macros.recharger_depuis_disque()
        self._maj_bandeau_presets()
        self._rafraichir_tous_les_arbres()

    def _fermer(self, forcer: bool = False):
        if not forcer and (self.modifs_primary or self.modifs_secondary or self.modifs_toggle_on or self._actions_modifiees or self._macros_modifiees()):
            rep = dialogue_choix_sombre(
                self,
                titre="Modifications non enregistrées",
                entete="⚠ Des modifications n'ont pas été enregistrées",
                message="Voulez-vous quitter l'Atelier sans enregistrer vos modifications ?",
                boutons=[("oui", "Quitter sans enregistrer", "danger"), (None, "Rester", "accent")],
                couleur_entete="#FFC857",
                largeur=540,
            )
            if rep != "oui":
                return
        try:
            self.hotas.arreter()
        except Exception:
            pass
        if self.winfo_exists():
            self.destroy()
        if self._root_autonome is not None:
            try:
                self._root_autonome.destroy()
            except Exception:
                pass


def main():
    win = BindsEditorWindow(parent=None)
    win.mainloop()


if __name__ == "__main__":
    main()
