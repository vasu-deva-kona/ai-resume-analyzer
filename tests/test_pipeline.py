"""End-to-end tests. They build a real PDF so no fixtures are needed."""

from fpdf import FPDF

from src.analyzer import run_analysis
from src.skill_extractor import extract_skills
from src.similarity import compute_similarity

RESUME = """JANE DOE
jane.doe@example.com | +91 98765 43210
linkedin.com/in/janedoe | github.com/janedoe

SUMMARY
B.Tech Computer Science student focused on data and machine learning.

EDUCATION
B.Tech in Computer Science, 2026

SKILLS
Python, SQL, pandas, numpy, scikit-learn, Git, Excel, JavaScript, MySQL

PROJECTS
- Developed a churn prediction model with scikit-learn, improving recall by 18%.
- Built a Streamlit dashboard used by 50+ users.
- Automated data cleaning with pandas, reducing manual effort by 40%.
- Designed a SQLite database for 10k records.
- Deployed the app with Docker and collaborated through GitHub.
- Implemented unit testing with pytest.
- Created visualizations using matplotlib and seaborn.
""" + "\nExperience: internship working on analytics tasks and reports.\n" * 25


def make_pdf(text: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    for line in text.split("\n"):
        pdf.multi_cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def test_skill_boundaries():
    found = extract_skills("Experienced in JavaScript, MySQL and C++. Knows scikit learn.")
    assert "javascript" in found and "mysql" in found and "c++" in found
    assert "java" not in found and "sql" not in found
    assert "scikit-learn" in found


def test_similarity_identical_vs_different():
    same = compute_similarity("python sql pandas", "python sql pandas")["score"]
    diff = compute_similarity("python sql pandas", "welding carpentry plumbing")["score"]
    assert same > 0.99 and diff == 0.0


def test_full_analysis():
    jd = open("sample_data/sample_job_description.txt").read()
    res = run_analysis(make_pdf(RESUME), "jane.pdf", jd, "Data Analyst Intern")
    assert res["info"]["email"] == "jane.doe@example.com"
    assert res["info"]["name"] == "Jane Doe"
    matched = {m["skill"] for m in res["comparison"]["matching"]}
    missing = {m["skill"] for m in res["comparison"]["missing"]}
    assert {"python", "sql", "pandas"} <= matched
    assert "power bi" in missing and "tableau" in missing
    assert 0 <= res["scores"]["overall"] <= 100
    assert res["quality"]["score"] > 60
    assert res["suggestions"]


def test_report_and_database(tmp_path):
    from src.database import get_history, init_db, load_analysis, save_analysis
    from src.report_generator import generate_pdf_report
    jd = open("sample_data/sample_job_description.txt").read()
    res = run_analysis(make_pdf(RESUME), "jane.pdf", jd, "Intern")
    assert generate_pdf_report(res)[:4] == b"%PDF"
    db = tmp_path / "t.db"
    init_db(db)
    rid = save_analysis(res, db)
    assert len(get_history(db)) == 1
    assert load_analysis(rid, db)["filename"] == "jane.pdf"
