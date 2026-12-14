// Run: node pi/house-guard/test.ts  (Node >= 23 strips the types). Exits 1 on any wrong verdict.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, symlinkSync, unlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import guard, { check } from "./index.ts";

const repo = mkdtempSync(join(process.env.TMPDIR ?? tmpdir(), "house-guard-"));
// An inherited index or worktree overrides even git -C. No fixture may use the caller's repository.
for (const key of Object.keys(process.env)) if (key.startsWith("GIT_")) delete process.env[key];
process.env.GIT_CONFIG_NOSYSTEM = "1";
process.env.HOME = repo;
process.env.XDG_CONFIG_HOME = join(repo, ".config");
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

type Input = { command?: string; path?: string };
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
for (const path of ["clippy.toml", ".clippy.toml", "rustfmt.toml", ".rustfmt.toml", "deny.toml", "rust-toolchain",
	"rust-toolchain.toml", "mise.toml", ".mise.toml", ".cargo/config.toml", "guard/lints.floor.toml",
	"guard/text-baseline.toml", "scripts/sub/check", ".github/workflows/test.yml"]) {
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
// check() has resolved the real hooks. Isolate their switch, PATH and question store.
process.env.PATH = priorPath;
const bin = join(repo, "bin");
mkdirSync(bin);
for (const tool of ["bash", "cat", "dirname", "jq", "grep", "sed", "python3"]) {
	const path = execFileSync("sh", ["-c", `command -v ${tool}`], { encoding: "utf8" }).trim();
	symlinkSync(path, join(bin, tool));
}
process.env.PATH = bin;
process.env.GH_HOST = "github.com";
const merge = "gh pr merge 42 --squash";
const url = "https://github.com/example/project/pull/42";
const stub = (name: string, body: string) => writeFileSync(join(bin, name), `#!/bin/sh\n[ "$PWD" = "$HOME" ] || exit 1\n${body}\n`, { mode: 0o755 });
stub("gh", `[ "$*" = 'repo view --json url' ] || exit 1\necho '{"url":"https://github.com/example/project"}'`);
expect("allow", merge, repo);
writeFileSync(join(repo, ".config/docket/require-merge-approval"), "");
expect("block", merge, repo, "docket question ls --json failed"); // docket missing
stub("docket", `[ "$*" = 'question ls --json' ] || exit 1\ncat questions.json`);
const questions = (...items: unknown[]) => writeFileSync(join(repo, "questions.json"), JSON.stringify(items));
questions();
expect("block", merge, repo, `docket question new --ticket TICKET --kind confirm --title 'Merge PR?' --ask 'Merge this pull request?' --recommend yes --evidence ${url}`);
const accepted = { kind: "confirm", status: "answered", answer: "accept", evidence: [url] };
for (const changes of [
	{ status: "open", answer: null }, { answer: { write: "no" } }, { answer: { write: "accept" } },
	{ kind: "text" }, { evidence: [url + "0"] }, { evidence: [url.replace("example", "another")] },
	{ evidence: url }, { status: "open", history: [{ action: "accept" }] },
]) {
	questions({ ...accepted, ...changes });
	expect("block", merge, repo, `No accepted confirm question for ${url}`);
}
writeFileSync(join(repo, "questions.json"), "not JSON");
expect("block", merge, repo, "invalid JSON");
const spellings = [merge, "true && /usr/bin/gh pr merge -sd 42", `gh pr merge --auto '${url}' -d`,
	`gh pr merge ${url} --merge`, "gh pr merge -R example/project --subject 'release 43' 42",
	"gh --repo=example/project pr merge 42", "gh pr merge 42 --repo example/project"];
questions();
for (const cmd of spellings) expect("block", cmd, repo, `No accepted confirm question for ${url}`);
questions(accepted);
for (const cmd of spellings) expect("allow", cmd, repo);
expect("allow", `cd ${repo} && gh pr merge 42`);
expect("block", "gh pr merge", repo, "Cannot identify pull request");
expect("allow", "gh pr view 42 --json mergeStateStatus", repo);
for (const cmd of ["gh pr merge --squash", "gh pr merge $PR", "gh pr merge 42 43",
	"gh pr merge --body 42 43", "gh pr merge -R other/project 42", `gh pr merge ${url}0`,
	`${merge}; gh pr merge 43`, `${merge}\ngh pr merge 43`, `GH_REPO=other/project ${merge}`,
	`bash -c '${merge}'`, "echo `gh pr merge 43`", `${merge} && rm notes.md`]) expect("block", cmd, repo);

execFileSync("/usr/bin/rm", ["-rf", repo]);
console.log(failed ? `${failed} FAILED` : "all ok");
process.exit(failed ? 1 : 0);
