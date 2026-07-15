"""
MCP Client - Model Context Protocol İstemcisi (Zaman aşımı artırılmış)
"""

from __future__ import annotations

import socket
import json
import time
from typing import Optional

from MCP.mcp_protokol import MCPProtocol, MCPMessage, MCPContext, MCPRole, MCPMessageType


class MCPClient:
    def __init__(self, host: str = "localhost", port: int = 11435, timeout: int = 300):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
        self.session_id: Optional[str] = None
    
    def connect(self) -> bool:
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            return True
        except Exception as e:
            print(f"❌ MCP bağlantı hatası: {e}")
            return False
    
    def disconnect(self):
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
    
    def send_request(
        self,
        content: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_retries: int = 2
    ) -> Optional[str]:
        for attempt in range(max_retries + 1):
            try:
                if not self.socket:
                    if not self.connect():
                        time.sleep(2)
                        continue
                
                context = MCPContext(
                    session_id=self.session_id or "default",
                    model="qwen2.5:1.5b",
                    temperature=temperature,
                    system_prompt=system_prompt
                )
                
                message = MCPProtocol.create_request(
                    role=MCPRole.USER,
                    content=content,
                    context=context
                )
                
                print(f"[MCP] İstek gönderiliyor (timeout: {self.timeout}s)...")
                self.socket.send(message.to_json().encode('utf-8'))
                
                response_data = self.socket.recv(65536).decode('utf-8')
                response = MCPMessage.from_json(response_data)
                
                if response.type == MCPMessageType.ERROR:
                    raise Exception(f"MCP Hatası: {response.content}")
                
                print(f"[MCP] Yanıt alındı ({len(response.content)} karakter)")
                return response.content
                
            except socket.timeout:
                print(f"   ⏰ Zaman aşımı! ({self.timeout}s) - Deneme {attempt+1}/{max_retries+1}")
                self.disconnect()
                time.sleep(3)
                continue
                
            except Exception as e:
                print(f"   ❌ MCP istek hatası: {e}")
                self.disconnect()
                time.sleep(3)
                continue
        
        return "[MCP Hatası: Bağlantı başarısız]"
    
    def chat(self, prompt: str, system: Optional[str] = None) -> str:
        response = self.send_request(prompt, system_prompt=system)
        return response or "[MCP Hatası]"


_mcp_client: Optional[MCPClient] = None


def get_mcp_client() -> MCPClient:
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient(host="localhost", port=11435, timeout=300)
    return _mcp_client