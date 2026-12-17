"""Rule-based resume quality and formatting analysis (100-point checklist)."""

import re

SECTION_PATTERNS = {
    "summary": r"summary|objective|profile|about me",
    "education": r"education|academic",
    "experience": r"experience|employment|internships?|work history",
    "projects": r"projects?",
    "skills": r"skills|technologies|technical proficiency|tech stack",
}
BULLET_CHARS = ("•", "●", "▪", "◦", "-", "*", "–", "\uf0b7", "")
ACTION_VERBS = {
    "developed", "built", "designed", "implemented", "created", "led", "managed",
    "improved", "optimized", "reduced", "increased", "analyzed", "automated",
    "deployed", "engineered", "launched", "collaborated", "achieved", "delivered",
    "integrated", "trained", "architected", "migrated", "streamlined", "coordinated",
    "established", "resolved", "tested", "maintained", "researched", "presented",
}
METRIC_RE = re.compile(
    r"\d+(?:\.\d+)?\s?%|\$\s?\d|\b\d+(?:\.\d+)?x\b"
    r"|\b\d+[kKmM]\+?\s|\b\d+\+?\s+(?:users|customers|clients|records|requests|"
    r"projects|models|students|members|datasets|features|apis|tests|rows|images)\b",
    re.I,
)

ADVICE = {
    "Email address": "Add a professional email address at the top of the resume.",
    "Phone number": "Add a phone number so recruiters can reach you.",
    "Profile links": "Add your LinkedIn and GitHub URLs (GitHub matters for developer roles).",
    "Education section": "Add a clearly labelled 'Education' heading.",
    "Experience / Projects section": "Add an 'Experience', 'Internships' or 'Projects' section with your work.",
    "Skills section": "Add a 'Skills' section grouped by category (languages, frameworks, tools).",
    "Summary section": "Add a 2-3 line summary or objective tailored to the target role.",
    "Length (word count)": "Aim for roughly 300-900 words; very short or very long resumes lose attention.",
    "Bullet points": "Use bullet points (6+) so achievements are easy to scan.",
    "Action verbs": "Start bullets with action verbs such as 'Developed', 'Built', 'Optimized'.",
    "Quantified results": "Add measurable results (percentages, counts, time saved) where truthful.",
    "Page count": "Keep the resume to 1-2 pages.",
}


def detect_sections(text: str) -> set[str]:
    """A line counts as a heading if it is short and contains a section keyword."""
    found = set()
    for line in text.splitlines():
        s = line.strip().strip(":").lower()
        if not s or len(s.split()) > 4:
            continue
        for name, pattern in SECTION_PATTERNS.items():
            if re.search(rf"\b(?:{pattern})\b", s):
                found.add(name)
    return found


def _check(name: str, earned: float, maximum: int, detail: str) -> dict:
    return {"check": name, "earned": round(earned, 1), "max": maximum, "detail": detail}


def check_quality(text: str, num_pages: int, info: dict) -> dict:
    """Return {"score": 0-100, "checks": [...], "sections": [...]}."""
    sections = detect_sections(text)
    words = len(text.split())
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    bullets = sum(1 for l in lines if l.startswith(BULLET_CHARS) and len(l) > 3)
    verbs = {w for w in re.findall(r"[a-z]+", text.lower()) if w in ACTION_VERBS}
    metrics = len(METRIC_RE.findall(text))
    links = sum(bool(info.get(k)) for k in ("linkedin", "github"))

    if 300 <= words <= 900:
        length_frac = 1.0
    elif 200 <= words < 300 or 900 < words <= 1200:
        length_frac = 0.5
    else:
        length_frac = 0.0
    page_frac = 1.0 if num_pages <= 2 else 0.5 if num_pages == 3 else 0.0
    has_work = bool(sections & {"experience", "projects"})

    checks = [
        _check("Email address", 8 * bool(info.get("email")), 8, "Found" if info.get("email") else "Not found"),
        _check("Phone number", 6 * bool(info.get("phone")), 6, "Found" if info.get("phone") else "Not found"),
        _check("Profile links", 6 * links / 2, 6, f"{links} of 2 (LinkedIn, GitHub) found"),
        _check("Education section", 10 * ("education" in sections), 10, "Detected" if "education" in sections else "Not detected"),
        _check("Experience / Projects section", 10 * has_work, 10, "Detected" if has_work else "Not detected"),
        _check("Skills section", 10 * ("skills" in sections), 10, "Detected" if "skills" in sections else "Not detected"),
        _check("Summary section", 5 * ("summary" in sections), 5, "Detected" if "summary" in sections else "Not detected"),
        _check("Length (word count)", 10 * length_frac, 10, f"{words} words"),
        _check("Bullet points", 10 * min(1, bullets / 6), 10, f"{bullets} bullet lines (target 6+)"),
        _check("Action verbs", 10 * min(1, len(verbs) / 6), 10, f"{len(verbs)} distinct action verbs (target 6+)"),
        _check("Quantified results", 10 * min(1, metrics / 3), 10, f"{metrics} measurable figures (target 3+)"),
        _check("Page count", 5 * page_frac, 5, f"{num_pages} page(s)"),
    ]
    for c in checks:
        c["passed"] = c["earned"] >= c["max"]
    score = round(sum(c["earned"] for c in checks))
    return {"score": score, "checks": checks, "sections": sorted(sections), "word_count": words}
