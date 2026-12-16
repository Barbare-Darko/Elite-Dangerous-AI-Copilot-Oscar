"""Exécuteur natif des commandes Elite Dangerous sans VoiceAttack (v19.0).

Relie les 3 briques du socle :
1. actions_ed.json + catalogue_ed.json (intentions vocales, multi-modes, anti-toggle, critiques)
2. BindsManager (lecture multi-presets StartPreset.4.start, <Secondary>/<Primary>, <ToggleOn>)
3. input_engine.py (envoi DirectInput par scancodes matériels AZERTY/QWERTY)
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import threading
import time

from modules.binds_manager import (
    BindsManager,
    charger_actions_ed,
    charger_catalogue_ed,
    formater_touche_fr,
    normaliser_texte_simple,
)
from modules.input_engine import (
    appuyer_combo_ed_down,
    envoyer_touche_ed,
    relacher_combo_ed_up,
    relacher_toutes_touches_maintenues,
    resoudre_scancode_ed,
)


@dataclass
class ExecutionResult:
    """Résultat détaillé d'une tentative d'exécution d'ordre ou de tag Elite."""
    succes: bool
    executee: bool = False          # True si une frappe DirectInput a réellement été envoyée
    evitee_etat: bool = False       # True si évitée par garde-fou anti-toggle Status.json
    ordre: str = ""
    tag_xml: str = ""
    contexte: str = ""
    touche_lisible: str = ""
    message_vocal: str = ""
    erreur: str = ""


def elite_est_au_premier_plan() -> bool:
    """Vérifie via Win32 (GetForegroundWindow + QueryFullProcessImageNameW) si EliteDangerous64.exe est actif.

    Empêche l'injection accidentelle de touches dans un navigateur/Discord lors d'un Alt-Tab (audit H1).
    """
    if os.name != "nt":
        return True
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return False
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
        if not hproc:
            return False
        try:
            buf = ctypes.create_unicode_buffer(512)
            size = wintypes.DWORD(len(buf))
            if kernel32.QueryFullProcessImageNameW(hproc, 0, buf, ctypes.byref(size)):
                nom_exe = os.path.basename(buf.value).lower()
                return nom_exe in ("elitedangerous64.exe", "elitedangerous32.exe")
        finally:
            kernel32.CloseHandle(hproc)
    except Exception:
        return False
    return False


