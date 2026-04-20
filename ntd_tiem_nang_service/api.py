import logging
import uuid
from typing import Optional

from flask import Flask, jsonify, request

from .classifier import build_classifier
from .config import Settings


def _configure_logging(level_name: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level_name.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def create_app(settings: Optional[Settings] = None) -> Flask:
    settings = settings or Settings.from_env()
    _configure_logging(settings.log_level)

    classifier = build_classifier(settings)
    app = Flask(__name__)
    app.config["JSON_AS_ASCII"] = False
    app.extensions["lead_classifier"] = classifier

    @app.get(settings.health_route)
    def healthcheck():
        return jsonify(
            {
                "status": "ok",
                "openai_fallback_enabled": classifier.openai_enabled,
                "model": settings.openai_model if classifier.openai_enabled else None,
            },
        )

    def _classify_request():
        payload = request.get_json(silent=True) or {}
        text = payload.get("text")

        if not isinstance(text, str) or not text.strip():
            return (
                jsonify(
                    {
                        "error": "Truong 'text' bat buoc va phai la chuoi khong rong.",
                    },
                ),
                400,
            )

        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        result = classifier.classify(text)
        response_payload = result.to_response()
        response_payload["request_id"] = request_id
        return jsonify(response_payload)

    app.add_url_rule(
        settings.api_route,
        endpoint="classify_primary",
        view_func=_classify_request,
        methods=["POST"],
    )
    app.add_url_rule(
        settings.legacy_api_route,
        endpoint="classify_legacy",
        view_func=_classify_request,
        methods=["POST"],
    )

    return app
