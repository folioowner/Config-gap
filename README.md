# Config Gap

A small, offline CLI that finds missing, unexpected and duplicate environment-variable names before deployment. No external dependencies, network calls or secret values in reports.

## Why?

When developers add a variable to `.env.example`, teammates and CI configurations can fall out of sync. Config Gap compares two local dotenv files by **name**, not value. Intended for small web apps, Python projects and onboarding workflows. This is an initial release candidate; adoption has not yet been established.

## Quick start

Requires Python 3.9+. From this repository:

```sh
python -m pip install .
config-gap .env.example .env
```

Or without installation, from the repository root:

```sh
python -m config_gap examples/expected.env examples/local.env
```

Example output (the bundled example intentionally has a missing key):

```text
Missing: DATABASE_URL
Extra: DEBUG
Duplicate expected: none
Duplicate actual: none
```

Use `--strict` to fail on extra keys, or `--json` for machine-readable results. Exit codes: `0` pass; `1` mismatch or duplicates; `2` input or syntax error. Default comparison allows extra keys. Missing or empty **files** are not silently substituted; empty files are valid contracts. Values are not validated, expanded, or executed. An empty value still counts as a present key.

## CI example

Run against a sanitized test configuration, never upload your real `.env`:

```sh
python -m config_gap .env.example path/to/test.env --strict
```

Supported format: single-line `KEY=value`, optional `export`, comment lines and quoted values. Multiline quoted values, bare names and shell syntax are not supported. Variable names themselves appear in reports; keep reports private if names are sensitive. This is not a secret scanner or a full dotenv interpreter.

## Development

```sh
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for bug reports and patches, [CHANGELOG.md](CHANGELOG.md) for changes, and [ROADMAP.md](ROADMAP.md) for next steps. MIT licensed. No package registry publication is claimed; the distribution name is provisional.
