from __future__ import annotations

import os
import re
from typing import List, Dict, Optional

from MCP.mcp_client import MCPClient
from Agent.standart.standart_agent import StandardsAgent
from models.business_analysis import BusinessAnalysis

SYSTEM_PROMPT = (
    "Sen kıdemli bir yazılım geliştiricisisin. Sana verilen legacy dosyayı analiz edip, "
    "o dosyanın diline ve yapısına uygun modern, temiz ve çalışır kod üretirsin.\n\n"
    "KURALLAR:\n"
    "1. DOSYA TİPİNİ TANI: Java dosyasıysa Java, Python'sa Python, C# ise C# üret.\n"
    "2. SADECE KOD ÜRET: Açıklama ekleme, sadece kod bloğu.\n"
    "3. MODERN YAPILAR KULLAN: Spring Boot (Java), FastAPI (Python), .NET Core (C#) vb.\n"
    "4. YORUM SATIRLARI EKLE: Kodun ne yaptığını açıkla.\n"
    "5. Kodu ```java, ```python, ```csharp vb. ile başlat ve bitir.\n\n"
    "ÖRNEK:\n"
    "- Java dosyası için: ```java ... ```\n"
    "- Python dosyası için: ```python ... ```\n"
    "- C# dosyası için: ```csharp ... ```\n"
    "- JavaScript dosyası için: ```javascript ... ```"
)

# Çok dilli kod bloğu regex'i
CODE_BLOCK_RE = re.compile(r"```(?:java|python|xml|javascript|typescript|go|rust|cpp|csharp|php|ruby|swift|kt|dart|html|css)?\s*(.*?)```", re.DOTALL)

# Hangi dosya uzantısı hangi dil
EXT_TO_LANG = {
    ".java": "java",
    ".py": "python",
    ".xml": "xml",
    ".properties": "properties",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
    ".cpp": "cpp",
    ".c": "c",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".cshtml": "csharp",
    ".php": "php",
    ".rb": "ruby",
    ".swift": "swift",
    ".kt": "kotlin",
    ".dart": "dart",
    ".html": "html",
    ".css": "css",
    ".scss": "css",
    ".vue": "vue",
    ".sh": "shell",
    ".bash": "shell",
    ".sql": "sql",
}

# Dil → dosya uzantısı (ters çeviri)
LANG_TO_EXT = {v: k for k, v in EXT_TO_LANG.items()}


