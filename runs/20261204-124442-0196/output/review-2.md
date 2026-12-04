REVISE

In the supplied `build-2.py` source, the earlier feedback is addressed: `play_drive` checks `yards_to_goal <= 0` immediately after each play and now says “You cross the goal line. Touchdown!” Reproducing the prior case—controlled Run gains of 4, 4, and 4 yards—now gets accurate overshoot feedback. Source inspection also confirms Run gains use `randint(1, 4)`, completed Pass gains use `randint(3, 8)`, and `random() < 0.5` selects the incomplete branch. Invalid choices retry; a fourth-play touchdown returns before the loss message; four non-scoring plays end the drive; replay calls `play_drive` again, resetting distance to 10.

I can’t approve the QA result as requested: the workspace contains no candidate file, and command execution was denied, so I couldn’t run the controlled-input tests or calculate a hash for the exact artifact. The supplied syntax-check result says it passed, but that is not a fresh check.
