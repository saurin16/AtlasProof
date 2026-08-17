from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Case, Document

DEMO_DOCS = {
    "Resume.pdf": "Arjun Mehta | AI Infrastructure Engineer | NimbusScale | August 2025–Present. Led reliability architecture. Designed adaptive GPU scheduling reported to reduce inference cost by 31%.",
    "Hackathon_Judge_Invitation.pdf": "April 12, 2026. Open Compute Foundation invites Arjun Mehta to serve as a judge for the Global AI Buildathon. This invitation confirms selection only.",
    "AI_Award.pdf": "November 8, 2025. Distributed Systems Guild presents Arjun Mehta the juried AI Systems Impact Award for production infrastructure excellence.",
    "Employment_Verification.pdf": "NimbusScale verifies that Arjun Mehta has served as Senior AI Engineer since June 2025, owning key AI platform reliability initiatives.",
    "Research_Publication.pdf": "Elastic Serving for Heterogeneous Accelerators. Arjun Mehta et al. Journal of AI Systems. Published February 14, 2025. Peer reviewed.",
    "Conference_Speaker.pdf": "ScaleML Conference confirms Arjun Mehta as an invited speaker on Resilient Inference Architecture, September 21, 2025.",
    "Judging_Completion_Certificate.pdf": "Open Compute Foundation certifies that Arjun Mehta completed service as a Global AI Buildathon judge on May 18, 2026, evaluating 42 submissions across two rounds.",
}


def generate_demo_pdfs() -> Path:
    output = Path(__file__).resolve().parents[3] / "demo" / "documents"
    output.mkdir(parents=True, exist_ok=True)
    for filename, body in DEMO_DOCS.items():
        path = output / filename
        pdf = canvas.Canvas(str(path), pagesize=LETTER)
        width, height = LETTER
        pdf.setFillColor(HexColor("#07131f")); pdf.rect(0, 0, width, height, fill=1, stroke=0)
        pdf.setFillColor(HexColor("#5eead4")); pdf.setFont("Helvetica-Bold", 11); pdf.drawString(54, height-55, "ATLASPROOF — DEMO / SYNTHETIC DATA")
        pdf.setFillColor(HexColor("#f8fafc")); pdf.setFont("Helvetica-Bold", 21); pdf.drawString(54, height-105, filename.replace("_", " ").replace(".pdf", ""))
        pdf.setFont("Helvetica", 11); y = height-150
        words = body.split(); line = ""
        for word in words:
            if len(line + word) > 86:
                pdf.drawString(54, y, line); y -= 18; line = ""
            line += word + " "
        pdf.drawString(54, y, line)
        pdf.setFillColor(HexColor("#94a3b8")); pdf.setFont("Helvetica", 9); pdf.drawString(54, 45, "Fictional material generated exclusively for the AtlasProof product demonstration.")
        pdf.save()
    return output


def get_or_create_demo_case(db: Session) -> Case:
    existing = db.scalar(select(Case).where(Case.is_demo.is_(True)))
    if existing:
        return existing
    output = generate_demo_pdfs()
    case = Case(name="Arjun Mehta", profession="AI Infrastructure Engineer", is_demo=True)
    db.add(case); db.flush()
    for filename in list(DEMO_DOCS)[:6]:
        db.add(Document(case_id=case.id, filename=filename, storage_name=str(output / filename), mime_type="application/pdf", status="ready", extracted_text=DEMO_DOCS[filename]))
    db.commit(); db.refresh(case)
    return case


def add_completion_document(db: Session, case: Case) -> Document:
    existing = db.scalar(select(Document).where(Document.case_id == case.id, Document.filename == "Judging_Completion_Certificate.pdf"))
    if existing:
        return existing
    output = generate_demo_pdfs()
    filename = "Judging_Completion_Certificate.pdf"
    doc = Document(case_id=case.id, filename=filename, storage_name=str(output / filename), mime_type="application/pdf", status="ready", extracted_text=DEMO_DOCS[filename])
    db.add(doc); db.commit(); db.refresh(doc)
    return doc

