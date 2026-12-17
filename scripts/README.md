# Notecard Schema Scripts

This directory contains utility scripts for working with the Notecard JSON schemas.
These scripts help with schema creation, maintenance, and releases.

## Scripts Overview

### 1. `create_api.py` - Create New API Schema Templates

Creates new Notecard API schema templates with proper structure and boilerplate.

**Usage:**

```bash
python3 scripts/create_api.py <api_name>
```

**Examples:**

```bash
# Create schemas for card.random API
python3 scripts/create_api.py card.random

# Create schemas for hub.sync API
python3 scripts/create_api.py hub.sync
```

**What it creates:**

- `<api_name>.req.notecard.api.json` - Request schema template
- `<api_name>.rsp.notecard.api.json` - Response schema template
- `tests/test_<api_name>_req.py` - Request validation tests
- `tests/test_<api_name>_rsp.py` - Response validation tests

**Features:**

- Generates proper JSON Schema Draft 2020-12 structure
- Includes standard Notecard schema conventions
- Creates corresponding test files
- Supports both `req` and `cmd` patterns

---

### 2. `fix_schema_property_order.py` - Sort Schema Properties

Sorts a schema's top-level `properties` alphabetically, with `req` and `cmd`
last. Run it after adding or reordering properties by hand: the pre-commit JSON
formatter keeps keys in the order it finds them, so it won't sort them for you.

**Usage:**

```bash
python3 scripts/fix_schema_property_order.py <schema_filename>
python3 scripts/fix_schema_property_order.py --all [--dry-run]
```

**Examples:**

```bash
# Sort one schema (the filename is relative to the repository root)
python3 scripts/fix_schema_property_order.py card.attn.rsp.notecard.api.json

# Preview the changes to every schema, then apply them
python3 scripts/fix_schema_property_order.py --all --dry-run
python3 scripts/fix_schema_property_order.py --all
```

---

### 3. `stamp_release_version.py` - Stamp the Release Version

Adds a top-level `version` to `notecard.api.json`, directly above `apiVersion`.
The committed file has no `version`: the release workflow runs this on the copy
it uploads as a release asset, and `test-release-schema.sh` runs it on a test
copy. You shouldn't need to run it yourself.

**Usage:**

```bash
python3 scripts/stamp_release_version.py <version> [path]
```

`version` must be in `X.Y.Z` form, and `path` defaults to `notecard.api.json`.
It edits the file in place and fails if the file already has a `version`.

---

## Common Workflows

### Creating a New API

1. **Create schema templates:**

   ```bash
   python3 scripts/create_api.py hub.newapi
   ```

2. **Edit the generated schemas** to match the API specification

3. **Run tests** to validate schemas:

   ```bash
   pipenv run pytest tests/test_hub_newapi_req.py tests/test_hub_newapi_rsp.py -v
   ```

The blues.dev API reference picks the new API up on the next release; see
[Automation](#automation) below.

### Updating the Firmware Version

When the schemas are brought up to date with a newer Notecard firmware release,
update `apiVersion` at the top of `notecard.api.json`. Individual req/rsp
schemas don't carry version fields, and the committed `notecard.api.json` has
no `version`. Schema releases are versioned by git tag, and the release
workflow adds `version` to the uploaded asset with `stamp_release_version.py`.

## Requirements

- Python 3.13, as pinned in the `Pipfile`
- `pipenv` for dependency management

## Dependencies

The scripts use only the Python standard library. Install the project's dev
dependencies, which the tests and pre-commit hooks need, with:

```bash
pipenv install --dev
```

## Automation

None of these scripts publish documentation. When a release is published, or
on manual dispatch, `.github/workflows/update-hook.yml` starts a workflow in
each repository that consumes these schemas. One of them is blues.dev, which
builds the [Notecard API Reference](https://dev.blues.io/api-reference/notecard-api/).
Each consumer regenerates its own docs or code and opens its own pull request.
See the [workflows README](../.github/workflows/README.md#update-hookyml--downstream-notification)
for setup and troubleshooting.

## Notes

- `create_api.py` and `fix_schema_property_order.py` support `--help`;
  `stamp_release_version.py` prints its usage when run without arguments
- Test schemas thoroughly after creation or modification
- Follow the repository's schema conventions and validation requirements
