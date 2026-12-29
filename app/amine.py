"""L'espace d'Amine : patients, programmes, exercices, validation, atelier."""
import io
import json
import time
from datetime import datetime, timedelta
from functools import wraps

import segno
from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import delete, func, select
from werkzeug.security import check_password_hash, generate_password_hash

from . import films
from .films import film
from .modeles import Exercice, Identite, Journal, Lien, Ligne, MessageRecu, Patient, Seance, Utilisateur, maintenant
from .mouvements import VERSIONS, ZONES, versions_possibles
from .outils import (JOURS, RYTHMES, adresse_ip, aujourdhui, bilan, bornes_du_jour, db, en_local, en_utc, essai, note, nouveau_code, oublie_essais)
from .whatsapp import branche, configure, reglages_wa

amine = Blueprint("amine", __name__)
FAUX = generate_password_hash("personne")
AVIS = {"facile": ("Facile", "#9ED8C6"), "difficile": ("Difficile", "#FFB52E"), "mal": ("Mal", "#E8432D")}


# ------------------------------------------------------------ connexion
def moi():
    u = db().get(Utilisateur, session.get("qui") or 0)
    return u if u and session.get("v") == u.version else None


def connecte(f):
    @wraps(f)
    def g(*a, **k):
        u = moi()
        json_attendu = request.path.endswith(".json") or request.is_json
        if u is None:
            session.pop("qui", None)
            return (jsonify(erreur="connexion"), 401) if json_attendu else redirect(url_for("amine.connexion", suite=request.full_path if request.method == "GET" else None))
        if time.time() - session.get("vu", 0) > current_app.config["VERROU_MINUTES"] * 60:
            session["verrou"] = True
        if session.get("verrou"):
            return (jsonify(erreur="verrou"), 401) if json_attendu else redirect(url_for("amine.verrou", suite=request.full_path if request.method == "GET" else None))
        if not request.path.endswith("relie.json"):
            session["vu"] = time.time()
        return f(*a, **k)
    return g


def suite_sure():
    s = request.values.get("suite") or ""
    return s.rstrip("?") if s.startswith("/") and not s.startswith(("//", "/\\")) and "\\" not in s else url_for("amine.accueil")


@amine.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        email, mdp = request.form.get("email", "").strip().lower(), request.form.get("mot_de_passe", "")
        ici = adresse_ip() + "/" + email
        if not essai("connexion", ici, 6, 15) or not essai("connexion-compte", email, 60, 60):
            flash("Trop d'essais. Réessayez dans 15 minutes.")
            return render_template("connexion.html"), 429
        u = db().scalar(select(Utilisateur).where(Utilisateur.email == email))
        if check_password_hash(u.mot_de_passe if u else FAUX, mdp) and u:
            oublie_essais("connexion", ici)
            note("Connexion")
            db().commit()
            suite = suite_sure()
            session.clear()
            session.permanent = True
            session.update(qui=u.id, v=u.version, vu=time.time())
            return redirect(suite)
        flash("L'adresse ou le mot de passe n'est pas bon.")
        return render_template("connexion.html"), 401
    return redirect(url_for("amine.accueil")) if moi() else render_template("connexion.html")


@amine.route("/verrou", methods=["GET", "POST"])
def verrou():
    u = moi()
    if u is None or not u.code:
        session.clear()
        return redirect(url_for("amine.connexion"))
    if request.method == "POST":
        session["essais"] = session.get("essais", 0) + 1
        if not essai("verrou", u.id, 5, 15):
            session.clear()
            oublie_essais("verrou", u.id)
            db().commit()
            flash("Trop d'essais. Reconnectez-vous avec votre mot de passe.")
            return redirect(url_for("amine.connexion"))
        if check_password_hash(u.code, request.form.get("code", "")):
            oublie_essais("verrou", u.id)
            db().commit()
            session.pop("verrou", None)
            session["vu"] = time.time()
            return redirect(suite_sure())
        flash("Ce code n'est pas bon.")
    return render_template("verrou.html")


@amine.post("/verrouiller")
@connecte
def verrouiller():
    if not moi().code:
        return sortir()
    session["verrou"] = True
    return redirect(url_for("amine.verrou"))


