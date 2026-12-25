"""Ouvre MyPhysio sur cet ordinateur :  python lancer.py

L'application est la vraie, vide. Pour des patients, il faut la mettre en ligne : voir README.md."""
import getpass
import os
import sys

os.environ["LOCAL"] = "oui"
PORT = int(os.environ.get("PORT", "8000"))
os.environ.setdefault("ADRESSE", f"http://localhost:{PORT}")
try:
    from sqlalchemy import select

    from app import cree_app, installe
    from app.modeles import Utilisateur
    from gerer import compte
except ModuleNotFoundError as e:
    sys.exit(f"Il manque « {e.name} ». Lancez d'abord :  pip install -r requirements.txt")

app = cree_app()
installe(app)
with app.extensions["sessions"]() as s:
    vide = s.scalar(select(Utilisateur.id)) is None
if vide:
    print("\n  Premier lancement : créez le compte.")
    compte(app, input("  Adresse e-mail : "), getpass.getpass("  Mot de passe (12 caractères au moins, il ne s'affiche pas) : "))
print(f"\n  MyPhysio est ouvert : http://localhost:{PORT}\n  Pour arrêter : Ctrl + C\n")
app.run(host="127.0.0.1", port=PORT, threaded=True)
