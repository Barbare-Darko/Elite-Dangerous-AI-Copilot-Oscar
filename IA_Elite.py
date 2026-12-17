"""Point d'entrée principal du copilote vocal Oscar pour Elite Dangerous (v19.0 — Autonome sans VoiceAttack)."""

import atexit
import json
import os
import re
import site
import socket
import sys
import threading
import time
import types

# ==============================================================================
# CONTRÔLE D'INSTANCE UNIQUE
# ==============================================================================
try:
    verrou_instance = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    verrou_instance.bind(("127.0.0.1", 47291))
except OSError:
    print("Une instance d'Oscar tourne déjà en arrière-plan ! Fermeture.")
    sys.exit(0)

# ==============================================================================
# CONTOURNEMENT RUNTIME PYTHON 3.15 & CUDA (NVIDIA DLLs)
# ==============================================================================
sys.modules['av'] = types.ModuleType('av')
yaml_faux = types.ModuleType('yaml')
yaml_faux.safe_load = lambda *args, **kwargs: {}
yaml_faux.load = lambda *args, **kwargs: {}
yaml_faux.dump = lambda *args, **kwargs: ""
yaml_faux.safe_dump = lambda *args, **kwargs: ""
sys.modules['yaml'] = yaml_faux

for dossier_site in site.getsitepackages():
    dossier_nvidia = os.path.join(dossier_site, "nvidia")
    if os.path.exists(dossier_nvidia):
        for sous_dossier in os.listdir(dossier_nvidia):
            chemin_bin = os.path.join(dossier_nvidia, sous_dossier, "bin")
            if os.path.exists(chemin_bin):
                os.environ["PATH"] = chemin_bin + os.pathsep + os.environ["PATH"]
                os.add_dll_directory(chemin_bin)

# ==============================================================================
# IMPORTS DES MODULES PROPRES (V19 — 100 % AUTONOME)
# ==============================================================================
from modules.binds_guide import (
    charger_hotas_labels,
    construire_fiche_mode,
    detecter_demande_antiseche,
    repondre_ou_est_commande,
)
from modules.binds_manager import BindsManager
from modules.codex_ed import lancer_maj_codex_async
from modules.config_loader import (
    ACCUSE_SCI_ACTIVER,
    ACCUSE_SCI_DESACTIVER,
    ACCUSE_SCI_PAR_IA,
    APP_VERSION,
    COMMANDES_CRITIQUES,
    COMMANDES_SCI_ACTIVER,
    COMMANDES_SCI_DESACTIVER,
    CONTEXTE_EXTERNE_ACTIF,
    CONTEXTE_EXTERNE_FICHIERS,
    DOSSIER_JOURNAUX_ED,
    FICHIER_ACTIONS_ED,
    FICHIER_CATALOGUE_ED,
    FICHIER_HOTAS_LABELS,
    FOURNISSEUR_IA_SCIENTIFIQUE,
    FOURNISSEUR_IA_STANDARD,
    MODELE_IA_SCIENTIFIQUE,
    MODELE_IA_STANDARD,
    NOM_IA,
    NOM_IA_SCIENTIFIQUE,
    PTT_CONFIG,
    RECHERCHE_WEB_SCIENTIFIQUE,
    TOUCHE_MICRO,
    TTS_MOTEUR,
    VISION_CONFIG,
    VOIX_LOCALE,
    VOIX_NEURALE,
    VOIX_VITESSE,
)
from modules.ed_executor import (
    EdExecutor,
    determiner_contexte_pilotage,
    lire_status_ed,
)
from modules.hud_overlay import (
    HudOverlay,
    detecter_commande_hud,
)
from modules.macros_ed import (
    charger_macros,
    executer_macro,
    lister_noms_macros_actives,
    macro_est_critique,
    resoudre_macro_vocale,
    verifier_touches_macro,
)
from modules.oscar_brain import (
    charger_journal_de_bord,
    executer_echange_openai,
    executer_echange_vision_directe_openai,
    executer_echange_vision_openai,
    generer_accuse_bascule_equipage,
    generer_accueil_initial,
    resoudre_commande_voiceattack,
    sauvegarder_journal_async,
    verifier_autorisation_mode_special,
    verifier_coherence_commande_pilote,
)
from modules.ptt_engine import PttEngine
from modules.stt_engine import (
    STT_INCOMPRIS,
    STT_MOT_EVEIL_SEUL,
    enregistrer_et_transcrire,
    initialiser_whisper,
    transcrire_audio_buffer,
)
from modules.telemetry_ed import (
    analyser_journaux_locaux,
    lancer_surveillance_alertes,
    normaliser_texte,
    resoudre_bascule_roues_a_pied,
    resoudre_garde_fou_equipement_a_pied,
)
from modules.text_modes import (
    MODE_DICTEE,
    MODE_EPELLATION,
    GestionnaireModesTexte,
)
from modules.tts_engine import (
    arreter_parole,
    demarrer_flux_parole,
    dire_vocal,
    est_en_train_de_parler,
    etat_tts_local,
    fermer_moteur_local,
    prechauffer_tts_async,
    resoudre_profil_tts,
    resoudre_vitesse_tts,
)
from modules.vision_engine import (
    analyser_ecran_pour_oscar,
    demarrer_ollama_si_besoin,
    detecter_commande_photo,
    detecter_commande_vision,
    formater_contexte_scientifique_ed,
    obtenir_moteur_vision,
    prendre_photo_jeu,
    preparer_capture_vision,
)

# ==============================================================================
# INITIALISATION DES COMPOSANTS V19
# ==============================================================================
print(f"=== COPILOTE IA ELITE DANGEROUS ({NOM_IA.upper()} - {APP_VERSION.upper()} AUTONOME SANS VOICEATTACK) ===")
prechauffer_tts_async()
if TTS_MOTEUR == "local":
    _st_tts = etat_tts_local(VOIX_LOCALE)
    if _st_tts["pret"]:
        print(f"[TTS] Moteur 100 % local Piper prêt ({VOIX_LOCALE}, vitesse={VOIX_VITESSE}, 0 VRAM).")
    else:
        print(f"[TTS] Moteur local demandé mais '{VOIX_LOCALE}' non téléchargée -> repli auto Edge-TTS ({VOIX_NEURALE}).")
else:
    print(f"[TTS] Moteur Microsoft Edge-TTS ({VOIX_NEURALE}, vitesse={VOIX_VITESSE}).")
initialiser_whisper()
lancer_maj_codex_async()

# Gestionnaire multi-.binds + Exécuteur DirectInput natif + Labels HOTAS
binds_manager = BindsManager(chemin_catalogue=FICHIER_CATALOGUE_ED)
executeur_ed = EdExecutor(
    binds_manager=binds_manager,
    chemin_actions=FICHIER_ACTIONS_ED,
    chemin_catalogue=FICHIER_CATALOGUE_ED,
    dossier_journaux=DOSSIER_JOURNAUX_ED,
)
hotas_labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)