@amine.post("/sortir")
def sortir():
    session.clear()
    return redirect(url_for("amine.connexion"))


@amine.route("/admin/compte", methods=["GET", "POST"])
@connecte
def compte():
    u, s = moi(), db()
    if request.method == "POST":
        if not check_password_hash(u.mot_de_passe, request.form.get("actuel", "")):
            if not essai("actuel", u.id, 8, 15):
                return sortir()
            flash("Le mot de passe actuel n'est pas bon.")
        elif request.form.get("quoi") == "code":
            c = request.form.get("code", "")
            if not (c.isdigit() and len(c) == 6) or len(set(c)) < 3:
                flash("Le code doit faire 6 chiffres, pas trop simples.")
            else:
                u.code = generate_password_hash(c)
                note("Code de déverrouillage changé")
                s.commit()
                flash("Votre code est enregistré.")
        else:
            n = request.form.get("nouveau", "")
            if len(n) < 12:
                flash("Le nouveau mot de passe doit faire au moins 12 caractères.")
            else:
                u.mot_de_passe, u.version = generate_password_hash(n), u.version + 1
                session["v"] = u.version
                note("Mot de passe changé")
                s.commit()
                flash("Votre mot de passe est changé. Les autres appareils sont déconnectés.")
        return redirect(url_for("amine.compte"))
    n = dict(s.execute(select(Exercice.statut, func.count()).group_by(Exercice.statut)).all())
    return render_template("compte.html", u=u, n=n)


# ------------------------------------------------------------ patients
def _bilans(patients):
    s, par = db(), {}
    for x in s.scalars(select(Seance).where(Seance.faite_le >= maintenant() - timedelta(days=8))):
        par.setdefault(x.patient_id, []).append(x)
    return {p.id: bilan(p, par.get(p.id, [])) for p in patients}


def _un(pid):
    p = db().get(Patient, pid)
    if p is None:
        abort(404)
    return p


@amine.get("/")
@connecte
def accueil():
    a, b = bornes_du_jour()
    ps = db().scalars(select(Patient).where(Patient.rdv >= a, Patient.rdv < b).order_by(Patient.rdv)).all()
    bl = _bilans(ps)
    total = db().scalar(select(func.count()).select_from(Patient))
    return render_template("accueil.html", total=total, liste=[dict(id=p.id, nom=p.prenom, langue=p.langue.upper(), heure=en_local(p.rdv).strftime("%H h %M"), **bl[p.id]) for p in ps])


@amine.get("/patients")
@connecte
def patients():
    ps = db().scalars(select(Patient).order_by(func.lower(Patient.prenom), Patient.id)).all()
    bl, (a, b) = _bilans(ps), bornes_du_jour()
    return render_template("patients.html", donnees=[dict(i=p.id, n=p.prenom, l=p.langue.upper(), e=bl[p.id]["etat"], t=bl[p.id]["texte"], j=bool(p.rdv and a <= p.rdv < b)) for p in ps])


def _lit_patient(p):
    f = request.form
    prenom = " ".join(f.get("prenom", "").split())
    if not 1 <= len(prenom) <= 60 or f.get("langue") not in ("fr", "de") or f.get("ambiance") not in ("f", "h"):
        abort(400)
    p.prenom, p.langue, p.ambiance = prenom, f["langue"], f["ambiance"]


def _lit_rdv(p):
    v = request.form.get("rdv", "")
    try:
        p.rdv = en_utc(datetime.fromisoformat(v)) if v else None
    except ValueError:
        abort(400)


@amine.route("/patients/nouveau", methods=["GET", "POST"])
@connecte
def nouveau():
    if request.method == "POST":
        p = Patient()
        _lit_patient(p)
        if not request.form.get("accord"):
            flash("Il faut l'accord du patient avant de créer sa page.")
            return render_template("nouveau.html", p=p), 400
        p.accord_le = maintenant()
        db().add(p)
        db().flush()
        note("Patient créé", p.id)
        db().commit()
        return redirect(url_for("amine.exercices", pour=p.id))
    return render_template("nouveau.html", p=None)


