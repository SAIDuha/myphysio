import hashlib
import hmac
import json
import os
import re
from datetime import timedelta

import pytest
from sqlalchemy import select
from werkzeug.security import generate_password_hash

import app.whatsapp as w
from app import cree_app, installe
from app.modeles import Base, Exercice, Identite, Lien, Patient, Seance, Utilisateur, maintenant
from app.mouvements import ATTENDU, M, VERSIONS, versions_possibles


@pytest.fixture
def a(tmp_path, _env):
    base = os.environ.get("TEST_BASE") or f"sqlite:///{tmp_path / 't.db'}"
    app = cree_app(LOCAL=False, BASE=base, SECRET_KEY="s" * 40, CLE_EMPREINTES="e" * 40, ADRESSE="https://exemple.fr", PROXIES=0,
                   WA_NUMERO="4915100000000", WA_NUMERO_ID="42", WA_COMPTE="77", WA_JETON="jeton", WA_SECRET="secret", WA_VERIFICATION="mot")
    Base.metadata.drop_all(app.extensions["moteur"])
    installe(app)
    with app.extensions["sessions"]() as s:
        s.add(Utilisateur(email="amine@exemple.fr", mot_de_passe=generate_password_hash("motdepasse-long"), code=generate_password_hash("258036"), version=1))
        s.commit()
    yield app
    app.extensions["moteur"].dispose()


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setattr("app.films.VIDEO_SEULEMENT", False)
    for k, v in dict(DATABASE_URL="sqlite://", CLE_SECRETE="s" * 40, CLE_EMPREINTES="e" * 40, ADRESSE="https://exemple.fr").items():
        monkeypatch.setenv(k, v)


class Client:
    def __init__(self, app):
        self.c = app.test_client()

    def get(self, u, **k):
        return self.c.get(u, base_url="https://exemple.fr", **k)

    def csrf(self):
        with self.c.session_transaction(base_url="https://exemple.fr") as s:
            return s.setdefault("csrf", "x" * 20)

    def post(self, u, data=None, js=None):
        if js is not None:
            return self.c.post(u, json=js, headers={"X-CSRF": self.csrf()}, base_url="https://exemple.fr")
        return self.c.post(u, data=dict(data or {}, csrf=self.csrf()), base_url="https://exemple.fr")


@pytest.fixture
def amine(a, _env):
    c = Client(a)
    assert c.post("/connexion", dict(email="amine@exemple.fr", mot_de_passe="motdepasse-long")).status_code == 302
    return c


def base(a):
    return a.extensions["sessions"]()


def donne(a, amine, prenom="Test", langue="fr"):
    """Crée un patient avec deux exercices validés et rend (id, code du QR)."""
    with base(a) as s:
        xs = s.scalars(select(Exercice).order_by(Exercice.id).limit(2)).all()
        for x in xs:
            x.statut = "valide"
        s.commit()
        ids = [x.id for x in xs]
    r = amine.post("/patients/nouveau", dict(prenom=prenom, langue=langue, ambiance="f", accord="oui"))
    pid = int(r.location.split("pour=")[1])
    r = amine.post(f"/patients/{pid}/programme", js=dict(rythme="tous", lignes=[dict(id=i, s=3, f=10, cote="", version="") for i in ids]))
    assert r.status_code == 200, r.data
    code = re.search(r"Code <b>(\S+)</b>", amine.get(f"/patients/{pid}/qr").text).group(1)
    return pid, code, ids


