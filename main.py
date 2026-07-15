import sys
import threading
import time
import signal

from llm.ollama_client import OllamaClient
from MCP.mcp_server import MCPServer
from orchestrator.orchestrator import Orchestrator


class System:
    """Tüm sistemi yönetir"""
    
    def __init__(self):
        self.mcp_server = None
        self.orchestrator = None
        self.is_running = True
        
        # Sinyal yakalama
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        print("\n🛑 Sistem kapatılıyor...")
        self.is_running = False
        self.stop()
        sys.exit(0)
    
    def start(self):
        """Sistemi başlat"""
        print("="*60)
        print("🔧 LEGACY PROJE DÖNÜŞÜM SİSTEMİ")
        print("="*60)
        print()
        
        # 1. LLM Client oluştur
        print("🔍 LLM servisi kontrol ediliyor...")
        llm = OllamaClient(
            model="qwen2.5-coder:7b",
            host="http://localhost:11434",
            timeout=300,
            temperature=0.3
        )
        
        if not llm.is_available():
            print("❌ Ollama servisi çalışmıyor veya model yüklü değil!")
            print()
            print("Çözmek için:")
            print(f"  1. ollama pull {llm.model}")
            print("  2. ollama serve")
            print()
            print("Not: Ollama kurulu değilse:")
            print("  https://ollama.com/download")
            return
        
        print(f"✅ LLM servisi çalışıyor: {llm.model}")
        print()
        
        # 2. MCP Server başlat (ayrı thread'de)
        print("🚀 MCP Server başlatılıyor...")
        self.mcp_server = MCPServer(
            llm=llm,
            host="localhost",
            port=11435
        )
        
        mcp_thread = threading.Thread(
            target=self.mcp_server.start,
            daemon=True
        )
        mcp_thread.start()
        
        # MCP Server'ın hazır olmasını bekle
        time.sleep(2)
        print("✅ MCP Server çalışıyor: localhost:11435")
        print()
        
        # 3. Orchestrator başlat
        print("🚀 Orchestrator başlatılıyor...")
        self.orchestrator = Orchestrator(
            host="localhost",
            port=5000,
            output_dir="output"
        )
        
        print()
        print("="*60)
        print("📡 TÜM SERVİSLER ÇALIŞIYOR")
        print("="*60)
        print(f"   MCP Server     : localhost:11435")
        print(f"   Orchestrator   : localhost:5000")
        print()
        print("💡 Komutlar: start, status, results, plan, stop, help")
        print("💡 Örnek: python -m client.client start legacy_project")
        print("💡 Ctrl+C durdurur")
        print("="*60)
        print()
        
        # 4. Orchestrator'ı başlat (ana thread'de)
        self.orchestrator.start_server()
    
    def stop(self):
        """Sistemi durdur"""
        if self.orchestrator:
            self.orchestrator.stop_server()
        if self.mcp_server:
            self.mcp_server.stop()
        print("✅ Sistem durduruldu")


def main():
    system = System()
    system.start()


if __name__ == "__main__":
    main()