def _titre(p, b, seances):
    if b["etat"] == "mal":
        return f"{p.prenom} a eu mal"
    if b["etat"] == "rien":
        return f"{p.prenom} n'a rien fait"
    if b["etat"] == "vide":
        return f"{p.prenom} n'a pas de programme"
    if b["etat"] == "neuf":
        return f"{p.prenom} vient de commencer"
    dernier = [x for x in seances if x.faite_le >= p.programme_le][-1].avis
    return f"{p.prenom} trouve ça {'facile' if dernier == 'facile' else 'difficile'}"


@amine.get("/patients/<int:pid>")
@connecte
def fiche(pid):
    p = _un(pid)
    b = bilan(p, p.seances)
    jours, debut = [], en_local(p.programme_le).date() if p.programme_le else None
    premiere = min([en_local(x.faite_le).date() for x in p.seances] + ([debut] if debut else []), default=None)
    for n in range(6, -1, -1):
        d = aujourdhui() - timedelta(days=n)
        du_jour = [x.avis for x in p.seances if en_local(x.faite_le).date() == d]
        pire = next((a for a in ("mal", "difficile", "facile") if a in du_jour), None)
        texte = AVIS[pire][0] if pire else ("" if not premiere or d < premiere else "À faire" if n == 0 else "Pas fait")
        jours.append(dict(jour=JOURS[d.weekday()], texte=texte, fond=AVIS[pire][1] if pire else None))
    phrase = f"{b['faites']} séance{'s' if b['faites'] > 1 else ''} faite{'s' if b['faites'] > 1 else ''}, {b['prevues']} prévue{'s' if b['prevues'] > 1 else ''}." if p.programme_le else "Choisissez ses exercices pour commencer."
    if p.programme_le:
        maux = [x for x in p.seances if x.avis == "mal" and x.faite_le >= p.programme_le and x.exercice]
        if maux and b["etat"] == "mal":
            phrase += f" Douleur sur « {maux[-1].exercice.nom_fr} »."
    mvt = maux[-1].exercice.mouvement if p.programme_le and b["etat"] == "mal" and maux else (p.lignes[0].exercice.mouvement if p.lignes else None)
    note("Fiche ouverte", p.id)
    db().commit()
    return render_template("fiche.html", p=p, titre=_titre(p, b, p.seances), phrase=phrase, jours=jours, etat=b["etat"], mvt=mvt)


@amine.route("/patients/<int:pid>/reglages", methods=["GET", "POST"])
@connecte
def reglages(pid):
    p = _un(pid)
    if request.method == "POST":
        quoi = request.form.get("quoi")
        if quoi == "couper":
            db().execute(delete(Lien).where(Lien.patient_id == p.id))
            db().execute(delete(Identite).where(Identite.patient_id == p.id))
            p.relie_le = p.code = p.code_fin = None
            note("Accès coupé", p.id)
            flash(f"Les liens de {p.prenom} ne marchent plus. Donnez un nouveau QR code pour rouvrir l'accès.")
        elif quoi == "supprimer":
            if request.form.get("confirme", "").strip().lower() != p.prenom.lower():
                flash("Écrivez le prénom du patient pour confirmer.")
                return redirect(url_for("amine.reglages", pid=pid))
            db().execute(delete(Journal).where(Journal.patient_id == p.id))
            db().delete(p)
            note("Patient supprimé")
            db().commit()
            flash("Le patient et toutes ses données sont supprimés.")
            return redirect(url_for("amine.patients"))
        else:
            _lit_patient(p)
            _lit_rdv(p)
            flash("C'est enregistré.")
        db().commit()
        return redirect(url_for("amine.fiche", pid=pid) if quoi == "infos" else url_for("amine.reglages", pid=pid))
    return render_template("reglages.html", p=p, rdv=en_local(p.rdv).strftime("%Y-%m-%dT%H:%M") if p.rdv else "")


# ------------------------------------------------------------ programme
def _exo(x):
    return dict(id=x.id, z=x.zone, n=x.nom_fr, m=x.mouvement, p=film(x), s=x.series, f=x.fois, u=x.un_cote, v=[v for v in versions_possibles(x.un_cote, x.tenu, x.elastique, x.charge) if v not in ("droite", "gauche") and not (film(x) and v in ("facile", "tenu"))], t=x.tenu, o=x.souvent)