presets_actifs = binds_manager.resume_presets_actifs()
if presets_actifs:
    desc_presets = ", ".join(f"{p['nom_fichier']} ({'/'.join(p['domaines'])})" for p in presets_actifs)
    print(f"[Binds] Profil(s) actif(s) chargé(s) : {desc_presets}")
else:
    print("[Binds] Avertissement : aucun fichier .binds actif détecté dans StartPreset.4.start.")

# Moteur PTT autonome (HOTAS natif + clavier de secours + bascule + mains libres optionnel)
ptt_engine = PttEngine(
    ptt_config=PTT_CONFIG,
    est_tts_en_cours_func=est_en_train_de_parler,
    on_barge_in_func=arreter_parole,
)
ptt_engine.demarrer()
try:
    _devs_hotas = ptt_engine.hotas.lister_peripheriques()
    if _devs_hotas:
        _desc_hotas = ", ".join(f"{d.product_name} ({d.device_ed})" for d in _devs_hotas)
        print(f"[HOTAS] {ptt_engine.hotas.backend_actif} prêt ({len(_devs_hotas)}) : {_desc_hotas}")
    else:
        print("[HOTAS] Aucun périphérique HOTAS/Joystick détecté (clavier de secours actif).")
except Exception:
    pass


import signal


def _nettoyage_arret():
    try:
        ptt_engine.arreter()
    except Exception:
        pass
    try:
        executeur_ed.arreter()
    except Exception:
        pass
    try:
        fermer_moteur_local()
    except Exception:
        pass


def _gestionnaire_signal_arret(_signum, _frame):
    """Permet un arrêt gracieux depuis la Console Windows (CTRL_BREAK_EVENT -> SIGBREAK)."""
    raise KeyboardInterrupt()


atexit.register(_nettoyage_arret)
for _sig_nom in ("SIGINT", "SIGTERM", "SIGBREAK"):
    _sig = getattr(signal, _sig_nom, None)
    if _sig is not None:
        try:
            signal.signal(_sig, _gestionnaire_signal_arret)
        except Exception:
            pass

if VISION_CONFIG.get("actif", False):
    moteur_vision = obtenir_moteur_vision()
    if moteur_vision == "openai":
        print(
            f"[Vision] Moteur OpenAI direct prêt (modèle : {VISION_CONFIG.get('modele_openai', 'gpt-4o-mini')}, "
            f"détail={VISION_CONFIG.get('detail_openai', 'high')}, 0 VRAM)."
        )
    else:
        ok_ollama, msg_ollama = demarrer_ollama_si_besoin()
        if ok_ollama:
            print(f"[Vision] Moteur Ollama local prêt (modèle : {VISION_CONFIG.get('modele')}, keep_alive={VISION_CONFIG.get('keep_alive')}).")
        else:
            print(f"[Vision] Avertissement : {msg_ollama}")
else:
    print("[Vision] Analyse visuelle IA désactivée dans config_oscar.json (0 VRAM / sans Ollama).")

hud = HudOverlay()
hud.demarrer()

gestionnaire_modes = GestionnaireModesTexte(hud=hud)
lancer_surveillance_alertes(
    get_mode_actuel_func=lambda: gestionnaire_modes.mode_actuel,
    on_alerte_hud_func=hud.afficher_alerte,
    on_changement_vue_func=hud.changer_vue
)

memoire_long_terme = charger_journal_de_bord()


def maj_memoire_locale(nouvelle_memoire):
    global memoire_long_terme
    memoire_long_terme = nouvelle_memoire


def verifier_et_recharger_itineraire_async():
    """Rattrapage Odyssey natif DirectInput : si 'Cibler prochain système de l'itinéraire'
    n'a pas verrouillé le prochain saut de NavRoute.json, fait un aller-retour éclair sur
    la Carte Galactique pour recharger la route."""
    def _tache():
        try:
            time.sleep(0.6)
            chemin_route = os.path.join(DOSSIER_JOURNAUX_ED, "NavRoute.json")
            chemin_status = os.path.join(DOSSIER_JOURNAUX_ED, "Status.json")
            if not os.path.exists(chemin_route) or not os.path.exists(chemin_status):
                return

            with open(chemin_route, "r", encoding="utf-8") as fr:
                route = (json.load(fr) or {}).get("Route") or []
            if len(route) < 2:
                return

            sys_actuel = normaliser_texte(analyser_journaux_locaux(nb_journaux=1).get("systeme", ""))
            prochain_sys = ""
            for idx, etape in enumerate(route[:-1]):
                if normaliser_texte(etape.get("StarSystem", "")) == sys_actuel:
                    prochain_sys = str(route[idx + 1].get("StarSystem") or "").strip()
                    break
            if not prochain_sys:
                prochain_sys = str(route[1].get("StarSystem") or "").strip()
            if not prochain_sys:
                return

            def _lire_status():
                try:
                    with open(chemin_status, "r", encoding="utf-8") as fs:
                        return json.load(fs)
                except Exception:
                    return {}

            st = _lire_status()
            dest_actuelle = normaliser_texte(((st.get("Destination") or {}).get("Name") or ""))
            if dest_actuelle == normaliser_texte(prochain_sys) or st.get("GuiFocus") == 6:
                return

            print(f"[Navigation] Itinéraire oublié par Odyssey -> aller-retour éclair Carte Galactique ({prochain_sys})...")
            executeur_ed.executer_ordre("Ouvrir Carte Galactique")

            t0 = time.time()
            carte_ouverte_ts = None
            while time.time() - t0 < 4.5:
                time.sleep(0.25)
                st2 = _lire_status()
                if st2.get("GuiFocus") == 6 and carte_ouverte_ts is None:
                    carte_ouverte_ts = time.time()
                dest2 = normaliser_texte(((st2.get("Destination") or {}).get("Name") or ""))
                if dest2 == normaliser_texte(prochain_sys) and carte_ouverte_ts and (time.time() - carte_ouverte_ts) >= 0.7:
                    break
                if carte_ouverte_ts and (time.time() - carte_ouverte_ts) >= 2.2:
                    break

            if _lire_status().get("GuiFocus") == 6:
                executeur_ed.executer_ordre("Ouvrir Carte Galactique")
                time.sleep(0.6)

            dest_fin = normaliser_texte(((_lire_status().get("Destination") or {}).get("Name") or ""))
            if dest_fin != normaliser_texte(prochain_sys):
                executeur_ed.executer_tag("TargetNextRouteSystem", ordre_affiche="Cibler prochain système de l'itinéraire")
            else:
                print(f"[Navigation] Prochain saut verrouillé automatiquement : {prochain_sys}.")
        except Exception as e_nav:
            print(f"[Navigation] Erreur rattrapage itinéraire : {e_nav}")

    threading.Thread(target=_tache, name="OscarReplotRoute", daemon=True).start()


_action_critique_en_attente: dict | None = None
_DUREE_CONFIRMATION_CRITIQUE_S = 15.0
mode_scientifique_actif: bool = False


def _nom_copilote_actif(mode_sci: bool) -> str:
    """Nom affiché dans la Console pour l'IA active (ex. 'Jarvis' ou 'Oscar (Scientifique)')."""
    if mode_sci:
        return NOM_IA_SCIENTIFIQUE if NOM_IA_SCIENTIFIQUE else f"{NOM_IA} (Scientifique)"
    return NOM_IA


