"""FinFlow application factory.

The project uses an app factory so tests can build isolated Flask instances
with SQLite while development and production continue to use MySQL settings.
"""

from __future__ import annotations

from .routes import main
import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from .config import CONFIG_BY_NAME

db = SQLAlchemy()
migrate = Migrate()



def create_app(config_name: str | None = None) -> Flask:
    """Create a Flask app with environment-aware configuration."""

    app = Flask(__name__)
    resolved_config = config_name or os.environ.get("FLASK_ENV", "development")
    config_class = _get_config_class(resolved_config)
    app.config.from_object(config_class)
    app.register_blueprint(main)

    db.init_app(app)
    from . import models  # noqa: F401

    migrate.init_app(app, db)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    _register_healthcheck(app)
    _register_blueprints(app)

    return app
    


def _get_config_class(config_name: str) -> type:
    """Fail fast on bad config names so deployments do not boot incorrectly."""

    try:
        return CONFIG_BY_NAME[config_name]
    except KeyError as exc:
        valid_names = ", ".join(sorted(CONFIG_BY_NAME))
        raise ValueError(
            f"Unknown config '{config_name}'. Expected one of: {valid_names}."
        ) from exc


def _register_healthcheck(app: Flask) -> None:
    """Expose a tiny readiness endpoint for local verification and CI smoke tests."""

    @app.get("/health")
    def healthcheck():
        return jsonify({"data": {"status": "ok"}, "meta": {}})


def _register_blueprints(app: Flask) -> None:
    """Register API modules only when they exist so early build steps stay runnable."""

    blueprint_specs = (
        ("app.api.accounts", "accounts_bp"),
        ("app.api.transactions", "transactions_bp"),
        ("app.api.budgets", "budgets_bp"),
        ("app.api.dashboard", "dashboard_bp"),
        ("app.api.ai", "ai_bp"),
    )

    for module_path, blueprint_name in blueprint_specs:
        blueprint = _load_blueprint(module_path, blueprint_name)
        if blueprint is not None:
            app.register_blueprint(blueprint)


def _load_blueprint(module_path: str, blueprint_name: str):
    """Defer blueprint imports so incomplete modules do not break earlier milestones."""

    try:
        module = __import__(module_path, fromlist=[blueprint_name])
    except ModuleNotFoundError:
        return None

    return getattr(module, blueprint_name, None)