@amine.route("/patients/<int:pid>/programme", methods=["GET", "POST"])
@connecte
def programme(pid):
    p, s = _un(pid), db()
    if request.method == "POST":
        d = request.get_json(silent=True) or {}
        lignes, rythme = d.get("lignes"), d.get("rythme")
        if not isinstance(lignes, list) or not 1 <= len(lignes) <= 12 or rythme not in RYTHMES:
            abort(400)
        deja, propres = {l.exercice_id for l in p.lignes}, []
        for i, l in enumerate(lignes):
            x = s.get(Exercice, l.get("id")) if isinstance(l, dict) and isinstance(l.get("id"), int) else None
            if x is None or (x.statut != "valide" and x.id not in deja) or x.statut in ("brouillon", "retire"):
                abort(400, "exercice non validé")
            ns, nf, cote, version = l.get("s"), l.get("f"), l.get("cote", ""), l.get("version", "")
            ok = isinstance(ns, int) and isinstance(nf, int) and 1 <= ns <= 10 and 1 <= nf <= 60
            if not ok or cote not in (("", "droite", "gauche") if x.un_cote else ("",)) or version not in _exo(x)["v"]:
                abort(400)
            propres.append(dict(exercice_id=x.id, ordre=i, series=ns, fois=nf, cote=cote, version=version))
        avant = [(l.exercice_id, l.series, l.fois, l.cote, l.version) for l in p.lignes]
        apres = [(l["exercice_id"], l["series"], l["fois"], l["cote"], l["version"]) for l in propres]
        if avant != apres or rythme != p.rythme or not p.programme_le:
            p.programme_le = maintenant()
        p.rythme = rythme
        p.lignes = [Ligne(**l) for l in propres]
        note("Programme donné", p.id)
        s.commit()
        return jsonify(suite=url_for("amine.fiche", pid=p.id) if p.relie_le else url_for("amine.qr", pid=p.id))
    choisis = [dict(_exo(l.exercice), s=l.series, f=l.fois, cote=l.cote, version=l.version) for l in p.lignes]
    ids = {c["id"] for c in choisis}
    for i in request.args.get("plus", "").split(","):
        if i.isdigit() and int(i) not in ids and len(choisis) < 12:
            x = s.get(Exercice, int(i))
            if x and x.statut == "valide":
                ids.add(x.id)
                choisis.append(dict(_exo(x), cote="", version=""))
    if not choisis:
        return redirect(url_for("amine.exercices", pour=pid))
    return render_template("programme.html", p=p, rythmes=RYTHMES, donnees=dict(lignes=choisis, rythme=p.rythme, ambiance=p.ambiance, prenom=p.prenom,
                           versions={k: v[0] for k, v in VERSIONS.items()}, retour=url_for("amine.exercices", pour=pid)))


@amine.get("/patients/<int:pid>/qr")
@connecte
def qr(pid):
    p = _un(pid)
    if not p.lignes:
        return redirect(url_for("amine.exercices", pour=pid))
    code = nouveau_code(p)
    note("QR code affiché", p.id)
    db().commit()
    c = current_app.config
    if configure():
        from urllib.parse import quote
        phrase = "Hallo, mein Code ist " if p.langue == "de" else "Salut, mon code est "
        cible = f"https://wa.me/{c['WA_NUMERO']}?text={quote(phrase + code)}"
    else:
        cible = f"{c['ADRESSE']}/entrer/{code}"
    tampon = io.BytesIO()
    segno.make(cible, error="m").save(tampon, kind="svg", border=0, dark="#231942", xmldecl=False, svgns=True, omitsize=True)
    return render_template("qr.html", p=p, code=code, svg=tampon.getvalue().decode(), wa=configure())


@amine.get("/patients/<int:pid>/relie.json")
@connecte
def relie(pid):
    return jsonify(relie=_un(pid).code is None)  # le code disparaît dès qu'il a servi


# ------------------------------------------------------------ exercices
@amine.get("/exercices")
@connecte
def exercices():
    pour = request.args.get("pour", type=int)
    p = _un(pour) if pour else None
    xs = db().scalars(select(Exercice).where(Exercice.statut == "valide").order_by(Exercice.souvent.desc(), Exercice.id)).all()
    reste = db().scalar(select(func.count()).where(Exercice.statut == "brouillon"))
    return render_template("exercices.html", p=p, reste=reste, seulement=films.VIDEO_SEULEMENT, donnees=dict(
        exos=[_exo(x) for x in xs], zones=ZONES, pour=pour, ambiance=p.ambiance if p else "f", deja=[l.exercice_id for l in p.lignes] if p else [],
        programme=url_for("amine.programme", pid=pour) if pour else None))


