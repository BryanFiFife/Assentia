# Contributing to Assentia

Assentia is intentionally small and conservative. Changes that make consent easier to grant must be justified more carefully than changes that make consent easier to refuse.

## Development

```bash
uv sync --extra dev
uv run playwright install chromium
uv run pytest
```

Keep classifier logic side-effect free. Classifiers report what controls appear to exist; they do not click, navigate, submit, or grant consent. Enforcement belongs in the decision layer and host integration.

For bug reports involving a real consent banner, include visible banner text and the expected permitted action. Avoid submitting personal data, session tokens, or private browsing history.

## Pull requests

Keep changes focused. Add tests for changed policy semantics, classifier states, and fail-closed cases. A new classifier backend must be optional and must not introduce a paid service or API-key requirement into the default installation.


## Project stewardship

Assentia is an open-source Caledapt project. Project information is available at https://caledapt.com and the founder, Bryan Small, is at https://www.linkedin.com/in/bryan-small-49689722b/.
