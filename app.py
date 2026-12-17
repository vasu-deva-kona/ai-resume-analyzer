"""AI-Based Resume Analyzer - Streamlit dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analyzer import run_analysis
from src.database import clear_history, get_history, init_db, load_analysis, save_analysis
from src.pdf_extractor import PDFExtractionError
from src.report_generator import generate_pdf_report

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
init_db()

st.markdown(
    """<style>
    .block-container {padding-top: 2rem;}
    div[data-testid="stMetric"] {background: #f5f7fb; border: 1px solid #e3e8f2;
        border-radius: 10px; padding: 12px 16px;}
    div[data-testid="stMetric"] * {color: #1f2937 !important;}
    .pill {display:inline-block; padding:3px 10px; margin:3px 4px 3px 0; border-radius:14px;
        font-size:0.85rem;}
    .ok {background:#dcfce7; color:#166534;} .bad {background:#fee2e2; color:#991b1b;}
    .neutral {background:#e0e7ff; color:#3730a3;}
    </style>""",
    unsafe_allow_html=True,
)


def pills(items: list[dict], css: str) -> None:
    if not items:
        st.caption("None")
        return
    html = "".join(f'<span class="pill {css}">{i["skill"]}</span>' for i in items)
    st.markdown(html, unsafe_allow_html=True)


def gauge(value: float, title: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, title={"text": title},
        number={"suffix": "%" if "Quality" not in title else "/100"},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#2563eb"},
               "steps": [{"range": [0, 50], "color": "#fee2e2"},
                         {"range": [50, 75], "color": "#fef9c3"},
                         {"range": [75, 100], "color": "#dcfce7"}]},
    ))
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=50, b=10))
    return fig


def render_results(result: dict, key: str) -> None:
    s, info, comp = result["scores"], result["info"], result["comparison"]

    st.subheader(f"Results: {info['name']}  →  {result['job_title']}")
    cols = st.columns(4)
    fmt = lambda v: "n/a" if v is None else f"{v}%"
    cols[0].metric("Overall compatibility", fmt(s["overall"]), result["verdict"] or "No job description")
    cols[1].metric("Skill match", fmt(s["skill_match"]))
    cols[2].metric("Text similarity", fmt(s["text_similarity"]))
    cols[3].metric("Resume quality", f"{s['quality']}/100")
    st.warning("These scores measure word and skill overlap only. They are not hiring predictions "
               "and cannot judge experience quality. See 'How scores are calculated' below.")

    tab_dash, tab_skills, tab_quality, tab_sugg, tab_how = st.tabs(
        ["📊 Dashboard", "🧩 Skills", "✅ Quality", "💡 Suggestions", "🔍 How scores are calculated"])

    with tab_dash:
        g1, g2 = st.columns(2)
        if s["overall"] is not None:
            g1.plotly_chart(gauge(s["overall"], "Job compatibility"), width="stretch")
        g2.plotly_chart(gauge(s["quality"], "Resume Quality"), width="stretch")
        if result["has_jd"] and (comp["matching"] or comp["missing"]):
            rows = [{"Category": m["category"], "Status": "Matching"} for m in comp["matching"]] + \
                   [{"Category": m["category"], "Status": "Missing"} for m in comp["missing"]]
            df = pd.DataFrame(rows).value_counts().reset_index(name="Count")
            fig = px.bar(df, x="Category", y="Count", color="Status", barmode="group",
                         color_discrete_map={"Matching": "#22c55e", "Missing": "#ef4444"},
                         title="Job-required skills by category")
            st.plotly_chart(fig, width="stretch")
        st.markdown("**Candidate details**")
        st.table(pd.DataFrame({
            "Field": ["Email", "Phone", "LinkedIn", "GitHub", "Education", "Pages", "Claimed experience"],
            "Value": [info["email"] or "Not found", info["phone"] or "Not found",
                      info["linkedin"] or "Not found", info["github"] or "Not found",
                      ", ".join(info["education"]) or "Not found", result["num_pages"],
                      f"{info['years_experience_claimed']} yrs" if info["years_experience_claimed"] else "Not stated"],
        }))

    with tab_skills:
        if result["has_jd"]:
            st.markdown(f"**Matching skills ({len(comp['matching'])})**")
            pills(comp["matching"], "ok")
            st.markdown(f"**Missing skills ({len(comp['missing'])})**")
            pills(comp["missing"], "bad")
            if result["jd_skill_count"] == 0:
                st.info("No dictionary skills were found in the job description, so the skill match "
                        "is unavailable. Add more skills to data/skills_db.csv if needed.")
        st.markdown(f"**All skills found in resume ({len(result['resume_skills'])})**")
        pills(result["resume_skills"], "neutral")
        st.caption("Only skills listed in data/skills_db.csv can be detected.")

    with tab_quality:
        qdf = pd.DataFrame(result["quality"]["checks"])
        qdf["Score"] = qdf["earned"].astype(str) + " / " + qdf["max"].astype(str)
        qdf["Status"] = qdf["passed"].map({True: "✅", False: "⚠️"})
        st.dataframe(qdf[["Status", "check", "Score", "detail"]].rename(
            columns={"check": "Check", "detail": "Details"}), hide_index=True, width="stretch")
        st.caption(f"Sections detected: {', '.join(result['quality']['sections']) or 'none'}")

    with tab_sugg:
        icon = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}
        for sug in result["suggestions"]:
            st.markdown(f"{icon[sug['priority']]} **{sug['priority']}**: {sug['text']}")

    with tab_how:
        w = result["skill_weight"]
        st.markdown(f"""
**Overall** = {w:.0%} × skill match + {1 - w:.0%} × text similarity (adjust the weight in the sidebar).

**Skill match** = matching job skills ÷ skills found in the job description. Detection is a dictionary lookup.

**Text similarity** = cosine similarity between TF-IDF vectors of the cleaned resume and job text
(unigrams + bigrams). Raw cosine values are usually low (0.2-0.5 is normal), so this is not a
percentage of "fit".

**Limitations:** no understanding of synonyms or context, cannot verify claims, skills outside the
dictionary are invisible, and quality checks are heuristics.
""")
        sim = result["similarity"]
        if sim:
            c1, c2 = st.columns(2)
            c1.markdown("**Terms contributing most to similarity**")
            c1.dataframe(pd.DataFrame(sim["shared_terms"], columns=["Term", "Contribution"]),
                         hide_index=True, width="stretch")
            c2.markdown("**Top job terms missing from resume**")
            c2.dataframe(pd.DataFrame(sim["missing_terms"], columns=["Term", "JD weight"]),
                         hide_index=True, width="stretch")

    st.download_button("⬇️ Download PDF report", data=generate_pdf_report(result),
                       file_name="resume_analysis_report.pdf", mime="application/pdf", key=f"dl_{key}")


# ------------------------------ Sidebar ------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    skill_weight = st.slider("Weight of skill match in overall score", 0.0, 1.0, 0.7, 0.05,
                             help="The rest goes to TF-IDF text similarity.")
    st.caption("Everything runs locally; your resume is not sent anywhere.")

st.title("📄 AI-Based Resume Analyzer")
st.caption("Compare a PDF resume with a job description: skills, similarity, quality and suggestions.")

tab_analyze, tab_history = st.tabs(["Analyze", "History"])

with tab_analyze:
    left, right = st.columns(2)
    with left:
        uploaded = st.file_uploader("Upload resume (PDF)", type=["pdf"])
        job_title = st.text_input("Job title", placeholder="e.g. Data Analyst Intern")
    with right:
        jd_text = st.text_area("Job description", height=220,
                               placeholder="Paste the full job description here...")

    if st.button("Analyze resume", type="primary", disabled=uploaded is None):
        try:
            with st.spinner("Analyzing..."):
                result = run_analysis(uploaded.getvalue(), uploaded.name, jd_text, job_title, skill_weight)
                result["id"] = save_analysis(result)
            st.session_state["result"] = result
        except PDFExtractionError as err:
            st.session_state.pop("result", None)
            st.error(str(err))

    if uploaded is None:
        st.info("Upload a PDF resume to begin.")
    elif "result" in st.session_state:
        if not st.session_state["result"]["has_jd"]:
            st.info("No job description given: showing resume quality and skills only.")
        render_results(st.session_state["result"], "current")

with tab_history:
    history = get_history()
    if history.empty:
        st.info("No analyses saved yet.")
    else:
        st.dataframe(history, hide_index=True, width="stretch")
        pick = st.selectbox("Open a saved analysis (ID)", history["id"])
        c1, c2 = st.columns(2)
        if c1.button("View selected"):
            st.session_state["viewed"] = load_analysis(int(pick))
        if c2.button("Delete all history"):
            clear_history()
            st.session_state.pop("viewed", None)
            st.rerun()
        if st.session_state.get("viewed"):
            render_results(st.session_state["viewed"], "history")
