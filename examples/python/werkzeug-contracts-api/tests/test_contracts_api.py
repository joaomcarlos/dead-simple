from __future__ import annotations

from typing import Any

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

from app.routes import contracts
from app.routing import create_app


@pytest.fixture
def client() -> Client:
    return Client(create_app(), Response)


def new_contract(**overrides: Any) -> dict[str, object]:
    payload: dict[str, object] = {
        "customer_id": "cus_42",
        "title": "Annual support",
        "value_cents": 240_000,
        "effective_on": "2026-08-01",
    }
    payload.update(overrides)
    return payload


def create_contract(client: Client, **overrides: Any) -> dict[str, object]:
    response = client.post("/contracts", json=new_contract(**overrides))
    assert response.status_code == 201
    return response.get_json()


def test_contracts_module_facade_accepts_plain_data() -> None:
    command = contracts.parse_new_contract(new_contract())
    service = contracts.create_contracts_service()

    output = contracts.contract_output(service.create_contract(command))

    assert output["id"] == "ctr_0001"
    assert output["title"] == "Annual support"
    assert "ContractStore" not in contracts.__all__


def test_contracts_start_empty(client: Client) -> None:
    response = client.get("/contracts")

    assert response.status_code == 200
    assert response.get_json() == {"count": 0, "items": []}


def test_create_then_view_contract(client: Client) -> None:
    created = create_contract(client)

    assert created == {
        "id": "ctr_0001",
        "customer_id": "cus_42",
        "title": "Annual support",
        "value_cents": 240_000,
        "effective_on": "2026-08-01",
        "status": "active",
        "cancellation_reason": None,
        "revision": 1,
    }
    assert client.get("/contracts/ctr_0001").get_json() == created


def test_list_preserves_creation_order_and_allocates_deterministic_ids(
    client: Client,
) -> None:
    create_contract(client, customer_id="cus_a")
    create_contract(client, customer_id="cus_b", title="Implementation")

    payload = client.get("/contracts").get_json()

    assert payload["count"] == 2
    assert [item["id"] for item in payload["items"]] == ["ctr_0001", "ctr_0002"]
    assert [item["customer_id"] for item in payload["items"]] == ["cus_a", "cus_b"]


def test_edit_contract_reports_changes_and_increments_revision(client: Client) -> None:
    create_contract(client)

    response = client.patch(
        "/contracts/ctr_0001",
        json={"title": "Annual priority support", "value_cents": 300_000},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["changed_fields"] == ["title", "value_cents"]
    assert payload["contract"]["title"] == "Annual priority support"
    assert payload["contract"]["value_cents"] == 300_000
    assert payload["contract"]["revision"] == 2


def test_edit_with_same_value_is_a_deterministic_no_op(client: Client) -> None:
    create_contract(client)

    payload = client.patch(
        "/contracts/ctr_0001", json={"title": "Annual support"}
    ).get_json()

    assert payload["changed_fields"] == []
    assert payload["contract"]["revision"] == 1


def test_cancel_contract_and_reject_later_mutations(client: Client) -> None:
    create_contract(client)

    cancelled = client.post(
        "/contracts/ctr_0001/cancel",
        json={"reason": "Customer consolidated vendors"},
    )

    assert cancelled.status_code == 200
    assert cancelled.get_json()["status"] == "cancelled"
    assert (
        cancelled.get_json()["cancellation_reason"]
        == "Customer consolidated vendors"
    )
    assert cancelled.get_json()["revision"] == 2

    edit = client.patch("/contracts/ctr_0001", json={"title": "Reopen"})
    assert edit.status_code == 409
    assert edit.get_json()["error"]["code"] == "cancelled_contract_cannot_be_edited"

    cancel_again = client.post(
        "/contracts/ctr_0001/cancel", json={"reason": "Again"}
    )
    assert cancel_again.status_code == 409
    assert cancel_again.get_json()["error"]["code"] == "contract_already_cancelled"


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ({}, "'customer_id' must be a non-empty string."),
        (new_contract(value_cents=True), "'value_cents' must be a positive integer."),
        (new_contract(effective_on="08/01/2026"), "'effective_on' must use YYYY-MM-DD format."),
        (new_contract(extra="nope"), "Unknown field(s): extra."),
    ],
)
def test_create_validates_input(
    client: Client, payload: dict[str, object], message: str
) -> None:
    response = client.post("/contracts", json=payload)

    assert response.status_code == 400
    assert response.get_json() == {
        "error": {"code": "invalid_contract_input", "message": message}
    }


def test_rejects_non_json_requests(client: Client) -> None:
    response = client.post("/contracts", data="not json", content_type="text/plain")

    assert response.status_code == 400
    assert response.get_json()["error"] == {
        "code": "invalid_contract_input",
        "message": "Content-Type must be application/json.",
    }


def test_rejects_malformed_json(client: Client) -> None:
    response = client.post(
        "/contracts", data="{not-json", content_type="application/json"
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == {
        "code": "invalid_contract_input",
        "message": "Request body must contain valid JSON.",
    }


def test_edit_and_cancel_require_meaningful_payloads(client: Client) -> None:
    create_contract(client)

    empty_edit = client.patch("/contracts/ctr_0001", json={})
    empty_reason = client.post("/contracts/ctr_0001/cancel", json={"reason": "  "})

    assert empty_edit.status_code == 400
    assert empty_edit.get_json()["error"]["message"] == (
        "Provide at least one of: title, value_cents, effective_on."
    )
    assert empty_reason.status_code == 400
    assert empty_reason.get_json()["error"]["message"] == (
        "'reason' must be a non-empty string."
    )


def test_returns_stable_errors_for_missing_contract_route_and_method(
    client: Client,
) -> None:
    missing_contract = client.get("/contracts/ctr_9999")
    missing_route = client.get("/does-not-exist")
    wrong_method = client.delete("/contracts")

    assert missing_contract.status_code == 404
    assert missing_contract.get_json()["error"]["code"] == "contract_not_found"
    assert missing_route.status_code == 404
    assert missing_route.get_json()["error"]["code"] == "route_not_found"
    assert wrong_method.status_code == 405
    assert wrong_method.get_json()["error"]["code"] == "method_not_allowed"
    assert {"GET", "HEAD", "POST"} <= set(wrong_method.headers["Allow"].split(", "))
