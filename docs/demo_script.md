# Two-minute demo script

Use synthetic data only. Book with today's date, because the secondary address
can only be confirmed on the delivery day.

1. **Book (Customer tab):** enter a name, a primary address, and a secondary
   address. Tick the consent box and click Book delivery. Say that the secondary
   address is optional and needs consent.
2. **Confirm (Customer tab):** pick the booking and click Confirm secondary
   address for today. Say that the customer must confirm on the day itself.
3. **Missed primary (Dispatch tab):** choose the booking, address "primary",
   outcome "not_available", and save. Point out that the next attempt goes to the
   confirmed secondary address.
4. **Missed secondary (Dispatch tab):** choose address "secondary", outcome
   "not_available", and save. The order becomes lost. Say that a person decides any refund.
5. **Exception review (Exception review tab):** enter the delivery ID and a reason,
   upload a PDF or image, add a decision note, and record the review. Say that
   the uploaded file is checked for type and size, but a person judges whether it is genuine.
6. **Messages (bottom of Customer tab):** show the simulated WhatsApp messages
   produced by each step. Say that nothing is sent to a real phone.

Close with the limits: synthetic data, no real courier or messaging integrations,
and the LLM helpers are off by default.
