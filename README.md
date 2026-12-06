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

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
GENVM_VERSION=v0.6.0-rc19 python -m pytest tests/direct -q
