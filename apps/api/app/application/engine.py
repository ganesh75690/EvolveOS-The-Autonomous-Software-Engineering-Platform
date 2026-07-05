from __future__ import annotations

import ast
import hashlib
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import Settings
from app.domain.models import (
    AnalysisReport,
    ArchitectureDebate,
    ArchitecturePerspective,
    CodeGraph,
    CodeGraphEdge,
    CodeGraphNode,
    DebtForecastPoint,
    EvolutionDNA,
    FileFinding,
    FileKind,
    Recommendation,
    RepositoryAnalysisRequest,
    RepositoryMetrics,
    SimulationScenario,
)
from app.infrastructure.repository_scanner import RepositoryScanner, ScannedFile


class AnalysisEngine:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.scanner = RepositoryScanner(settings)

    def analyze_repository(self, request: RepositoryAnalysisRequest) -> AnalysisReport:
        scanned_files = self.scanner.scan(request.repository_path, request.include_hidden, request.max_files)
        findings = [self._analyze_file(file) for file in scanned_files]
        graph = self._build_graph(scanned_files, findings)
        metrics = self._build_metrics(findings)
        dna = self._build_dna(metrics)
        debt_forecast = self._build_debt_forecast(metrics)
        debate = self._build_architecture_debate(metrics, dna)
        scenarios = self._build_scenarios(metrics, dna)
        recommendations = self._build_recommendations(metrics, dna)
        timeline = self._build_timeline(Path(request.repository_path))
        repository_name = request.repository_name or Path(request.repository_path).name

        return AnalysisReport(
            repository_name=repository_name,
            repository_path=str(Path(request.repository_path).expanduser().resolve()),
            scanned_at=datetime.now(timezone.utc),
            metrics=metrics,
            digital_twin=graph,
            evolution_dna=dna,
            debt_forecast=debt_forecast,
            architecture_debate=debate,
            scenarios=scenarios,
            recommendations=recommendations,
            findings=findings,
            evolution_timeline=timeline,
        )

    def _analyze_file(self, file: ScannedFile) -> FileFinding:
        if file.kind == FileKind.python:
            return self._analyze_python(file)
        if file.kind in {FileKind.typescript, FileKind.javascript}:
            return self._analyze_javascript_like(file)
        if file.kind == FileKind.markdown:
            return self._analyze_markdown(file)
        if file.kind in {FileKind.json, FileKind.yaml, FileKind.toml}:
            return self._analyze_config(file)
        return FileFinding(path=str(file.path), kind=file.kind, lines=self._line_count(file.text))

    def _analyze_python(self, file: ScannedFile) -> FileFinding:
        try:
            tree = ast.parse(file.text)
        except SyntaxError:
            return FileFinding(path=str(file.path), kind=file.kind, lines=self._line_count(file.text), notes=["Syntax error prevented AST analysis"])

        imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        functions = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        complexity = self._python_complexity(tree)
        docs = self._documentation_ratio(file.text)
        security = self._security_signals_python(file.text)
        notes = []
        if complexity > 15:
            notes.append("High cyclomatic complexity detected")
        if docs < 0.2:
            notes.append("Documentation coverage is low")
        return FileFinding(
            path=str(file.path),
            kind=file.kind,
            lines=self._line_count(file.text),
            imports=len(imports),
            classes=len(classes),
            functions=len(functions),
            complexity=complexity,
            documentation_ratio=docs,
            security_issues=security,
            notes=notes,
        )

    def _analyze_javascript_like(self, file: ScannedFile) -> FileFinding:
        imports = re.findall(r"(?:import\s+.*?from\s+|require\()(['\"])(.+?)\1", file.text)
        classes = re.findall(r"\bclass\s+[A-ZA-Za-z0-9_]*", file.text)
        functions = re.findall(r"\bfunction\s+[A-Za-z0-9_]*|=>\s*\{", file.text)
        complexity = self._js_complexity(file.text)
        docs = self._documentation_ratio(file.text)
        security = self._security_signals_js(file.text)
        notes = []
        if complexity > 18:
            notes.append("Branching complexity is elevated")
        if docs < 0.15:
            notes.append("Inline documentation is sparse")
        return FileFinding(
            path=str(file.path),
            kind=file.kind,
            lines=self._line_count(file.text),
            imports=len(imports),
            classes=len(classes),
            functions=len(functions),
            complexity=complexity,
            documentation_ratio=docs,
            security_issues=security,
            notes=notes,
        )

    def _analyze_markdown(self, file: ScannedFile) -> FileFinding:
        docs = self._documentation_ratio(file.text)
        notes = ["Documentation asset"] if docs > 0.4 else []
        return FileFinding(path=str(file.path), kind=file.kind, lines=self._line_count(file.text), documentation_ratio=docs, notes=notes)

    def _analyze_config(self, file: ScannedFile) -> FileFinding:
        notes = []
        if any(token in file.text.lower() for token in ("secret", "password", "apikey", "token")):
            notes.append("Potential secret material in configuration")
        return FileFinding(path=str(file.path), kind=file.kind, lines=self._line_count(file.text), notes=notes)

    def _build_graph(self, scanned_files: list[ScannedFile], findings: list[FileFinding]) -> CodeGraph:
        nodes: list[CodeGraphNode] = []
        edges: list[CodeGraphEdge] = []
        path_to_node: dict[str, str] = {}
        for file, finding in zip(scanned_files, findings, strict=False):
            node_id = self._node_id(file.path)
            path_to_node[str(file.path)] = node_id
            nodes.append(
                CodeGraphNode(
                    id=node_id,
                    kind="file",
                    label=file.path.name,
                    metadata={
                        "kind": file.kind.value,
                        "lines": finding.lines,
                        "complexity": round(finding.complexity, 2),
                    },
                ),
            )

        file_lookup = {str(file.path): file for file in scanned_files}
        for file in scanned_files:
            imports = self._extract_import_targets(file)
            source_id = path_to_node[str(file.path)]
            for target in imports:
                target_path = self._resolve_relative_target(file.path, target, file_lookup)
                if target_path is None:
                    continue
                edges.append(CodeGraphEdge(source=source_id, target=path_to_node[str(target_path)], relation="imports"))
        return CodeGraph(nodes=nodes, edges=edges)

    def _build_metrics(self, findings: list[FileFinding]) -> RepositoryMetrics:
        file_count = len(findings)
        language_breakdown = Counter(finding.kind.value for finding in findings)
        total_lines = sum(finding.lines for finding in findings)
        average_complexity = round(sum(finding.complexity for finding in findings) / file_count, 2) if file_count else 0.0
        documentation_coverage = round(sum(finding.documentation_ratio for finding in findings) / file_count, 4) if file_count else 0.0
        security_findings = sum(len(finding.security_issues) for finding in findings)
        duplication_signals = self._duplication_signals(findings)
        dead_code_signals = self._dead_code_signals(findings)
        return RepositoryMetrics(
            file_count=file_count,
            language_breakdown=dict(language_breakdown),
            total_lines=total_lines,
            average_complexity=average_complexity,
            documentation_coverage=documentation_coverage,
            security_findings=security_findings,
            duplication_signals=duplication_signals,
            dead_code_signals=dead_code_signals,
        )

    def _build_dna(self, metrics: RepositoryMetrics) -> EvolutionDNA:
        security_score = max(0.0, 100.0 - metrics.security_findings * 10.0)
        doc_score = min(100.0, metrics.documentation_coverage * 100.0)
        complexity_score = max(0.0, 100.0 - metrics.average_complexity * 4.5)
        testing_score = self._testing_score(metrics)
        performance_score = max(0.0, 100.0 - max(0, metrics.average_complexity - 5) * 3.0)
        maintainability = max(0.0, min(100.0, 70.0 + doc_score * 0.2 - metrics.average_complexity * 1.5 - metrics.duplication_signals * 4.0))
        architecture = max(0.0, min(100.0, 75.0 - metrics.duplication_signals * 3.0 - metrics.dead_code_signals * 2.0))
        scalability = max(0.0, min(100.0, 60.0 + performance_score * 0.25 + architecture * 0.15))
        return EvolutionDNA(
            architecture=round(architecture, 2),
            maintainability=round(maintainability, 2),
            security=round(security_score, 2),
            scalability=round(scalability, 2),
            testing=round(testing_score, 2),
            documentation=round(doc_score, 2),
            performance=round(performance_score, 2),
            complexity=round(complexity_score, 2),
        )

    def _build_debt_forecast(self, metrics: RepositoryMetrics) -> list[DebtForecastPoint]:
        base_index = max(0.0, metrics.average_complexity * 6.5 + metrics.security_findings * 4.5 + metrics.duplication_signals * 3.5)
        forecast: list[DebtForecastPoint] = []
        for offset, release in enumerate(("current", "next", "next+1", "next+2"), start=0):
            growth = 1.0 + offset * 0.14
            index = round(base_index * growth + metrics.dead_code_signals * 0.5, 2)
            bugs = round(index * 0.18 + metrics.security_findings * 0.4, 2)
            effort = round(index * 7.5 + metrics.file_count * (1.8 + offset * 0.4), 2)
            forecast.append(DebtForecastPoint(release=release, technical_debt_index=index, projected_bugs=bugs, projected_effort_hours=effort))
        return forecast

    def _build_architecture_debate(self, metrics: RepositoryMetrics, dna: EvolutionDNA) -> ArchitectureDebate:
        perspectives = [
            ArchitecturePerspective(
                role="Software Architect",
                stance="Introduce stronger modular boundaries and explicit dependency direction.",
                rationale=f"Architecture score is {dna.architecture:.1f} and duplication signals are {metrics.duplication_signals}.",
                confidence=self._confidence(metrics.average_complexity, dna.architecture),
            ),
            ArchitecturePerspective(
                role="Security Engineer",
                stance="Prioritize security hot spots, config hygiene, and unsafe execution paths.",
                rationale=f"Detected {metrics.security_findings} security indicators across the repository.",
                confidence=self._confidence(metrics.security_findings + 1, dna.security),
            ),
            ArchitecturePerspective(
                role="Performance Engineer",
                stance="Reduce hot paths and simplify high-complexity code before scaling infrastructure.",
                rationale=f"Average complexity is {metrics.average_complexity:.1f} and performance DNA is {dna.performance:.1f}.",
                confidence=self._confidence(metrics.average_complexity, dna.performance),
            ),
            ArchitecturePerspective(
                role="DevOps Engineer",
                stance="Invest in release automation, observability, and repeatable environment setup.",
                rationale="The platform benefits from deterministic delivery and runtime diagnostics.",
                confidence=0.81,
            ),
            ArchitecturePerspective(
                role="QA Engineer",
                stance="Expand tests around high-complexity and low-documentation areas first.",
                rationale=f"Testing DNA is {dna.testing:.1f} while documentation coverage remains {metrics.documentation_coverage:.2%}.",
                confidence=self._confidence(metrics.documentation_coverage * 100.0, dna.testing),
            ),
        ]
        balanced_decision = "Focus the next engineering cycle on reducing complexity and security risk in the top 20% most connected files, then widen test coverage around the stabilized boundaries."
        tradeoffs = [
            "Fast feature delivery slows slightly while the architecture is tightened.",
            "Short-term refactoring cost is offset by lower future maintenance and incident load.",
        ]
        return ArchitectureDebate(perspectives=perspectives, balanced_decision=balanced_decision, tradeoffs=tradeoffs)

    def _build_scenarios(self, metrics: RepositoryMetrics, dna: EvolutionDNA) -> list[SimulationScenario]:
        resilience = max(0.0, min(100.0, (dna.architecture + dna.testing + dna.security + dna.scalability) / 4.0))
        return [
            SimulationScenario(
                name="developer_departure",
                description="A core contributor leaves and tribal knowledge drops.",
                resilience_score=round(resilience - (100.0 - dna.documentation) * 0.1, 2),
                failure_modes=["Unwritten architectural intent", "Slower incident response"],
                mitigation_actions=["Improve design documentation", "Add ownership metadata", "Rotate code reviews"],
            ),
            SimulationScenario(
                name="traffic_growth",
                description="Traffic doubles while code remains unchanged.",
                resilience_score=round(resilience - max(0.0, metrics.average_complexity - 5.0) * 2.0, 2),
                failure_modes=["Hot path latency", "Downstream saturation"],
                mitigation_actions=["Cache high-cost operations", "Profile the longest dependency chain"],
            ),
            SimulationScenario(
                name="dependency_removal",
                description="A transitive dependency disappears or is replaced.",
                resilience_score=round(resilience - metrics.duplication_signals * 1.5, 2),
                failure_modes=["Tight coupling to vendor APIs", "Brittle integration tests"],
                mitigation_actions=["Create adapter layers", "Pin critical interfaces", "Add contract tests"],
            ),
        ]

    def _build_recommendations(self, metrics: RepositoryMetrics, dna: EvolutionDNA) -> list[Recommendation]:
        recommendations: list[Recommendation] = []
        if metrics.security_findings:
            recommendations.append(
                Recommendation(
                    title="Remediate security findings",
                    explanation="Unsafe execution patterns or secret-like configuration values were detected and should be removed first.",
                    confidence=0.95,
                    expected_impact="Lower exploitability and reduced incident risk",
                    estimated_effort=f"{max(2, metrics.security_findings * 2)} engineer-hours",
                    rollback_strategy="Revert the last security-hardening change if it breaks runtime behavior, then re-apply with narrower scope.",
                    risks=["Temporary feature slowdown", "Potential compatibility adjustments"],
                ),
            )
        if metrics.average_complexity >= 8:
            recommendations.append(
                Recommendation(
                    title="Decompose high-complexity modules",
                    explanation="Complexity is high enough to justify extracting smaller units with explicit interfaces.",
                    confidence=0.88,
                    expected_impact="Lower future defect rate and easier testing",
                    estimated_effort="1-3 focused refactoring days",
                    rollback_strategy="Keep refactors atomic behind feature flags or separate commits so individual extractions can be reverted.",
                    risks=["Transient merge conflicts", "Short-term code churn"],
                ),
            )
        if metrics.documentation_coverage < 0.25:
            recommendations.append(
                Recommendation(
                    title="Improve architectural documentation",
                    explanation="Low documentation coverage increases onboarding friction and knowledge concentration risk.",
                    confidence=0.84,
                    expected_impact="Faster onboarding and fewer repeated design questions",
                    estimated_effort="A few documentation iterations per key module",
                    rollback_strategy="Documentation changes are low risk; revert only if they become inaccurate and replace with updated notes.",
                    risks=["Stale docs if code changes without updates"],
                ),
            )
        if not recommendations:
            recommendations.append(
                Recommendation(
                    title="Maintain current architecture",
                    explanation="The repository currently looks balanced enough to prioritize incremental quality improvements over major redesign.",
                    confidence=0.72,
                    expected_impact="Preserve velocity while keeping technical debt stable",
                    estimated_effort="Continuous monitoring",
                    rollback_strategy="Not applicable; this is a watchful operating posture.",
                    risks=["Drift can still accumulate if monitoring stops"],
                ),
            )
        return recommendations

    def _build_timeline(self, root: Path) -> list[dict[str, str | int | float]]:
        timeline: list[dict[str, str | int | float]] = []
        if (root / ".git").exists():
            try:
                result = subprocess.run(
                    ["git", "-C", str(root), "log", "--date=iso-strict", "--pretty=format:%H|%ad|%s", "--name-only"],
                    capture_output=True,
                    text=True,
                    check=False,
                    timeout=10,
                )
                commits = [chunk for chunk in result.stdout.split("\n\n") if chunk.strip()]
                for index, chunk in enumerate(commits[:10]):
                    lines = [line for line in chunk.splitlines() if line.strip()]
                    if not lines:
                        continue
                    commit_bits = lines[0].split("|", 2)
                    if len(commit_bits) < 3:
                        continue
                    timeline.append({"commit": commit_bits[0], "timestamp": commit_bits[1], "message": commit_bits[2], "generation": index + 1})
            except (OSError, subprocess.SubprocessError):
                pass
        if not timeline:
            timeline.append({"commit": "filesystem-snapshot", "timestamp": datetime.now(timezone.utc).isoformat(), "message": "Initial repository scan", "generation": 1})
        return timeline

    def _python_complexity(self, tree: ast.AST) -> float:
        branch_nodes = (
            ast.If,
            ast.For,
            ast.AsyncFor,
            ast.While,
            ast.Try,
            ast.With,
            ast.AsyncWith,
            ast.BoolOp,
            ast.IfExp,
            ast.Match,
        )
        score = 1
        for node in ast.walk(tree):
            if isinstance(node, branch_nodes):
                score += 1
        return float(score)

    def _js_complexity(self, text: str) -> float:
        patterns = [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bcase\b", r"\bcatch\b", r"\?", r"&&", r"\|\|"]
        score = 1.0
        for pattern in patterns:
            score += len(re.findall(pattern, text)) * 0.5
        return round(score, 2)

    def _security_signals_python(self, text: str) -> list[str]:
        signals = []
        checks = {
            "use of eval": r"\beval\(",
            "use of exec": r"\bexec\(",
            "subprocess shell invocation": r"subprocess\.[^(\n]*\([^\n]*shell\s*=\s*True",
            "unsafe yaml load": r"yaml\.load\(",
            "pickle deserialization": r"pickle\.(loads|load)\(",
            "possible secret literal": r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"]",
        }
        for label, pattern in checks.items():
            if re.search(pattern, text):
                signals.append(label)
        return signals

    def _security_signals_js(self, text: str) -> list[str]:
        signals = []
        checks = {
            "use of eval": r"\beval\(",
            "dynamic function constructor": r"new\s+Function\(",
            "dangerously set html": r"dangerouslySetInnerHTML",
            "direct innerHTML assignment": r"\.innerHTML\s*=",
            "shell execution": r"child_process\.(exec|execSync|spawnSync)",
        }
        for label, pattern in checks.items():
            if re.search(pattern, text):
                signals.append(label)
        return signals

    def _documentation_ratio(self, text: str) -> float:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return 0.0
        doc_lines = sum(1 for line in lines if line.startswith(("#", "//", "/*", "*", "///", "<!--")))
        return round(doc_lines / len(lines), 4)

    def _duplication_signals(self, findings: list[FileFinding]) -> int:
        signatures = Counter((finding.kind.value, round(finding.complexity), finding.lines // 20) for finding in findings)
        return sum(count - 1 for count in signatures.values() if count > 1)

    def _dead_code_signals(self, findings: list[FileFinding]) -> int:
        return sum(1 for finding in findings if finding.functions == 0 and finding.classes == 0 and finding.lines > 0 and finding.kind in {FileKind.python, FileKind.typescript, FileKind.javascript})

    def _testing_score(self, metrics: RepositoryMetrics) -> float:
        test_files = 1 if metrics.file_count and metrics.documentation_coverage > 0.5 else 0
        return min(100.0, (test_files / max(1, metrics.file_count)) * 300.0)

    def _confidence(self, primary_signal: float, quality: float) -> float:
        combined = 0.55 + min(0.35, abs(primary_signal) / 200.0) + min(0.1, quality / 1000.0)
        return round(min(0.98, combined), 2)

    def _extract_import_targets(self, file: ScannedFile) -> list[str]:
        if file.kind == FileKind.python:
            targets = []
            try:
                tree = ast.parse(file.text)
            except SyntaxError:
                return targets
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        targets.append(alias.name)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    targets.append(node.module)
            return targets
        matches = re.findall(r"(?:import\s+.*?from\s+|require\()(['\"])(.+?)\1", file.text)
        return [target for _, target in matches]

    def _resolve_relative_target(self, source: Path, import_target: str, file_lookup: dict[str, ScannedFile]) -> Path | None:
        if import_target.startswith((".", "/")):
            candidate = (source.parent / import_target).resolve()
            if candidate.is_file():
                return candidate
            for suffix in (".py", ".ts", ".tsx", ".js", ".jsx"):
                suffixed = candidate.with_suffix(suffix)
                if suffixed.is_file():
                    return suffixed
            return None
        module_path = import_target.replace(".", "/")
        for candidate in file_lookup:
            candidate_path = Path(candidate)
            if candidate_path.as_posix().endswith(module_path + ".py") or candidate_path.as_posix().endswith(module_path + ".ts") or candidate_path.as_posix().endswith(module_path + ".tsx"):
                return candidate_path
        return None

    def _node_id(self, path: Path) -> str:
        return hashlib.sha1(str(path).encode("utf-8")).hexdigest()[:16]

    def _line_count(self, text: str) -> int:
        return len(text.splitlines())
