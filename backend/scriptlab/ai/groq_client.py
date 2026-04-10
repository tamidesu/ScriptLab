"""
ScriptLab Groq Client
======================
Central Groq API client for all LLM calls.
Handles retry logic, JSON parsing, token budgets, and fallbacks.
Model: llama-3.1-8b-instant (fast, reliable for creative + analytical tasks)
"""

import os
import time
import json
import logging
from typing import Any
from groq import Groq
from decouple import config

logger = logging.getLogger(__name__)


class GroqClient:
    """
    Central Groq API client for ScriptLab.
    Handles all LLM calls with retry logic, fallbacks, and response validation.
    Model: llama-3.1-8b-instant (fast, reliable for creative + analytical tasks)
    """

    MODEL = "llama-3.1-8b-instant"
    MAX_RETRIES = 3
    RETRY_DELAYS = [1, 2, 4]

    def __init__(self):
        self.client = Groq(api_key=config("GROQ_API_KEY", default=""))

    def call(self, messages: list, response_format: str = "markdown",
             temperature: float = 0.7, use_cot: bool = False) -> dict:
        """
        Central Groq call with retry logic and response validation.

        Args:
            messages: List of role/content dicts for Groq
            response_format: "markdown" | "json" | "action_payload"
            temperature: 0.1-0.9 per Section 8 rules
            use_cot: Prepend chain-of-thought instruction if True

        Returns:
            {"content": str, "tokens_used": int, "format": str, "success": bool}
        """
        if use_cot and messages:
            messages = list(messages)
            last = messages[-1]
            messages[-1] = {
                "role": last["role"],
                "content": "Think step by step. Show brief reasoning, then give your final answer.\n\n" + last["content"]
            }

        for attempt, delay in enumerate(self.RETRY_DELAYS):
            try:
                response = self.client.chat.completions.create(
                    model=self.MODEL,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=1024,
                )
                content = response.choices[0].message.content or ""
                tokens_used = response.usage.total_tokens if response.usage else self.count_tokens(content)
                return {
                    "content": content,
                    "tokens_used": tokens_used,
                    "format": response_format,
                    "success": True,
                }
            except Exception as e:
                logger.warning(f"Groq call attempt {attempt + 1} failed: {e}")
                if attempt < len(self.RETRY_DELAYS) - 1:
                    time.sleep(delay)

        return self._fallback_response("All retry attempts failed")

    def call_json(self, messages: list, temperature: float = 0.2) -> dict:
        """
        Forces strict JSON output from Groq.
        Appends JSON-only instruction to last user message.
        Strips markdown fences before parsing.

        Returns:
            {"parsed": dict, "raw": str, "success": bool}
        """
        messages = list(messages)
        if messages:
            last = messages[-1]
            messages[-1] = {
                "role": last["role"],
                "content": last["content"] + "\n\nRespond ONLY with valid JSON. No prose, no markdown fences, no preamble, no explanation."
            }

        result = self.call(messages, response_format="json", temperature=temperature)
        if not result["success"]:
            return {"parsed": {}, "raw": "", "success": False}

        raw = result["content"].strip()
        # Strip markdown code fences
        if raw.startswith("```"):
            lines = raw.split("```")
            if len(lines) >= 2:
                raw = lines[1]
                if raw.startswith("json"):
                    raw = raw[4:]
                raw = raw.strip()

        try:
            parsed = json.loads(raw)
            return {"parsed": parsed, "raw": raw, "success": True}
        except json.JSONDecodeError as e:
            logger.warning(f"JSON parse failed: {e}. Raw: {raw[:200]}")
            return {"parsed": {}, "raw": raw, "success": False}

    def call_markdown(self, messages: list, temperature: float = 0.6) -> dict:
        """
        Expects clean Markdown response.
        Used for reports, summaries, analysis, scene feedback.
        """
        messages = list(messages)
        if messages:
            last = messages[-1]
            messages[-1] = {
                "role": last["role"],
                "content": last["content"] + "\n\nRespond in clean Markdown. Use ## for headers, - for lists, **bold** for key terms. No JSON."
            }
        return self.call(messages, response_format="markdown", temperature=temperature)

    def count_tokens(self, text: str) -> int:
        """
        Token count approximation: word count x 1.35.
        Fast, no external library required.
        """
        return int(len(text.split()) * 1.35)

    def truncate_to_budget(self, text: str, max_tokens: int) -> str:
        """
        Trims text to fit within token budget.
        Keeps first 40% + last 40%, cuts middle (boilerplate zone).
        Inserts truncation marker at cut point.
        """
        if self.count_tokens(text) <= max_tokens:
            return text

        target_chars = int((max_tokens / 1.35) * 4.5)  # approx chars from tokens
        keep_each = target_chars // 2
        first = text[:keep_each]
        last = text[-keep_each:]
        return first + "\n\n[...content truncated...]\n\n" + last

    def _fallback_response(self, error: str) -> dict:
        """
        Structured fallback. Never crashes an endpoint.
        Logged silently, returned as valid response shape.
        """
        logger.error(f"Groq fallback triggered: {error}")
        return {
            "content": "I couldn't process that right now. Please try again in a moment.",
            "tokens_used": 0,
            "format": "markdown",
            "success": False,
            "error": error,
        }
