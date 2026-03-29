"""Shared pytest fixtures for FinFlow backend tests."""

from __future__ import annotations

import pytest

from app import create_app, db


@pytest.fixture()
def app():
    """Build a fresh app and schema per test so SQLite state never leaks."""

    application = create_app("testing")
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
