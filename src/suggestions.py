"""Turn analysis results into prioritised, rule-based improvement suggestions."""

from collections import defaultdict

from src.quality_checker import ADVICE


def generate_suggestions(info, comparison, similarity, quality, resume_skills, has_jd) -> list[dict]:
    """Return a list of {"priority": str, "text": str}."""
    out = []

    if not resume_skills:
        out.append({"priority": "High", "text": "No skills from our dictionary were detected. Add a dedicated 'Skills' section with specific tool and language names."})

    if has_jd:
        missing = comparison["missing"]
        if missing:
            by_cat = defaultdict(list)
            for m in missing:
                by_cat[m["category"]].append(m["skill"])
            for cat, skills in by_cat.items():
                out.append({
                    "priority": "High" if len(missing) >= 3 else "Medium",
                    "text": f"The job asks for these {cat} items not found in your resume: {', '.join(skills)}. "
                            "If you genuinely have them, add them with project evidence; if not, consider learning them. "
                            "Never list skills you cannot demonstrate.",
                })
        if similarity and similarity["score"] < 0.15:
            out.append({"priority": "Medium", "text": "Your wording overlaps little with the job description. Where accurate, mirror its terminology (e.g. use the same tool and role names)."})
        if similarity and similarity["missing_terms"]:
            terms = ", ".join(t for t, _ in similarity["missing_terms"][:8])
            out.append({"priority": "Low", "text": f"Important job-description words absent from your resume: {terms}. Include those that truthfully describe your work."})
        if comparison["extra"] and comparison["matching"]:
            out.append({"priority": "Low", "text": "You list skills the job doesn't mention. Put the matching skills first in your Skills section so they are seen quickly."})
    else:
        out.append({"priority": "Medium", "text": "No job description provided, so no job-specific suggestions were made. Paste one to get a comparison."})

    for c in quality["checks"]:
        if not c["passed"]:
            prio = "High" if c["max"] >= 10 else "Medium" if c["max"] >= 6 else "Low"
            out.append({"priority": prio, "text": f"{c['check']}: {ADVICE[c['check']]} ({c['detail']})"})

    if not out:
        out.append({"priority": "Low", "text": "No major issues found by the automated checks. Have a human proofread it too."})
    order = {"High": 0, "Medium": 1, "Low": 2}
    return sorted(out, key=lambda s: order[s["priority"]])
