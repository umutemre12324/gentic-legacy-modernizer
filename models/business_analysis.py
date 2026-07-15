"""
Analyst Agent'in ürettiği iş kuralları / strateji notları için veri modelleri.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class BusinessRule:
    id: str
    description: str
    source_file: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class BusinessAnalysis:
    business_rules: List[BusinessRule] = field(default_factory=list)
    strategy_notes: str = ""
    know_how: List[str] = field(default_factory=list)
    memory: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "business_rules": [r.to_dict() for r in self.business_rules],
            "strategy_notes": self.strategy_notes,
            "know_how": self.know_how,
            "memory": self.memory,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BusinessAnalysis":
        rules = [BusinessRule(**r) for r in data.get("business_rules", [])]
        return cls(
            business_rules=rules,
            strategy_notes=data.get("strategy_notes", ""),
            know_how=data.get("know_how", []),
            memory=data.get("memory", {}),
        )