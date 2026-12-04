"""Run with Python 3.9+ from the project. Each role gets its own Herdr terminal."""
import argparse
import json
import os
import re
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
SECOND_TOOL = os.environ.get("STUDIO_SECOND_TOOL", "claude")
TOOLS = dict(producer="codex", designer=SECOND_TOOL, developer="codex", qa=SECOND_TOOL)
ROLES = tuple(TOOLS)


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".partial")
    temp.write_text(content.rstrip() + "\n", encoding="utf-8")
    temp.replace(path)


def wait(run, name):
    path = run / name
    deadline = time.monotonic() + 1800
    while not path.exists():
        failures = list(run.glob("*.failed"))
        if failures:
            raise RuntimeError(failures[0].read_text())
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Waiting for {name}")
        time.sleep(0.5)
    return path.read_text(encoding="utf-8")


def ask(tool, prompt):
    # A fresh empty directory prevents the baseline from reading team artifacts.
    with tempfile.TemporaryDirectory() as tmp:
        answer = Path(tmp) / "answer.md"
        command = (["claude", "-p", "--tools", "", "--output-format", "text"]
                   if tool == "claude" else
                   ["codex", "exec", "--skip-git-repo-check", "--sandbox", "read-only",
                    "-o", str(answer), "-"])
        if tool == "copilot":
            command = ["copilot", "-p", prompt, "-s", "--no-ask-user"]
        result = subprocess.run(command, cwd=tmp, input=prompt if tool != "copilot" else "", text=True,
                                stdout=subprocess.PIPE, timeout=900)
        if result.returncode:
            detail = result.stdout.strip() if tool != "codex" else ""
            raise RuntimeError(detail or f"{tool} exited with status {result.returncode}. See the role terminal for details.")
        content = result.stdout if tool != "codex" else answer.read_text()
        if not content.strip():
            raise ValueError("AI returned an empty answer")
        return content.strip()


def python_source(reply):
    blocks = re.findall(r"^```(?:python|py)?[ \t]*\n(.*?)^```[ \t]*$", reply,
                        flags=re.MULTILINE | re.DOTALL | re.IGNORECASE)
    if len(blocks) > 1:
        raise ValueError("Expected one game.py source block, received several.")
    return (blocks[0] if blocks else reply).strip() + "\n"



def work(run, role):
    request = wait(run, "request.md").strip()
    if role == "baseline":
        source = python_source(ask("codex", request))
        save(run / "baseline/game.py", source)
        # Retain even a broken baseline so its actual result can be compared.
        return
    rules = (ROOT / "roles" / f"{role}.md").read_text()

    def produce(instruction, *inputs):
        context = "\n\n".join(f"[{name}]\n{wait(run, name)}" for name in inputs)
        print(instruction, flush=True)
        return ask(TOOLS[role], f"{rules}\n\n[Owner brief]\n{request}\n\n{context}\n\n{instruction}")

    task = f"tasks/{role}.md"
    if role == "producer":
        raw = produce("Plan this drive game. Return only a JSON object mapping producer, designer, developer and qa to nonempty task descriptions.")
        plan_text = raw.removeprefix("```json").removeprefix("```").removesuffix("```")
        plan = json.loads(plan_text.strip())
        if set(plan) != set(ROLES) or not all(isinstance(v, str) and v.strip() for v in plan.values()):
            raise ValueError("Producer supplied an invalid task plan.")
        for name in ROLES:
            save(run / f"tasks/{name}.md", plan[name])
    if role == "designer":
        save(run / "output/design.md", produce("Write the design handoff for the developer and QA.", task))
    elif role in ("developer", "qa"):
        inputs = [task, "output/design.md"]
        for version in range(1, 6):
            build = f"output/build-{version}.py"
            check = f"output/syntax-{version}.txt"
            review = f"output/review-{version}.md"
            if role == "developer":
                source = python_source(produce("Write the entire game as raw Python. Incorporate prior QA findings if present.", *inputs))
                save(run / build, source)
                try:
                    compile(source, build, "exec")
                    result = "Python syntax check passed."
                except SyntaxError as exc:
                    result = f"Syntax error at line {exc.lineno}: {exc.msg}"
                save(run / check, result)
            else:
                action = ("Review design and implementation and return a specific improvement. First line: REVISE." if version == 1 else
                          "Check the new build against prior findings and the brief. First line: APPROVE or REVISE.")
                verdict = produce(action, *inputs, build, check)
                decisions = set(re.findall(r"(?m)^\s*(APPROVE|REVISE)\s*$", verdict.replace("**", "").upper()))
                if len(decisions) != 1:
                    verdict = produce("Return exactly one standalone decision line (APPROVE or REVISE), then findings. Use the supplied files and syntax report. State any unverified points.", *inputs, build, check)
                    decisions = set(re.findall(r"(?m)^\s*(APPROVE|REVISE)\s*$", verdict.replace("**", "").upper()))
                decision = next(iter(decisions)) if len(decisions) == 1 else ""
                if decision and verdict.splitlines()[0].strip() != decision:
                    verdict = decision + "\n\n" + verdict
                if decision not in {"APPROVE", "REVISE"} or (version == 1 and decision != "REVISE"):
                    raise ValueError("Invalid QA verdict: " + decision)
                if decision == "APPROVE" and not wait(run, check).startswith("Python syntax check passed"):
                    raise ValueError("Cannot approve a build that fails the syntax check.")
                save(run / review, verdict)
            if wait(run, review).splitlines()[0].strip() == "APPROVE":
                if role == "qa":
                    save(run / "output/approved.txt", build)
                break
            inputs = [task, "output/design.md", build, review]
        else:
            raise RuntimeError("QA requested more work after five builds.")
    else:
        approved = wait(run, "output/approved.txt").strip()
        save(run / "output/game.py", wait(run, approved))
        save(run / "comparison.md", produce("Compare each build against the owner brief. Include concrete strengths of each and costs of coordination. Only claim actual execution if evidenced.", task, "baseline/game.py", "output/game.py", "output/review-1.md"))
    save(run / f"tasks/{role}.done", datetime.now().isoformat(timespec="seconds"))


