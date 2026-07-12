import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routes.contracts.storage import repository

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_repository() -> None:
    repository.reset()


def new_contract(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "customer_id": "customer_42",
        "title": "Annual support",
        "value_cents": 250_000,
        "currency": "eur",
        "external_reference": "crm-2026-0042",
    }
    payload.update(overrides)
    return payload


def test_contract_lifecycle() -> None:
    create_response = client.post("/contracts", json=new_contract())

    assert create_response.status_code == 201
    created = create_response.json()
    assert created == {
        "id": "contract_0001",
        "customer_id": "customer_42",
        "title": "Annual support",
        "value_cents": 250_000,
        "currency": "EUR",
        "external_reference": "crm-2026-0042",
        "status": "active",
        "cancellation_reason": None,
        "revision": 1,
    }

    view_response = client.get("/contracts/contract_0001")
    assert view_response.status_code == 200
    assert view_response.json() == created

    edit_response = client.patch(
        "/contracts/contract_0001",
        json={"title": "Premium annual support", "value_cents": 275_000},
    )
    assert edit_response.status_code == 200
    assert edit_response.json()["changed_fields"] == ["title", "value_cents"]
    assert edit_response.json()["contract"]["revision"] == 2

    list_response = client.get("/contracts")
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1
    assert list_response.json()["items"][0]["title"] == "Premium annual support"

    cancel_response = client.post(
        "/contracts/contract_0001/cancel",
        json={"reason": "Customer moved to a monthly plan"},
    )
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"
    assert cancel_response.json()["cancellation_reason"] == (
        "Customer moved to a monthly plan"
    )
    assert cancel_response.json()["revision"] == 3


def test_ids_and_list_order_are_deterministic() -> None:
    first = client.post(
        "/contracts", json=new_contract(external_reference="first")
    ).json()
    second = client.post(
        "/contracts", json=new_contract(external_reference="second")
    ).json()

    assert (first["id"], second["id"]) == ("contract_0001", "contract_0002")
    assert [item["id"] for item in client.get("/contracts").json()["items"]] == [
        "contract_0001",
        "contract_0002",
    ]


def test_unknown_contract_returns_not_found() -> None:
    response = client.get("/contracts/contract_9999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Contract 'contract_9999' was not found"}


def test_duplicate_external_reference_returns_conflict() -> None:
    client.post("/contracts", json=new_contract())

    response = client.post("/contracts", json=new_contract())

    assert response.status_code == 409
    assert response.json() == {
        "detail": "External reference 'crm-2026-0042' is already in use"
    }


def test_cancelled_contract_cannot_be_edited_or_cancelled_again() -> None:
    client.post("/contracts", json=new_contract())
    client.post("/contracts/contract_0001/cancel", json={"reason": "Project ended"})

    edit_response = client.patch(
        "/contracts/contract_0001", json={"title": "New title"}
    )
    cancel_response = client.post(
        "/contracts/contract_0001/cancel", json={"reason": "Another reason"}
    )

    assert edit_response.status_code == 409
    assert cancel_response.status_code == 409
    assert edit_response.json() == {
        "detail": "Contract 'contract_0001' is already cancelled"
    }


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"customer_id": "", "title": "Support", "value_cents": 10, "currency": "EUR"},
        {
            "customer_id": "customer",
            "title": "Support",
            "value_cents": -1,
            "currency": "EUR",
        },
        {
            "customer_id": "customer",
            "title": "Support",
            "value_cents": 10,
            "currency": "EURO",
        },
    ],
)
def test_invalid_new_contract_is_rejected(payload: dict[str, object]) -> None:
    assert client.post("/contracts", json=payload).status_code == 422


def test_empty_edit_is_rejected() -> None:
    client.post("/contracts", json=new_contract())

    response = client.patch("/contracts/contract_0001", json={})

    assert response.status_code == 422


def test_null_edit_is_rejected() -> None:
    client.post("/contracts", json=new_contract())

    response = client.patch("/contracts/contract_0001", json={"title": None})

    assert response.status_code == 422


def test_edit_openapi_marks_fields_optional_but_not_nullable() -> None:
    schema = app.openapi()["components"]["schemas"]["EditContract"]

    assert "required" not in schema
    for property_schema in schema["properties"].values():
        assert {"type": "null"} not in property_schema.get("anyOf", [])
