---
status: accepted
date: 2026-11-30
---

# A value of a price factor multiplies the token prices of its row

The price of an agent output depends on its token usage, its request counts, and its price factors (ADR 0024). A
provider publishes a price per million tokens for each token category of a model and a price per request for each
request type; a value of a price factor, such as a fast speed mode or a region of residency, changes every token price
of the model by one factor, and the factors of two values stack. Some models have other prices when the input of a
response is above a threshold. Therefore a row of the price table holds, for one provider and one model from a date,
absolute prices for its token categories and request types, and a price multiplier for each value of a price factor
that it prices; the multipliers of the values of one agent output multiply each other and apply to every token price of
the row. A threshold of input length is a second row of the same model, which applies above its threshold.

## Considered Options

- **Conditional rows with absolute prices**, where the most specific row that matches the factor values applies: a row
  for each combination of values, or a stacking rule anyway.
- **An absolute key for each token category and each value of a price factor**: many keys for each row, no way to say
  how two values combine, and no way to express a threshold of input length.

## Consequences

- A row needs one line for each model; a combination of values needs no extra row, as the provider publishes it.
- A value that does not change the price needs the multiplier 1 in the row, or the cost of every output with that value
  is unknown: the rows that ship with the program give it for the values that occur.
- A price factor that changes token categories by different amounts cannot be expressed with one multiplier; a
  multiplier for each token category could be added later without breaking anything.
- Rows that a person writes in this form are hard to change later, so the form is a contract of the person
  configuration and of `config add price`.
