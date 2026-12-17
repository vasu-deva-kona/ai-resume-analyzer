"""TF-IDF + cosine similarity between a resume and a job description."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.text_cleaner import clean_text


def compute_similarity(resume_text: str, jd_text: str, top_n: int = 10) -> dict:
    """Return the cosine similarity (0-1) plus the terms that drive it.

    Limitation: with only two documents, IDF is almost uniform, so this is
    essentially a weighted word-overlap score. It does not understand meaning.
    """
    resume_clean, jd_clean = clean_text(resume_text), clean_text(jd_text)
    if not resume_clean or not jd_clean:
        return {"score": 0.0, "shared_terms": [], "missing_terms": []}

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, token_pattern=r"\S+")
    matrix = vectorizer.fit_transform([resume_clean, jd_clean])
    score = float(cosine_similarity(matrix[0], matrix[1])[0, 0])

    terms = vectorizer.get_feature_names_out()
    resume_vec = matrix[0].toarray().ravel()
    jd_vec = matrix[1].toarray().ravel()

    contribution = resume_vec * jd_vec  # each term's share of the dot product
    shared = sorted(
        ((terms[i], float(contribution[i])) for i in contribution.nonzero()[0]),
        key=lambda t: t[1], reverse=True,
    )[:top_n]

    missing = sorted(
        ((terms[i], float(jd_vec[i])) for i in range(len(terms))
         if jd_vec[i] > 0 and resume_vec[i] == 0 and " " not in terms[i]),
        key=lambda t: t[1], reverse=True,
    )[:top_n]

    return {"score": score, "shared_terms": shared, "missing_terms": missing}
