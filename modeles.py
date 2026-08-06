"""
modeles.py
----------
Décrit la structure des données utilisées par le système expert :
les vols déclarés et les personnes enquêtées.

Ce module ne fait QUE représenter les données. Il ne contient ni règle
de suspicion, ni code d'interface : toute la logique vit dans
moteur_inference.py.
"""


class Vol:
    """Un vol déclaré : une victime, un jour donné, dans un lieu donné."""

    def __init__(self, victime, jour, lieu):
        self.victime = victime
        self.jour = jour
        self.lieu = lieu

    def __str__(self):
        # Utile pour afficher le vol tel quel dans l'interface.
        return f"{self.victime}, {self.jour} à {self.lieu}"

    def __repr__(self):
        return f"Vol({self.victime!r}, {self.jour!r}, {self.lieu!r})"


class Presence:
    """Une présence attestée : la personne se trouvait à ce lieu, ce jour-là."""

    def __init__(self, jour, lieu):
        self.jour = jour
        self.lieu = lieu

    def __repr__(self):
        return f"Presence({self.jour!r}, {self.lieu!r})"


class Personne:
    """
    Une personne enquêtée.

    - presences  : la liste des présences attestées (objets Presence) ;
    - sans_argent : True si la personne est sans argent (mobile général) ;
    - jaloux_de  : le nom de la victime dont elle est jalouse, ou None.
    """

    def __init__(self, nom, presences, sans_argent=False, jaloux_de=None):
        self.nom = nom
        self.presences = presences
        self.sans_argent = sans_argent
        self.jaloux_de = jaloux_de

    def __repr__(self):
        return (
            f"Personne({self.nom!r}, presences={self.presences!r}, "
            f"sans_argent={self.sans_argent!r}, jaloux_de={self.jaloux_de!r})"
        )
