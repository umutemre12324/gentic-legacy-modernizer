#!/usr/bin/env python
"""
TCP/IP Client - Orchestrator ile haberleşmek için
"""

import socket
import json
import sys
import time
from typing import Dict, Any, Optional


class OrchestratorClient:
    """Orchestrator ile TCP/IP üzerinden haberleşen istemci"""
    
    def __init__(self, host: str = "localhost", port: int = 5000, timeout: int = 60):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
    
    def _connect(self) -> bool:
        """Orchestrator'a bağlan"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            return True
        except ConnectionRefusedError:
            print(f"❌ Orchestrator bağlantısı başarısız! Server {self.host}:{self.port} çalışmıyor.")
            return False
        except socket.timeout:
            print(f"⏰ Bağlantı zaman aşımı! {self.host}:{self.port}")
            return False
        except Exception as e:
            print(f"❌ Bağlantı hatası: {e}")
            return False
    
    def _disconnect(self):
        """Bağlantıyı kapat"""
        if self.socket:
            self.socket.close()
            self.socket = None
    
    def send(self, command: str, **kwargs) -> Dict[str, Any]:
        """Komut gönder ve yanıt al"""
        try:
            if not self._connect():
                return {"status": "error", "message": "Bağlantı başarısız"}
            
            request = {"command": command, **kwargs}
            self.socket.send(json.dumps(request).encode('utf-8'))
            
            response_data = self.socket.recv(4096).decode('utf-8')
            response = json.loads(response_data)
            
            self._disconnect()
            return response
            
        except socket.timeout:
            self._disconnect()
            return {"status": "error", "message": "⏰ Zaman aşımı! Orchestrator yanıt vermiyor."}
        except json.JSONDecodeError as e:
            self._disconnect()
            return {"status": "error", "message": f"Geçersiz yanıt: {e}"}
        except Exception as e:
            self._disconnect()
            return {"status": "error", "message": str(e)}
    
    # ------------------------------------------------------------------ #
    # KOMUTLAR
    # ------------------------------------------------------------------ #
    
    def start(self, project_path: str = "legacy_project") -> Dict[str, Any]:
        """Pipeline başlat"""
        return self.send("start", project_path=project_path)
    
    def status(self) -> Dict[str, Any]:
        """Mevcut durumu göster"""
        return self.send("status")
    
    def results(self) -> Dict[str, Any]:
        """Sonuçları göster"""
        return self.send("results")
    
    def plan(self) -> Dict[str, Any]:
        """Pipeline planını göster"""
        return self.send("plan")
    
    def stop(self) -> Dict[str, Any]:
        """Pipeline durdur"""
        return self.send("stop")
    
    def help(self) -> Dict[str, Any]:
        """Yardım"""
        return self.send("help")
    
    def ping(self) -> Dict[str, Any]:
        """Bağlantı testi"""
        return self.send("ping")
    
    # ------------------------------------------------------------------ #
    # INTERAKTİF MOD
    # ------------------------------------------------------------------ #
    
    def interactive(self):
        """Interaktif komut modu"""
        print("="*50)
        print("📡 ORCHESTRATOR INTERAKTİF MOD")
        print("="*50)
        print()
        print("Kullanılabilir komutlar:")
        print("  start [project_path]  - Pipeline başlat")
        print("  status                - Durum kontrol")
        print("  results               - Sonuçları göster")
        print("  plan                  - Planı göster")
        print("  stop                  - Pipeline durdur")
        print("  help                  - Bu mesaj")
        print("  quit / exit           - Çıkış")
        print()
        
        while True:
            try:
                cmd = input(">> ").strip()
                if not cmd:
                    continue
                
                parts = cmd.split()
                command = parts[0].lower()
                args = parts[1:] if len(parts) > 1 else []
                
                if command in ["quit", "exit", "q"]:
                    print("👋 Çıkılıyor...")
                    break
                
                elif command == "start":
                    project = args[0] if args else "legacy_project"
                    result = self.start(project)
                    self._print_response(result)
                
                elif command == "status":
                    result = self.status()
                    self._print_response(result)
                
                elif command == "results":
                    result = self.results()
                    self._print_response(result)
                
                elif command == "plan":
                    result = self.plan()
                    self._print_response(result)
                
                elif command == "stop":
                    result = self.stop()
                    self._print_response(result)
                
                elif command == "help":
                    result = self.help()
                    self._print_response(result)
                
                elif command == "ping":
                    result = self.ping()
                    self._print_response(result)
                
                else:
                    print(f"❌ Bilinmeyen komut: {command}")
                    print("Komutlar: start, status, results, plan, stop, help, ping")
                    
            except KeyboardInterrupt:
                print("\n👋 Çıkılıyor...")
                break
            except Exception as e:
                print(f"❌ Hata: {e}")
    
    def _print_response(self, response: Dict[str, Any]):
        """Yanıtı güzel yazdır"""
        print(json.dumps(response, ensure_ascii=False, indent=2))
        print()


def main():
    """Komut satırı giriş noktası"""
    client = OrchestratorClient()
    
    if len(sys.argv) < 2:
        # Interaktif mod
        client.interactive()
        return
    
    command = sys.argv[1].lower()
    
    if command == "start":
        project = sys.argv[2] if len(sys.argv) > 2 else "legacy_project"
        print(f"🚀 Pipeline başlatılıyor: {project}")
        result = client.start(project)
        client._print_response(result)
        
    elif command == "status":
        result = client.status()
        client._print_response(result)
        
    elif command == "results":
        result = client.results()
        client._print_response(result)
        
    elif command == "plan":
        result = client.plan()
        client._print_response(result)
        
    elif command == "stop":
        result = client.stop()
        client._print_response(result)
        
    elif command == "help":
        result = client.help()
        client._print_response(result)
        
    elif command == "ping":
        result = client.ping()
        client._print_response(result)
        
    elif command in ["interactive", "i"]:
        client.interactive()
        
    else:
        print(f"❌ Bilinmeyen komut: {command}")
        print()
        print("Kullanım: python -m client.client <komut> [parametreler]")
        print()
        print("Komutlar:")
        print("  start [path]  - Pipeline başlat")
        print("  status        - Durum kontrol")
        print("  results       - Sonuçları göster")
        print("  plan          - Planı göster")
        print("  stop          - Pipeline durdur")
        print("  help          - Yardım")
        print("  ping          - Bağlantı testi")
        print("  interactive   - Interaktif mod")


if __name__ == "__main__":
    main()