"""Build a downloadable PDF report with fpdf2."""

from fpdf import FPDF


def _safe(text) -> str:
    """Built-in PDF fonts only support Latin-1; replace anything else."""
    return str(text).encode("latin-1", "replace").decode("latin-1")


class _Report(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120)
        self.cell(0, 6, f"AI Resume Analyzer - page {self.page_no()}", align="C")


def _heading(pdf: FPDF, text: str) -> None:
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(30, 64, 175)
    pdf.cell(0, 8, _safe(text), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(200)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(2)
    pdf.set_text_color(0)
    pdf.set_font("Helvetica", "", 10)


def _para(pdf: FPDF, text: str, bullet: bool = False) -> None:
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5.5, _safe(("- " if bullet else "") + text), new_x="LMARGIN", new_y="NEXT")


def generate_pdf_report(result: dict) -> bytes:
    pdf = _Report()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 10, "Resume Analysis Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100)
    pdf.cell(0, 6, _safe(f"Generated {result['created_at']}  |  File: {result['filename']}"),
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)

    info = result["info"]
    _heading(pdf, "Candidate Information")
    for label, key in [("Name", "name"), ("Email", "email"), ("Phone", "phone"),
                       ("LinkedIn", "linkedin"), ("GitHub", "github")]:
        _para(pdf, f"{label}: {info.get(key) or 'Not found'}")
    _para(pdf, f"Education keywords: {', '.join(info['education']) or 'Not found'}")

    s = result["scores"]
    _heading(pdf, f"Scores (target role: {result['job_title']})")
    fmt = lambda v: "n/a" if v is None else f"{v}%"
    _para(pdf, f"Overall compatibility: {fmt(s['overall'])}  ({result['verdict'] or 'no job description'})")
    _para(pdf, f"Skill match: {fmt(s['skill_match'])}   |   Text similarity (TF-IDF cosine): {fmt(s['text_similarity'])}")
    _para(pdf, f"Resume quality: {s['quality']}/100")
    if s["overall"] is not None:
        w = result["skill_weight"]
        _para(pdf, f"Overall = {w:.0%} x skill match + {1 - w:.0%} x text similarity.")

    if result["has_jd"]:
        comp = result["comparison"]
        _heading(pdf, "Matching Skills")
        _para(pdf, ", ".join(m["skill"] for m in comp["matching"]) or "None detected")
        _heading(pdf, "Missing Skills")
        _para(pdf, ", ".join(m["skill"] for m in comp["missing"]) or "None - all detected job skills are present")

    _heading(pdf, "Resume Quality Checklist")
    for c in result["quality"]["checks"]:
        mark = "PASS" if c["passed"] else "FIX "
        _para(pdf, f"[{mark}] {c['check']}: {c['earned']}/{c['max']} - {c['detail']}")

    _heading(pdf, "Improvement Suggestions")
    for sug in result["suggestions"]:
        _para(pdf, f"[{sug['priority']}] {sug['text']}", bullet=True)
        pdf.ln(1)

    _heading(pdf, "Limitations")
    _para(pdf, "Scores come from word overlap (TF-IDF), a skills dictionary and rule-based checks. "
               "They do not measure experience quality, seniority or real hiring outcomes. "
               "Use them as guidance, not as a verdict.")
    return bytes(pdf.output())
