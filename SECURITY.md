# Security policy

See [docs/security.md](docs/security.md) for the audit-specific review.

## Before every public commit

1. Inspect `git status` and the staged diff.
2. Search for credentials, tokens, passwords, private keys, certificates, database files, logs, and audit bundles.
3. Search for private/public IP addresses, AWS account/resource IDs, domains, and AMP workspace IDs.
4. Review screenshots and documentation for personal data.
5. Confirm the repository ignore rules exclude live configuration and runtime files.

## Never publish

- AWS credentials, access keys, session tokens, or credentials files
- Flask session secrets, passwords, API tokens, or OAuth secrets
- Populated `.env` files
- SQLite databases, backups, or real user financial data
- TLS private keys or certificate private material
- Audit ZIPs, raw logs, virtual environments, or Grafana database files

## If a secret is exposed

Revoke or rotate it immediately. Removing it in a later commit does not remove it from Git history. Follow GitHub's sensitive-data guidance and consider history cleanup after invalidation.

## Reporting

Do not open a public issue containing a suspected secret or personal data. Contact the maintainer privately.
