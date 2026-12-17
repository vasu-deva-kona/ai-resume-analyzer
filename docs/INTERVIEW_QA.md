# Interview Questions and Answers

**1. Why TF-IDF instead of a large language model?** It is transparent, fast, runs locally and every score traces to a formula. Downside: no semantic understanding.

**2. What does cosine similarity measure?** The angle between two vectors; 1 means the same word-weight direction, 0 means no shared terms. It ignores document length.

**3. What is TF-IDF?** Term frequency times inverse document frequency: words frequent in a document but rare across documents get more weight. I used sublinear TF (log scaling).

**4. What is a weakness of fitting TF-IDF on only two documents?** IDF is almost uniform, so the score is close to weighted word overlap. A larger job-description corpus would give better IDF.

**5. How do you avoid "sql" matching "mysql" or "java" matching "javascript"?** Regex boundaries: a skill must not be preceded or followed by letters, digits, + or #.

**6. How is the overall score computed, and why show it?** Weighted mix of skill match and text similarity, with an adjustable weight, so users can see and change the assumption.

**7. How do you handle scanned PDFs?** PyMuPDF only reads embedded text. I detect near-empty output and show an error; OCR (Tesseract) is future work.

**8. How would you evaluate accuracy?** Build a labelled set of resumes and job descriptions, compare skill extraction to manual labels (precision/recall), and check score correlation with human ratings.

**9. What are the bias and fairness concerns?** Keyword scoring favours particular wording and formats and can penalise good candidates. It should assist, not decide.

**10. Why SQLite?** Zero-setup, file-based, sufficient for single-user history. For multi-user deployment I'd move to PostgreSQL.

**11. Why does Streamlit re-run the script, and how did you handle it?** Each interaction reruns top to bottom, so results are kept in `st.session_state`.

**12. How did you test it?** pytest tests build a real PDF and check extraction, skill boundaries, similarity edge cases, the database and the report.
