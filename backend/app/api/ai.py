"""AI categorization endpoint.

The endpoint prefers Anthropic when configured, but keeps a deterministic local
fallback so development and tests are never blocked by external API access.
"""

from __future__ import annotations

import json
from http import HTTPStatus

from anthropic import Anthropic
from flask import Blueprint, current_app
from pydantic import ValidationError

from app.api import parse_request, success, validation_error
from app.models import VALID_CATEGORIES
from app.schemas import (
    AICategorizeRequestSchema,
    AICategorizeResponseSchema,
)

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")

DEFAULT_MODEL = "claude-3-5-sonnet-latest"

CATEGORY_HINTS = {
    "housing": ("rent", "mortgage", "lease", "landlord", "hoa"),
    "food": ("grocery", "groceries", "restaurant", "cafe", "coffee", "lunch", "dinner"),
    "transport": ("uber", "lyft", "taxi", "metro", "train", "fuel", "gas", "parking"),
    "utilities": ("electric", "water", "internet", "wifi", "phone", "utility", "bill"),
    "health": ("doctor", "pharmacy", "dentist", "hospital", "clinic", "therapy"),
    "entertainment": ("movie", "netflix", "spotify", "concert", "game", "theater"),
    "shopping": ("amazon", "store", "mall", "clothes", "purchase", "order"),
    "education": ("course", "tuition", "book", "udemy", "class", "training"),
    "income": ("salary", "payroll", "bonus", "refund", "invoice", "payment received"),
    "transfer": ("transfer", "moved to", "moved from", "internal transfer"),
    "savings": ("investment", "brokerage", "deposit", "savings"),
}


@ai_bp.post("/categorize")
def categorize_transaction():
    try:
        payload = parse_request(AICategorizeRequestSchema)
    except ValidationError as exc:
        return validation_error(exc)

    result = _categorize_with_fallback(payload)
    response_payload = AICategorizeResponseSchema.model_validate(result)
    return success(response_payload.model_dump(), status_code=HTTPStatus.OK)


def _categorize_with_fallback(payload: AICategorizeRequestSchema) -> dict[str, str | float]:
    """Use Anthropic when available, then fall back to deterministic heuristics."""

    api_key = current_app.config.get("ANTHROPIC_API_KEY", "")
    if api_key:
        remote_result = _categorize_with_anthropic(api_key, payload)
        if remote_result is not None:
            return remote_result

    return _heuristic_category(payload)


def _categorize_with_anthropic(
    api_key: str,
    payload: AICategorizeRequestSchema,
) -> dict[str, str | float] | None:
    """Treat AI categorization as best-effort so core product flows never depend on it."""

    try:
        client = Anthropic(api_key=api_key)
        message = client.messages.create(
            model=current_app.config.get("ANTHROPIC_MODEL", DEFAULT_MODEL),
            max_tokens=180,
            temperature=0,
            system=_system_prompt(),
            messages=[{"role": "user", "content": _user_prompt(payload)}],
        )
        parsed = _parse_anthropic_response(message.content)
        if parsed["category"] not in VALID_CATEGORIES:
            return None
        return parsed
    except Exception:
        return None


def _parse_anthropic_response(content: list) -> dict[str, str | float]:
    """Extract the expected JSON object from Claude's text response."""

    text_parts = [block.text for block in content if getattr(block, "type", "") == "text"]
    raw_text = "".join(text_parts).strip()
    parsed = json.loads(raw_text)
    return {
        "category": parsed["category"],
        "confidence": float(parsed["confidence"]),
        "reasoning": str(parsed["reasoning"]),
    }


def _heuristic_category(payload: AICategorizeRequestSchema) -> dict[str, str | float]:
    """Provide a stable offline guess based on common merchant and description keywords."""

    haystack = " ".join(filter(None, [payload.description, payload.merchant, payload.amount or ""])).lower()
    for category, keywords in CATEGORY_HINTS.items():
        if any(keyword in haystack for keyword in keywords):
            return {
                "category": category,
                "confidence": 0.62,
                "reasoning": f"Heuristic match based on transaction text suggesting {category}.",
            }

    return {
        "category": "other",
        "confidence": 0.35,
        "reasoning": "No strong category signal was found, so the fallback classified it as other.",
    }


def _system_prompt() -> str:
    """Constrain model output to the approved category list and JSON format."""

    categories = ", ".join(VALID_CATEGORIES)
    return (
        "You categorize personal finance transactions. "
        f"Choose exactly one category from: {categories}. "
        'Return only JSON with keys "category", "confidence", and "reasoning". '
        "Confidence must be a number between 0 and 1."
    )


def _user_prompt(payload: AICategorizeRequestSchema) -> str:
    """Provide the model only the fields needed for classification."""

    merchant = payload.merchant or ""
    amount = payload.amount or ""
    return (
        f"Description: {payload.description}\n"
        f"Merchant: {merchant}\n"
        f"Amount: {amount}\n"
    )
