# Design from the call, not the whiteboard

From [The Resourceful Engineer](https://resourcefulengineer.com/?utm_source=fde-recipes).

An interview question hands you the requirements. A customer doesn't. Every constraint in
your design should trace back to something someone said, or something you found in their
systems. If a line of your design has no source, ask where it came from.

Write it as a table before you write code:

| What we found | Who said it | What it means for the design |
|---|---|---|
| Tenants don't have job numbers | Leena | Look up by WhatsApp number |
| The lookup returns the whole building | Leena, and the raw response | Filter to the caller's phone before anything reaches the model |
| Technicians' notes are in every record | The raw response | Allow-list the fields a tenant may see |
| Leaks and lifts need a person in ten minutes | Leena | Route emergencies before the model answers anything |
| The system crawls 8 to 9 every morning | Leena | A short timeout and an honest "I'll message you back" |
| Half the messages are Arabic | Leena | Reply in the tenant's language |
| Nobody owns it after go-live | Khalid | Name an owner before go-live, or don't go live |

Then the usual parts of a system design, each one answered from the table: the request
path, the data and who may see it, the numbers (volume, cost, latency), the evals, the
failure modes, and the rollout. The table is what makes it this customer's design and not
a generic one.
