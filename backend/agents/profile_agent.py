"""Profile agent: reads the resume and collects the student's skills."""
import io
import re

from docx import Document
from pypdf import PdfReader

from ..data_loader import RESOURCES


def resume_text(filename: str, content: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(content)).pages)
    if name.endswith(".docx"):
        return "\n".join(p.text for p in Document(io.BytesIO(content)).paragraphs)
    return content.decode("utf-8", errors="ignore")


def extract_skills(text: str) -> list:
    text = text.lower()
    return [s for s in RESOURCES if re.search(rf"(?<!\w){re.escape(s)}(?!\w)", text)]


def run(state: dict) -> dict:
    s = state["student"]
    found = set(extract_skills(s.get("resume", "")))
    found |= {x.strip().lower() for x in s.get("skills", []) if x.strip()}
    s["all_skills"] = sorted(found)
    return {"student": s}


def analyse(text: str, required: list) -> dict:
    """Rule-based resume score out of 100, with what to fix."""
    low = text.lower()

    def heading(words):
        return bool(re.search(rf"^\W*(?:\w+\s+)?(?:{words})\b.{{0,20}}$", low, re.M))

    found = [x for x in required if x in extract_skills(text)]
    checks = [  # (label, points, passed, how to fix)
        ("Email address", 5, bool(re.search(r"[\w.+-]+@[\w-]+\.\w+", low)), "Add your email"),
        ("Phone number", 5, bool(re.search(r"(?<!\d)(?:\+91[\s-]?)?\d{5}[\s-]?\d{5}(?!\d)", low)), "Add a 10-digit phone number"),
        ("Education section", 10, heading("education|academics?|qualifications?"), "Add an Education heading"),
        ("Projects section", 10, heading("projects?"), "Add a Projects heading with 2 projects"),
        ("Skills section", 5, heading("skills"), "Add a Skills heading"),
        ("Internship or experience", 10, heading("experience|internships?"), "Add internship or training experience"),
        ("GitHub or LinkedIn link", 5, "github.com" in low or "linkedin.com" in low, "Add your GitHub or LinkedIn link"),
        ("Results with numbers", 5, bool(re.search(r"\d+\s*(?:%|percent|users|students|records)", low)), "Show results, e.g. 'cut time by 30%'"),
        ("Action words", 5, len(re.findall(r"\b(built|developed|designed|created|implemented|improved|led)\b", low)) >= 2, "Start points with words like Built or Developed"),
    ]
    score = sum(points for _, points, ok, _ in checks if ok) + round(40 * len(found) / len(required))
    return {"score": score, "found": found, "missing": [x for x in required if x not in found],
            "checks": [{"label": l, "ok": ok, "fix": f} for l, _, ok, f in checks]}
