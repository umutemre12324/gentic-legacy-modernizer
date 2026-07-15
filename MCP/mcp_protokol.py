"""
MCP - Model Context Protocol
LLM ile standartlaştırılmış iletişim protokolü
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional, List
from enum import Enum


class MCPMessageType(Enum):
    """MCP Mesaj Tipleri"""
    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    STREAM = "stream"
    HEARTBEAT = "heartbeat"


class MCPRole(Enum):
    """MCP Rolleri"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass
class MCPMessage:
    """MCP Mesaj Formatı"""
    id: str
    type: MCPMessageType
    role: MCPRole
    content: str
    timestamp: str
    metadata: Dict[str, Any] = None
    context: Dict[str, Any] = None
    
    def to_json(self) -> str:
        data = asdict(self)
        data["type"] = self.type.value
        data["role"] = self.role.value
        return json.dumps(data, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, json_str: str) -> "MCPMessage":
        data = json.loads(json_str)
        data["type"] = MCPMessageType(data["type"])
        data["role"] = MCPRole(data["role"])
        return cls(**data)


@dataclass
class MCPContext:
    """MCP Bağlam Bilgisi"""
    session_id: str
    model: str
    temperature: float = 0.3
    max_tokens: int = 4096
    tools: List[str] = None
    system_prompt: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


class MCPProtocol:
    """MCP Protokol İşlemleri"""
    
    @staticmethod
    def create_request(
        role: MCPRole,
        content: str,
        context: MCPContext,
        metadata: Dict = None
    ) -> MCPMessage:
        import uuid
        from datetime import datetime
        
        return MCPMessage(
            id=str(uuid.uuid4()),
            type=MCPMessageType.REQUEST,
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {},
            context=context.to_dict()
        )
    
    @staticmethod
    def create_response(
        request_id: str,
        content: str,
        role: MCPRole = MCPRole.ASSISTANT,
        metadata: Dict = None
    ) -> MCPMessage:
        from datetime import datetime
        
        return MCPMessage(
            id=request_id,
            type=MCPMessageType.RESPONSE,
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {}
        )
    
    @staticmethod
    def create_error(
        request_id: str,
        error_message: str,
        metadata: Dict = None
    ) -> MCPMessage:
        from datetime import datetime
        
        return MCPMessage(
            id=request_id,
            type=MCPMessageType.ERROR,
            role=MCPRole.SYSTEM,
            content=error_message,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {}
        )