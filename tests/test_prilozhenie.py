# Тесты на приложение, повторяют тесты на бизнес-логику + тесты на ввод
import pytest
from fastapi.testclient import TestClient

import app
from business_logika import Logika


@pytest.fixture
def client():
    app.l = Logika({"budgets": {"sales": 10000}})
    return TestClient(app.app)


def test_nachalnoe_sostoyanie_http(client):
    r = client.get("/state")
    assert r.status_code == 200
    assert r.json() == {
        "remaining": {"sales": 10000},
        "statuses": {},
    }



def test_kontrolny_stsenariy_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 7000,
    })
    assert r.status_code == 201
    assert r.json() == {"id": "e1", "status": "pending"}

    r = client.post("/expense-requests", json={
        "id": "e2", "department": "sales", "amount": 4000,
    })
    assert r.status_code == 201
    assert r.json() == {"id": "e2", "status": "pending"}

    r = client.patch("/expense-requests/e1", json={"status": "approved"})
    assert r.status_code == 200
    assert r.json() == {"id": "e1", "status": "approved"}

    r = client.patch("/expense-requests/e2", json={"status": "approved"})
    assert r.status_code == 409
    assert r.json() == {"detail": "insufficient_budget"}

    # после отказа e2 остаётся pending, бюджет 3000
    r = client.get("/state")
    assert r.json()["remaining"]["sales"] == 3000
    assert r.json()["statuses"]["e2"] == "pending"

    r = client.patch("/expense-requests/e2", json={"status": "rejected"})
    assert r.status_code == 200
    assert r.json() == {"id": "e2", "status": "rejected"}

    r = client.post("/expense-requests", json={
        "id": "e3", "department": "sales", "amount": 3000,
    })
    assert r.status_code == 201

    r = client.patch("/expense-requests/e3", json={"status": "approved"})
    assert r.status_code == 200

    r = client.get("/state")
    assert r.json()["remaining"]["sales"] == 0
    assert r.json()["statuses"] == {
        "e1": "approved",
        "e2": "rejected",
        "e3": "approved",
    }



def test_sozdat_duplicate_id_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    assert r.status_code == 201
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}



def test_sozdat_duplicate_id_derzhitsya_posle_otkloneniia_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "rejected"})
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}



def test_sozdat_duplicate_id_derzhitsya_posle_odobreniia_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "approved"})
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}



def test_sozdat_unknown_department_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "hr", "amount": 100,
    })
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_department"}



def test_sozdat_invalid_amount_zero_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 0,
    })
    assert r.status_code == 422
    assert r.json() == {"detail": "invalid_amount"}



def test_sozdat_invalid_amount_negative_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": -500,
    })
    assert r.status_code == 422
    assert r.json() == {"detail": "invalid_amount"}



def test_sozdat_amount_granica_odin_ok_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 1,
    })
    assert r.status_code == 201
    assert r.json() == {"id": "e1", "status": "pending"}



def test_sozdat_prioritet_duplicate_nad_unknown_department_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "hr", "amount": 100,
    })
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}



def test_sozdat_prioritet_duplicate_nad_invalid_amount_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 0,
    })
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}



def test_sozdat_prioritet_unknown_department_nad_invalid_amount_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "hr", "amount": 0,
    })
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_department"}



def test_sozdat_otkaz_ne_meniaet_sostoyanie_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "hr", "amount": 100,
    })
    client.post("/expense-requests", json={
        "id": "e2", "department": "sales", "amount": 0,
    })
    r = client.get("/state")
    assert r.json() == {
        "remaining": {"sales": 10000},
        "statuses": {},
    }



def test_sozdat_otkaz_ne_zanimayet_id_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "hr", "amount": 100,
    })
    assert r.status_code == 404
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    assert r.status_code == 201
    assert r.json() == {"id": "e1", "status": "pending"}



def test_solgasovat_unknown_id_http(client):
    r = client.patch("/expense-requests/nope", json={"status": "approved"})
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_id"}



