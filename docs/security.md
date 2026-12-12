# Security review

## Publication findings

### Potential secret fields

The audit's `monitoring/grafana/grafana.ini` contains potential secret fields including admin password, secret key, OAuth client secrets, API tokens, and renderer tokens. It was excluded rather than published.

No actual secret value was confirmed because the audit redacts those fields. The file must not be copied to a public repository.

### Redacted source

The current audit source contains `[REDACTED]` markers in:

- `application/app/__init__.py`
- `application/app/auth.py`
- `application/app/static/js/app.js`

These files are excluded. Their functionality cannot be safely reconstructed.

### Deployment identifiers

The audit contains private IP placeholders and a workspace-specific AMP URL. The repository uses placeholders or loopback addresses.

The current repository's collection helper previously contained a hard-coded public IP. It was removed and replaced with a generic IPv4 sanitizer.

## Required controls

- Keep Gunicorn, Prometheus, Node Exporter, SampleApp, and Grafana private.
- Expose only the intended HTTPS application endpoint.
- Use Systems Manager Session Manager for administration.
- Use least-privilege IAM for AMP remote write.
- Store Flask secrets and runtime configuration outside the repository.
- Use secure cookies when HTTPS is active.
- Protect SQLite backups and application data.
- Keep database files, logs, virtual environments, private keys, certificates, and audit bundles out of Git.

## Application controls to verify

The available source fragments show:

- Flask-Login authentication
- Werkzeug password hashing
- Flask-WTF CSRF protection
- User-scoped expense and budget queries
- Integer-paise financial storage

The redacted factory and authentication files prevent complete verification of:

- Secret-key configuration
- Cookie security settings
- Login/register password handling
- CSRF-token generation
- Multi-user isolation

Do not claim these controls are fully tested until the complete source is restored and reviewed.

## Publication checklist

Before every commit:

1. Run `git status` and inspect the staged diff.
2. Search for credentials, tokens, private keys, certificates, database files, logs, and audit bundles.
3. Search for private/public IP addresses, AWS account/resource IDs, domains, and AMP workspace IDs.
4. Review screenshots and documentation for personal data.
5. Confirm `.gitignore` excludes live configuration and runtime files.
6. Revoke or rotate any credential that was exposed.
