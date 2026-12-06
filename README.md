# BagRule Receipt

BagRule Receipt is a GenLayer Intelligent Contract that checks whether a declared cabin bag fits baggage limits extracted from an airline policy page.

The contract uses a nondeterministic path to retrieve and interpret the policy page. Contract code compares the extracted limits with the submitted bag dimensions and weight. Validators independently review the decision-bearing fields before a receipt is stored.

## How it works

1. Deploy `contracts/bagrule.py` with no constructor arguments.
2. The deployer registers an airline and policy URL once by calling `set_policy(airline, policy_url)`. The policy URL is then locked.
3. Call `evaluate_bag(...)` with the bag type, fare class, dimensions in centimetres, and weight in grams.
4. Read the stored receipt with `get_result(result_id)`.

Supported bag types:

- `CABIN_BAG`
- `PERSONAL_ITEM`

Possible results:

- `ALLOWED`: the declared bag fits the extracted limits.
- `NOT_ALLOWED`: at least one measurement exceeds an extracted limit.
- `UNCLEAR`: the policy page does not establish an applicable rule, or the available extraction cannot be verified.

## Local development and tests

Use Python 3.12 or newer. Run these commands from the repository root:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-dev.txt
    GENVM_VERSION=v0.6.0-rc19 python -m pytest tests/direct -q

The Direct Mode suite contains twelve tests. It uses mocked web pages and model responses. These tests exercise contract logic locally; they do not prove live web access or real validator consensus.

The AST checks in `genvm-lint check contracts/bagrule.py` passed. Full SDK validation did not complete because the linter could not find the GenVM v0.4 runner in the archive format it expected.

## Limits

- The deployer supplies the airline name and policy URL. Basic HTTPS formatting is checked, but the contract does not prove that the URL belongs to the named airline.
- The contract stores the policy URL and a supporting quote, not a full policy snapshot or page digest. The page may change after an evaluation.
- The extraction prompt expects dimensions in whole centimetres and policy weight limits in whole kilograms. Complex exceptions may return `UNCLEAR`.
- A result applies only to the submitted bag and the policy content available during evaluation. It is not a boarding guarantee, an airline decision, or legal advice.
- The current Studio deployment and transaction results are recorded separately in `EVIDENCE.md`.
