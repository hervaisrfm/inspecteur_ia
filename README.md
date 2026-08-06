# Inspecteur Expert — système expert en Python

Mini-projet d'Intelligence Artificielle : un **système expert** qui aide un
inspecteur à décider quels suspects interroger après un vol. À partir des vols
déclarés et des personnes enquêtées (présences attestées + mobiles), le
programme applique des règles logiques simples et affiche les suspects avec la
**justification** de chaque conclusion — l'esprit "système expert", pas juste
une réponse brute. L'interface graphique utilise `tkinter`, inclus avec
Python : aucune dépendance externe à installer.

## La logique métier (les règles)

Un individu est considéré comme **suspect** d'un vol si les 4 conditions
suivantes sont réunies en même temps :

- **R1 — Un vol existe** : une victime a subi un vol, un jour donné, dans un
  lieu donné.
- **R2 — Présence** : l'individu était présent à ce même lieu, ce même jour.
- **R3 — Pas la victime** : une victime n'est jamais suspecte de son propre
  vol (on ne soupçonne pas quelqu'un de s'être volé lui-même).
- **R4 — Un mobile** : soit l'individu est sans argent (mobile général,
  valable contre n'importe quelle victime), soit il est jaloux de la victime
  de ce vol précis (mobile ciblé).

Point important : **avoir un mobile ne suffit pas**. Il faut aussi que la
présence attestée corresponde réellement à un vol déclaré (même lieu, même
jour). C'est pourquoi Clairio, bien que sans argent, n'est pas suspect dans
les données par défaut : sa présence (bar, mercredi) ne colle à aucun vol.

Cette logique reprend celle du programme Prolog déjà validé en cours : la
fonction `suspects()` produit exactement les mêmes résultats que la requête
`suspect(X).` sur le même jeu de données.

## Architecture du projet

```
inspecteur_expert/
├── main.py                # Point d'entrée : charge les données, lance l'interface
├── modeles.py             # Classes de données : Vol, Presence, Personne
├── moteur_inference.py    # Règles R1 à R4 + fonction suspects() (logique pure)
├── donnees_initiales.py   # Les vols et personnes par défaut (faits de l'énoncé)
├── interface_graphique.py # Tout le code tkinter (onglets, formulaires, affichage)
├── test_moteur.py         # Tests unitaires de la logique (sans interface)
└── README.md              # Ce fichier
```

La séparation est stricte : `modeles.py` et `moteur_inference.py` ne savent
rien de tkinter (on peut les tester en console sans ouvrir de fenêtre), et
l'interface ne contient aucune règle métier codée en dur — elle appelle
simplement `suspects()` et affiche le résultat.

## Prérequis

- **Python 3.8 ou plus récent** (testé sous Python 3.12).
- Aucune installation de dépendance externe : `tkinter` est inclus
  nativement avec Python.

## Comment lancer le programme

1. Ouvrir un terminal et se placer dans le dossier du projet :
   ```bash
   cd inspecteur_expert
   ```
2. Lancer le programme :
   - sous Linux / macOS :
     ```bash
     python3 main.py
     ```
   - sous Windows :
     ```bash
     python main.py
     ```

La fenêtre de l'application s'ouvre alors.

## Comment utiliser l'application

L'application est organisée en trois onglets :

1. **Onglet « Vols »** : la liste des vols déclarés, et un formulaire pour en
   enregistrer un nouveau (victime, jour, lieu).
2. **Onglet « Personnes »** : la liste des personnes enquêtées, et un
   formulaire pour en ajouter une : nom, cases « Sans argent » / « Jaloux
   de », et une ou plusieurs présences attestées (jour + lieu, ajoutées une à
   une via le bouton « + Ajouter »).
3. **Onglet « Enquête »** : le bouton **« Trouver les suspects »** déclenche
   le moteur d'inférence. Le tableau affiche chaque suspect avec le vol
   concerné, la présence qui colle et le mobile. Si aucun suspect n'est
   trouvé, un message clair l'indique.

Après chaque ajout (vol ou personne), il suffit de retourner dans l'onglet
« Enquête » et de relancer la recherche pour voir le résultat mis à jour.

## Tester la logique sans l'interface

La logique peut être vérifiée directement en console, sans ouvrir la fenêtre,
grâce aux tests unitaires fournis :

```bash
python3 -m unittest test_moteur -v      # Windows : python -m unittest test_moteur -v
```

Ces tests vérifient notamment que, sur les données par défaut, **Angelo est
bien l'unique suspect** — c'est le test de référence de l'énoncé.

## Exemple de résultat attendu (données par défaut)

Au lancement, les données par défaut de l'énoncé sont préchargées. En
cliquant sur « Trouver les suspects », le tableau affiche :

| Suspect | Vol concerné            | Présence attestée | Mobile                            |
|---------|-------------------------|-------------------|-----------------------------------|
| Angelo  | Tsiry Elias, lundi à EMIT | lundi à EMIT      | jaloux de Tsiry Elias (mobile ciblé) |

**Pourquoi les autres ne sont pas suspects :**

- **Clairio** est sans argent (mobile), mais sa présence attestée (bar,
  mercredi) ne correspond à aucun vol déclaré : la règle R2 n'est pas
  satisfaite.
- **Vonjy Herizo** est la victime du vol du mardi au bar : la règle R3
  l'exclut automatiquement de son propre vol.

## Limitations connues / pistes d'amélioration

- **Pas de sauvegarde persistante** : les vols et personnes ajoutés dans
  l'interface sont perdus à la fermeture du programme (seules les données par
  défaut sont rechargées à chaque lancement). Une piste serait de sauvegarder
  dans un fichier JSON.
- **Pas de gestion des alibis** : une personne ne peut fournir qu'une liste de
  présences attestées, sans notion d'alibi contredisant sa présence.
- **Aucune normalisation des textes** : les jours et lieux sont comparés
  exactement, donc « EMIT » et « emit » (ou une faute d'accent) ne
  correspondraient pas. Une normalisation (minuscules, suppression des
  accents) améliorerait la robustesse.
- **Un seul mobile ciblé par personne** : une personne ne peut être jalouse
  que d'une seule victime à la fois.
