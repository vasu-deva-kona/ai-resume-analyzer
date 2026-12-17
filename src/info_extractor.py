"""Rule-based extraction of candidate information (regex + heuristics)."""

import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(
    r"(?<!\d)(?:(?:\+?91[\s\-]?)?[6-9]\d{4}[\s\-]?\d{5}"
    r"|(?:\+?\d{1,3}[\s\-.]?)?(?:\(?\d{3}\)?[\s\-.]?){2}\d{4})(?!\d)"
)
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-%]+", re.I)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[\w\-]+", re.I)
YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:years?|yrs?)\b", re.I)

EDUCATION_PATTERNS = {
    "B.Tech / Bachelor's": r"\bb\.?\s?tech\b|\bbachelor",
    "M.Tech / Master's": r"\bm\.?\s?tech\b|\bmaster",
    "BCA / MCA": r"\bbca\b|\bmca\b",
    "B.Sc / M.Sc": r"\bb\.?\s?sc\b|\bm\.?\s?sc\b",
    "MBA": r"\bmba\b",
    "PhD": r"\bph\.?\s?d\b",
    "Diploma": r"\bdiploma\b",
}
_NOT_A_NAME = ("resume", "curriculum", "vitae", "profile", "summary", "objective")
_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z.'\- ]+$")


def _guess_name(text: str) -> str:
    """Heuristic: the first short, letters-only line near the top is the name."""
    for line in text.splitlines()[:8]:
        line = line.strip()
        words = line.split()
        if not (2 <= len(words) <= 4) or not _NAME_RE.match(line):
            continue
        if any(w in line.lower() for w in _NOT_A_NAME):
            continue
        return line.title() if line.isupper() else line
    return "Not detected"


def extract_candidate_info(text: str) -> dict:
    """Return a dict with name, email, phone, links, education and claimed experience."""
    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)
    lowered = text.lower()
    education = [
        label for label, pat in EDUCATION_PATTERNS.items() if re.search(pat, lowered)
    ]
    years = [int(y) for y in YEARS_RE.findall(text)]
    return {
        "name": _guess_name(text),
        "email": email.group(0) if email else None,
        "phone": phone.group(0).strip() if phone else None,
        "linkedin": linkedin.group(0) if linkedin else None,
        "github": github.group(0) if github else None,
        "education": education,
        "years_experience_claimed": max(years) if years else None,
    }
