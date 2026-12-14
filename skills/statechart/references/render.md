# Render a chart

`scripts/render.ts` renders `chart.mmd` with `pele@1.9.0` (a dependency in `scripts/package.json`) and styles it with `scripts/theme.css`. Change the look in `theme.css` only, so the SVG and the report page stay the same.

Options passed to Pele's `render`: `{ limit: 1_000_000, outputLimit: 8_000_000, maxEdges: 10_000, fontFamily, fontSize: 14, padding: 20 }`. Pele's default limits are smaller than a chart of 500 states can be. When Pele throws, the page shows the error in place of the chart; give the user the Mermaid text from `chart.mmd` too.

## Classes `theme.css` styles

- Pele's own: `.pele-node`, `.pele-label`, `.pele-edges`, `.pele-marker`, `.pele-edge-label`, `.pele-cluster`, `.pele-cluster-label`, `.pele-state-start`, `.pele-title`, through the `--pele-*` variables (Pele ignores Mermaid `theme` and `themeVariables`).
- Group colours from the view's `colors`: `blue`, `orange`, `purple`, `yellow`, `teal`, `tan`, `pink`.
- Marks from the command: `breaks`, `mayBreak` (fill and text), `bugPath`, `repeats` (border). Pele writes a `classDef` colour as a `style` attribute, which wins over a normal CSS rule, so the mark rules use `!important` and come after the group colours. `breaks` comes last, so a broken state on a bug path keeps its red border.

Every colour is a token on `:root`, redefined under `prefers-color-scheme: dark` (guarded by `:root:not([data-theme="light"])`) and under `:root[data-theme="dark"]`, so the page and the SVG follow the viewer's theme.
