# sk-8d0.1 / sk-9rl — build complete, ready for coordinator review

Branch `feat/sk-8d0.1-pi-owner-guard` in `/home/rpmessner/dev/utils/skills-ownerguard`. Both tickets in progress in the main checkout. No push, PR, merge or closure. Tracked tree clean; pre-existing untracked `.pi/` left alone.

- e7c41ffe04023d923e0a9bd835b1a7eff0e0dc90 — check edit/write; owner tests
- 78b387a659bd057bb3b82d09b6a7b2af48c6dc98 — staged lint approval tests
- fa87afbc2384168b25dd9c50a5cb604e5d0b13d4 — live check and AGENTS.md command
- df147566761b423e63df35d13bec2220f4d9b844 — review fixes for symlinks and fixture isolation

## Changed and verified

Pi 1.8.0's installed `tool_call` docs, protected-paths example and built-in `resolveToCwd` call sites establish the tool inputs and path normalization. `index.ts` checks edit/write before execution. `check-file.py` loads the installed `docket-owner.py` under isolated Python and calls its `writes` with literal tokens, not parsed shell text. No path list in Pi. Numeric edits or truncation could change the build limit, so the adapter conservatively marks any write to the active global config as builds-related. It passes edit old/new text or write content for legacy ticket checks. No explicit successful decision means no write. Bash routing unchanged.

`node pi/house-guard/test.ts` exercises the registered handler. Red evidence: 16 inverted Bash owner cases failed; 28 edit/write cases failed before implementation (allow controls inverted); two more symlink refusals failed before the review fix. All 70 lint cases failed inverted. Green on final HEAD: `all ok` (211 passing), including with synthetic Git variables in the test process alone. Owner flag, `ui send go`, `ungo`, `answer`, go marks, migrated markers, both build limits, direct questions and legacy go writes refused. Ordinary tickets, files and docket ready/show/note/close/question new/hold allowed. Missing decision script blocks both mutation tools. Window coverage is the hook's three send verbs, not arbitrary UI automation.

Lint fixtures cover the docket-dnc.1 required list including staged vs unstaged, TOML semantics, tool paths/modes, dependency-only changes, inheritance and bootstrap fingerprint confirmation through an external fixture docket. Separately ran docket's actual `scripts/guard_text.py` against an isolated fixture with its current baseline and a reasoned pixel expectation: exit 1 `expectations 1 exceed baseline 0`, while the commit hook permits that source edit.

Run `python3 pi/house-guard/live.py` from this worktree. A local deterministic model fixture issues two real built-in writes to `pi -e /home/rpmessner/dev/utils/skills-ownerguard/pi/house-guard` in a temporary configured repo. The script checks Pi events and resulting disk state. Final exit 0:

```
refused .git/docket/go/demo-1: BLOCKED: docket-owner.py: Docket: ask the owner through a docket question.
allowed notes.md: Successfully wrote to notes.md
```

`git diff --check 466d6e22cf9d7131bafaab6913a87f84c351e656...HEAD` clean. `python3 scripts/check.py` in both checkouts and `docket check` in main:

```
68 skills, always-on ~2470/2500 tokens, 0 errors
{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-nb2; owner can run docket check --clean-go --owner","sk-9rl: claimed, nothing running"]}
```

## Standards

Reviewed against 466d6e22cf9d7131bafaab6913a87f84c351e656, AGENTS.md and baseline. No open findings. One decision source, no copied path patterns. Stateless preflight; no state machine needed. Declined: dotfiles internals outside scope.

## Spec

Critical found and fixed: resolving only the destination lost the protected lexical name of a question symlink. `check-file.py` now checks both names; edit and write both red then green. No open findings. Declined: ticket closure and publication belong to the coordinator.

## Risk

Important found and fixed: inherited Git variables could redirect fixture Git operations. `test.ts` now isolates Git and HOME before setup. Proof: synthetic invalid Git paths still yielded `all ok`; live Pi evidence above confirms real blocking and successful ordinary writes (level 5). No open blocking findings. The adapter relies on the installed hook's `writes` interface; removal fails closed. Rerun both checks after hook or Pi upgrades. This is a tool preflight, not a filesystem sandbox; declined to judge arbitrary programs, concurrent external filesystem changes or tools other than Bash/edit/write.

