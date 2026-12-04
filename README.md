[README2.md](https://github.com/user-attachments/files/35893736/README2.md)
# After Hours Arcade

An independent game studio takes small arcade games from a one-paragraph pitch to a playable release. Its first commission is **Fourth & Goal**, an offline football game. The player starts ten yards out, with four chances to score. Runs offer a small guaranteed gain. A completed pass can gain more ground, but an incompletion costs a down.

## Submitted Herdr run

The producer and gameplay developer used Codex. The designer and QA reviewer used GitHub Copilot CLI. The owner supplied one brief. The launcher passed assignments, source and review findings through shared files in one Herdr workspace.

[Owner brief](runs/20261204-124442-0196/request.md) · [Herdr terminals](runs/20261204-124442-0196/terminals.json) · [Role assignments](runs/20261204-124442-0196/tasks/) · [QA change request](runs/20261204-124442-0196/release-check-792292/review.md) · [Final approval](runs/20261204-124442-0196/release-check-8898cd/review-4.md) · [Playtest evidence](runs/20261204-124442-0196/release-check-8898cd/tests-4.txt) · [Single-prompt baseline](runs/20261204-124442-0196/baseline/game.py) · [Comparison](runs/20261204-124442-0196/comparison.md)

Play the approved game from the repository root.

```sh
python3 runs/20261204-124442-0196/output/game.py
```

The live run needed a resumed review after a verdict-format error. The developer revised the input-interruption message, and QA approved build 4 after scripted playtests.

## Team and single-agent results

Both versions implement the four-down drive. The single-agent version accepts full words such as `Run` and `Pass`. The team version uses `R` and `P`, reports the remaining yardage after each non-scoring play, and distinguishes reaching the goal line exactly from crossing it. During review, QA asked the developer to explain what happens when input ends mid-drive. The approved build prints “Input ended. Drive cancelled.” when the player presses Control+D at the play prompt.

To play the single-prompt version from the repository root, run:

```sh
python3 runs/20261204-124442-0196/baseline/game.py
```

## Run your company in Herdr

**Setup.** Have Python 3.9+, the [Herdr terminal tool](https://herdr.dev/tui/docs/install/), [Codex CLI](https://developers.openai.com/codex/cli/), and [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli) available in Terminal. Start each AI CLI once and complete sign-in. The games run offline, while generating new builds requires access to both AI services.

1. Open the project folder in Terminal. The saved owner request in `request.md` is ready to use. You can edit it to issue another small Python game brief.
2. Run `herdr` and leave it open. In a second Terminal window, change to this folder and run `STUDIO_SECOND_TOOL=copilot python3 studio.py start`.
3. Open the **After Hours Arcade** workspace in Herdr. It holds four role terminals and an independent baseline terminal. Each terminal launches its assigned AI CLI for the role's tasks and shows progress. The owner supplies just the brief.
4. The launcher prints the new directory under `runs/`. When the producer finishes, run `python3` followed by the path to that run’s `output/game.py`. The same run contains the baseline, comparison, workspace and pane IDs, individual task files, completion markers, builds and QA decisions.

| Role | Live AI tool | Input → output |
|---|---|---|
| Producer | Codex | Owner's brief → four task files, approved release and comparison |
| Game designer | GitHub Copilot CLI | Design task → rules, controls, turn sequence and player feedback |
| Gameplay developer | Codex | Design and task → executable builds, including revisions |
| QA reviewer | GitHub Copilot CLI | Design, builds and syntax results → specific change request and release decision |

Each role's instructions in `roles/` define its job, inputs, outputs and quality bar. The producer receives the brief and creates its plan in structured JSON so each role receives a separate assignment. Workers use shared files, and a handoff becomes visible only after the file write finishes. The developer sees the designer’s specification before building. QA sends a concrete improvement back after the first build. Later builds need an explicit approval and a passing syntax check. The producer releases the approved source unchanged. The baseline receives one prompt in a fresh directory. Its answer reaches the producer only after approval.

## Verify the submitted game

The playtest script checks invalid input, scoring on fourth down, overshooting the goal line, losing a drive and starting a fresh one. Run it from the repository root.

```sh
python3 check_drive.py runs/20261204-124442-0196/output/game.py
```
