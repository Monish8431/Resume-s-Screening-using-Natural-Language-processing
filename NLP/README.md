# Resume Screening Web Application (FastAPI + NLP)

An end-to-end resume screening application that:
- Uploads multiple resumes (`.pdf`, `.docx`)
- Extracts and preprocesses text with spaCy
- Extracts skills using spaCy NER + custom skill dictionary
- Computes candidate-job match using TF-IDF + cosine similarity
- Ranks candidates and shows match percentage in UI
- Stores results in SQLite
- Exports ranked report as CSV
- Includes optional Streamlit demo

## Project Structure

```text
NLP/
├── app.py
├── routes/
│   ├── __init__.py
│   └── screening.py
├── utils/
│   ├── __init__.py
│   ├── resume_parser.py
│   ├── text_processing.py
│   ├── skill_extractor.py
│   ├── similarity.py
│   └── reporting.py
├── models/
│   ├── __init__.py
│   ├── db.py
│   └── resume_result.py
├── templates/
│   ├── base.html
│   ├── index.html
│   └── results.html
├── static/
│   └── style.css
├── sample_data/
│   ├── job_description.txt
│   ├── resume_1.txt
│   ├── resume_2.txt
│   ├── resume_3.txt
│   └── generate_sample_docs.py
├── streamlit_app.py
├── Dockerfile
├── requirements.txt
└── README.md
```

## Setup Instructions

### 1) Create and activate virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3) (Optional) Generate sample PDF/DOCX resumes

```powershell
python sample_data\generate_sample_docs.py
```

### 4) Run FastAPI app

```powershell
uvicorn app:app --reload
```

Open: `http://127.0.0.1:8000`

## How It Works

1. Paste job description and upload multiple resumes.
2. Resume parser extracts text from PDF/DOCX.
3. spaCy preprocessing:
   - tokenization
   - stopword removal
   - lemmatization
4. Skill extraction:
   - custom skill dictionary matching
   - spaCy NER entity support
5. Matching:
   - `TfidfVectorizer`
   - `cosine_similarity`
6. Candidate ranking by match percentage.
7. Results and metadata saved in `database.db` (auto-created on first run).
8. Download ranking report as CSV.

## Advanced/Bonus Features Included

- Basic ML-based fit probability prediction (`LogisticRegression`) when enough historical data exists
- Keyword highlighting in resume preview
- CSV report download
- Dockerfile for containerized deployment
- Optional Streamlit demo (`streamlit run streamlit_app.py`)

## API/UI Endpoints

- `GET /` → upload page
- `POST /screen` → run screening and ranking
- `GET /report/{report_token}` → download CSV report

## Streamlit Demo

```powershell
streamlit run streamlit_app.py
```

## Docker

```powershell
docker build -t resume-screening-app .
docker run -p 8000:8000 resume-screening-app
```

Open: `http://127.0.0.1:8000`

## Notes

- Supported uploads: `.pdf`, `.docx`
- If `en_core_web_sm` is missing, the app uses a fallback English tokenizer, but best results come from installing the model.
- Extend `SKILL_DICTIONARY` in `utils/skill_extractor.py` for domain-specific hiring.
