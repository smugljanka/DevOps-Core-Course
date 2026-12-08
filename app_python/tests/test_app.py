import os
import datetime as dt
from zoneinfo import ZoneInfo
import pytest

"""
Reference: 

- https://flask.palletsprojects.com/en/stable/testing/#
"""

@pytest.fixture()
def app():
    from app import app

    tz_name = (
        ZoneInfo(os.getenv("TIMEZONE")) if os.getenv("TIMEZONE") else dt.timezone.utc
    )
    os.environ["START_TIME"] = dt.datetime.now(tz_name).isoformat(timespec="seconds")

    return app


@pytest.fixture()
def client(app):
    return app.test_client()


# tests/test_app.py
def test_home_returns_hostname_field(client):

    r = client.get("/")
    assert r.status_code == 200
    assert "service" in r.get_json()
    assert "system" in r.get_json()
    assert "runtime" in r.get_json()
    assert "request" in r.get_json()
    assert "endpoints" in r.get_json()


def test_health_endpoint(client):

    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "healthy"


def test_404_handler(client):

    r = client.get("/fake")
    assert r.status_code == 404
    assert r.get_json()["error"] == "Not Found"


def test_500_handler(client):

    os.environ["TIMEZONE"] = "America/Fake_Timezone"
    r = client.get("/")
    assert r.status_code == 500
    assert r.get_json()["error"] == "Internal Server Error"