def launch():
    # Herdr panes may start from a different login shell than this launcher.
    cli_path = os.pathsep.join(filter(None, (
        os.environ.get("PATH"), str(Path.home() / ".local/bin"),
        "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin",
    )))
    if SECOND_TOOL not in {"claude", "copilot"}:
        raise SystemExit("Choose claude or copilot for STUDIO_SECOND_TOOL.")
    missing = [name for name in ("herdr", "codex", SECOND_TOOL)
               if not shutil.which(name, path=cli_path)]
    if missing:
        raise SystemExit("Install or add to PATH: " + ", ".join(missing))
    run = ROOT / "runs" / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:4])
    save(run / "request.md", (ROOT / "request.md").read_text())

    def herdr(*args):
        return subprocess.check_output([shutil.which("herdr", path=cli_path), *map(str, args)], text=True)

    layout = json.loads(herdr("workspace", "create", "--cwd", ROOT, "--label", "After Hours Arcade " + run.name, "--focus"))["result"]
    workspace = layout["workspace"]["workspace_id"]
    panes = {}
    for role in (*ROLES, "baseline"):
        pane = layout["root_pane"]["pane_id"] if role == "producer" else json.loads(
            herdr("tab", "create", "--workspace", workspace, "--cwd", ROOT, "--label", role, "--no-focus")
        )["result"]["root_pane"]["pane_id"]
        panes[role] = pane
        herdr("pane", "rename", pane, role)
    save(run / "terminals.json", json.dumps({"workspace": workspace, "panes": panes, "tools": {**TOOLS, "baseline": "codex"}}, indent=2))
    for role, pane in panes.items():
        command = shlex.join(["/usr/bin/env", f"PATH={cli_path}", f"STUDIO_SECOND_TOOL={SECOND_TOOL}", sys.executable,
                              str(ROOT / "studio.py"), "worker", role, str(run)])
        herdr("pane", "run", pane, command)
    print("Run directory:", run, flush=True)
    wait(run, "tasks/producer.done")
    print("Approved game:", run / "output/game.py")
    print("Comparison:", run / "comparison.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("start")
    worker = commands.add_parser("worker")
    worker.add_argument("role", choices=(*ROLES, "baseline"))
    worker.add_argument("run", type=Path)
    args = parser.parse_args()
    if args.action == "start":
        launch()
    else:
        try:
            work(args.run, args.role)
            print(args.role, "done", flush=True)
        except Exception as exc:
            save(args.run / f"{args.role}.failed", f"{args.role}: {exc}")
            raise
