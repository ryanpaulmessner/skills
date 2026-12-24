// Run: node pi/house-guard/test.ts  (Node >= 23 strips the types). Exits 1 on any wrong verdict.
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, realpathSync, rmSync, symlinkSync, unlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import guard, { check, docketDir } from "./index.ts";

const repo = realpathSync(mkdtempSync(join(process.env.TMPDIR ?? tmpdir(), "house-guard-")));
// An inherited index or worktree overrides even git -C. No fixture may use the caller's repository.
for (const key of Object.keys(process.env)) if (key.startsWith("GIT_")) delete process.env[key];
process.env.GIT_CONFIG_NOSYSTEM = "1";
// A caller's live role belongs to its own checkout, never to these scratch repos.
delete process.env.HC_TERMINAL_ID;
// Resolve the parser before replacing HOME: a mise shim needs the hook directory's toolchain.
assert.ok(docketDir, "no installed docket-owner.py to test against");
const hooksDir = docketDir;
const shfmt = execFileSync("sh", ["-c", `case $(command -v shfmt) in
	*/mise/shims/*) mise which shfmt ;;
	*) command -v shfmt ;;
esac`], { cwd: hooksDir, encoding: "utf8" }).trim();
process.env.PATH = `${dirname(shfmt)}:${process.env.PATH}`;
process.env.HOME = repo;
delete process.env.XDG_DATA_HOME;
process.env.XDG_CONFIG_HOME = join(repo, ".config");
const stopDir = join(repo, "stop");
mkdirSync(stopDir);
process.env.HOUSE_GUARD_HOOKS_DIR = stopDir;
const stopGuard = (await import(new URL("./index.ts?stop", import.meta.url).href)).default;
process.env.HOUSE_GUARD_HOOKS_DIR = hooksDir;
const handlers = new Map<string, Function>();
stopGuard({ on(name: string, handler: Function) { handlers.set(name, handler); } });
const prior = { type: "custom", customType: "prior" };
const messages: unknown[] = [{ role: "user" }, { role: "assistant", content: [{ type: "text", text: "Ready?" }] }];
const settle = () => handlers.get("agent_before_settle")?.({
	outcome: "completed", entries: [prior], context: { contextMessages: messages },
}, { cwd: repo });
const wrapper = join(stopDir, "hook-python.sh");
writeFileSync(wrapper, `#!/bin/sh
[ "$1" = --stop ] || exit 1
exec python3 -I "$2"
`, { mode: 0o755 });
const asks = join(stopDir, "recorded-asks.py");
const stalled = join(stopDir, "stalled-go.py");
writeFileSync(asks, `import json, sys
e = json.load(sys.stdin)
assert e['hook_event_name'] == 'Stop' and e['stop_hook_active'] is False
assert e['cwd'] == ${JSON.stringify(repo)} and e['last_assistant_message'] == 'Ready?'
print(json.dumps(dict(decision='block', reason='Record the ask.')))
`);
writeFileSync(stalled, "");
const blocked = await settle();
assert.equal(blocked?.continue, true, "Stop must request a continuation");
assert.deepEqual(blocked.entries, [prior, { type: "custom_message", customType: "house-guard",
	content: "Record the ask.", display: false }]);
assert.equal(await settle(), undefined, "a second block cannot keep the agent running");
await handlers.get("agent_settled")?.();
writeFileSync(asks, "");
assert.equal(await settle(), undefined, "passing hooks allow settlement");
console.log("ok   Stop block, bounded re-entry and pass");
await handlers.get("agent_settled")?.();
writeFileSync(stalled, `import sys
sys.exit('missing interpreter')`);
const warning = await settle();
assert.match(warning?.entries.at(-1).content, /stalled-go.py.*missing interpreter/);
assert.ok(!warning.continue, "a failed hook must not request more work");
assert.equal(await settle(), undefined, "report only once before settlement");
await handlers.get("agent_settled")?.();
writeFileSync(stalled, `import sys
sys.stderr.write('Check stalled work.')
sys.exit(2)`);
assert.equal((await settle())?.continue, true, "exit 2 blocks with stderr");
await handlers.get("agent_settled")?.();
writeFileSync(stalled, `print('not json')`);
const malformed = await settle();
assert.match(malformed?.entries.at(-1).content, /stalled-go.py/);
assert.ok(!malformed.continue);
await handlers.get("agent_settled")?.();
unlinkSync(stalled);
const missingScript = await settle();
assert.ok(!missingScript.continue, "Python also exits 2 for a missing script; do not continue");
assert.match(missingScript.entries.at(-1).content, /stalled-go.py/);
console.log("ok   Stop failure notice, exit 2, malformed output and missing script");
await handlers.get("agent_settled")?.();
writeFileSync(stalled, "");
messages.unshift({ role: "assistant", content: [{ type: "text", text: "Earlier turn" }] });
messages.splice(-1, 0, { role: "assistant", content: [
	{ type: "toolCall", name: "bash", id: "q", arguments: { command: "docket question new" } },
	{ type: "toolCall", name: "bash", id: "fail", arguments: { command: "failed" } },
] }, { role: "toolResult", toolCallId: "q", isError: false },
{ role: "toolResult", toolCallId: "fail", isError: true });
writeFileSync(asks, `import json, sys
path = json.load(sys.stdin)['transcript_path']
with open(path) as f:
    call, result = [json.loads(line) for line in f]
assert call == {'type':'assistant','message':{'content':[{'type':'tool_use','id':'q','name':'Bash','input':{'command':'docket question new'}}]}}
assert result['type'] == 'user' and result['message']['content'][0]['tool_use_id'] == 'q'
print(json.dumps(dict(decision='block', reason=path)))`);
const transcript = await settle();
assert.equal(transcript?.continue, true, transcript?.entries.at(-1).content);
assert.ok(!existsSync(transcript.entries.at(-1).content), "remove the temporary transcript");
console.log("ok   Stop transcript carries successful bash calls only");

