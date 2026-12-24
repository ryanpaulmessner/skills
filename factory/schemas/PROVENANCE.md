# Vendored Open Factory Spec (OFS 0.2.0) Schemas

These JSON Schema (Draft 2020-12) files are vendored read-only copies from the upstream Open Factory Spec repository. Do not edit them locally; re-vendor from upstream when updating the pin.

- Source repository: `https://github.com/warpdotdev/open-factory-spec`
- Spec version: `0.2.0`
- Pinned commit: `131a6e04ef01c287967a0470a55a9cf48b05b907`
- License: MIT (see repository root `THIRD_PARTY_NOTICES.md`)
- Vendored files (byte-identical to `schemas/` at the pinned commit):
  - `factory.schema.json`
  - `worker.schema.json`
  - `common.schema.json` (referenced by `factory.schema.json` and `worker.schema.json`)
  - `import.schema.json` (referenced by `common.schema.json`)
