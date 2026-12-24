# Should search become a separate service?

A shop has three modules in one application: search, checkout and billing. Search changes every week. Billing rarely changes. Is that enough reason to split them?

## Start with a boundary

Keep the modules in one deployment while the team can test and release them together. Give search a small public interface. Prevent checkout from reading search tables directly. You can test this boundary before adding a network call.

## What could change the decision?

- **Release delays.** Search changes repeatedly wait for an unrelated billing release. Check release history for actual delays.
- **Different resource needs.** Search traffic forces you to scale the entire application. Compare the extra hosting cost with the cost of operating a service.
- **Failure isolation.** A search outage must leave checkout available. Test whether a separate process really isolates the failure, especially if both share a database.

## What would splitting cost?

A remote search call needs a timeout and a fallback. A stale search index may show an unavailable product. Checkout must validate price and stock against their authoritative sources.

**Review question:** If search goes offline mid-purchase, can a customer still buy what is already in their basket?

[Record your decision](../templates/decision.md) · [Back to the library](../README.md)