const git = (...a: string[]) => execFileSync("git", ["-C", repo, ...a], { stdio: "pipe" });
git("init", "-q");
git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "base");
const stage = (name: string, body: string) => {
	git("reset", "-q");
	writeFileSync(join(repo, name), body);
	git("add", name);
};

let failed = 0;
const expect = (want: "block" | "allow", command: string, cwd = "/", reason = "") => {
	const message = check(command, cwd) ?? "";
	const ok = (message ? "block" : "allow") === want && message.includes(reason);
	if (!ok) failed++;
	console.log(`${ok ? "ok  " : "FAIL"} ${want.padEnd(5)} ${command} ${reason}`.trimEnd());
	if (!ok && message) console.log(message);
};

expect("block", "git push origin main");
expect("block", "cd /tmp && git push");
expect("block", "git push origin master");
expect("block", "git push --force origin feat/x");
expect("block", "git push origin feat/x:main");
expect("block", "git push origin HEAD");
expect("block", "git push origin feat/x && git push origin main");
expect("allow", "git push -u origin feat/herdr-dispatch:feat/herdr-dispatch");
expect("block", "git push -u origin feat/herdr-dispatch");
expect("block", "git push origin feat/x:feat/y");
expect("block", "git push origin main:main");
expect("block", "git -C /tmp/x push origin main");
expect("allow", "git -C /tmp/x push origin feat/x:feat/x");

writeFileSync(join(repo, "docket.toml"), 'prefix = "demo"\n');
expect("block", "git push origin feat/search:feat/search", repo, "names no ticket");
expect("block", "git push origin feat/other-123-search:feat/other-123-search", repo, "names no ticket");
expect("allow", "git push origin feat/demo-123-search:feat/demo-123-search", repo);
expect("allow", "git push origin pr-assets:pr-assets", repo);

expect("allow", "hc rm t7");
expect("allow", "git rm config/sesh/sesh.toml config/airmux/coordinator.yml");
expect("allow", "git -C /tmp/x rm -r old");
expect("allow", "git rm --cached notes.md && git status");
expect("block", "git rm -f notes.md");
expect("block", "git rm -rf old");
expect("block", "git rm --force notes.md");
expect("block", "git rm a.txt && rm b.txt");
expect("allow", "hc get t7 && hc rm t7");
expect("block", "hc rm t7 && rm -rf build");
expect("block", "hc rm t7 extra.txt");
expect("allow", "docket dep rm docket-dnc.11 docket-dnc.17");
expect("allow", "cd /tmp/fixture && ./target/debug/docket dep rm a-1 a-2 --json");
expect("block", "docket dep rm a-1 a-2 && rm notes.md");
expect("allow", "docket help dep rm");
expect("allow", "./target/debug/docket help dep rm --help");
expect("allow", "docket dep rm --help");
expect("block", "docket help dep rm && rm notes.md");
expect("block", "docket help rm");
expect("block", "docket rm a-1");
expect("block", "docket dep add a-1 a-2; rm -rf tickets");
expect("block", "rm notes.txt");
expect("allow", "cd /tmp && git push origin docs/spec-1:docs/spec-1");
expect("block", "git reset --hard HEAD~1");
expect("block", "git clean -fdx");
expect("block", "git branch -D topic");
expect("block", "rm -rf build");
expect("allow", "/usr/bin/rm -f build/x.o");
expect("allow", "git status && ls -la");

stage("ok.txt", "hello\n");
expect("allow", `cd ${repo} && git commit -m ok`);
// Planted values are split so this file itself passes the commit guard.
stage("key.pem", "-----BEGIN OPENSSH PRIVATE" + " KEY-----\nabc\n");
expect("block", `cd ${repo} && git commit -m key`);
expect("block", `git -C ${repo} commit -m key`);
expect("block", "git commit -m key", repo);
stage("conf.env", "API" + "_KEY=" + "x".repeat(24) + "\n");
expect("block", `cd ${repo} && git commit -m secret`);
stage("notes.md", "see ~/" + ".ssh/github_key\n");
expect("block", `cd ${repo} && git commit -m ssh`);
stage("notes.md", "copy from /mnt/c/" + "Users/someone/Desktop\n");
expect("block", `cd ${repo} && git commit -m winpath`);

const closed = spawnSync(process.execPath, ["-e", `import("${join(import.meta.dirname, "index.ts")}").then(m => process.exit(m.check("ls", "/") ? 0 : 1))`], {
	env: { ...process.env, HOUSE_GUARD_HOOKS_DIR: "/nonexistent" },
});
if (closed.status !== 0) failed++;
console.log(`${closed.status === 0 ? "ok  " : "FAIL"} block ls with hooks missing (fail closed)`);