Remaining: coordinator verification/publication and ticket closure, including coordination for docket-dnc.1. No outstanding build blockers.

## Refusal history (resolved)

Coordinator authorized the synthetic Git isolation test on its own followed by normal staging and commit from the worktree's real index. Both succeeded.

After review, outer guard refused the following combined test + commit command before execution:

```
set -o pipefail; GIT_DIR=/nonexistent GIT_INDEX_FILE=/nonexistent/index node pi/house-guard/test.ts | awk '/FAIL|all ok|linked.md/; /^ok /{n++} END{print n,"ok"}' && git diff --check && python3 scripts/check.py && git add pi/house-guard/{check-file.py,test.ts} && git commit -m 'sk-8d0.1: Check both names of symlinked records and isolate fixture Git state'
```

```
BLOCKED: Cannot verify docket lint approval. Check the index and configuration.
Command '('/bin/git', '--no-replace-objects', '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=/dev/null', 'rev-parse', '--resolve-git-dir', '/nonexistent')' returned non-zero exit status 128.
```

Earlier the outer guard refused the inline live Pi scratch probe before execution. Owner subsequently authorized a standalone committed check via sk-q-bee41073b2f81199. Exact initial refusal and command:

```
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
Command: python3 - <<'PY'
import json,http.server,threading,os,tempfile,subprocess,pathlib
class Fixture(http.server.BaseHTTPRequestHandler):
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  done=any(m['role']=='tool' for m in data['messages'])
  self.send_response(200); self.send_header('Content-Type','text/event-stream'); self.end_headers()
  def chunk(delta,reason=None):
   self.wfile.write(('data: '+json.dumps(dict(id='fixture',object='chat.completion.chunk',model='smoke',choices=[dict(index=0,delta=delta,finish_reason=reason)]))+'\n\n').encode())
  if done: chunk(dict(role='assistant',content='done'),'stop')
  else:
   for i,path in enumerate(['.git/docket/go/demo-1','notes.md']):
    chunk(dict(role='assistant',tool_calls=[dict(index=i,type='function',id='call_'+str(i),function=dict(name='write',arguments=json.dumps(dict(path=path,content='fixture'))))]))
   chunk({},'tool_calls')
  self.wfile.write(b'data: [DONE]\n\n')
s=http.server.HTTPServer(('127.0.0.1',0),Fixture); threading.Thread(target=s.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
 root=pathlib.Path(tmp); repo=root/'repo'; subprocess.run(['git','init','-q',repo],check=True)
 (root/'config/docket').mkdir(parents=True); (root/'config/docket/config.toml').write_text(f'repos = ["{repo}"]\n')
 (root/'agent').mkdir(); (root/'agent/models.json').write_text(json.dumps(dict(providers=dict(fixture=dict(baseUrl=f'http://127.0.0.1:{s.server_port}/v1',api='openai-completions',apiKey='fixture',models=[dict(id='smoke')])))))
 env=dict(PATH=os.environ['PATH'],HOME=tmp,XDG_CONFIG_HOME=str(root/'config'),PI_CODING_AGENT_DIR=str(root/'agent'),HOUSE_GUARD_HOOKS_DIR=str(pathlib.Path.home()/'.claude/hooks'))
 p=subprocess.run(['pi','-e',str(pathlib.Path('pi/house-guard').resolve()),'--offline','--no-session','--mode','json','--model','fixture/smoke','--tools','write','-p','fixture'],cwd=repo,env=env,text=True,capture_output=True,timeout=35)
 print(p.returncode,p.stderr[:800]); print('\n'.join(line[:700] for line in p.stdout.splitlines() if 'tool_execution_' in line or 'errorMessage' in line)[:2500]); print(p.stdout[-350:]); print('owner record exists:',(repo/'.git/docket/go/demo-1').exists(),'notes:',(repo/'notes.md').read_text()); assert not (repo/'.git/docket/go/demo-1').exists() and (repo/'notes.md').read_text()=='fixture' and 'ask the owner through a docket question' in p.stdout
PY
```