def _tts_kwargs_actifs(mode_sci: bool) -> dict:
    """Retourne les overrides moteur/voix/vitesse TTS pour l'IA active (vide si profil identique)."""
    mot, voix = resoudre_profil_tts(mode_sci)
    vit = resoudre_vitesse_tts(mode_sci)
    res = {}
    if mot:
        res["moteur_override"] = mot
    if voix:
        res["voix_override"] = voix
    if vit:
        res["vitesse_override"] = vit
    return res


def _detecter_bascule_mode_scientifique(texte: str) -> tuple[str | None, bool]:
    """Détecte une demande vocale de bascule vers/depuis le Mode Copilote Scientifique / Conseiller (0 jeton).

    Retourne (action, est_commande_seule) où action vaut 'ACTIVER', 'DESACTIVER' ou None.
    """
    t = normaliser_texte(texte).replace("'", " ").replace("’", " ")
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if not t:
        return (None, False)
    # Retire un éventuel prénom d'appel en tête
    t_sans_nom = re.sub(rf"^{re.escape(normaliser_texte(NOM_IA))}\s+", "", t).strip()
    mots = t_sans_nom.split()

    # Ne jamais déclencher une bascule sur une question d'état ("Tu es toujours en mode scientifique ?")
    if "?" in texte or re.match(r"^(?:tu\s+es|es\s+tu|est\s+ce\s+que|sommes\s+nous|on\s+est)\b", t_sans_nom):
        return (None, False)

    # 1. Phrases personnalisées (onglet 10) + motifs intégrés pour retour au Mode Copilote standard
    def _norm_phrase_sci(p: str) -> str:
        s = normaliser_texte(p).replace("'", " ").replace("’", " ")
        return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", s)).strip()

    def _correspond_phrase_sci(phrase_cfg: str, texte_norm: str) -> bool:
        pn = _norm_phrase_sci(phrase_cfg)
        if not pn:
            return False
        if re.search(rf"\b{re.escape(pn)}\b", texte_norm):
            return True
        # Tolère l'ajout d'un pronom/article au milieu ("appelle-moi le copilote" <-> "appelle le copilote")
        mots_cles = [m for m in pn.split() if m not in ("le", "la", "les", "l", "du", "de", "des", "un", "une", "au", "en", "moi", "nous", "j", "ai")]
        if len(mots_cles) >= 2:
            motif = r"\b" + r"(?:\s+\w+){0,2}\s+".join(re.escape(m) for m in mots_cles) + r"\b"
            if re.search(motif, texte_norm):
                return True
        return False

    for ph_off in COMMANDES_SCI_DESACTIVER:
        if _correspond_phrase_sci(ph_off, t_sans_nom):
            return ("DESACTIVER", len(mots) <= 8)

    # Retour naturel par le nom du copilote principal (ex. "passe-moi Oscar", "passons à Oscar")
    _nom_std_norm = _norm_phrase_sci(NOM_IA)
    if _nom_std_norm and re.search(
        rf"\b(?:passe\s+moi|passons\s+a|reviens|retour\s+a|parler\s+a|donne\s+moi)\s+{re.escape(_nom_std_norm)}\b",
        t,
    ):
        return ("DESACTIVER", len(mots) <= 8)

    if re.search(
        r"\b(?:"
        r"(?:retour|passe[rz]?|reviens|revenir|active[rz]?|remet[st]?|remettre)?\s*(?:en\s+|au\s+|le\s+)?mode\s+(?:copilote|standard|normal|classique)"
        r"|fin\s+(?:de\s+la\s+|de\s+|des\s+|du\s+)?(?:discussion|conseils?|mode\s+(?:scientifique|conseiller|discussion|libre))"
        r"|(?:quitte[rz]?|desactive[rz]?|arrete[rz]?|ferme[rz]?|coupe[rz]?)\s+(?:le\s+)?mode\s+(?:scientifique|conseiller|discussion|libre|developpe)"
        r"|retour\s+(?:au\s+)?copilote(?:\s+classique|\s+standard|\s+normal)?"
        r"|appelle[rz]?(?:\s+moi)?\s+(?:le\s+)?copilote"
        r")\b",
        t_sans_nom,
    ):
        return ("DESACTIVER", len(mots) <= 8)

    # 2. Phrases personnalisées (onglet 10) + motifs intégrés pour passage en Mode Scientifique / Conseiller
    for ph_on in COMMANDES_SCI_ACTIVER:
        if _correspond_phrase_sci(ph_on, t_sans_nom):
            pn = _norm_phrase_sci(ph_on)
            est_seule = (len(mots) <= len(pn.split()) + 3) and ("?" not in texte)
            return ("ACTIVER", est_seule)

    # Activation naturelle par le nom dédié de l'officier scientifique (ex. "passe-moi Jarvis", "passons à Jarvis")
    _nom_sci_norm = _norm_phrase_sci(NOM_IA_SCIENTIFIQUE)
    if _nom_sci_norm and re.search(
        rf"\b(?:passe\s+moi|passons\s+a|parler\s+a|donne\s+moi|appelle)\s+{re.escape(_nom_sci_norm)}\b",
        t,
    ):
        est_seule = (len(mots) <= 6) and ("?" not in texte)
        return ("ACTIVER", est_seule)

    if re.search(
        r"\b(?:"
        r"(?:passe[rz]?|active[rz]?|lance[rz]?|met[st]?|mettre)?\s*(?:en\s+|le\s+)?mode\s+(?:scientifique|conseiller|discussion|libre|developpe)"
        r"|(?:j\s+ai\s+)?besoin\s+de\s+conseils?"
        r"|(?:j\s+ai\s+)?envie\s+de\s+discuter"
        r"|copilote\s+scientifique"
        r")\b",
        t_sans_nom,
    ):
        # Si le pilote enchaîne directement une vraie question dans la même phrase (> 8 mots ou '?'), on bascule ET on répond !
        est_seule = (len(mots) <= 8) and ("?" not in texte)
        return ("ACTIVER", est_seule)

    return (None, False)

_MOTS_CONFIRMATION_OUI = {
    "oui", "ouais", "confirme", "confirmee", "confirmer", "je confirme",
    "affirmatif", "vas y", "vas-y", "execute", "executer", "fais le", "fais-le",
    "ok", "okay", "d accord", "d'accord", "go", "valide", "valider", "absolument",
    "yes", "yeah", "yep", "confirm", "confirmed", "i confirm", "affirmative",
    "do it", "proceed", "go ahead", "sure", "roger",
}
_MOTS_CONFIRMATION_NON = {
    "non", "annul", "annule", "annuler", "stop", "negatif", "laisse tomber",
    "abandonne", "abandonner", "pas maintenant", "non merci", "oublie", "arrete",
    "no", "nope", "cancel", "abort", "negative", "never mind", "nevermind", "stand down", "forget it",
}


