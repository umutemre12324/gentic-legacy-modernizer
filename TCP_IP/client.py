#!/usr/bin/env python
"""
TCP/IP Client - Orchestrator ile haberleşmek için
"""

import socket
import json
import sys


class OrchestratorClient:
    def __init__(self, host="localhost", port=5000):
        self.host = host
        self.port = port
    
    def send(self, command: str, **kwargs) -> dict:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(60)
            sock.connect((self.host, self.port))
            
            request = {"command": command, **kwargs}
            sock.send(json.dumps(request).encode('utf-8'))
            
            response = sock.recv(4096).decode('utf-8')
            sock.close()
            return json.loads(response)
            
        except ConnectionRefusedError:
            return {"error": "❌ Orchestrator bağlantısı başarısız! Server çalışıyor mu?"}
        except socket.timeout:
            return {"error": "⏰ Zaman aşımı! Orchestrator yanıt vermiyor."}
        except Exception as e:
            return {"error": str(e)}
    
    def start(self, project_path="legacy_project"):
        return self.send("start", project_path=project_path)
    
    def status(self):
        return self.send("status")
    
    def results(self):
        return self.send("results")
    
    def plan(self):
        return self.send("plan")
    
    def stop(self):
        return self.send("stop")
    
    def help(self):
        return self.send("help")


def print_response(response: dict):
    print(json.dumps(response, ensure_ascii=False, indent=2))


def main():
    client = OrchestratorClient()
    
    if len(sys.argv) < 2:
        print("="*50)
        print("📡 ORCHESTRATOR CLIENT")
        print("="*50)
        print()
        print("Kullanım: python -m client.client <komut> [parametreler]")
        print()
        print("Komutlar:")
        print("  start   - Pipeline başlat")
        print("            Örnek: python -m client.client start legacy_project")
        print()
        print("  status  - Mevcut durumu göster")
        print("  results - Sonuçları göster")
        print("  plan    - Pipeline planını göster")
        print("  stop    - Pipeline durdur")
        print("  help    - Bu mesajı göster")
        print()
        return
    
    command = sys.argv[1]
    
    if command == "start":
        project = sys.argv[2] if len(sys.argv) > 2 else "legacy_project"
        print(f"🚀 Pipeline başlatılıyor: {project}")
        result = client.start(project)
        print_response(result)
        
    elif command == "status":
        result = client.status()
        print_response(result)
        
    elif command == "results":
        result = client.results()
        print_response(result)
        
    elif command == "plan":
        result = client.plan()
        print_response(result)
        
    elif command == "stop":
        result = client.stop()
        print_response(result)
        
    elif command == "help":
        result = client.help()
        print_response(result)
        
    else:
        print(f"❌ Bilinmeyen komut: {command}")


if __name__ == "__main__":
    main()