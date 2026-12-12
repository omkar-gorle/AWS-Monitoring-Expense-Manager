# Security policy and publication review

For project-specific security controls and publication checks, see [docs/security.md](docs/security.md).

## Before every public commit

1. Inspect `git status` and the staged diff.
2. Search for credentials, tokens, populated environment files, passwords and private keys.
3. Check configuration files for public IPs, internal IPs, account/resource identifiers and workspace details that should not be disclosed.
4. Check screenshots and documentation for personal data, account details and financial records.
5. Confirm that database files, backups, logs, TLS material and virtual environments are excluded.

## Never publish

- AWS access keys, secret keys, session tokens or credentials files
- Flask/session secrets, passwords, API tokens or webhook secrets
- Populated `.env` or production environment files
- SQLite databases, database backups or real user financial data
- TLS private keys, certificate private material or server backups

## If a secret is exposed

Revoke or rotate it immediately. Removing it in a later commit does not remove it from Git history. If it was pushed, follow GitHub's guidance for sensitive data in a repository and consider history cleanup after the credential has been invalidated.

## Reporting

Do not open a public issue containing a suspected secret or personal data. Contact the repository maintainer privately.
