# BagRule Receipt

BagRule Receipt is a small GenLayer Intelligent Contract that checks whether a declared cabin bag fits the baggage limits found on a registered airline policy page.

The model extracts the applicable limits from the policy text. The contract then compares the bag's dimensions and weight using deterministic arithmetic. Validators independently repeat the extraction and must agree on the decision-bearing limits before the result is stored.

## Flow

1. Deploy `contracts/bagrule.py` with no constructor arguments.
2. The deployer calls `set_policy(airline, policy_url)` once. The policy URL is then locked.
3. Call `evaluate_bag(...)` with the bag type, fare class, dimensions in centimetres, and weight in grams.
4. Read the stored receipt with `get_result(result_id)`.

Supported bag types:

- `CABIN_BAG`
- `PERSONAL_ITEM`

Results:

- `ALLOWED`: the declared bag fits the extracted limits.
- `NOT_ALLOWED`: at least one declared measurement exceeds a limit.
- `UNCLEAR`: the page does not establish an applicable rule, or the model's quote cannot be found in the fetched page.

A compact demo uses four on-chain transactions: deploy, register one policy, and evaluate two bags. Actual transaction fees depend on the selected GenLayer network and its current fee rules.

## Local tests

Use Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
GENVM_VERSION=v0.6.0-rc19 python -m pytest tests/direct -q
