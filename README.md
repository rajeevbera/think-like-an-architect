![Think Like an Architect by Rajeev Bera](assets/banner.png)

# Think Like an Architect

A practical library for developers who need to choose a design and explain it in a review.

**Start with a decision.** What does the user need right now? What can fail? What would make you change your mind?

| Decision | Start here | Reconsider when |
| --- | --- | --- |
| [Monolith or microservices?](decisions/services.md) | Keep business areas in separate modules. | A team needs to deploy or scale one area independently. |
| [Direct call or queue?](decisions/queue.md) | Return the result the customer needs immediately. | A slow or unreliable dependency can finish later. |
| [Database or cache?](decisions/cache.md) | Measure the database query first. | Repeated reads are expensive and you know how stale the result can be. |

[Get the free illustrated PDF by email](https://rajeevbera.com/guide) · [Watch on YouTube](https://www.youtube.com/@RajeevBera) · [Copy the decision template](templates/decision.md)

## A design review in 60 seconds

A customer pays for a pair of shoes. The order is saved. The email service times out. **What should checkout show?**

![Save the order and receipt job together, return the order number and send the receipt in the background.](assets/checkout.png)

Show the order number. Save the receipt request in the same transaction as the order so a crash cannot leave a saved order with no request to send its receipt.

That choice creates a new responsibility. Someone needs to notice when the oldest unsent receipt has been waiting too long. [Read the failure cases and trade-offs](decisions/queue.md).

## Latest articles

<!-- posts:start -->
- 25 Dec 2026 · <a href="https://rajeevbera.com/think-like-an-architect">Think Like an Architect: My 2027 Goal</a>

## Browse by topic

- [Software Architecture (1)](articles/README.md#topic-software-architecture)

[Full index (1 article)](articles/README.md)
<!-- posts:end -->

## Use this in your next review

Copy the [one-page template](templates/decision.md) into your project. Bring one alternative and one failure case. Finish the discussion by agreeing on the evidence that would make you revisit the decision.

Written by [Rajeev Bera](https://rajeevbera.com/about). [Suggest a decision to cover](https://rajeevbera.com/contact).
