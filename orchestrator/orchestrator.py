from __future__ import annotations

import json
import socket
import threading
import os
import re
from typing import Dict, Any, Optional, List
from datetime import datetime

from MCP.mcp_client import get_mcp_client, MCPClient

from models.project_analysis import ProjectAnalysis
from models.business_analysis import BusinessAnalysis

# Tüm ajanlar
from Agent.archaeology.archaeology_agent import ArchaeologyAgent
from Agent.analyst.analyst_agent import AnalystAgent
from Agent.developer.developer_agent import DeveloperAgent
from Agent.standart.standart_agent import StandardsAgent
from Agent.documentation.documentation_agent import DocumentationAgent


class Orchestrator:
    """
    Orchestrator - TCP/IP + MCP Client
    - Tüm ajanları koordine eder
    - Kararları MCP üzerinden LLM'den alır
    - TCP/IP ile dışarıdan komut alır
    """
    
    def __init__(
        self,
        mcp_client: Optional[MCPClient] = None,
        host: str = "localhost",
        port: int = 5000,
        output_dir: str = "output"
    ):
        # MCP Client (LLM erişimi)
        self.mcp = mcp_client or get_mcp_client()
        if not self.mcp.socket:
            self.mcp.connect()
        
        # TCP/IP ayarları
        self.host = host
        self.port = port
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Alt ajanları oluştur (MCP üzerinden LLM kullanacaklar)
        self.standards = StandardsAgent()
        self.archaeology = ArchaeologyAgent(self.mcp)
        self.analyst = AnalystAgent(self.mcp)
        self.developer = DeveloperAgent(self.mcp, self.standards)
        self.documentation = DocumentationAgent(self.mcp)
        
        # Çalışma durumu
        self.is_running = False
        self.status = "idle"
        self.current_step = ""
        self.progress = 0
        self.results: Dict[str, Any] = {}
        self.start_time = None
        self.end_time = None
        self.pipeline_plan: List[str] = []
        self.current_plan_index = 0
        
        # TCP/IP socket
        self.server_socket: Optional[socket.socket] = None
        
        print("✅ Orchestrator başlatıldı")
        print(f"   - Host: {host}:{port}")
        print(f"   - Output: {output_dir}")
        print(f"   - MCP: {self.mcp.host}:{self.mcp.port}")
    
    # ------------------------------------------------------------------ #
    # KARAR MEKANİZMASI (LLM ile MCP üzerinden)
    # ------------------------------------------------------------------ #
    
    def _decide_with_llm(self, prompt: str, system: str = "") -> str:
        """MCP üzerinden LLM'den karar al"""
        return self.mcp.chat(prompt, system=system)
    
    def _plan_pipeline(self, project_path: str) -> List[str]:
        """LLM ile pipeline planı oluştur"""
        system_prompt = (
            "Sen bir yazılım dönüşüm orchestrator'usun. "
            "Legacy projeyi dönüştürmek için ajanları sıralamalısın. "
            "Sadece ajan isimlerini virgülle ayırarak ver."
        )
        
        prompt = (
            f"Legacy proje: {project_path}\n\n"
            f"Mevcut ajanlar:\n"
            f"1. archaeology - kod analizi\n"
            f"2. analyst - iş kuralları\n"
            f"3. developer - kod üretimi\n"
            f"4. documentation - dokümantasyon\n\n"
            f"Bu ajanları hangi sırayla çalıştırmalıyım?\n"
            f"Cevap: sadece virgülle ayrılmış sayılar"
        )
        
        try:
            response = self._decide_with_llm(prompt, system=system_prompt)
            numbers = [int(x.strip()) for x in response.split(",") if x.strip().isdigit()]
            phase_map = {
                1: "archaeology",
                2: "analyst",
                3: "developer",
                4: "documentation"
            }
            plan = [phase_map.get(n) for n in numbers if n in phase_map]
            return plan if plan else ["archaeology", "analyst", "developer", "documentation"]
        except:
            return ["archaeology", "analyst", "developer", "documentation"]
    
    # ------------------------------------------------------------------ #
    # ANA PIPELINE
    # ------------------------------------------------------------------ #
    
    def run_pipeline(self, project_path: str) -> Dict[str, Any]:
        """Tüm ajanları SIRASIYLA çalıştırır."""
        self.is_running = True
        self.start_time = datetime.now().isoformat()
        self.results = {}
        
        print("\n" + "="*60)
        print("🚀 ORCHESTRATOR PIPELINE BAŞLIYOR")
        print("="*60)
        print(f"📁 Proje: {project_path}")
        print(f"🕐 Başlangıç: {self.start_time}")
        print(f"🧠 MCP: {self.mcp.host}:{self.mcp.port}")
        print("="*60 + "\n")
        
        try:
            # 1. Pipeline planı oluştur
            print("📋 Pipeline planlanıyor...")
            self.pipeline_plan = self._plan_pipeline(project_path)
            print(f"   Plan: {' → '.join(self.pipeline_plan)}\n")
            
            total_steps = len(self.pipeline_plan)
            
            for idx, phase in enumerate(self.pipeline_plan):
                if not self.is_running:
                    print("⏹️ Pipeline durduruldu.")
                    break
                
                progress = int(((idx) / total_steps) * 100)
                self._run_phase(phase, project_path, progress)
            
            # Tamamlama
            if self.is_running and self.status != "error":
                self.end_time = datetime.now().isoformat()
                self._update_status("completed", "Pipeline tamamlandı", 100)
                
                print("="*60)
                print("🎉 PIPELINE BAŞARIYLA TAMAMLANDI!")
                print("="*60)
                self._print_summary()
                print("="*60 + "\n")
            
        except Exception as e:
            self.status = "error"
            self.results["error"] = str(e)
            self.end_time = datetime.now().isoformat()
            print(f"\n❌ HATA: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.is_running = False
            self._save_state()
        
        return self.results
    
    def _run_phase(self, phase: str, project_path: str, progress: int):
        """Belirli bir aşamayı çalıştır"""
        self.current_step = phase
        self.progress = progress
        
        if phase == "archaeology":
            self._update_status("running", "Archaeology Agent", progress)
            print("[1/4] 📖 Archaeology Agent çalışıyor...")
            project_analysis = self.archaeology.run(project_path)
            self.results["project_analysis"] = project_analysis
            print(f"      ✅ {len(project_analysis.files)} dosya analiz edildi\n")
            
        elif phase == "analyst":
            self._update_status("running", "Analyst Agent", progress)
            print("[2/4] 🧠 Analyst Agent çalışıyor...")
            if "project_analysis" in self.results:
                business_analysis = self.analyst.run(self.results["project_analysis"])
                self.results["business_analysis"] = business_analysis
                print(f"      ✅ {len(business_analysis.business_rules)} iş kuralı çıkarıldı\n")
            else:
                raise Exception("Archaeology sonucu bulunamadı!")
                
        elif phase == "developer":
            self._update_status("running", "Developer Agent", progress)
            print("[3/4] 👨‍💻 Developer Agent çalışıyor...")
            if "business_analysis" in self.results:
                project_analysis = self.results.get("project_analysis")
                module_names = self._extract_module_names(project_analysis)
                
                # DOSYA YOLLARINI TOPLA!
                source_files = {}
                if project_analysis and hasattr(project_analysis, 'files'):
                    for f in project_analysis.files:
                        # Atlanacak dosyalar
                        skip_patterns = ["pom.xml", "application.properties", "application.yml", "test", "target"]
                        if any(p in f.path.lower() for p in skip_patterns):
                            continue
                        
                        # Sadece kod dosyaları
                        if f.language in ["java", "python", "javascript", "typescript", "go", "rust", "cpp", "csharp"]:
                            base = os.path.splitext(os.path.basename(f.path))[0]
                            base = re.sub(r'[^a-zA-Z0-9_]', '_', base)
                            if base and len(base) > 2:
                                source_files[base] = f.path  # ← TAM DOSYA YOLU!
                
                # source_files'i gönder!
                generated_files = self.developer.run(
                    self.results["business_analysis"],
                    module_names,
                    source_files  # ← YENİ!
                )
                self.results["generated_files"] = generated_files
                print(f"      ✅ {len(generated_files)} dosya üretildi\n")
            else:
                raise Exception("Business Analysis bulunamadı!")
                
        elif phase == "documentation":
            self._update_status("running", "Documentation Agent", progress)
            print("[4/4] 📝 Documentation Agent çalışıyor...")
            if "project_analysis" in self.results and "business_analysis" in self.results:
                module_names = self._extract_module_names(
                    self.results.get("project_analysis")
                )
                doc_paths = self.documentation.run(
                    self.results["project_analysis"],
                    self.results["business_analysis"],
                    module_names
                )
                self.results["document_paths"] = doc_paths
                print(f"      ✅ {len(doc_paths)} doküman oluşturuldu\n")
            else:
                raise Exception("Analiz sonuçları bulunamadı!")
    
    # ------------------------------------------------------------------ #
    # YARDIMCI FONKSİYONLAR
    # ------------------------------------------------------------------ #
    
    def _update_status(self, status: str, step: str = "", progress: int = 0):
        self.status = status
        self.current_step = step
        self.progress = progress
        print(f"[Orchestrator] {status} - {step} ({progress}%)")
        self._save_state()
    
    def _save_state(self):
        state = {
            "status": self.status,
            "current_step": self.current_step,
            "progress": self.progress,
            "is_running": self.is_running,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "plan": self.pipeline_plan,
            "results": {
                "files_analyzed": len(self.results.get("project_analysis", {}).files) if self.results.get("project_analysis") else 0,
                "rules_found": len(self.results.get("business_analysis", {}).business_rules) if self.results.get("business_analysis") else 0,
                "files_generated": len(self.results.get("generated_files", [])),
                "documents_created": len(self.results.get("document_paths", []))
            }
        }
        
        state_path = os.path.join(self.output_dir, "orchestrator_state.json")
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    
    def _print_summary(self):
        """Özet yazdır"""
        summary = {
            "files_analyzed": len(self.results.get("project_analysis", {}).files) if self.results.get("project_analysis") else 0,
            "rules_found": len(self.results.get("business_analysis", {}).business_rules) if self.results.get("business_analysis") else 0,
            "files_generated": len(self.results.get("generated_files", [])),
            "documents_created": len(self.results.get("document_paths", []))
        }
        
        print(f"📊 Özet:")
        print(f"   - Analiz edilen dosya: {summary['files_analyzed']}")
        print(f"   - Çıkarılan iş kuralı: {summary['rules_found']}")
        print(f"   - Üretilen kod dosyası: {summary['files_generated']}")
        print(f"   - Oluşturulan doküman: {summary['documents_created']}")
        print(f"🕐 Bitiş: {self.end_time}")
    
    def _extract_module_names(self, project_analysis: ProjectAnalysis) -> List[str]:
        """
        Analizden modül isimlerini çıkar.
        SADECE KAYNAK KOD DOSYALARINI AL (pom.xml, properties atla)
        """
        names = []
        seen = set()
        
        if project_analysis and hasattr(project_analysis, 'files'):
            for f in project_analysis.files:
                # Atlanacak dosyalar
                skip_patterns = ["pom.xml", "application.properties", "application.yml", "test", "target"]
                if any(p in f.path.lower() for p in skip_patterns):
                    continue
                
                # Sadece kod dosyaları
                if f.language in ["java", "python", "javascript", "typescript", "go", "rust", "cpp", "csharp"]:
                    base = os.path.splitext(os.path.basename(f.path))[0]
                    base = re.sub(r'[^a-zA-Z0-9_]', '_', base)
                    if base and base not in seen and len(base) > 2:
                        seen.add(base)
                        names.append(base)
        
        return names if names else ["core"]
    
    # ------------------------------------------------------------------ #
    # TCP/IP SERVER
    # ------------------------------------------------------------------ #
    
    def start_server(self):
        """TCP/IP server'ı başlat"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        
        print(f"\n🌐 TCP/IP Server başlatıldı")
        print(f"   Host: {self.host}:{self.port}")
        print(f"   Komutlar: start, status, results, stop, plan, help")
        print(f"   Örnek: python -m client.client start legacy_project")
        print("\n📡 Bekleniyor... (Ctrl+C durdurur)\n")
        
        try:
            while True:
                client_socket, address = self.server_socket.accept()
                print(f"📥 Bağlantı alındı: {address}")
                
                threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, address),
                    daemon=True
                ).start()
                
        except KeyboardInterrupt:
            print("\n🛑 Server durduruluyor...")
        except Exception as e:
            print(f"❌ Server hatası: {e}")
        finally:
            self.stop_server()
    
    def _handle_client(self, client_socket: socket.socket, address: tuple):
        try:
            data = client_socket.recv(4096).decode('utf-8').strip()
            if not data:
                return
            
            print(f"   📨 Komut: {data[:100]}...")
            
            try:
                request = json.loads(data)
                command = request.get("command", "").lower()
            except json.JSONDecodeError:
                command = data.lower().strip()
                request = {}
            
            response = self._process_command(command, request)
            
            client_socket.send(
                json.dumps(response, ensure_ascii=False, indent=2).encode('utf-8')
            )
            print(f"   ✅ Yanıt gönderildi")
            
        except Exception as e:
            error_response = {"error": str(e)}
            client_socket.send(
                json.dumps(error_response, ensure_ascii=False).encode('utf-8')
            )
            print(f"   ❌ Hata: {e}")
        finally:
            client_socket.close()
    
    def _process_command(self, command: str, request: dict) -> dict:
        """Komutları işle"""
        
        if command == "help":
            return {
                "commands": {
                    "start": "Pipeline başlat. Parametre: project_path",
                    "status": "Mevcut durumu göster",
                    "results": "Sonuçları göster",
                    "plan": "Pipeline planını göster",
                    "stop": "Pipeline durdur",
                    "help": "Bu mesajı göster"
                },
                "example": {
                    "command": "start",
                    "project_path": "legacy_project"
                }
            }
        
        elif command == "start":
            if self.is_running:
                return {
                    "status": "error",
                    "message": "Pipeline zaten çalışıyor",
                    "current_step": self.current_step,
                    "progress": self.progress
                }
            
            project_path = request.get("project_path", "legacy_project")
            
            threading.Thread(
                target=self.run_pipeline,
                args=(project_path,),
                daemon=True
            ).start()
            
            return {
                "status": "started",
                "message": "Pipeline başlatıldı",
                "project_path": project_path,
                "mcp": f"{self.mcp.host}:{self.mcp.port}"
            }
        
        elif command == "status":
            return {
                "status": self.status,
                "is_running": self.is_running,
                "current_step": self.current_step,
                "progress": self.progress,
                "plan": self.pipeline_plan,
                "start_time": self.start_time,
                "end_time": self.end_time
            }
        
        elif command == "plan":
            return {
                "plan": self.pipeline_plan or "Henüz plan oluşturulmamış",
                "status": self.status
            }
        
        elif command == "results":
            if not self.results:
                return {
                    "status": "idle",
                    "message": "Henüz sonuç yok. Pipeline başlatılmamış."
                }
            
            return {
                "status": self.status,
                "summary": {
                    "files_analyzed": len(self.results.get("project_analysis", {}).files) if self.results.get("project_analysis") else 0,
                    "rules_found": len(self.results.get("business_analysis", {}).business_rules) if self.results.get("business_analysis") else 0,
                    "files_generated": len(self.results.get("generated_files", [])),
                    "documents_created": len(self.results.get("document_paths", []))
                },
                "generated_files": self.results.get("generated_files", []),
                "document_paths": self.results.get("document_paths", []),
                "error": self.results.get("error", None)
            }
        
        elif command == "stop":
            if self.is_running:
                self.is_running = False
                self.status = "stopped"
                self._save_state()
                return {
                    "status": "stopped",
                    "message": "Pipeline durduruldu"
                }
            else:
                return {
                    "status": "idle",
                    "message": "Pipeline zaten çalışmıyor"
                }
        
        else:
            return {
                "status": "error",
                "message": f"Bilinmeyen komut: '{command}'",
                "available_commands": ["start", "status", "results", "plan", "stop", "help"]
            }
    
    def stop_server(self):
        if self.server_socket:
            self.server_socket.close()
            self.server_socket = None
        print("✅ Server durduruldu")