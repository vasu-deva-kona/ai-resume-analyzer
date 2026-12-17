# 📄 AI-Based Resume Analyzer

A Streamlit web app that analyzes PDF resumes against job descriptions: matching and missing skills,
TF-IDF similarity, resume quality score, improvement suggestions, a SQLite history and a downloadable PDF report.

## Features
PDF upload and text extraction (PyMuPDF) · candidate info (regex) · dictionary skill extraction ·
TF-IDF cosine similarity (scikit-learn) · 100-point quality checklist · prioritised suggestions ·
interactive Plotly dashboard · SQLite history · PDF report (fpdf2)

## Architecture
```mermaid
flowchart LR
    A[PDF upload] --> B[pdf_extractor]
    B --> C[text_cleaner]
    C --> D[info_extractor]
    C --> E[skill_extractor]
    C --> F[similarity: TF-IDF + cosine]
    C --> G[quality_checker]
    J[Job description] --> E
    J --> F
    D & E & F & G --> H[suggestions]
    H --> I[analyzer result dict]
    I --> K[Streamlit dashboard]
    I --> L[(SQLite history)]
    I --> M[PDF report]
```

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
python -m pytest               # run tests
```

## Project structure
`app.py` UI · `src/` pipeline modules · `data/skills_db.csv` skills dictionary (edit to add skills) ·
`tests/` automated tests · `sample_data/` example resume and job description · `docs/` extra documentation

## How scoring works
- **Skill match** = job skills found in resume ÷ skills found in the job description.
- **Text similarity** = cosine similarity of TF-IDF vectors (unigrams + bigrams).
- **Overall** = weight × skill match + (1 − weight) × text similarity (weight adjustable in sidebar).
- **Quality** = 12 rule-based checks totalling 100 points.

## Limitations (please read)
- TF-IDF measures word overlap, not meaning. Synonyms are not understood; raw cosine values are naturally low.
- Skills outside `skills_db.csv` are invisible; short skill names (e.g. "react") can match ordinary words.
- Name/phone detection is heuristic and fails on unusual layouts. Scanned (image) PDFs are not supported (no OCR).
- Scores are not hiring predictions and cannot verify claims.
- NLP uses scikit-learn's stop-word list and regex tokenisation. Stemming or spaCy lemmatisation is a good future upgrade.

## Screenshots
Run the app and save screenshots into `docs/screenshots/`, then reference them here.

## Resume-ready description
**AI-Based Resume Analyzer** (Python, Streamlit, scikit-learn, PyMuPDF, SQLite): Built a web app that parses PDF resumes,
extracts candidate details and skills, and scores resume-job fit using TF-IDF cosine similarity combined with
dictionary-based skill matching. Added a 12-point quality checker, rule-based suggestions, a Plotly dashboard,
SQLite history, a PDF report export and a pytest suite covering the pipeline end to end.

## Future work
Synonym handling with sentence embeddings, OCR for scanned PDFs, spaCy NER for names, multi-resume ranking, Docker deployment.
