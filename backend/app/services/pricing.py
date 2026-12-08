"""Verified model pricing registry. Unknown prices are reported as unavailable."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class ModelPrice:
    input_per_million_usd: float | None
    output_per_million_usd: float | None
    as_of: date
    note: str = ""


# Prices recorded from public provider pages / local-zero policy. Do not invent rates.
PRICING: dict[tuple[str, str], ModelPrice] = {
    ("ollama", "*"): ModelPrice(0.0, 0.0, date(2026, 12, 8), "Local inference: zero external API charge"),
    ("mock", "*"): ModelPrice(0.0, 0.0, date(2026, 12, 8), "Deterministic offline mock"),
    # xAI public API pricing changes; leave None until verified in account billing docs.
    ("grok", "*"): ModelPrice(None, None, date(2026, 12, 8), "Verify live xAI pricing before estimating"),
    ("openai_compat", "*"): ModelPrice(None, None, date(2026, 12, 8), "Endpoint-specific pricing unknown"),
}


def lookup_price(provider: str, model: str) -> ModelPrice:
    key = (provider.lower(), model.lower())
    if key in PRICING:
        return PRICING[key]
    wildcard = (provider.lower(), "*")
    if wildcard in PRICING:
        return PRICING[wildcard]
    return ModelPrice(None, None, date(2026, 12, 8), "Cost unavailable")


def estimate_cost_usd(
    provider: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
) -> tuple[float | None, str]:
    price = lookup_price(provider, model)
    if price.input_per_million_usd is None or price.output_per_million_usd is None:
        return None, "Cost unavailable"
    cost = (input_tokens / 1_000_000) * price.input_per_million_usd + (
        output_tokens / 1_000_000
    ) * price.output_per_million_usd
    return round(cost, 6), price.note or "estimated_from_registry"
