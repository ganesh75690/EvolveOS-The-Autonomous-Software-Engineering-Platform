from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class FileKind(str, Enum):
    python = "python"
    typescript = "typescript"
    javascript = "javascript"
    markdown = "markdown"
    json = "json"
    yaml = "yaml"
    toml = "toml"
    other = "other"


class RepositoryAnalysisRequest(BaseModel):
    repository_path: str
    repository_name: str | None = None
    include_hidden: bool = False
    max_files: int = 500


class FileFinding(BaseModel):
    path: str
    kind: FileKind
    lines: int = 0
    imports: int = 0
    classes: int = 0
    functions: int = 0
    complexity: float = 1.0
    documentation_ratio: float = 0.0
    security_issues: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class CodeGraphNode(BaseModel):
    id: str
    kind: str
    label: str
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)


class CodeGraphEdge(BaseModel):
    source: str
    target: str
    relation: str
    weight: float = 1.0


class CodeGraph(BaseModel):
    nodes: list[CodeGraphNode] = Field(default_factory=list)
    edges: list[CodeGraphEdge] = Field(default_factory=list)


class Recommendation(BaseModel):
    title: str
    explanation: str
    confidence: float
    expected_impact: str
    estimated_effort: str
    rollback_strategy: str
    risks: list[str] = Field(default_factory=list)


class DebtForecastPoint(BaseModel):
    release: str
    technical_debt_index: float
    projected_bugs: float
    projected_effort_hours: float


class EvolutionDNA(BaseModel):
    architecture: float
    maintainability: float
    security: float
    scalability: float
    testing: float
    documentation: float
    performance: float
    complexity: float


class ArchitecturePerspective(BaseModel):
    role: str
    stance: str
    rationale: str
    confidence: float


class ArchitectureDebate(BaseModel):
    perspectives: list[ArchitecturePerspective] = Field(default_factory=list)
    balanced_decision: str
    tradeoffs: list[str] = Field(default_factory=list)


class SimulationScenario(BaseModel):
    name: str
    description: str
    resilience_score: float
    failure_modes: list[str] = Field(default_factory=list)
    mitigation_actions: list[str] = Field(default_factory=list)


class RepositoryMetrics(BaseModel):
    file_count: int
    language_breakdown: dict[str, int] = Field(default_factory=dict)
    total_lines: int = 0
    average_complexity: float = 0.0
    documentation_coverage: float = 0.0
    security_findings: int = 0
    duplication_signals: int = 0
    dead_code_signals: int = 0


class AnalysisReport(BaseModel):
    repository_name: str
    repository_path: str
    scanned_at: datetime
    metrics: RepositoryMetrics
    digital_twin: CodeGraph
    evolution_dna: EvolutionDNA
    debt_forecast: list[DebtForecastPoint]
    architecture_debate: ArchitectureDebate
    scenarios: list[SimulationScenario]
    recommendations: list[Recommendation]
    findings: list[FileFinding]
    evolution_timeline: list[dict[str, str | int | float]] = Field(default_factory=list)