def _interpreter_confirmation_critique(texte: str) -> str | None:
    """Retourne 'OUI', 'NON' ou None selon la réponse vocale du pilote à une demande critique."""
    t = normaliser_texte(texte).strip(" .,!?;:-")
    if not t:
        return None
    if t in _MOTS_CONFIRMATION_NON or any(t.startswith(m + " ") for m in (
        "non", "annule", "stop", "negatif", "abandonne", "no", "cancel", "abort", "negative",
    )):
        return "NON"
    if t in _MOTS_CONFIRMATION_OUI or any(t.startswith(m + " ") for m in (
        "oui", "confirme", "je confirme", "affirmatif", "vas y", "execute", "ok",
        "yes", "confirm", "i confirm", "affirmative", "proceed", "go ahead",
    )):
        return "OUI"
    return None


def _executer_ordre_ed_unique(act_ed: str, reponse_defaut: str = "") -> str:
    """Exécute un ordre ED résolu via DirectInput natif et retourne la réponse vocale éventuelle."""
    hud.afficher_commande_vaisseau(act_ed)
    res_ex = executeur_ed.executer_ordre(act_ed)
    if res_ex.evitee_etat:
        print(f"[Anti-Toggle] {act_ed} évitée : {res_ex.message_vocal}")
        return res_ex.message_vocal
    if res_ex.executee:
        print(f"[Action ED] Exécution de : {act_ed} ({res_ex.tag_xml} -> {res_ex.touche_lisible})")
        return reponse_defaut
    print(f"[Action ED] Échec '{act_ed}' : {res_ex.erreur}")
    return reponse_defaut or "Je n'ai pas trouvé de touche clavier configurée pour cette commande."


