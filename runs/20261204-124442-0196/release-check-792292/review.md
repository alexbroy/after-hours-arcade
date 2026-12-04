REVISE

For candidate SHA-256 `7fcb696bb940010332f50f3ecb9ba74dfa46881f6f3bd2968a236fd5d16fb31f`, the supplied scripted-test results report all listed gameplay checks passing. Source inspection supports them: `resolve_play` uses the stated gain bounds and pass threshold; `play_drive` checks for a touchdown before ending the drive; and replay calls `play_drive` again. I did not execute those tests myself.

**Improvement:** Make an early end-of-input clear to the player. Reproduce by starting the game and pressing Ctrl-D at the Run/Pass prompt. The `EOFError` handler prints only a blank line, then “Thanks for playing!”; it doesn’t say the drive was interrupted. Add a brief message such as “Input ended; drive cancelled.”
