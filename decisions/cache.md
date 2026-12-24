# Can we cache a product price?

A shopper sees a £40 jacket. At checkout the price is £50. Both screens are fast. Which price did the shopper agree to pay?

## Decide how fresh each answer must be

| Screen | Starting choice | Reason |
| --- | --- | --- |
| Product description | Cache with an expiry | A short delay in a copy edit is usually harmless. |
| Product listing | Cache only within an agreed freshness window | A stale price may lead to abandoned baskets. |
| Final checkout | Validate against the current quote or an agreed price lock | The customer needs to confirm the amount before being charged. |

## Before adding a cache

Measure repeated reads and slow queries. Check whether an index solves the problem. If you still need a cache, define the key, expiry and invalidation rules. Include currency and customer-specific pricing context where relevant.

## Try a failure test

Warm the cache, change a price, then disable invalidation. Run checkout before expiry. Verify that the app honours a valid quote or shows the revised total for confirmation before payment.

**Review question:** If the cache disappears, can the database absorb the extra requests?

[Record your decision](../templates/decision.md) · [Back to the library](../README.md)
