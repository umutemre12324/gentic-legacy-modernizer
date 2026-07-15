"""
OllamaClient
------------
Yerel (on-prem) çalışan Ollama sunucusuna HTTP üzerinden bağlanan basit
bir istemci. Mimarideki "Large Language Model" kutusunun karşılığıdır.

Varsayılan model: qwen2.5:1.5b
Varsayılan host : http://localhost:11434  (Ollama'nın standart portu)

Kullanmadan önce Ollama kurulu ve modelin çekilmiş olması gerekir:
    ollama pull qwen2.5:1.5b
    ollama serve   (genelde otomatik arka planda çalışır)
"""

from __future__ import annotations

import json
import time
from typing import List, Dict, Optional

import requests


class OllamaClient:
    def __init__(
        self,
        model: str = "qwen2.5:1.5b",
        host: str = "http://localhost:11434",
        timeout: int = 300,
        temperature: float = 0.3,
        max_retries: int = 2,
    ):
        self.model = model
        self.host = host.rstrip("/")
        self.timeout = timeout
        self.temperature = temperature
        self.max_retries = max_retries

    # ------------------------------------------------------------------ #
    # Düşük seviye çağrılar
    # ------------------------------------------------------------------ #
    def is_available(self) -> bool:
        """Ollama servisi ayakta mı ve model yüklü mü kontrol eder."""
        try:
            resp = requests.get(f"{self.host}/api/tags", timeout=5)
            resp.raise_for_status()
            tags = [m.get("name", "") for m in resp.json().get("models", [])]
            return any(self.model.split(":")[0] in t for t in tags)
        except Exception:
            return False

    def chat(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        json_mode: bool = False,
    ) -> str:
        """
        messages: [{"role": "user"/"assistant", "content": "..."}]
        Ollama /api/chat endpoint'ini kullanır (stream=False).
        """
        payload_messages = []
        if system:
            payload_messages.append({"role": "system", "content": system})
        payload_messages.extend(messages)

        payload = {
            "model": self.model,
            "messages": payload_messages,
            "stream": False,
            "options": {
                "temperature": self.temperature if temperature is None else temperature
            },
        }
        if json_mode:
            payload["format"] = "json"

        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                resp = requests.post(
                    f"{self.host}/api/chat",
                    data=json.dumps(payload),
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout,
                )
                resp.raise_for_status()
                data = resp.json()
                return data.get("message", {}).get("content", "").strip()
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                time.sleep(1.5 * (attempt + 1))

        raise RuntimeError(
            f"Ollama isteği başarısız oldu (model={self.model}, host={self.host}): {last_error}\n"
            "Ollama servisinin çalıştığından ve modelin 'ollama pull "
            f"{self.model}' ile indirildiğinden emin olun."
        )

    def generate(self, prompt: str, system: Optional[str] = None,
                 temperature: Optional[float] = None, json_mode: bool = False) -> str:
        """Tek turluk (system + user) basit üretim yardımcı fonksiyonu."""
        return self.chat(
            messages=[{"role": "user", "content": prompt}],
            system=system,
            temperature=temperature,
            json_mode=json_mode,
        )