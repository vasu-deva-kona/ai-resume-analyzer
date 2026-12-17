"""Dictionary-based skill detection and resume-vs-job skill comparison."""

import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

DEFAULT_SKILLS_PATH = Path(__file__).resolve().parent.parent / "data" / "skills_db.csv"


def load_skills(path: Path = DEFAULT_SKILLS_PATH) -> pd.DataFrame:
    """Load the skills dictionary (columns: skill, category, aliases)."""
    df = pd.read_csv(path, keep_default_na=False)
    df["skill"] = df["skill"].str.strip().str.lower()
    return df


def _phrase_regex(phrase: str) -> str:
    """Escape a phrase; spaces match any whitespace or hyphen run."""
    parts = [re.escape(p) for p in phrase.split()]
    return r"[\s\-]+".join(parts)


@lru_cache(maxsize=4)
def _compile_patterns(path_key: str) -> tuple:
    df = load_skills(Path(path_key))
    patterns = []
    for row in df.itertuples():
        names = [row.skill] + [a.strip().lower() for a in row.aliases.split("|") if a.strip()]
        body = "|".join(_phrase_regex(n) for n in names)
        # Not preceded/followed by letters, digits, + or # (so "sql" != "mysql", "java" != "javascript")
        regex = re.compile(rf"(?<![A-Za-z0-9+#])(?:{body})(?![A-Za-z0-9+#])", re.I)
        patterns.append((row.skill, row.category, regex))
    return tuple(patterns)


def extract_skills(text: str, path: Path = DEFAULT_SKILLS_PATH) -> dict[str, str]:
    """Return {skill: category} for every dictionary skill found in text."""
    found = {}
    for skill, category, regex in _compile_patterns(str(path)):
        if regex.search(text):
            found[skill] = category
    return found


def compare_skills(resume_skills: dict, jd_skills: dict) -> dict:
    """Split job skills into matching/missing; list resume-only skills as extra."""
    def as_list(keys, source):
        return sorted(
            ({"skill": k, "category": source[k]} for k in keys),
            key=lambda d: (d["category"], d["skill"]),
        )

    matching = set(resume_skills) & set(jd_skills)
    missing = set(jd_skills) - set(resume_skills)
    extra = set(resume_skills) - set(jd_skills)
    return {
        "matching": as_list(matching, jd_skills),
        "missing": as_list(missing, jd_skills),
        "extra": as_list(extra, resume_skills),
    }
