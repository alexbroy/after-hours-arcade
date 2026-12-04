## Fourth & Goal — Design Handoff

**Controls and odds:** At each play, choose **R** for Run or **P** for Pass; accept upper- or lowercase. Each Run gains 1–4 yards. Each Pass is incomplete 50% of the time; otherwise it gains 3–8 yards. Use a fair random choice within those ranges.

**Turn flow and feedback:** Start each drive at **1st down, 10 yards to goal**. Before every play, display the down and yards to goal, then prompt for a choice. Invalid input gets “Please enter R for Run or P for Pass” and retries on the same down. After a valid play, explain the result: for example, “Run gains 2 yards; 8 yards to goal.” For an incomplete pass, say it gains no yards. Update the distance and down after the outcome. Reaching or passing the goal line is an immediate touchdown, including on the fourth play. If four plays end without a touchdown, display that the drive is over.

**Replay:** After either outcome, ask “Play again? (Y/N).” Y starts a fresh drive at 1st down and 10 yards to goal; N exits.

**Sample fourth-down play:** Display “4th down, 4 yards to goal.” Player chooses P. The pass is complete for 5 yards: “Complete! Pass gains 5 yards—you reach the goal line. Touchdown!” The game offers replay.

**QA checks:**
- **Touchdown on last play:** Enter the fourth play with a short distance to goal; a gain that reaches the goal line must win immediately, not show defeat.
- **Incomplete pass:** A pass rolls incomplete; show no yards gained and advance the down, unless it was the fourth play, in which case show defeat.
- **Invalid input:** Enter an unsupported choice; show the error and retry without changing down or distance.
- **Reset:** After a result, choose Y; verify the next drive starts at 1st down, 10 yards to goal.