// Each folder layout a machine can have. Every command rule found must run.
const inherited = process.env.HOUSE_GUARD_HOOKS_DIR;
const layout = async (name: string, folders: Record<string, { docket?: boolean; refuses?: string }>, override?: string) => {
	const home = join(repo, "homes", name);
	for (const [folder, { docket, refuses }] of Object.entries(folders)) {
		const dir = join(home, ".claude", folder);
		mkdirSync(dir, { recursive: true });
		writeFileSync(join(dir, "block-dangerous-shell.sh"),
			`#!/bin/sh\n${refuses ? `grep -q '${refuses}' && { echo ${folder} >&2; exit 2; }\n` : ""}exit 0\n`, { mode: 0o755 });
		writeFileSync(join(dir, "block-sensitive-commit.sh"), "#!/bin/sh\nexit 0\n", { mode: 0o755 });
		if (docket) {
			// The checker must run on the Python that the hooks' own launcher picks.
			writeFileSync(join(dir, "docket-owner.py"), "import os\ndef file_write(path, cwd): os.environ['PICKED']\n");
			writeFileSync(join(dir, "hook-python.sh"), "#!/bin/sh\nPICKED=1 exec python3 -I \"$@\"\n", { mode: 0o755 });
		}
	}
	mkdirSync(home, { recursive: true });
	process.env.HOME = home;
	if (override) process.env.HOUSE_GUARD_HOOKS_DIR = join(home, ".claude", override);
	else delete process.env.HOUSE_GUARD_HOOKS_DIR;
	const module = await import(new URL(`./index.ts?${name}`, import.meta.url).href);
	process.env.HOME = repo;
	process.env.HOUSE_GUARD_HOOKS_DIR = inherited;
	let call: Function;
	module.default({ on(name: string, handler: Function) { if (name === "tool_call") call = handler; } });
	return { home, run: (command: string) => module.check(command, repo) as string | undefined,
		write: () => call({ toolName: "write", input: { path: "notes.md", content: "x" } }, { cwd: repo }) };
};
const own = { refuses: "own-rule" }, shared = { docket: true, refuses: "shared-rule" };
for (const [name, folders] of [["one", { hooks: shared }], ["split", { "docket-hooks": shared }]] as const) {
	const { run } = await layout(name, folders);
	assert.equal(run("echo fine"), undefined, name);
	assert.equal(run("echo shared-rule"), Object.keys(folders)[0], name);
}
const both = await layout("both", { hooks: own, "docket-hooks": shared });
assert.equal(both.run("echo fine"), undefined);
assert.equal(both.run("echo own-rule"), "hooks", "the machine's own rules still run");
assert.equal(both.run("echo shared-rule"), "docket-hooks");
const chosen = await layout("chosen", { hooks: own, "docket-hooks": shared }, "docket-hooks");
assert.equal(chosen.run("echo own-rule"), undefined, "the variable names the only folder");
assert.equal(chosen.run("echo shared-rule"), "docket-hooks");
const none = await layout("none", {});
assert.equal(none.run("ls"), `BLOCKED: house-guard found no hooks in ${none.home}/.claude/hooks or ${none.home}/.claude/docket-hooks.`);
const undocketed = await layout("no-docket", { hooks: own });
assert.equal(undocketed.run("echo fine"), undefined);
assert.equal(undocketed.run("echo own-rule"), "hooks");
assert.deepEqual(await undocketed.write(), { block: true,
	reason: `BLOCKED: house-guard found no docket-owner.py in ${undocketed.home}/.claude/hooks or ${undocketed.home}/.claude/docket-hooks.` });
assert.equal(await both.write(), undefined);
console.log("ok   hook folders: one, split, both, chosen and missing");

type Input = { command?: string; path?: string; content?: string; edits?: unknown[] };
type Handler = (event: { type: "tool_call"; toolName: string; input: Input }, ctx: { cwd: string }) =>
	Promise<{ block: boolean; reason: string } | undefined>;
function register(extension: typeof guard) {
	let call: Handler;
	extension({ on(name: string, handler: Handler) { if (name === "tool_call") call = handler; } } as Parameters<typeof guard>[0]);
	return call!;
}
const call = register(guard);
const verdict = async (want: "allow" | "block", toolName: string, input: Input, reason = "",
	{ handler = call, cwd = repo, label = "" } = {}) => {
	const result = await handler({ type: "tool_call", toolName, input }, { cwd });
	const ok = want === "allow" ? result === undefined : result?.block === true && result.reason.includes(reason);
	if (!ok) failed++;
	console.log(`${ok ? "ok  " : "FAIL"} ${want} ${toolName} ${input.command ?? input.path} ${label}`);
	if (!ok && result) console.log(result);
	return result?.reason;
};
mkdirSync(join(repo, ".config/docket"), { recursive: true });
writeFileSync(join(repo, ".config/docket/config.toml"), `repos = [${JSON.stringify(repo)}]\n`);
const owner = "ask the owner through a docket question";
const records = [
	[".git/docket/go/demo-1", "owner"], [".git/docket/migrated/demo-1", "1"],
	[".git/docket/build-limit", "3"], ["questions/q.md", "answer: accept\nstatus: answered"],
	["tickets/demo-1.md", "go: true"], ["~/.config/docket/config.toml", "builds = 3"],
];
for (const command of ["docket go demo-1 --owner", "docket ui send go demo-1", "docket ui send ungo demo-1",
	"docket ui send answer q accept", ...records.map(([path, text]) => `printf '${text}' > ${path}`)]) {
	await verdict("block", "bash", { command }, owner);
}
for (const verb of ["ready", "show demo-1", "note demo-1 progress", "close demo-1 --reason done",
	"question new --title test --ask why", "hold demo-1"]) {
	await verdict("allow", "bash", { command: `docket ${verb}` });
}

