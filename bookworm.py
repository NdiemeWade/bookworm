import tools
import argparse
import json
import sys
import nltk
from collections import Counter
import heapq
import math


# --------------------------------------------------
# LEXICAL DIVERSITY
# --------------------------------------------------
def compute_lexdiv(tokens):
    """
    Calcule les métriques de diversité lexicale :
    - tok : nombre total de mots
    - typ : nombre de mots uniques
    - hap : mots apparaissant une seule fois
    - ttr : ratio type/token
    - mwl : longueur moyenne des mots
    - mwf : fréquence moyenne
    """

    # Nombre total de mots
    tok = len(tokens)

    # Nombre de mots uniques
    typ = len(set(tokens))

    # Nombre de mots apparaissant une seule fois
    hap = len([w for w, c in Counter(tokens).items() if c == 1])

    # Calcul des métriques
    ttr = typ / tok if tok > 0 else 0
    mwl = sum(len(w) for w in tokens) / tok if tok > 0 else 0
    mwf = tok / typ if typ > 0 else 0

    return {
        "tok": tok,
        "typ": typ,
        "hap": hap,
        "ttr": round(ttr, 4),
        "mwl": round(mwl, 2),
        "mwf": round(mwf, 2)
    }


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------
def summarize(text, n=3):
    """
    Génère un résumé extractif en sélectionnant les phrases
    les plus importantes selon la fréquence des mots.
    """

    # Découpage du texte en phrases
    sentences = nltk.sent_tokenize(text)

    # Tokenisation propre (sans stopwords ni ponctuation)
    words = tools.tokenize(text, nostop=True, nopunct=True)

    # Fréquence des mots
    freq = Counter(words)

    # Score de chaque phrase
    scores = {}
    for sentence in sentences:
        for word in nltk.word_tokenize(sentence.lower()):
            if word in freq:
                scores[sentence] = scores.get(sentence, 0) + freq[word]

    # Sélection des meilleures phrases
    best_sentences = heapq.nlargest(n, scores, key=scores.get)

    # Construction du résumé final
    return " ".join(best_sentences)


# --------------------------------------------------
# ENTITIES (simple extraction)
# --------------------------------------------------
def extract_entities(text):
    """
    Extraction simple des entités nommées en utilisant le POS tagging.
    Les mots avec le tag 'NNP' (noms propres) sont considérés comme entités.
    """

    # Tokenisation
    tokens = nltk.word_tokenize(text)

    # POS tagging
    tagged = nltk.pos_tag(tokens)

    # Extraction des noms propres
    characters = list(set([word for word, tag in tagged if tag == "NNP"]))

    # Simplification : on considère les premiers comme des lieux
    locations = characters[:5]

    return {
        "characters": characters[:10],
        "locations": locations
    }


# --------------------------------------------------
# SIMILARITY (cosine similarity)
# --------------------------------------------------

# Liste de livres utilisés pour la comparaison
BOOK_IDS = [11, 12, 16, 55]


def vectorize(tokens):
    """
    Transforme une liste de mots en vecteur de fréquence.
    """
    return Counter(tokens)


def cosine(v1, v2):
    """
    Calcule la similarité cosinus entre deux vecteurs.
    """

    # Mots communs
    common = set(v1) & set(v2)

    # Produit scalaire
    dot = sum(v1[word] * v2[word] for word in common)

    # Normes
    norm1 = math.sqrt(sum(v**2 for v in v1.values()))
    norm2 = math.sqrt(sum(v**2 for v in v2.values()))

    # Calcul final
    return dot / (norm1 * norm2) if norm1 and norm2 else 0


def find_similar(book_id):
    """
    Trouve les livres les plus similaires en utilisant la similarité cosinus.
    """

    # Livre de référence
    base_text = tools.clean_text(tools.download_book(book_id))
    base_tokens = tools.tokenize(base_text, nostop=True, nopunct=True)
    base_vec = vectorize(base_tokens)

    scores = []

    for bid in BOOK_IDS:
        if bid == book_id:
            continue

        text = tools.clean_text(tools.download_book(bid))
        tokens = tools.tokenize(text, nostop=True, nopunct=True)
        vec = vectorize(tokens)

        similarity = cosine(base_vec, vec)
        scores.append((bid, similarity))

    # Tri par similarité décroissante
    scores.sort(key=lambda x: x[1], reverse=True)

    return [str(bid) for bid, _ in scores[:5]]


# --------------------------------------------------
# BOOK CARD
# --------------------------------------------------
def build_card(book_id):
    """
    Construit une fiche complète du livre avec toutes les informations demandées.
    """

    # Chargement et préparation du texte
    raw = tools.download_book(book_id)
    clean = tools.clean_text(raw)
    tokens = tools.tokenize(clean, nostop=True, nopunct=True)

    return {
        "info": {
            "id": str(book_id),
            "authors": "Unknown",
            "bookshelves": "Unknown"
        },
        "lexdiv": compute_lexdiv(tokens),
        "topics": {
            1: [word for word, _ in Counter(tokens).most_common(10)]
        },
        "entities": extract_entities(clean),
        "summary": summarize(clean),
        "similar": find_similar(book_id)
    }


# --------------------------------------------------
# MAIN CLI
# --------------------------------------------------
def main():
    """
    Point d'entrée du programme avec gestion des commandes CLI.
    """

    parser = argparse.ArgumentParser()

    # Définition des options CLI
    parser.add_argument("--lexdiv", type=int, help="Analyse lexicale")
    parser.add_argument("--summarize", type=int, help="Résumé du livre")
    parser.add_argument("--entities", type=int, help="Extraction des entités")
    parser.add_argument("--similar", type=int, help="Livres similaires")
    parser.add_argument("--card", type=int, help="Fiche complète du livre")

    args = parser.parse_args()

    try:
        # Analyse lexicale
        if args.lexdiv:
            text = tools.clean_text(tools.download_book(args.lexdiv))
            tokens = tools.tokenize(text, nostop=True, nopunct=True)
            print(compute_lexdiv(tokens))

        # Résumé
        elif args.summarize:
            text = tools.clean_text(tools.download_book(args.summarize))
            print(summarize(text))

        # Entités
        elif args.entities:
            text = tools.clean_text(tools.download_book(args.entities))
            print(extract_entities(text))

        # Similarité
        elif args.similar:
            print(find_similar(args.similar))

        # Fiche complète
        elif args.card:
            print(json.dumps(build_card(args.card), indent=4))

        else:
            print("Veuillez fournir une option valide.")
            sys.exit(1)

    except Exception as e:
        print(f"Erreur : {e}")
        sys.exit(1)


# Point d'entrée
if __name__ == "__main__":
    main()