def _traiter_commande_vocale(texte_actuel: str):
    """Traite une phrase transcrite (issue du PTT HOTAS/clavier ou du mode Mains libres)."""
    global historique_conversation, hotas_labels, _action_critique_en_attente, mode_scientifique_actif

    if texte_actuel == STT_INCOMPRIS:
        from modules.i18n import tr
        msg_inc = tr("Je n'ai pas compris, tu peux répéter ?", "I didn't catch that, could you repeat?")
        print(f"[{NOM_IA}] : {msg_inc}")
        dire_vocal(msg_inc, bloquant=False, interrompre_precedent=True)
        return

    if not texte_actuel or len(texte_actuel) <= 1:
        return

    print(f"[Vous ({gestionnaire_modes.mode_actuel})] : {texte_actuel}")

    # 0. Gestion prioritaire d'une confirmation vocale critique en attente (0 jeton, TTL 15 s)
    if _action_critique_en_attente is not None:
        attente = _action_critique_en_attente
        _action_critique_en_attente = None
        if time.time() <= float(attente.get("expire_a", 0.0)):
            verdict = _interpreter_confirmation_critique(texte_actuel)
            act_crit = attente["action"]
            if verdict == "OUI":
                from modules.i18n import tr
                print(f"[SÉCURITÉ] Confirmation reçue -> Exécution autorisée : {act_crit}")
                if attente.get("macro"):
                    res_m = executer_macro(attente["macro"], executeur_ed)
                    if res_m.executee:
                        msg_rep = attente["macro"].get("reponse_vocale") or tr(
                            f"Confirmation reçue. Macro {act_crit} exécutée.",
                            f"Confirmed. Macro {act_crit} executed.",
                        )
                        print(f"[Macro ED] Exécution de : {act_crit} ({res_m.etapes_ok}/{res_m.etapes_total} étapes)")
                    else:
                        msg_rep = res_m.erreur or tr(
                            f"Impossible d'exécuter la macro {act_crit}.",
                            f"Unable to execute macro {act_crit}.",
                        )
                else:
                    msg_rep = _executer_ordre_ed_unique(
                        act_crit,
                        reponse_defaut=tr(f"Confirmation reçue. {act_crit} exécuté.", f"Confirmed. {act_crit} executed."),
                    )
                print(f"[{NOM_IA}] : {msg_rep}")
                dire_vocal(msg_rep, bloquant=False, interrompre_precedent=True)
                return
            if verdict == "NON":
                from modules.i18n import tr
                print(f"[SÉCURITÉ] Commande critique '{act_crit}' ANNULÉE par le Commandant.")
                msg_ann = tr(f"Commande {act_crit} annulée, Commandant.", f"Command {act_crit} cancelled, Commander.")
                print(f"[{NOM_IA}] : {msg_ann}")
                dire_vocal(msg_ann, bloquant=False, interrompre_precedent=True)
                return
            # Toute autre phrase annule silencieusement l'attente critique et poursuit le traitement normal
            print(f"[SÉCURITÉ] Attente critique '{act_crit}' abandonnée (nouvelle demande reçue).")

    # 1. Aiguillage des modes spéciaux sans jetons OpenAI
    if gestionnaire_modes.est_mode_special():
        if gestionnaire_modes.mode_actuel == MODE_DICTEE:
            gestionnaire_modes.traiter_segment_dictee(texte_actuel)
        elif gestionnaire_modes.mode_actuel == MODE_EPELLATION:
            gestionnaire_modes.traiter_segment_epellation(texte_actuel)
        return

    # 1b. Commandes vocales locales d'affichage / masquage / déplacement du HUD
    cmd_hud = detecter_commande_hud(texte_actuel)
    if cmd_hud == "AFFICHER":
        from modules.i18n import tr
        print("[HUD] Affichage demandé par commande vocale.")
        hud.afficher()
        dire_vocal(tr("HUD affiché.", "Overlay shown."), bloquant=False, interrompre_precedent=True)
        return
    if cmd_hud == "MASQUER":
        from modules.i18n import tr
        print("[HUD] Masquage demandé par commande vocale.")
        hud.masquer()
        dire_vocal(tr("HUD masqué.", "Overlay hidden."), bloquant=False, interrompre_precedent=True)
        return
    if cmd_hud == "DEVERROUILLER":
        from modules.i18n import tr
        print("[HUD] Mode déplacement déverrouillé (mono-écran).")
        hud.deverrouiller_deplacement()
        dire_vocal(
            tr(
                "HUD déverrouillé. Déplacez-le à la souris, puis clic droit ou dites verrouille le HUD.",
                "Overlay unlocked. Drag it with your mouse, then right-click or say lock overlay.",
            ),
            bloquant=False, interrompre_precedent=True,
        )
        return
    if cmd_hud == "VERROUILLER":
        from modules.i18n import tr
        print("[HUD] HUD verrouillé et position sauvegardée.")
        hud.verrouiller_deplacement()
        dire_vocal(tr("HUD verrouillé.", "Overlay locked."), bloquant=False, interrompre_precedent=True)
        return

    # 1c. Antisèche vocale & HUD Mode B (0 jeton OpenAI !)
    dem_anti = detecter_demande_antiseche(texte_actuel)
    if dem_anti:
        binds_manager.verifier_rechargement_auto()
        hotas_labels = charger_hotas_labels(FICHIER_HOTAS_LABELS)
        ctx_actuel = determiner_contexte_pilotage(lire_status_ed(DOSSIER_JOURNAUX_ED))

        if dem_anti["type"] == "FERMER_ANTISECHE":
            print("[Antisèche] Fermeture du HUD Antisèche Mode B.")
            hud.fermer_antiseche_mode_b()
            dire_vocal("Antisèche fermée.", bloquant=False, interrompre_precedent=True)
            return

        if dem_anti["type"] == "AFFICHER_ANTISECHE":
            dom = dem_anti.get("domaine") or ctx_actuel
            fiche = construire_fiche_mode(
                domaine=dom,
                binds_manager=binds_manager,
                actions=executeur_ed.actions,
                labels=hotas_labels,
                ptt_config=PTT_CONFIG,
            )
            print(f"[Antisèche] Affichage HUD Mode B : {fiche['titre']}")
            hud.afficher_antiseche_mode_b(fiche, duree_auto_masquage_s=40.0)
            dire_vocal(f"Voici vos touches pour {fiche['titre']}.", bloquant=False, interrompre_precedent=True)
            return

        if dem_anti["type"] == "OU_EST":
            rep_anti = repondre_ou_est_commande(
                requete=dem_anti["requete"],
                binds_manager=binds_manager,
                actions=executeur_ed.actions,
                labels=hotas_labels,
                contexte_courant=ctx_actuel,
                domaine_force=dem_anti.get("domaine"),
            )
            if rep_anti is not None:
                print(f"[Antisèche] {rep_anti['nom_fr']} ({rep_anti['domaine']}) -> {rep_anti['reponse_vocale']}")
                hud.afficher_antiseche_ciblee(rep_anti["lignes_hud"])
                dire_vocal(rep_anti["reponse_vocale"], bloquant=False, interrompre_precedent=True)
                return
            # Si aucun match commande (ex: "Où est Sol ?"), on laisse passer à GPT-4o-mini !

    # 1d. Mode Photo local (0 jeton OpenAI, masquage auto HUD Oscar & ATH caméra natif)
    if detecter_commande_photo(texte_actuel, nom_ia=NOM_IA):
        print("[Vision/Photo] Prise de photo demandée par commande vocale.")
        res_photo = prendre_photo_jeu(hud=hud, executeur_ed=executeur_ed)
        hud.afficher_photo_enregistree(
            nom_fichier=res_photo.get("nom_fichier", ""),
            resolution=res_photo.get("resolution", ""),
            ath_masque=res_photo.get("ath_masque", False),
            erreur="" if res_photo.get("succes") else res_photo.get("avertissement_ollama", "Erreur")
        )
        dire_vocal(res_photo.get("message_vocal", "Photo enregistrée."), bloquant=False, interrompre_precedent=True)
        return

    # 1e. Mode Vision ("Regarde ! ...") -> OpenAI direct OU Ollama local + contexte scientifique ED
    est_vision, question_vision = detecter_commande_vision(texte_actuel, nom_ia=NOM_IA)
    if est_vision:
        moteur_v = obtenir_moteur_vision()
        print(f"[Vision ({moteur_v})] Analyse demandée : {question_vision}")
        hud.afficher_vision_en_cours(question_vision)

        phrase_attente = str(VISION_CONFIG.get("phrase_attente_analyse", "Je regarde.")).strip()
        thread_attente = None
        if phrase_attente:
            thread_attente = threading.Thread(target=dire_vocal, args=(phrase_attente,), daemon=True)
            thread_attente.start()

        reponse_ia = ""
        resume_hud = ""
        err_vision = ""

        if moteur_v == "openai":
            cap = preparer_capture_vision(question_vision)
            if cap.get("succes"):
                ctx_v = cap.get("contexte_jeu", {})
                bloc_sci = formater_contexte_scientifique_ed(ctx_v)
                try:
                    reponse_ia, resume_hud = executer_echange_vision_directe_openai(
                        question_pilote=question_vision,
                        image_b64=cap["image_b64"],
                        bloc_contexte_scientifique=bloc_sci,
                        memoire_long_terme=memoire_long_terme,
                        historique_conversation=historique_conversation,
                        ignorer_historique=bool(ctx_v.get("est_question_ciel"))
                    )
                    duree_v = round(time.time() - cap.get("debut", time.time()), 2)
                    tag_z = "+zoom16:9" if cap.get("zoom_applique") else ""
                    print(
                        f"[Vision] Analyse OpenAI ({VISION_CONFIG.get('modele_openai', 'gpt-4o-mini')}) "
                        f"en {duree_v}s [{cap.get('resolution', '')}{tag_z}]"
                    )
                except Exception as e_oa:
                    err_vision = f"Erreur OpenAI Vision : {e_oa}"
                finally:
                    cap["image_b64"] = ""
            else:
                err_vision = cap.get("erreur", "Échec de capture d'écran.")
        else:
            res_vision = analyser_ecran_pour_oscar(question_vision)
            if res_vision.get("succes"):
                ctx_v = res_vision.get("contexte_jeu", {})
                bloc_sci = formater_contexte_scientifique_ed(ctx_v)
                reponse_ia = executer_echange_vision_openai(
                    question_pilote=question_vision,
                    analyse_visuelle=res_vision.get("description", ""),
                    contexte_jeu=ctx_v,
                    memoire_long_terme=memoire_long_terme,
                    historique_conversation=historique_conversation,
                    bloc_contexte_scientifique=bloc_sci,
                    ignorer_historique=bool(ctx_v.get("est_question_ciel"))
                )
                resume_hud = res_vision.get("resume_hud", "")
            else:
                err_vision = res_vision.get("erreur", "Capteurs optiques indisponibles.")

        if thread_attente and thread_attente.is_alive():
            thread_attente.join(timeout=6.0)

        if reponse_ia and not err_vision:
            print(f"[{NOM_IA} (Vision)] : {reponse_ia}")
            historique_conversation = (
                historique_conversation +
                [{"role": "user", "content": texte_actuel}, {"role": "assistant", "content": reponse_ia}]
            )[-MAX_HISTORIQUE:]

            hud.afficher_vision_resultat(resume_hud, reponse_ia=reponse_ia)
            dire_vocal(reponse_ia, bloquant=False, interrompre_precedent=True)
            sauvegarder_journal_async(
                texte_actuel,
                reponse_ia,
                memoire_long_terme,
                on_maj_memoire_func=maj_memoire_locale
            )
        else:
            err_msg = err_vision or "Capteurs optiques indisponibles."
            print(f"[Vision] Échec : {err_msg}")
            hud.afficher_vision_resultat("", erreur=err_msg)
            dire_vocal(f"Mes capteurs optiques sont hors ligne. {err_msg}", bloquant=False, interrompre_precedent=True)
        return

    # 1d. Déclenchement local 0-jeton des modes Dictée / Épellation (fonctionne même sans clé API OpenAI)
    _t_mode_loc = normaliser_texte(texte_actuel).strip(" .,!?;:-")
    if re.search(r"\b(?:mode\s+dictee|active[rz]?\s+(?:la\s+|le\s+mode\s+)?dictee|lance[rz]?\s+(?:la\s+|le\s+mode\s+)?dictee|passe[rz]?\s+en\s+(?:mode\s+)?dictee)\b", _t_mode_loc):
        print("[Modes Texte] Activation directe du Mode Dictée (0 jeton).")
        gestionnaire_modes.activer_dictee("Mode dictée activé.")
        return
    if re.search(r"\b(?:mode\s+epellation|active[rz]?\s+(?:l\s+|le\s+mode\s+)?epellation|lance[rz]?\s+(?:l\s+|le\s+mode\s+)?epellation|passe[rz]?\s+en\s+(?:mode\s+)?epellation|mode\s+lettre\s+(?:par|a)\s+lettre)\b", _t_mode_loc):
        print("[Modes Texte] Activation directe du Mode Épellation (0 jeton).")
        gestionnaire_modes.activer_epellation("Mode épellation activé.")
        return

    # 1e. Bascule 0-jeton Mode Copilote Scientifique / Conseiller <-> Mode Copilote standard
    bascule_sci, sci_seule = _detecter_bascule_mode_scientifique(texte_actuel)
    if bascule_sci == "ACTIVER":
        mode_scientifique_actif = True
        _web_lbl = " + Recherche Web" if RECHERCHE_WEB_SCIENTIFIQUE else ""
        _nom_sci_log = _nom_copilote_actif(True)
        print(
            f"[Mode Scientifique] ACTIF — {_nom_sci_log} ({FOURNISSEUR_IA_SCIENTIFIQUE}/{MODELE_IA_SCIENTIFIQUE}{_web_lbl}) "
            "— réponses développées & conseils tactiques (Barge-in PTT actif)."
        )
        if sci_seule:
            if ACCUSE_SCI_PAR_IA or not ACCUSE_SCI_ACTIVER:
                msg_sci = generer_accuse_bascule_equipage(vers_scientifique=True)
            else:
                msg_sci = ACCUSE_SCI_ACTIVER
            print(f"[{_nom_sci_log}] : {msg_sci}")
            dire_vocal(msg_sci, bloquant=False, interrompre_precedent=True, **_tts_kwargs_actifs(True))
            return
    elif bascule_sci == "DESACTIVER":
        mode_scientifique_actif = False
        print(f"[Mode Scientifique] DÉSACTIVÉ — retour à {NOM_IA} ({FOURNISSEUR_IA_STANDARD}/{MODELE_IA_STANDARD}).")
        if sci_seule:
            if ACCUSE_SCI_PAR_IA or not ACCUSE_SCI_DESACTIVER:
                msg_std = generer_accuse_bascule_equipage(vers_scientifique=False)
            else:
                msg_std = ACCUSE_SCI_DESACTIVER
            print(f"[{NOM_IA}] : {msg_std}")
            dire_vocal(msg_std, bloquant=False, interrompre_precedent=True, **_tts_kwargs_actifs(False))
            return

    # 2. Liste blanche des ordres vocaux actifs (actions_ed.json + macros actives et complètes de macros_ed.json)
    macros_actives = [
        m for m in charger_macros()
        if m.get("actif", True) and not verifier_touches_macro(m, executeur_ed.binds)
    ]
    lignes_cmd_vaisseau = executeur_ed.lister_ordres_actifs()
    lignes_cmd_pour_ia = [
        c for c in lignes_cmd_vaisseau
        if normaliser_texte(c) not in ("prend outil", "range outil")
    ]
    if lignes_cmd_pour_ia and not any(normaliser_texte(c) == "outil suivant" for c in lignes_cmd_pour_ia):
        lignes_cmd_pour_ia.append("Outil suivant")
    for nom_m in lister_noms_macros_actives(macros_actives):
        if nom_m not in lignes_cmd_pour_ia:
            lignes_cmd_pour_ia.append(nom_m)
    liste_cmd_vaisseau = ";".join(lignes_cmd_pour_ia)

    # 2a. Voie directe 0-jeton (< 1 ms) pour les ordres cockpit directs et macros courtes sans ambiguïté :
    #     les formulations naturelles plus longues passent normalement par le LLM (souplesse complète).
    cmd_directe = None
    macro_directe = None
    _t_brut = texte_actuel.strip()
    if _t_brut and not _t_brut.endswith("?"):
        _t_clean = re.sub(rf"^{re.escape(NOM_IA)}[\s,;:!-]+", "", _t_brut, flags=re.IGNORECASE)
        _t_clean = re.sub(r"[.!?;:,]+$", "", _t_clean).strip()
        if _t_clean and len(_t_clean.split()) <= 6:
            cmd_directe = resoudre_commande_voiceattack(_t_clean, [c for c in lignes_cmd_vaisseau if normaliser_texte(c) not in ("prend outil", "range outil")])
            if not cmd_directe:
                macro_directe = resoudre_macro_vocale(_t_clean, macros_actives)

    session_tts = None
    reponse_remplacee = False
    tts_kw = _tts_kwargs_actifs(mode_scientifique_actif)
    from modules.i18n import tr
    if cmd_directe:
        _ok_direct = tr("C'est fait !", "Done!")
        reponse_ia = f"{_ok_direct} [EXECUTE:{cmd_directe}]"
        print(f"[{NOM_IA} (0-jeton)] : {reponse_ia}")
    elif macro_directe:
        rep_m = macro_directe.get("reponse_vocale") or tr(
            f"Macro {macro_directe['nom']} exécutée.",
            f"Macro {macro_directe['nom']} executed.",
        )
        reponse_ia = f"{rep_m} [EXECUTE:{macro_directe['nom']}]"
        print(f"[{NOM_IA} (Macro)] : {reponse_ia}")
    else:
        session_tts = demarrer_flux_parole(interrompre_precedent=True, **tts_kw)
        try:
            reponse_ia = executer_echange_openai(
                texte_actuel=texte_actuel,
                memoire_long_terme=memoire_long_terme,
                historique_conversation=historique_conversation,
                liste_commandes_va=liste_cmd_vaisseau,
                on_outil_execute_func=hud.afficher_resultat_outil,
                mode_scientifique=mode_scientifique_actif,
                on_phrase_stream=session_tts.ajouter_phrase,
                est_interrompu_func=session_tts.est_interrompu,
            )
        except Exception:
            session_tts.annuler()
            raise
        prefixe_log = _nom_copilote_actif(mode_scientifique_actif)
        print(f"[{prefixe_log}] : {reponse_ia}")
        historique_conversation = (
            historique_conversation +
            [{"role": "user", "content": texte_actuel}, {"role": "assistant", "content": reponse_ia}]
        )[-MAX_HISTORIQUE:]

    # 3. Parsing strict des balises d'action ou de mode spécial (uniquement en fin de réponse)
    nom_action_ed = None
    mode_special = None
    m_balise = re.search(
        r"\[(MODE_DICTEE|MODE_EPELLATION|EXECUTE:[^\]\r\n]{1,80})\]\s*$",
        reponse_ia,
        flags=re.IGNORECASE
    )
    if m_balise:
        balise = m_balise.group(1).strip()
        if balise.upper() == "MODE_DICTEE":
            mode_special = "DICTEE"
        elif balise.upper() == "MODE_EPELLATION":
            mode_special = "EPELLATION"
        elif balise.upper().startswith("EXECUTE:"):
            nom_action_ed = balise[8:].strip()
        reponse_ia = reponse_ia[:m_balise.start()].strip()

    # Verrou sécurité sur les modes spéciaux
    if mode_special in ("DICTEE", "EPELLATION"):
        if not verifier_autorisation_mode_special(texte_actuel, mode_special):
            print(f"[SÉCURITÉ] Mode {mode_special} BLOQUÉ (non demandé explicitement dans : '{texte_actuel}').")
            mode_special = None
            reponse_ia = "Je n'ai pas compris, tu peux répéter ?"
            reponse_remplacee = True

    if mode_special == "DICTEE":
        if session_tts is not None:
            session_tts.annuler()
        phrase_vocale = f"{reponse_ia} Mode dictée activé.".strip() if reponse_ia else "Mode dictée activé."
        gestionnaire_modes.activer_dictee(phrase_vocale)
        return
    if mode_special == "EPELLATION":
        if session_tts is not None:
            session_tts.annuler()
        phrase_vocale = f"{reponse_ia} Mode épellation activé.".strip() if reponse_ia else "Mode épellation activé."
        gestionnaire_modes.activer_epellation(phrase_vocale)
        return

    # 4. Exécution DirectInput native (0 VoiceAttack) : Macros multi-étapes OU commande simple
    macro_resolue = resoudre_macro_vocale(nom_action_ed, macros_actives) if nom_action_ed else None
    if macro_resolue is not None:
        if macro_est_critique(macro_resolue):
            if session_tts is not None:
                session_tts.annuler()
            _action_critique_en_attente = {
                "action": macro_resolue["nom"],
                "macro": macro_resolue,
                "expire_a": time.time() + _DUREE_CONFIRMATION_CRITIQUE_S,
            }
            print(f"[SÉCURITÉ] Confirmation vocale requise pour la macro critique : {macro_resolue['nom']} ({int(_DUREE_CONFIRMATION_CRITIQUE_S)} s)")
            hud.afficher_commande_vaisseau(f"{tr('CONFIRMER ?', 'CONFIRM?')} {macro_resolue['nom']}")
            msg_conf = tr(
                f"Attention Commandant : confirmez-vous la macro {macro_resolue['nom']} ? Dites confirme ou annule.",
                f"Warning Commander: do you confirm macro {macro_resolue['nom']}? Say confirm or cancel.",
            )
            print(f"[{NOM_IA}] : {msg_conf}")
            dire_vocal(msg_conf, bloquant=False, interrompre_precedent=True, **tts_kw)
            return

        hud.afficher_commande_vaisseau(f"MACRO : {macro_resolue['nom']}")
        res_m = executer_macro(macro_resolue, executeur_ed)
        if res_m.executee:
            print(f"[Macro ED] Exécution de : {macro_resolue['nom']} ({res_m.etapes_ok}/{res_m.etapes_total} étapes : {', '.join(res_m.details)})")
        else:
            print(f"[Macro ED] Échec '{macro_resolue['nom']}' : {res_m.erreur}")
            reponse_ia = res_m.erreur or f"Je n'ai pas pu exécuter la macro {macro_resolue['nom']}."
            reponse_remplacee = True
    elif nom_action_ed:
        nom_action_resolu = resoudre_commande_voiceattack(nom_action_ed, lignes_cmd_vaisseau)

        # Verrou de sécurité absolu sur les commandes critiques (confirmation vocale obligatoire en 2 temps)
        COMMANDES_CRITIQUES_MOTS_CLES = {
            "passer mode furtif": ("furtif", "furtive", "silencieux", "silent"),
            "larguer cargaison": ("largu", "cargaison", "cargo"),
            "silent running": ("silent", "stealth"),
            "jettison all cargo": ("jettison", "dump", "cargo"),
        }
        critiques_config = (
            {normaliser_texte(c) for c in COMMANDES_CRITIQUES if c}
            | executeur_ed.lister_ordres_critiques()
        )
        if nom_action_resolu:
            cle_crit = normaliser_texte(nom_action_resolu)
            if cle_crit in COMMANDES_CRITIQUES_MOTS_CLES or cle_crit in critiques_config:
                texte_pilote_norm = normaliser_texte(texte_actuel)
                if cle_crit in ("larguer cargaison", "jettison all cargo"):
                    mentionne = any(v in texte_pilote_norm for v in ("largu", "jette", "jeter", "vide", "vider", "jettison", "dump", "eject")) and any(
                        o in texte_pilote_norm for o in ("cargaison", "cargo", "soute")
                    )
                elif cle_crit in COMMANDES_CRITIQUES_MOTS_CLES:
                    mentionne = any(m in texte_pilote_norm for m in COMMANDES_CRITIQUES_MOTS_CLES[cle_crit])
                else:
                    mots_cmd = [m for m in cle_crit.split() if len(m) >= 4]
                    mentionne = bool(mots_cmd) and all(m[:5] in texte_pilote_norm for m in mots_cmd[:2])
                if not mentionne:
                    print(
                        f"[SÉCURITÉ] Commande critique '{nom_action_resolu}' BLOQUÉE "
                        f"(non demandée explicitement dans : '{texte_actuel}')."
                    )
                    nom_action_resolu = None
                else:
                    # Vérifier d'abord la compatibilité contexte (ex: pas de Mode Furtif en VRS)
                    msg_ctx = executeur_ed.verifier_contexte_ordre(nom_action_resolu)
                    if msg_ctx:
                        if session_tts is not None:
                            session_tts.annuler()
                        print(f"[Anti-Toggle] {nom_action_resolu} évitée : {msg_ctx}")
                        print(f"[{NOM_IA}] : {msg_ctx}")
                        dire_vocal(msg_ctx, bloquant=False, interrompre_precedent=True)
                        return
                    # Demande de confirmation vocale explicite en 2 temps (0 touche exécutée ici)
                    if session_tts is not None:
                        session_tts.annuler()
                    _action_critique_en_attente = {
                        "action": nom_action_resolu,
                        "expire_a": time.time() + _DUREE_CONFIRMATION_CRITIQUE_S,
                    }
                    print(f"[SÉCURITÉ] Confirmation vocale requise pour : {nom_action_resolu} ({int(_DUREE_CONFIRMATION_CRITIQUE_S)} s)")
                    hud.afficher_commande_vaisseau(f"{tr('CONFIRMER ?', 'CONFIRM?')} {nom_action_resolu}")
                    msg_conf = tr(
                        f"Attention Commandant : confirmez-vous {nom_action_resolu} ? Dites confirme ou annule.",
                        f"Warning Commander: do you confirm {nom_action_resolu}? Say confirm or cancel.",
                    )
                    print(f"[{NOM_IA}] : {msg_conf}")
                    dire_vocal(msg_conf, bloquant=False, interrompre_precedent=True)
                    return

        # Filet de cohérence lexicale
        if nom_action_resolu and not verifier_coherence_commande_pilote(texte_actuel, nom_action_resolu):
            print(
                f"[SÉCURITÉ] Commande '{nom_action_resolu}' BLOQUÉE "
                f"(aucun lien cohérent avec : '{texte_actuel}')."
            )
            nom_action_resolu = None
            reponse_ia = "Je n'ai pas compris, tu peux répéter ?"
            reponse_remplacee = True

        # Garde-fou outils/armes à pied via Status.json
        action_evitee_etat = False
        if nom_action_resolu:
            nom_action_resolu, msg_remplacement = resoudre_garde_fou_equipement_a_pied(nom_action_resolu)
            if msg_remplacement:
                print(f"[Équipement à pied] Action évitée (déjà dans l'état demandé) : {msg_remplacement}")
                reponse_ia = msg_remplacement
                action_evitee_etat = True
                reponse_remplacee = True

        # Bascule propre entre roues radiales Odyssey
        actions_a_executer = []
        if nom_action_resolu:
            actions_a_executer, msg_roue = resoudre_bascule_roues_a_pied(nom_action_resolu)
            if msg_roue:
                print(f"[Roues Odyssey] Action évitée : {msg_roue}")
                reponse_ia = msg_roue
                action_evitee_etat = True
                reponse_remplacee = True

        if actions_a_executer:
            hud.afficher_commande_vaisseau(actions_a_executer[-1])
            for idx_act, act_ed in enumerate(actions_a_executer):
                if idx_act > 0:
                    time.sleep(0.25)
                res_ex = executeur_ed.executer_ordre(act_ed)
                if res_ex.evitee_etat:
                    print(f"[Anti-Toggle] {act_ed} évitée : {res_ex.message_vocal}")
                    reponse_ia = res_ex.message_vocal
                    reponse_remplacee = True
                elif res_ex.executee:
                    print(f"[Action ED] Exécution de : {act_ed} ({res_ex.tag_xml} -> {res_ex.touche_lisible})")
                else:
                    print(f"[Action ED] Échec '{act_ed}' : {res_ex.erreur}")
                    if not reponse_ia:
                        reponse_ia = "Je n'ai pas trouvé de touche clavier configurée pour cette commande."
                        reponse_remplacee = True
            if normaliser_texte(actions_a_executer[-1]) == "cibler prochain systeme de l'itineraire":
                verifier_et_recharger_itineraire_async()
        elif action_evitee_etat:
            pass
        elif not lignes_cmd_vaisseau:
            print("[SÉCURITÉ] Catalogue actions_ed.json absent ou vide — action refusée.")
        else:
            print(f"[Action ED] Commande ignorée (inconnue ou bloquée par sécurité) : {nom_action_ed}")

    if session_tts is not None and session_tts.est_interrompu():
        session_tts.annuler()
    elif session_tts is not None and session_tts.a_parle and not reponse_remplacee:
        session_tts.terminer(attendre=False)
    else:
        if session_tts is not None:
            session_tts.annuler()
        dire_vocal(reponse_ia, bloquant=False, interrompre_precedent=True, **tts_kw)

    sauvegarder_journal_async(
        texte_actuel,
        reponse_ia,
        memoire_long_terme,
        on_maj_memoire_func=maj_memoire_locale
    )