@amine.get("/validation")
@connecte
def validation():
    s = db()
    zone = request.args.get("zone") if request.args.get("zone") in ZONES else None
    q = select(Exercice).where(Exercice.statut == "brouillon").order_by(Exercice.id)
    if zone:
        q = q.where(Exercice.zone == zone)
    apres = request.args.get("apres", 0, type=int)
    x = s.scalar(q.where(Exercice.id > apres).limit(1)) or s.scalar(q.limit(1))
    n = dict(s.execute(select(Exercice.zone, func.count()).where(Exercice.statut == "brouillon").group_by(Exercice.zone)).all())
    total, faits = s.scalar(select(func.count()).where(Exercice.statut != "retire")), s.scalar(select(func.count()).where(Exercice.statut.in_(("valide", "masque"))))
    masques = s.scalars(select(Exercice).where(Exercice.statut == "masque").order_by(Exercice.id)).all() if x is None else []
    return render_template("validation.html", x=x, zones=[(z, n.get(z, 0)) for z in ZONES], zone=zone, total=total, faits=faits, masques=masques, seulement=films.VIDEO_SEULEMENT, film=film(x) if x else None)


@amine.post("/exercices/<int:xid>/avis")
@connecte
def avis_exercice(xid):
    x, a = db().get(Exercice, xid), request.form.get("avis")
    if x is None or x.statut == "retire" or a not in ("souvent", "parfois", "jamais", "relire"):
        abort(400)
    if a == "relire":  # un exercice masqué revient dans la pile à relire
        if x.statut == "masque":
            x.statut = "brouillon"
    elif a == "jamais":
        x.statut = "masque"
    else:
        x.statut, x.souvent, x.valide_le = "valide", a == "souvent", maintenant()
    note("Exercice " + a)
    db().commit()
    if request.form.get("retour") == "exercices":
        return redirect(url_for("amine.exercices"))
    return redirect(url_for("amine.validation", apres=x.id - (a == "relire"), zone=request.form.get("zone") or None))


VUES = ("cote", "face", "main", "poignet", "pied", "piedface")
ACC = {"chaise": 1, "chaisef": 0, "mur": 1, "marche": 3, "coussin": 4, "table": 3, "elastique": 3, "lien": 2, "baton": 0, "haltere": 0, "balle": 3, "caisse": 0}


def _propre(m):
    """Contrôle un mouvement dessiné dans l'atelier avant de l'enregistrer."""
    nombre = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and -1000 <= v <= 1000
    if not isinstance(m, dict) or m.get("vue") not in VUES:
        raise ValueError
    r = dict(vue=m["vue"])
    for t in ("a", "b"):
        pose = m.get(t)
        if not isinstance(pose, dict) or not 1 <= len(pose) <= 40:
            raise ValueError
        r[t] = {}
        for k, v in pose.items():
            if not (isinstance(k, str) and k.isalpha() and len(k) <= 4):
                raise ValueError
            if nombre(v):
                r[t][k] = round(v, 2)
            elif isinstance(v, list) and len(v) in (2, 4) and all(map(nombre, v)):
                r[t][k] = [round(e, 2) for e in v]
            else:
                raise ValueError
    for k in ("ga", "gb", "ba", "visage", "tenu", "appui", "miroir"):
        if nombre(m.get(k)):
            r[k] = m[k]
    if m.get("cadre"):
        if len(m["cadre"]) != 4 or not all(map(nombre, m["cadre"])) or m["cadre"][2] < 40:
            raise ValueError
        r["cadre"] = m["cadre"]
    if m.get("acc"):
        r["acc"] = []
        for x in m["acc"][:4]:
            if not isinstance(x, list) or x[0] not in ACC or len(x) != ACC[x[0]] + 1 and x != ["chaise"]:
                raise ValueError
            if not all(nombre(v) or (isinstance(v, str) and v in r["a"]) for v in x[1:]):
                raise ValueError
            r["acc"].append(x)
    return r


