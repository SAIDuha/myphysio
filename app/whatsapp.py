"""Le lien avec WhatsApp (API Cloud officielle de Meta).

Les messages envoyés sont neutres : aucun prénom, aucun exercice, aucune douleur.
Ils ne contiennent qu'un lien personnel."""
import hashlib
import hmac
import logging
from datetime import timedelta

import requests
from flask import Blueprint, abort, current_app, request
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from .modeles import Essai, Identite, MessageRecu, Patient, maintenant
from .outils import CODE, db, empreinte, essai, note, nouveau_lien, patient_du_code

wa = Blueprint("wa", __name__)
journal = logging.getLogger("myphysio")

TEXTES = {
    "fr": {"lien": "Bonjour, voici votre page personnelle :", "lien2": "Gardez ce lien pour vous. Pour le recevoir à nouveau, écrivez « salut ».",
           "code": "Ce code n'est plus valable. Demandez-en un nouveau à Amine."},
    "de": {"lien": "Hallo, hier ist Ihre persönliche Seite:", "lien2": "Behalten Sie diesen Link für sich. Schreiben Sie „Hallo“, um ihn erneut zu erhalten.",
           "code": "Dieser Code ist nicht mehr gültig. Bitte fragen Sie Amine nach einem neuen."},
}
INCONNU = "Bonjour, scannez d'abord le QR code donné par Amine en fin de rendez-vous.\n\nHallo, bitte scannen Sie zuerst den QR-Code, den Sie von Amine bekommen."


def configure():
    c = current_app.config
    return all(c[k] for k in ("WA_NUMERO", "WA_NUMERO_ID", "WA_JETON", "WA_SECRET", "WA_VERIFICATION"))


def reglages_wa():
    c = current_app.config
    return [(n, bool(c[k])) for n, k in (("WHATSAPP_NUMERO", "WA_NUMERO"), ("WHATSAPP_NUMERO_ID", "WA_NUMERO_ID"), ("WHATSAPP_COMPTE_ID", "WA_COMPTE"), ("WHATSAPP_JETON", "WA_JETON"),
                                         ("WHATSAPP_SECRET_APP", "WA_SECRET"))]


def _meta(methode, chemin, **k):
    """Appelle Meta et rend (réponse, erreur en clair)."""
    c = current_app.config
    try:
        r = requests.request(methode, f"https://graph.facebook.com/{c['WA_API']}/{chemin}", headers={"Authorization": "Bearer " + c["WA_JETON"]}, timeout=15, **k)
        d = r.json()
    except (requests.RequestException, ValueError):
        return None, "Meta ne répond pas. Réessayez dans un instant."
    if r.status_code >= 400:
        e = d.get("error", {}) if isinstance(d, dict) else {}
        n = e.get("code")
        clair = {190: "Le jeton n'est pas bon ou a expiré. Refaites un jeton permanent.", 10: "Le jeton n'a pas les bonnes permissions.", 200: "Le jeton n'a pas les bonnes permissions.",
                 100: "Un identifiant n'est pas bon, ou l'utilisateur système n'est pas Admin de ce compte.", 133005: "Ce code PIN n'est pas celui du numéro.",
                 133016: "Trop d'essais d'activation. Meta bloque pendant 72 heures.", 133006: "Le numéro doit d'abord être vérifié par SMS ou appel."}.get(n, str(e.get("message", "Erreur inconnue"))[:200])
        return None, f"{clair} (code Meta {n})"
    return d, None


def branche(pin):
    """Vérifie les réglages auprès de Meta, active le numéro et abonne l'application aux messages."""
    c, r = current_app.config, []
    manque = [n for n, ok in reglages_wa() if not ok]
    if manque:
        return [(False, "Remplissez d'abord les réglages marqués « Manque ».")]
    d, err = _meta("GET", c["WA_NUMERO_ID"], params={"fields": "display_phone_number,verified_name,status"})
    if err:
        return [(False, "Numéro : " + err)]
    vrai = "".join(x for x in str(d.get("display_phone_number", "")) if x.isdigit())
    if vrai and vrai != c["WA_NUMERO"]:
        return [(False, f"WHATSAPP_NUMERO ne correspond pas : Meta connaît le numéro {vrai}.")]
    r.append((True, f"Numéro trouvé : +{vrai}, nom « {d.get('verified_name', '')} »"))
    if d.get("status") != "CONNECTED":
        if not (pin.isdigit() and len(pin) == 6):
            err = "choisissez un code PIN de 6 chiffres, notez-le, puis recommencez."
        else:
            _, err = _meta("POST", c["WA_NUMERO_ID"] + "/register", json={"messaging_product": "whatsapp", "pin": pin})
    r.append((False, "Activation du numéro : " + err) if err else (True, "Numéro activé"))
    _, err = _meta("POST", c["WA_COMPTE"] + "/subscribed_apps")
    r.append((False, "Réception des messages : " + err) if err else (True, "Réception des messages activée"))
    return r