def whatsapp(a, texte, numero="33611111111", ident=None, mid="m1", secret="secret", ligne="42"):
    m = dict(id=mid, type="text", text=dict(body=texte), timestamp="1")
    if numero:
        m["from"] = numero
    if ident:
        m["from_user_id"] = ident
    brut = json.dumps(dict(object="whatsapp_business_account", entry=[dict(changes=[dict(field="messages", value=dict(metadata=dict(phone_number_id=ligne), messages=[m]))])])).encode()
    sig = "sha256=" + hmac.new(secret.encode(), brut, hashlib.sha256).hexdigest()
    return a.test_client().post("/webhook/whatsapp", data=brut, headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"}, base_url="https://exemple.fr")


@pytest.fixture
def meta(monkeypatch):
    envois = []

    class R:
        status_code = 200

    def post(url, json, headers, timeout):
        envois.append(dict(url=url, corps=json, headers=headers))
        return R()
    monkeypatch.setattr(w.requests, "post", post)
    return envois


def jeton(envois):
    return re.search(r"/p/([\w-]+)", envois[-1]["corps"]["text"]["body"]).group(1)


def test_les_150_mouvements():
    n = {}
    for x in M:
        n[x["zone"]] = n.get(x["zone"], 0) + 1
        m = x["mouvement"]
        assert all(x[k].strip() for k in ("nom_fr", "nom_de", "consigne_fr", "consigne_de")) and m["a"].keys() == m["b"].keys() and m["a"] != m["b"], x["nom_fr"]
        assert set(versions_possibles(x["un_cote"], x["tenu"], x["elastique"], x["charge"])) <= set(VERSIONS)
    assert n == ATTENDU and len(M) == 150 == len({x["nom_fr"] for x in M}) == len({x["nom_de"] for x in M})


def test_tous_les_mouvements_passent_dans_l_atelier(a, _env):
    from app.amine import _propre
    for x in M:
        assert _propre(x["mouvement"])["a"].keys() == x["mouvement"]["a"].keys(), x["nom_fr"]


def test_installation_repetable(a, _env):
    installe(a)
    with base(a) as s:
        xs = s.scalars(select(Exercice)).all()
        assert len(xs) == 150 and {x.statut for x in xs} == {"brouillon"}


def test_pages_fermees_sans_connexion(a, _env):
    c = Client(a)
    for u in ("/", "/patients", "/patients/1", "/patients/1/qr", "/patients/1/programme", "/patients/1/reglages", "/patients/nouveau", "/exercices", "/validation", "/atelier", "/admin", "/admin/compte"):
        assert c.get(u).status_code == 302 and "/connexion" in c.get(u).location, u
    assert c.get("/patients/1/relie.json").status_code == 401


def test_toutes_les_pages(a, amine):
    pid, _, ids = donne(a, amine)
    for u in ("/", "/patients", f"/patients/{pid}", f"/patients/{pid}/reglages", f"/patients/{pid}/programme", f"/patients/{pid}/qr", "/patients/nouveau", "/exercices", f"/exercices?pour={pid}", "/validation", "/atelier", f"/atelier/{ids[0]}",
              "/admin/compte", "/confidentialite", "/hors-ligne", "/sw.js", "/manifest.webmanifest", "/sante"):
        assert amine.get(u).status_code == 200, u


def test_csrf_et_blocage_des_essais(a, _env):
    c = Client(a)
    assert c.c.post("/connexion", data=dict(email="amine@exemple.fr", mot_de_passe="motdepasse-long"), base_url="https://exemple.fr").status_code == 400
    codes = [c.post("/connexion", dict(email="amine@exemple.fr", mot_de_passe="non")).status_code for _ in range(7)]
    assert codes == [401] * 6 + [429]
    assert c.post("/connexion", dict(email="amine@exemple.fr", mot_de_passe="motdepasse-long")).status_code == 429


def test_redirection_sure(a, _env):
    for mauvais in ("//pirate.fr", "https://pirate.fr", "/\\pirate.fr"):
        c = Client(a)
        assert c.post("/connexion", dict(email="amine@exemple.fr", mot_de_passe="motdepasse-long", suite=mauvais)).location == "/"


def test_verrou_apres_15_minutes(a, amine):
    with amine.c.session_transaction(base_url="https://exemple.fr") as s:
        s["vu"] -= 16 * 60
    assert "/verrou" in amine.get("/patients").location
    assert amine.get("/patients").status_code == 302
    amine.post("/verrou", dict(code="000000"))
    assert amine.get("/patients").status_code == 302
    assert amine.post("/verrou", dict(code="258036", suite="/patients")).location == "/patients"
    assert amine.get("/patients").status_code == 200


def test_changer_le_mot_de_passe_deconnecte_les_autres(a, amine):
    autre = Client(a)
    autre.post("/connexion", dict(email="amine@exemple.fr", mot_de_passe="motdepasse-long"))
    assert autre.get("/").status_code == 200
    amine.post("/admin/compte", dict(quoi="mdp", actuel="motdepasse-long", nouveau="un-autre-bien-long"))
    assert amine.get("/").status_code == 200 and autre.get("/").status_code == 302


def test_un_brouillon_ne_part_jamais(a, amine, meta):
    pid, code, ids = donne(a, amine)
    with base(a) as s:
        brouillon = s.scalar(select(Exercice.id).where(Exercice.statut == "brouillon"))
    assert amine.post(f"/patients/{pid}/programme", js=dict(rythme="tous", lignes=[dict(id=brouillon, s=3, f=10)])).status_code == 400
    whatsapp(a, code)
    page = f"/p/{jeton(meta)}"
    with base(a) as s:
        x = s.get(Exercice, ids[0])
        nom, x.statut = x.nom_fr, "brouillon"
        s.commit()
    assert nom not in a.test_client().get(page, base_url="https://exemple.fr").text


def test_validation(a, amine):
    with base(a) as s:
        i = s.scalar(select(Exercice.id).order_by(Exercice.id))
    for avis, statut in (("souvent", "valide"), ("jamais", "masque"), ("relire", "brouillon"), ("parfois", "valide")):
        amine.post(f"/exercices/{i}/avis", dict(avis=avis))
        with base(a) as s:
            assert s.get(Exercice, i).statut == statut


def test_atelier(a, amine):
    x = M[20]
    d = dict(zone="Genou", nom_fr="Le mien", nom_de="Meins", consigne_fr="Doucement.", consigne_de="Langsam.", series="3", fois="8", tenu="0", mouvement=x["mouvement"], valider=False, un_cote=True)
    assert amine.post("/atelier", js=d).status_code == 200
    with base(a) as s:
        e = s.scalar(select(Exercice).where(Exercice.nom_fr == "Le mien"))
        assert e.statut == "brouillon" and e.un_cote
    assert amine.post(f"/atelier/{e.id}", js=dict(d, valider=True)).status_code == 200
    assert amine.post(f"/atelier/{e.id}", js=dict(d, valider=False)).status_code == 400
    assert amine.post("/atelier", js=dict(d, nom_de="")).status_code == 400
    mauvais = dict(x["mouvement"], acc=[["elastique", "m", '1"/><script>', 3]])
    assert amine.post("/atelier", js=dict(d, mouvement=mauvais)).status_code == 400


def test_whatsapp_verification(a, _env):
    c = a.test_client()
    assert c.get("/webhook/whatsapp?hub.mode=subscribe&hub.verify_token=mot&hub.challenge=123").data == b"123"
    assert c.get("/webhook/whatsapp?hub.mode=subscribe&hub.verify_token=faux&hub.challenge=123").status_code == 403


def test_whatsapp_signature(a, amine, meta):
    _, code, _ = donne(a, amine)
    assert whatsapp(a, code, secret="autre").status_code == 403 and not meta
    assert whatsapp(a, code, ligne="99").status_code == 200 and not meta


def test_parcours_whatsapp(a, amine, meta):
    pid, code, ids = donne(a, amine, prenom="Nadia")
    assert whatsapp(a, f"Salut, mon code est {code}").status_code == 200
    e = meta[0]
    assert e["corps"]["to"] == "33611111111" and e["url"].endswith("/42/messages") and e["headers"]["Authorization"] == "Bearer jeton"
    t = e["corps"]["text"]["body"]
    assert "Nadia" not in t and "Tourner" not in t and "33611111111" not in t
    j = jeton(meta)
    c = a.test_client()
    r = c.get(f"/p/{j}", base_url="https://exemple.fr")
    assert r.status_code == 200 and "Nadia" in r.text and r.headers["Referrer-Policy"] == "no-referrer" and r.headers["Cache-Control"] == "no-store"
    assert c.get(f"/p/{j}/manifest.webmanifest", base_url="https://exemple.fr").json["start_url"] == f"/p/{j}"
    # le même message renvoyé par Meta ne compte pas deux fois, le code ne sert qu'une fois
    whatsapp(a, code)
    assert len(meta) == 1
    whatsapp(a, code, numero="33699999999", mid="m2")
    assert "plus valable" in meta[-1]["corps"]["text"]["body"]
    # ensuite « salut » suffit
    whatsapp(a, "salut", mid="m3")
    assert jeton(meta) != j and c.get(f"/p/{j}", base_url="https://exemple.fr").status_code == 200
    # ressenti, envoyé deux fois à cause du réseau : compté une fois
    for _ in range(2):
        assert c.post(f"/p/{j}/ressenti", json=dict(avis="mal", exercice=ids[0], envoi="abcdefgh1"), base_url="https://exemple.fr").status_code == 200
    assert c.post(f"/p/{j}/ressenti", json=dict(avis="mal", exercice=9999, envoi="abcdefgh2"), base_url="https://exemple.fr").status_code == 400
    with base(a) as s:
        assert len(s.scalars(select(Seance)).all()) == 1
    assert "Nadia a eu mal" in amine.get(f"/patients/{pid}").text
    # rien de lisible dans la base : ni numéro, ni lien
    with base(a) as s:
        tout = " ".join(str(v) for t in Base.metadata.sorted_tables for l in s.execute(t.select()) for v in l)
        assert "33611111111" not in tout and j not in tout and code not in tout


def test_patient_qui_cache_son_numero(a, amine, meta):
    _, code, _ = donne(a, amine)
    whatsapp(a, code, numero=None, ident="FR.abc123")
    assert meta[0]["corps"]["recipient"] == "FR.abc123" and "to" not in meta[0]["corps"]
    whatsapp(a, "salut", numero=None, ident="FR.abc123", mid="m2")
    assert "/p/" in meta[1]["corps"]["text"]["body"]


def test_numero_puis_identifiant(a, amine, meta):
    """Un patient connu par son numéro reste reconnu le jour où il le cache."""
    _, code, _ = donne(a, amine)
    whatsapp(a, code)
    whatsapp(a, "salut", ident="FR.abc", mid="m2")
    whatsapp(a, "salut", numero=None, ident="FR.abc", mid="m3")
    assert "/p/" in meta[2]["corps"]["text"]["body"]


def test_inconnu_et_langue(a, amine, meta):
    for i in range(5):
        whatsapp(a, "salut", mid=f"i{i}")
    assert len(meta) == 3 and "QR" in meta[0]["corps"]["text"]["body"]
    _, code, _ = donne(a, amine, langue="de")
    whatsapp(a, code, mid="c")
    assert "persönliche Seite" in meta[-1]["corps"]["text"]["body"]


def test_whatsapp_en_panne(a, amine, monkeypatch):
    _, code, _ = donne(a, amine)

    def post(*x, **k):
        raise w.requests.ConnectionError
    monkeypatch.setattr(w.requests, "post", post)
    assert whatsapp(a, code).status_code == 200


def test_code_expire(a, amine, meta):
    pid, code, _ = donne(a, amine)
    with base(a) as s:
        s.get(Patient, pid).code_fin = maintenant() - timedelta(minutes=1)
        s.commit()
    whatsapp(a, code)
    assert "/p/" not in meta[0]["corps"]["text"]["body"]


def test_couper_et_supprimer(a, amine, meta):
    pid, code, _ = donne(a, amine)
    whatsapp(a, code)
    page = f"/p/{jeton(meta)}"
    amine.post(f"/patients/{pid}/reglages", dict(quoi="couper"))
    assert a.test_client().get(page, base_url="https://exemple.fr").status_code == 404
    amine.post(f"/patients/{pid}/reglages", dict(quoi="supprimer", confirme="autre"))
    with base(a) as s:
        assert s.get(Patient, pid)
    amine.post(f"/patients/{pid}/reglages", dict(quoi="supprimer", confirme="Test"))
    with base(a) as s:
        assert not s.get(Patient, pid) and not s.scalars(select(Lien)).all() and not s.scalars(select(Identite)).all()


def test_entree_directe_sans_whatsapp(a, amine):
    a.config["WA_JETON"] = ""
    _, code, _ = donne(a, amine)
    c = a.test_client()
    assert c.get(f"/entrer/{code}", base_url="https://exemple.fr").status_code == 200
    r = c.post(f"/entrer/{code}", base_url="https://exemple.fr")
    assert r.status_code == 302 and c.get(r.location, base_url="https://exemple.fr").status_code == 200
    assert c.post(f"/entrer/{code}", base_url="https://exemple.fr").status_code == 404


def test_prenom_piege(a, amine, meta):
    pid, code, _ = donne(a, amine, prenom="</script><script>alert(1)")
    whatsapp(a, code)
    for t in (amine.get(f"/patients/{pid}").text, amine.get("/patients").text, a.test_client().get(f"/p/{jeton(meta)}", base_url="https://exemple.fr").text):
        assert "<script>alert" not in t


def test_reglages_obligatoires(monkeypatch):
    monkeypatch.delenv("LOCAL", raising=False)
    monkeypatch.setenv("CLE_SECRETE", "")
    with pytest.raises(RuntimeError):
        cree_app()


def test_brancher_whatsapp(a, amine, monkeypatch):
    appels, etat = [], dict(status="PENDING", numero="+49 151 00000000", erreur=None)

    def request(methode, url, headers, timeout, **k):
        appels.append((methode, url.split("/", 4)[4], k.get("json")))

        class R:
            status_code = 400 if etat["erreur"] else 200

            def json(self):
                return dict(error=dict(code=etat["erreur"], message="x")) if etat["erreur"] else dict(display_phone_number=etat["numero"], verified_name="MyPhysio", status=etat["status"], success=True)
        return R()
    monkeypatch.setattr(w.requests, "request", request)
    assert "code PIN de 6 chiffres, notez-le" in amine.post("/admin", dict(pin="")).text and [x[1] for x in appels] == ["42", "77/subscribed_apps"]
    t = amine.post("/admin", dict(pin="123456")).text
    assert "Réception des messages activée" in t and [x[1] for x in appels[-3:]] == ["42", "42/register", "77/subscribed_apps"]
    assert appels[-2][2] == dict(messaging_product="whatsapp", pin="123456")
    etat["status"] = "CONNECTED"
    amine.post("/admin", dict(pin=""))
    assert [x[1] for x in appels[-2:]] == ["42", "77/subscribed_apps"]
    etat["numero"] = "+33 6 00"
    assert "ne correspond pas" in amine.post("/admin").text
    etat["erreur"] = 190
    assert "permanent" in amine.post("/admin").text
    a.config["WA_COMPTE"] = ""
    assert "WHATSAPP_COMPTE_ID" in amine.post("/admin").text


def test_plus_de_demonstration(a, amine):
    assert amine.get("/simulation").status_code == 404
    with base(a) as s:
        assert not s.scalars(select(Patient)).all()


def test_destinataire_pas_autorise(a, amine, monkeypatch):
    """Avec le numéro d'essai de Meta, l'écran dit quoi faire."""
    _, code, _ = donne(a, amine)

    class R:
        status_code = 400

        def json(self):
            return dict(error=dict(code=131030))
    monkeypatch.setattr(w.requests, "post", lambda *x, **k: R())
    assert whatsapp(a, code).status_code == 200
    assert "ajoutez le numéro du destinataire" in amine.get("/admin").text.replace("&#39;", "'")


def test_render(monkeypatch, tmp_path):
    for k, v in dict(RENDER="true", RENDER_EXTERNAL_URL="https://myphysio.onrender.com", ADRESSE="", DATABASE_URL=f"sqlite:///{tmp_path / 'r.db'}").items():
        monkeypatch.setenv(k, v)
    r = cree_app()
    installe(r)
    assert r.config["ADRESSE"] == "https://myphysio.onrender.com" and len(r.config["WA_VERIFICATION"]) == 32
    from app.outils import adresse_ip
    with r.test_request_context("/", headers={"CF-Connecting-IP": "203.0.113.9", "X-Forwarded-For": "1.2.3.4"}):
        assert adresse_ip() == "203.0.113.9"
    for i in range(16):
        x = r.test_client().post("/entrer/ABC-234", base_url="https://myphysio.onrender.com", headers={"CF-Connecting-IP": f"203.0.113.{i}"})
        assert x.status_code == 404


def test_video(a, amine):
    """La vidéo part avec le bon geste, jamais avec une version que la vidéo ne montre pas."""
    import os
    from app.films import FILMS, film
    with base(a) as s:
        toutes = {x.cle: x for x in s.scalars(select(Exercice))}
        for cle, nom in FILMS.items():
            for ext in (".mp4", ".jpg", "-v.jpg"):
                assert os.path.exists(os.path.join(a.static_folder, "video", f"{nom}{ext}"))
            x = toutes[cle]
            assert film(x) == film(x, "lent") == nom and film(x, "facile") is None and film(x, "tenu") is None and film(x, "", "gauche") is None
            x.mouvement = {**x.mouvement, "ga": -1}
            assert film(x) is None
            s.rollback()


def test_seulement_les_videos(a, amine, monkeypatch):
    """Sans vidéo, l'exercice sort de l'appli et des programmes ; il revient, à valider, quand sa vidéo arrive."""
    from app import films
    from app.modeles import Ligne
    pid, _, ids = donne(a, amine)
    monkeypatch.setattr(films, "VIDEO_SEULEMENT", True)
    installe(a)
    with base(a) as s:
        assert {x.cle for x in s.scalars(select(Exercice).where(Exercice.statut != "retire"))} == set(films.FILMS)
        assert not s.scalars(select(Ligne).where(Ligne.exercice_id.in_(ids))).all()
    assert f"sur {len(films.FILMS)}" in amine.get("/validation").text
    assert amine.post(f"/patients/{pid}/programme", js=dict(rythme="tous", lignes=[dict(id=ids[0], s=3, f=10)])).status_code == 400
    amine.post(f"/exercices/{ids[0]}/avis", dict(avis="souvent"))
    monkeypatch.setitem(films.FILMS, M[0]["zone"] + "/" + M[0]["nom_fr"], "squat")
    installe(a)
    with base(a) as s:
        assert s.scalar(select(Exercice.statut).where(Exercice.cle == M[0]["zone"] + "/" + M[0]["nom_fr"])) == "brouillon"


def test_amine_ne_voit_que_l_essentiel(a, amine):
    """WhatsApp et les réglages techniques ne sont que sur /admin, et /admin demande la connexion."""
    for u in ("/", "/patients", "/exercices"):
        t = amine.get(u).text
        assert "/admin" not in t and "WhatsApp" not in t and "confidentialite" not in t
    assert "Brancher WhatsApp" in amine.get("/admin").text or "WhatsApp" in amine.get("/admin").text
    assert a.test_client().get("/whatsapp").status_code == 404 and a.test_client().get("/compte").status_code == 404
    r = a.test_client().get("/admin", base_url="https://exemple.fr")
    assert r.status_code == 302 and "/connexion" in r.location and "suite=/admin" in r.location.replace("%2F", "/")
    assert "confidentialite" not in a.test_client().get("/connexion", base_url="https://exemple.fr").text
