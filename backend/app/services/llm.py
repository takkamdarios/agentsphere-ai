"""Configurable LLM provider abstraction with accurate usage accounting."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

import httpx

from app.core.config import Settings, get_settings
from app.services.pricing import estimate_cost_usd


@dataclass
class LLMResult:
    content: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_tokens: int
    estimated_cost_usd: float | None
    cost_status: str
    usage_estimated: bool
    duration_ms: int = 0
    raw: dict[str, Any] | None = field(default=None)

    def usage_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "model": self.model,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "usage_estimated": self.usage_estimated,
            "estimated_cost_usd": self.estimated_cost_usd,
            "cost_status": self.cost_status,
            "duration_ms": self.duration_ms,
        }


class LLMProvider(ABC):
    name: str

    @abstractmethod
    async def complete(self, prompt: str, system: str = "", model: str | None = None) -> LLMResult:
        raise NotImplementedError


class MockProvider(LLMProvider):
    name = "mock"

    async def complete(self, prompt: str, system: str = "", model: str | None = None) -> LLMResult:
        content = (
            "Deterministic mock response for offline tests. "
            f"Prompt received ({len(prompt)} chars). "
            "Cite only approved enterprise sources; no hidden chain-of-thought."
        )
        # Include incident/app IDs when present so data-sensitivity tests remain deterministic.
        for token in ("INC-", "app-", "RISK-", "utilization"):
            if token.lower() in prompt.lower() or token in prompt:
                content += f" Evidence mentions detected for `{token}`."
                break
        if "INC-" in prompt:
            # Echo incident IDs found in the prompt for deterministic assertions.
            import re

            ids = re.findall(r"INC-\d+", prompt)
            if ids:
                content += " Open incidents referenced: " + ", ".join(sorted(set(ids))) + "."
        if "utilization_pct" in prompt or "license" in prompt.lower():
            import re

            utils = re.findall(r'"utilization_pct":\s*(\d+)', prompt)
            if utils:
                content += " License utilization values: " + ", ".join(utils) + "."
        in_tok = max(8, len(prompt) // 4)
        out_tok = max(8, len(content) // 4)
        cost, status = estimate_cost_usd(self.name, model or "mock-deterministic", in_tok, out_tok)
        return LLMResult(
            content=content,
            provider=self.name,
            model=model or "mock-deterministic",
            input_tokens=in_tok,
            output_tokens=out_tok,
            total_tokens=in_tok + out_tok,
            estimated_tokens=in_tok + out_tok,
            estimated_cost_usd=cost,
            cost_status=status,
            usage_estimated=True,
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
        payload = {"model": selected, "messages": messages, "temperature": 0.2}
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
        if usage:
            in_tok = int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
            out_tok = int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
            total = int(usage.get("total_tokens") or (in_tok + out_tok))
            estimated = False
        else:
            in_tok = max(8, len(prompt) // 4)
            out_tok = max(8, len(content) // 4)
            total = in_tok + out_tok
            estimated = True
        cost, status = estimate_cost_usd(self.name, selected, in_tok, out_tok)
        return LLMResult(
            content=content,
            provider=self.name,
            model=selected,
            input_tokens=in_tok,
            output_tokens=out_tok,
            total_tokens=total,
            estimated_tokens=total,
            estimated_cost_usd=cost,
            cost_status=status,
            usage_estimated=estimated,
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
        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            data = response.json()
        content = data.get("response", "")
        # Ollama reports eval counts when available.
        in_tok = int(data.get("prompt_eval_count") or max(8, len(prompt) // 4))
        out_tok = int(data.get("eval_count") or max(8, len(content) // 4))
        usage_estimated = "prompt_eval_count" not in data or "eval_count" not in data
        cost, status = estimate_cost_usd(self.name, selected, in_tok, out_tok)
        total_duration_ns = int(data.get("total_duration") or 0)
        return LLMResult(
            content=content,
            provider=self.name,
            model=selected,
            input_tokens=in_tok,
            output_tokens=out_tok,
            total_tokens=in_tok + out_tok,
            estimated_tokens=in_tok + out_tok,
            estimated_cost_usd=cost,
            cost_status=status,
            usage_estimated=usage_estimated,
            duration_ms=int(total_duration_ns / 1_000_000) if total_duration_ns else 0,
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
