# Claude Guidance For FinFlow

Use this file when working with the Anthropic categorization flow or when extending finance logic that touches AI-assisted transaction labeling.

## Purpose

Claude is used for transaction categorization only. It should help classify a transaction into one approved category and provide a short explanation. It is not the source of truth for balances, budgets, or persistence rules.



## Allowed Categories

Claude responses must stay within this exact list:

- `housing`
- `food`
- `transport`
- `utilities`
- `health`
- `entertainment`
- `shopping`
- `education`
- `income`
- `transfer`
- `savings`
- `other`

## Required Output Shape

Claude should effectively return JSON with:

```json
{
  "category": "food",
  "confidence": 0.84,
  "reasoning": "Short explanation"
}
```

Rules:

- `category` must be one of the approved values.
- `confidence` must be between `0` and `1`.
- `reasoning` should be short, plain English, and useful to the UI.

## Product Constraints

- Never return invented categories.
- Never change account balances or budgets.
- Never bypass server validation.
- AI categorization is optional and best-effort.
- If Claude fails, the backend must fall back gracefully.

## Backend Behavior In This Project

The live endpoint is [ai.py](/C:/Users/nehag/OneDrive/Documents/Playground/backend/app/api/ai.py).

Current behavior:

- Validates the request with Pydantic first.
- Uses `ANTHROPIC_API_KEY` when present.
- Calls Anthropic with a constrained system prompt.
- Parses JSON output.
- Falls back to a deterministic heuristic classifier if Anthropic is unavailable or returns unusable output.

## Prompting Guidance

When updating the prompt:

- Prefer precision over creativity.
- Ask for one category only.
- Require raw JSON only.
- Keep the allowed categories in the system prompt.
- Keep temperature low for stable classifications.

## Good Inputs

- Description: `"Uber trip to airport"`, Merchant: `"Uber"`
- Description: `"Monthly salary"`, Merchant: `"Acme Payroll"`
- Description: `"Electric and water bill"`, Merchant: `"City Utilities"`

## Expected Labels

- Uber, gas, parking, transit: `transport`
- Payroll, salary, invoice paid: `income`
- Rent, mortgage, landlord: `housing`
- Grocery store, cafe, restaurant: `food`
- Internal transfer, moved funds: `transfer`

## Safety Notes

- Treat Claude output as advisory, not authoritative truth.
- Keep API timeouts and failure handling defensive.
- Preserve the heuristic fallback path for local development and tests.

## Verification

Run from [backend](/C:/Users/nehag/OneDrive/Documents/Playground/backend):

```bash
python -m py_compile app/api/ai.py
python -c "from app import create_app; app=create_app('testing'); client=app.test_client(); response=client.post('/api/ai/categorize', json={'description':'Uber trip to airport','merchant':'Uber','amount':'24.50'}); print(response.status_code); print(response.get_json())"
```
