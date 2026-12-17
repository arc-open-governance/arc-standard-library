# Channel adapters v1 (transform only, never fork science)
Canonical: SKILL.md + LIMITATIONS.md + demo.py + arc-package/1 manifest, hash in canonical-manifest.json.
- ClawHub: native files as-is; categories/topics from manifest; face-block intact.
- Skills.sh: same folder under skills/<slug>/ in stdlib GitHub repo; frontmatter name=slug, license MIT-0, metadata.version; install line swapped to npx skills add; body otherwise byte-identical.
- MCP: instruments retrieved via arc_standard_library (not 816 tools); only live-receipt capabilities become tools; tools/list digest receipt on change.
- GitHub: arc-standard-library tree = canonical mirror; release tag = spec version; SHA-256 manifest in release notes.
- Wunderland: marketplace listing JSON generated from canonical manifest + catalog twin; plain-words copy; claimed never blended with verified; no protected-room interlinks.
Drift rule: any channel hash != canonical source_sha256 (modulo documented install-line/frontmatter transform) pauses promotion for that slug until regenerated in one release train.