const approval = "Only the docket window writes approvals. The owner approves on docket's Pull requests tab.";
const linked = join(repo, "linked");
git("worktree", "add", "-q", "--detach", linked);
const common = execFileSync("git", ["-C", linked, "rev-parse", "--git-common-dir"], { encoding: "utf8" }).trim();
expect("block", "touch ~/.local/share/docket/approvals/pr", repo, approval);
process.env.XDG_DATA_HOME = join(repo, "data home");
const compatibilityCases: [Input, string][] = [];
for (const base of [common, process.env.XDG_DATA_HOME]) {
	const folder = join(base, "docket/approvals");
	const path = `${folder}/org/project/42/head.json`;
	const alias = join(linked, base === common ? "local" : "watch");
	symlinkSync(folder, alias);
	for (const target of [folder, path, `${alias}/new/pr`]) {
		compatibilityCases.push([{ path: target }, approval]);
		await verdict("block", "write", { path: target, content: "{}" }, approval, { cwd: linked });
		await verdict("block", "edit", { path: target, edits: [] }, approval, { cwd: linked });
	}
	const file = `"${path}"`;
	for (const command of [`mkdir -p "${folder}"`, `echo x >${file}`, `cat x >> ${file}`, `echo x | tee ${file}`,
		`mv x ${file}`, `cp x ${file}`, `/usr/bin/rm ${file}`, `touch ${alias}/new`, `ln -s x ${file}`,
		`install x ${file}`, `sed -i s/a/b/ ${file}`, `python3 -c 'open(${file}, "w")'`, `unknown ${file}`]) {
		compatibilityCases.push([{ command }, approval]);
		expect("block", command, linked, approval);
	}
	for (const command of [`cat ${file}`, `ls "${folder}"`, `jq . ${file} > notes`, `echo x > "${folder}-old"`]) {
		compatibilityCases.push([{ command }, "allow"]);
		expect("allow", command, linked);
	}
}
expect("block", 'touch "$XDG_DATA_HOME/docket/approvals/pr"', repo, approval);
expect("block", 'touch "$(git rev-parse --git-common-dir)/docket/approvals/pr"', linked, approval);
expect("block", "cd .git && touch docket/other/../approvals/pr", repo, approval);
expect("allow", "touch docket/approvals/pr", repo);
expect("block", 'bash -c "touch .git/docket/approvals/pr"', repo, approval);
expect("block", 'env bash -c "touch .git/docket/approvals/pr"', repo, approval);
expect("block", "touch .git/docket/approvals/pr", linked, approval);
expect("allow", "cd .git/docket/approvals && cat pr", repo);
expect("block", "cd .git/docket/approvals && touch pr", repo, approval);
expect("block", "cd .git/docket/approvals && echo x >pr", repo, approval);
expect("block", "node -e 'fs.writeFileSync(`.git/docket/approvals/pr`, data)'", repo, approval);
expect("block", `python <<'PY'\nopen(".git/docket/approvals/pr", "w")\nPY`, repo, approval);
expect("block", "cp -t.git/docket/approvals x", repo, approval);
expect("allow", `python -c 'print("${"a".repeat(500)}")'`, repo);
expect("allow", `bash -c "cat .git/docket/approvals/pr"`, repo);
expect("block", "echo >", repo, "Could not verify shell destinations");
await verdict("block", "write", { path: ".git/docket/other/../approvals/pr", content: "{}" }, approval);

// Neither the metadata directory nor its symlink has a .git component.
const metadata = join(repo, "metadata");
git("init", "-q", `--separate-git-dir=${metadata}`, "separate");
symlinkSync(join(metadata, "docket/approvals/sub"), join(repo, "deep"));
await verdict("block", "write", { path: "deep/../record", content: "{}" }, approval);
expect("block", "touch metadata/docket/approvals/pr", repo, approval);

// New home for owner records: <data>/docket/records/<repo>-<hash>/ (docket-sh3.7). Approvals keep their
// refusal text; every other record gets the owner-record refusal. Legacy paths above stay refused.
const ownerRefusal = "are written only by docket";
const ownerRoot = join(process.env.XDG_DATA_HOME!, "docket/records");
const store = join(ownerRoot, "repo-1234abcd");
const goMark = join(store, "go/demo-1");
const approvalRecord = join(store, "approvals/demo/42/head.json");
expect("block", `touch "${approvalRecord}"`, linked, approval);
expect("block", `echo x > "${goMark}"`, linked, ownerRefusal);
expect("block", `cp x "${goMark}"`, linked, ownerRefusal);
expect("block", `/usr/bin/rm -f "${goMark}"`, linked, ownerRefusal);
expect("block", `mkdir -p "${store}/approvals"`, linked, approval);
expect("block", `cd "${store}" && touch approvals/pr`, linked, approval);
expect("block", `cd "${store}/go" && echo x > demo-1`, linked, ownerRefusal);
expect("block", `bash -c "touch '${goMark}'"`, linked, ownerRefusal);
expect("block", `bash -c "touch '${approvalRecord}'"`, linked, approval);
expect("block", `touch "$XDG_DATA_HOME/docket/records/repo-1234abcd/go/demo-1"`, linked, ownerRefusal);
expect("block", `touch "$NOT_SET_HERE/docket/records/repo-1234abcd/go/demo-1"`, linked, ownerRefusal);
expect("block", `touch "$NOT_SET_HERE/docket/records/repo-1234abcd/approvals/pr"`, linked, approval);
expect("block", `touch "$(git rev-parse --git-common-dir)/../../../docket/records/x/go/y"`, linked, ownerRefusal);
expect("block", `/usr/bin/rm -rf "${ownerRoot}"`, linked, ownerRefusal);
// Deleting or moving a folder that holds a store deletes the store: ancestors of records and of the legacy approvals store.
const dataHome = process.env.XDG_DATA_HOME!;
const docketHome = join(dataHome, "docket");
expect("block", `/usr/bin/rm -rf "${docketHome}"`, linked, ownerRefusal);
expect("block", `/usr/bin/rm -rf "${docketHome}/"`, linked, ownerRefusal);
expect("block", `/usr/bin/rm -r "${dataHome}"`, linked, ownerRefusal);
expect("block", `/usr/bin/rmdir "${docketHome}"`, linked, ownerRefusal);
expect("block", `trash "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv "${docketHome}" /tmp/x`, linked, ownerRefusal);
// With -t / --target-directory the destination comes first; every other operand is a source.
expect("block", `mv -t /tmp/x "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv --target-directory=/tmp/x "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv -t/tmp/x "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv --target-directory /tmp/x "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv -vt /tmp/x "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv -t /tmp/x -- "${docketHome}"`, linked, ownerRefusal);
expect("block", `mv "${docketHome}" -t /tmp/x`, linked, ownerRefusal);
expect("block", `mv -T "${docketHome}" /tmp/x`, linked, ownerRefusal);
expect("block", `mv -- "${docketHome}" /tmp/x`, linked, ownerRefusal);
expect("allow", `mv -T /tmp/x "${docketHome}"`, linked);
expect("block", `find "${docketHome}" -delete`, linked, ownerRefusal);
expect("block", `find "${docketHome}" -name x -delete`, linked, ownerRefusal);
expect("block", `bash -c "rm -rf '${docketHome}'"`, linked, ownerRefusal);
expect("block", `cd "${dataHome}" && /usr/bin/rm -rf docket`, linked, ownerRefusal);
expect("block", `/usr/bin/rm -rf "${join(docketHome, "approvals")}"`, linked, approval);
expect("block", `/usr/bin/rm -rf "${join(docketHome, "records/repo-1234abcd")}"`, linked, ownerRefusal);
expect("allow", `ls "${docketHome}"`, linked);
expect("allow", `cat "${docketHome}/requests.json"`, linked);
expect("allow", `cd "${dataHome}"`, linked);
expect("allow", `find "${docketHome}" -name x`, linked);
expect("allow", "ls ~ ~/.local /", linked);
expect("block", `python3 -c 'open("${goMark}", "w")'`, linked, ownerRefusal);
expect("block", `python <<'PY'\nopen("${goMark}", "w")\nPY`, linked, ownerRefusal);
expect("block", `cp -t"${store}/go" x`, linked, ownerRefusal);
expect("allow", `cat ${goMark}`, linked);
expect("allow", `ls "${store}"`, linked);
expect("allow", `echo x > "${ownerRoot}-old"`, linked);
expect("allow", `echo x > "${join(process.env.XDG_DATA_HOME!, "docket/cache.json")}"`, linked);
expect("allow", `echo x > "${join(process.env.XDG_DATA_HOME!, "docket/notes/n.md")}"`, linked);
expect("allow", "echo ok > notes.md", linked);
for (const tool of ["write", "edit"] as const) {
	const body = tool === "write" ? { path: goMark, content: "{}" } : { path: goMark, edits: [] };
	await verdict("block", tool, body, ownerRefusal, { cwd: linked });
	await verdict("block", tool, { ...body, path: approvalRecord }, approval, { cwd: linked });
	await verdict("block", tool, { ...body, path: ownerRoot }, ownerRefusal, { cwd: linked });
}
await verdict("allow", "write", { path: join(process.env.XDG_DATA_HOME!, "docket/cache.json"), content: "{}" }, "", { cwd: linked });