# ==============================================================================
# ACCUEIL & BOUCLE PRINCIPALE PTT / MAINS LIBRES
# ==============================================================================
_extras_sci = []
if RECHERCHE_WEB_SCIENTIFIQUE:
    _extras_sci.append("Web ON")
if CONTEXTE_EXTERNE_ACTIF and CONTEXTE_EXTERNE_FICHIERS:
    _extras_sci.append(f"Contexte {len(CONTEXTE_EXTERNE_FICHIERS)} fich.")
_txt_extras = f" [{', '.join(_extras_sci)}]" if _extras_sci else ""
print(
    f"[IA] Cerveau Multi-IA : Standard={FOURNISSEUR_IA_STANDARD}/{MODELE_IA_STANDARD} | "
    f"Scientifique={FOURNISSEUR_IA_SCIENTIFIQUE}/{MODELE_IA_SCIENTIFIQUE}{_txt_extras}"
)
accueil = generer_accueil_initial(memoire_long_terme)
print(f"[{NOM_IA}] : {accueil}")
dire_vocal(accueil, bloquant=False)

historique_conversation = []
MAX_HISTORIQUE = 10

print(f"[{NOM_IA}] En écoute PTT : {ptt_engine.decrire_declencheur()}")
fenetre_ecoute_ml_jusqua = 0.0

