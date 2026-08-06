"""
interface_graphique.py
----------------------
L'interface tkinter de l'application : tableaux des données, formulaires
d'ajout et affichage des résultats de l'enquête.

Règle d'or de ce module : AUCUNE règle métier ici. L'interface se contente
d'appeler `moteur_inference.suspects()` et d'afficher ce qu'elle renvoie.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from modeles import Vol, Presence, Personne
from moteur_inference import suspects


class ApplicationExpert(tk.Tk):
    """La fenêtre principale de l'application."""

    def __init__(self, vols_initiaux, personnes_initiaux):
        super().__init__()
        self.title("Inspecteur Expert — recherche de suspects")
        self.geometry("1000x740")
        self.minsize(940, 640)

        # On travaille sur des copies des listes d'origine, pour ne jamais
        # modifier les données par défaut : les ajouts faits dans l'interface
        # restent dans l'application et se perdent à la fermeture.
        self.vols = list(vols_initiaux)
        self.personnes = list(personnes_initiaux)

        # Présences en cours de saisie dans le formulaire "personne".
        self.presences_formulaire = []

        self._construire_interface()

    # ------------------------------------------------------------------
    # Construction de l'interface
    # ------------------------------------------------------------------

    def _construire_interface(self):
        entete = ttk.Label(
            self,
            text="Inspecteur Expert : quels suspects interroger ?",
            font=("Segoe UI", 15, "bold"),
        )
        entete.pack(pady=(12, 4))

        sous_titre = ttk.Label(
            self,
            text="Un suspect = présent au lieu et au jour d'un vol + un mobile "
            "(sans argent ou jaloux de la victime).",
        )
        sous_titre.pack(pady=(0, 8))

        onglets = ttk.Notebook(self)
        onglets.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        onglet_vols = ttk.Frame(onglets)
        onglet_personnes = ttk.Frame(onglets)
        onglet_enquete = ttk.Frame(onglets)

        onglets.add(onglet_vols, text="Vols")
        onglets.add(onglet_personnes, text="Personnes")
        onglets.add(onglet_enquete, text="Enquête")

        self._construire_onglet_vols(onglet_vols)
        self._construire_onglet_personnes(onglet_personnes)
        self._construire_onglet_enquete(onglet_enquete)

    def _creer_tableau(self, parent, colonnes):
        """
        Crée un tableau (Treeview) avec ascenseur vertical.

        `colonnes` est un dictionnaire { clé : (titre affiché, largeur) }.
        """
        cadre = ttk.Frame(parent)
        cadre.pack(fill="both", expand=True, padx=10)

        arbre = ttk.Treeview(cadre, columns=list(colonnes), show="headings", height=7)
        for cle, (titre, largeur) in colonnes.items():
            arbre.heading(cle, text=titre)
            arbre.column(cle, width=largeur, anchor="w")

        ascenseur = ttk.Scrollbar(cadre, orient="vertical", command=arbre.yview)
        arbre.configure(yscrollcommand=ascenseur.set)
        arbre.pack(side="left", fill="both", expand=True)
        ascenseur.pack(side="right", fill="y")
        return arbre

    # ------------------------------------------------------------------
    # Onglet "Vols"
    # ------------------------------------------------------------------

    def _construire_onglet_vols(self, parent):
        titre = ttk.Label(parent, text="Vols déclarés", font=("Segoe UI", 11, "bold"))
        titre.pack(anchor="w", padx=10, pady=(10, 5))

        self.tableau_vols = self._creer_tableau(
            parent,
            {
                "victime": ("Victime", 260),
                "jour": ("Jour", 120),
                "lieu": ("Lieu", 320),
            },
        )

        cadre_formulaire = ttk.LabelFrame(parent, text="Enregistrer un nouveau vol")
        cadre_formulaire.pack(fill="x", padx=10, pady=10)

        ttk.Label(cadre_formulaire, text="Victime").grid(
            row=0, column=0, padx=5, pady=8, sticky="e"
        )
        self.saisie_victime = ttk.Entry(cadre_formulaire, width=25)
        self.saisie_victime.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(cadre_formulaire, text="Jour").grid(
            row=0, column=2, padx=5, pady=8, sticky="e"
        )
        self.saisie_jour_vol = ttk.Entry(cadre_formulaire, width=12)
        self.saisie_jour_vol.grid(row=0, column=3, padx=5, pady=8)

        ttk.Label(cadre_formulaire, text="Lieu").grid(
            row=0, column=4, padx=5, pady=8, sticky="e"
        )
        self.saisie_lieu_vol = ttk.Entry(cadre_formulaire, width=25)
        self.saisie_lieu_vol.grid(row=0, column=5, padx=5, pady=8)

        bouton = ttk.Button(
            cadre_formulaire, text="Enregistrer le vol", command=self._ajouter_vol
        )
        bouton.grid(row=0, column=6, padx=12, pady=8)

        self._actualiser_tableau_vols()

    def _ajouter_vol(self):
        victime = self.saisie_victime.get().strip()
        jour = self.saisie_jour_vol.get().strip()
        lieu = self.saisie_lieu_vol.get().strip()

        if not (victime and jour and lieu):
            messagebox.showerror(
                "Champ manquant",
                "Remplissez la victime, le jour et le lieu du vol avant d'enregistrer.",
            )
            return

        self.vols.append(Vol(victime, jour, lieu))
        self._actualiser_tableau_vols()

        # On vide les champs pour faciliter la saisie suivante.
        self.saisie_victime.delete(0, tk.END)
        self.saisie_jour_vol.delete(0, tk.END)
        self.saisie_lieu_vol.delete(0, tk.END)

    def _actualiser_tableau_vols(self):
        self.tableau_vols.delete(*self.tableau_vols.get_children())
        for vol in self.vols:
            self.tableau_vols.insert("", "end", values=(vol.victime, vol.jour, vol.lieu))

    # ------------------------------------------------------------------
    # Onglet "Personnes"
    # ------------------------------------------------------------------

    def _construire_onglet_personnes(self, parent):
        titre = ttk.Label(
            parent, text="Personnes enquêtées", font=("Segoe UI", 11, "bold")
        )
        titre.pack(anchor="w", padx=10, pady=(10, 5))

        self.tableau_personnes = self._creer_tableau(
            parent,
            {
                "nom": ("Nom", 170),
                "presences": ("Présences attestées", 230),
                "sans_argent": ("Sans argent", 95),
                "jaloux_de": ("Jaloux de", 170),
            },
        )

        cadre_formulaire = ttk.LabelFrame(
            parent, text="Enregistrer une nouvelle personne"
        )
        cadre_formulaire.pack(fill="x", padx=10, pady=10)

        # Ligne 0 : identité et mobiles.
        ttk.Label(cadre_formulaire, text="Nom").grid(
            row=0, column=0, padx=5, pady=6, sticky="e"
        )
        self.saisie_nom = ttk.Entry(cadre_formulaire, width=25)
        self.saisie_nom.grid(row=0, column=1, padx=5, pady=6, sticky="w")

        self.variable_sans_argent = tk.BooleanVar(value=False)
        case_sans_argent = ttk.Checkbutton(
            cadre_formulaire,
            text="Sans argent",
            variable=self.variable_sans_argent,
        )
        case_sans_argent.grid(row=0, column=2, padx=10, pady=6)

        ttk.Label(cadre_formulaire, text="Jaloux de").grid(
            row=0, column=3, padx=5, pady=6, sticky="e"
        )
        self.saisie_jaloux_de = ttk.Entry(cadre_formulaire, width=20)
        self.saisie_jaloux_de.grid(row=0, column=4, padx=5, pady=6, sticky="w")

        # Ligne 1 : saisie d'une présence attestée.
        ttk.Label(cadre_formulaire, text="Présence attestée").grid(
            row=1, column=0, padx=5, pady=6, sticky="e"
        )
        ttk.Label(cadre_formulaire, text="Jour").grid(
            row=1, column=1, padx=5, pady=6, sticky="e"
        )
        self.saisie_jour_presence = ttk.Entry(cadre_formulaire, width=12)
        self.saisie_jour_presence.grid(row=1, column=2, padx=5, pady=6, sticky="w")
        ttk.Label(cadre_formulaire, text="Lieu").grid(
            row=1, column=3, padx=5, pady=6, sticky="e"
        )
        self.saisie_lieu_presence = ttk.Entry(cadre_formulaire, width=20)
        self.saisie_lieu_presence.grid(row=1, column=4, padx=5, pady=6, sticky="w")

        bouton_presence = ttk.Button(
            cadre_formulaire, text="+ Ajouter", command=self._ajouter_presence
        )
        bouton_presence.grid(row=2, column=4, padx=5, pady=(0, 6), sticky="w")

        # Ligne 3 : liste des présences déjà ajoutées dans ce formulaire.
        self.liste_presences = tk.Listbox(cadre_formulaire, height=3, width=58)
        self.liste_presences.grid(
            row=3, column=0, columnspan=4, padx=5, pady=6, sticky="we"
        )

        bouton_retirer = ttk.Button(
            cadre_formulaire,
            text="Retirer la présence sélectionnée",
            command=self._retirer_presence,
        )
        bouton_retirer.grid(row=3, column=4, padx=5, pady=6)

        # Ligne 4 : bouton d'enregistrement.
        bouton_enregistrer = ttk.Button(
            cadre_formulaire,
            text="Enregistrer la personne",
            command=self._ajouter_personne,
        )
        bouton_enregistrer.grid(row=4, column=0, columnspan=5, pady=(4, 10))

        self._actualiser_tableau_personnes()

    def _ajouter_presence(self):
        jour = self.saisie_jour_presence.get().strip()
        lieu = self.saisie_lieu_presence.get().strip()

        if not (jour and lieu):
            messagebox.showerror(
                "Champ manquant",
                "Renseignez le jour et le lieu de la présence avant de l'ajouter.",
            )
            return

        self.presences_formulaire.append(Presence(jour, lieu))
        self.liste_presences.insert("end", f"{jour} à {lieu}")

        self.saisie_jour_presence.delete(0, tk.END)
        self.saisie_lieu_presence.delete(0, tk.END)

    def _retirer_presence(self):
        selection = self.liste_presences.curselection()
        if not selection:
            messagebox.showinfo(
                "Aucune sélection",
                "Sélectionnez d'abord une présence dans la liste, puis cliquez "
                "sur le bouton pour la retirer.",
            )
            return

        index = selection[0]
        self.liste_presences.delete(index)
        del self.presences_formulaire[index]

    def _ajouter_personne(self):
        nom = self.saisie_nom.get().strip()
        if not nom:
            messagebox.showerror(
                "Champ manquant", "Le nom de la personne est obligatoire."
            )
            return

        # Si le champ "Jaloux de" est laissé vide, on stocke None :
        # la personne n'a alors pas de mobile ciblé.
        jaloux_de = self.saisie_jaloux_de.get().strip() or None

        # Une personne sans aucune présence attestée ne pourra jamais être
        # suspecte : on prévient l'utilisateur, au cas où c'est une erreur.
        if not self.presences_formulaire:
            continuer = messagebox.askyesno(
                "Aucune présence attestée",
                f"{nom} n'a aucune présence enregistrée : cette personne ne "
                "pourra jamais être suspecte. Continuer quand même ?",
            )
            if not continuer:
                return

        personne = Personne(
            nom=nom,
            presences=list(self.presences_formulaire),
            sans_argent=self.variable_sans_argent.get(),
            jaloux_de=jaloux_de,
        )
        self.personnes.append(personne)
        self._actualiser_tableau_personnes()
        self._vider_formulaire_personne()

    def _vider_formulaire_personne(self):
        self.saisie_nom.delete(0, tk.END)
        self.saisie_jaloux_de.delete(0, tk.END)
        self.saisie_jour_presence.delete(0, tk.END)
        self.saisie_lieu_presence.delete(0, tk.END)
        self.variable_sans_argent.set(False)
        self.liste_presences.delete(0, tk.END)
        self.presences_formulaire.clear()

    def _actualiser_tableau_personnes(self):
        self.tableau_personnes.delete(*self.tableau_personnes.get_children())
        for personne in self.personnes:
            presences = ", ".join(
                f"{p.jour} à {p.lieu}" for p in personne.presences
            )
            self.tableau_personnes.insert(
                "",
                "end",
                values=(
                    personne.nom,
                    presences,
                    "Oui" if personne.sans_argent else "Non",
                    personne.jaloux_de if personne.jaloux_de else "—",
                ),
            )

    # ------------------------------------------------------------------
    # Onglet "Enquête"
    # ------------------------------------------------------------------

    def _construire_onglet_enquete(self, parent):
        explication = ttk.Label(
            parent,
            text="Le moteur applique les règles du système expert : présence au "
            "lieu et au jour du vol, exclusion de la victime elle-même, et "
            "mobile (sans argent ou jaloux de la victime).",
            wraplength=900,
            justify="left",
        )
        explication.pack(anchor="w", padx=10, pady=(10, 6))

        bouton = ttk.Button(
            parent, text="Trouver les suspects", command=self._lancer_enquete
        )
        bouton.pack(anchor="w", padx=10, pady=(0, 6))

        self.etiquette_resultat = tk.Label(parent, text="", anchor="w", justify="left")
        self.etiquette_resultat.pack(anchor="w", padx=10, pady=(0, 4))

        self.tableau_resultats = self._creer_tableau(
            parent,
            {
                "suspect": ("Suspect", 190),
                "vol": ("Vol concerné", 280),
                "presence": ("Présence attestée", 190),
                "motif": ("Mobile", 230),
            },
        )

    def _lancer_enquete(self):
        resultats = suspects(self.vols, self.personnes)

        self.tableau_resultats.delete(*self.tableau_resultats.get_children())

        if not resultats:
            self.etiquette_resultat.config(
                text="Aucun suspect trouvé : personne ne cumule une présence au "
                "bon endroit, au bon moment, et un mobile.",
                fg="#9c0000",
            )
            return

        for resultat in resultats:
            self.tableau_resultats.insert(
                "",
                "end",
                values=(
                    resultat["personne"],
                    str(resultat["vol"]),
                    f"{resultat['presence'].jour} à {resultat['presence'].lieu}",
                    resultat["motif"],
                ),
            )

        if len(resultats) == 1:
            message = (
                "1 suspicion trouvée : la ligne ci-dessous montre le vol, la "
                "présence et le mobile qui rendent la personne suspecte."
            )
        else:
            message = (
                f"{len(resultats)} suspicions trouvées : chaque ligne montre le "
                "vol, la présence et le mobile qui rendent la personne suspecte."
            )

        self.etiquette_resultat.config(text=message, fg="#0a7a2f")
