"""Single-provider Gemini commentary integration; Python remains the source of truth."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import re

import requests


@dataclass(frozen=True, slots=True)
class AIReviewResult:
    provider: str
    status: str
    text: str | None = None
    error_code: str | None = None


class GeminiClient:
    """Small, bounded Gemini client. Failures never replace deterministic results."""

    def __init__(
        self,
        api_key: str | None,
        *,
        model: str = "gemini-3.5-flash-lite",
        timeout: int = 20,
        session: Any = None,
    ):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.session = session or requests.Session()

    def review(self, report: str, instruction: str = "") -> AIReviewResult:
        if not self.api_key:
            return AIReviewResult("gemini", "SKIPPED", error_code="MISSING_API_KEY")
        if not isinstance(report, str) or not report.strip():
            return AIReviewResult("gemini", "FAILED", error_code="EMPTY_REPORT")

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        prompt = (
            "You are a critical reviewer of a quantitative sports report. "
            "Do not invent facts, odds, injuries, simulations, results or data. "
            "Do not modify numerical outputs. Distinguish statistical evidence "
            "from AI commentary. Never promise betting profit.\n\n"
            + instruction.strip()
            + "\n\nREPORT:\n"
            + report
        )

        try:
            response = self.session.post(
                url,
                params={"key": self.api_key},
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": 0.2,
                        "maxOutputTokens": 4000,
                    },
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                return AIReviewResult("gemini", "FAILED", error_code="INVALID_RESPONSE")
            candidates = data.get("candidates")
            if not isinstance(candidates, list) or not candidates:
                feedback = data.get("promptFeedback")
                reason = feedback.get("blockReason") if isinstance(feedback, dict) else None
                return AIReviewResult(
                    "gemini",
                    "FAILED",
                    error_code=f"BLOCKED_{str(reason).upper()}" if reason else "EMPTY_RESPONSE",
                )
            candidate = candidates[0]
            content = candidate.get("content") if isinstance(candidate, dict) else None
            parts = content.get("parts", []) if isinstance(content, dict) else []
            answer = "\n".join(
                part.get("text", "")
                for part in parts
                if isinstance(part, dict) and isinstance(part.get("text"), str)
            ).strip()
            if not answer:
                return AIReviewResult("gemini", "FAILED", error_code="EMPTY_RESPONSE")
            return AIReviewResult("gemini", "SUCCEEDED", answer)
        except requests.Timeout:
            return AIReviewResult("gemini", "FAILED", error_code="TIMEOUT")
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else 0
            return AIReviewResult("gemini", "FAILED", error_code=f"HTTP_{status}")
        except requests.RequestException:
            return AIReviewResult("gemini", "FAILED", error_code="REQUEST_ERROR")
        except (ValueError, TypeError, KeyError, IndexError):
            return AIReviewResult("gemini", "FAILED", error_code="INVALID_RESPONSE")
        except Exception:
            # Keep unexpected SDK/session errors from failing the Python pipeline.
            return AIReviewResult("gemini", "FAILED", error_code="UNEXPECTED_CLIENT_ERROR")


class AIReviewService:
    """Runs one optional AI reviewer; commentary cannot modify Python outputs."""

    def __init__(self, gemini: GeminiClient):
        self.gemini = gemini

    @staticmethod
    def _validate_generated_status(
        result: AIReviewResult,
        minimum_data_quality: int,
    ) -> AIReviewResult:
        if result.status != "SUCCEEDED":
            return result
        if not isinstance(result.text, str) or not result.text.strip():
            return AIReviewResult("gemini", "FAILED", error_code="EMPTY_RESPONSE")

        body = result.text
        if re.search(
            r"\bNOT_RUN\b|\bnot\s+(?:run|executed|performed)\b",
            body,
            re.IGNORECASE,
        ):
            return AIReviewResult(
                "gemini", "FAILED", error_code="OUTPUT_STATUS_CONTRADICTION"
            )

        # Only inspect explicit threshold claims. Do not interpret unrelated
        # percentages or model scores near the words "quality" as thresholds.
        threshold_patterns = (
            r"\\bminimum\\s+(?:data[-\\s]+)?quality(?:\\s+(?:score|threshold))?"
            r"\\s*(?:threshold\\s*)?(?:is|of|:|=|must\\s+be|at\\s+least)?\\s*(\\d{1,3})",
            r"\\b(?:data[-\\s]+quality|quality(?:\\s+score)?)\\s+threshold"
            r"\\s*(?:is|of|:|=)?\\s*(\\d{1,3})",
            r"\\b(?:data[-\\s]+quality|quality)\\s+(?:is\\s+)?"
            r"(?:below|under|at\\s+least|above)\\s*(\\d{1,3})",
            r"\\b(?:minimum|asgari|en\\s+az)\\s+veri\\s+kalitesi"
            r"(?:\\s+e[ğg]i?ş?i?ği?)?\\s*(?:is|:|=)?\\s*(\\d{1,3})",
        )
        for pattern in threshold_patterns:
            for claim in re.finditer(pattern, body, re.IGNORECASE):
                if int(claim.group(1)) != minimum_data_quality:
                    return AIReviewResult(
                        "gemini",
                        "FAILED",
                        error_code="OUTPUT_QUALITY_THRESHOLD_CONTRADICTION",
                    )
        return result

    def review(
        self,
        statistical_report: str,
        instruction: str = "",
        minimum_data_quality: int = 75,
    ) -> dict[str, AIReviewResult]:
        if (
            isinstance(minimum_data_quality, bool)
            or not isinstance(minimum_data_quality, int)
            or not 75 <= minimum_data_quality <= 100
        ):
            raise ValueError("minimum_data_quality 75-100 arasında tam sayı olmalıdır.")

        authoritative_instruction = (
            f"Authoritative minimum data-quality threshold: {minimum_data_quality}/100. "
            "Do not state a different threshold. Deterministic report metadata is authoritative. "
            "The AI output is commentary only and must never change calculations, selections, "
            "or the Python report. Do not speculate about provider run status. "
            + instruction.strip()
        )
        try:
            raw = self.gemini.review(statistical_report, authoritative_instruction)
        except Exception:
            raw = AIReviewResult(
                "gemini", "FAILED", error_code="REVIEW_SERVICE_ERROR"
            )
        return {
            "gemini": self._validate_generated_status(raw, minimum_data_quality)
        }
