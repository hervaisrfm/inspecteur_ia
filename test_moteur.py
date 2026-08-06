"""
test_moteur.py
--------------
Quelques tests pour vérifier la logique du moteur d'inférence SANS ouvrir
l'interface graphique. C'est le moyen le plus simple de contrôler que les
règles restent correctes après une modification.

Lancement :
    python3 -m unittest test_moteur -v      (ou  python -m unittest ...)
"""

import unittest

from donnees_initiales import VOLS_INITIAUX, PERSONNES_INITIALES
from modeles import Vol, Presence, Personne
from moteur_inference import suspects


class TestSuspects(unittest.TestCase):
    """Tests du moteur d'inférence sur des cas simples."""

    def test_donnees_defaut_angelo_unique_suspect(self):
        """Le test de référence de l'énoncé : seul Angelo doit ressortir."""
        resultats = suspects(VOLS_INITIAUX, PERSONNES_INITIALES)
        noms = [r["personne"] for r in resultats]
        self.assertEqual(noms, ["Angelo"])

    def test_justification_angelo(self):
        """La justification doit montrer la présence et le mobile ciblé."""
        resultat = suspects(VOLS_INITIAUX, PERSONNES_INITIALES)[0]
        self.assertEqual(resultat["motif"], "jaloux de Tsiry Elias (mobile ciblé)")
        self.assertEqual(resultat["presence"].jour, "lundi")
        self.assertEqual(resultat["presence"].lieu, "EMIT")

    def test_avoir_un_mobile_ne_suffit_pas(self):
        """Clairio est sans argent, mais pas au bon endroit : pas suspect."""
        noms = [r["personne"] for r in suspects(VOLS_INITIAUX, PERSONNES_INITIALES)]
        self.assertNotIn("Clairio", noms)

    def test_la_victime_n_est_jamais_suspecte(self):
        """Vonjy Herizo est la victime du vol du mardi : exclu par R3."""
        noms = [r["personne"] for r in suspects(VOLS_INITIAUX, PERSONNES_INITIALES)]
        self.assertNotIn("Vonjy Herizo", noms)

    def test_presence_sans_mobile_n_est_pas_suspecte(self):
        """Être au bon endroit sans mobile ne suffit pas non plus."""
        vols = [Vol(victime="Rakoto", jour="samedi", lieu="marché")]
        personnes = [Personne("Bema", [Presence("samedi", "marché")])]
        self.assertEqual(suspects(vols, personnes), [])

    def test_sans_argent_au_bon_endroit_est_suspect(self):
        """Sans argent + présence qui colle = suspect, avec mobile général."""
        vols = [Vol(victime="Rakoto", jour="samedi", lieu="marché")]
        personnes = [
            Personne("Bema", [Presence("samedi", "marché")], sans_argent=True)
        ]
        resultats = suspects(vols, personnes)
        self.assertEqual(len(resultats), 1)
        self.assertEqual(resultats[0]["personne"], "Bema")
        self.assertEqual(resultats[0]["motif"], "sans argent (mobile général)")


if __name__ == "__main__":
    unittest.main()
