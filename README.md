# MyPhysio

Application web d'Amine, kiné. Le patient scanne un QR code, écrit sur WhatsApp et reçoit un lien vers ses exercices, montrés par un bonhomme animé. Français et allemand.

## Mettre en ligne sur Render

1. Créez un dépôt GitHub **privé** et mettez-y **le contenu** de ce dossier : `render.yaml` doit être à la racine.
2. Sur Render : **New**, **Blueprint**, choisissez le dépôt.
3. Render demande deux valeurs : `AMINE_EMAIL` (votre e-mail pour les essais) et `AMINE_MOT_DE_PASSE` (12 caractères au moins). Validez.
4. Après quelques minutes, ouvrez l'adresse en `.onrender.com`, connectez-vous et choisissez le code rapide.

La base, les clés, les exercices et le compte se créent tout seuls.

Version gratuite : l'application s'endort après 15 minutes et met environ une minute à se réveiller. **La base gratuite est supprimée après 30 jours**, sans sauvegarde.

**Seulement de faux patients sur Render.** Render n'annonce pas de certification HDS, demandée en France pour les données de santé. Pour les vrais patients, déplacez l'application chez un hébergeur certifié : `Procfile`, `Dockerfile` et `docker-compose.yml` sont prêts, les réglages sont dans `.env.example`.

## Ouvrir sur un ordinateur

Avec Python 3.11 ou plus récent : `lancer.bat` sous Windows, ou `pip install -r requirements.txt` puis `python lancer.py`. C'est la vraie application, vide. Le compte se crée au premier lancement. Les patients ne peuvent pas ouvrir cette version depuis leur téléphone.

## Premiers pas d'Amine

1. **Exercices, puis À valider.** Il relit chaque mouvement : Souvent, Parfois ou Jamais. Rien ne part chez un patient sans cette relecture. Commencer par les 30 qu'il donne le plus.
2. **Nouveau patient**, ses exercices, puis le QR code.
3. **Compte** : installer l'application sur le téléphone, brancher WhatsApp.

## WhatsApp

Voir `GUIDE-WHATSAPP.md`. Avant le branchement, le QR code ouvre directement la page du patient. L'icône à donner à Meta est dans `pour-meta`.

## À savoir

- Sont enregistrés : prénom, langue, rendez-vous, programme, ressentis. Jamais le numéro de téléphone, seulement une empreinte.
- Les liens durent 90 jours et se prolongent à chaque visite. Les codes durent 48 heures et servent une fois.
- L'application se verrouille après 15 minutes sans y toucher.
- Il n'y a pas encore de double authentification, de rappels automatiques ni de comptes pour plusieurs kinés.
- La page Vie privée est un modèle à faire relire, en France et en Allemagne. Elle n'est liée nulle part pour l'instant : il faudra remettre le lien. Son adresse, `/confidentialite`, reste ouverte car Meta la demande.
- La partie technique (WhatsApp, mot de passe, code rapide) est sur `/admin`.

## Pour le développeur

`app/mouvements.py` : les 150 mouvements (seuls ceux qui ont une vidéo sont montrés, voir `VIDEO_SEULEMENT` dans `app/films.py`). `app/static/js/bonhomme.js` : le dessin. `app/amine.py`, `app/patient.py` : les pages. `app/whatsapp.py` : WhatsApp. `app/modeles.py`, `app/outils.py` : données et sécurité.

Tests : `pip install -r requirements-tests.txt` puis `pytest`. Une nouvelle colonne dans la base demande une migration. Police Gabarito : licence dans `app/static/fonts`.

## Les vidéos des exercices

Posez `nom.mp4` et `nom.jpg` dans `app/static/video`, puis ajoutez une ligne dans `app/films.py`. Sans vidéo, le dessin animé reste affiché.