// Hide the API on a copy: deleting it from posixpath breaks 3.14's own realpath.
const olderPython = `import os, runpy, sys, types
os.path = types.SimpleNamespace(**vars(os.path))
vars(os.path).pop('ALLOW_MISSING', None)
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')`;
const checker = join(import.meta.dirname, "check-file.py");
const cli = (request: Input, expected: string, hook = join(hooksDir, "docket-owner.py")) => {
	const result = spawnSync("python3", ["-I", "-c", olderPython, checker, hook], {
		input: JSON.stringify({ cwd: linked, ...request }), encoding: "utf8",
	});
	const ok = expected === "allow" ? result.status === 0 && result.stdout.trim() === "allow"
		: result.status === 1 && result.stderr.includes(expected) && !result.stderr.includes("Traceback");
	if (!ok) failed++;
	console.log(`${ok ? "ok  " : "FAIL"} older Python ${JSON.stringify(request)}`);
	if (!ok) console.log(result.stderr);
};
for (const [request, expected] of compatibilityCases) cli(request, expected);
cli({ path: "../deep/../record" }, approval);
cli({ command: "echo ok > notes.md" }, "allow");
// Moving a file out of the store's folder stays allowed with either destination form. docket-owner.py,
// which runs in the shell hook chain, still refuses these (dotfiles' hook, out of scope); check-file alone allows them.
cli({ command: `mv -t "${dataHome}" "${docketHome}/requests.json"` }, "allow");
cli({ command: `mv -t /tmp/x -- "${docketHome}/requests.json"` }, "allow");
cli({ command: `mv -T "${docketHome}/requests.json" /tmp/x` }, "allow");
// Destination-only verdicts for the docket delete rule. Requests stay writable; the Claude hook is judged separately.
for (const command of [`echo x > "${docketHome}/requests.json"`, `rm "${docketHome}/requests.json"`,
	`/usr/bin/rm -rf "${join(dataHome, "other")}"`, "rm -rf notes", `mv "${docketHome}/requests.json" "${dataHome}"`]) cli({ command }, "allow");
// Isolate Pi's path check from the installed dotfiles hook's own Python requirements.
const compatibleHook = join(repo, "compatible.py");
writeFileSync(compatibleHook, `def file_write(path, cwd):
    if path.name == 'owner-refusal.md':
        raise ValueError('ordinary owner refusal')
    assert path == cwd / 'notes.md'
`);
cli({ path: "notes.md" }, "allow", compatibleHook);
cli({ path: "owner-refusal.md" }, "Docket: ask the owner through a docket question.", compatibleHook);
const brokenHook = join(repo, "broken.py");
writeFileSync(brokenHook, `raise AttributeError("missing fixture API")\n`);
cli({ path: "notes.md" }, "AttributeError: missing fixture API", brokenHook);

