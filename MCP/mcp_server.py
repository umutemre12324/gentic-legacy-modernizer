from __future__ import annotations

import socket
import threading
from typing import Optional

from llm.ollama_client import OllamaClient
from MCP.mcp_protokol import MCPProtocol, MCPMessage, MCPContext, MCPRole, MCPMessageType


class MCPServer:
    def __init__(self, llm: OllamaClient, host: str = "localhost", port: int = 11435, max_clients: int = 10):
        self.llm = llm
        self.host = host
        self.port = port
        self.max_clients = max_clients
        self.server_socket: Optional[socket.socket] = None
        self.is_running = False
        print(f"✅ MCP Server başlatıldı: {host}:{port}")
    
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(self.max_clients)
        self.is_running = True
        print(f"\n🌐 MCP Server çalışıyor: {self.host}:{self.port}\n")
        
        try:
            while self.is_running:
                client_socket, address = self.server_socket.accept()
                threading.Thread(target=self._handle_client, args=(client_socket, address), daemon=True).start()
        except KeyboardInterrupt:
            print("\n🛑 MCP Server durduruluyor...")
        finally:
            self.stop()
    
    def _handle_client(self, client_socket: socket.socket, address: tuple):
        try:
            while True:
                
                data = client_socket.recv(65536).decode('utf-8')  
                if not data:
                    break
                
                try:
                    message = MCPMessage.from_json(data)
                except Exception as e:
                    error_msg = MCPProtocol.create_error("unknown", f"Geçersiz MCP mesajı: {e}")
                    client_socket.send(error_msg.to_json().encode('utf-8'))
                    continue
                
                response = self._process_message(message)
                client_socket.send(response.to_json().encode('utf-8'))
        except Exception as e:
            print(f"❌ MCP hatası: {e}")
        finally:
            client_socket.close()
    
    def _process_message(self, message: MCPMessage) -> MCPMessage:
        if message.type == MCPMessageType.HEARTBEAT:
            return MCPProtocol.create_response(message.id, "pong", metadata={"status": "alive"})
        
        if message.type == MCPMessageType.REQUEST:
            try:
                context = MCPContext(**message.context) if message.context else None
                if context and context.system_prompt:
                    response_content = self.llm.generate(
                        prompt=message.content,
                        system=context.system_prompt,
                        temperature=context.temperature
                    )
                else:
                    response_content = self.llm.generate(prompt=message.content, temperature=0.3)
                return MCPProtocol.create_response(message.id, response_content)
            except Exception as e:
                return MCPProtocol.create_error(message.id, f"LLM hatası: {e}")
        
        return MCPProtocol.create_error(message.id, f"Bilinmeyen mesaj tipi: {message.type}")
    
    def stop(self):
        self.is_running = False
        if self.server_socket:
            self.server_socket.close()
            self.server_socket = None