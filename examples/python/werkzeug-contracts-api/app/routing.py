"""HTTP composition root for the contracts API."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, cast

from werkzeug.exceptions import BadRequest, HTTPException, MethodNotAllowed, NotFound
from werkzeug.routing import Map, Rule
from werkzeug.wrappers import Request, Response

from app.routes.contracts import (
    CancelledContractCannotBeEdited,
    ContractAlreadyCancelled,
    ContractNotFound,
    ContractsError,
    ContractsService,
    InvalidContractInput,
    contract_edit_output,
    contract_list_output,
    contract_output,
    create_contracts_service,
    parse_cancel_contract,
    parse_edit_contract,
    parse_new_contract,
)

Handler = Callable[..., Response]


def json_response(payload: object, status: int = 200) -> Response:
    """Create a JSON response with the example's common defaults."""

    response = Response(response=None, status=status, content_type="application/json")
    response.set_data(_json_dumps(payload))
    return response


def _json_dumps(payload: object) -> str:
    # Keeping JSON encoding here makes the transport boundary explicit while
    # producing compact, deterministic output for clients and tests.
    import json

    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def _request_json_object(request: Request) -> dict[str, object]:
    """Decode the HTTP body before it crosses the capability boundary."""

    if not request.is_json:
        raise InvalidContractInput("Content-Type must be application/json.")
    try:
        payload: object = request.get_json()
    except BadRequest as error:
        raise InvalidContractInput("Request body must contain valid JSON.") from error
    if not isinstance(payload, dict):
        raise InvalidContractInput("Request body must be a JSON object.")
    return cast(dict[str, object], payload)


def _error_status(error: ContractsError) -> int:
    """Translate capability failures into transport-specific HTTP statuses."""

    if isinstance(error, ContractNotFound):
        return 404
    if isinstance(
        error,
        (ContractAlreadyCancelled, CancelledContractCannotBeEdited),
    ):
        return 409
    return 400


def create_app(service: ContractsService | None = None) -> Callable[..., Any]:
    """Build an isolated WSGI application.

    Supplying a service is useful for composition in another app. Omitting it
    creates fresh module state, which keeps tests independent.
    """

    service = service or create_contracts_service()
    routes = Map(
        [
            Rule("/contracts", endpoint="list_contracts", methods=["GET"]),
            Rule("/contracts", endpoint="create_contract", methods=["POST"]),
            Rule(
                "/contracts/<string:contract_id>",
                endpoint="get_contract",
                methods=["GET"],
            ),
            Rule(
                "/contracts/<string:contract_id>",
                endpoint="edit_contract",
                methods=["PATCH"],
            ),
            Rule(
                "/contracts/<string:contract_id>/cancel",
                endpoint="cancel_contract",
                methods=["POST"],
            ),
        ]
    )

    def list_contracts(_request: Request) -> Response:
        return json_response(contract_list_output(service.list_contracts()))

    def get_contract(_request: Request, contract_id: str) -> Response:
        return json_response(contract_output(service.get_contract(contract_id)))

    def create_contract(request: Request) -> Response:
        command = parse_new_contract(_request_json_object(request))
        return json_response(
            contract_output(service.create_contract(command)), status=201
        )

    def edit_contract(request: Request, contract_id: str) -> Response:
        command = parse_edit_contract(_request_json_object(request))
        record, changed_fields = service.edit_contract(contract_id, command)
        return json_response(contract_edit_output(record, changed_fields))

    def cancel_contract(request: Request, contract_id: str) -> Response:
        command = parse_cancel_contract(_request_json_object(request))
        return json_response(
            contract_output(service.cancel_contract(contract_id, command))
        )

    handlers: dict[str, Handler] = {
        "list_contracts": list_contracts,
        "get_contract": get_contract,
        "create_contract": create_contract,
        "edit_contract": edit_contract,
        "cancel_contract": cancel_contract,
    }

    @Request.application
    def application(request: Request) -> Response:
        adapter = routes.bind_to_environ(request.environ)
        try:
            endpoint, values = adapter.match()
            return handlers[endpoint](request, **values)
        except ContractsError as error:
            return json_response(
                {"error": {"code": error.code, "message": error.message}},
                status=_error_status(error),
            )
        except MethodNotAllowed as error:
            response = json_response(
                {
                    "error": {
                        "code": "method_not_allowed",
                        "message": "The requested method is not allowed for this resource.",
                    }
                },
                status=405,
            )
            if error.valid_methods:
                response.headers["Allow"] = ", ".join(error.valid_methods)
            return response
        except NotFound:
            return json_response(
                {
                    "error": {
                        "code": "route_not_found",
                        "message": "The requested route was not found.",
                    }
                },
                status=404,
            )
        except HTTPException as error:
            return json_response(
                {"error": {"code": "http_error", "message": error.description}},
                status=error.code or 500,
            )

    return application


application = create_app()
