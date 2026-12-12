# Known limitations and incomplete items

## Application source

- `application/app/__init__.py` contains `[REDACTED]` markers in the Flask factory and CSRF-token route.
- `application/app/auth.py` contains `[REDACTED]` markers in password handling.
- `application/app/static/js/app.js` contains `[REDACTED]` markers in CSRF and password handling.
- These files are excluded; no code was guessed or silently repaired.
- The exact environment variable names in the Flask factory are unverified.

## Monitoring

- No project-owned Grafana dashboard JSON was exported.
- The exact Grafana datasource configuration was not collected.
- `grafana.ini` was excluded because it contains potential secret fields.
- Plugin example dashboards and unrelated Grafana JSON files were excluded.
- No Node Exporter configuration file was collected; the audit shows only the systemd command-line options.
- SampleApp traffic is simulated.

## Verification

- No application test suite was supplied.
- No automated auth, CSRF, ownership, budget, report, CSV, or multi-user tests were run.
- No database restore drill was supplied.
- No alert notification delivery test was supplied.
- No current live AWS deployment was inspected.
- The audit's health checks are historical evidence only.

## Infrastructure

- No infrastructure-as-code was supplied.
- The exact TLS certificate paths and private endpoints are unavailable.
- The audit did not include a complete Grafana systemd environment file.
- No backup or recovery automation was supplied.

## Manual tasks

1. Restore complete source files from an authorized source copy.
2. Review and test authentication, CSRF, ownership, and SQLite behavior.
3. Export project-owned Grafana dashboards and datasource configuration.
4. Perform a controlled alert-delivery test.
5. Perform a database backup and restore drill.
6. Add infrastructure-as-code and dependency locks.
