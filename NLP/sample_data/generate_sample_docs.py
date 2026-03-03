from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


BASE_DIR = Path(__file__).resolve().parent


def text_to_docx(input_path: Path, output_path: Path) -> None:
    doc = Document()
    for line in input_path.read_text(encoding="utf-8").splitlines():
        doc.add_paragraph(line)
    doc.save(output_path)


def text_to_pdf(input_path: Path, output_path: Path) -> None:
    c = canvas.Canvas(str(output_path), pagesize=letter)
    width, height = letter
    y = height - 40
    for line in input_path.read_text(encoding="utf-8").splitlines():
        if y < 40:
            c.showPage()
            y = height - 40
        c.drawString(40, y, line[:120])
        y -= 16
    c.save()


def main() -> None:
    resume_files = sorted(BASE_DIR.glob("resume_*.txt"))
    for txt_file in resume_files:
        stem = txt_file.stem
        text_to_docx(txt_file, BASE_DIR / f"{stem}.docx")
        text_to_pdf(txt_file, BASE_DIR / f"{stem}.pdf")
    print("Generated sample PDF and DOCX resumes.")


if __name__ == "__main__":
    main()
