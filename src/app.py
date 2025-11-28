
from __future__ import annotations

from typing import List, Dict, Any

import logging
from flask import Flask, jsonify, request

from .config import HOST, PORT, DEBUG, RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW_SEC
from .logging_conf import setup_logging
from .rate_limiter import SimpleRateLimiter
from .validators import ValidationError, validate_item_payload

# Initialize logging first
setup_logging()
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Very simple in-memory storage for demo purposes
ITEMS: List[Dict[str, Any]] = []

# Simple rate limiter (per IP)
rate_limiter = SimpleRateLimiter(
    max_requests=RATE_LIMIT_REQUESTS,
    window_seconds=RATE_LIMIT_WINDOW_SEC,
)


def get_client_ip() -> str:
    # X-Forwarded-For support (if behind reverse proxy)
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr or "unknown"


@app.before_request
def before_request_logging_and_rate_limit():
    ip = get_client_ip()

    # Rate limiting
    if not rate_limiter.is_allowed(ip):
        logger.warning("Rate limit exceeded for IP %s", ip)
        return jsonify({"error": "Too many requests"}), 429

    # Basic request logging (method, path, IP)
    logger.info("%s %s from %s", request.method, request.path, ip)


@app.after_request
def after_request_log(response):
    # Log response status
    logger.info("Response %s for %s %s", response.status_code, request.method, request.path)
    return response


@app.errorhandler(ValidationError)
def handle_validation_error(err: ValidationError):
    payload = {
        "error": "validation_error",
        "message": err.message,
    }
    if err.field:
        payload["field"] = err.field
    return jsonify(payload), 400


@app.errorhandler(404)
def handle_not_found(err):
    return jsonify({"error": "not_found", "message": "Resource not found."}), 404


@app.errorhandler(500)
def handle_internal_error(err):
    logger.exception("Internal server error: %s", err)
    return jsonify({"error": "internal_error", "message": "An unexpected error occurred."}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/v1/items", methods=["GET"])
def list_items():
    return jsonify({"items": ITEMS, "count": len(ITEMS)}), 200


@app.route("/api/v1/items", methods=["POST"])
def create_item():
    if not request.is_json:
        raise ValidationError("Request content type must be application/json.")

    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError("Request body must be valid JSON.")

    item = validate_item_payload(payload)
    ITEMS.append(item)
    logger.info("Created item: %s", item)
    return jsonify({"item": item}), 201


def main():
    logger.info(
        "Starting Secure REST API on %s:%s (debug=%s)", HOST, PORT, DEBUG
    )
    app.run(host=HOST, port=PORT, debug=DEBUG)


if __name__ == "__main__":
    main()
