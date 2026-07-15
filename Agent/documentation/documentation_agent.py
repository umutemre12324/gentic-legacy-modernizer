"""
Agent 5 - Documentation Agent (MCP Uyumlu)
--------------------------------
Görevleri:
    - Generates Documents
    - Analysis Documents
    - Technical Diagrams   (Mermaid formatında, .md içine gömülü)
    - Technical Document
"""

from __future__ import annotations

import os
from typing import List

from MCP.mcp_client import MCPClient
from models.project_analysis import ProjectAnalysis
from models.business_analysis import BusinessAnalysis

SYSTEM_PROMPT = (
    "Sen teknik dokümantasyon yazan bir teknik yazarsın. Markdown formatında, "
    "açık ve profesyonel dokümanlar üretirsin."
)


class DocumentationAgent:
    def __init__(self, mcp: MCPClient, output_dir: str = "output/docs"):
        self.mcp = mcp
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    # ------------------------------------------------------------------ #
    def generate_analysis_document(self, project_analysis: ProjectAnalysis) -> str:
        lines = [
            "# Legacy Proje Analiz Dokümanı",
            "",
            f"**Kaynak dizin:** `{project_analysis.root_path}`",
            f"**Taranan dosya sayısı:** {len(project_analysis.files)}",
            "",
            "## Happy Path Özeti",
            project_analysis.happy_path_summary or "(yok)",
            "",
            "## Dosya Bazlı Özetler",
        ]
        for f in project_analysis.files:
            lines.append(f"### `{f.path}`")
            lines.append(f"- Dil: {f.language}")
            lines.append(f"- Boyut: {f.size_bytes} byte")
            lines.append(f"- Özet: {f.summary[:500]}")
            lines.append("")

        content = "\n".join(lines)
        path = os.path.join(self.output_dir, "analysis_document.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    def generate_technical_document(self, business_analysis: BusinessAnalysis) -> str:
        lines = [
            "# Teknik / İş Kuralları Dokümanı",
            "",
            "## Strateji Notları",
            business_analysis.strategy_notes or "(yok)",
            "",
            "## İş Kuralları",
        ]
        for rule in business_analysis.business_rules:
            lines.append(f"- **{rule.id}** ({rule.source_file}): {rule.description[:400]}")

        content = "\n".join(lines)
        path = os.path.join(self.output_dir, "technical_document.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    def generate_architecture_diagram(self, module_names: List[str]) -> str:
        """Mermaid formatında basit bir mimari diyagramı üretir."""
        nodes = "\n".join(f'    Orchestrator --> {name}["{name}.py"]' for name in module_names)
        mermaid = (
            "```mermaid\n"
            "flowchart TD\n"
            "    Legacy[Legacy Proje] --> Archaeology[Archaeology Agent]\n"
            "    Archaeology --> Analyst[Analyst Agent]\n"
            "    Analyst --> Orchestrator((Python Orchestrator))\n"
            "    Standards[Standards Agent] --> Orchestrator\n"
            f"{nodes}\n"
            "    Orchestrator --> Documentation[Documentation Agent]\n"
            "```\n"
        )
        content = "# Teknik Mimari Diyagramı\n\n" + mermaid
        path = os.path.join(self.output_dir, "technical_diagram.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    # ------------------------------------------------------------------ #
    def run(self, project_analysis: ProjectAnalysis, business_analysis: BusinessAnalysis,
            module_names: List[str]) -> List[str]:
        print("[DocumentationAgent] Analiz dokümanı oluşturuluyor...")
        p1 = self.generate_analysis_document(project_analysis)
        print("[DocumentationAgent] Teknik doküman oluşturuluyor...")
        p2 = self.generate_technical_document(business_analysis)
        print("[DocumentationAgent] Mimari diyagram oluşturuluyor...")
        p3 = self.generate_architecture_diagram(module_names)
        return [p1, p2, p3]