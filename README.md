# Bookworm : analyse de textes

Projet de traitement du langage réalisé pendant la première année du Bachelor Informatique à Epitech Nancy.

## Présentation

Outil en ligne de commande qui télécharge un livre du [Project Gutenberg](https://www.gutenberg.org/) et l'analyse.

## Problématique

Comment tirer des informations d'un texte long sans le lire en entier ?

## Objectif

Mettre en pratique les bases du traitement du langage : découpage, mots vides, fréquences, étiquetage grammatical et similarité.

## Fonctionnalités

| Option | Résultat |
|---|---|
| `--lexdiv ID` | Nombre de mots, mots uniques, hapax, longueur et fréquence moyennes |
| `--summarize ID` | Résumé extractif de trois phrases |
| `--entities ID` | Noms propres repérés |
| `--similar ID` | Livres les plus proches parmi une liste de référence |
| `--card ID` | Fiche complète au format JSON |

## Technologies

Python, NLTK, requests, argparse.

## Architecture

- `tools.py` : téléchargement, nettoyage, découpage et normalisation ;
- `bookworm.py` : analyses et interface en ligne de commande.

## Mon rôle

J'ai écrit les deux scripts présents ici, sur ma branche du projet.

## Difficultés rencontrées et solutions

| Difficulté | Solution |
|---|---|
| Mentions légales mêlées au texte | Découpage entre les marqueurs de début et de fin de Project Gutenberg |
| Mots vides et ponctuation dominant les fréquences | Filtrage avant les calculs |
| Comparer deux livres | Vecteurs de fréquences et similarité cosinus |

## Installation

```bash
pip install -r requirements.txt
python -c "import nltk; [nltk.download(p) for p in ('punkt_tab', 'stopwords', 'averaged_perceptron_tagger_eng')]"
```

## Utilisation

Exemple avec *Alice au pays des merveilles* (identifiant 11) :

```bash
python bookworm.py --lexdiv 11
python bookworm.py --card 11
```

## Limites connues

- Le résumé privilégie les mots les plus fréquents et peut retenir des phrases sans intérêt.
- Le repérage des noms propres produit beaucoup de faux positifs ; les « lieux » sont simplement les premiers noms trouvés.
- Les auteurs et les catégories de la fiche valent toujours `Unknown`.
- La similarité ne porte que sur quatre livres.

Les analyses ont été vérifiées sur une copie locale du texte. Le téléchargement n'a pas pu être testé, le site étant alors en maintenance.

## Perspectives d'amélioration

- Utiliser une reconnaissance d'entités nommées (par exemple spaCy) ;
- pondérer les phrases avec TF-IDF ;
- lire les métadonnées dans le catalogue de Project Gutenberg ;
- ajouter des tests.
