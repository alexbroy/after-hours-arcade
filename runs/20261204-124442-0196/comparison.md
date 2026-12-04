**Both builds meet the gameplay brief.** Each starts a single player 10 yards from the end zone, allows four downs, and shows the down and distance before each play. Both are offline, single-file Python 3 implementations that use only the standard library.

| Requirement | Baseline | Approved team build |
|---|---|---|
| Run gains 1–4 yards | `random.randint(1, 4)` | `rng.randint(1, 4)` |
| Pass is 50% incomplete, otherwise gains 3–8 yards | One of two equally likely outcomes is incomplete. Completions use `randint(3, 8)`. | A draw below `0.5` is incomplete. Completions use `randint(3, 8)`. |
| Score immediately or lose after four plays | Checks for zero or fewer yards remaining after every play and returns on a touchdown. Reports a turnover after four unsuccessful plays. | Same scoring and stop conditions. Distinguishes reaching the goal line exactly from crossing it. |
| Explain outcomes and retry invalid input | Reports the play result and loops on invalid input before resolving the play. | Does the same and also reports the remaining distance after each non-scoring play. |
| Offer a fresh drive | Prompts for replay and resets the distance and downs on every drive. | Same. |

**Tradeoff.** The baseline is more forgiving at the prompt. It accepts `Run`, `Pass`, `Yes`, and `No` as well as their initials, explains the odds at startup, and handles Ctrl-C cleanly. The team build accepts initials only, gives more specific feedback during the drive, and takes an explicit random number generator so tests can control play outcomes.

The supplied QA report records passes for the team build’s gain endpoints, pass threshold, invalid-input retry, exact fourth-down touchdown, overshoot, fourth-down loss, and replay. Its Ctrl-D transcript also confirms a clear cancellation message and clean exit. The baseline earns equal credit for the core mechanics based on the supplied source. The reported test passes apply to the team build.
