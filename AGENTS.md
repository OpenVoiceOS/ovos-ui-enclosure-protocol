# Agent hints

The package `ovos-ui-enclosure-protocol` holds `EnclosureProtocolListener`, the listener side of the enclosure protocol.
It routes `enclosure.*` commands and speech and audio events to callbacks. It does not send commands.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_ui_enclosure_protocol/listener.py` | The class, the two event maps and the subscriptions |
| `ovos_ui_enclosure_protocol/__init__.py` | Public names |
| `ovos_ui_enclosure_protocol/version.py` | Version, written by the release workflows |
| `test/unittests/test_listener.py` | Routing, gating and shutdown tests with a fake bus |
| `test/unittests/test_workflow_ci.py` | Check of the workflow triggers |
| `docs/` | User documentation and `check_examples.py` |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test/ --cov=ovos_ui_enclosure_protocol
uvx ruff@0.15.22 check .
uvx --from actionlint-py==1.7.12.24 actionlint -shellcheck= -pyflakes=
python3 docs/check_examples.py
```

- `.github/workflows/build-tests.yml` runs `pytest` on `test/` with the `test` extra.
- `.github/workflows/coverage.yml` requires 80 percent coverage of `ovos_ui_enclosure_protocol`.
- `.github/workflows/lint.yml` runs `ruff check` and `actionlint`, with the versions that `OpenVoiceOS/gh-automations` pins. Only an `actionlint` finding fails the job.
- No workflow runs `docs/check_examples.py`. Run it after a change to the class or the documentation.

## Rules

- A new event needs an entry in `ENCLOSURE_EVENTS` or `CORE_EVENTS`, a constructor keyword, an entry in
  `_callbacks` and a docstring line. `test_every_event_routes_to_its_callback` covers each map entry.
- `shutdown()` must remove each subscription with the same callable that `register()` used.
  `test_dispatchers_are_stable_across_register_and_shutdown` checks this.
- `build-tests.yml`, `coverage.yml`, `license_check.yml`, `lint.yml` and `repo-health.yml` must run on a push to `dev`.
  `test_workflow_ci.py` checks this.
- The only runtime dependency is `ovos-spec-tools`. The caller supplies the bus object.
- Do not edit `version.py`.
