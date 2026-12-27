"""Resume text extraction (PyMuPDF & python-docx) and structured section parser."""

import re
from pathlib import Path

try:
    import pymupdf as fitz  # PyMuPDF (modern import without deprecation warning)
except ImportError:
    try:
        import fitz  # Legacy fallback
    except ImportError:
        fitz = None

try:
    import docx  # python-docx
except ImportError:
    docx = None


SECTION_HEADERS = {
    "education": ["education", "academic background", "academics", "qualifications"],
    "skills": [
        "technical skills",
        "skills",
        "core competencies",
        "technologies",
        "tech stack",
        "programming languages",
        "tools & technologies",
        "skills & tools",
    ],
    "projects": ["projects", "academic projects", "key projects", "personal projects"],
    "certifications": ["certifications", "certificates", "licenses & certifications", "courses & certifications"],
    "experience": [
        "experience",
        "work experience",
        "internship",
        "internships",
        "employment",
        "professional experience",
        "training",
    ],
}


def extract_text_from_file(file_path: str) -> tuple[str, str]:
    """
    Extract raw text from a PDF or DOCX resume.
    Returns (extracted_text, engine_label).
    """
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        if fitz is None:
            raise RuntimeError("PyMuPDF (fitz) is not installed. Run: pip install PyMuPDF")
        text_parts = []
        with fitz.open(file_path) as doc:
            for page in doc:
                text_parts.append(page.get_text("text"))
        return "\n".join(text_parts).strip(), "PyMuPDF (fitz)"

    if ext == ".docx":
        if docx is None:
            raise RuntimeError("python-docx is not installed. Run: pip install python-docx")
        document = docx.Document(file_path)
        parts = [p.text for p in document.paragraphs if p.text.strip()]
        # Also read table cells (many modern resumes use 2-column layouts)
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts).strip(), "python-docx"

    raise ValueError(f"Unsupported file format: {ext}. Please upload a PDF or DOCX file.")


def _identify_section(line: str) -> str | None:
    """Return normalized section name if a line looks like a resume heading."""
    cleaned = re.sub(r"[^a-zA-Z&\s]", "", line).strip().lower()
    if not cleaned or len(cleaned) > 42 or len(cleaned.split()) > 4:
        return None
    for section, keywords in SECTION_HEADERS.items():
        if cleaned in keywords:
            return section
    return None


def _extract_email(text: str) -> str:
    match = re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else ""


def _extract_contact_info(text: str) -> str:
    details = []
    phone = re.search(r"(\+?\d{1,3}[\s\-]?)?(\(?\d{3,5}\)?[\s\-]?\d{3,5}[\s\-]?\d{3,5})", text)
    if phone:
        candidate = phone.group(0).strip()
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 13:
            details.append(candidate)

    linkedin = re.search(r"(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9\-_%]+/?", text, re.I)
    if linkedin:
        details.append(linkedin.group(0))

    github = re.search(r"(https?://)?(www\.)?github\.com/[A-Za-z0-9\-_]+/?", text, re.I)
    if github:
        details.append(github.group(0))

    return " | ".join(dict.fromkeys(details))


def _extract_candidate_name(lines: list[str], email: str) -> str:
    """Heuristic: first short non-contact line at the top of the resume."""
    skip_words = {"resume", "curriculum vitae", "cv", "profile", "summary"}
    for line in lines[:6]:
        clean = line.strip()
        if not clean or len(clean) > 60:
            continue
        lower = clean.lower()
        if lower in skip_words or "@" in clean or "http" in lower or "linkedin" in lower or "github" in lower:
            continue
        if re.search(r"\d{5,}", clean):
            continue
        if _identify_section(clean):
            continue
        # Looks like a person's name (2-4 alphabetic words)
        if re.match(r"^[A-Za-z][A-Za-z.\s'\-]{1,50}$", clean) and 1 <= len(clean.split()) <= 5:
            return clean.title() if clean.isupper() else clean
    if email:
        local = email.split("@")[0]
        return re.sub(r"[._\-\d]+", " ", local).strip().title()
    return ""


def parse_resume_structure(raw_text: str) -> dict:
    """
    Split extracted resume text into structured sections and contact metadata.
    """
    lines = [line.rstrip() for line in raw_text.splitlines()]
    non_empty_lines = [line.strip() for line in lines if line.strip()]

    email = _extract_email(raw_text)
    contact_info = _extract_contact_info(raw_text)
    candidate_name = _extract_candidate_name(non_empty_lines, email)

    sections = {key: [] for key in SECTION_HEADERS}
    current_section = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        detected = _identify_section(stripped)
        if detected:
            current_section = detected
            continue
        if current_section:
            sections[current_section].append(stripped)

    return {
        "candidate_name": candidate_name,
        "candidate_email": email,
        "contact_info": contact_info,
        "education_text": "\n".join(sections["education"])[:3000],
        "skills_section_text": "\n".join(sections["skills"])[:2000],
        "projects_text": "\n".join(sections["projects"])[:4000],
        "certifications_text": "\n".join(sections["certifications"])[:2500],
        "experience_text": "\n".join(sections["experience"])[:4000],
    }
