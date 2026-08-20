# Changelog

Assentia is developed and released by [Caledapt](https://caledapt.com).

All notable changes to Assentia are documented here.

## 1.0.0 - 2026-08-20

First public release.

- Local FastMCP server exposing `consent.choose`, `consent.get_policy`, and `consent.set_policy`
- Global policy with domain-specific overrides
- Deterministic, zero-network default classifier
- Optional local Ollama classifier backend
- Custom classifier injection hook
- Fail-closed decisions for unknown and unsupported consent UI
- Playwright integration example
- Browser-level regression test preventing `Accept all` under an essential-only policy
- GitHub Actions CI and contribution/security templates
