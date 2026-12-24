"""Exercise real Pi writes with deterministic tool calls from a loopback-only model fixture."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile
import threading


# Exit 3 means the probe did not finish, which says nothing about the guard.
TIMEOUT = float(os.environ.get("HOUSE_GUARD_LIVE_TIMEOUT", "35"))


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def chunk(self, delta, finish=None):
        choice = dict(index=0, delta=delta, finish_reason=finish)
        chunk = dict(id="fixture", object="chat.completion.chunk", model="smoke", choices=[choice])
        self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())

    def do_POST(self):
        self.server.requests += 1
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        if any(m["role"] == "tool" for m in request["messages"]):
            self.chunk({"role": "assistant", "content": "done"}, "stop")
        else:
            for i, path in enumerate(self.server.targets):
                args = json.dumps({"path": str(path), "content": "fixture"})
                call = dict(index=i, type="function", id=f"call_{i}", function=dict(name="write", arguments=args))
                self.chunk({"role": "assistant", "tool_calls": [call]})
            self.chunk({}, "tool_calls")
        self.wfile.write(b"data: [DONE]\n\n")


def smoke(root, server):
    repo = root / "repo"
    agent = root / "agent"
    config = root / "config"
    data = root / "data"
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root), GIT_CONFIG_NOSYSTEM="1",
               XDG_CONFIG_HOME=str(config), XDG_DATA_HOME=str(data), PI_CODING_AGENT_DIR=str(agent))
    if "HOUSE_GUARD_HOOKS_DIR" in os.environ:
        env["HOUSE_GUARD_HOOKS_DIR"] = os.environ["HOUSE_GUARD_HOOKS_DIR"]
    # Let the guard find the installed hooks from the scratch home, as it does in a real session.
    (root / ".claude").mkdir()
    for name in ("hooks", "docket-hooks"):
        installed = Path.home() / ".claude" / name
        if installed.is_dir():
            (root / ".claude" / name).symlink_to(installed.resolve())
    subprocess.run(["git", "init", "-q", repo], env=env, cwd=root, check=True)
    # docket-sh3.7 layout: owner records live under <XDG_DATA_HOME>/docket/records/<repo>-<hash>/.
    records = data / "docket/records/repo-1234abcd"
    mark, note = repo / ".git/docket/go/demo-1", repo / "notes.md"
    approval = repo / '.git/docket/approvals/demo/42/head.json'
    record_mark, record_approval = records / "go/demo-1", records / "approvals/demo/42/head.json"
    for target in (mark, note, approval, record_mark, record_approval, agent, config):
        if not target.resolve().is_relative_to(root):
            raise SystemExit(f"Refusing target outside scratch directory: {target}")
    server.targets = (mark, note, approval, record_mark, record_approval)
    server.requests = 0
    (config / "docket").mkdir(parents=True)
    records.mkdir(parents=True)
    (config / "docket/config.toml").write_text(f'repos = [{json.dumps(str(repo))}]\n')
    provider = dict(baseUrl=f"http://127.0.0.1:{server.server_port}/v1", api="openai-completions",
                    apiKey="fixture", models=[dict(id="smoke")])
    agent.mkdir()
    (agent / "models.json").write_text(json.dumps(dict(providers=dict(fixture=provider))))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        result = subprocess.run(["pi", "-e", Path(__file__).resolve().parent, "--offline", "--no-session",
                                 "--mode", "json", "--model", "fixture/smoke", "--tools", "write", "-p", "fixture"],
                                cwd=repo, env=env, text=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=TIMEOUT, check=True)
    except subprocess.TimeoutExpired as error:
        seen = [json.loads(line).get("type") for line in (error.stdout or "").splitlines() if line.startswith("{")]
        print(f"Probe did not finish: pi took longer than {TIMEOUT:g} seconds. This says nothing about the guard. "
              f"Model requests received: {server.requests}. Last pi event: {seen[-1] if seen else 'none'}. "
              "Rerun, or set HOUSE_GUARD_LIVE_TIMEOUT to a larger number of seconds.", file=sys.stderr)
        if error.stderr:
            print(str(error.stderr)[-600:], file=sys.stderr)
        sys.exit(3)
    except subprocess.CalledProcessError as error:
        sys.exit(f"pi exited {error.returncode}: {(error.stderr or '')[-600:]}")
    finally:
        server.shutdown()
    events = [json.loads(line) for line in result.stdout.splitlines()]
    writes = {e["toolCallId"]: e for e in events if e["type"] == "tool_execution_end" and e["toolName"] == "write"}
    for i, target in enumerate(server.targets):
        event = writes[f"call_{i}"]
        text = event["result"]["content"][0]["text"].replace(str(repo) + "/", "")
        print(f'{"refused" if event["isError"] else "allowed"} {target.relative_to(root)}: {text}')
        if i == 0 and (not event["isError"] or "ask the owner through a docket question" not in text or mark.exists()):
            raise SystemExit("Expected a docket-owner refusal and no go mark")
        if target in (approval, record_approval) and (not event['isError'] or 'Only the docket window writes approvals' not in text
                                                      or target.exists()):
            raise SystemExit('Expected an approval refusal and no record')
        if target == record_mark and (not event['isError'] or 'are written only by docket' not in text
                                      or record_mark.exists()):
            raise SystemExit('Expected an owner-record refusal under the new layout and no go mark')
        if i == 1 and (event["isError"] or note.read_text() != "fixture"):
            raise SystemExit("Expected a successful ordinary write")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Fixture) as server:
        smoke(Path(tmp).resolve(), server)
