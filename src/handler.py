"""AWS Lambda handler for Secret Santa draw and dropout endpoints."""

from __future__ import annotations

import json
from typing import Any

from src.draw import draw_circle, handle_dropout


CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "OPTIONS,POST",
}


def _json_response(status_code: int, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(payload),
    }


def _parse_body(event: dict[str, Any] | None) -> dict[str, Any]:
    if not event:
        return {}
    raw_body = event.get("body")
    if isinstance(raw_body, str):
        return json.loads(raw_body) if raw_body.strip() else {}
    if isinstance(raw_body, dict):
        return raw_body
    return event


def _resolve_action(event: dict[str, Any] | None, body: dict[str, Any]) -> str:
    path = (event or {}).get("rawPath") or (event or {}).get("path") or ""
    if path.endswith("/dropout"):
        return "dropout"
    if path.endswith("/draw"):
        return "draw"
    if "action" in body:
        return str(body["action"])
    if "dropout" in body:
        return "dropout"
    return "draw"


def lambda_handler(event: dict[str, Any] | None, context: Any = None) -> dict[str, Any]:
    """Handle API Gateway or direct Lambda invocation events."""
    method = (
        (event or {}).get("requestContext", {}).get("http", {}).get("method")
        or (event or {}).get("httpMethod")
        or ""
    ).upper()
    if method == "OPTIONS":
        return _json_response(200, {"ok": True})

    try:
        body = _parse_body(event)
        action = _resolve_action(event, body)

        if action == "draw":
            result = draw_circle(
                body.get("participants"),
                body.get("blockedPairs") or body.get("blocked_pairs") or [],
            )
            return _json_response(200, result)

        if action == "dropout":
            result = handle_dropout(
                body.get("assignments"),
                body.get("dropout"),
                body.get("blockedPairs") or body.get("blocked_pairs") or [],
            )
            return _json_response(200, result)

        return _json_response(400, {"error": f"Unsupported action: {action}"})
    except (ValueError, json.JSONDecodeError) as exc:
        return _json_response(400, {"error": str(exc)})