class DeveloperAgent:
    def __init__(self, mcp: MCPClient, standards: StandardsAgent, output_dir: str = "output/new_project"):
        self.mcp = mcp
        self.standards = standards
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    # ------------------------------------------------------------------ #
    def _extract_code(self, raw_response: str) -> str:
        """Kod bloğunu dilden bağımsız çıkar"""
        match = CODE_BLOCK_RE.search(raw_response)
        if match:
            return match.group(1).strip()
        return raw_response.strip()

    def _detect_language(self, source_file: str) -> str:
        """Dosya uzantısından dili tespit et"""
        if not source_file or source_file == "unknown":
            return "python"
        ext = os.path.splitext(source_file)[1].lower()
        return EXT_TO_LANG.get(ext, "python")

    def _get_file_extension(self, language: str) -> str:
        """Dilden dosya uzantısını bul"""
        return LANG_TO_EXT.get(language, ".py")

    # ------------------------------------------------------------------ #
    def _should_skip_file(self, source_file: str) -> bool:
        """Bu dosya atlanmalı mı?"""
        skip_patterns = [
            "pom.xml",
            "application.properties",
            "application.yml",
            "test",
            "target",
            ".git",
            "node_modules",
            "__pycache__",
            ".idea",
            ".vscode",
        ]
        source_lower = source_file.lower()
        return any(p in source_lower for p in skip_patterns)

    # ------------------------------------------------------------------ #
    def design_module(self, module_name: str, know_how: List[str], source_file: str = "") -> str:
        """
        Technical Designer: modül için kod üretir.
        Kaynak dosyaya göre dil seçer.
        """
        know_how_txt = "\n".join(f"- {k}" for k in know_how[:10]) or "- (belirli bir kural yok)"
        
        # Dil tespiti - KESİN OLARAK BELİRT!
        if source_file and source_file != "unknown":
            language = self._detect_language(source_file)
            ext = self._get_file_extension(language)
            # Dili kesin olarak söyle
            lang_hint = f"⚠️ BU DOSYA '{language.upper()}' DİLİNDEDİR! Lütfen sadece '{language}' dilinde modern kod üret. KESİNLİKLE BAŞKA DİLDE KOD ÜRETME!"
            
            # Java için ekstra uyarı
            if language == "java":
                lang_hint += " Bu bir Java dosyasıdır, SPRING BOOT ile Java kodu üret!"
        else:
            language = "python"
            ext = ".py"
            lang_hint = "Dosya tipi bilinmiyor, varsayılan Python kodu üret."

        prompt = (
            f"Modül adı: '{module_name}'\n"
            f"Kaynak dosya: {source_file}\n"
            f"{lang_hint}\n\n"
            f"İş kuralları / know-how:\n{know_how_txt}\n\n"
            f"{self.standards.as_prompt_context()}\n\n"
            f"Bu bilgilere göre '{module_name}' modülünü oluşturan kodu üret.\n"
            f"SADECE KOD ÜRET, açıklama ekleme!\n"
            f"Kodu ```{language} ile başlat ve ``` ile bitir."
        )
        
        try:
            raw = self.mcp.chat(prompt, system=SYSTEM_PROMPT)
        except Exception as exc:
            return f"# [LLM hatası: {exc}]\n"
        
        return self._extract_code(raw)

    def write_module(self, module_name: str, code: str, language: str = "python") -> str:
        """Modülü dosyaya yazar"""
        os.makedirs(self.output_dir, exist_ok=True)
        ext = self._get_file_extension(language)
        file_path = os.path.join(self.output_dir, f"{module_name}{ext}")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
        return file_path

    # ------------------------------------------------------------------ #
    def run(self, business_analysis: BusinessAnalysis, module_names: List[str] = None, source_files: Dict[str, str] = None) -> List[str]:
        """
        module_names verilmezse, iş kurallarından kaynak dosya adlarına göre
        modül isimleri türetilir.
        
        source_files: {module_name: source_file_path} sözlüğü
        """
        # Eğer source_files gönderilmediyse, business_rules'dan çıkarmaya çalış
        if source_files is None:
            source_files = {}
            
            if not module_names:
                seen = set()
                module_names = []
                
                for rule in business_analysis.business_rules:
                    source = rule.source_file
                    
                    # Atlanacak dosyaları kontrol et
                    if self._should_skip_file(source):
                        continue
                    
                    base = os.path.splitext(os.path.basename(source))[0]
                    base = re.sub(r'[^a-zA-Z0-9_]', '_', base).lower()
                    
                    # Ana modülleri al
                    if base and base not in seen and len(base) > 2:
                        seen.add(base)
                        module_names.append(base)
                        source_files[base] = source
                
                if not module_names:
                    module_names = ["core"]
                    source_files["core"] = "unknown"
            else:
                # module_names verildiyse source_files'ı doldur
                for name in module_names:
                    if name not in source_files:
                        source_files[name] = "unknown"

        written_files: List[str] = []
        
        for name in module_names:
            print(f"[DeveloperAgent] Modül tasarlanıyor: {name}")
            source_file = source_files.get(name, "unknown")
            
            # Dil tespiti - source_file'a göre!
            language = self._detect_language(source_file)
            
            # Eğer source_file "unknown" ise ve language hala python ise uyarı ver
            if source_file == "unknown" and language == "python":
                print(f"[DeveloperAgent] ⚠️ Uyarı: {name} için source_file bilinmiyor, varsayılan Python kullanılıyor!")
            else:
                print(f"[DeveloperAgent]   📝 Dosya: {os.path.basename(source_file)} → Dil: {language.upper()}")
            
            code = self.design_module(name, business_analysis.know_how, source_file)
            
            # Sadece Python için sözdizimi kontrolü yap
            if language == "python":
                print(f"[DeveloperAgent] Sözdizimi kontrol ediliyor: {name}")
                code = self._try_fix_syntax(code, name)
            
            path = self.write_module(name, code, language)
            written_files.append(path)
            print(f"[DeveloperAgent] ✅ Yazıldı: {path}")

        return written_files

    # ------------------------------------------------------------------ #
    def _try_fix_syntax(self, code: str, module_name: str, max_attempts: int = 2) -> str:
        """Sadece Python için sözdizimi kontrolü"""
        import py_compile
        
        tmp_path = os.path.join(self.output_dir, f"_tmp_{module_name}.py")
        os.makedirs(self.output_dir, exist_ok=True)

        current_code = code
        for attempt in range(max_attempts):
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(current_code)
            try:
                py_compile.compile(tmp_path, doraise=True)
                os.remove(tmp_path)
                return current_code
            except py_compile.PyCompileError as exc:
                print(f"[DeveloperAgent] Sözdizimi hatası (deneme {attempt+1}): {exc}")
                fix_prompt = (
                    f"Aşağıdaki Python kodunda sözdizimi hatası var:\n\n"
                    f"HATA:\n{exc}\n\nKOD:\n```python\n{current_code}\n```\n\n"
                    "Hatayı düzelt ve SADECE düzeltilmiş tam kodu ```python``` bloğunda döndür."
                )
                try:
                    fixed = self.mcp.chat(fix_prompt, system=SYSTEM_PROMPT)
                    current_code = self._extract_code(fixed)
                except Exception as llm_exc:
                    print(f"[DeveloperAgent] Otomatik düzeltme başarısız: {llm_exc}")
                    break

        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return current_code