from __future__ import annotations

from collections.abc import Generator

from app.application.engine import AnalysisEngine
from app.core.config import get_settings
from app.infrastructure.db import SessionLocal, init_db


def get_db() -> Generator:
    init_db()
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_engine() -> AnalysisEngine:
    return AnalysisEngine(get_settings())
