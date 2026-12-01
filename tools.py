import requests  #  Télécharger le texte
import re        #  Nettoyage avec regex
import nltk      #  NLP
from nltk.corpus import stopwords


# --------------------------------------------------
#  Télécharger un livre Gutenberg
# --------------------------------------------------
def download_book(book_id):
    """Télécharge le texte brut d’un livre Gutenberg"""

    url = f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"

    try:
        response = requests.get(url)

        #  Vérifie si erreur HTTP
        if response.status_code != 200:
            raise Exception("Book not found or download error")

        return response.text

    except Exception as e:
        raise Exception(f"Download failed: {e}")


# --------------------------------------------------
#  Nettoyage du texte
# --------------------------------------------------
def clean_text(text):
    """Supprime les en-têtes et pieds de page Gutenberg"""

    start_pattern = r"\*\*\* START OF (THIS|THE) PROJECT GUTENBERG EBOOK .* \*\*\*"
    end_pattern = r"\*\*\* END OF (THIS|THE) PROJECT GUTENBERG EBOOK .* \*\*\*"

    start_match = re.search(start_pattern, text)
    end_match = re.search(end_pattern, text)

    if start_match and end_match:
        return text[start_match.end():end_match.start()].strip()

    return text  # fallback si non trouvé


# --------------------------------------------------
#  Tokenization
# --------------------------------------------------
def tokenize(text, sents=False, nopunct=False, nostop=False):
    """Découpe le texte en mots ou phrases"""

    #  Phrase ou mots
    if sents:
        tokens = nltk.sent_tokenize(text)
    else:
        tokens = nltk.word_tokenize(text)

    #  Supprimer ponctuation
    if nopunct:
        tokens = [t for t in tokens if t.isalnum()]

    #  Supprimer stopwords
    if nostop:
        stop_words = set(stopwords.words('english'))
        tokens = [t for t in tokens if t.lower() not in stop_words]

    return tokens


# --------------------------------------------------
#  Normalisation
# --------------------------------------------------
def normalize(tokens, use_stemming=False):
    """Stemming ou lemmatisation"""

    if use_stemming:
        stemmer = nltk.PorterStemmer()
        return [stemmer.stem(t) for t in tokens]

    else:
        lemmatizer = nltk.WordNetLemmatizer()
        return [lemmatizer.lemmatize(t) for t in tokens]