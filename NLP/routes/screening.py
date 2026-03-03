import html
import re

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from models.db import get_db
from models.resume_result import ResumeResult
from utils.resume_parser import extract_dataset_candidate_records, extract_resume_text
from utils.similarity import (
    create_training_labels,
    predict_fit_probability,
    rank_resumes,
    scores_to_percentages,
    train_fit_classifier,
)
from utils.skill_extractor import extract_skills
from utils.text_processing import preprocess_text


router = APIRouter()
templates = Jinja2Templates(directory="templates")


def highlight_keywords(text: str, keywords: list[str]) -> str:
    escaped = html.escape(text)
    for keyword in sorted(set(keywords), key=len, reverse=True):
        if not keyword.strip():
            continue
        pattern = re.compile(rf"({re.escape(keyword)})", re.IGNORECASE)
        escaped = pattern.sub(r"<mark>\1</mark>", escaped)
    return escaped


def get_resume_id(filename: str, raw_text: str, fallback_index: int) -> str:
    lowered_name = filename.lower()
    name_match = re.search(r"(?:resume|candidate)[_-]?(\d+)", lowered_name)
    if name_match:
        return f"R{name_match.group(1)}"

    text_match = re.search(
        r"(?:resume[\s_-]?id|candidate[\s_-]?id)\s*[:#-]?\s*([a-zA-Z0-9_-]+)",
        raw_text,
        flags=re.IGNORECASE,
    )
    if text_match:
        return text_match.group(1).strip()

    return f"R{fallback_index:03d}"


@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@router.post("/screen", response_class=HTMLResponse)
async def screen_resumes(
    request: Request,
    job_description: str = Form(...),
    resumes: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")
    if not resumes:
        raise HTTPException(status_code=400, detail="Please upload at least one resume.")

    processed_resumes: list[str] = []
    parsed_items: list[dict] = []

    fallback_counter = 1
    for resume in resumes:
        content = await resume.read()
        try:
            raw_text = extract_resume_text(resume.filename, content)
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Could not parse '{resume.filename}': {exc}",
            ) from exc

        dataset_records = extract_dataset_candidate_records(resume.filename, raw_text)
        if dataset_records:
            for candidate in dataset_records:
                candidate_raw_text = candidate["raw_text"]
                processed_text = preprocess_text(candidate_raw_text)
                skills = extract_skills(candidate_raw_text)
                parsed_items.append(
                    {
                        "resume_id": candidate["resume_id"],
                        "filename": candidate["filename"],
                        "raw_text": candidate_raw_text,
                        "processed_text": processed_text,
                        "skills": skills,
                    }
                )
                processed_resumes.append(processed_text)
            continue

        processed_text = preprocess_text(raw_text)
        skills = extract_skills(raw_text)
        resume_id = get_resume_id(resume.filename, raw_text, fallback_index=fallback_counter)
        fallback_counter += 1
        parsed_items.append(
            {
                "resume_id": resume_id,
                "filename": resume.filename,
                "raw_text": raw_text,
                "processed_text": processed_text,
                "skills": skills,
            }
        )
        processed_resumes.append(processed_text)

    processed_jd = preprocess_text(job_description)
    similarity_scores = rank_resumes(processed_jd, processed_resumes)
    percentages = scores_to_percentages(similarity_scores)

    history = db.query(ResumeResult).all()
    historical_texts = [item.processed_text for item in history]
    historical_labels = [
        1 if item.match_percentage >= 65.0 else 0
        for item in history
    ]
    vectorizer, model = train_fit_classifier(historical_texts, historical_labels)
    fit_probabilities = predict_fit_probability(
        model=model,
        vectorizer=vectorizer,
        processed_resumes=processed_resumes,
        fallback_scores=similarity_scores,
    )

    jd_skills = set(extract_skills(job_description))
    results = []
    for idx, item in enumerate(parsed_items):
        matched_keywords = sorted(jd_skills.intersection(set(item["skills"])))
        record = ResumeResult(
            resume_id=item["resume_id"],
            filename=item["filename"],
            raw_text=item["raw_text"],
            processed_text=item["processed_text"],
            extracted_skills=",".join(item["skills"]),
            matched_keywords=",".join(matched_keywords),
            similarity_score=float(similarity_scores[idx]),
            match_percentage=float(percentages[idx]),
            fit_probability=float(fit_probabilities[idx]),
        )
        db.add(record)

        preview_text = item["raw_text"][:700] + ("..." if len(item["raw_text"]) > 700 else "")
        results.append(
            {
                "resume_id": item["resume_id"],
                "filename": item["filename"],
                "skills": item["skills"],
                "matched_keywords": matched_keywords,
                "similarity_score": round(similarity_scores[idx], 4),
                "match_percentage": percentages[idx],
                "fit_probability": fit_probabilities[idx],
                "preview_html": highlight_keywords(preview_text, matched_keywords),
            }
        )

    db.commit()

    results.sort(key=lambda row: row["match_percentage"], reverse=True)
    for rank, row in enumerate(results, start=1):
        row["rank"] = rank

    # Build weak labels from current batch and append for future learning signal.
    weak_labels = create_training_labels([item["match_percentage"] for item in results])
    for row, weak_label in zip(results, weak_labels):
        row["predicted_fit_label"] = "Fit" if weak_label == 1 else "Low Fit"

    return templates.TemplateResponse(
        "results.html",
        {
            "request": request,
            "results": results,
        },
    )
