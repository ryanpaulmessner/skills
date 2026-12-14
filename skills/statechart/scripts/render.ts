// Render a statechart run folder (chart.mmd + report.md) to a themed chart.svg and a chart.html report page.
// Usage: render.ts OUT_DIR [--name "Short name"] [--rule "RULE=reader sentence"]... [--note "text"]... [--rerun "command"]
import { render } from "pele";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const theme = readFileSync(join(here, "theme.css"), "utf8");

const args = process.argv.slice(2);
const out = args.find((a, i) => !a.startsWith("--") && !(i > 0 && args[i - 1].startsWith("--")));
if (!out) {
  console.error('usage: render.ts OUT_DIR [--name "..."] [--rule "RULE=sentence"]... [--note "..."]... [--rerun "cmd"]');
  process.exit(2);
}
const flag = (name: string) => args.flatMap((a, i) => (a === `--${name}` && args[i + 1] !== undefined ? [args[i + 1]] : []));
const sentences = new Map(flag("rule").map((r) => [r.slice(0, r.indexOf("=")), r.slice(r.indexOf("=") + 1)] as [string, string]));

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const FONT = '"Hanken Grotesk", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif';
const OPTS = { limit: 1_000_000, outputLimit: 8_000_000, maxEdges: 10_000, fontFamily: FONT, fontSize: 14, padding: 20 };

// ---- report.md ----
const reportPath = join(out, "report.md");
const report = existsSync(reportPath) ? readFileSync(reportPath, "utf8") : "";
const lines = report.split("\n");
const modelName = (lines.find((l) => l.startsWith("# ")) ?? "# Statechart").slice(2).trim();
type Section = { head: string; body: string[] };
const intro: string[] = [];
const sections: Section[] = [];
for (const line of lines) {
  if (line.startsWith("# ") || line.startsWith("Wrote ")) continue;
  if (line.startsWith("## ")) sections.push({ head: line.slice(3).trim(), body: [] });
  else if (line.trim()) (sections.at(-1)?.body ?? intro).push(line.trim());
}
const broken = sections.filter((s) => / (breaks|may break)$/.test(s.head));
const holds = sections.find((s) => s.head === "Rules that hold");
const unchecked = sections.find((s) => s.head === "Rules not checked");
const others = sections.filter((s) => !broken.includes(s) && s !== holds && s !== unchecked);
const list = (s?: Section) => (s ? s.body.join(", ").split(/,\s*/).filter(Boolean) : []);

// ---- chart ----
const mmdPath = join(out, "chart.mmd");
const mmd = existsSync(mmdPath) ? readFileSync(mmdPath, "utf8") : "";
const chartTitle = /^---\s*\ntitle:\s*"?(.*?)"?\s*\n---/m.exec(mmd)?.[1] ?? modelName;
let svgPage = "";
let svgError = "";
if (mmd) {
  try {
    const body = mmd.replace(/^---[\s\S]*?---\s*\n/, ""); // the page shows the title itself
    svgPage = render(body, OPTS).svg;
    const standalone = render(mmd, OPTS).svg.replace(/^(<svg[^>]*>)/, `$1<style>${theme}</style>`);
    writeFileSync(join(out, "chart.svg"), standalone);
  } catch (e) {
    svgError = e instanceof Error ? e.message : String(e);
  }
}

// ---- page ----
const name = flag("name")[0] ?? `${modelName} statechart`;
const holdNames = list(holds);
const skipNames = list(unchecked);
const chips = [
  broken.length ? `<span class="sc-chip is-break">${broken.length} ${broken.length === 1 ? "rule breaks" : "rules break"}</span>` : "",
  holdNames.length ? `<span class="sc-chip is-hold">${holdNames.length} hold</span>` : "",
  skipNames.length ? `<span class="sc-chip is-skip">${skipNames.length} not checked</span>` : "",
].join("");

