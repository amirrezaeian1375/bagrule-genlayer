"""Direct Mode tests for BagRule.

Test-only compatibility shim: genlayer-test 0.30.x auto-parses mocked JSON
strings, while the GenVM v0.4 SDK expects response_format='json' replies as
text. The shim preserves mock text as the live host does; it does not alter
the contract.
"""
import json

from gltest.direct import wasi_mock
from gltest.direct.wasi_mock import MockNotFoundError


def _handle_llm_request_v04(vm, data):
    prompt = data.get("prompt", "")
    response = vm._match_llm_mock(prompt)
    if response is not None:
        return {"ok": response}
    if getattr(vm, "_strict_mock_mode", False):
        registered = [pattern.pattern for pattern, _ in vm._llm_mocks]
        raise MockNotFoundError(
            f"[strict] No LLM mock for prompt: {prompt[:100]}...\n"
            f"  Registered: {registered or '(none)'}"
        )
    live_handler = getattr(vm, "_live_llm_handler", None)
    if live_handler is not None:
        return live_handler(data)
    registered = [pattern.pattern for pattern, _ in vm._llm_mocks]
    raise MockNotFoundError(
        f"No LLM mock for prompt: {prompt[:100]}...\n"
        f"  Registered: {registered or '(none)'}"
    )


wasi_mock._handle_llm_request = _handle_llm_request_v04


def deploy_with_policy(direct_vm, direct_deploy, direct_alice):
    direct_vm.sender = direct_alice
    contract = direct_deploy("contracts/bagrule.py")
    contract.set_policy("Test Air", "https://airline.example/baggage")
    return contract


def mock_extraction(direct_vm, limits):
    page = "Cabin bag maximum dimensions are 55 x 40 x 23 cm and maximum weight is 8 kg."
    direct_vm.mock_web(
        r".*airline[.]example/baggage.*",
        {"status": 200, "body": page},
    )
    direct_vm.mock_llm(
        r".*You extract carry-on baggage rules.*",
        json.dumps({
            "applicable": True,
            "max_height_cm": limits[0],
            "max_width_cm": limits[1],
            "max_depth_cm": limits[2],
            "max_weight_kg": limits[3],
            "quote": "Cabin bag maximum dimensions are 55 x 40 x 23 cm and maximum weight is 8 kg.",
        }),
    )


def test_allowed_case_is_consensus_stored(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    mock_extraction(direct_vm, (55, 40, 23, 8))
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    record = json.loads(contract.get_result(result_id))
    assert record["verdict"] == "ALLOWED"
    assert record["published_limits"]["height_cm"] == 55
    assert contract.get_result_count() == 1
    assert direct_vm.run_validator() is True


def test_oversize_case_rejected_by_deterministic_math(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    mock_extraction(direct_vm, (55, 40, 23, 8))
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 56, 35, 20, 7000)
    record = json.loads(contract.get_result(result_id))
    assert record["verdict"] == "NOT_ALLOWED"


def test_validator_rejects_different_limits(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    mock_extraction(direct_vm, (55, 40, 23, 8))
    contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    direct_vm.clear_mocks()
    mock_extraction(direct_vm, (54, 40, 23, 8))
    assert direct_vm.run_validator() is False


def test_web_render_exception_returns_unclear(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    direct_vm._strict_mock_mode = True
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    record = json.loads(contract.get_result(result_id))
    assert record["verdict"] == "UNCLEAR"
    assert direct_vm.run_validator() is True


def test_llm_exception_returns_unclear(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    direct_vm.mock_web(
        r".*airline[.]example/baggage.*",
        {
            "status": 200,
            "body": "Cabin bag maximum dimensions are 55 x 40 x 23 cm and maximum weight is 8 kg.",
        },
    )
    direct_vm._strict_mock_mode = True
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    assert json.loads(contract.get_result(result_id))["verdict"] == "UNCLEAR"
    assert direct_vm.run_validator() is True


def test_empty_policy_page_returns_unclear_without_llm(
    direct_vm, direct_deploy, direct_alice
):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    direct_vm.mock_web(
        r".*airline[.]example/baggage.*",
        {"status": 200, "body": ""},
    )
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    record = json.loads(contract.get_result(result_id))
    assert record["verdict"] == "UNCLEAR"
    assert record["published_limits"] == {
        "height_cm": 0,
        "width_cm": 0,
        "depth_cm": 0,
        "weight_kg": 0,
    }
    assert direct_vm.run_validator() is True


def test_fabricated_quote_fails_closed(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    direct_vm.mock_web(
        r".*airline[.]example/baggage.*",
        {
            "status": 200,
            "body": "Cabin bag maximum dimensions are 55 x 40 x 23 cm and maximum weight is 8 kg.",
        },
    )
    direct_vm.mock_llm(
        r".*You extract carry-on baggage rules.*",
        json.dumps({
            "applicable": True,
            "max_height_cm": 55,
            "max_width_cm": 40,
            "max_depth_cm": 23,
            "max_weight_kg": 8,
            "quote": "A fabricated policy quote",
        }),
    )
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    assert json.loads(contract.get_result(result_id))["verdict"] == "UNCLEAR"
    assert direct_vm.run_validator() is True


def test_ambiguous_policy_fails_closed(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    direct_vm.mock_web(
        r".*airline[.]example/baggage.*",
        {
            "status": 200,
            "body": "The allowance depends on your ticket. Contact the airline.",
        },
    )
    direct_vm.mock_llm(
        r".*You extract carry-on baggage rules.*",
        json.dumps({
            "applicable": False,
            "max_height_cm": 0,
            "max_width_cm": 0,
            "max_depth_cm": 0,
            "max_weight_kg": 0,
            "quote": "",
        }),
    )
    result_id = contract.evaluate_bag("CABIN_BAG", "Economy", 50, 35, 20, 7000)
    assert json.loads(contract.get_result(result_id))["verdict"] == "UNCLEAR"


def test_non_owner_cannot_register_policy(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    direct_vm.sender = direct_alice
    contract = direct_deploy("contracts/bagrule.py")
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("Only the deployer"):
        contract.set_policy("Test Air", "https://airline.example/baggage")


def test_policy_is_immutable(direct_vm, direct_deploy, direct_alice):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    with direct_vm.expect_revert("already locked"):
        contract.set_policy("Other Air", "https://other.example/baggage")


def test_rejects_non_https_and_local_urls(
    direct_vm, direct_deploy, direct_alice
):
    direct_vm.sender = direct_alice
    contract = direct_deploy("contracts/bagrule.py")
    with direct_vm.expect_revert("public HTTPS"):
        contract.set_policy("Test Air", "http://airline.example/baggage")
    with direct_vm.expect_revert("public HTTPS"):
        contract.set_policy("Test Air", "https://localhost/private")


def test_invalid_dimensions_rejected_before_model_call(
    direct_vm, direct_deploy, direct_alice
):
    contract = deploy_with_policy(direct_vm, direct_deploy, direct_alice)
    with direct_vm.expect_revert("Dimensions"):
        contract.evaluate_bag("CABIN_BAG", "Economy", 0, 35, 20, 7000)
