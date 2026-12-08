"""Configurable LLM provider abstraction with deterministic mock."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx

from app.core.config import Settings, get_settings


@dataclass
class LLMResult:
    content: str
    provider: str
    model: str
    estimated_tokens: int
    estimated_cost_usd: float
    raw: dict[str, Any] | None = None


class LLMProvider(ABC):
    name: str

    @abstractmethod
    async def complete(self, prompt: str, system: str = "", model: str | None = None) -> LLMResult:
        raise NotImplementedError


class MockProvider(LLMProvider):
    name = "mock"

    async def complete(self, prompt: str, system: str = "", model: str | None = None) -> LLMResult:
        summary = (
            "Deterministic mock response for offline tests. "
            f"Prompt received ({len(prompt)} chars). "
            "Cite only approved enterprise sources; no hidden chain-of-thought."
        )
        return LLMResult(
            content=summary,
            provider=self.name,
            model=model or "mock-deterministic",
            estimated_tokens=max(32, len(prompt) // 4),
            estimated_cost_usd=0.0,
            raw={"system_len": len(system)},
        )


class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, name: str, api_key: str, base_url: str, default_model: str):
        self.name = name
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    async def complete(self, prompt: str, system: str = "", model: str | None = None) -> LLMResult:
        if not self.api_key or not self.base_url:
            raise RuntimeError(f"{self.name} provider is not configured")

        selected = model or self.default_model
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {
            "model": selected,
            "messages": messages,
            "temperature": 0.2,
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        tokens = int(usage.get("total_tokens", len(content) // 4))
        return LLMResult(
            content=content,
            provider=self.name,
            model=selected,
            estimated_tokens=tokens,
            estimated_cost_usd=round(tokens * 0.000002, 6),
            raw={"id": data.get("id")},
        )


class OllamaProvider(LLMProvider):
    name = "ollama"

    def __init__(self, base_url: str, default_model: str):
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    async def complete(self, prompt: str, system: str = "", model: str | None = None) -> LLMResult:
        selected = model or self.default_model
        payload = {
            "model": selected,
            "prompt": f"{system}\n\n{prompt}" if system else prompt,
            "stream": False,
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            data = response.json()
        content = data.get("response", "")
        return LLMResult(
            content=content,
            provider=self.name,
            model=selected,
            estimated_tokens=max(32, len(content) // 4),
            estimated_cost_usd=0.0,
            raw={"done": data.get("done")},
        )


def get_llm_provider(settings: Settings | None = None, override: str | None = None) -> LLMProvider:
    cfg = settings or get_settings()
    provider = (override or cfg.llm_provider).lower()

    if provider == "mock":
        return MockProvider()
    if provider in {"grok", "xai"}:
        return OpenAICompatibleProvider(
            name="grok",
            api_key=cfg.grok_api_key,
            base_url=cfg.grok_base_url,
            default_model=cfg.grok_model,
        )
    if provider in {"openai", "openai_compat", "openai-compatible"}:
        return OpenAICompatibleProvider(
            name="openai_compat",
            api_key=cfg.openai_compat_api_key,
            base_url=cfg.openai_compat_base_url,
            default_model=cfg.openai_compat_model,
        )
    if provider == "ollama":
        return OllamaProvider(cfg.ollama_base_url, cfg.ollama_model)
    raise ValueError(f"Unsupported LLM provider: {provider}")