@amine.route("/atelier", methods=["GET", "POST"])
@amine.route("/atelier/<int:xid>", methods=["GET", "POST"])
@connecte
def atelier(xid=None):
    s = db()
    x = s.get(Exercice, xid) if xid else None
    if xid and x is None:
        abort(404)
    if request.method == "POST":
        d = request.get_json(silent=True) or {}
        try:
            m = _propre(d.get("mouvement"))
            t = {k: " ".join(str(d.get(k, "")).split()) for k in ("nom_fr", "nom_de", "consigne_fr", "consigne_de")}
            if d.get("zone") not in ZONES or not all(t.values()) or max(len(t["nom_fr"]), len(t["nom_de"])) > 80 or max(len(t["consigne_fr"]), len(t["consigne_de"])) > 300:
                return jsonify(erreur="Il manque un nom, une consigne ou une zone."), 400
            n = {k: int(d.get(k)) for k in ("series", "fois", "tenu")}
            if not (1 <= n["series"] <= 10 and 1 <= n["fois"] <= 60 and 0 <= n["tenu"] <= 120):
                raise ValueError
        except (ValueError, TypeError, IndexError, KeyError):
            return jsonify(erreur="Une valeur n'est pas valable."), 400
        if n["tenu"]:
            m["tenu"] = n["tenu"]
        else:
            m.pop("tenu", None)
        if x is None:
            x = Exercice(statut="brouillon")
            s.add(x)
        for k, v in dict(t, zone=d["zone"], mouvement=m, un_cote=bool(d.get("un_cote")), elastique=bool(d.get("elastique")), charge=bool(d.get("charge")), **n).items():
            setattr(x, k, v)
        if d.get("valider"):
            x.statut, x.valide_le = "valide", maintenant()
        elif x.statut == "valide":  # un exercice déjà donné ne peut pas redevenir un brouillon en silence
            return jsonify(erreur="Cet exercice est déjà utilisé : enregistrez-le en le validant."), 400
        note("Exercice enregistré")
        s.commit()
        return jsonify(suite=url_for("amine.exercices") if x.statut == "valide" else url_for("amine.validation", apres=x.id - 1))
    base = x or s.get(Exercice, request.args.get("base", 0, type=int)) or s.scalar(select(Exercice).order_by(Exercice.id).offset(12))
    d = {k: getattr(base, k) for k in ("zone", "nom_fr", "nom_de", "consigne_fr", "consigne_de", "mouvement", "series", "fois", "tenu", "un_cote", "elastique", "charge")}
    if x is None:
        d.update(nom_fr="", nom_de="", consigne_fr="", consigne_de="")
    modeles = s.execute(select(Exercice.id, Exercice.nom_fr, Exercice.zone).order_by(Exercice.id)).all()
    return render_template("atelier.html", x=x, zones=ZONES, modeles=modeles, base=base.id, donnees=d)


# ------------------------------------------------------------ WhatsApp
# la partie technique : aucun lien n'y mène, on tape l'adresse /admin
@amine.route("/admin", methods=["GET", "POST"])
@connecte
def whatsapp():
    resultats = None
    if request.method == "POST":
        if not essai("brancher", moi().id, 8, 60):
            flash("Trop d'essais. Réessayez dans une heure.")
        else:
            resultats = branche(request.form.get("pin", "").strip())
            note("Vérification WhatsApp")
            db().commit()
    dernier = db().scalar(select(func.max(MessageRecu.recu_le)))
    refus = db().scalar(select(Journal).where(Journal.action.like("WhatsApp refuse%")).order_by(Journal.id.desc()).limit(1))
    if refus and dernier and refus.le < dernier - timedelta(minutes=5):
        refus = None  # réglé depuis
    return render_template("whatsapp.html", mot=current_app.config["WA_VERIFICATION"], refus=refus.action.split(" : ", 1)[1] if refus else None, reglages=reglages_wa(), complet=configure(), resultats=resultats, dernier=en_local(dernier).strftime("%d/%m à %H h %M") if dernier else None,
                           adresse=current_app.config["ADRESSE"] + "/webhook/whatsapp")