def repond(numero, identifiant, texte):
    """Réponses à envoyer pour un message reçu. Ne parle pas à Meta."""
    s = db()
    cles = [empreinte(g, v) for g, v in (("wa-id", identifiant), ("wa-numero", numero)) if v]
    if not cles:
        return []
    qui = cles[0]
    trouve = CODE.search((texte or "").upper())
    if trouve:
        if not essai("code-wa", qui, 8, 60):
            return []
        p = patient_du_code(trouve.group(0))
        if not p:
            deja = s.scalar(select(Patient).join(Identite).where(Identite.empreinte.in_(cles)))
            l = deja.langue if deja else None
            return [TEXTES[l]["code"]] if l else [TEXTES["fr"]["code"] + "\n\n" + TEXTES["de"]["code"]]
        p.code = p.code_fin = None
        p.relie_le = maintenant()
        patients = [p]
        note("WhatsApp relié", p.id)
    else:
        patients = s.scalars(select(Patient).join(Identite).where(Identite.empreinte.in_(cles)).distinct()).all()
        if not patients:
            return [INCONNU] if essai("inconnu", qui, 3, 24 * 60) else []
        if not essai("salut", qui, 5, 10):
            return []
    for p in patients:  # on complète si WhatsApp donne un nouvel identifiant
        connues = {i.empreinte for i in p.identites}
        for c in cles:
            if c not in connues:
                s.add(Identite(patient_id=p.id, empreinte=c))
    t = TEXTES[patients[0].langue]
    liens = [nouveau_lien(p) for p in patients]
    s.commit()
    return [t["lien"] + "\n" + "\n".join(liens) + "\n\n" + t["lien2"]]


def envoie(numero, identifiant, texte):
    c = current_app.config
    corps = {"messaging_product": "whatsapp", "recipient_type": "individual", "type": "text", "text": {"preview_url": False, "body": texte}}
    if numero:
        corps["to"] = numero
    else:  # le patient cache son numéro : on répond à son identifiant
        corps["recipient"] = identifiant
    r = requests.post(f"https://graph.facebook.com/{c['WA_API']}/{c['WA_NUMERO_ID']}/messages", json=corps,
                      headers={"Authorization": "Bearer " + c["WA_JETON"]}, timeout=10)
    if r.status_code >= 400:
        try:
            e = r.json().get("error", {})
        except ValueError:
            e = {}
        journal.error("WhatsApp a refusé un envoi : statut %s, code %s, type %s", r.status_code, e.get("code"), e.get("type"))
        clair = {10: "le jeton n'a pas le droit de répondre, refaites-le avec un utilisateur système Admin", 131030: "ajoutez le numéro du destinataire chez Meta (numéro d'essai)", 190: "le jeton n'est pas bon ou a expiré", 131042: "problème de paiement"}
        note(f"WhatsApp refuse : {clair.get(e.get('code'), 'erreur')} (code {e.get('code')})"[:120])
        db().commit()
        return False
    return True


@wa.get("/webhook/whatsapp")
def verifie():
    attendu = current_app.config["WA_VERIFICATION"]
    if attendu and request.args.get("hub.mode") == "subscribe" and hmac.compare_digest(request.args.get("hub.verify_token", "").encode(), attendu.encode()):
        return request.args.get("hub.challenge", ""), 200, {"Content-Type": "text/plain"}
    abort(403)


@wa.post("/webhook/whatsapp")
def recoit():
    c = current_app.config
    if not c["WA_SECRET"]:
        abort(503)
    brut = request.get_data()
    attendue = "sha256=" + hmac.new(c["WA_SECRET"].encode(), brut, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(attendue.encode(), request.headers.get("X-Hub-Signature-256", "").encode()):
        abort(403)
    donnees = request.get_json(silent=True)
    s = db()
    for entree in (donnees or {}).get("entry") or []:
        for chg in entree.get("changes") or []:
            v = chg.get("value") or {}
            if str((v.get("metadata") or {}).get("phone_number_id", "")) != str(c["WA_NUMERO_ID"]):
                continue
            contacts = v.get("contacts") or []
            for m in v.get("messages") or []:
                if not m.get("id"):
                    continue
                s.add(MessageRecu(id=hashlib.sha256(str(m["id"]).encode()).hexdigest()))
                try:
                    s.commit()
                except IntegrityError:  # Meta renvoie parfois le même message
                    s.rollback()
                    continue
                seul = contacts[0] if len(contacts) == 1 else {}
                numero = m.get("from") or seul.get("wa_id")
                ident = m.get("from_user_id") or seul.get("user_id")
                texte = (m.get("text") or {}).get("body", "")
                try:
                    for reponse in repond(numero, ident, texte):
                        envoie(numero, ident, reponse)
                except requests.RequestException as e:
                    s.rollback()
                    journal.error("WhatsApp injoignable : %s", type(e).__name__)
    s.execute(delete(MessageRecu).where(MessageRecu.recu_le < maintenant() - timedelta(days=8)))
    s.execute(delete(Essai).where(Essai.fin < maintenant() - timedelta(days=2)))
    s.commit()
    return "", 200
