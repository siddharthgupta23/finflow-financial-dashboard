"""API helpers for FinFlow.

Keeping response envelopes and request parsing here prevents duplicated error
handling across blueprints and makes the tests assert one contract everywhere.
"""

from __future__ import annotations

from http import HTTPStatus
from typing import Any

from flask import Response, jsonify, request
from pydantic import BaseModel, ValidationError


def success(data: Any, meta: dict[str, Any] | None = None, status_code: int = HTTPStatus.OK) -> Response:
    """Return the required success envelope for every API handler."""

    payload = {"data": data, "meta": meta or {}}
    response = jsonify(payload)
    response.status_code = status_code
    return response


def error(code: str, message: str, status_code: int) -> Response:
    """Return a consistent error envelope that frontend code can reliably inspect."""

    payload = {"error": {"code": code, "message": message}}
    response = jsonify(payload)
    response.status_code = status_code
    return response


def validation_error(exc: ValidationError) -> Response:
    """Flatten Pydantic errors into a stable human-readable API response."""

    message = "; ".join(_format_validation_issue(issue) for issue in exc.errors())
    return error("VALIDATION_ERROR", message, HTTPStatus.BAD_REQUEST)


def parse_request(schema_class: type[BaseModel]) -> BaseModel:
    """Validate JSON before route logic touches the database."""

    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError.from_exception_data(
            schema_class.__name__,
            [
                {
                    "type": "missing",
                    "loc": ("body",),
                    "msg": "Request body must be valid JSON.",
                    "input": None,
                }
            ],
        )

    return schema_class.model_validate(payload)


def _format_validation_issue(issue: dict[str, Any]) -> str:
    """Keep validation output concise while still pointing to the failing field."""

    location = ".".join(str(part) for part in issue.get("loc", ()) if part != "body")
    field_name = location or "body"
    return f"{field_name}: {issue['msg']}"


__all__ = ["error", "parse_request", "success", "validation_error"]
