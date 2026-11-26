"""SignalDesk API + server-rendered HTML frontend."""
import os
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db, SessionLocal
from app.models import Finding

ROOT = Path(__file__).resolve().parent
READ_ONLY_MODE = os.getenv("READ_ONLY_MODE", "false").lower() == "true"
Severity = Literal["low", "medium", "high", "critical"]
FindingStatus = Literal["open", "investigating", "resolved"]


class FindingCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    source: str = Field(min_length=2, max_length=60)
    severity: Severity
    description: str = Field(default="", max_length=2000)


class FindingUpdate(BaseModel):
    status: FindingStatus


class FindingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    source: str
    severity: Severity
    status: FindingStatus
    description: str
    created_at: datetime


SAMPLE_FINDINGS = [
    ("Exposed API token in repository", "GitWatch", "critical", "Check public repository history"),
    ("Suspicious login from unfamiliar location", "CredWatch", "high", "Unusual account access"),
    ("Possible phishing domain discovered", "PhishWatch", "high", "Domain resembles trusted brand"),
    ("Old dependency needs review", "GitWatch", "medium", "Dependency audit finding"),
    ("Missing account recovery contact", "CredWatch", "low", "Account hygiene recommendation"),
]


def seed_if_empty():
    """Populate harmless sample records to make the dashboard useful on first launch."""
    with SessionLocal() as db:
        if db.scalar(select(func.count(Finding.id))) == 0:
            db.add_all([
                Finding(title=title, source=source, severity=severity, description=description)
                for title, source, severity, description in SAMPLE_FINDINGS
            ])
            db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_if_empty()
    yield


app = FastAPI(title="SignalDesk API", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))


def ensure_writable():
    if READ_ONLY_MODE:
        raise HTTPException(status_code=403, detail="Public demo is read-only. Run locally to edit findings.")


@app.get("/", include_in_schema=False)
def dashboard(request: Request):
    return templates.TemplateResponse(request, "index.html", {"read_only": READ_ONLY_MODE})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/findings", response_model=list[FindingOut])
def list_findings(
    severity: Severity | None = None,
    finding_status: FindingStatus | None = Query(default=None, alias="status"),
    q: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
):
    statement = select(Finding)
    if severity:
        statement = statement.where(Finding.severity == severity)
    if finding_status:
        statement = statement.where(Finding.status == finding_status)
    if q:
        pattern = f"%{q}%"
        statement = statement.where(or_(Finding.title.ilike(pattern), Finding.source.ilike(pattern)))
    statement = statement.order_by(Finding.created_at.desc(), Finding.id.desc()).limit(200)
    return db.scalars(statement).all()


@app.post("/api/findings", response_model=FindingOut, status_code=status.HTTP_201_CREATED)
def create_finding(payload: FindingCreate, db: Session = Depends(get_db)):
    ensure_writable()
    finding = Finding(**payload.model_dump(), status="open")
    db.add(finding)
    db.commit()
    db.refresh(finding)
    return finding


@app.patch("/api/findings/{finding_id}", response_model=FindingOut)
def update_finding(finding_id: int, payload: FindingUpdate, db: Session = Depends(get_db)):
    ensure_writable()
    finding = db.get(Finding, finding_id)
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found")
    finding.status = payload.status
    db.commit()
    db.refresh(finding)
    return finding


@app.delete("/api/findings/{finding_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_finding(finding_id: int, db: Session = Depends(get_db)):
    ensure_writable()
    finding = db.get(Finding, finding_id)
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found")
    db.delete(finding)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/stats")
def stats(db: Session = Depends(get_db)):
    return {
        "total": db.scalar(select(func.count(Finding.id))) or 0,
        "critical": db.scalar(select(func.count(Finding.id)).where(Finding.severity == "critical")) or 0,
        "high": db.scalar(select(func.count(Finding.id)).where(Finding.severity == "high")) or 0,
        "open": db.scalar(select(func.count(Finding.id)).where(Finding.status == "open")) or 0,
        "resolved": db.scalar(select(func.count(Finding.id)).where(Finding.status == "resolved")) or 0,
    }
