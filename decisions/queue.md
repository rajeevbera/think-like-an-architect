# Should checkout wait for the receipt?

**Decision:** Return the order number after the order and its receipt request are safely stored. Send the receipt in the background.

![Checkout and background email flow](../assets/checkout.png)

## Where to draw the line

The customer needs to know whether the order was accepted. A delayed receipt is acceptable in this example. If a customer needs a one-time code to continue, waiting for delivery becomes part of the user journey.

## What if something fails?

| Failure | Design response |
| --- | --- |
| The database transaction fails after payment succeeds | Reconcile with the payment provider using the original payment reference. Avoid a second charge. |
| The process crashes after saving the order | A worker picks up the durable receipt request when it restarts. |
| The email provider accepts the message but the response is lost | Reuse a stable request ID if the provider supports idempotency. Otherwise handle the risk of duplicate delivery. |
| The provider remains unavailable | Back off between retries, cap attempts and alert on old pending jobs. Provide a way to replay failures. |

## What would I measure?

Track checkout latency, the age of the oldest pending receipt and duplicate deliveries. Agree on a maximum acceptable delay with support.

**Review question:** Who will notice a failed receipt before the customer complains?

[Record your decision](../templates/decision.md) · [Back to the library](../README.md)
