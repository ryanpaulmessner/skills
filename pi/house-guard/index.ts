import type { AgentBeforeSettleEvent, EditToolInput, ExtensionAPI, WriteToolInput } from "@earendil-works/pi-coding-agent";
import { execFile, spawnSync } from "node:child_process";
import { accessSync, constants, existsSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

// Feed the shared hooks PreToolUse JSON. Check approval paths first, independently of hook version.
// A machine can keep its own command rules in hooks and Docket's in docket-hooks. Run both sets, as
// Claude Code does: choosing one folder would silently drop the other's rules.
const override = process.env.HOUSE_GUARD_HOOKS_DIR;
const searched = override ? [override] : ["hooks", "docket-hooks"].map((d) => join(homedir(), ".claude", d));
const found = searched.filter((d) => existsSync(d));
export const docketDir = searched.find((d) => existsSync(join(d, "docket-owner.py")));
const fileCheck = fileURLToPath(new URL("./check-file.py", import.meta.url));
const hooks = found.flatMap((d) => ["block-dangerous-shell.sh", "block-sensitive-commit.sh"].map((f) => join(d, f)));

export function check(command: string, cwd: string): string | undefined {
	if (!found.length) return `BLOCKED: house-guard found no hooks in ${searched.join(" or ")}.`;
	const refusal = checkDestination({ command, cwd });
	if (refusal) return refusal;
	const input = JSON.stringify({ tool_name: "Bash", tool_input: { command }, cwd });
	for (const hook of hooks) {
		const r = spawnSync(hook, { input, encoding: "utf8", timeout: 15_000 });
		if (r.status === 0) continue;
		if (r.status === 2) return r.stderr.trim() || `BLOCKED: ${hook} refused the command.`;
		// Fail closed: a guard that cannot run must not wave commands through.
		const why = r.error?.message ?? (r.stderr.trim() || `exit ${r.status ?? r.signal}`);
		return `BLOCKED: house-guard could not run ${hook} (${why}).\nCommand: ${command}`;
	}
	return undefined;
}

// Preserve .. until Python checks both Pi's normalized path and the filesystem path.
function target(raw: string) {
	const path = raw.replace(/[\u00A0\u2000-\u200A\u202F\u205F\u3000]/g, " ").replace(/^@/, "");
	if (path === "~" || path.startsWith("~/")) return homedir() + path.slice(1);
	return path.startsWith("file://") ? fileURLToPath(path) : path;
}

function checkDestination(request: { cwd: string } & ({ path: string } | { command: string })) {
	// Only a file write runs docket-owner.py. A command check needs just its folder.
	if (!docketDir && "path" in request) return `BLOCKED: house-guard found no docket-owner.py in ${searched.join(" or ")}.`;
	const hook = join(docketDir ?? found[0], "docket-owner.py");
	const input = JSON.stringify(request);
	// The installed hooks can need a newer Python than python3. Their launcher picks it and adds -I.
	const launcher = join(docketDir ?? found[0], "hook-python.sh");
	const [python, flags] = existsSync(launcher) ? [launcher, []] : ["python3", ["-I"]];
	const r = spawnSync(python, [...flags, fileCheck, hook],
		{ input, encoding: "utf8", timeout: 15_000 });
	if (r.status === 0 && r.stdout.trim() === "allow") return undefined;
	return `BLOCKED: docket-owner.py: ${r.error?.message || r.stderr?.trim() || "could not verify write"}`;
}

type StopResult = { reason?: string; notice?: string };

function stopHook(name: string, timeout: number, input: string): Promise<StopResult> {
	return new Promise((resolve) => {
		// Python also exits 2 when it cannot open the script. That isn't a Stop block.
		const dir = docketDir ?? searched[0];
		const script = join(dir, name);
		try {
			accessSync(script, constants.R_OK);
		} catch (error) {
			return resolve({ notice: `house-guard: ${error}` });
		}
		const child = execFile(join(dir, "hook-python.sh"), ["--stop", script],
			{ timeout, killSignal: "SIGKILL", encoding: "utf8" }, (error, stdout, stderr) => {
				const notice = stderr.trim();
				if (error?.code === 2) return resolve({ reason: notice || `${name} blocked Stop.` });
				if (error) return resolve({ notice: `house-guard: ${name}: ${notice || error.message}` });
				if (!stdout.trim()) return resolve({ notice });
				try {
					const result = JSON.parse(stdout);
					if (result.decision === "block" && typeof result.reason === "string" && result.reason.trim()) {
						return resolve({ reason: result.reason, notice });
					}
				} catch { /* Invalid hook output is diagnostic, never a reason to continue. */ }
				resolve({ notice: `house-guard: invalid Stop response from ${name}` });
			});
		// A broken wrapper may exit before reading stdin. Report its exit above.
		child.stdin?.on("error", () => {}).end(input);
	});
}

// recorded-asks reads Claude JSONL. Project only successful Bash calls since the
// last prompt; neither tool output nor the rest of the conversation belongs here.
function bashTranscript(messages: AgentBeforeSettleEvent["context"]["contextMessages"]) {
	const commands = new Map<string, string>();
	const lines: string[] = [];
	for (const message of messages.slice(messages.findLastIndex(m => m.role === "user") + 1)) {
		if (message.role === "assistant") {
			for (const block of message.content) {
				if (block.type === "toolCall" && block.name === "bash" && typeof block.arguments.command === "string") {
					commands.set(block.id, block.arguments.command);
				}
			}
		} else if (message.role === "toolResult" && !message.isError) {
			const id = message.toolCallId;
			const command = commands.get(id);
			if (!command) continue;
			const call = { type: "tool_use", id, name: "Bash", input: { command } };
			const result = { type: "tool_result", tool_use_id: id };
			lines.push(JSON.stringify({ type: "assistant", message: { content: [call] } }),
				JSON.stringify({ type: "user", message: { content: [result] } }));
		}
	}
	return lines.join("\n");
}

async function checkStop(event: AgentBeforeSettleEvent, cwd: string) {
	const messages = event.context.contextMessages;
	const last = messages.findLast(m => m.role === "assistant");
	const text = last?.content.filter(b => b.type === "text").map(b => b.text).join("\n") ?? "";
	const transcript = text.includes("?") && bashTranscript(messages);
	let dir: string | undefined;
	try {
		if (transcript) dir = mkdtempSync(join(tmpdir(), "house-guard-stop-"));
		const path = dir && join(dir, "commands.jsonl");
		if (path && transcript) writeFileSync(path, transcript, { mode: 0o600 });
		const input = JSON.stringify({ hook_event_name: "Stop", stop_hook_active: false,
			cwd, last_assistant_message: text, transcript_path: path });
		return await Promise.all([
			stopHook("recorded-asks.py", 5000, input), stopHook("stalled-go.py", 15000, input),
		]);
	} finally {
		if (dir) rmSync(dir, { recursive: true, force: true });
	}
}

export default function (pi: ExtensionAPI) {
	let stopActive = false;
	pi.on("agent_settled", () => { stopActive = false; });
	pi.on("agent_before_settle", async (event, ctx) => {
		if (stopActive || event.outcome !== "completed" || event.continue) return;
		const results: StopResult[] = await checkStop(event, ctx.cwd).catch(error => [
			{ notice: `house-guard: Stop check failed: ${error}` },
		]);
		const reasons = results.map(r => r.reason).filter(Boolean);
		const notices = new Set(results.map(r => r.notice).filter(Boolean));
		if (!reasons.length && !notices.size) return;
		stopActive = true;
		return { entries: [...event.entries, { type: "custom_message", customType: "house-guard",
			content: [...reasons, ...notices].join("\n\n"), display: false }], continue: reasons.length > 0 };
	});

	pi.on("tool_call", async (event, ctx) => {
		let reason;
		if (event.toolName === "bash") {
			reason = check(String(event.input.command ?? ""), ctx.cwd);
		} else if (event.toolName === "edit" || event.toolName === "write") {
			const input = event.input as EditToolInput | WriteToolInput;
			reason = checkDestination({ path: target(input.path), cwd: ctx.cwd });
		}
		return reason ? { block: true, reason } : undefined;
	});
}
