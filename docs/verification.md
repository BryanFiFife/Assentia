# Release verification

Assentia 1.0.0 was release-tested on 2026-08-20.

## Passed

- Python syntax compilation across package, examples, and tests
- 20/20 pytest cases
- Deterministic classifier coverage for all four public banner states
- Essential-only, strict, and allow-all policy behaviour
- Fail-closed handling of unknown and invalid states
- Policy validation, atomic persistence, and domain/subdomain overrides
- Custom classifier injection
- Ollama response parsing using a local mocked endpoint
- MCP public tool namespace registration
- Chromium browser regression proving an essential-only policy does not click `Accept all`

## Environment limitation

A live external-site Playwright navigation could not be completed in the release environment because outbound browser traffic is administratively blocked. Chromium returned `net::ERR_BLOCKED_BY_ADMINISTRATOR` for the live-site check. The included Playwright demo is therefore shipped for live validation by maintainers or CI environments with normal outbound browser access.

## Security boundary

The MCP layer constrains cooperating agents. It cannot force an agent to invoke Assentia. Browser-host or network-layer enforcement is required for a non-bypassable boundary.
