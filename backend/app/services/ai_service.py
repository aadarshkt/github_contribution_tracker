from __future__ import annotations

import asyncio
import json
import os
from typing import Dict, List, Optional

from app.core.config import settings

try:
    import google.generativeai as genai
except Exception:  # pragma: no cover - optional dependency during scaffold
    genai = None  # type: ignore


PR_PROMPT = (
    "You are a senior code reviewer. Evaluate this pull request for contribution quality.\n\n"
    "Provide STRICT JSON with keys: quality_score (1-10), swot {strengths, weaknesses, opportunities, threats}, suggestions (array).\n"
    "Repository: {repo_full}\nPR: #{number} \"{title}\"\nDescription: {body}\n\nDiff (may be truncated):\n{diff_chunk}\n"
)

ISSUE_PROMPT = (
    "You are assessing the quality of a GitHub user's interactions on issues.\n\n"
    "Inputs (newest first):\n{messages}\n\nEvaluate helpfulness, clarity, tone, depth, and solution-orientation.\n"
    "Return STRICT JSON with keys: quality_score (1-10), observations (array)."
)


def _ensure_client() -> Optional[object]:
    api_key = settings.gemini_api_key or os.getenv("GEMINI_API_KEY")
    if not api_key or genai is None:
        return None
    genai.configure(api_key=api_key)
    try:
        model = genai.GenerativeModel("gemini-1.5-pro")
        return model
    except Exception:
        return None


async def evaluate_pr(repo_full: str, number: int, title: str, body: str, diff_chunk: str) -> Dict:
    prompt = PR_PROMPT.format(repo_full=repo_full, number=number, title=title or "", body=body or "", diff_chunk=diff_chunk[:200_000])
    model = _ensure_client()
    if model is None:
        # heuristic fallback
        length = len(diff_chunk)
        score = 5 + min(4, length // 10_000)
        return {
            "quality_score": float(max(1, min(10, score))),
            "swot": {
                "strengths": ["Fallback: Unable to query AI. Estimated from diff size."],
                "weaknesses": ["No semantic analysis."],
                "opportunities": ["Provide GEMINI_API_KEY for deeper analysis."],
                "threats": ["Heuristic may misrepresent true quality."]
            },
            "suggestions": ["Enable AI to get actionable feedback."]
        }

    # Run blocking call in thread with timeout for faster fallback
    def _call():  # type: ignore
        try:
            resp = model.generate_content(prompt)
            text = resp.text or "{}"
            try:
                return json.loads(text)
            except Exception:
                # attempt to extract JSON
                start = text.find("{")
                end = text.rfind("}")
                if start != -1 and end != -1 and end > start:
                    return json.loads(text[start : end + 1])
                return {
                    "quality_score": 6,
                    "swot": {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []},
                    "suggestions": []
                }
        except Exception:
            # Quick fallback for network/API issues
            return {
                "quality_score": 6,
                "swot": {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []},
                "suggestions": []
            }

    return await asyncio.to_thread(_call)


async def evaluate_issue_interactions(messages_snippets: str) -> Dict:
    prompt = ISSUE_PROMPT.format(messages=messages_snippets[:50_000])
    model = _ensure_client()
    if model is None:
        return {"quality_score": 6.0, "observations": ["Fallback heuristic (no AI key)."]}

    def _call():  # type: ignore
        resp = model.generate_content(prompt)
        text = resp.text or "{}"
        try:
            return json.loads(text)
        except Exception:
            start = text.find("{")
            end = text.rfind("}")
            if start != -1 and end != -1 and end > start:
                return json.loads(text[start : end + 1])
            return {"quality_score": 6.0, "observations": []}

    return await asyncio.to_thread(_call)
