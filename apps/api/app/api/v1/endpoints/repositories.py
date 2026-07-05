from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_engine
from app.application.engine import AnalysisEngine
from app.domain.models import AnalysisReport, RepositoryAnalysisRequest
from app.infrastructure.repositories import AnalysisRepository

router = APIRouter()


@router.post("/analyze", response_model=AnalysisReport)
def analyze_repository(
    request: RepositoryAnalysisRequest,
    engine: AnalysisEngine = Depends(get_engine),
    db: Session = Depends(get_db),
) -> AnalysisReport:
    report = engine.analyze_repository(request)
    AnalysisRepository(db).save(report)
    return report


@router.get("/latest", response_model=AnalysisReport)
def latest_analysis(repository_path: str, db: Session = Depends(get_db)) -> AnalysisReport:
    payload = AnalysisRepository(db).latest(repository_path)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No analysis found for repository path")
    return AnalysisReport.model_validate(payload)
