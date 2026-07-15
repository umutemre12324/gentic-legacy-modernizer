"""
Agent 1 - Archaeology Agent (MCP Uyumlu - Java Desteği Eklendi)
"""

from __future__ import annotations

import os
import re
from typing import List

from MCP.mcp_client import MCPClient
from models.project_analysis import ProjectAnalysis, FileAnalysis


MAX_CHARS_PER_FILE = 2000 


CODE_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript", 
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".java": "java",
    ".jsp": "java",
    ".xml": "xml",
    ".properties": "properties",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".cs": "csharp",
    ".go": "go",
    ".rb": "ruby",
    ".php": "php",
    ".cpp": "cpp",
    ".c": "c",
    ".h": "c",
    ".html": "html",
    ".css": "css",
    ".vue": "vue",
}

UI_HINT_TOKENS = [
    "Button", "TextField", "Form", "Input", "View", "Screen",
    "@RestController", "@GetMapping", "@PostMapping",
    "@PutMapping", "@DeleteMapping", "@RequestMapping", "@Service",
    "@Repository", "@Component", "@Autowired"
]

SYSTEM_PROMPT = (
    "Sen bir yazılım arkeoloğusun. Sana verilen eski (legacy) kod parçasını "
    "analiz edip, gereksiz detaya girmeden özetlersin. Yanıtların kısa, net "
    "ve maddeler halinde olsun. Kod üretme, sadece analiz et."
)


class ArchaeologyAgent:
    def __init__(self, mcp: MCPClient):
        self.mcp = mcp

    def scan_files(self, root_path: str) -> List[str]:
        found = []
        for dirpath, _, filenames in os.walk(root_path):
            if any(part in [".git", ".idea", "target", ".mvn", "node_modules"] for part in dirpath.split(os.sep)):
                continue
            for fname in filenames:
                ext = os.path.splitext(fname)[1].lower()
                if ext in CODE_EXTENSIONS:
                    found.append(os.path.join(dirpath, fname))
        return sorted(found)

    def _read_snippet(self, path: str) -> str:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            return ""
        # Sadece ilk 2000 karakteri al
        return content[:MAX_CHARS_PER_FILE]

    def _detect_ui_elements(self, content: str) -> List[str]:
        return [tok for tok in UI_HINT_TOKENS if tok in content]

    def _detect_java_annotations(self, content: str) -> List[str]:
        annotations = re.findall(r'@([A-Za-z]+)', content)
        return list(set(annotations))

    def analyze_file(self, path: str) -> FileAnalysis:
        ext = os.path.splitext(path)[1].lower()
        language = CODE_EXTENSIONS.get(ext, "unknown")
        content = self._read_snippet(path)
        size = os.path.getsize(path) if os.path.exists(path) else 0

        analysis = FileAnalysis(path=path, language=language, size_bytes=size)
        if not content.strip():
            analysis.summary = "(boş veya okunamayan dosya)"
            return analysis

        # Java özel analiz
        extra_context = ""
        if language == "java":
            annotations = self._detect_java_annotations(content)
            if annotations:
                extra_context = f"\nTespit edilen Java annotation'ları: {', '.join(annotations[:10])}"

        # DAHA KISA PROMPT
        prompt = (
            f"Dosya: {os.path.basename(path)} ({language})\n\n"
            f"Kod:\n{content[:1500]}\n\n"  # 1500 karaktere düşürüldü
            f"{extra_context}\n"
            "1) Bu dosyanın ne yaptığını 2-3 cümlede özetle.\n"
            "2) İş mantığını (business logic) madde madde çıkar."
        )

        try:
            result = self.mcp.chat(prompt, system=SYSTEM_PROMPT)
        except Exception as exc:
            result = f"[LLM hatası: {exc}]"

        analysis.summary = result
        analysis.extracted_logic = result
        analysis.ui_elements = self._detect_ui_elements(content)
        return analysis

    def summarize_happy_path(self, analyses: List[FileAnalysis]) -> str:
        joined = "\n".join(f"- {a.path}: {a.summary[:200]}" for a in analyses[:20])
        prompt = (
            "Aşağıda bir projenin dosya özetleri var. Kullanıcının uygulamayı "
            "baştan sona nasıl kullandığını (happy path) kısa anlat:\n\n" + joined
        )
        try:
            return self.mcp.chat(prompt, system=SYSTEM_PROMPT)
        except Exception as exc:
            return f"[LLM hatası: {exc}]"

    def simplify_ui_to_schema(self, analyses: List[FileAnalysis]) -> dict:
        schema = {}
        for a in analyses:
            if a.ui_elements:
                schema[a.path] = {
                    "detected_ui_tokens": a.ui_elements[:10],
                    "note": "UI bileşenleri tespit edildi."
                }
        return schema

    def run(self, legacy_project_path: str) -> ProjectAnalysis:
        files = self.scan_files(legacy_project_path)
        print(f"[ArchaeologyAgent] {len(files)} kaynak dosyası bulundu.")

        analyses = []
        for i, path in enumerate(files, 1):
            print(f"[ArchaeologyAgent] ({i}/{len(files)}) analiz ediliyor: {path}")
            try:
                analyses.append(self.analyze_file(path))
            except Exception as e:
                print(f"   ⚠️ Hata: {e}")
                # Hata olsa bile devam et
                continue

        happy_path = self.summarize_happy_path(analyses) if analyses else "(dosya bulunamadı)"
        ui_schema = self.simplify_ui_to_schema(analyses)

        return ProjectAnalysis(
            root_path=legacy_project_path,
            files=analyses,
            happy_path_summary=happy_path,
            ui_to_schema=ui_schema,
        )