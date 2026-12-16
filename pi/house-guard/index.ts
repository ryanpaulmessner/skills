import type { EditToolInput, ExtensionAPI, WriteToolInput } from "@earendil-works/pi-coding-agent";
import { spawnSync } from "node:child_process";
import { homedir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

// Feed the shared hooks PreToolUse JSON. Check approval paths first, independently of hook version.
const hooksDir = process.env.HOUSE_GUARD_HOOKS_DIR ?? join(homedir(), ".claude", "hooks");
const fileCheck = fileURLToPath(new URL("./check-file.py", import.meta.url));
const hooks = ["block-dangerous-shell.sh", "block-sensitive-commit.sh"].map((f) => join(hooksDir, f));

export function check(command: string, cwd: string): string | undefined {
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
	const hook = join(hooksDir, "docket-owner.py");
	const input = JSON.stringify(request);
	const r = spawnSync("python3", ["-I", fileCheck, hook],
		{ input, encoding: "utf8", timeout: 15_000 });
	if (r.status === 0 && r.stdout.trim() === "allow") return undefined;
	return `BLOCKED: docket-owner.py: ${r.error?.message || r.stderr?.trim() || "could not verify write"}`;
}

export default function (pi: ExtensionAPI) {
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
