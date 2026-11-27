"""Small opt-in HTTP adapter for Gemini or Claude; never used by core logic."""

import json
import os
from urllib.request import Request, urlopen

from config import settings


def generate(prompt: str, *, timeout: float = 10.0) -> str:
    provider = settings.llm_provider
    if provider == "none":
        raise RuntimeError("LLM provider is disabled")
    if provider == "gemini":
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is required for the Gemini adapter")
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-1.5-flash:generateContent?key={key}"
        )
        gemini_payload: dict[str, object] = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        request = Request(
            url,
            data=json.dumps(gemini_payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read())
        return str(result["candidates"][0]["content"]["parts"][0]["text"])
    if provider == "claude":
        key = os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY is required for the Claude adapter")
        claude_payload: dict[str, object] = {
            "model": "claude-3-5-haiku-latest",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
        }
        request = Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(claude_payload).encode(),
            headers={
                "Content-Type": "application/json",
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read())
        return str(result["content"][0]["text"])
    raise ValueError(f"Unsupported LLM provider: {provider}")
