"""Finish review of the already generated third build using the existing Herdr role panes."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time
import uuid

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
import studio

def finish(run, attempt, role):
    output = run / "output"
    previous = (output / "build-3.py").read_text()
    feedback = (run / "release-check-792292/review.md").read_text()
    brief = (run / "request.md").read_text()
    for version in range(4, 9):
        candidate = attempt / f"build-{version}.py"
        review = attempt / f"review-{version}.md"
        report = attempt / f"tests-{version}.txt"
        if role == "developer":
            prompt = "\n\n".join([brief, previous, feedback,
                "Implement the review's concrete fixes. Preserve existing behavior, public function names, controls and already tested wording. Ctrl-D should explain that input ended, including at replay. Return only the full Python source."])
            studio.save(candidate, studio.python_source(studio.ask("codex", prompt)))
        source = studio.wait(attempt, candidate.name)
        if role == "qa":
            result = subprocess.run([sys.executable, str(ROOT / "check_drive.py"), str(candidate)],
                                    capture_output=True, text=True, timeout=45)
            eof = subprocess.run([sys.executable, str(candidate)], input="", capture_output=True,
                                 text=True, timeout=8)
            evidence = result.stdout + result.stderr + "\nCtrl-D at first play (closed stdin):\n" + eof.stdout + eof.stderr
            studio.save(report, evidence)
            if result.returncode or eof.returncode:
                reply = "REVISE\nRepair the failed regression while retaining the previous successful behavior.\n" + evidence
            else:
                prompt = "\n\n".join([brief, "Prior findings:", feedback, "Current source:", source, evidence,
                    "You are performing final re-review after the mandatory change request. Evaluate the original brief and whether the requested EOF change is fixed. The supplied test runner just executed this exact file in the QA pane. Optional enhancements may be recorded separately. Give a standalone APPROVE or REVISE and a concrete reason."])
                reply = studio.ask("copilot", prompt)
                if len(decisions(reply)) != 1:
                    full = reply
                    reply = studio.ask("copilot", "Summarize your own review below. Return exactly APPROVE or REVISE on one line.\n" + full)
                    reply += "\n\n" + full
            studio.save(review, reply)
        feedback = studio.wait(attempt, review.name)
        verdict = decisions(feedback)
        if len(verdict) != 1:
            raise RuntimeError("Unreadable decision in " + str(review))
        if verdict == {"APPROVE"}:
            break
        previous = source
    else:
        raise RuntimeError("QA still requests revisions; see " + str(review))
    if role in ("developer", "qa"):
        studio.save(run / f"tasks/{role}.done", "Completed for " + candidate.name)
        studio.save(attempt / f"{role}.done", candidate.name)
        return
    for name in ("developer", "qa"):
        studio.wait(attempt, name + ".done")
    comparison = studio.ask("codex", "\n\n".join([brief, "Baseline:", (run / "baseline/game.py").read_text(),
        "Approved team build:", source, "QA review:", feedback, "Test report:", report.read_text(),
        "Compare the results against the brief with concrete evidence. Identify a tradeoff and credit ties."]))
    studio.save(run / "comparison.md", comparison)
    studio.save(output / "game.py", source)
    studio.save(output / "approved.txt", str(candidate.relative_to(run)))
    studio.save(run / "tasks/producer.done", "Released " + candidate.name)
    studio.save(attempt / "finished", "Done")


def decisions(text):
    return set(re.findall(r"(?m)^\s*(APPROVE|REVISE)\s*$", text.replace("**", "").upper()))

if __name__ == "__main__":
    run = ROOT / "runs/20261204-124442-0196"
    if len(sys.argv) == 3:
        attempt, role = Path(sys.argv[1]), sys.argv[2]
        try:
            finish(run, attempt, role)
        except Exception as exc:
            studio.save(attempt / (role + ".failed"), str(exc))
            raise
    elif (run / "tasks/producer.done").exists():
        print("Already complete:", run)
    else:
        attempt = run / ("release-check-" + uuid.uuid4().hex[:6])
        attempt.mkdir()
        panes = json.loads((run / "terminals.json").read_text())["panes"]
        path = os.environ["PATH"] + ":" + str(Path.home()/".local/bin") + ":/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin"
        for role in ("qa","developer","producer"):
            command = shlex.join(["/usr/bin/env","PATH="+path,sys.executable,str(Path(__file__).resolve()),str(attempt),role])
            subprocess.run(["herdr","pane","run",panes[role],command],check=True,env={**os.environ,"PATH":path})
        studio.wait(attempt, "finished")
        print("Approved game:", run / "output/game.py")
        print("Comparison:", run / "comparison.md")