const previous = process.env.HOUSE_GUARD_HOOKS_DIR;
process.env.HOUSE_GUARD_HOOKS_DIR = join(repo, "missing");
const missing = register((await import(new URL("./index.ts?missing", import.meta.url).href)).default);
if (previous === undefined) delete process.env.HOUSE_GUARD_HOOKS_DIR;
else process.env.HOUSE_GUARD_HOOKS_DIR = previous;
symlinkSync(".git/docket/go/demo-1", join(repo, "alias"));
mkdirSync(join(repo, "questions"));
symlinkSync("../notes.md", join(repo, "questions/linked.md"));
for (const tool of ["edit", "write"]) {
	const input = (path: string, content = "3") => tool === "write" ? { path, content }
		: { path, edits: [{ oldText: "2", newText: content }] };
	// File tools are judged by destination only. Go marks live in the go store, so a ticket
	// file whose text mentions go is an ordinary ticket edit (dot-qgq); the shell rule above stays.
	for (const [path, text] of records) {
		if (path === "tickets/demo-1.md") await verdict("allow", tool, input(path, text), "", { label: "legacy go text" });
		else await verdict("block", tool, input(path, text), owner);
	}
	for (const path of ["alias", "questions/linked.md", "@.git/docket/build-limit", `file://${repo}/questions/q.md`,
		join(repo, "questions/owner's file.md"), "~/.config/docket/config.toml"]) {
		await verdict("block", tool, input(path), owner);
	}
	await verdict("block", tool, input("notes.md"), "docket-owner.py", { handler: missing, label: "missing hook" });
	for (const path of ["notes.md", "tickets/demo-1.md"]) {
		await verdict("allow", tool, input(path, "title: revised"));
	}
	// Prose is not a record: the destination decides, never the text (dot-qgq, sk-nda.12).
	for (const text of ["description: Use for tickets, doc paths, docket questions, steps, go marks, capacity or stages.",
		"docket check --clean-go --owner"]) {
		await verdict("allow", tool, input("skills/tickets/SKILL.md", text), "", { label: "prose" });
	}
	await verdict("block", tool, input("steps/s.json", "{}"), owner);
}

const lintBin = join(repo, "lint-bin");
mkdirSync(lintBin);
symlinkSync(shfmt, join(lintBin, "shfmt"));
// Keep the hook interpreter available when isolating the fixture from real CLIs.
const hookPython = execFileSync("sh", ["-c", "command -v python3.14 || command -v python3"],
	{ encoding: "utf8" }).trim();
symlinkSync(hookPython, join(lintBin, "python3"));
symlinkSync(execFileSync("sh", ["-c", "command -v bash"], { encoding: "utf8" }).trim(), join(lintBin, "bash"));
const docket = join(repo, "docket");
mkdirSync(docket);
const run = (...args: string[]) => execFileSync("git", ["-C", docket, ...args], { stdio: "pipe" });
const commit = () => run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fixture");
const add = (name: string, content: string) => {
	const path = join(docket, name);
	mkdirSync(dirname(path), { recursive: true });
	writeFileSync(path, content);
	run("add", "--", name);
};
const lint = async (want: "allow" | "block", label: string, reason = "This commit changes docket lint configuration") =>
	verdict(want, "bash", { command: "git commit -m fixture" }, reason, { cwd: docket, label });
const root = '[workspace.lints.clippy]\nunwrap_used="deny"\nall={level="warn",priority=-1}\n[profile.release]\noverflow-checks=true\n';
const member = "[lints]\nworkspace=true\n";
const priorPath = process.env.PATH;
process.env.PATH = `${lintBin}:/usr/bin:/bin`;
const questionFile = join(repo, "lint-question.json");
writeFileSync(join(lintBin, "docket"), `#!/bin/sh
[ "$PWD" = "$HOME/docket" ] || exit 1
case "$*" in
  'question ls --json') echo '['; cat "$HOME/lint-question.json"; echo ']' ;;
  'question show docket-q-0123456789abcdef --json') cat "$HOME/lint-question.json" ;;
  *) exit 1 ;;
esac\n`, { mode: 0o755 });
writeFileSync(questionFile, "");
run("init", "-q");
add("Cargo.toml", root);
add("member/Cargo.toml", member);
add("approved", "accept");
process.env.DOCKET_APPROVED = "yes";
const refusal = await lint("block", "bootstrap: local file and environment are not approval");
delete process.env.DOCKET_APPROVED;
const digest = refusal?.match(/Fingerprint: ([a-f0-9]{64})/)?.[1];
if (!digest) throw Error(`No lint fingerprint: ${refusal}`);
writeFileSync(questionFile, JSON.stringify({ id: "docket-q-0123456789abcdef", kind: "confirm", status: "answered",
	answer: "accept", ask: `Approve ${digest}?` }));
