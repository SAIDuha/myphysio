"""Commandes d'administration :
    python gerer.py installer            crée les tables, les 150 mouvements et le compte d'Amine
    python gerer.py compte EMAIL         crée un compte ou change son mot de passe
    python gerer.py cles                 affiche deux clés à copier dans les réglages
"""
import getpass
import os
import secrets
import sys

from sqlalchemy import select
from werkzeug.security import generate_password_hash


def compte(app, email, mdp, remplace=True):
    from app.modeles import Utilisateur
    email = email.strip().lower()
    if len(mdp) < 12:
        sys.exit("Le mot de passe doit faire au moins 12 caractères.")
    with app.extensions["sessions"]() as s:
        u = s.scalar(select(Utilisateur).where(Utilisateur.email == email))
        if u and not remplace:
            return
        if u is None:
            u = Utilisateur(email=email, version=0)
            s.add(u)
        u.mot_de_passe, u.version = generate_password_hash(mdp), (u.version or 0) + 1
        s.commit()
    print("Compte prêt :", email)


if __name__ == "__main__":
    ordre = sys.argv[1] if len(sys.argv) > 1 else ""
    if ordre == "cles":
        print("CLE_SECRETE=" + secrets.token_hex(32) + "\nCLE_EMPREINTES=" + secrets.token_hex(32))
        sys.exit()
    if ordre not in ("installer", "compte"):
        sys.exit(__doc__)
    from app import cree_app, installe
    app = cree_app()
    installe(app)
    if ordre == "compte" and len(sys.argv) > 2:
        compte(app, sys.argv[2], getpass.getpass("Mot de passe (12 caractères au moins) : "))
    elif ordre == "installer":
        if os.environ.get("AMINE_EMAIL") and os.environ.get("AMINE_MOT_DE_PASSE"):
            compte(app, os.environ["AMINE_EMAIL"], os.environ["AMINE_MOT_DE_PASSE"], remplace=False)
        print("Installation terminée.")