def lire_status_ed(dossier_journaux: str | Path | None = None) -> dict:
    """Lit Status.json d'Elite Dangerous en lecture seule (retourne {} si absent)."""
    if dossier_journaux is None:
        try:
            from modules.config_loader import DOSSIER_JOURNAUX_ED
            dossier_journaux = DOSSIER_JOURNAUX_ED
        except Exception:
            dossier_journaux = ""
    if not dossier_journaux:
        return {}
    chemin = Path(dossier_journaux) / "Status.json"
    if not chemin.is_file():
        return {}
    try:
        return json.loads(chemin.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def determiner_contexte_pilotage(status: dict | None) -> str:
    """Déduit le mode de pilotage courant ('Vaisseau' | 'VRS' | 'A_pied') depuis Status.json."""
    if not status:
        return "Vaisseau"
    flags = int(status.get("Flags", 0) or 0)
    flags2 = int(status.get("Flags2", 0) or 0)
    # À pied Odyssey : Flags2 bits OnFoot (1, 8, 16, 8192, 16384) ou clé Oxygen présente
    if bool(flags2 & (1 | 8 | 16 | 8192 | 16384)) or ("Oxygen" in status):
        return "A_pied"
    # VRS : Flags bit 26 (InSRV = 67108864)
    if bool(flags & 67108864):
        return "VRS"
    return "Vaisseau"


class EdExecutor:
    """Exécute les commandes vocales et tags XML directement dans Elite Dangerous via DirectInput."""

    # Roues / panneaux radiaux à pied mutuellement exclusifs
    _ROUES_TAGS = {
        "HumanoidItemWheelButton": "inventaire",
        "HumanoidEmoteWheelButton": "emoticomes",
        "HumanoidOpenAccessPanelButton": "insight",
    }

    def __init__(
        self,
        binds_manager: BindsManager | None = None,
        chemin_actions: Path | None = None,
        chemin_catalogue: Path | None = None,
        dossier_journaux: str | Path | None = None,
        dry_run: bool = False,
        duree_tap_ms: int = 75,
        timeout_roue_hold_s: float = 15.0,
    ):
        self.binds = binds_manager or BindsManager(chemin_catalogue=chemin_catalogue)
        self.catalogue = self.binds.catalogue or charger_catalogue_ed(chemin_catalogue)
        self.chemin_actions = chemin_actions
        self.actions: list[dict] = charger_actions_ed(chemin_actions)
        self.dossier_journaux = dossier_journaux
        self.dry_run = dry_run
        self.duree_tap_ms = duree_tap_ms
        self.timeout_roue_hold_s = timeout_roue_hold_s

        # Index par ordre normalisé pour recherche O(1)
        self._index_ordres: dict[str, dict] = {}
        self._indexer_actions()

        # Suivi généralisé des commandes maintenues en mode Hold (ToggleOn="0" dans .binds :
        # roues Odyssey, interrupteurs ON/OFF Warthog/X56 comme FA, CargoScoop, SilentRunning, Frein VRS...)
        self._lock = threading.Lock()
        self._holds_actifs: dict[str, tuple[str, list[str], threading.Timer | None]] = {}

    def _indexer_actions(self) -> None:
        self._index_ordres.clear()
        for act in self.actions:
            if not act.get("actif", True):
                continue
            cle = normaliser_texte_simple(act.get("ordre", ""))
            if cle:
                self._index_ordres[cle] = act

    def recharger(self) -> None:
        """Recharge actions_ed.json et les fichiers .binds actifs."""
        self.actions = charger_actions_ed(self.chemin_actions)
        self._indexer_actions()
        self.binds.recharger()

    def lister_ordres_actifs(self) -> list[str]:
        """Retourne la liste blanche des ordres vocaux actifs (remplace commandes_vaisseau.txt)."""
        return [
            str(a.get("ordre", "")).strip()
            for a in self.actions
            if a.get("actif", True) and str(a.get("ordre", "")).strip()
        ]

    def lister_ordres_critiques(self) -> set[str]:
        """Retourne l'ensemble des ordres normalisés marqués comme critiques."""
        return {
            normaliser_texte_simple(a.get("ordre", ""))
            for a in self.actions
            if a.get("actif", True) and a.get("critique", False)
        }

    def trouver_action(self, ordre_vocal: str) -> dict | None:
        """Retrouve l'entrée actions_ed.json correspondant exactement (normalisé) à un ordre."""
        return self._index_ordres.get(normaliser_texte_simple(ordre_vocal))

    # ------------------------------------------------------------------
    # Résolution du tag XML cible selon le contexte temps réel
    # ------------------------------------------------------------------
    @staticmethod
    def _choisir_tag_pour_contexte(tags_dict: dict[str, str], contexte: str) -> str:
        if not tags_dict:
            return ""
        # 1. Correspondance exacte avec le mode courant ('Vaisseau' / 'VRS' / 'A_pied')
        if contexte in tags_dict:
            return tags_dict[contexte]
        # 2. Balise globale ('General')
        if "General" in tags_dict:
            return tags_dict["General"]
        # 3. Repli : premier tag défini (ex: commande vaisseau testée hors jeu)
        return next(iter(tags_dict.values()))

    # ------------------------------------------------------------------
    # Garde-fou anti-toggle inversé via Status.json
    # ------------------------------------------------------------------
    def _verifier_anti_toggle(self, tag: str, etat_cible: bool | None, status: dict) -> str | None:
        """Retourne un message vocal si l'action est déjà dans l'état demandé, sinon None."""
        if etat_cible is None or not status:
            return None
        meta = self.catalogue.get(tag) or {}
        gf = meta.get("garde_fou_status")
        if not gf:
            return None

        source = gf.get("source", "Flags")
        mask = int(gf.get("mask", 0) or 0)
        if mask <= 0 or source not in status:
            return None

        val_bits = int(status.get(source, 0) or 0)
        if source == "Flags" and val_bits == 0:
            # Status.json vide / joueur au menu principal -> ne pas bloquer
            return None

        etat_actuel = bool(val_bits & mask)
        if gf.get("invert", False):
            etat_actuel = not etat_actuel

        if etat_actuel == bool(etat_cible):
            from modules.i18n import est_en
            if est_en():
                return (gf.get("libelle_on_en") or gf.get("libelle_on")) if etat_cible else (gf.get("libelle_off_en") or gf.get("libelle_off"))
            return gf.get("libelle_on") if etat_cible else gf.get("libelle_off")
        return None

    # ------------------------------------------------------------------
    # Gestion généralisée des commandes en mode Hold (ToggleOn == False)
    # ------------------------------------------------------------------
    def _relacher_hold_tag_interne(self, tag_xml: str) -> bool:
        info = self._holds_actifs.pop(tag_xml, None)
        if info is None:
            return False
        key_ed, mods_ed, timer = info
        if timer is not None:
            try:
                timer.cancel()
            except Exception:
                pass
        if not self.dry_run:
            relacher_combo_ed_up(key_ed, mods_ed)
        return True

    def _relacher_hold_tag_safe(self, tag_xml: str) -> None:
        with self._lock:
            self._relacher_hold_tag_interne(tag_xml)

    def arreter(self) -> None:
        """Sécurité à la fermeture : relâche toute touche maintenue."""
        with self._lock:
            for tag_k in list(self._holds_actifs.keys()):
                self._relacher_hold_tag_interne(tag_k)
        if not self.dry_run:
            relacher_toutes_touches_maintenues()

    def lister_holds_actifs(self) -> list[str]:
        """Retourne les tags actuellement maintenus enfoncés en mode Hold."""
        with self._lock:
            return list(self._holds_actifs.keys())

    # ------------------------------------------------------------------
    # Exécution d'un tag XML Elite direct
    # ------------------------------------------------------------------
    def executer_tag(
        self,
        tag_xml: str,
        type_appui: str = "tap",
        duree_maintien_ms: int | None = None,
        ouvrir_roue: bool | None = None,
        etat_hold_cible: bool | None = None,
        ordre_affiche: str = "",
        contexte: str = "",
    ) -> ExecutionResult:
        """Envoie la touche clavier associée à un tag XML dans les .binds actifs."""
        self.binds.verifier_rechargement_auto()

        # Garde-fou H1 : ne jamais envoyer de touches DirectInput hors d'Elite Dangerous (Alt-Tab Discord/navigateur)
        if not self.dry_run and not elite_est_au_premier_plan():
            from modules.i18n import tr
            return ExecutionResult(
                succes=True,
                executee=False,
                evitee_etat=True,
                ordre=ordre_affiche,
                tag_xml=tag_xml,
                contexte=contexte,
                message_vocal=tr(
                    "Elite Dangerous n'est pas au premier plan, commande annulée.",
                    "Elite Dangerous is not in the foreground, command cancelled.",
                ),
            )

        combo = self.binds.obtenir_touche_clavier(tag_xml)
        if combo is None:
            return ExecutionResult(
                succes=False,
                ordre=ordre_affiche,
                tag_xml=tag_xml,
                contexte=contexte,
                erreur=f"Aucune touche clavier trouvée dans vos .binds pour '{tag_xml}'.",
            )

        key_ed, mods_ed, _slot = combo
        sc = resoudre_scancode_ed(key_ed)
        if sc is None:
            return ExecutionResult(
                succes=False,
                ordre=ordre_affiche,
                tag_xml=tag_xml,
                contexte=contexte,
                erreur=f"Scancode DirectInput introuvable pour '{key_ed}' ({tag_xml}).",
            )

        parties_fr = [formater_touche_fr(m) for m in mods_ed] + [formater_touche_fr(key_ed)]
        touche_lisible = " + ".join(parties_fr)

        # Détection généralisée du mode Hold (ToggleOn="0" dans le .binds : roues Odyssey,
        # leviers ON/OFF Warthog/X56 sur CargoScoop, FlightAssist, Mode Furtif, Frein VRS...)
        entry = self.binds.obtenir_entry(tag_xml)
        est_mode_hold_binds = bool(entry is not None and entry.toggle_on is False)
        cible_hold = etat_hold_cible if etat_hold_cible is not None else ouvrir_roue

        with self._lock:
            if est_mode_hold_binds:
                # Si l'intention n'est pas explicite (ex: commande neutre), bascule l'état maintenu
                if cible_hold is None:
                    cible_hold = tag_xml not in self._holds_actifs

                if not cible_hold:
                    etait_maintenu = self._relacher_hold_tag_interne(tag_xml)
                    if not etait_maintenu and not self.dry_run:
                        # Relâchement préventif au cas où ; note : un levier physique HOTAS ON garde la priorité dans Elite
                        relacher_combo_ed_up(key_ed, mods_ed)
                    return ExecutionResult(
                        succes=True,
                        executee=True,
                        ordre=ordre_affiche,
                        tag_xml=tag_xml,
                        contexte=contexte,
                        touche_lisible=f"{touche_lisible} (relâché)",
                    )

                # Si c'est une roue Odyssey, relâche d'abord toute autre roue maintenue
                if tag_xml in self._ROUES_TAGS:
                    for autre_roue in list(self._holds_actifs.keys()):
                        if autre_roue in self._ROUES_TAGS:
                            self._relacher_hold_tag_interne(autre_roue)

                # Si déjà maintenu par Oscar, rien à renvoyer
                if tag_xml in self._holds_actifs:
                    from modules.i18n import tr
                    return ExecutionResult(
                        succes=True,
                        executee=False,
                        evitee_etat=True,
                        ordre=ordre_affiche,
                        tag_xml=tag_xml,
                        contexte=contexte,
                        touche_lisible=f"{touche_lisible} ({tr('déjà maintenu', 'already held')})",
                        message_vocal=tr("Cette commande est déjà maintenue active.", "This control is already held active."),
                    )

                if not self.dry_run:
                    ok = appuyer_combo_ed_down(key_ed, mods_ed)
                    if not ok:
                        return ExecutionResult(
                            succes=False, ordre=ordre_affiche, tag_xml=tag_xml,
                            contexte=contexte, erreur=f"Échec enfoncement DirectInput ({touche_lisible})."
                        )

                timer_secu = None
                duree_secu = self.timeout_roue_hold_s if tag_xml in self._ROUES_TAGS else 45.0
                if duree_secu > 0:
                    timer_secu = threading.Timer(duree_secu, self._relacher_hold_tag_safe, args=(tag_xml,))
                    timer_secu.daemon = True
                    timer_secu.start()
                self._holds_actifs[tag_xml] = (key_ed, list(mods_ed), timer_secu)
                return ExecutionResult(
                    succes=True,
                    executee=True,
                    ordre=ordre_affiche,
                    tag_xml=tag_xml,
                    contexte=contexte,
                    touche_lisible=f"{touche_lisible} (maintenu)",
                )

            # Envoi DirectInput standard (tap ou hold temporisé ex: ChargeECM)
            if type_appui == "hold":
                duree_ms = int(duree_maintien_ms or 1800)
            else:
                duree_ms = int(duree_maintien_ms or self.duree_tap_ms)

            if not self.dry_run:
                ok = envoyer_touche_ed(key_ed, mods_ed, duree_maintien_ms=duree_ms)
                if not ok:
                    return ExecutionResult(
                        succes=False,
                        ordre=ordre_affiche,
                        tag_xml=tag_xml,
                        contexte=contexte,
                        erreur=f"Échec envoi DirectInput pour {touche_lisible}.",
                    )

        return ExecutionResult(
            succes=True,
            executee=True,
            ordre=ordre_affiche,
            tag_xml=tag_xml,
            contexte=contexte,
            touche_lisible=touche_lisible,
        )

    @staticmethod
    def _libelle_contexte_fr(contexte: str) -> str:
        from modules.i18n import est_en
        if est_en():
            return {"Vaisseau": "Ship", "VRS": "SRV", "A_pied": "On Foot"}.get(contexte, contexte)
        return {"Vaisseau": "au Vaisseau", "VRS": "au VRS", "A_pied": "au mode À pied"}.get(contexte, contexte)

    @staticmethod
    def _est_en_jeu_actif(status: dict | None) -> bool:
        """True si Status.json reflète une session en jeu réelle (hors menu principal / tests hors-jeu)."""
        if not status:
            return False
        flags = int(status.get("Flags", 0) or 0)
        flags2 = int(status.get("Flags2", 0) or 0)
        return (flags != 0) or (flags2 != 0)

    def verifier_contexte_ordre(self, ordre_vocal: str, status_override: dict | None = None) -> str | None:
        """Vérifie si l'ordre est compatible avec le mode de pilotage courant (Vaisseau / VRS / À pied).

        Retourne un message vocal d'explication si incompatible en jeu actif, sinon None.
        """
        action = self.trouver_action(ordre_vocal)
        if not action:
            return None
        status = status_override if status_override is not None else lire_status_ed(self.dossier_journaux)
        if not self._est_en_jeu_actif(status):
            return None
        tags_dict = action.get("tags") or {}
        if not tags_dict or "General" in tags_dict:
            return None
        contexte = determiner_contexte_pilotage(status)
        if contexte in tags_dict:
            return None
        from modules.i18n import est_en
        domaines_ok = [self._libelle_contexte_fr(d) for d in tags_dict.keys()]
        if est_en():
            ou_actuel = {"Vaisseau": "in your ship", "VRS": "in your SRV", "A_pied": "on foot"}.get(contexte, contexte)
            return f"Command restricted to {' or '.join(domaines_ok)}, you are currently {ou_actuel}."
        ou_actuel = {"Vaisseau": "dans le vaisseau", "VRS": "en VRS", "A_pied": "à pied"}.get(contexte, contexte)
        return f"Commande réservée {' ou '.join(domaines_ok)}, vous êtes actuellement {ou_actuel}."

    def verifier_contexte_domaine(self, domaine_requis: str, status_override: dict | None = None) -> str | None:
        """Vérifie si une macro réservée à `domaine_requis` est compatible avec le mode de pilotage courant."""
        if not domaine_requis or domaine_requis == "General":
            return None
        status = status_override if status_override is not None else lire_status_ed(self.dossier_journaux)
        if not self._est_en_jeu_actif(status):
            return None
        contexte = determiner_contexte_pilotage(status)
        if contexte == domaine_requis:
            return None
        from modules.i18n import est_en
        if est_en():
            ou_actuel = {"Vaisseau": "in your ship", "VRS": "in your SRV", "A_pied": "on foot"}.get(contexte, contexte)
            return f"Macro restricted to {self._libelle_contexte_fr(domaine_requis)}, you are currently {ou_actuel}."
        ou_actuel = {"Vaisseau": "dans le vaisseau", "VRS": "en VRS", "A_pied": "à pied"}.get(contexte, contexte)
        return f"Macro réservée {self._libelle_contexte_fr(domaine_requis)}, vous êtes actuellement {ou_actuel}."

    def executer_tag_direct(
        self,
        tag_xml: str,
        ordre_label: str = "",
        etat_cible: bool | None = None,
        status_override: dict | None = None,
    ) -> ExecutionResult:
        """Exécute directement un tag XML Elite Dangerous (utilisé par les étapes des macros vocales).

        Si `etat_cible` est fourni (`True`/`False`) et que le tag possède un `garde_fou_status`,
        vérifie `Status.json` avant d'appuyer pour éviter d'inverser un état déjà satisfait.
        """
        if etat_cible is not None:
            status = status_override if status_override is not None else lire_status_ed(self.dossier_journaux)
            msg_deja = self._verifier_anti_toggle(tag_xml, etat_cible, status)
            if msg_deja:
                return ExecutionResult(
                    succes=True,
                    executee=False,
                    evitee_etat=True,
                    ordre=ordre_label or tag_xml,
                    tag_xml=tag_xml,
                    message_vocal=msg_deja,
                )
        return self.executer_tag(tag_xml, ordre_affiche=ordre_label or tag_xml, etat_hold_cible=etat_cible)

    # ------------------------------------------------------------------
    # Exécution d'un ordre vocal complet (résolution contexte + garde-fous)
    # ------------------------------------------------------------------
    def executer_ordre(self, ordre_vocal: str, status_override: dict | None = None) -> ExecutionResult:
        """Exécute un ordre vocal défini dans actions_ed.json."""
        action = self.trouver_action(ordre_vocal)
        if not action:
            return ExecutionResult(
                succes=False,
                ordre=ordre_vocal,
                erreur=f"Ordre inconnu dans actions_ed.json : '{ordre_vocal}'.",
            )

        status = status_override if status_override is not None else lire_status_ed(self.dossier_journaux)
        contexte = determiner_contexte_pilotage(status)

        # 0. Protection de contexte en jeu actif (ex: pas de commande Vaisseau-only en VRS ou à pied)
        msg_ctx = self.verifier_contexte_ordre(ordre_vocal, status_override=status)
        if msg_ctx:
            return ExecutionResult(
                succes=True,
                executee=False,
                evitee_etat=True,
                ordre=action["ordre"],
                contexte=contexte,
                message_vocal=msg_ctx,
            )

        tags_dict = action.get("tags") or {}
        tag_cible = self._choisir_tag_pour_contexte(tags_dict, contexte)

        if not tag_cible:
            return ExecutionResult(
                succes=False,
                ordre=action["ordre"],
                contexte=contexte,
                erreur=f"Aucune balise XML configurée pour '{action['ordre']}'.",
            )

        # 1. Garde-fou Anti-Toggle Inversé via Status.json
        msg_deja = self._verifier_anti_toggle(tag_cible, action.get("etat_cible"), status)
        if msg_deja:
            return ExecutionResult(
                succes=True,
                executee=False,
                evitee_etat=True,
                ordre=action["ordre"],
                tag_xml=tag_cible,
                contexte=contexte,
                message_vocal=msg_deja,
            )

        # 2. Détection intention ON/OFF pour toute balise configurée en mode Hold (ToggleOn="0")
        etat_hold_cible = action.get("etat_cible")
        if etat_hold_cible is None:
            ordre_norm = normaliser_texte_simple(action["ordre"])
            if any(ordre_norm.startswith(p) for p in (
                "enleve", "ferme", "masque", "cache", "desactive", "etein", "rentre", "arrete", "coupe",
                "turn off", "disable", "close", "hide", "retract", "stow", "deactivate", "stop", "exit",
            )):
                etat_hold_cible = False
            elif any(ordre_norm.startswith(p) for p in (
                "affiche", "ouvre", "active", "allume", "sortir", "deploie", "passer",
                "turn on", "enable", "open", "show", "deploy", "activate", "enter", "raise",
            )):
                etat_hold_cible = True

        # 3. Exécution DirectInput native
        return self.executer_tag(
            tag_xml=tag_cible,
            type_appui=action.get("type_appui", "tap"),
            duree_maintien_ms=action.get("duree_maintien_ms"),
            etat_hold_cible=etat_hold_cible,
            ordre_affiche=action["ordre"],
            contexte=contexte,
        )
