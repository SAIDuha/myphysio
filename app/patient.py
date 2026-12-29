"""Les pages du patient, ouvertes par son lien personnel."""
import re

from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request, send_from_directory, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .films import film
from .modeles import Seance, maintenant
from .mouvements import VERSIONS
from .outils import adresse_ip, db, essai, note, nouveau_lien, patient_du_code, patient_du_jeton

patient = Blueprint("patient", __name__)


def _patient(jeton):
    p = patient_du_jeton(jeton) if re.fullmatch(r"[\w-]{20,80}", jeton) else None
    if p is None:
        abort(404)
    return p


def programme(p):
    """Seuls les exercices validés par Amine sortent d'ici."""
    r = []
    for l in p.lignes:
        x = l.exercice
        if x.statut in ("brouillon", "retire"):
            continue
        details = [VERSIONS[k] for k in (l.cote, l.version) if k]
        r.append(dict(id=x.id, nom=dict(fr=x.nom_fr, de=x.nom_de), consigne=dict(fr=x.consigne_fr, de=x.consigne_de), mouvement=x.mouvement, film=film(x, l.version, l.cote),
                      series=l.series, fois=l.fois, tenu=5 if l.version == "tenu" else x.tenu, cote=l.cote, version=l.version,
                      details=dict(fr=", ".join(d[0] for d in details), de=", ".join(d[1] for d in details))))
    return r


@patient.get("/p/<jeton>")
def page(jeton):
    p = patient_du_jeton(jeton) if re.fullmatch(r"[\w-]{20,80}", jeton) else None
    if p is None:
        return render_template("lien_fini.html"), 404
    return render_template("patient.html", p=p, jeton=jeton, donnees=dict(
        prenom=p.prenom, langue=p.langue, ambiance=p.ambiance, exercices=programme(p), rythme=p.rythme, version=current_app.config["VERSION"], envoi=url_for("patient.ressenti", jeton=jeton)))


@patient.get("/p/<jeton>/manifest.webmanifest")
def manifeste(jeton):
    p = _patient(jeton)
    nom = "MyPhysio"
    return _manifeste(nom, url_for("patient.page", jeton=jeton), "#E1C0B7")


@patient.post("/p/<jeton>/ressenti")
def ressenti(jeton):
    p = _patient(jeton)
    d = request.get_json(silent=True) or {}
    avis, envoi, ex = d.get("avis"), str(d.get("envoi", "")), d.get("exercice")
    siens = {l.exercice_id for l in p.lignes}
    if avis not in ("facile", "difficile", "mal") or not re.fullmatch(r"[\w-]{8,40}", envoi) or (ex is not None and ex not in siens) or (avis == "mal" and ex is None):
        abort(400)
    if not essai("ressenti", p.id, 40, 24 * 60):
        abort(429)
    s = db()
    s.add(Seance(patient_id=p.id, avis=avis, exercice_id=ex if avis == "mal" else None, envoi=envoi))
    try:
        s.commit()
    except IntegrityError:  # même envoi reçu deux fois
        s.rollback()
    return jsonify(ok=True)


@patient.route("/entrer/<code>", methods=["GET", "POST"])
def entrer(code):
    """Entrée directe par QR code, tant que WhatsApp n'est pas branché."""
    if request.method == "GET":
        return render_template("entrer.html")
    if not essai("entrer", adresse_ip(), 15, 60):
        abort(429)
    p = patient_du_code(code.upper())
    if not p:
        return render_template("lien_fini.html"), 404
    p.code = p.code_fin = None
    p.relie_le = maintenant()
    lien = nouveau_lien(p)
    note("Page ouverte par QR code", p.id)
    db().commit()
    return redirect(lien.removeprefix(current_app.config["ADRESSE"]))


def _manifeste(nom, debut, couleur):
    v = current_app.config["VERSION"]
    icone = lambda f, t, **k: dict(src=url_for("static", filename="icones/" + f, v=v), sizes=t, type="image/png", **k)
    r = jsonify(name=nom, short_name=nom, start_url=debut, scope="/", display="standalone", background_color=couleur, theme_color=couleur,
                icons=[icone("192.png", "192x192"), icone("512.png", "512x512"), icone("masque.png", "512x512", purpose="maskable")])
    r.mimetype = "application/manifest+json"
    return r


@patient.get("/manifest.webmanifest")
def manifeste_amine():
    return _manifeste("MyPhysio", "/", "#E1C0B7")


@patient.get("/sw.js")
def service_worker():
    r = current_app.make_response(render_template("sw.js"))
    r.mimetype = "application/javascript"
    r.headers["Cache-Control"] = "no-cache"
    return r


@patient.get("/hors-ligne")
def hors_ligne():
    return render_template("erreur.html", titre="Pas de réseau", texte="Vérifiez votre connexion, puis réessayez.", reessayer=True)


@patient.get("/suppression")
# aucune page n'y renvoie pour l'instant : Meta demande cette adresse pour garder l'application publiée
@patient.get("/confidentialite")
def confidentialite():
    c = current_app.config
    return render_template("confidentialite.html", e=dict(nom=c["EDITEUR"], adresse=c["EDITEUR_ADRESSE"], contact=c["EDITEUR_CONTACT"], dpo=c["EDITEUR_DPO"], hebergeur=c["HEBERGEUR"]))
