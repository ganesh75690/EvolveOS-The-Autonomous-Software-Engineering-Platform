from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.core.config import Settings
from app.domain.models import FileKind


@dataclass(slots=True)
class ScannedFile:
    path: Path
    kind: FileKind
    text: str


class RepositoryScanner:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def scan(self, repository_path: str, include_hidden: bool = False, max_files: int | None = None) -> list[ScannedFile]:
        root = Path(repository_path).expanduser().resolve()
        if not root.exists():
            raise FileNotFoundError(f"Repository path does not exist: {root}")

        scanned: list[ScannedFile] = []
        limit = max_files or self.settings.max_repository_files
        for file_path in self._iter_files(root, include_hidden=include_hidden):
            if len(scanned) >= limit:
                break
            try:
                if file_path.stat().st_size > self.settings.max_file_size_bytes:
                    continue
                text = file_path.read_text(encoding="utf-8", errors="ignore")
            except (OSError, UnicodeError):
                continue
            scanned.append(ScannedFile(path=file_path, kind=self._detect_kind(file_path), text=text))
        return scanned

    def _iter_files(self, root: Path, include_hidden: bool) -> list[Path]:
        paths: list[Path] = []
        for file_path in root.rglob("*"):
            if not file_path.is_file():
                continue
            if not include_hidden and any(part.startswith(".") for part in file_path.relative_to(root).parts):
                continue
            if file_path.name in {"node_modules", "dist", "build", "coverage"}:
                continue
            paths.append(file_path)
        return paths

    def _detect_kind(self, file_path: Path) -> FileKind:
        suffix = file_path.suffix.lower()
        if suffix == ".py":
            return FileKind.python
        if suffix in {".ts", ".tsx"}:
            return FileKind.typescript
        if suffix in {".js", ".jsx"}:
            return FileKind.javascript
        if suffix in {".md", ".markdown"}:
            return FileKind.markdown
        if suffix == ".json":
            return FileKind.json
        if suffix in {".yml", ".yaml"}:
            return FileKind.yaml
        if suffix == ".toml":
            return FileKind.toml
        return FileKind.other
