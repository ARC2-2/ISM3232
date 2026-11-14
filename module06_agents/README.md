## Appointment Assistant Mini-Project

I built an appointment helper for a wellness clinic that lets clients check available consultation times. The assistant runs on basic Python keyword matching and dictionary lookups rather than a live language model. If someone asks to book, reschedule, or cancel a slot, the bot sends them straight to the front desk because modifying appointments needs actual calendar permissions and human confirmation. Requests that fall outside basic scheduling also get a fallback message since the bot only knows how to check days against its schedule tool. If this program ran on live customer data, an issue would be race conditions where two clients try to claim the exact same open slot at the same time without database locking.

## Week 12 Upgrade

In Week 12, I upgraded the appointment helper so that the language model chooses tools dynamically while passing all tool invocations through a guarded toolbox. 
The assistant handled scheduling inquiries well, correctly calling `check_open_slots` when asked "What times are open on Monday?" and generated a natural response. 
The toolbox door successfully refused a hallucinated booking detail when I asked "Please book Monday at 9:00 AM" without giving my name. The model tried to invoke `request_booking` with "Jane Doe", but the guardrail intercepted it and prompted me for my real name. In the queue, booking requests now wait with a "waiting" status until front-desk staff explicitly approve them.
To prevent premature tool calls, I added an explicit greeting instruction ("If the client only says hello, greet them and ask how you can help") because otherwise the model would eagerly check Monday's schedule upon a simple "hello".
