"""
main.py
-------
Point d'entrée du programme : il charge les données initiales, crée la
fenêtre graphique et lance la boucle d'événements tkinter.

Pour lancer :  python3 main.py   (ou  python main.py  sous Windows)
"""

from donnees_initiales import VOLS_INITIAUX, PERSONNES_INITIALES
from interface_graphique import ApplicationExpert


if __name__ == "__main__":
    application = ApplicationExpert(VOLS_INITIAUX, PERSONNES_INITIALES)
    application.mainloop()