await lint("allow", "accepted bootstrap fingerprint");
commit();
add("Cargo.toml", root.replace("deny", "warn"));
writeFileSync(join(docket, "Cargo.toml"), root);
await lint("block", "staged unwrap_used change, restored worktree, stale approval");
add("Cargo.toml", root + '[dependencies]\na="1"');
writeFileSync(join(docket, "Cargo.toml"), root.replace("deny", "warn"));
await lint("allow", "staged dependency, unstaged lint");
for (const [label, text] of [
	["removed lint", root.replace('unwrap_used="deny"', "")],
	["new allow", root.replace("[profile.release]", 'foo="allow"\n[profile.release]')],
	["priority", root.replace("-1", "0")],
	["dotted key", 'workspace.lints.clippy.unwrap_used="allow"'],
	["inline table", 'workspace={lints={clippy={unwrap_used="allow"}}}'],
	["release overflow", root.replace("true", "false")],
	["nested profile", root + "[profile.dev.package.foo]\noverflow-checks=false"],
	["mixed dependency and lint", root.replace("deny", "warn") + '[dependencies]\na="1"'],
]) {
	add("Cargo.toml", text);
	await lint("block", label);
}
add("Cargo.toml", "broken = [");
await lint("block", "invalid TOML", "Cannot verify docket lint approval");
add("Cargo.toml", `workspace.lints.clippy = {all={priority=-1,level='warn'}, unwrap_used='deny'}
profile.release.overflow-checks = true # same policy`);
await lint("allow", "equivalent formatting");
add("Cargo.toml", root);
add("member/Cargo.toml", "");
await lint("block", "removed member inheritance");
for (const version of ["1", "2", ""]) {
	const deps = version ? `[dependencies]\na="${version}"\n[target.'cfg(unix)'.dependencies]\nb="${version}"\n` : "";
	add("Cargo.toml", root + deps + (version ? `[workspace.dependencies]\nc="${version}"` : ""));
	add("member/Cargo.toml", member + deps);
	add("Cargo.lock", `# ${version}`);
	await lint("allow", `dependencies and lock: ${version || "remove"}`);
	commit();
}
add("src/lib.rs", "pub fn draw() {}");
await lint("allow", "ordinary source");
add("src/lib.rs", '#[expect(clippy::float_arithmetic, reason = "pixels")]\npub fn draw() {}');
await lint("allow", "reasoned source expectation");
add("new/src/lib.rs", "pub fn sample() {}");
for (const text of ["", member + "extra=true", "lints.workspace=false"]) {
	add("new/Cargo.toml", text);
	await lint("block", `new member: ${text || "missing inheritance"}`);
}
add("new/Cargo.toml", member);
await lint("allow", "new member inherits exactly");
commit();
// The shared lint hook protects the four gate scripts, not every script in the repo.
add("scripts/sub/check", "helper");
await lint("allow", "unrelated helper under scripts");
commit();
for (const path of ["clippy.toml", ".clippy.toml", "rustfmt.toml", ".rustfmt.toml", "deny.toml", "rust-toolchain",
	"rust-toolchain.toml", "mise.toml", ".mise.toml", ".cargo/config.toml", "guard/lints.floor.toml",
	"guard/text-baseline.toml", "scripts/gate.sh", "scripts/lint_floor.py", "scripts/guard-text.sh",
	"scripts/guard_text.py", ".github/workflows/test.yml"]) {
	add(path, "x=true");
	await lint("block", `add ${path}`);
	commit();
	add(path, "x=false");
	await lint("block", `edit ${path}`);
	commit();
	run("rm", "-q", "--", path);
	await lint("block", `delete ${path}`);
	commit();
}
// Only the four gate scripts above are lint approval paths (dot-78e). Other scripts stay ordinary.
add("scripts/sub/check", "x=true");
await lint("allow", "add scripts/sub/check");
commit();
add("scripts/sub/check", "x=false");
await lint("allow", "edit scripts/sub/check");
commit();
run("rm", "-q", "--", "scripts/sub/check");
await lint("allow", "delete scripts/sub/check");
commit();
add("clippy.toml", "x=true");
commit();
run("mv", "clippy.toml", "ordinary");
await lint("block", "rename out");
commit();
run("mv", "ordinary", "clippy.toml");
await lint("block", "rename in");
commit();
run("update-index", "--chmod=+x", "clippy.toml");
await lint("block", "executable mode");
unlinkSync(join(docket, "clippy.toml"));
symlinkSync("Cargo.toml", join(docket, "clippy.toml"));
run("add", "clippy.toml");
await lint("block", "symlink mode");
// check() has resolved the real hooks. Use only the scratch checkout and tools for merge lookups.
process.env.PATH = priorPath;
const bin = join(repo, "bin");
mkdirSync(bin);
symlinkSync(shfmt, join(bin, "shfmt"));
for (const tool of ["bash", "cat", "dirname", "jq", "grep", "sed", "python3", "git"]) {
	const path = tool === "python3" ? hookPython : execFileSync("sh", ["-c", `command -v ${tool}`], { encoding: "utf8" }).trim();
	symlinkSync(path, join(bin, tool));
}
git("remote", "add", "origin", "https://github.com/example/project.git");
process.env.PATH = bin;
process.env.GH_HOST = "github.com";
const head = "a".repeat(40);
const pin = `--match-head-commit ${head}`;
const merge = `gh pr merge 42 --merge ${pin}`;
const url = "https://github.com/example/project/pull/42";
const stub = (name: string, body: string) => writeFileSync(join(bin, name), `#!/bin/sh\n[ "$PWD" = "$HOME" ] || exit 1\n${body}\n`, { mode: 0o755 });
stub("gh", `[ "$*" = 'repo view --json url' ] || exit 1
echo '{"url":"https://github.com/example/project"}'`);
expect("allow", merge, repo);
writeFileSync(join(repo, ".config/docket/require-merge-approval"), "");
const unreadable = `Could not read approval for ${url}`;
const unexpected = `Unexpected approval response for ${url}`;
const absent = `No approval on record for ${url}`;
expect("block", merge, repo, `Check docket pull checkout ${url}`); // docket missing
const record = (value: unknown, status = 0) => {
	writeFileSync(join(repo, "record.json"), typeof value === "string" ? value : JSON.stringify(value));
	stub("docket", `if [ "$*" = 'pull checkout ${url} --json' ]; then
  echo '{"checkout":${JSON.stringify(repo)},"reason":"tracked"}'
  exit 0
fi
[ "$#" = 4 ] && [ "$*" = 'pull show ${url} --json' ] || exit 1
cat record.json || exit 1
exit ${status}`);
};
const approved = { version: 1, pull: url, head, approved: true, reason: "owner_approved" };
const noApproval = { ...approved, approved: false, reason: "missing" };
const moved = "b".repeat(40);
record(noApproval);
expect("block", merge, repo, absent);
for (const [changes, reason] of [
	[{ approved: 1 }, absent], [{ reason: "missing" }, absent],
	[{ version: true }, unexpected], [{ extra: true }, unexpected],
	[{ pull: url + "0" }, unexpected], [{ pull: url.replace("example", "another") }, unexpected],
	[{ head: undefined }, unexpected], [{ head: moved }, `Wrong head pin for ${url}`],
] as const) {
	record({ ...approved, ...changes });
	expect("block", merge, repo, reason);
}
record({ ...noApproval, head: moved, reason: "stale" });
expect("block", merge.replace(head, moved), repo, absent);
record(approved, 1); // Even valid stdout cannot override a failed lookup.
expect("block", merge, repo, unreadable);
record(`{"approved":false,${JSON.stringify(approved).slice(1)}`);
expect("block", merge, repo, unreadable);
record("not JSON");
expect("block", merge, repo, unreadable);
const spellings = ["gh pr merge 42 --merge", "true && /usr/bin/gh pr merge -md 42", `gh pr merge '${url}' -d`,
	`gh pr merge ${url} --merge`, "gh pr merge -R example/project --subject 'release 43' 42",
	"gh --repo=example/project pr merge 42", "gh pr merge 42 --repo example/project"].map(cmd => `${cmd} ${pin}`);
