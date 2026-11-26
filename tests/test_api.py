"""Tests prove API behavior, not merely whether endpoints exist."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(bind=test_engine)
    test_session = sessionmaker(bind=test_engine, expire_on_commit=False)

    def override_get_db():
        with test_session() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    test_engine.dispose()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_list_update_delete(client):
    payload = {"title": "Suspicious public token", "source": "GitWatch", "severity": "high"}
    created = client.post("/api/findings", json=payload)
    assert created.status_code == 201
    finding_id = created.json()["id"]
    assert created.json()["status"] == "open"
    assert len(client.get("/api/findings", params={"severity": "high"}).json()) == 1
    assert len(client.get("/api/findings", params={"severity": "low"}).json()) == 0
    changed = client.patch(f"/api/findings/{finding_id}", json={"status": "resolved"})
    assert changed.status_code == 200
    assert changed.json()["status"] == "resolved"
    assert client.get("/api/stats").json()["resolved"] == 1
    assert client.delete(f"/api/findings/{finding_id}").status_code == 204
    assert client.get("/api/stats").json()["total"] == 0


def test_validation_and_missing_record(client):
    bad = client.post("/api/findings", json={"title": "x", "source": "GitWatch", "severity": "superhigh"})
    assert bad.status_code == 422
    assert client.patch("/api/findings/999", json={"status": "resolved"}).status_code == 404


def test_dashboard_serves_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "SignalDesk" in response.text


def test_read_only_blocks_changes(client, monkeypatch):
    import app.main as module
    monkeypatch.setattr(module, "READ_ONLY_MODE", True)
    response = client.post(
        "/api/findings",
        json={"title": "Should not be saved", "source": "GitWatch", "severity": "high"},
    )
    assert response.status_code == 403
    assert client.get("/api/stats").json()["total"] == 0
