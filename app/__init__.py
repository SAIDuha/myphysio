import hashlib
import hmac
import os
import secrets
from datetime import timedelta
from pathlib import Path

from flask import Flask, abort, g, render_template, request, session
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from werkzeug.middleware.proxy_fix import ProxyFix

from .modeles import Base

RACINE = Path(__file__).resolve().parent.parent


def _oui(nom, defaut="non"):
    return os.environ.get(nom, defaut).strip().lower() in ("oui", "1", "true", "yes")


def adresse_base(url):
    for debut in ("postgres://", "postgresql://"):
        if url.startswith(debut):
            return "postgresql+psycopg://" + url[len(debut):]
    return url


def cree_app(**reglages):
    app = Flask(__name__)
    e = os.environ.get
    app.config.update(
        LOCAL=_oui("LOCAL"), BASE=e("DATABASE_URL", ""), SECRET_KEY=e("CLE_SECRETE", ""), CLE_EMPREINTES=e("CLE_EMPREINTES", ""),
        ADRESSE=(e("ADRESSE") or e("RENDER_EXTERNAL_URL", "")).rstrip("/"), RENDER=bool(e("RENDER")), PROXIES=int(e("NOMBRE_PROXYS", "1")),
        WA_NUMERO=e("WHATSAPP_NUMERO", "").replace(" ", "").lstrip("+"), WA_NUMERO_ID=e("WHATSAPP_NUMERO_ID", ""), WA_JETON=e("WHATSAPP_JETON", ""),
        WA_SECRET=e("WHATSAPP_SECRET_APP", ""), WA_VERIFICATION=e("WHATSAPP_MOT_VERIFICATION", ""), WA_COMPTE=e("WHATSAPP_COMPTE_ID", ""), WA_API=e("WHATSAPP_VERSION_API", "v26.0"),
        EDITEUR=e("EDITEUR_NOM", ""), EDITEUR_ADRESSE=e("EDITEUR_ADRESSE", ""), EDITEUR_CONTACT=e("EDITEUR_CONTACT", ""), EDITEUR_DPO=e("EDITEUR_DPO", ""), HEBERGEUR=e("HEBERGEUR", ""),
        MAX_CONTENT_LENGTH=1024 * 1024, VERROU_MINUTES=15,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12), SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(reglages)
    c = app.config
    if c["LOCAL"]:  # essai sur un ordinateur, sans hébergeur
        c["BASE"] = c["BASE"] or f"sqlite:///{RACINE / 'myphysio.db'}"
        for k in ("SECRET_KEY", "CLE_EMPREINTES"):
            f = RACINE / f".{k.lower()}"  # gardées d'un lancement à l'autre
            if not c[k]:
                if not f.exists():
                    f.write_text(secrets.token_hex(32))
                    f.chmod(0o600)
                c[k] = f.read_text().strip()
        c["ADRESSE"] = c["ADRESSE"] or "http://localhost:8000"
        c["SESSION_COOKIE_SECURE"] = False
    else:
        manque = [n for n, k in (("DATABASE_URL", "BASE"), ("CLE_SECRETE", "SECRET_KEY"), ("CLE_EMPREINTES", "CLE_EMPREINTES"), ("ADRESSE", "ADRESSE")) if not c[k]]
        if manque:
            raise RuntimeError("Réglages manquants : " + ", ".join(manque) + ". Voir le fichier .env.example.")
        if len(c["SECRET_KEY"]) < 32 or len(c["CLE_EMPREINTES"]) < 32:
            raise RuntimeError("CLE_SECRETE et CLE_EMPREINTES doivent faire au moins 32 caractères.")
        if not c["ADRESSE"].startswith("https://"):
            raise RuntimeError("ADRESSE doit commencer par https://")
        c["SESSION_COOKIE_SECURE"] = True
        if c["PROXIES"]:
            app.wsgi_app = ProxyFix(app.wsgi_app, x_for=c["PROXIES"], x_proto=1, x_host=1)

    if not c["WA_VERIFICATION"]:  # mot de vérification stable, affiché dans Compte, Brancher WhatsApp
        c["WA_VERIFICATION"] = hmac.new(c["SECRET_KEY"].encode(), b"mot-de-verification", hashlib.sha256).hexdigest()[:32]

    url = adresse_base(c["BASE"])
    moteur = create_engine(url, pool_pre_ping=True)
    if url.startswith("sqlite"):
        @event.listens_for(moteur, "connect")
        def _cles(cnx, _):
            cnx.execute("PRAGMA foreign_keys=ON")
    app.extensions["moteur"] = moteur
    app.extensions["sessions"] = sessionmaker(moteur, expire_on_commit=False)

    dossier = RACINE / "app" / "static"
    version = str(int(max(f.stat().st_mtime for f in dossier.rglob("*") if f.is_file())))
    c["VERSION"] = version

    from .amine import amine
    from .patient import patient
    from .whatsapp import wa
    app.register_blueprint(amine)
    app.register_blueprint(patient)
    app.register_blueprint(wa)

    @app.before_request
    def _csrf():
        if request.method == "POST" and request.blueprint == "amine":
            envoye = request.form.get("csrf") or request.headers.get("X-CSRF", "")
            if not session.get("csrf") or not secrets.compare_digest(envoye.encode(), session["csrf"].encode()):
                abort(400, "La page a expiré. Rechargez-la et recommencez.")

    @app.context_processor
    def _commun():
        def csrf():
            if "csrf" not in session:
                session["csrf"] = secrets.token_urlsafe(24)
            return session["csrf"]
        return dict(csrf=csrf, version=version)

    @app.after_request
    def _entetes(r):
        r.headers["Content-Security-Policy"] = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                                                "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["Referrer-Policy"] = "no-referrer" if request.blueprint == "patient" else "same-origin"
        r.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if not c["LOCAL"]:
            r.headers["Strict-Transport-Security"] = "max-age=31536000"
        if request.endpoint == "static":
            r.headers["Cache-Control"] = "public, max-age=31536000, immutable" if request.args.get("v") else "public, max-age=3600"
        elif request.endpoint != "patient.service_worker":
            r.headers["Cache-Control"] = "no-store"
        if request.endpoint != "static":
            r.headers["X-Robots-Tag"] = "noindex, nofollow"
        return r

    @app.teardown_appcontext
    def _ferme(_):
        s = g.pop("db", None)
        if s is not None:
            s.close()

    def erreur(titre, texte):
        def f(e):
            t = e.description if e.code == 400 and str(e.description).startswith("La page") else texte
            return render_template("erreur.html", titre=titre, texte=t), e.code
        return f
    app.register_error_handler(400, erreur("Ça n'a pas marché", "Une information n'est pas valable. Revenez en arrière et corrigez-la."))
    app.register_error_handler(403, erreur("Accès refusé", "Cette page ne vous est pas ouverte."))
    app.register_error_handler(404, erreur("Page introuvable", "Cette page n'existe pas ou n'existe plus."))
    app.register_error_handler(500, erreur("Un problème est survenu", "Réessayez dans un instant."))

    @app.get("/sante")
    def sante():
        with moteur.connect() as cnx:
            cnx.execute(text("select 1"))
        return "ok", 200, {"Content-Type": "text/plain"}
    return app


def installe(app):
    """Crée les tables et ajoute les mouvements qui manquent. Peut être relancé sans risque."""
    from sqlalchemy import delete, select

    from . import films
    from .modeles import Exercice, Ligne
    from .mouvements import M
    Base.metadata.create_all(app.extensions["moteur"])
    with app.extensions["sessions"]() as s:
        deja = set(s.scalars(select(Exercice.cle)))
        for m in M:
            cle = m["zone"] + "/" + m["nom_fr"]
            if cle not in deja:
                s.add(Exercice(cle=cle, statut="brouillon", **m))
        s.flush()
        for x in s.scalars(select(Exercice)):
            garde = x.cle in films.FILMS or not films.VIDEO_SEULEMENT
            if garde and x.statut == "retire":
                x.statut = "brouillon"
            elif not garde and x.statut != "retire":
                x.statut = "retire"
                s.execute(delete(Ligne).where(Ligne.exercice_id == x.id))
        s.commit()
