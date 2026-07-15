"""
Archaeology Agent'in ürettiği çıktıları temsil eden veri modelleri.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class FileAnalysis:
    path: str
    language: str
    size_bytes: int
    summary: str = ""
    extracted_logic: str = ""
    ui_elements: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ProjectAnalysis:
    root_path: str
    files: List[FileAnalysis] = field(default_factory=list)
    happy_path_summary: str = ""
    ui_to_schema: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "root_path": self.root_path,
            "files": [f.to_dict() for f in self.files],
            "happy_path_summary": self.happy_path_summary,
            "ui_to_schema": self.ui_to_schema,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectAnalysis":
        files = [FileAnalysis(**f) for f in data.get("files", [])]
        return cls(
            root_path=data.get("root_path", ""),
            files=files,
            happy_path_summary=data.get("happy_path_summary", ""),
            ui_to_schema=data.get("ui_to_schema", {}),
        )