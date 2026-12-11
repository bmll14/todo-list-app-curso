"""Testes de integração da API FastAPI com banco SQLite temporário."""

from fastapi.testclient import TestClient
import pytest

from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_triage.db"
    monkeypatch.setenv("TRIAGE_DB_PATH", str(db_file))
    with TestClient(app) as test_client:
        yield test_client


def test_seed_initializes_tickets_and_rules(client):
    tickets_res = client.get("/api/tickets")
    rules_res = client.get("/api/rules")
    assert tickets_res.status_code == 200
    assert rules_res.status_code == 200
    assert len(tickets_res.json()) == 5
    assert len(rules_res.json()) == 8


def test_create_ticket_and_filter(client):
    res = client.post(
        "/api/tickets",
        json={
            "requester_name": "Lucas Lima",
            "department": "TI",
            "title": "Servidor fora do ar",
            "description": "Link caiu no datacenter e sistema indisponivel.",
            "reported_impact": "Alto",
        },
    )
    assert res.status_code == 201
    created = res.json()
    assert created["priority"] == "Crítica"
    assert created["status"] == "Aberto"

    filtered = client.get("/api/tickets", params={"priority": "Crítica"})
    assert filtered.status_code == 200
    assert any(t["id"] == created["id"] for t in filtered.json())


def test_manual_reclassification(client):
    tickets = client.get("/api/tickets").json()
    target_id = tickets[0]["id"]

    patch_res = client.patch(
        f"/api/tickets/{target_id}",
        json={
            "status": "Em Atendimento",
            "priority": "Baixa",
            "category": "Hardware",
            "queue": "Suporte Local",
            "manual_note": "Ajustado após contato com solicitante.",
        },
    )
    assert patch_res.status_code == 200
    updated = patch_res.json()
    assert updated["status"] == "Em Atendimento"
    assert updated["priority"] == "Baixa"
    assert updated["is_manual_override"] is True
    assert updated["manual_note"] == "Ajustado após contato com solicitante."


def test_rules_crud_and_simulate(client):
    create_res = client.post(
        "/api/rules",
        json={
            "name": "Certificado SSL",
            "keywords": "certificado,ssl,https",
            "category": "Rede",
            "queue": "Infraestrutura",
            "weight": 45,
            "active": True,
        },
    )
    assert create_res.status_code == 201
    rule_id = create_res.json()["id"]

    sim_res = client.post(
        "/api/triage/simulate",
        json={
            "title": "Erro de certificado SSL",
            "description": "Site sem https válido",
            "reported_impact": "Médio",
        },
    )
    assert sim_res.status_code == 200
    assert sim_res.json()["category"] == "Rede"
    assert sim_res.json()["priority"] == "Alta"

    toggle_res = client.patch(f"/api/rules/{rule_id}", json={"active": False})
    assert toggle_res.status_code == 200
    assert toggle_res.json()["active"] is False

    del_res = client.delete(f"/api/rules/{rule_id}")
    assert del_res.status_code == 204
