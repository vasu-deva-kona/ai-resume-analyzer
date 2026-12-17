"""Text normalisation and tokenisation for NLP steps."""

import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Keeps tokens such as "c++", "c#", "node.js" intact.
_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#.]*")
_KEEP_SHORT = {"c", "r"}


def normalize_text(text: str) -> str:
    """Tidy whitespace while keeping line breaks (needed for section detection)."""
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize(text: str) -> list[str]:
    """Lowercase, split into tokens, and remove stop words and pure numbers."""
    tokens = []
    for tok in _TOKEN_RE.findall(text.lower()):
        tok = tok.rstrip(".")
        if not tok or tok.isdigit():
            continue
        if len(tok) < 2 and tok not in _KEEP_SHORT:
            continue
        if tok in ENGLISH_STOP_WORDS:
            continue
        tokens.append(tok)
    return tokens


def clean_text(text: str) -> str:
    """Return tokens joined by spaces, ready for TF-IDF."""
    return " ".join(tokenize(text))
