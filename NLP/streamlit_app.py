import pandas as pd
import streamlit as st

from utils.resume_parser import extract_resume_text
from utils.similarity import rank_resumes, scores_to_percentages
from utils.skill_extractor import extract_skills
from utils.text_processing import preprocess_text


st.set_page_config(page_title="Resume Screening Demo", layout="wide")
st.title("Resume Screening Demo (Streamlit)")

jd = st.text_area("Job Description", height=200)
files = st.file_uploader(
    "Upload resumes (PDF / DOCX)",
    type=["pdf", "docx"],
    accept_multiple_files=True,
)

if st.button("Run Screening"):
    if not jd.strip() or not files:
        st.warning("Provide a job description and at least one resume.")
        st.stop()

    processed_jd = preprocess_text(jd)
    processed_resumes = []
    rows = []

    for f in files:
        text = extract_resume_text(f.name, f.getvalue())
        processed = preprocess_text(text)
        skills = extract_skills(text)
        processed_resumes.append(processed)
        rows.append({"filename": f.name, "skills": ", ".join(skills)})

    scores = rank_resumes(processed_jd, processed_resumes)
    percentages = scores_to_percentages(scores)

    for i, pct in enumerate(percentages):
        rows[i]["match_percentage"] = pct

    df = pd.DataFrame(rows).sort_values("match_percentage", ascending=False)
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False), "streamlit_report.csv")
