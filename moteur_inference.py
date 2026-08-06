"""
moteur_inference.py
-------------------
Le cœur du système expert : les règles de suspicion et la fonction
`suspects()` qui les applique.

Ce module ne connaît NI tkinter NI l'interface graphique. On peut donc
l'utiliser depuis un simple script en console pour tester la logique —
c'est d'ailleurs comme ça qu'il a été validé avant de brancher l'interface.
"""


def trouver_presence_correspondante(personne, vol):
    """
    Règle R2 : l'individu doit avoir été présent au lieu du vol, le jour du vol.

    Renvoie l'objet Presence qui correspond, ou None si aucune ne colle.
    """
    for presence in personne.presences:
        if presence.jour == vol.jour and presence.lieu == vol.lieu:
            return presence
    return None


def personne_a_un_mobile(personne, vol):
    """
    Règle R4 : l'individu doit avoir un mobile.

    Deux cas possibles :
      - il est sans argent : mobile général, valable contre n'importe quelle
        victime ;
      - il est jaloux de la victime de CE vol précis : mobile ciblé.
    """
    if personne.sans_argent:
        return True
    if personne.jaloux_de is not None and personne.jaloux_de == vol.victime:
        return True
    return False


def expliquer_mobile(personne, vol):
    """Construit la justification du mobile, en français clair."""
    if personne.sans_argent:
        return "sans argent (mobile général)"
    return f"jaloux de {vol.victime} (mobile ciblé)"


def suspects(vols, personnes):
    """
    Applique les règles R1 à R4 à tous les couples (vol, personne).

    Retourne une liste de dictionnaires, un par suspicion trouvée :
        {
            "personne": nom de la personne,
            "vol": le vol concerné,
            "presence": la présence attestée qui correspond au vol,
            "motif": explication du mobile en français,
        }

    Résultat identique à la requête `suspect(X).` du programme Prolog
    sur le même jeu de données.
    """
    resultats = []

    for vol in vols:
        for personne in personnes:
            # R3 : on n'accuse jamais une victime d'avoir volé sa propre
            # voiture — une victime n'est jamais suspecte de son propre vol.
            if personne.nom == vol.victime:
                continue

            # R2 : il faut être au bon endroit au bon moment.
            # Important : avoir un mobile ne suffit pas. Si la présence ne
            # correspond à aucun vol déclaré, la personne n'est pas suspecte
            # (c'est le cas de Clairio dans les données par défaut).
            presence = trouver_presence_correspondante(personne, vol)
            if presence is None:
                continue

            # R4 : il faut un mobile (général ou ciblé contre cette victime).
            if not personne_a_un_mobile(personne, vol):
                continue

            # R1 est implicite ici : on ne parcourt que les vols déclarés,
            # donc un vol existe forcément pour chaque couple examiné.
            resultats.append(
                {
                    "personne": personne.nom,
                    "vol": vol,
                    "presence": presence,
                    "motif": expliquer_mobile(personne, vol),
                }
            )

    return resultats
