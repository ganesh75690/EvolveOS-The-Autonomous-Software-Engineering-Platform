from __future__ import annotations

import json
from typing import Any

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.domain.models import AnalysisReport
from app.infrastructure.models import AnalysisRecord, RepositoryRecord


class AnalysisRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, report: AnalysisReport) -> AnalysisRecord:
        repository = self.session.execute(
            select(RepositoryRecord).where(RepositoryRecord.path == report.repository_path),
        ).scalar_one_or_none()
        if repository is None:
            repository = RepositoryRecord(name=report.repository_name, path=report.repository_path)
            self.session.add(repository)

        payload = report.model_dump(mode="json")
        record = AnalysisRecord(
            repository_path=report.repository_path,
            repository_name=report.repository_name,
            average_complexity=report.metrics.average_complexity,
            security_findings=report.metrics.security_findings,
            documentation_coverage=report.metrics.documentation_coverage,
            payload_json=json.dumps(payload),
        )
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def latest(self, repository_path: str) -> dict[str, Any] | None:
        record = self.session.execute(
            select(AnalysisRecord)
            .where(AnalysisRecord.repository_path == repository_path)
            .order_by(desc(AnalysisRecord.created_at))
            .limit(1),
        ).scalar_one_or_none()
        if record is None:
            return None
        return json.loads(record.payload_json)