const ruleCard = (s: Section) => {
  const rule = s.head.replace(/ (breaks|may break)$/, "");
  const maybe = s.head.endsWith("may break");
  const steps = s.body.filter((l) => /^\d+\.\s/.test(l)).map((l) => l.replace(/^\d+\.\s*/, ""));
  const prose = s.body.filter((l) => !/^\d+\.\s/.test(l) && !/^The shortest path/.test(l));
  const li = steps
    .map((st) => {
      const i = st.indexOf(": ");
      return i < 0
        ? `<li><span class="sc-step-state">${esc(st)}</span></li>`
        : `<li><span><span class="sc-step-act">${esc(st.slice(0, i))} →</span> <span class="sc-step-state">${esc(st.slice(i + 2))}</span></span></li>`;
    })
    .join("");
  return `<article class="sc-rule${maybe ? " is-maybe" : ""}"><h3>${esc(rule)}</h3>${
    sentences.has(rule) ? `<p>${esc(sentences.get(rule)!)}</p>` : ""
  }${prose.map((p) => `<p>${esc(p)}</p>`).join("")}${li ? `<ol class="sc-path">${li}</ol>` : ""}</article>`;
};

const notes = [...intro, ...others.flatMap((s) => [`${s.head}: ${s.body.join(" ")}`]), ...flag("note")];
const rerun = flag("rerun")[0];

const html = `<title>${esc(name)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap">
<style>${theme}</style>
<main class="sc">
  <header class="sc-head">
    <div class="sc-eyebrow">Statechart check · TLC model ${esc(modelName)}</div>
    <h1>${esc(chartTitle)}</h1>
    ${intro[0] ? `<p class="sc-sub">${esc(intro[0])}</p>` : ""}
    <div class="sc-tally">${chips}</div>
  </header>
  <section class="sc-chart" aria-label="State chart">
    <div class="sc-chart-bar">
      <div class="sc-key"><span><i class="k-break"></i>breaks a rule</span><span><i class="k-maybe"></i>may break</span><span><i class="k-path"></i>shortest path to a break</span></div>
      ${svgPage ? `<div class="sc-zoom" role="group" aria-label="Chart size"><button type="button" id="sc-fit" aria-pressed="true">Fit</button><button type="button" id="sc-full" aria-pressed="false">Full size</button></div>` : ""}
    </div>
    ${
      svgPage
        ? `<div class="sc-canvas is-fit" id="sc-canvas">${svgPage}</div>`
        : `<div class="sc-empty">${svgError ? `The chart could not be drawn: ${esc(svgError)}` : "No chart: the model is above the chart budget and no rule breaks. The rule results below are complete."}</div>`
    }
  </section>
  ${broken.length ? `<section class="sc-section"><h2>Rules that break</h2><div class="sc-rules">${broken.map(ruleCard).join("")}</div></section>` : ""}
  ${holdNames.length ? `<section class="sc-section"><h2>Rules that hold</h2><div class="sc-holds">${holdNames.map((r) => `<code title="${esc(sentences.get(r) ?? "")}">${esc(r)}</code>`).join("")}</div></section>` : ""}
  ${skipNames.length ? `<section class="sc-section"><h2>Rules not checked</h2><div class="sc-holds is-skip">${skipNames.map((r) => `<code>${esc(r)}</code>`).join("")}</div></section>` : ""}
  ${notes.length > 1 ? `<section class="sc-section"><h2>About this model</h2><ul class="sc-notes">${notes.slice(1).map((n) => `<li>${esc(n)}</li>`).join("")}</ul></section>` : ""}
  ${rerun ? `<section class="sc-section"><h2>Run it again</h2><div class="sc-cmd"><pre id="sc-rerun">${esc(rerun)}</pre><button type="button" id="sc-copy">Copy</button></div></section>` : ""}
</main>
<script>
(() => {
  const c = document.getElementById("sc-canvas"), fit = document.getElementById("sc-fit"), full = document.getElementById("sc-full");
  if (c && fit && full) {
    const set = (f) => { c.classList.toggle("is-fit", f); fit.setAttribute("aria-pressed", String(f)); full.setAttribute("aria-pressed", String(!f)); };
    fit.addEventListener("click", () => set(true));
    full.addEventListener("click", () => set(false));
    const svg = c.querySelector("svg"), w = svg && Number(svg.getAttribute("width"));
    if (w && c.clientWidth / w < 0.7) set(false); // fitting would make labels unreadable

  }
  const b = document.getElementById("sc-copy"), pre = document.getElementById("sc-rerun");
  if (b && pre) b.addEventListener("click", () => {
    const done = () => { b.textContent = "Copied"; setTimeout(() => (b.textContent = "Copy"), 1500); };
    navigator.clipboard?.writeText(pre.textContent).then(done, () => { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); });
  });
})();
</script>
`;
writeFileSync(join(out, "chart.html"), html);
console.log(`Wrote ${join(out, "chart.html")}${svgPage ? ` and ${join(out, "chart.svg")}` : ""}`);
