"""Live Ollama provider smoke test (skips if runtime unavailable)."""

import httpx
import pytest

from app.services.llm import OllamaProvider


@pytest.mark.asyncio
async def test_ollama_non_mock_completion():
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get("http://127.0.0.1:11434/api/tags")
            response.raise_for_status()
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Ollama unavailable: {exc}")

    provider = OllamaProvider("http://127.0.0.1:11434", "llama3.2:latest")
    result = await provider.complete(
        "Reply with exactly the text AGENTSPHERE_OLLAMA_OK and nothing else.",
        system="You are a concise test assistant.",
    )
    assert result.provider == "ollama"
    assert result.model == "llama3.2:latest"
    assert "AGENTSPHERE_OLLAMA_OK" in result.content.replace(" ", "").upper() or "OLLAMA" in result.content.upper()
    assert result.total_tokens > 0
    assert result.cost_status in {"Local inference: zero external API charge", "estimated_from_registry"}
    # Persist evidence for objective tracking (local file outside Git concerns is fine in docs/testing).
    from pathlib import Path

    evidence = Path(__file__).resolve().parents[2] / "docs" / "testing" / "ollama-evidence.md"
    evidence.write_text(
        (
            "# Ollama evidence\n\n"
            f"- provider: {result.provider}\n"
            f"- model: {result.model}\n"
            f"- input_tokens: {result.input_tokens}\n"
            f"- output_tokens: {result.output_tokens}\n"
            f"- usage_estimated: {result.usage_estimated}\n"
            f"- cost_usd: {result.estimated_cost_usd}\n"
            f"- cost_status: {result.cost_status}\n"
            f"- duration_ms: {result.duration_ms}\n"
            f"- response_excerpt: {result.content[:240]!r}\n"
        ),
        encoding="utf-8",
    )
