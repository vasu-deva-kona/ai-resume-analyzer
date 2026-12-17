"""Orchestrates the full pipeline and returns one JSON-serialisable result dict."""

from datetime import datetime

from src.info_extractor import extract_candidate_info
from src.pdf_extractor import extract_text_from_pdf
from src.quality_checker import check_quality
from src.similarity import compute_similarity
from src.skill_extractor import compare_skills, extract_skills
from src.suggestions import generate_suggestions
from src.text_cleaner import normalize_text


def verdict(score: float) -> str:
    if score >= 75:
        return "Strong overlap"
    if score >= 50:
        return "Moderate overlap"
    return "Low overlap"


def run_analysis(pdf_bytes: bytes, filename: str, jd_text: str, job_title: str,
                 skill_weight: float = 0.7) -> dict:
    """Analyse one resume against an optional job description."""
    pdf = extract_text_from_pdf(pdf_bytes)
    text = normalize_text(pdf["text"])
    has_jd = bool(jd_text.strip())

    info = extract_candidate_info(text)
    resume_skills = extract_skills(text)
    jd_skills = extract_skills(jd_text) if has_jd else {}
    comparison = compare_skills(resume_skills, jd_skills)
    similarity = compute_similarity(text, jd_text) if has_jd else None
    quality = check_quality(text, pdf["num_pages"], info)

    text_sim = round(similarity["score"] * 100, 1) if similarity else None
    skill_match = round(100 * len(comparison["matching"]) / len(jd_skills), 1) if jd_skills else None

    if text_sim is None:
        overall = None
    elif skill_match is None:  # JD contained no dictionary skills: fall back to text only
        overall = text_sim
    else:
        overall = round(skill_weight * skill_match + (1 - skill_weight) * text_sim, 1)

    return {
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "filename": filename,
        "job_title": job_title.strip() or "Untitled role",
        "has_jd": has_jd,
        "num_pages": pdf["num_pages"],
        "info": info,
        "resume_skills": [{"skill": k, "category": v} for k, v in sorted(resume_skills.items())],
        "jd_skill_count": len(jd_skills),
        "comparison": comparison,
        "similarity": similarity,
        "quality": quality,
        "scores": {"overall": overall, "text_similarity": text_sim,
                   "skill_match": skill_match, "quality": quality["score"]},
        "skill_weight": skill_weight,
        "verdict": verdict(overall) if overall is not None else None,
        "suggestions": generate_suggestions(info, comparison, similarity, quality, resume_skills, has_jd),
    }
