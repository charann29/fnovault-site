"""
Unified LLM wrapper — Gemini-only.

Replaces direct anthropic.Anthropic() usage across all agents. Centralizes:
  - API key loading
  - Model selection (flash vs pro)
  - JSON mode + code-fence stripping
  - Cost tracking (Gemini free tier; logged as $0 for budget tracking)
  - Retry logic

Free tier (as of 2025):
  - gemini-1.5-flash: 15 req/min, 1,500 req/day, free
  - gemini-1.5-pro:   2 req/min,  50 req/day,   free
  - gemini-2.0-flash-exp: 10 req/min, 1,500 req/day, free

Usage:
    from agents.llm import gemini_complete
    text = gemini_complete("hello", model="flash")
    data = gemini_complete(prompt, model="pro", json_mode=True)  # returns dict/list
"""
from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Optional

from loguru import logger

from scrapers.common import track_spend

# Model aliases — easy to swap when newer versions land
# Upgraded to Gemini 3.1 Pro Preview (best available reasoning model) for high-quality synthesis;
# Flash kept on 3.5 for fast classification / claim extraction.
MODEL_ALIASES = {
    "flash": "gemini-3.5-flash",
    "pro": "gemini-3.1-pro-preview",
    "flash-2": "gemini-3.5-flash",
    "pro-2": "gemini-2.5-pro",   # fallback if 3.1 Pro hits quota
    "flash-legacy": "gemini-2.5-flash",
}

# Gemini free tier — we log $0 but still record calls for visibility
GEMINI_COST_USD = 0.0


_client = None


def _get_client():
    """Lazily configure the google-generativeai library."""
    global _client
    if _client is not None:
        return _client
    try:
        import google.generativeai as genai
    except ImportError:
        raise SystemExit(
            "google-generativeai not installed. Run: pip install google-generativeai"
        )
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise SystemExit(
            "GEMINI_API_KEY not set in .env. Get one free at https://aistudio.google.com/apikey"
        )
    genai.configure(api_key=key)
    _client = genai
    return genai


def _strip_code_fences(text: str) -> str:
    """Strip ```json ... ``` or ``` ... ``` fences if Gemini wrapped output."""
    text = text.strip()
    if text.startswith("```"):
        # Remove opening fence (with optional language tag)
        text = re.sub(r"^```(?:json|JSON)?\s*\n?", "", text)
        # Remove closing fence
        text = re.sub(r"\n?```\s*$", "", text)
    return text.strip()


def _extract_json(text: str) -> Any:
    """Best-effort JSON parser — handles fences + trailing prose."""
    text = _strip_code_fences(text)
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try to find first { ... } or [ ... ] block
    for opener, closer in (("{", "}"), ("[", "]")):
        start = text.find(opener)
        end = text.rfind(closer)
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                continue
    raise json.JSONDecodeError(f"No valid JSON in response", text, 0)


def gemini_complete(
    prompt: str,
    *,
    model: str = "flash",
    json_mode: bool = False,
    max_tokens: int = 4000,
    temperature: float = 0.2,
    operation: str = "complete",
    max_retries: int = 3,
) -> Any:
    """
    Call Gemini with a single user prompt. Returns str (or parsed dict/list if json_mode).

    Args:
        prompt: full user prompt (system instruction baked into the prompt is fine for Gemini)
        model: "flash" | "pro" | "flash-2" or a full model name
        json_mode: if True, request JSON output and parse it
        max_tokens: output token cap
        temperature: 0.0-1.0
        operation: label for spend tracking
        max_retries: retry on transient errors
    """
    genai = _get_client()
    model_name = MODEL_ALIASES.get(model, model)

    generation_config: dict[str, Any] = {
        "temperature": temperature,
    }
    if json_mode:
        generation_config["response_mime_type"] = "application/json"
    else:
        generation_config["max_output_tokens"] = max_tokens

    last_err: Optional[Exception] = None
    for attempt in range(max_retries):
        try:
            gmodel = genai.GenerativeModel(model_name)
            resp = gmodel.generate_content(
                prompt,
                generation_config=generation_config,
            )

            # Track call (cost = $0 on free tier; just visibility)
            try:
                input_tok = getattr(resp.usage_metadata, "prompt_token_count", 0) or 0
                output_tok = getattr(resp.usage_metadata, "candidates_token_count", 0) or 0
            except Exception:
                input_tok = output_tok = 0
            track_spend(
                "gemini",
                f"{operation}:{model_name}",
                input_tok + output_tok,
                GEMINI_COST_USD,
            )

            text = resp.text or ""

            if json_mode:
                try:
                    return _extract_json(text)
                except json.JSONDecodeError as e:
                    logger.warning(f"Gemini JSON parse failed (attempt {attempt+1}): {e}. Raw response text: {text!r}")
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    raise

            return text

        except Exception as e:
            last_err = e
            msg = str(e).lower()
            # Rate-limit backoff
            if "429" in msg or "quota" in msg or ("rate" in msg and "generatecontent" not in msg):
                wait = 5 * (attempt + 1)
                logger.warning(f"Gemini rate-limited; sleeping {wait}s")
                time.sleep(wait)
                continue
            # Transient
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise

    if last_err:
        raise last_err
    raise RuntimeError("gemini_complete: exhausted retries with no exception")


if __name__ == "__main__":
    # Quick smoke check
    print("Testing Gemini connection...")
    result = gemini_complete(
        "Say only the word 'OK' and nothing else.",
        model="flash",
        max_tokens=10,
    )
    print(f"Response: {result!r}")