def test_solgasovat_not_pending_approved_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "approved"})
    r = client.patch("/expense-requests/e1", json={"status": "approved"})
    assert r.status_code == 409
    assert r.json() == {"detail": "not_pending"}



def test_solgasovat_not_pending_rejected_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "rejected"})
    r = client.patch("/expense-requests/e1", json={"status": "approved"})
    assert r.status_code == 409
    assert r.json() == {"detail": "not_pending"}



def test_solgasovat_insufficient_budget_http(client):
    app.l = Logika({"budgets": {"sales": 100}})
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 500,
    })
    r = client.patch("/expense-requests/e1", json={"status": "approved"})
    assert r.status_code == 409
    assert r.json() == {"detail": "insufficient_budget"}



def test_solgasovat_insufficient_budget_ostavliaet_pending_i_budjet_http(client):
    app.l = Logika({"budgets": {"sales": 100}})
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 500,
    })
    r = client.patch("/expense-requests/e1", json={"status": "approved"})
    assert r.status_code == 409
    r = client.get("/state")
    assert r.json()["remaining"]["sales"] == 100
    assert r.json()["statuses"]["e1"] == "pending"



def test_solgasovat_tochno_do_budjeta_http(client):
    app.l = Logika({"budgets": {"sales": 1000}})
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 1000,
    })
    r = client.patch("/expense-requests/e1", json={"status": "approved"})
    assert r.status_code == 200
    assert r.json() == {"id": "e1", "status": "approved"}
    r = client.get("/state")
    assert r.json()["remaining"]["sales"] == 0



def test_otklonit_unknown_id_http(client):
    r = client.patch("/expense-requests/nope", json={"status": "rejected"})
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_id"}



def test_otklonit_not_pending_approved_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "approved"})
    r = client.patch("/expense-requests/e1", json={"status": "rejected"})
    assert r.status_code == 409
    assert r.json() == {"detail": "not_pending"}



def test_otklonit_not_pending_rejected_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "rejected"})
    r = client.patch("/expense-requests/e1", json={"status": "rejected"})
    assert r.status_code == 409
    assert r.json() == {"detail": "not_pending"}



def test_otklonit_ne_trogaet_budjet_http(client):
    app.l = Logika({"budgets": {"sales": 1000}})
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.patch("/expense-requests/e1", json={"status": "rejected"})
    r = client.get("/state")
    assert r.json()["remaining"]["sales"] == 1000



def test_neskolko_otdelov_izolirovany_http(client):
    app.l = Logika({"budgets": {"sales": 1000, "hr": 500}})
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 1000,
    })
    client.patch("/expense-requests/e1", json={"status": "approved"})
    r = client.get("/state")
    assert r.json()["remaining"]["sales"] == 0
    assert r.json()["remaining"]["hr"] == 500



def test_sostoyanie_forma_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    client.post("/expense-requests", json={
        "id": "e2", "department": "sales", "amount": 200,
    })
    client.patch("/expense-requests/e1", json={"status": "approved"})
    client.patch("/expense-requests/e2", json={"status": "rejected"})
    r = client.get("/state")
    assert r.json() == {
        "remaining": {"sales": 9900},
        "statuses": {"e1": "approved", "e2": "rejected"},
    }



def test_bez_obyazatelnogo_polia_http(client):
    r = client.post("/expense-requests", json={
        "id": "e1", "department": "sales",
    })
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)



def test_bityi_json_http(client):
    r = client.post(
        "/expense-requests",
        content="{bad json",
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 422



def test_nevalidnyi_id_pattern_http(client):
    r = client.post("/expense-requests", json={
        "id": "bad id!", "department": "sales", "amount": 100,
    })
    assert r.status_code == 422



def test_nevalidnyi_status_patch_http(client):
    client.post("/expense-requests", json={
        "id": "e1", "department": "sales", "amount": 100,
    })
    r = client.patch("/expense-requests/e1", json={"status": "maybe"})
    assert r.status_code == 422