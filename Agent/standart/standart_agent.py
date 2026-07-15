"""
Agent 4 - Standards Agent (mimarideki "Platform Agent")
---------------------------------------------------------
Görevleri:
    - Provides Platform Modules
    - Swift UI Components (örnek proje kültüne göre bileşen kütüphaneleri)
    - Base Models, Structs
    - Patterns

Bu ajan LLM çağırmaz; kurum/proje standartlarını temsil eden statik (veya
dosyadan okunan) bir "kural kütüphanesi" gibi çalışır. Developer Agent,
kod üretirken bu ajandan şablon ve kural ister.
"""

from __future__ import annotations

import json
import os
from typing import Dict, Any


DEFAULT_STANDARDS: Dict[str, Any] = {
    "base_models": {
        "description": "Tüm veri modelleri için ortak taban sınıf kuralları.",
        "python_template": (
            "from dataclasses import dataclass\n\n"
            "@dataclass\n"
            "class BaseModel:\n"
            "    id: str\n"
        ),
    },
    "patterns": [
        "Repository Pattern: veri erişimi servis katmanından ayrılmalı.",
        "Dependency Injection: bileşenler doğrudan örneklenmek yerine dışarıdan verilmeli.",
        "Single Responsibility: her modül tek bir işten sorumlu olmalı.",
        "Error Handling: hatalar sessizce yutulmamalı, loglanmalı ve anlamlı mesajla fırlatılmalı.",
    ],
    "ui_components": {
        "note": "Legacy UI bileşenleri yeni platformun bileşen kütüphanesine eşlenmelidir.",
        "mapping_hint": {
            "Button": "PlatformButton",
            "TextField": "PlatformTextField",
            "Form": "PlatformForm",
            "View": "PlatformScreen",
        },
    },
    "project_structure": {
        "note": "Yeni kod bu klasör yapısına göre üretilmelidir.",
        "layout": ["models/", "services/", "controllers/", "ui/", "tests/"],
    },
}


class StandardsAgent:
    def __init__(self, standards_path: str = None):
        if standards_path and os.path.exists(standards_path):
            with open(standards_path, "r", encoding="utf-8") as f:
                self.standards = json.load(f)
        else:
            self.standards = DEFAULT_STANDARDS

    def get_patterns(self):
        return self.standards.get("patterns", [])

    def get_base_model_template(self, language: str = "python") -> str:
        key = f"{language}_template"
        return self.standards.get("base_models", {}).get(key, "")

    def get_ui_mapping(self) -> Dict[str, str]:
        return self.standards.get("ui_components", {}).get("mapping_hint", {})

    def get_project_layout(self):
        return self.standards.get("project_structure", {}).get("layout", [])

    def as_prompt_context(self) -> str:
        patterns = "\n".join(f"- {p}" for p in self.get_patterns())
        layout = ", ".join(self.get_project_layout())
        return (
            f"Uygulanması gereken tasarım prensipleri:\n{patterns}\n\n"
            f"Beklenen klasör yapısı: {layout}\n"
        )