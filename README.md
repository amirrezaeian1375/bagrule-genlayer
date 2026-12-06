# BagRule Receipt

BagRule Receipt is a small GenLayer Intelligent Contract that checks whether a declared cabin bag fits the limits extracted from a registered airline policy page.

The model extracts the applicable baggage limits from the policy text. Contract code compares the bag's dimensions and weight with those limits. Validators independently repeat the extraction and must agree on the decision-bearing fields before the result is stored.

## How it works

1. Deploy `contracts/bagrule.py` with no constructor arguments.
2. The deployer calls `set_policy(airline, policy_url)` once. The policy URL is then locked.
3. Call `evaluate_bag(...)` with the bag type, fare class, dimensions in centimetres, and weight in grams.
4. Read the stored receipt with `get_result(result_id)`.

Supported bag types:

- `CABIN_BAG`
- `PERSONAL_ITEM`

Possible results:

- `ALLOWED`: the declared bag fits the extracted limits.
- `NOT_ALLOWED`: at least one measurement exceeds a limit.
- `UNCLEAR`: the page does not establish an applicable rule, or the model's supporting quote is not present in the fetched page.

A small demo uses four on-chain transactions: deploy, register one policy, then evaluate two bags. Actual transaction fees depend on the selected GenLayer network and its current fee rules.

## Local development and tests

Use Python 3.12 or newer.

Run these commands from the repository root:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-dev.txt
    GENVM_VERSION=v0.6.0-rc19 python -m pytest tests/direct -q

The current Direct Mode suite has nine tests. It uses mocked web pages and model responses. The test file includes a test-only compatibility shim for the JSON mock behavior in `genlayer-test` 0.30.x with the GenVM v0.4 SDK.

These tests exercise the contract locally. They do not prove live web access or real validator consensus.

The AST checks in `genvm-lint check contracts/bagrule.py` passed during development. Full SDK validation did not complete because the current linter did not find the GenVM v0.4 runner in the archive format it expected. This is a tooling limitation, not a completed SDK validation.

## Limits

- The deployer supplies the airline name and policy URL. The contract checks basic HTTPS URL formatting, but does not prove that the page belongs to that airline.
- The contract stores the policy URL and a supporting quote, not a full policy snapshot or page digest. The page may change after an evaluation.
- The current prompt expects dimensions in whole centimetres and policy weight limits in whole kilograms. Complicated exceptions may return `UNCLEAR`.
- A result applies only to the submitted bag and the fetched page. It is not a boarding guarantee, an airline decision, or legal advice.
- No live deployment or Studio evidence has been recorded yet. Verified deployment and transaction evidence will be added after the Studio run.
