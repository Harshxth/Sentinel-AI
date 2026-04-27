"""
Thin wrappers around Anthropic Claude and Google Gemini SDKs with:

- API keys loaded from `.env` via `python-dotenv`
- Disk-based caching so re-running a notebook does NOT re-spend API credits
- Simple exponential-backoff retry on rate limits

Usage:
    from src.llm_clients import ClaudeClient, GeminiClient

    claude = ClaudeClient(model="claude-sonnet-4-6")
    answer = claude.classify(
        text="I can't sleep and my heart is racing.",
        system="You are a mental health classifier...",
    )
"""
from __future__ import annotations

import hashlib
import os
import time
from pathlib import Path

from dotenv import load_dotenv

# Find project root so .env loads even when notebooks are executed from /notebooks
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env", override=True)

CACHE_DIR = Path(__file__).resolve().parent.parent / ".llm_cache"
CACHE_DIR.mkdir(exist_ok=True)


def _cache_key(provider: str, model: str, prompt: str, system: str) -> str:
    blob = f"{provider}|{model}|{system}|{prompt}".encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:20]


def _cache_get(key: str) -> str | None:
    path = CACHE_DIR / f"{key}.txt"
    return path.read_text(encoding="utf-8") if path.exists() else None


def _cache_set(key: str, value: str) -> None:
    (CACHE_DIR / f"{key}.txt").write_text(value, encoding="utf-8")


class ClaudeClient:
    """Wrapper around the Anthropic SDK with caching and retry."""

    def __init__(self, model: str = "claude-sonnet-4-6", max_tokens: int = 16) -> None:
        self.model = model
        self.max_tokens = max_tokens
        self._client = None  # lazy init so import doesn't fail without a key

    def _ensure_client(self):
        if self._client is None:
            try:
                from anthropic import Anthropic
            except ImportError as e:
                raise ImportError(
                    "The 'anthropic' package is required. Run: pip install anthropic"
                ) from e
            api_key = os.environ.get("ANTHROPIC_API_KEY")
            if not api_key:
                raise RuntimeError(
                    "ANTHROPIC_API_KEY is not set. Add it to your .env file "
                    "(get one at https://console.anthropic.com)."
                )
            self._client = Anthropic(api_key=api_key)
        return self._client

    def classify(
        self,
        text: str,
        *,
        system: str,
        user_template: str = "Post:\n{text}\n\nLabel:",
        max_tokens: int | None = None,
        use_cache: bool = True,
    ) -> str:
        prompt = user_template.format(text=text)
        key = _cache_key("claude", self.model, prompt, system)

        if use_cache:
            cached = _cache_get(key)
            if cached is not None:
                return cached

        client = self._ensure_client()
        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                resp = client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens or self.max_tokens,
                    system=system,
                    messages=[{"role": "user", "content": prompt}],
                )
                content = resp.content[0].text.strip()
                if use_cache:
                    _cache_set(key, content)
                return content
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                msg = str(exc).lower()
                if ("rate" in msg or "overloaded" in msg) and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                raise
        raise RuntimeError(f"Claude classify failed after retries: {last_exc}")


class GeminiClient:
    """Wrapper around the Google Generative AI SDK with caching and retry."""

    def __init__(
        self,
        model: str = "gemini-2.5-flash-lite",
        max_tokens: int = 256,
        min_seconds_between_calls: float = 4.5,
    ) -> None:
        # Gemini 2.5 models reason internally before answering, so a small
        # max_tokens budget gets eaten by reasoning. 256 leaves headroom; the
        # actual answer (`stressed` / `not stressed`) is only ~3 tokens.
        # `gemini-2.5-flash-lite` has higher free-tier RPM than 2.5-flash.
        # `min_seconds_between_calls` enforces a client-side rate limit to
        # avoid 429s on the free tier (15 RPM ~ one call every 4 seconds).
        self.model = model
        self.max_tokens = max_tokens
        self.min_seconds_between_calls = min_seconds_between_calls
        self._model_obj = None
        self._last_call_time = 0.0

    def _ensure_client(self):
        if self._model_obj is None:
            try:
                import google.generativeai as genai
            except ImportError as e:
                raise ImportError(
                    "The 'google-generativeai' package is required. "
                    "Run: pip install google-generativeai"
                ) from e
            api_key = os.environ.get("GOOGLE_AI_API_KEY")
            if not api_key:
                raise RuntimeError(
                    "GOOGLE_AI_API_KEY is not set. Add it to your .env file "
                    "(get one at https://aistudio.google.com)."
                )
            genai.configure(api_key=api_key)
            self._model_obj = genai.GenerativeModel(self.model)
        return self._model_obj

    def classify(
        self,
        text: str,
        *,
        system: str,
        user_template: str = "Post:\n{text}\n\nLabel:",
        max_tokens: int | None = None,
        use_cache: bool = True,
    ) -> str:
        prompt = user_template.format(text=text)
        full = f"{system}\n\n{prompt}"
        key = _cache_key("gemini", self.model, prompt, system)

        if use_cache:
            cached = _cache_get(key)
            if cached is not None:
                return cached

        model_obj = self._ensure_client()
        last_exc: Exception | None = None
        for attempt in range(6):
            # Client-side rate-limit pacing
            elapsed = time.time() - self._last_call_time
            if elapsed < self.min_seconds_between_calls:
                time.sleep(self.min_seconds_between_calls - elapsed)
            try:
                resp = model_obj.generate_content(
                    full,
                    generation_config={
                        "max_output_tokens": max_tokens or self.max_tokens,
                        "temperature": 0.0,
                    },
                )
                self._last_call_time = time.time()
                content = ""
                # Gemini sometimes finishes with MAX_TOKENS or SAFETY and
                # `resp.text` raises; harvest whatever text we can without crashing.
                try:
                    content = (resp.text or "").strip()
                except Exception:
                    if getattr(resp, "candidates", None):
                        try:
                            parts = resp.candidates[0].content.parts
                            content = "".join(
                                getattr(p, "text", "") for p in parts
                            ).strip()
                        except Exception:
                            content = ""
                if use_cache:
                    _cache_set(key, content)
                return content
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                self._last_call_time = time.time()
                msg = str(exc).lower()
                if ("rate" in msg or "quota" in msg or "429" in msg or
                        "exhausted" in msg or "deadline" in msg) and attempt < 5:
                    # Wait the full 60s rate-limit window on quota errors
                    backoff = 60 if "quota" in msg or "exhausted" in msg else (2 ** attempt)
                    time.sleep(backoff)
                    continue
                raise
        raise RuntimeError(f"Gemini classify failed after retries: {last_exc}")


def parse_stress_label(raw: str) -> int | None:
    """
    Map a model's free-text response to an integer label.

    Returns 1 for "stressed", 0 for "not stressed", None if unparseable.
    Permissive to capitalization and surrounding punctuation.
    """
    if not raw:
        return None
    s = raw.lower().strip().strip(".'\"!?()[]{}")
    if s.startswith("stressed"):
        return 1
    if s.startswith("not") or s.startswith("no"):
        return 0
    if "not stressed" in s or "not-stressed" in s:
        return 0
    if "stressed" in s:
        return 1
    # fall-through: try first word
    first = s.split()[0] if s.split() else ""
    if first in {"1", "true", "yes"}:
        return 1
    if first in {"0", "false"}:
        return 0
    return None