record(noApproval);
for (const cmd of spellings) expect("block", cmd, repo, absent);
record(approved);
for (const cmd of spellings) expect("allow", cmd, repo);
// Docket also allows records-only, project-type and carried-approval merges. The installed guard refuses
// them on purpose: only the owner's approval of this exact head counts.
for (const reason of ["records_only", "type_personal", "type_prototyping"]) {
	const verdict = { ...approved, approved_at: null, reason };
	const { approved_at: _, ...noTime } = verdict;
	for (const value of [verdict, noTime]) {
		record(value);
		for (const cmd of spellings) expect("block", cmd, repo, absent);
		expect("block", `${merge} --auto`, repo, "Remove --auto");
	}
}
record({ ...approved, reason: "approval_carried", approved_head: moved });
expect("block", merge, repo, absent);
record(approved);
expect("allow", `cd ${repo} && gh pr merge 42 ${pin}`);
expect("block", "gh pr merge", repo);
expect("block", "gh pr merge 42 --merge", repo, "Require --match-head-commit");
expect("block", `${merge} ${pin}`, repo, "Duplicate head pin");
expect("block", `${merge} --auto`, repo, "Remove --auto");
expect("block", `gh pr merge ${pin}`, repo, "Cannot identify pull request");
expect("allow", "gh pr view 42 --json mergeStateStatus", repo);
for (const cmd of ["gh pr merge --merge", "gh pr merge $PR", "gh pr merge 42 43",
	"gh pr merge --body 42 43", "gh pr merge -R other/project 42", `gh pr merge ${url}0`,
	`${merge}; gh pr merge 43`, `${merge}\ngh pr merge 43`, `GH_REPO=other/project ${merge}`,
	`bash -c '${merge}'`, "echo `gh pr merge 43`", `${merge} && rm notes.md`]) expect("block", cmd, repo);

const timeoutMessage = "git did not answer within 2 seconds, so the guard could not tell whether this path is a docket record. Try again once git responds.";
const queryMessage = "Check docket guard paths --json and run task docket:install if outdated.";
writeFileSync(join(bin, "docket-owner.py"), `class QueryFailure(ValueError):
    pass

class GitTimeout(QueryFailure):
    pass

def file_write(path, cwd):
    if path.name == 'git-timeout.md':
        raise GitTimeout(${JSON.stringify(timeoutMessage)})
    if path.name == 'query-failure.md':
        raise QueryFailure(${JSON.stringify(queryMessage)})
    raise ValueError('ordinary owner refusal')
`);
// Exercise silent exit 2 independently of the installed dotfiles hook version.
process.env.HOUSE_GUARD_HOOKS_DIR = bin;
const scratch = await import(new URL("./index.ts?scratch", import.meta.url).href);
if (previous === undefined) delete process.env.HOUSE_GUARD_HOOKS_DIR;
else process.env.HOUSE_GUARD_HOOKS_DIR = previous;
const scratchCall = register(scratch.default);
for (const [path, reason] of [
	["git-timeout.md", timeoutMessage],
	["query-failure.md", queryMessage],
	["owner-refusal.md", "Docket: ask the owner through a docket question."],
]) {
	assert.deepEqual(await scratchCall({ type: "tool_call", toolName: "write",
		input: { path, content: "change" } }, { cwd: repo }),
		{ block: true, reason: `BLOCKED: docket-owner.py: ${reason}` }, path);
	console.log(`ok   scratch write refusal: ${path}`);
}

writeFileSync(join(bin, "block-sensitive-commit.sh"), "#!/bin/sh\nexit 0\n", { mode: 0o755 });
const shellHook = join(bin, "block-dangerous-shell.sh");
for (const status of [0, 2]) {
	writeFileSync(shellHook, `#!/bin/sh\nexit ${status}\n`, { mode: 0o755 });
	const reason = scratch.check(merge, repo);
	const ok = reason === (status === 0 ? undefined : `BLOCKED: ${shellHook} refused the command.`);
	if (!ok) failed++;
	console.log(`${ok ? "ok  " : "FAIL"} scratch hook: silent exit ${status}`);
}

const roleReason = "BLOCKED: coordinator-only: write an instruction note on the ticket instead";
writeFileSync(shellHook, `#!/bin/sh\necho '${roleReason}' >&2\nexit 2\n`);
assert.deepEqual(await register(scratch.default)({ type: "tool_call", toolName: "bash",
	input: { command: "docket close demo-1" } }, { cwd: repo }), { block: true, reason: roleReason });
console.log("ok   coordinator-only refusal passed through unchanged");

// Exercise the installed guard too: a coordinator outside its launch checkout is a conflict.
const roleBin = join(repo, "role-bin");
mkdirSync(roleBin);
writeFileSync(join(roleBin, "hc"), `#!/bin/sh
case "$*" in
  'get t991 --json') echo '{"address":"t991","state":"live","cwd":"/","labels":{"role":"coordinator"}}' ;;
  'get t992 --json') echo '{"address":"t992","state":"live","cwd":"/","labels":{"ticket":"demo-1","scratch":"1"}}' ;;
  *) exit 1 ;;
esac
`, { mode: 0o755 });
process.env.PATH = `${roleBin}:${priorPath}`;
const closeTicket = { command: "docket close demo-1 --reason done" };
process.env.HC_TERMINAL_ID = "t992";
await verdict("allow", "bash", closeTicket, "", { label: "scratch terminal" });
process.env.HC_TERMINAL_ID = "t991";
await verdict("block", "bash", closeTicket, roleReason, { label: "coordinator outside checkout" });

rmSync(repo, { recursive: true, force: true });
console.log(failed ? `${failed} FAILED` : "all ok");
process.exit(failed ? 1 : 0);
