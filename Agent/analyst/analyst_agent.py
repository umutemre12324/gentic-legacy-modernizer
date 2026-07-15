from __future__ import annotations

import json
import os
import re
from typing import List, Optional

from MCP.mcp_client import MCPClient
from models.project_analysis import ProjectAnalysis
from models.business_analysis import BusinessAnalysis, BusinessRule

SYSTEM_PROMPT = (
    "Sen bir kıdemli yazılım analistisin. İş kurallarını kısa ve net çıkar."
)


class AnalystAgent:
    def __init__(self, mcp: MCPClient, memory_path: str = "output/analyst_memory.json"):
        self.mcp = mcp
        self.memory_path = memory_path
        self.memory = self._load_memory()
        self.max_files_to_analyze = None  # None = hepsi, veya sayı

    def _load_memory(self) -> dict:
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_memory(self) -> None:
        os.makedirs(os.path.dirname(self.memory_path) or ".", exist_ok=True)
        with open(self.memory_path, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, ensure_ascii=False, indent=2)

    def remember(self, key: str, value) -> None:
        self.memory[key] = value
        self._save_memory()

    def set_max_files(self, count: Optional[int] = None):
        """
        Kaç dosya taranacağını belirler.
        - None: Tüm dosyalar
        - 5: Sadece ilk 5 dosya
        - 0: Hiç dosya yok
        """
        self.max_files_to_analyze = count
        print(f"[AnalystAgent] Maksimum dosya sayısı: {count if count is not None else 'TÜMÜ'}")

    def extract_business_rules(self, project_analysis: ProjectAnalysis) -> List[BusinessRule]:
        rules: List[BusinessRule] = []
        
        # Hangi dosyaların analiz edileceğini seç
        files_to_analyze = project_analysis.files
        if self.max_files_to_analyze is not None and self.max_files_to_analyze > 0:
            files_to_analyze = project_analysis.files[:self.max_files_to_analyze]
        
        total_files = len(files_to_analyze)
        print(f"[AnalystAgent] {total_files} dosya analiz edilecek...")
        
        summaries = []
        for i, file_analysis in enumerate(files_to_analyze):
            if file_analysis.extracted_logic and file_analysis.extracted_logic.strip():
                logic = file_analysis.extracted_logic[:200]
                summaries.append(
                    f"{i+1}. {os.path.basename(file_analysis.path)}:\n{logic}\n"
                )
                
                # HER DOSYA İÇİN KURAL OLUŞTUR (source_file ile birlikte!)
                rules.append(
                    BusinessRule(
                        id=f"BR-{i+1:03d}",
                        description=file_analysis.extracted_logic[:300],
                        source_file=file_analysis.path  # ← TAM DOSYA YOLU!
                    )
                )
                print(f"[AnalystAgent]   📄 {os.path.basename(file_analysis.path)} kaydedildi.")
        
        if not summaries:
            print("[AnalystAgent] Analiz edilecek dosya bulunamadı.")
            return rules
        
        # Tüm özetleri birleştir (çok uzunsa sınırla)
        combined = "\n".join(summaries)
        if len(combined) > 4000:
            combined = combined[:4000] + "\n... (devamı kesildi)"
        
        prompt = (
            f"{combined}\n\n"
            "Bu kodlardaki iş kurallarını (business rules) madde madde yaz.\n"
            "Kural yoksa 'YOK' yaz."
        )
        
        try:
            print("[AnalystAgent] LLM'den iş kuralları çıkarılıyor...")
            result = self.mcp.chat(prompt, system=SYSTEM_PROMPT)
            print(f"[AnalystAgent] Yanıt: {result[:100]}...")
            
            # LLM'den gelen kuralları da ekle (varsa)
            if result.strip().upper() != "YOK":
                lines = result.split('\n')
                rule_count = len(rules)  # Mevcut kural sayısından devam et
                for line in lines:
                    line = line.strip()
                    if line and len(line) > 10 and not line.startswith('YOK'):
                        desc = re.sub(r'^[-*\d]+\.\s*', '', line)
                        if desc:
                            rule_count += 1
                            # Kaynak dosyayı bulmaya çalış
                            source = "legacy_project"
                            for existing_rule in rules:
                                if existing_rule.description[:50] in desc or desc[:50] in existing_rule.description:
                                    source = existing_rule.source_file
                                    break
                            
                            rules.append(
                                BusinessRule(
                                    id=f"BR-{rule_count:03d}",
                                    description=desc[:300],
                                    source_file=source,
                                )
                            )
                print(f"[AnalystAgent] Toplam {len(rules)} kural çıkarıldı.")
                        
        except Exception as exc:
            print(f"[AnalystAgent] LLM hatası: {exc}")
        
        return rules

    def build_strategy(self, project_analysis: ProjectAnalysis, business_rules: List[BusinessRule]) -> str:
        if not business_rules:
            return "İş kuralı bulunamadı."
        
        rules_txt = "\n".join(f"- {r.description}" for r in business_rules[:5])
        prompt = (
            f"Happy Path:\n{project_analysis.happy_path_summary[:300]}\n\n"
            f"Kurallar:\n{rules_txt}\n\n"
            "Strateji öner (3 madde):"
        )
        try:
            return self.mcp.chat(prompt, system=SYSTEM_PROMPT)
        except Exception as exc:
            return f"[LLM hatası: {exc}]"

    def feed_know_how(self, business_rules: List[BusinessRule]) -> List[str]:
        return [f"{r.description} (kaynak: {os.path.basename(r.source_file)})" for r in business_rules[:5]]

    def run(self, project_analysis: ProjectAnalysis) -> BusinessAnalysis:
        print("[AnalystAgent] İş kuralları çıkarılıyor...")
        rules = self.extract_business_rules(project_analysis)

        print("[AnalystAgent] Strateji notu üretiliyor...")
        strategy = self.build_strategy(project_analysis, rules)

        know_how = self.feed_know_how(rules)

        self.remember("last_strategy", strategy)
        self.remember("rule_count", len(rules))

        print(f"[AnalystAgent] Tamamlandı! {len(rules)} kural.")
        
        return BusinessAnalysis(
            business_rules=rules,
            strategy_notes=strategy,
            know_how=know_how,
            memory=self.memory,
        )