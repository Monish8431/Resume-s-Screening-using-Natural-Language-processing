from io import BytesIO
import re

from docx import Document
from pypdf import PdfReader


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    document = Document(BytesIO(file_bytes))
    paragraphs = [p.text for p in document.paragraphs if p.text]
    return "\n".join(paragraphs).strip()


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    lowered = filename.lower()
    if lowered.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    if lowered.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    raise ValueError("Unsupported file type. Only PDF and DOCX are allowed.")


def extract_dataset_candidate_records(filename: str, raw_text: str) -> list[dict]:
    """
    Parse table-style dataset exports (like AI_Resume_Screening.pdf) into
    candidate-wise records. Returns empty list for normal resumes.
    """
    lowered = raw_text.lower()
    has_resume_id = "resume_id" in lowered or re.search(r"resume\s*_?\s*id", lowered) is not None
    has_table_signals = all(token in lowered for token in ["skills", "recruiter", "salary", "score"])
    has_dataset_header = has_resume_id and has_table_signals
    if not has_dataset_header:
        return []

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    id_indices: list[tuple[int, int]] = []
    for idx, line in enumerate(lines):
        if re.fullmatch(r"\d{1,4}", line):
            value = int(line)
            if value > 0:
                id_indices.append((idx, value))

    if len(id_indices) < 5:
        return []

    # Prefer strict sequential Resume_ID detection (1,2,3,...) while ignoring
    # intervening numbers from years/salary/score fields.
    best_chain: list[tuple[int, int]] = []
    next_expected = 1
    for idx, value in id_indices:
        if value == next_expected:
            best_chain.append((idx, value))
            next_expected += 1

    # Fallback for partial datasets where IDs may not start from 1.
    if len(best_chain) < 5:
        chains: list[list[tuple[int, int]]] = []
        current_chain: list[tuple[int, int]] = [id_indices[0]]
        for idx, value in id_indices[1:]:
            prev_idx, prev_value = current_chain[-1]
            if value == prev_value + 1 and idx > prev_idx:
                current_chain.append((idx, value))
            else:
                chains.append(current_chain)
                current_chain = [(idx, value)]
        chains.append(current_chain)
        best_chain = max(chains, key=len)

    if len(best_chain) < 5:
        return []

    records: list[dict] = []
    for pos, (start_idx, resume_num) in enumerate(best_chain):
        next_idx = best_chain[pos + 1][0] if pos + 1 < len(best_chain) else len(lines)
        block = lines[start_idx:next_idx]
        if len(block) < 4:
            continue

        block_text = " ".join(block)
        records.append(
            {
                "resume_id": f"R{resume_num}",
                "filename": f"{filename}#R{resume_num}",
                "raw_text": block_text,
            }
        )

    return records
