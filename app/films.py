"""Les vidéos des exercices.

Pour en ajouter une : poser nom.mp4 et nom.jpg (première image) dans app/static/video, puis une ligne ici,
avec la zone et le nom exact du mouvement. Sans vidéo, l'appli montre le dessin animé."""
from .mouvements import M

FILMS = {
    "Genou/Squat": "squat",
    "Hanche/Pont fessier": "pont",
}
# Oui : l'appli ne montre que les exercices qui ont une vidéo. Les autres sont mis de côté, pas effacés :
# ajouter une vidéo ci-dessus suffit pour que l'exercice revienne, à valider par Amine.
VIDEO_SEULEMENT = True
_ORIGINE = {m["zone"] + "/" + m["nom_fr"]: m["mouvement"] for m in M}


def film(x, version="", cote=""):
    """Le nom de la vidéo, ou None. Si Amine a changé le geste, ou donné une version plus facile, tenue ou d'un
    seul côté, la vidéo ne montre plus le bon mouvement : on garde le dessin."""
    if version in ("facile", "tenu") or cote or x.mouvement != _ORIGINE.get(x.cle):
        return None
    return FILMS.get(x.cle)
