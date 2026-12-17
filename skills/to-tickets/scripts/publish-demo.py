#!/usr/bin/env python3
"""Rehearse the documented ticket recipe in an isolated Docket checkout."""
import json
import os
from pathlib import Path
import subprocess
import tempfile


def proposal(title):
    return f"""## For you
{title}
## Why now
Check ticket publication before use.
## Touches
Disposable ticket files.
## Leaves alone
All live projects.
## How to check
Compare parent and blocker edges.
## Risk or cost
Temporary disk space.
## Visual change
No"""


recipe = (Path(__file__).parents[1] / "references/files.md").read_text().split("```bash\n", 1)[1].split("```", 1)[0]
with tempfile.TemporaryDirectory(prefix="publish-files-") as scratch:
    root = Path(scratch).resolve()
    repo = root / "repo"
    repo.mkdir()
    (repo / "docket.toml").write_text('prefix = "demo"\n')
    (repo / "tickets").mkdir()
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GIT_", "DOCKET_", "HC_", "XDG_"))}
    env.update(HOME=str(root), TICKETS="docket")
    bodies = {"SPEC": "Publish offline.", "FIRST_BODY": "Foundation.", "NEXT_BODY": "Consumer."}
    for key, title in bodies.items():
        path = root / (key + ".md")
        path.write_text(proposal(title))
        env[key] = str(path)

    def run(*command):
        return subprocess.run(command, cwd=repo, env=env, text=True, stdout=subprocess.PIPE,
                              check=True).stdout

    run("git", "init", "--quiet")
    run("bash", "-c", recipe)
    tickets = json.loads(run("docket", "ls", "--json"))
    epic, = [t for t in tickets if t["type"] == "epic"]
    first, = [t for t in tickets if t["parent"] == epic["id"] and not t["blocked_by"]]
    second, = [t for t in tickets if t["parent"] == epic["id"] and t["blocked_by"] == [first["id"]]]
    assert len(tickets) == 3
    for ticket, title in zip([epic, first, second], bodies.values()):
        assert ticket["body"].split("## Notes")[0].strip() == proposal(title)
    assert json.loads(run("docket", "check", "--json"))["valid"]
    print("PASS: three proposals with the expected parent and dependency, no approval changes")
