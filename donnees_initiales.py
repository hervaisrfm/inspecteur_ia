"""
donnees_initiales.py
--------------------
Les données de départ de l'application : les vols déclarés et les personnes
enquêtées, tels qu'ils figurent dans l'énoncé du mini-projet.

Avec ce jeu de données, le moteur d'inférence doit trouver UN seul suspect :
Angelo (présent à l'EMIT le lundi, jaloux de Tsiry Elias). Si ce n'est pas le
cas, c'est que le moteur a un bug.
"""

from modeles import Vol, Presence, Personne

VOLS_INITIAUX = [
    Vol(victime="Tsiry Elias", jour="lundi", lieu="EMIT"),
    Vol(victime="Vonjy Herizo", jour="mardi", lieu="bar"),
    Vol(victime="Larissa", jour="jeudi", lieu="stade d'Ampasambazaha"),
]

PERSONNES_INITIALES = [
    # Clairio est sans argent, mais sa présence attestée (bar, mercredi)
    # ne correspond à aucun vol déclaré : il ne doit PAS être suspect.
    Personne(
        nom="Clairio",
        presences=[Presence(jour="mercredi", lieu="bar")],
        sans_argent=True,
    ),
    # Vonjy Herizo est la victime du vol du mardi au bar : en vertu de la
    # règle R3, il n'est jamais suspect de son propre vol.
    Personne(
        nom="Vonjy Herizo",
        presences=[Presence(jour="mardi", lieu="bar")],
    ),
    # Angelo : présent à l'EMIT le lundi (jour et lieu du vol de Tsiry Elias)
    # et jaloux de Tsiry Elias => l'unique suspect attendu.
    Personne(
        nom="Angelo",
        presences=[Presence(jour="lundi", lieu="EMIT")],
        jaloux_de="Tsiry Elias",
    ),
]
