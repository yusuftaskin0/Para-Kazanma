"""Fail-closed Gemini and OpenRouter clients; AI output is commentary, not evidence."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import requests


@dataclass(frozen=True, slots=True)
class AIReviewResult:
    provider: str
    status: str
    text: str | None = None
    error_code: str | None = None


class GeminiClient:
    def __init__(self, api_key: str | None, *, model: str = "gemini-3.5-flash-lite",
                 timeout: int = 20, session: Any = None):
        self.api_key, self.model, self.timeout = api_key, model, timeout
        self.session = session or requests.Session()

    def review(self, report: str, instruction: str = "") -> AIReviewResult:
        if not self.api_key:
            return AIReviewResult("gemini", "SKIPPED", error_code="MISSING_API_KEY")
        if not isinstance(report, str) or not report.strip():
            return AIReviewResult("gemini", "FAILED", error_code="EMPTY_REPORT")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        prompt = (
            "You are a critical reviewer of a quantitative sports report. "
            "Do not invent facts, odds, injuries, simulations or results. "
            "Do not modify numerical outputs. Distinguish statistical evidence from AI opinion. "
            "Never promise betting profit.\n\n"
            + instruction.strip() + "\n\nREPORT:\n" + report
        )
        try:
            response = self.session.post(
                url, params={"key": self.api_key},
                json={"contents": [{"parts": [{"text": prompt}]}],
                      "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4000}},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            candidates = data.get("candidates", [])
            parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
            answer = "\n".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
            return AIReviewResult("gemini", "SUCCEEDED", answer) if answer else AIReviewResult("gemini", "FAILED", error_code="EMPTY_RESPONSE")
        except requests.Timeout:
            return AIReviewResult("gemini", "FAILED", error_code="TIMEOUT")
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else 0
            return AIReviewResult("gemini", "FAILED", error_code=f"HTTP_{status}")
        except (requests.RequestException, ValueError, TypeError, KeyError, IndexError):
            return AIReviewResult("gemini", "FAILED", error_code="REQUEST_OR_RESPONSE_ERROR")


class OpenRouterClient:
    def __init__(self, api_key: str | None, *, model: str = "openrouter/free",
                 timeout: int = 20, session: Any = None,
                 referer: str | None = None, app_title: str = "Quantitative Risk Engine V8"):
        self.api_key, self.model, self.timeout = api_key, model, timeout
        self.session = session or requests.Session()
        self.referer, self.app_title = referer, app_title

    def review(self, report: str, gemini_review: str | None = None,
               instruction: str = "") -> AIReviewResult:
        if not self.api_key:
            return AIReviewResult("openrouter", "SKIPPED", error_code="MISSING_API_KEY")
        if not isinstance(report, str) or not report.strip():
            return AIReviewResult("openrouter", "FAILED", error_code="EMPTY_REPORT")
        system = (
            "You are a skeptical secondary reviewer. The supplied Python report is the source "
            "of numerical truth. Do not invent facts, alter calculations, or claim that AI "
            "agreement is independent statistical validation. State uncertainty and limitations."
            + ("\n" + instruction.strip() if instruction.strip() else "")
        )
        user = "PYTHON REPORT:\n" + report + "\n\nGEMINI COMMENTARY (not independent evidence):\n" + (gemini_review or "Unavailable")
        headers = {"Authorization": f"Bearer {self.api_key}",
                   "Content-Type": "application/json", "HTTP-Referer": self.referer or "https://github.com/yusuftaskin0/Para-Kazanma",
                   "X-Title": self.app_title}
        try:
            response = self.session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json={"model": self.model, "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}],
                    "temperature": 0.2, "max_tokens": 4000},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            choices = data.get("choices", [])
            answer = choices[0].get("message", {}).get("content") if choices else None
            if isinstance(answer, list):
                answer = "\n".join(str(x.get("text", "")) for x in answer if isinstance(x, dict))
            answer = answer.strip() if isinstance(answer, str) else ""
            return AIReviewResult("openrouter", "SUCCEEDED", answer) if answer else AIReviewResult("openrouter", "FAILED", error_code="EMPTY_RESPONSE")
        except requests.Timeout:
            return AIReviewResult("openrouter", "FAILED", error_code="TIMEOUT")
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else 0
            return AIReviewResult("openrouter", "FAILED", error_code=f"HTTP_{status}")
        except (requests.RequestException, ValueError, TypeError, KeyError, IndexError):
            return AIReviewResult("openrouter", "FAILED", error_code="REQUEST_OR_RESPONSE_ERROR")


class AIReviewService:
    """Runs both optional reviewers without allowing their failures to hide the Python report."""
    def __init__(self, gemini: GeminiClient, openrouter: OpenRouterClient):
        self.gemini, self.openrouter = gemini, openrouter

    def review(self, statistical_report: str, instruction: str = "") -> dict[str, AIReviewResult]:
        gemini = self.gemini.review(statistical_report, instruction)
        openrouter = self.openrouter.review(
            statistical_report,
            gemini.text if gemini.status == "SUCCEEDED" else None,
            instruction,
        )
        return {"gemini": gemini, "openrouter": openrouter}
