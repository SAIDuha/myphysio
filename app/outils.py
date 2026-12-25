import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from flask import current_app, g, request
from sqlalchemy import delete, select

from .modeles import Essai, Journal, Lien, Patient, maintenant

PARIS = ZoneInfo("Europe/Paris")  # même heure qu'en Allemagne
ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
CODE = re.compile(r"\b([2-9A-HJKMNP-Z]{3})-([2-9A-HJKMNP-Z]{3})\b")
JOURS = ["Lun.", "Mar.", "Mer.", "Jeu.", "Ven.", "Sam.", "Dim."]
RYTHMES = {"tous": "Tous les jours", "deux": "1 jour sur 2", "semaine": "2 fois par semaine"}


def db():
    if "db" not in g:
        g.db = current_app.extensions["sessions"]()
    return g.db


def empreinte(genre, valeur):
    """Empreinte à sens unique, impossible à recalculer sans la clé du serveur."""
    return hmac.new(current_app.config["CLE_EMPREINTES"].encode(), f"{genre}:{valeur}".encode(), hashlib.sha256).hexdigest()


def en_local(d):
    return d.replace(tzinfo=timezone.utc).astimezone(PARIS)


def en_utc(d):
    return d.replace(tzinfo=PARIS).astimezone(timezone.utc).replace(tzinfo=None)


def adresse_ip():
    """Adresse du visiteur. Devant Render il y a toujours Cloudflare, qui la donne dans son propre en-tête."""
    return (current_app.config["RENDER"] and request.headers.get("CF-Connecting-IP")) or request.remote_addr or ""


def aujourdhui():
    return datetime.now(PARIS).date()


def bornes_du_jour(jour=None):
    jour = jour or aujourdhui()
    debut = datetime(jour.year, jour.month, jour.day)
    return en_utc(debut), en_utc(debut + timedelta(days=1))


def essai(genre, valeur, maximum, minutes):
    """Compte un essai. Rend False quand il y en a eu trop."""
    s, cle, m = db(), empreinte("essai-" + genre, valeur), maintenant()
    e = s.get(Essai, cle, with_for_update=True)
    if e is None:
        e = Essai(cle=cle, nombre=0, fin=m + timedelta(minutes=minutes))
        s.add(e)
    elif e.fin < m:
        e.nombre, e.fin = 0, m + timedelta(minutes=minutes)
    e.nombre += 1
    s.commit()
    return e.nombre <= maximum


def oublie_essais(genre, valeur):
    db().execute(delete(Essai).where(Essai.cle == empreinte("essai-" + genre, valeur)))


def note(action, patient_id=None):
    db().add(Journal(action=action, patient_id=patient_id))


def nouveau_code(patient):
    """Code à usage unique, valable 48 heures."""
    c = "".join(secrets.choice(ALPHABET) for _ in range(6))
    code = c[:3] + "-" + c[3:]
    patient.code, patient.code_fin = empreinte("code", code), maintenant() + timedelta(hours=48)
    return code


def patient_du_code(code):
    p = db().scalar(select(Patient).where(Patient.code == empreinte("code", code)).with_for_update())
    return p if p and p.code_fin and p.code_fin > maintenant() else None


def nouveau_lien(patient):
    """Lien personnel de 90 jours, prolongé à chaque visite. Trois liens actifs au plus."""
    s, jeton = db(), secrets.token_urlsafe(32)
    s.add(Lien(patient_id=patient.id, empreinte=empreinte("lien", jeton), fin=maintenant() + timedelta(days=90)))
    s.flush()
    anciens = s.scalars(select(Lien).where(Lien.patient_id == patient.id).order_by(Lien.id.desc()).offset(3)).all()
    for a in anciens:
        s.delete(a)
    return current_app.config["ADRESSE"] + "/p/" + jeton


def patient_du_jeton(jeton):
    lien = db().scalar(select(Lien).where(Lien.empreinte == empreinte("lien", jeton)))
    if not lien or lien.fin < maintenant():
        return None
    if lien.fin < maintenant() + timedelta(days=80):
        lien.fin = maintenant() + timedelta(days=90)
        db().commit()
    return db().get(Patient, lien.patient_id)


def bilan(patient, seances):
    """Résumé du patient depuis que son programme a été donné ou changé."""
    if not patient.programme_le:
        return dict(etat="vide", texte="Sans programme", faites=0, prevues=0)
    utiles = [x for x in seances if x.faite_le >= patient.programme_le]
    faits = {en_local(x.faite_le).date() for x in utiles}
    jours = min(7, (aujourdhui() - en_local(patient.programme_le).date()).days + 1)
    faites = sum(1 for d in faits if (aujourdhui() - d).days < 7)
    prevues = {"tous": jours, "deux": (jours + 1) // 2, "semaine": max(1, round(jours * 2 / 7))}[patient.rythme]
    recentes = [x for x in utiles if (aujourdhui() - en_local(x.faite_le).date()).days < 7]
    if any(x.avis == "mal" for x in recentes):
        return dict(etat="mal", texte="A eu mal", faites=faites, prevues=prevues)
    if not utiles:
        if jours >= 3:
            return dict(etat="rien", texte="Rien fait", faites=0, prevues=prevues)
        return dict(etat="neuf", texte="Vient de commencer", faites=0, prevues=prevues)
    return dict(etat="bien", texte=f"{min(faites, prevues)} sur {prevues}", faites=faites, prevues=prevues)