while True:
    try:
        # 1. Déclenchement PTT (HOTAS natif, clavier de secours ou bascule Toggle)
        if ptt_engine.est_ptt_actif():
            fenetre_ecoute_ml_jusqua = 0.0
            if arreter_parole():
                time.sleep(0.05)

            preroll_audio = ptt_engine.consommer_preroll_ptt()
            ptt_engine.marquer_enregistrement_en_cours(True)
            try:
                texte_actuel = enregistrer_et_transcrire(
                    touche_micro=TOUCHE_MICRO,
                    nom_ia=NOM_IA,
                    mode_actuel=gestionnaire_modes.mode_actuel,
                    on_debut_ecoute=lambda: hud.definir_etat_micro(True),
                    on_fin_ecoute=lambda: hud.definir_etat_micro(False),
                    est_touche_maintenue_func=ptt_engine.est_ptt_actif,
                    pre_roll_audio=preroll_audio,
                )
            finally:
                ptt_engine.marquer_enregistrement_en_cours(False)
                ptt_engine.forcer_fin_toggle()

            _traiter_commande_vocale(texte_actuel)
            continue

        # 2. Mode Mains libres optionnel (mode double : "Oscar" -> réponse -> ordre, OU "Oscar, <ordre>")
        audio_ml = ptt_engine.lire_segment_mains_libres()
        if audio_ml is not None:
            en_fenetre_suite = (time.time() <= fenetre_ecoute_ml_jusqua)
            hud.definir_etat_micro(True)
            try:
                texte_ml = transcrire_audio_buffer(
                    audio_ml,
                    nom_ia=NOM_IA,
                    mode_actuel=gestionnaire_modes.mode_actuel,
                    exiger_mot_eveil=not en_fenetre_suite,
                )
            finally:
                hud.definir_etat_micro(False)

            if texte_ml == STT_MOT_EVEIL_SEUL:
                from modules.i18n import tr
                print(f"[{NOM_IA}] Mot d'éveil seul détecté -> à l'écoute de votre ordre (10 s)...")
                dire_vocal(tr("Oui Commandant ?", "Yes Commander?"), bloquant=True, interrompre_precedent=True)
                fenetre_ecoute_ml_jusqua = time.time() + 10.0
            elif texte_ml and texte_ml != STT_INCOMPRIS:
                fenetre_ecoute_ml_jusqua = 0.0
                _traiter_commande_vocale(texte_ml)
            continue

    except KeyboardInterrupt:
        print(f"\n[{NOM_IA}] Arrêt demandé par le Commandant.")
        break
    except Exception as e:
        print(f"[{NOM_IA}] Erreur boucle principale : {e}")
    time.sleep(0.04)

_nettoyage_arret()
